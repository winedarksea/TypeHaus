"""The big ducts and pipes a section leaves showing in a room, each called what it carries."""

from __future__ import annotations

from collections.abc import Iterable

from shapely.geometry import Polygon
from shapely.geometry.base import BaseGeometry

from typehaus.emit.draw.lineweights import LIGHT, PROFILE
from typehaus.emit.draw.scene import Hatch, IRNode, Polyline
from typehaus.emit.draw.section_poche import _PATT, _RUNS, _SEAM_IN, Cut, _polygon
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.overlay import intersection, polygons, union_all
from typehaus.resolve.solid_categories import SOLID_CATEGORIES

_BIG_IN = 5.5      #: a duct or pipe under this is left to its own plans
_ACROSS = 1.8      #: a run no wider than this times its depth is cut, not seen along
_APART_IN = 12.0   #: two of one name nearer than this share it
_TONE = "#e6e6e6"


def exposed(cut: Cut, model: ResolvedModel, runs: Iterable[Polyline],
            closed: BaseGeometry) -> list[IRNode]:
    """The runs too big to overlook that hang in the open, noted on ``cut`` for a label. One
    cut across is toned inside a firm line; one seen along is a light outline."""
    words = _run_words(model)
    rings: dict[str, list[Polygon]] = {}
    layer = "A-WALL"
    for node in runs:
        if (ring := _polygon(node.points)) is not None:
            layer = node.layer
            rings.setdefault(words.get(node.uid or "", "Duct"), []).append(
                ring.buffer(_SEAM_IN, join_style="mitre"))
    out: list[IRNode] = []
    # Slices, fittings and lengths are one duct: only the whole of it is small or closed off.
    for name, ring in [(n, part) for n, found in rings.items() for part in polygons(
            union_all(found))]:
        shape = ring.buffer(-_SEAM_IN, join_style="mitre")
        if not isinstance(shape, Polygon) or shape.is_empty:
            continue
        u0, z0, u1, z1 = shape.bounds
        if min(u1 - u0, z1 - z0) < _BIG_IN \
                or intersection(shape, closed).area > 0.3 * shape.area:
            continue
        across = u1 - u0 < _ACROSS * (z1 - z0)
        cut.exposed.append((name, shape))
        points = tuple(shape.exterior.coords)[:-1]
        if across:
            out.append(Hatch(boundary=points, pattern="SOLID", layer=_PATT, fill=_TONE))
        out.append(Polyline(points=points, layer=layer, closed=True,
                            lineweight=PROFILE if across else LIGHT))
    return out


def named_runs(cut: Cut) -> list[tuple[str, Polygon]]:
    """``(name, run)``, the longest of a name first; others of that name near it share it."""
    out: list[tuple[str, Polygon]] = []
    for name, ring in sorted(cut.exposed, key=lambda item: item[1].bounds[0] - item[1].bounds[2]):
        shares = next((i for i, (said, other) in enumerate(out) if said.removesuffix("s") == name
                       and ring.distance(other) <= _APART_IN), None)
        if shares is None:
            out.append((name, ring))
        else:
            out[shares] = (f"{name}s", out[shares][1])
    return out


def _run_words(model: ResolvedModel) -> dict[str, str]:
    """``solid uid -> what carries it``, ``Outdoor air duct``."""
    from typehaus.emit.draw.schedules.window_schedule import DUCT_WORDS, PIPE_WORDS

    # A lagged duct's wrap is a solid of its own, named off the run's uid.
    systems = {key: getattr(run.system, "value", "") for kind in ("DuctRun", "PipeRun")
               for run in model.plan.elements_of_kind(kind)
               for key in (run.tag, f"{run.uid or run.tag}-wrap")}
    words = {**PIPE_WORDS, **DUCT_WORDS}
    return {s.uid: words.get(systems.get(s.host_ref or s.uid) or s.category.removeprefix(
                "duct_").removeprefix("pipe_"), "Duct")
            for s in model.solids if (row := SOLID_CATEGORIES.get(s.category)) is not None
            and row.trade in _RUNS}
