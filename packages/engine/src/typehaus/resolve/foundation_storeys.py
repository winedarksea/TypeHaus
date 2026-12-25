"""Storeys that hold only foundation: a slab house's frost walls drawn on a level of their own.

Such a storey is a datum for concrete, not a floor of the building, so a rule that counts
storeys leaves it out. Answered from positive evidence: only foundation walls and footings
stand on it, no wall is tall enough to hold a basement, and nothing says one is there anyway:
no room, framed floor or stair, no slab at the walls' feet, nothing placed. A basement
built too low is still a storey.
"""

from __future__ import annotations

from typehaus.quantities import inch
from typehaus.resolve.model import ResolvedModel, ResolvedWall
from typehaus.resolve.solid_categories import is_pour_slab

#: The least ceiling the code allows a basement holding no habitable space (R305 as amended:
#: ``docs/code-notes/mn-irc-2018-cape-paraphrase.md``). A lower foundation wall stands round a
#: crawl space or plain ground; a taller one may be an unfinished basement.
_BASEMENT_WALL_M = inch(80).meters


def too_low_for_basement(wall: ResolvedWall) -> bool:
    return wall.is_foundation and wall.z1_m - wall.z0_m < _BASEMENT_WALL_M


def foundation_only_storeys(model: ResolvedModel) -> frozenset[str]:
    """Tags of the storeys that carry nothing but a low foundation."""
    walls: dict[str, list[ResolvedWall]] = {}
    for wall in model.walls:
        walls.setdefault(wall.storey, []).append(wall)
    occupied = {item.storey for item in (*model.rooms, *model.floors, *model.stairs,
                                         *model.canvas_objects)}
    occupied |= {solid.storey for solid in model.solids if is_pour_slab(solid.category)
                 and any(solid.z1_m < (w.z0_m + w.z1_m) / 2.0
                         for w in walls.get(solid.storey, ()))}
    return frozenset(tag for tag, here in walls.items()
                     if tag not in occupied and all(too_low_for_basement(w) for w in here))
