"""Which guards and which fascia are ON a deck: one rule, read off the resolved sheet.

An edge belongs to a deck for the part of its path on that deck's sheet (within
``ON_DECK_PLAN_TOLERANCE_FT``), where it stands at that deck's own surface or on a curb over it.
A guard running past two adjoining decks is clipped to each. Nearest-by-centroid is not that
relationship: it once graded a balcony on the porch guard under it, and a landing on a stair
rail beside it. Nothing on the sheet is an answer, and the caller says what it means.

Oracle: ``houses/catlin/notes/balcony_moment_columns.md`` §2b (the balcony's fascia and guard).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from typehaus.quantities import Length, Point2D, m

_FT = 0.3048

#: A wall, guard or fascia stands on a deck when its plan line lies inside the sheet grown by
#: this. A skirt hung on the deck edge sits outboard of the sheet by its own build-up (2.8" on
#: one house); six inches admits that and nothing a foot away.
ON_DECK_PLAN_TOLERANCE_FT = 0.5
#: How far a guard's base or a fascia's top may stand from the deck's surface and still be its.
ON_DECK_ELEVATION_TOLERANCE_FT = 0.5
#: IRC R312.1.1: a walking surface more than 30" above grade is guarded.
GUARD_REQUIRED_ABOVE_FT = 2.5
#: A rail's foot this far or less above the deck stands on a curb of that deck: the 36" a guard
#: needs (IRC R312.1.2) is then still made up over this surface.
CURB_MAX_FT = 3.0


@dataclass(frozen=True)
class WallGuard:
    """A ``Wall.guard`` as a guard of the deck it stands on: solid, from the deck surface up."""

    tag: str
    path: tuple[Point2D, ...]
    base_elevation: Length
    height: Length


def _polygon(ring_m: Any) -> Any:
    from shapely.geometry import Polygon

    return Polygon([(x / _FT, y / _FT) for x, y in ring_m])


def _sheet(model: Any, deck: Any) -> tuple[Any, float] | None:
    """``(sheet polygon ft, walking surface ft)`` of a resolved deck."""
    floor = next((f for f in model.floors if f.tag == deck.tag), None)
    if floor is None or len(floor.deck_outline) < 3:
        return None
    return _polygon(floor.deck_outline), floor.deck_z1_m / _FT


def deck_surface_ft(model: Any, deck: Any) -> float | None:
    found = _sheet(model, deck)
    return None if found is None else found[1]


def _clipped(path: tuple[Point2D, ...], sheet: Any) -> list[tuple[Point2D, ...]]:
    """The parts of a path on a sheet. A neighbour's edge that only touches it is not one: a
    part longer than the tolerance on both sides of a seam is."""
    from shapely.geometry import LineString

    grown = sheet.buffer(ON_DECK_PLAN_TOLERANCE_FT)
    line = LineString([(p.xy_m[0] / _FT, p.xy_m[1] / _FT) for p in path])
    if grown.covers(line):
        return [path]
    parts = line.intersection(grown)
    return [tuple(Point2D(x=m(x * _FT), y=m(y * _FT)) for x, y in part.coords)
            for part in getattr(parts, "geoms", (parts,))
            if part.geom_type == "LineString" and part.length > 2 * ON_DECK_PLAN_TOLERANCE_FT]


def _on_a_curb(model: Any, deck: Any, surface: float, rail: Any, path: Any) -> bool:
    """A rail above this deck's surface with no higher floor under it."""
    base = rail.base_elevation.meters / _FT
    return rail.serves_stair is None and surface < base <= surface + CURB_MAX_FT and not any(
        surface < f.deck_z1_m / _FT <= base + ON_DECK_ELEVATION_TOLERANCE_FT
        and len(f.deck_outline) >= 3 and _clipped(path, _polygon(f.deck_outline))
        for f in model.floors if f.tag != deck.tag)


def guards_on(plan: Any, model: Any, deck: Any) -> list[Any]:
    """Every guard on this deck's sheet, each clipped to it: ``Railing``s, and ``WallGuard``s
    for the walls that say they are one."""
    from typehaus.model.elements import Wall
    from typehaus.model.structure import Railing

    found = _sheet(model, deck)
    if found is None:
        return []
    sheet, surface = found
    out: list[Any] = []
    for e in plan.all_elements():
        if isinstance(e, Railing) and e.role != "handrail" and len(e.path) >= 2:
            level = abs(e.base_elevation.meters / _FT - surface) <= ON_DECK_ELEVATION_TOLERANCE_FT
            out += [e if path is e.path else e.model_copy(update={"path": path})
                    for path in _clipped(e.path, sheet)
                    if level or _on_a_curb(model, deck, surface, e, path)]
        elif isinstance(e, Wall) and e.guard and (wall := model.wall(e.tag)) is not None:
            if abs(wall.z0_m / _FT - surface) > ON_DECK_ELEVATION_TOLERANCE_FT:
                continue
            base = max(wall.z0_m, surface * _FT)
            ends = tuple(plan.by_tag(t).position for t in (e.start_node, e.end_node))
            out += [WallGuard(e.tag, path, m(base), m(wall.z1_m - base))
                    for path in _clipped(ends, sheet)]
    return out


def guard_gap(deck: Any, wind: Any) -> str | None:
    """What is missing where a deck needs a guard and none stands on its sheet: its 200 lb load
    and the height the wind is read at. ``wind`` is that deck's ``deck_tie_basis.DeckWind``."""
    height = wind.top_ft - wind.ground_ft
    if wind.guards or height <= GUARD_REQUIRED_ABOVE_FT:
        return None
    return (f"no guard stands on the sheet of {deck.tag}, {height:.1f}' above the ground, so its "
            f"guard load (IRC R301.5) and wind height are not known")


def _longest_fascia(plan: Any, sheet: Any, surface: float) -> Any | None:
    """A two-point run is a drip or a flashing edge, not the outline of a deck."""
    from typehaus.model.trim import Fascia

    here = [f if path is f.path else f.model_copy(update={"path": path})
            for f in plan.all_elements()
            if isinstance(f, Fascia) and len(f.path) >= 3
            and abs(f.top_elevation.meters / _FT - surface) <= ON_DECK_ELEVATION_TOLERANCE_FT
            for path in _clipped(f.path, sheet) if len(path) >= 3]
    return max(here, key=lambda f: (sum(
        abs(b.xy_m[0] - a.xy_m[0]) + abs(b.xy_m[1] - a.xy_m[1])
        for a, b in zip(f.path, f.path[1:], strict=False)), f.tag), default=None)


def fascia_on(plan: Any, model: Any, deck: Any) -> Any | None:
    """The ``Fascia`` wrapping this deck's edge, the longest where there are several."""
    found = _sheet(model, deck)
    return None if found is None else _longest_fascia(plan, *found)


def fascia_on_frame(plan: Any, points_m: Any, top_ft: float) -> Any | None:
    """The same for a frame with no floor on it: the fascia at the top of its beams, over the
    plan its members span."""
    from shapely.geometry import MultiPoint

    ring = MultiPoint([(x / _FT, y / _FT) for x, y in points_m]).convex_hull
    return _longest_fascia(plan, ring, top_ft)
