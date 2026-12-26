"""Whether a branch just searched stands: the MEP checks that say so, before it is offered.

A search forgives what its two ends stand in, all the way along, so an answer may run down
the inside of the stack it ties to. ``--evaluate`` still grades everything. docs/routing.md."""

from __future__ import annotations

import math
from collections.abc import Iterable
from dataclasses import dataclass, replace
from pathlib import Path
from types import SimpleNamespace
from typing import TYPE_CHECKING, Any

from typehaus.planmath import distance_point_to_segment

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.resolve.model import ResolvedModel


def resolved(model: ResolvedModel, proposal: Any) -> Any:
    """One pipe or duct proposal as the resolver would have it, the house not resolved again."""
    return drawn(model, proposal)[0]


def drawn(model: ResolvedModel, proposal: Any) -> tuple[Any, list[Any]]:
    """:func:`resolved`, and the run's solids."""
    from typehaus.cli.route_eval import candidate_element
    from typehaus.resolve.mep import _resolve_duct_run, _resolve_pipe_run

    storey, element = candidate_element(model, proposal)
    level = next(s for s in model.plan.storeys if s.tag == storey)
    scratch = replace(model, pipe_runs=[], ducts=[], solids=[])
    (_resolve_pipe_run if proposal.kind == "pipe" else _resolve_duct_run)(scratch, element, level)
    return (scratch.pipe_runs or scratch.ducts)[0], scratch.solids


def with_runs(model: ResolvedModel, runs: Iterable[Any],
              without: frozenset[str] = frozenset()) -> ResolvedModel:
    """``model`` with ``runs`` in it and the runs named ``without`` out."""
    runs = list(runs)
    return replace(model, pipe_runs=[
        *(r for r in model.pipe_runs if r.tag not in without),
        *(r for r in runs if hasattr(r, "serves"))], ducts=[
        *(d for d in model.ducts if d.tag not in without),
        *(d for d in runs if not hasattr(d, "serves"))])


def stands_through(model: ResolvedModel, tags: frozenset[str]) -> list[str]:
    """What the runs named ``tags`` run through (joists too), or arrive on wrongly."""
    from typehaus.checks.mep.drain_tie_in import drain_tie_in
    from typehaus.checks.mep.hvac import duct_joist_bay
    from typehaus.checks.mep.run_interference import run_interference

    return _failed((run_interference, drain_tie_in, duct_joist_bay), model, tags)


def branch_faults(model: ResolvedModel, proposals: list[Any]) -> list[str]:
    """What a ``--fixture`` branch does wrong in the place of the run it replaces, the pipes
    downstream that its load is now too much for included."""
    from typehaus.checks.mep.plumbing_dwv import pipe_sizing
    from typehaus.routing.drive.replaced import replaced_tags

    gone = frozenset().union(*(replaced_tags(model, p) for p in proposals))
    after = with_runs(model, [resolved(model, p) for p in proposals], gone)
    was = set(_failed((pipe_sizing,), model))
    return [*stands_through(after, frozenset(p.tag for p in proposals)),
            *(m for m in _failed((pipe_sizing,), after) if m not in was)]


#: Read off the branch alone: what it hangs in and cuts.
_ALONE = ("mep.duct_direction_hint", "mep.run_in_finished_volume", "mep.riser_through_deck",
          "mep.run_through_beam", "mep.run_through_header", "mep.run_through_opening",
          "mep.run_through_stud", "mep.run_in_slab", "mep.run_over_void", "mep.drain_slope",
          "mep.fitting_pattern", "integrity.element_above_roof")
#: Read off the branch among everything laid so far.
_TOGETHER = ("mep.run_interference", "mep.drain_tie_in", "mep.duct_joist_bay",
             "mep.takeoff_collar_fit", "mep.trap_arm_length")
_SIZE = ("mep.pipe_sizing",)
#: A longer level stretch than this in the floor's own thickness is no stub.
_IN_FLOOR_M = 6.0 * 0.0254
#: Over the floor: its finish, and the bottom plate of the walls on it.
_PLATE_M = 1.5 * 0.0254
#: A floor's sheet is found this near its storey's datum; touching it is not lying in it.
_DECK_M, _GRAZE_M = 4.0 * 0.0254, 0.25 * 0.0254


