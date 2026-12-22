"""Doors and windows in the walls a section looks at, light behind the cut."""

from __future__ import annotations

import math

from typehaus.emit.draw.lineweights import FAINT
from typehaus.emit.draw.scene import IRNode, Polyline
from typehaus.quantities import M_PER_IN
from typehaus.resolve.geometry_slice import CutPlane, ring_intervals
from typehaus.resolve.model import ResolvedModel

BEYOND_LAYER = "A-WALL-BEYD"
_CASING_IN = 2.0
_ON_FACE_M = 3.0 * M_PER_IN


def openings_beyond(model: ResolvedModel, plane: CutPlane) -> list[IRNode]:
    """Each opening in the far wall of a room the cut crosses, inside the crossed span.

    An ``x`` cut looks toward +y and a ``y`` cut toward -x, so the drawing is never mirrored.
    """
    walls = {wall.tag: wall for wall in model.walls}
    along, across = (0, 1) if plane.axis == "x" else (1, 0)
    ahead = 1.0 if plane.axis == "x" else -1.0
    out: list[IRNode] = []
    drawn: set[str] = set()
    for room in model.rooms:
        spans = ring_intervals(tuple(room.clear_face), plane)
        for opening in model.openings if spans else ():
            wall = walls.get(opening.host_wall)
            if wall is None or wall.storey != room.storey or opening.uid in drawn \
                    or opening.kind == "rough_opening":
                continue
            (a, b) = wall.axis
            length = math.dist(a, b)
            depth = (a[across] - plane.station_m) * ahead
            if length < 1e-6 or abs(a[across] - b[across]) > 0.01 \
                    or depth < wall.thickness_m / 2.0 \
                    or not _faces(room.clear_face, wall, a[across], across):
                continue
            way = (b[along] - a[along]) / length
            middle = a[along] + way * opening.center_along_m
            lo, hi = middle - opening.width_m / 2.0, middle + opening.width_m / 2.0
            if not any(u0 <= lo and hi <= u1 for u0, u1 in spans):
                continue
            drawn.add(opening.uid)
            z0 = wall.base_ref_z_m + opening.sill_m
            out += _frame(lo, hi, z0, z0 + opening.height_m, opening.is_door)
    return out


def _faces(ring, wall, at: float, across: int) -> bool:
    """Whether the room's clear face runs along this wall."""
    reach = wall.thickness_m / 2.0 + _ON_FACE_M
    return any(abs(p[across] - q[across]) < 0.01 and abs(p[across] - at) < reach
               for p, q in zip(ring, (*ring[1:], ring[0]), strict=True))


def _frame(u0: float, u1: float, z0: float, z1: float, door: bool) -> list[IRNode]:
    u0, u1, z0, z1 = (v / M_PER_IN for v in (u0, u1, z0, z1))
    c = _CASING_IN
    foot = z0 if door else z0 + c
    rings = (((u0, z0), (u1, z0), (u1, z1), (u0, z1)),
             ((u0 + c, foot), (u1 - c, foot), (u1 - c, z1 - c), (u0 + c, z1 - c)))
    return [Polyline(points=ring, layer=BEYOND_LAYER, closed=True, lineweight=FAINT)
            for ring in rings]
