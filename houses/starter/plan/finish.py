"""Lays the finished basement (plan/storeys/basement_finish.py) over the unfinished one.

NOT ``# haus: editable``: the assembling logic. Services stay where the main house authors
them; whatever names RM-Basement is re-roomed by where it stands, and each room's lights
move to that room's switch.
"""

from __future__ import annotations

from math import hypot

from typehaus import DeviceKind, Occupancy, inch, pt

from plan.storeys import basement, basement_finish

_REC = "RM-Basement"  # cinema and gym keep the unfinished room's tag
# (x0, y0, x1, y1) in inches; anywhere else is _REC.
_ROOMS = {
    "RM-B-Bedroom": ((0, 0, 112, 156),),
    "RM-B-Mech": ((112, 0, 208.5, 114.25),),
    "RM-B-Storage": ((0, 156, 264, 198), (0, 198, 206, 312)),
}
_SWITCH = {"RM-B-Bedroom": "ED-B-BED-SW", "RM-B-Mech": "ED-B-MECH-SW",
           "RM-B-Storage": "ED-B-STOR-SW"}
_IN = 0.0254
_OFF_WALL = 14.0  # inches: past a foundation wall's face from its node line


def _room_at(x: float, y: float) -> str:
    return next((tag for tag, boxes in _ROOMS.items()
                 if any(x0 <= x < x1 and y0 <= y < y1 for x0, y0, x1, y1 in boxes)), _REC)


def _point(element, nodes: dict, walls: dict) -> tuple[float, float] | None:
    """Plan inches: the authored point, or the wall attachment's side of its station."""
    if getattr(element, "position", None) is not None:
        x, y = element.position.xy_m
        return x / _IN, y / _IN
    location = getattr(element, "location", None)
    if location is None:
        return None
    attached = location.attachment
    wall = walls[attached.wall_ref]
    (ax, ay), (bx, by) = (nodes[n].position.xy_m for n in (wall.start_node, wall.end_node))
    length = hypot(bx - ax, by - ay)
    dx, dy = (bx - ax) / length, (by - ay) / length
    side = 1 if attached.face == "left" else -1
    s = attached.distance_from_start.meters / _IN
    return (ax / _IN + s * dx - side * _OFF_WALL * dy, ay / _IN + s * dy + side * _OFF_WALL * dx)


def finish_basement(elements: list) -> list:
    """The basement's elements with the finish laid over them."""
    finish = basement_finish
    nodes = {n.tag: n for n in (*basement.NODES, *finish.NODES)}
    walls = {w.tag: w for w in (*basement.WALLS, *finish.WALLS)}
    out = []
    for element in elements:
        if element.tag == _REC:
            element = element.model_copy(update={
                "seed": pt(inch(260), inch(80)), "occupancy": Occupancy.MEDIA,
                "exposed_services": finish.ROOMS[0].exposed_services})
        elif element.tag == "AL-Basement":
            # R314.3: outside the bedroom door, not at the big room's seed.
            element = element.model_copy(update={
                "position": pt(inch(150), inch(134))})
        elif getattr(element, "room", None) == _REC and (at := _point(element, nodes, walls)):
            room = _room_at(*at)
            if room != _REC:
                update = {"room": room}
                if getattr(element, "kind", None) == DeviceKind.LIGHT:
                    update["controlled_by"] = (_SWITCH[room],)
                element = element.model_copy(update=update)
        if _REC in (getattr(element, "zone_rooms", None) or ()):
            element = element.model_copy(update={
                "zone_rooms": (*element.zone_rooms, *_ROOMS)})
        out.append(element)
    return [*out, *finish.NODES, *finish.WALLS, *finish.OPENINGS, *finish.ROOMS,
            *finish.ALARMS, *finish.DEVICES, *finish.FURNITURE]
