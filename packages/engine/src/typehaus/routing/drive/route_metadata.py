"""What was stated about a run and is not the search's to decide goes with its re-route.

Read off the model's own fields: a field added to a run is carried without a list to add it
to. A few name places on the old line (a vertex, a length along it); those are read again on
the new one, and the proposal says which could not be. docs/routing.md."""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import replace
from typing import Any

from typehaus.routing.grid import GRID_M

#: Decided by the re-route or printed by the proposal itself: the line, the section, the
#: service, and where the legs are concealed.
_DECIDED = frozenset({
    "uid", "tag", "system", "service", "serves", "path", "elevations", "start_elevation",
    "end_elevation", "diameter", "trade_size", "width", "depth", "routing", "floor_ref",
    "soffit_ref", "pull_points"})
#: Said of the old line: ``placed`` carries each to the new one or names it.
_PLACED = ("adjustable_elbows", "inline_dampers", "drains", "wall_ref", "wall_refs")
_KINDS = ("PipeRun", "DuctRun", "ConduitRun")
_AT_M = 2.0 * GRID_M
Point3 = tuple[float, float, float]


def _authored(model: Any, tag: str) -> Any:
    return next((e for e in model.plan.all_elements()
                 if e.tag == tag and type(e).__name__ in _KINDS), None)


def _stated(element: Any) -> dict[str, Any]:
    """Every field the author gave a value of its own, less what the re-route decides."""
    return {name: value for name, field in type(element).model_fields.items()
            if name not in _DECIDED and (value := getattr(element, name))
            != field.get_default(call_default_factory=True)}


def run_metadata(model: Any, tag: str) -> dict[str, Any]:
    """The authored run's own words. A pipe's grade is in its new elevations; a duct's opts it
    into ``mep.duct_drainage``, so it stays."""
    element = _authored(model, tag)
    if element is None:
        return {}
    pipe = type(element).__name__ == "PipeRun"
    return {name: value for name, value in _stated(element).items()
            if name not in _PLACED and not (pipe and name == "slope_in_per_ft")}


def placed(model: Any, tag: str, proposal: Any) -> Any:
    """``proposal`` with what the authored run says of places on its line, each found again on
    the new line; AFTER PASTING names what has no such place there."""
    element = _authored(model, tag)
    said = {} if element is None else {
        k: v for k, v in _stated(element).items() if k in _PLACED}
    if not said:
        return proposal
    old = next((r for r in (*model.pipe_runs, *model.ducts) if r.tag == tag), None)
    line = [] if old is None else [(p[0], p[1], z) for p, z in zip(old.path, old.z_m or (),
                                                                   strict=False)]
    kept, lost = {}, []
    for name, value in said.items():
        new = _again(name, value, line, element, proposal.points)
        if new is None:
            lost.append(name)
        else:
            kept[name] = new
    after = () if not lost else (
        f"{tag} states {' and '.join(lost)} of its old line, not carried over: say "
        f"{'it' if len(lost) == 1 else 'them'} again for this one",)
    return replace(proposal, echo={**proposal.echo, **kept}, after=proposal.after + after)


def _again(name: str, value: Any, old: Sequence[Point3], element: Any,
           new: Sequence[Point3]) -> Any:
    """``value`` as it reads on the ``new`` line, or None."""
    from typehaus.routing.proposal import length_source

    same = len(old) == len(element.path) == len(new) and all(
        math.dist(a, b) <= _AT_M for a, b in zip(old, new, strict=True))
    if name in ("wall_ref", "wall_refs"):  # one per leg
        return value if same else None
    if name == "adjustable_elbows":
        if len(old) != len(element.path):  # the resolver moved a vertex: indices differ
            return None
        found = [next((i for i, p in enumerate(new[1:-1], 1)
                       if math.dist(p, old[v]) <= _AT_M), None) for v in value]
        return None if None in found else tuple(sorted(found))
    if name == "drains":  # each at a vertex's plan point
        return value if all(any(math.dist(p[:2], d.at.xy_m) <= _AT_M for p in new)
                            for d in value) else None
    stations = [None if (at := _point(old, d.meters)) is None else _station(new, at)
                for d in value]
    return None if None in stations else tuple(
        length_source(s) for s in stations if s is not None)


def _point(line: Sequence[Point3], along: float) -> Point3 | None:
    for a, b in zip(line, line[1:], strict=False):
        leg = math.dist(a, b)
        if leg > 1e-9 and along < leg:
            return tuple(p + along / leg * (q - p) for p, q in zip(a, b, strict=True))
        along -= leg
    return None


def _station(line: Sequence[Point3], at: Point3) -> float | None:
    """How far along ``line`` the point ``at`` stands, or None where it is off it."""
    walked = 0.0
    for a, b in zip(line, line[1:], strict=False):
        leg = math.dist(a, b)
        t = 0.0 if leg < 1e-9 else sum((p - q) * (r - q) for p, q, r in zip(
            at, a, b, strict=True)) / leg ** 2
        if -1e-6 <= t <= 1 + 1e-6 and math.dist(
                at, tuple(q + t * (r - q) for q, r in zip(a, b, strict=True))) <= _AT_M:
            return walked + t * leg
        walked += leg
    return None
