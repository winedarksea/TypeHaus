"""Lays the finished basement (plan/storeys/basement_finish.py) over the unfinished one.

NOT ``# haus: editable``: the assembling logic. Services stay where the main house authors
them; whatever names RM-Basement is re-roomed by where it stands, and each room's lights
move to that room's switch.
"""

from __future__ import annotations

from math import hypot

from typehaus import DeviceKind, Occupancy, deg, inch, pt

from plan.storeys import basement, basement_bath, basement_finish

_REC = "RM-Basement"  # cinema and gym keep the unfinished room's tag
# (x0, y0, x1, y1) in inches; anywhere else is _REC.
_ROOMS = {
    "RM-B-Bedroom": ((0, 0, 136, 156),),
    "RM-B-Mech": ((136, 0, 222, 114.25),),
    "RM-B-Bath": ((158, 198, 246, 263.5),),
    "RM-B-Storage": ((0, 156, 264, 198), (0, 198, 246, 312)),
}
_SWITCH = {"RM-B-Bedroom": "ED-B-BED-SW", "RM-B-Mech": "ED-B-MECH-SW",
           "RM-B-Storage": "ED-B-STOR-SW", "RM-B-Bath": "ED-B-BATH-SW"}
# The unfinished room's light that would hang through the bath's wall.
_MOVED = {"ED-Bsmt-LT7": pt(inch(141), inch(214)), "AL-Basement": pt(inch(150), inch(134))}
# The rough-in takes its fixtures.
_SERVES = {
    "PR-B-RI-BATH-DRAIN": ("FX-B-Bath-LAV", "FX-B-Bath-SHOWER", "FX-B-Bath-WC"),
    "PR-B-RI-SHOWER-DRAIN": ("FX-B-Bath-SHOWER",),
    "PR-B-RI-WC-DRAIN": ("FX-B-Bath-WC",),
}
_SLEEVE_SERVES = {
    "SP-B-SLAB-RI-LAV": "FX-B-Bath-LAV",
    "SP-B-SLAB-RI-SHOWER": "FX-B-Bath-SHOWER",
    "SP-B-SLAB-RI-WC": "FX-B-Bath-WC",
}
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
        if element.tag in _MOVED:  # AL-Basement: R314.3, outside the bedroom door
            element = element.model_copy(update={"position": _MOVED[element.tag]})
        if element.tag == "ED-Bsmt-LT7":
            element = element.model_copy(update={"rotation": deg(90)})
        if element.tag in _SERVES:
            element = element.model_copy(update={"serves": _SERVES[element.tag]})
        if element.tag == "PR-B-RI-BATH-DRAIN":  # the stub carried up the wall to the lav's arm
            element = element.model_copy(update={
                "elevations": (inch(16.2), *element.elevations[1:])})
        if element.tag in _SLEEVE_SERVES:
            element = element.model_copy(update={"serves_fixture": _SLEEVE_SERVES[element.tag]})
        if element.tag == _REC:
            element = element.model_copy(update={
                "seed": pt(inch(260), inch(80)), "occupancy": Occupancy.MEDIA,
                "exposed_services": finish.ROOMS[0].exposed_services})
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
            *finish.ALARMS, *finish.DEVICES, *finish.FURNITURE,
            *basement_bath.FIXTURES, *basement_bath.PIPES, *basement_bath.STOPS,
            *basement_bath.DUCTS, *basement_bath.DEVICES]
