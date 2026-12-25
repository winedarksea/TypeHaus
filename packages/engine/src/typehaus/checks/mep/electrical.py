"""What the electrical checks share: what 210.52 counts as a receptacle, which room an element
is in, and which walls a cord may not pass through. No check is registered here.
"""

from __future__ import annotations

from typing import Any

from typehaus.checks.registry import CheckContext
from typehaus.model.enums import DeviceKind, Occupancy
from typehaus.resolve.room_lookup import axis_polygon, axis_ring

#: Every receptacle kind, whatever its voltage.
RECEPTACLE_KINDS = frozenset({DeviceKind.RECEPTACLE, DeviceKind.RECEPTACLE_GFCI,
                              DeviceKind.RECEPTACLE_240})
RECEPTACLE_KIND_VALUES = frozenset(kind.value for kind in RECEPTACLE_KINDS)
#: 210.52: a receptacle above 5 1/2 ft is not one of the required ones.
MAX_COUNTING_HEIGHT_M = 5.5 * 0.3048
#: 210.19 / 210.20 / 625.41: a continuous load is taken at 125%.
CONTINUOUS_FACTOR = 1.25

# 210.52(A)'s rooms; MEDIA is the family/recreation room.
HABITABLE = {Occupancy.BEDROOM, Occupancy.LIVING, Occupancy.KITCHEN, Occupancy.DINING,
             Occupancy.OFFICE, Occupancy.HOBBY, Occupancy.STUDY_CLOSET, Occupancy.MEDIA}


_RECEPTACLE_KINDS = {"receptacle", "gfci"}  # the 125V 15/20A devices 210.52 counts
# A 240V kind still counts if its *type* offers a 125V port — the combination 5-20R/6-20R
# device is one box with two receptacles in it, and the 5-20R half is a 210.52 receptacle
# like any other. (This is the DeviceKind precedent: the kind stays flat, the type
# differentiates.)
_COMBINATION_RECEPTACLE_KIND = "receptacle_240"


def counts_as_a_125v_receptacle(ctx: CheckContext, device) -> bool:
    device_type = next((t for t in ctx.plan.library.electrical_device_types
                        if t.tag == device.type_ref), None) if device.type_ref else None
    if device.kind.value in _RECEPTACLE_KINDS:
        return not getattr(device_type, "deadfront", False)
    if device.kind.value != _COMBINATION_RECEPTACLE_KIND:
        return False
    return device_type is not None and any(
        port.service.value == "power_120" for port in device_type.ports)


def counts_toward_210_52(ctx: CheckContext, device, *, height_limit: bool = True) -> bool:
    """A 125 V receptacle 210.52 may count as REQUIRED: not switched (``controlled_by``) and,
    with ``height_limit``, not more than 5 1/2 ft above the floor (the lead-in). (E) sets its
    own 6 1/2 ft and passes ``height_limit=False``. 210.8 GFCI scope uses the plain test."""
    if not counts_as_a_125v_receptacle(ctx, device) or getattr(device, "controlled_by", ()):
        return False
    mount = getattr(device, "mount", None)
    elevation = getattr(mount, "elevation", None)
    return not (height_limit and elevation is not None
                and elevation.meters > MAX_COUNTING_HEIGHT_M + 1e-9)


# How much of a cord path may lie inside a wall before it counts as PIERCING that wall. Not
# zero: a plan point sits on (or just inside) the face its device is mounted to.
_PIERCE_TOL_M = 1 * 0.0254
# How far outside a room's axis cell an UNHOSTED element may sit and still be in that room.
# A wall-hosted one never reads this: its own face says which side it is on.
_IN_ROOM_TOL_M = 0.5
# How far past its host face a wall-mounted device is probed for the room it faces.
_FACE_PROBE_M = 0.15


def rooms_by_storey(ctx) -> dict[str, list]:
    """Each storey's ``(room, axis polygon)`` pairs, the lookup :func:`room_of` reads."""
    rooms: dict[str, list] = {}
    for room in ctx.model.rooms:
        if len(axis_ring(room)) >= 3:
            rooms.setdefault(room.storey, []).append((room, axis_polygon(room)))
    return rooms


