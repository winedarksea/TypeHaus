"""A placeable's references that name nothing: its catalog type and its room."""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from typehaus.findings import Finding
from typehaus.model.plan import PlanModel
from typehaus.model.spatial import Room
from typehaus.resolve.unknown_names import unknown_name


def unknown_type_finding(plan: PlanModel, item: Any, storey: str,
                         collections: Iterable[str]) -> Finding:
    """``item.type_ref`` is in none of the library ``collections`` its kind picks from."""
    known = [entry.tag for name in collections for entry in getattr(plan.library, name)]
    return unknown_name("integrity.unknown_placeable_type", item, storey, "type", item.type_ref,
                        known, "it has no product behind it")


def unknown_room_finding(plan: PlanModel, item: Any, storey: str) -> Finding | None:
    """An ERROR when ``item.room`` is no Room on any storey; a Room elsewhere is a mismatch."""
    room = getattr(item, "room", None)
    if room is None:
        return None
    rooms = {element.tag for element in plan.instances_of(Room)}
    if room in rooms:
        return None
    here = [element.tag for element in plan.storey_elements(storey)
            if element.element_kind == "Room"]
    return unknown_name("integrity.unknown_room", item, storey, "room", room, here or rooms,
                        "it is filed under the room it stands in, if any")
