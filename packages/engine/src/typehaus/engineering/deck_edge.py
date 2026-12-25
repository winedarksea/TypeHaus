"""Which guards and which fascia are ON a deck: one rule, read off the resolved sheet.

An edge belongs to a deck when its whole path lies on that deck's sheet (within
``ON_DECK_PLAN_TOLERANCE_FT``) and it stands at that deck's own surface. Nearest-by-centroid is
not that relationship: it once graded a balcony on the porch guard under it, and a landing on a
stair rail beside it. Nothing on the sheet is an answer, and the caller says what it means.

Oracle: ``houses/catlin/notes/balcony_moment_columns.md`` §2b (the balcony's fascia and guard).
"""

from __future__ import annotations

from typing import Any

_FT = 0.3048

#: A wall, guard or fascia stands on a deck when its plan line lies inside the sheet grown by
#: this. A skirt hung on the deck edge sits outboard of the sheet by its own build-up (2.8" on
#: one house); six inches admits that and nothing a foot away.
ON_DECK_PLAN_TOLERANCE_FT = 0.5
#: How far a guard's base or a fascia's top may stand from the deck's surface and still be its.
ON_DECK_ELEVATION_TOLERANCE_FT = 0.5
#: IRC R312.1.1: a walking surface more than 30" above grade is guarded.
GUARD_REQUIRED_ABOVE_FT = 2.5


def _sheet(model: Any, deck: Any) -> tuple[Any, float] | None:
    """``(sheet polygon ft, walking surface ft)`` of a resolved deck."""
    from shapely.geometry import Polygon

    floor = next((f for f in model.floors if f.tag == deck.tag), None)
    if floor is None or len(floor.deck_outline) < 3:
        return None
    return (Polygon([(x / _FT, y / _FT) for x, y in floor.deck_outline]),
            floor.deck_z1_m / _FT)


def deck_surface_ft(model: Any, deck: Any) -> float | None:
    found = _sheet(model, deck)
    return None if found is None else found[1]


def _on(plan: Any, model: Any, deck: Any, kind: type, z_of: Any, points: int) -> list[Any]:
    from shapely.geometry import LineString

    found = _sheet(model, deck)
    if found is None:
        return []
    grown, surface = found[0].buffer(ON_DECK_PLAN_TOLERANCE_FT), found[1]
    return [e for e in plan.all_elements()
            if isinstance(e, kind) and len(e.path) >= points
            and abs(z_of(e).meters / _FT - surface) <= ON_DECK_ELEVATION_TOLERANCE_FT
            and grown.covers(LineString([(p.xy_m[0] / _FT, p.xy_m[1] / _FT) for p in e.path]))]


def guards_on(plan: Any, model: Any, deck: Any) -> list[Any]:
    """Every guard ``Railing`` standing on this deck's sheet."""
    from typehaus.model.structure import Railing

    return [r for r in _on(plan, model, deck, Railing, lambda r: r.base_elevation, 2)
            if r.role != "handrail"]


def fascia_on(plan: Any, model: Any, deck: Any) -> Any | None:
    """The ``Fascia`` wrapping this deck's edge, the longest where there are several. A
    two-point run is a drip or a flashing edge, not the outline of a deck."""
    from typehaus.model.trim import Fascia

    here = _on(plan, model, deck, Fascia, lambda f: f.top_elevation, 3)
    return max(here, key=lambda f: (sum(
        abs(b.xy_m[0] - a.xy_m[0]) + abs(b.xy_m[1] - a.xy_m[1])
        for a, b in zip(f.path, f.path[1:], strict=False)), f.tag), default=None)
