"""Which rooms are saunas: the ones a sauna heater stands in (``EquipmentKind.SAUNA_HEATER``).

A sauna is a bathroom or a utility room by occupancy, and a tag is only its name, so the heater
is the fact that says so.
"""

from __future__ import annotations

from typehaus.model.enums import EquipmentKind
from typehaus.resolve.model import ResolvedModel, ResolvedRoom, ResolvedWall
from typehaus.resolve.room_lookup import room_owning
from typehaus.resolve.room_walls import bounding_walls


def sauna_rooms(model: ResolvedModel) -> list[ResolvedRoom]:
    """Every room holding a sauna heater, by the heater's ``room`` or else where it stands."""
    heaters = {el.uid: el for el in model.plan.elements_of_kind("Equipment")
               if el.kind is EquipmentKind.SAUNA_HEATER}
    if not heaters:
        return []
    found: set[str] = set()
    for obj in model.canvas_objects:
        if obj.uid in heaters:
            standing = room_owning(model, obj.storey, obj.position)
            found.add(obj.room or (standing.tag if standing is not None else ""))
    return [room for room in model.rooms if room.tag in found]


def sauna_walls(model: ResolvedModel) -> list[ResolvedWall]:
    """The walls round every sauna, in ``model.walls`` order."""
    round_it = {wall.uid for room in sauna_rooms(model) for wall, _ in bounding_walls(model, room)}
    return [wall for wall in model.walls if wall.uid in round_it]