def room_of(model, device, point, storey_rooms, by_tag):
    """The room this element is in: authored if it says, else the room its host face looks
    into, else the axis cell covering (or nearest within tolerance of) its point.

    A tolerance alone is wrong on a thick exterior wall: a receptacle on its outer face sits
    inches off the room's axis cell and was counted indoors. ``getattr`` because the AFCI
    rule walks every circuit consumer, and they share no base promising ``room``.
    """
    authored = getattr(device, "room", None)
    if authored and authored in by_tag:
        return by_tag[authored]
    hosted = host_of(model, device)
    if hosted is not None:
        wall, attachment = hosted
        from shapely.geometry import Point

        from typehaus.resolve.wall_hosting import face_frame

        (x, y), _, (nx, ny) = face_frame(wall, attachment, None)
        probe = Point(x + nx * _FACE_PROBE_M, y + ny * _FACE_PROBE_M)
        return next((room for room, poly in storey_rooms if poly.covers(probe)), None)
    covering = [room for room, poly in storey_rooms if poly.covers(point)]
    if covering:
        return covering[0]
    near = [(poly.distance(point), room) for room, poly in storey_rooms]
    if near:
        distance, room = min(near, key=lambda pair: pair[0])
        if distance <= _IN_ROOM_TOL_M:
            return room
    return None


def host_of(model, element):
    """(wall, attachment) when ``element`` is wall-hosted on a resolved wall, else None."""
    attachment = getattr(getattr(element, "location", None), "attachment", None)
    wall = model.wall(attachment.wall_ref) if attachment is not None else None
    return None if wall is None else (wall, attachment)


def pierces_a_wall(point: Any, sink: Any, barrier: Any) -> bool:
    """True when a cord run straight from receptacle to sink would go THROUGH a wall.

    ** 210.8(A)'s 6 ft is a CORD PATH, not a plan-frame straight line. ** NEC 210.8 is
    explicit: the distance "shall be measured as the shortest path the supply cord of an appliance
    connected to the receptacle would follow WITHOUT PIERCING a floor, wall, ceiling, or
    fixed barrier." A receptacle in a bedroom 5'-4" from a vanity on the far side of the
    bathroom wall was being written up for a sink it cannot reach with a cord at all.

    Doors, doorways and windows are deliberately NOT barriers: the printed 2026 list is floor,
    wall, ceiling and fixed barrier only (the opening clause left the code before 2026), so
    ``wall_barrier`` punches every through opening out of its wall; a blind niche stays wall.

    The honest limit: when the straight line IS blocked, the real cord path is some longer
    way round, and this returns True rather than computing it. So the check can under-report
    a receptacle whose path around a doorway still comes in under 6 ft. Straight-line
    distance is only ever a LOWER bound on that path, so nothing here reports a distance it
    has not actually measured, which is the failure mode worth avoiding.
    """
    from shapely.geometry import LineString
    from shapely.ops import nearest_points

    if barrier is None or barrier.is_empty:
        return False
    # ``sink`` is a polygon, so the segment to test is the one to its NEAREST point — the
    # same point ``point.distance(sink)`` reports against.
    segment = LineString(nearest_points(point, sink))
    if not segment.intersects(barrier):
        return False
    inside = segment.intersection(barrier)
    return getattr(inside, "length", 0.0) > _PIERCE_TOL_M


def wall_barrier(ctx: CheckContext) -> dict[str, Any]:
    """Per storey, the wall footprints a cord may not pass through, openings punched out."""
    from shapely.geometry import LineString
    from shapely.ops import substring

    from typehaus.resolve.overlay import union_all

    axes: dict[str, tuple[Any, float, str]] = {}
    solids: dict[str, list[Any]] = {}
    for wall in ctx.model.walls:
        if len(wall.axis) < 2:
            continue
        axis = LineString(wall.axis)
        if axis.length <= 0:
            continue
        axes[wall.tag] = (axis, wall.thickness_m, wall.storey)
        solids.setdefault(wall.storey, []).append(
            axis.buffer(wall.thickness_m / 2.0, cap_style=2))
    holes: dict[str, list[Any]] = {}
    for opening in ctx.model.openings:
        host = getattr(opening, "host_wall", None)
        entry = axes.get(host) if isinstance(host, str) else None
        if entry is None:
            continue
        axis, thickness, storey = entry
        centre = getattr(opening, "center_along_m", None)
        width = getattr(opening, "width_m", None)
        if centre is None or not width or getattr(opening, "depth_m", None) is not None:
            continue
        lo = max(0.0, centre - width / 2.0)
        hi = min(axis.length, centre + width / 2.0)
        if hi - lo <= 0:
            continue
        # Buffered by the full thickness, not half: the hole has to reach past both faces
        # or a sliver of wall is left standing in the doorway.
        holes.setdefault(storey, []).append(
            substring(axis, lo, hi).buffer(thickness, cap_style=2))
    out: dict[str, Any] = {}
    for storey, parts in solids.items():
        solid = union_all(parts)
        cut = holes.get(storey)
        if cut:
            solid = solid.difference(union_all(cut))
        out[storey] = solid
    return out
