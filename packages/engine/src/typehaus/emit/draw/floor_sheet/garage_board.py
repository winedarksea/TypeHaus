"""Where the board between a garage and the house is, for the plan notes (IRC Table R302.6)."""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

from shapely.geometry import Point, Polygon

from typehaus.emit.draw.floor_sheet.wall_types import (
    _PLAIN,
    _board,
    _eighth,
    parting_walls,
    typed_walls,
)
from typehaus.emit.draw.floor_sheet.walls import cut_walls
from typehaus.emit.draw.foundation_marks import mark_order
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel, ResolvedWall
from typehaus.takeoff.stone_pieces import inches_text

_OVERLAP_M, _NEAR_ROOF_M = 0.3, 0.25


def garage_board_note(house: ResolvedModel, model: ResolvedModel, storey: str) -> str:
    """The board, the walls of this plan it is on, which face, and from where to where."""
    from typehaus.checks.code.mn_residential.fire_separation import _garage_side_gypsum, _lines

    ctx: Any = SimpleNamespace(model=house, plan=house.plan)
    parting, marks = parting_walls(house), typed_walls(house)
    cut = [w for w in cut_walls(model, storey) if w.tag in marks]
    said: dict[str, set[str]] = {}
    for garage in house.rooms:
        if str(garage.occupancy) != "garage" or len(garage.clear_face) < 3:
            continue
        linings = [w for w in house.walls if w.tag in parting and w.tag not in marks]
        for wall in cut:
            on = [lin for lin in linings if _lines(wall, lin) and min(wall.z1_m, _top(lin))
                  - max(wall.z0_m, lin.z0_m) > _OVERLAP_M]
            if on:
                words = f"{_thick(house, on[0])} covers {{}}, {_reach(house, garage, on)}"
            elif wall.tag in parting and _garage_side_gypsum(ctx, wall, garage) > 0.0:
                words = f"{_thick(house, wall)} covers {{}}, the full height of the wall"
            else:
                continue
            said.setdefault(words, set()).add(marks[wall.tag][0])
    return " ".join(
        "Garage separation (IRC Table R302.6): " + words.format(
            f"the garage face of wall{'s' if len(on) > 1 else ''} "
            + " and ".join(sorted(on, key=mark_order))) + "."
        for words, on in said.items())


def _top(wall: ResolvedWall) -> float:
    return max(z for z in (wall.z1_m, wall.top_z0_m, wall.top_z1_m) if z is not None)


def _thick(house: ResolvedModel, wall: ResolvedWall) -> str:
    library = house.plan.library
    layer = next(la for la in wall.layers if la.thickness_m > 0 and _board(library, [la]))
    grade = _board(library, [layer])
    size = inches_text(_eighth(layer.thickness_m / M_PER_IN))
    return f"{size if grade == _PLAIN else grade} gypsum board"


def _reach(house: ResolvedModel, garage, linings: list[ResolvedWall]) -> str:
    """``from the top of the concrete to the underside of the garage roof deck``."""
    from typehaus.emit.draw.structural_common import elevation_feet

    low, inside = min(w.z0_m for w in linings), Polygon(garage.clear_face)
    floor = max((s.z1_m for s in house.solids if s.category == "slab" and len(s.outline) >= 3
                 and Polygon(s.outline).contains(inside.representative_point())), default=None)
    foot = "from the garage floor" if floor is None or low <= floor + 0.05 else (
        "from the top of the concrete wall")
    ends = [(p, z) for w in linings for p, z in zip(
        w.axis, (w.top_z0_m, w.top_z1_m), strict=True) if z is not None]
    if ends and all((roof := _roof_over(house, p)) is not None and abs(roof - z) < _NEAR_ROOF_M
                    for p, z in ends):
        return f"{foot} to the underside of the garage roof deck"
    return f"{foot} up to EL. {elevation_feet(max(_top(w) for w in linings))}"


def _roof_over(house: ResolvedModel, at) -> float | None:
    """The lowest roof plane over a plan point."""
    found = [a * at[0] + b * at[1] + k for roof in house.roofs for plane in roof.planes
             if len(plane.outline) >= 3 and Polygon(plane.outline).buffer(0.05).contains(Point(at))
             for a, b, k in (plane.equation,)]
    return min(found, default=None)
