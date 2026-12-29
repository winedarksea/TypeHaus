"""A folding treadmill: belt deck between foot rails, motor hood, uprights, handrails, console.

Local frame as every builder, with the console end at ``+y`` (the object's back). Drawn unfolded,
the position it has to clear. No product is specified, so the proportions are illustrative: joints
are read on a 34 x 72 x 55 inch envelope and scaled to the declared box.
"""

from __future__ import annotations

from collections.abc import Sequence

from typehaus.model.placeable_symbols._families import Geometry
from typehaus.model.placeable_symbols._frame import DETAIL_WEIGHT, Part, box, line, rect
from typehaus.model.placeable_symbols._mesh import mesh_part, outward, scale_part
from typehaus.model.placeable_symbols._plant_primitives import slender_segment

WIDTH, DEPTH, HEIGHT = 34.0, 72.0, 55.0  # the envelope every number below is read on, inches
FRAME, SHELL, BELT = "metal-black", "eg4-charcoal", "driver-black"
TRIM, STEEL = "plastic-gray", "metal"
# (depth, height) sections, swept across the width.
HOOD = ((20, 2), (36, 2), (36, 8), (33, 11.5), (28, 12.5), (23, 11.5), (20, 8.5))
END_CAP = ((-36, 3), (-35, 1.8), (-31, 1.8), (-31, 8.2), (-34.5, 8.2), (-36, 6.5))
CONSOLE = ((28, 43.5), (31.5, 42.5), (36, 54), (33, 55))
# The console face the runner sees: its foot, its head, and the unit normal out of it.
FACE_FOOT, FACE_HEAD, FACE_OUT = (28.0, 43.5), (33.0, 55.0), (-0.917, 0.399)


def _sweep_x(section: Sequence[tuple[float, float]], x0: float, x1: float, color: str) -> Part:
    """A convex (y, z) section extruded from ``x0`` to ``x1``."""
    count = len(section)
    positions = [(x, y, z) for x in (x0, x1) for y, z in section]
    triangles = []
    for i in range(count):
        j = (i + 1) % count
        triangles += [(i, j, j + count), (i, j + count, i + count)]
    for i in range(1, count - 1):
        triangles += [(0, i + 1, i), (count, count + i, count + i + 1)]
    return mesh_part(positions, outward(positions, triangles), color)


def _on_face(x0: float, x1: float, low: float, high: float, proud: float, color: str) -> Part:
    """A plate standing ``proud`` of the console face, ``low`` to ``high`` of the way up it."""
    at = [tuple(a + (b - a) * t for a, b in zip(FACE_FOOT, FACE_HEAD, strict=True))
          for t in (low, high)]
    out = [(y + FACE_OUT[0] * proud, z + FACE_OUT[1] * proud) for y, z in at]
    return _sweep_x((at[0], at[1], out[1], out[0]), x0, x1, color)


def _parts() -> list[Part]:
    parts = [
        box(0, -5.5, 3.5, 6.8, 22, 55, FRAME),      # deck board and cross-members
        box(0, -5.5, 6.8, 7.8, 20, 55, BELT),
        slender_segment((-10, -33, 5.6), (10, -33, 5.6), 2.2, BELT),  # belt round the rear roller
        _sweep_x(HOOD, -15, 15, SHELL),
        box(0, 27.5, 12.4, 12.7, 16, 4, STEEL),     # badge strip on the hood
        _sweep_x(CONSOLE, -14, 14, SHELL),
        _on_face(-8, 8, 0.36, 0.90, 0.3, "screen"),
        _on_face(-11, 11, 0.08, 0.27, 0.2, TRIM),   # button strip
        _on_face(-1.2, 1.2, 0.11, 0.24, 0.8, "disposal-reset"),  # safety key
        slender_segment((-14.8, 28.5, 40), (14.8, 28.5, 40), 0.9, FRAME),
    ]
    for side in (-1, 1):
        low, high = sorted((side * 10.2, side * 15))
        parts += [
            box(side * 12.6, -5.5, 2.5, 7.4, 4.8, 55, FRAME),  # side rail
            box(side * 12.6, -5, 7.4, 8.6, 4.4, 52, TRIM),     # foot rail
            _sweep_x(END_CAP, low, high, SHELL),
            slender_segment((side * 12.5, -33, 0), (side * 12.5, -33, 2.6), 1.3, BELT),  # foot
            slender_segment((side * 13.5, 33, 2), (side * 15.6, 33, 2), 2.0, BELT),  # wheel
            slender_segment((side * 14.8, 25, 7), (side * 14.8, 31.5, 46), 1.35, STEEL),
            slender_segment((side * 15.2, 29.7, 35.5), (side * 15.6, 20, 37.5), 0.9, FRAME),
            slender_segment((side * 15.6, 20, 37.5), (side * 15.6, 11, 37.5), 1.25, BELT),  # grip
        ]
    return parts


def treadmill(width: float, depth: float, height: float) -> Geometry:
    """Plan: deck, belt, motor hood, console and handrails. Model: the unfolded machine."""
    sx, sy, sz = width / WIDTH, depth / DEPTH, height / HEIGHT
    strokes = [
        rect(0, -5.5 * sy, 30 * sx, 61 * sy),
        rect(0, -5.5 * sy, 20 * sx, 55 * sy, fill=TRIM, weight=DETAIL_WEIGHT),
        rect(0, 28 * sy, 30 * sx, 16 * sy, fill=TRIM),
        rect(0, 31.5 * sy, 28 * sx, 7 * sy, weight=DETAIL_WEIGHT),
        *(line((side * 15.6 * sx, 29.7 * sy), (side * 15.6 * sx, 11 * sy))
          for side in (-1, 1)),
    ]
    return tuple(strokes), tuple(scale_part(part, (sx, sy, sz)) for part in _parts())
