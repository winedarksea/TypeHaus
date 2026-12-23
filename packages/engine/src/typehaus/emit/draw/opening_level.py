"""The floor an opening's heights are measured from, and what a sheet calls it."""

from __future__ import annotations

from typehaus.emit.draw.view_titles import storey_name
from typehaus.resolve.compass import facade_name
from typehaus.resolve.model import ResolvedModel, ResolvedRoom
from typehaus.resolve.room_floor import floor_fall_at, room_floor_elevation
from typehaus.resolve.room_lookup import opening_rooms
from typehaus.resolve.shape_cache import ring_centroid

COMPASS_WORDS = {"N": "north", "E": "east", "S": "south", "W": "west"}


def opening_level(model: ResolvedModel, opening) -> tuple[str, float] | None:
    """``("Main floor", 0.0)``: a storey's datum; a garage's own floor for its outside openings,
    whose slab stands off the framing the storey is named at."""
    wall = model.wall(opening.host_wall)
    storey = model.plan.storey(getattr(wall, "storey", "") or "")
    if wall is None or storey is None:
        return None
    rooms = [room for room in opening_rooms(model, opening) if room is not None]
    if rooms and all(room.occupancy == "garage" for room in rooms):
        return garage_floor(model, rooms[0])
    return storey_name(storey.tag), storey.elevation.meters


def garage_floor(model: ResolvedModel, room: ResolvedRoom) -> tuple[str, float]:
    """A garage floor and its elevation, metres: a falling one at its low edge, as poured."""
    at = ring_centroid(tuple(room.clear_face))
    top = room_floor_elevation(model, room)
    low = floor_fall_at(model, room, at.x, at.y, frame_hung=True)
    if abs(low) < 1e-6:
        return "Garage floor", top
    here = floor_fall_at(model, room, at.x, at.y)
    down = (here - floor_fall_at(model, room, at.x + 0.1, at.y),
            here - floor_fall_at(model, room, at.x, at.y + 0.1))
    side = COMPASS_WORDS[facade_name(down, model.plan.project.site)]
    return f"Garage floor at its low {side} edge", top + low
