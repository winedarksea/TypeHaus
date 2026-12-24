"""The floor plan's one line on what parts the garage from the house (IRC R302.1, R302.6)."""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

from shapely.geometry import Polygon

from typehaus.emit.draw.section_linings import board_extent, board_words
from typehaus.emit.draw.typography import feet_inches_8th
from typehaus.quantities import M_PER_IN
from typehaus.resolve.overlay import union_all

if TYPE_CHECKING:
    from typehaus.resolve.model import ResolvedModel, ResolvedWall

_APART_IN = 36.0      #: Table R302.6: a garage nearer than this takes the board on its own walls
_LOT_IN = 60.0        #: Table R302.1(1): a wall nearer a lot line than this is rated


def separation_note(house: ResolvedModel, storey: str, own_sheet: bool = True) -> str:
    """The board of an attached garage, or, on the garage's ``own_sheet``, why a detached one
    needs none; ``""`` on a floor with no garage, and where a figure falls short."""
    from typehaus.emit.draw.floor_sheet.wall_types import lining_wall, parting_walls

    level = {storey, *house.plan.level_of(storey)}
    if not any(str(r.occupancy) == "garage" and r.storey in level for r in house.rooms):
        return ""
    if parting := parting_walls(house):
        said = dict.fromkeys(
            f"{board_words(house, board)} on the garage face, {board_extent(house, board)}"
            for wall in house.walls if wall.tag in parting
            and (board := lining_wall(house, wall)) is not None and board is not wall)
        return f"Wall between the garage and the house: {'; '.join(said)} (IRC R302.6)." \
            if said else ""
    apart, lot = _apart_in(house), _to_lot_line_in(house)
    if not own_sheet or apart is None or apart < _APART_IN:
        return ""
    text = (f"Detached garage: it stands {_down(apart)} from the house, outside face to outside "
            "face, and shares no wall with it, so no garage separation is required (IRC R302.6: "
            "under 3'-0\").")
    if lot is not None and lot >= _LOT_IN:
        text += (f" Its nearest wall is {_down(lot)} from a lot line, so no fire rating is "
                 "required (IRC R302.1: under 5'-0\").")
    return text


def _down(inches: float) -> str:
    return feet_inches_8th(math.floor(inches))


def _garage_walls(house: ResolvedModel) -> tuple[list[ResolvedWall], list[ResolvedWall]]:
    """The framed walls of the garage's building and of the dwelling."""
    plan = house.plan
    garages = {plan.building_of(r.storey) for r in house.rooms if str(r.occupancy) == "garage"}
    dwelling = {b.tag for b in plan.buildings() if b.kind == "dwelling"} - garages
    walls = [w for w in house.walls if not w.is_foundation]
    return ([w for w in walls if plan.building_of(w.storey) in garages],
            [w for w in walls if plan.building_of(w.storey) in dwelling])


def _apart_in(house: ResolvedModel) -> float | None:
    """Clear distance between the garage's walls and the house's, inches."""
    own, theirs = ([_ring(w) for w in walls] for walls in _garage_walls(house))
    return min((a.distance(b) for a in own for b in theirs), default=None) / M_PER_IN \
        if own and theirs else None


def _ring(wall: ResolvedWall):
    return union_all([Polygon(la.polygon) for la in wall.layers if len(la.polygon) >= 3])


def _to_lot_line_in(house: ResolvedModel) -> float | None:
    """The least distance from the garage's walls to a lot line, inches."""
    parcel = [p.xy_m for p in house.plan.project.site.parcel]
    walls = _garage_walls(house)[0]
    if len(parcel) < 3 or not walls:
        return None
    line = Polygon(parcel).exterior
    return min(_ring(wall).distance(line) for wall in walls) / M_PER_IN
