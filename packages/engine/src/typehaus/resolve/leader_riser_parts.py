"""Bodies for a downspout's buried riser: the leader adapter, foot elbow and cleanout wye.

Proportions are ``library/drain_parts``; meshes are round (``resolve/duct_mesh``).
"""

from __future__ import annotations

import math

from typehaus.library.drain_parts import RISER_DRAIN_PARTS as PARTS
from typehaus.resolve.connector_geometry.mesh import combine_meshes
from typehaus.resolve.duct_mesh import Section, loft
from typehaus.resolve.geometry_ir import GMesh, Vec3
from typehaus.vec import add3, sub3

_UP: Vec3 = (0.0, 0.0, 1.0)


def _cylinder(origin: Vec3, axis: Vec3, radius: float, start: float, end: float) -> GMesh:
    section = Section(True, 2 * radius, 2 * radius)
    return loft(add3(origin, axis, start), axis, section, section, end - start)


def _socket(origin: Vec3, axis: Vec3, hub: float, at: float) -> GMesh:
    """The raised bead at a socket mouth, centred on ``at``."""
    half = PARTS.collar_length.meters / 2
    return _cylinder(origin, axis, hub + PARTS.collar_lip.meters, at - half, at + half)


def cleanout_wye(fitting: Vec3, cap: Vec3, diameter: float) -> tuple[GMesh, GMesh, GMesh]:
    """``(wye barrel, capped branch, plug)`` of a cleanout on a plumb riser.

    ``fitting`` is on the riser's axis where the branch leaves it; ``cap`` is the plug's
    centre, and the branch runs straight between them.
    """
    span = sub3(cap, fitting)
    length = math.sqrt(sum(c * c for c in span))
    axis: Vec3 = (span[0] / length, span[1] / length, span[2] / length)
    hub = diameter / 2 + PARTS.socket_wall.meters
    low, high = -PARTS.wye_below_dia * diameter, PARTS.wye_above_dia * diameter
    half_collar = PARTS.collar_length.meters / 2
    barrel = combine_meshes(_cylinder(fitting, _UP, hub, low, high),
                            _socket(fitting, _UP, hub, low + half_collar),
                            _socket(fitting, _UP, hub, high - half_collar))
    face = length - PARTS.plug_thickness.meters / 2
    seat = max(face - PARTS.cap_adapter_length.meters, 0.0)
    branch = combine_meshes(_cylinder(fitting, axis, hub, 0.0, face),
                            _cylinder(fitting, axis, hub + PARTS.collar_lip.meters, seat, face))
    top = length + PARTS.plug_thickness.meters / 2
    nut = Section(False, PARTS.nut_across.meters, PARTS.nut_across.meters)
    plug = combine_meshes(
        _cylinder(fitting, axis, PARTS.plug_dia * diameter / 2, face, top),
        loft(add3(fitting, axis, top), axis, nut, nut, PARTS.nut_height.meters))
    return barrel, branch, plug


def leader_adapter(x: float, y: float, z: float, half: tuple[float, float],
                   diameter: float) -> tuple[GMesh, float]:
    """``(rect-to-round (or reducing) adapter, the riser's top)`` under a leader ending at
    ``z``: a socket over the pipe, then a taper up to the leader's ``half`` extents. It
    stands wholly below the leader, so neither the leader nor the pipe pokes through it."""
    wall = PARTS.adapter_wall.meters
    hub = diameter + 2 * PARTS.socket_wall.meters
    low = Section(True, hub, hub)
    hx, hy = half
    # A round leader states equal half extents; a section is drawn square-cornered.
    top = Section(math.isclose(hx, hy), 2 * (hx + wall), 2 * (hy + wall))
    socket, taper = PARTS.adapter_socket.meters, PARTS.adapter_taper.meters
    foot = z - taper
    return (combine_meshes(loft((x, y, foot - socket), _UP, low, low, socket),
                           loft((x, y, foot), _UP, low, top, taper)), foot)


def foot_elbow(path: list[Vec3], diameter: float, steps: int = 6) -> list[Vec3]:
    """``path`` (the buried run, riser end first) begun with a long sweep up into the riser.

    Its first point becomes the sweep's top, plumb over the old one. A first leg too short
    for the radius is left square.
    """
    start, after = path[0], path[1]
    run = sub3(after, start)
    plan = math.hypot(run[0], run[1])
    radius = PARTS.elbow_radius_dia * diameter
    if plan <= radius:
        return path
    ux, uy = run[0] / plan, run[1] / plan
    fall = run[2] / plan
    bend = []
    for index in range(steps + 1):
        angle = math.pi / 2 * index / steps
        along = radius * (1.0 - math.cos(angle))
        bend.append((start[0] + ux * along, start[1] + uy * along,
                     start[2] + radius * (1.0 - math.sin(angle)) + fall * along))
    return [*bend, *path[1:]]