@dataclass(frozen=True)
class Grader:
    """What a grown branch may not fail, under the house's own preferences and place."""

    preferences: Any
    profile: Any

    @classmethod
    def of(cls, directory: Path) -> Grader:
        from typehaus.preferences import load_preferences, resolve_profile

        preferences = load_preferences(directory)
        return cls(preferences, resolve_profile(preferences))

    def _fails(self, ids: tuple[str, ...], model: ResolvedModel) -> list[Any]:
        from typehaus.checks.registry import CheckContext
        from typehaus.checks.run import run_checks

        ctx = CheckContext(model.plan, model, self.preferences, self.profile)
        return [f for f in run_checks(ctx, only=ids).findings if f.result.value == "fail"]

    def faults(self, before: ResolvedModel, runs: list[Any], solids: list[Any]) -> list[str]:
        """Why ``runs`` do not stand in ``before``: their own fails, and any drain or supply
        their load makes too small."""
        after = _with_collars(with_runs(before, runs))
        own = {r.tag for r in (*runs, *solids)}.union(*(getattr(r, "serves", ()) for r in runs))
        alone = replace(after, conduits=[], solids=solids,
                        pipe_runs=[r for r in runs if hasattr(r, "serves")],
                        ducts=[r for r in runs if not hasattr(r, "serves")])
        small = {t for f in self._fails(_SIZE, before) for t in f.element_tags}
        found = [f for ids, model in ((_TOGETHER, after), (_ALONE, alone))
                 for f in self._fails(ids, model)
                 # A crash names nothing; and a hole to be framed is drawn beside the run.
                 if (not f.element_tags or own & set(f.element_tags))
                 and not (f.check_id == "mep.riser_through_deck" and self._only_wide(alone, f))]
        if any(f.check_id in _TOGETHER for f in found):  # a fixture's older fault is not theirs
            old = {(f.check_id, f.element_tags) for f in self._fails(_TOGETHER, before)}
            found = [f for f in found if (f.check_id, f.element_tags) not in old]
        found += [f for f in self._fails(_SIZE, after) if not small & set(f.element_tags)]
        return [*(f.message.split(". ")[0] for f in found),
                *(said for r in runs for said in (in_the_floor(after, r), too_tight(r)) if said)]

    def _only_wide(self, alone: ResolvedModel, finding: Any) -> bool:
        return finding.element_tags[0] in {tag for tag, _deck in self.wide_holes(alone)}

    def wide_holes(self, model: ResolvedModel) -> list[tuple[str, str]]:
        """``(run, floor)`` where a run needs a framed hole and stands on no joist."""
        from typehaus.checks.mep.riser_through_deck import DeckField
        from typehaus.checks.registry import CheckContext
        from typehaus.resolve.mep_envelopes import run_polylines

        field = DeckField(CheckContext(model.plan, model, self.preferences, self.profile))
        return [(tag, t.deck.tag) for _kind, tag, path, z in run_polylines(model)
                for through in (list(field.through(tag, path, z)),)
                if all(t.member(field.radius(tag)) is None for t in through)
                for t in through if not t.in_cavity and 2 * field.radius(tag) >= field.limit_m]


def _with_collars(model: ResolvedModel) -> ResolvedModel:
    """``model`` with the take-off collars its ducts meet by, which the resolver derives."""
    from typehaus.resolve.duct_branches import branch_parts
    from typehaus.resolve.duct_parts import duct_standard

    standard, _said = duct_standard(model.plan)
    return model if standard is None else replace(
        model, duct_parts=list(branch_parts(model, standard)))


def in_the_floor(model: ResolvedModel, run: Any) -> str | None:
    """Said of a pipe whose level legs lie in a floor's sheet or finish, or in the bottom
    plate of the walls on it: no crew can put it there."""
    from shapely.geometry import LineString, MultiPoint, Polygon

    from typehaus.resolve.overlay import union_all

    if not hasattr(run, "serves") or not run.z_m:
        return None
    radius = run.diameter_m / 2.0
    for storey in model.plan.storeys:
        decks = [f for f in model.floors if f.deck_outline
                 and abs(f.deck_z0_m - storey.elevation.meters) < _DECK_M]
        low = min((f.deck_z0_m for f in decks), default=storey.elevation.meters) + _GRAZE_M
        high = max((f.deck_z1_m for f in decks), default=storey.elevation.meters) + _PLATE_M
        over = (union_all([Polygon(f.deck_outline) for f in decks]) if decks else MultiPoint(
            [p for w in model.walls if w.storey == storey.tag for p in w.axis]).convex_hull)
        within = sum(over.intersection(LineString([a, b])).length for a, b, za, zb in zip(
            run.path, run.path[1:], run.z_m, run.z_m[1:], strict=False)
            if low - radius < (za + zb) / 2.0 < high + radius and abs(za - zb) < math.dist(a, b))
        if within > _IN_FLOOR_M:
            return (f"{run.tag} lies in the thickness of the {storey.tag} floor and its walls' "
                    f"bottom plates for {within / 0.3048:.1f} ft")
    return None


def too_tight(run: Any) -> str | None:
    """Said of a pipe that turns twice in plan within its own diameter: two fittings cannot
    stand there. ``mep.fitting_pattern`` answers this for ducts, and UNKNOWN for a pipe."""
    if not hasattr(run, "serves"):
        return None
    plan: list[tuple[float, float]] = []
    for p in run.path:
        if plan and math.dist(p, plan[-1]) < 1e-6:
            continue
        if len(plan) > 1 and distance_point_to_segment(plan[-1], plan[-2], p) < 1e-6:
            plan.pop()  # straight on, no turn
        plan.append(p)
    short = min((math.dist(a, b) for a, b in zip(plan[1:-1], plan[2:-1], strict=False)),
                default=math.inf)
    return None if short >= run.diameter_m else (
        f'{run.tag} turns twice within {short / 0.0254:.1f}", less than its own diameter')


def vent_goes_nowhere(model: ResolvedModel, vent: Any) -> bool:
    """Whether a vent, and the drawn vents it joins, reach no vent stack through the roof."""
    from typehaus.checks.mep.vent_path import chase_through

    return chase_through(model, vent) is None


def _failed(checks: tuple[Any, ...], model: ResolvedModel,
            tags: frozenset[str] | None = None) -> list[str]:
    from typehaus.preferences import Preferences, load_preferences

    # A failing run's message says which move clears it, by the house's own limits.
    root = getattr(model.plan, "source_root", None)
    settings = Preferences() if root is None else load_preferences(Path(root))
    ctx: Any = SimpleNamespace(model=model, plan=model.plan, preferences=settings)
    return [f.message.split(". ")[0] for run in checks for f in run(ctx)
            if f.result.value == "fail" and (tags is None or tags & set(f.element_tags))]
