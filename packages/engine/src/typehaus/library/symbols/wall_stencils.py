"""Painted wall stencils: a fluted column and a folk crest, one film of paint on a wall face.

Each shape is a template in its own units, scaled into the type's W x H; the footprint depth is
the drawn film. A type names its paint through ``material_refs``. ``template_rings`` is also
what a full-size cutting template is written from.
"""

from __future__ import annotations

import re
from collections.abc import Sequence

from typehaus.model.placeable_symbols._families import Geometry
from typehaus.model.placeable_symbols._frame import DETAIL_WEIGHT, Part, Point, rect
from typehaus.model.placeable_symbols._mesh import mesh_part, outward
from typehaus.model.placeable_symbols.registry import register_symbol
from typehaus.triangulation import planar_ring_triangles

FINISH = "painted-finish"
CURVE_STEPS = 8

# SVG path data, y down. The column is in inches: capital, four flutes, plinth.
_COLUMN = """
M-5 0H5V1.25H-5Z M-4.75 1.75H4.75L3.5 3.75H-3.5Z M-3.875 4.25H3.875V5.5H-3.875Z
M-3.625 6H-2.375V66H-3.625Z M-1.625 6H-.375V66H-1.625Z
M.375 6H1.625V66H.375Z M2.375 6H3.625V66H2.375Z
M-3.875 66.5H3.875V67.5H-3.875Z M-3.5 68H3.5L4.5 69.5H-4.5Z M-5 70H5V72H-5Z
"""
# The crest's left half is mirrored. Dots are (x, y, radius).
_CREST_HALF = """
M-3 11C-22 27 -32 -11 -51 -3C-63 2 -54 17 -46 10C-41 5 -49 1 -50 6Q-51 10 -54 6
C-54 -3 -39 -2 -42 10C-45 23 -67 15 -61 0C-56 -13 -39 -11 -30 -3Q-10 15 -3 11Z
M-58 -5Q-66 -19 -79 -12Q-72 -1 -58 -5Z M-41 -12Q-46 -22 -57 -19Q-52 -10 -41 -12Z
M-64 2Q-73 -3 -84 8Q-69 12 -64 2Z M-33 7Q-42 11 -36 20Q-29 15 -33 7Z
M-20 -1Q-35 -5 -34 -18Q-20 -16 -20 -1Z M-2 8Q-16 6 -17 -11Q-5 -7 -2 8Z
"""
_CREST_CENTRE = "M0 -4Q-11 -10 0 -23Q11 -10 0 -4Z"
_CREST_DOTS = ((-67.0, 14.0, 2.6), (67.0, 14.0, 2.6), (0.0, 16.0, 3.5))
_KAPPA = 0.5522847498

Ring = tuple[Point, ...]


def _rings(path: str) -> list[Ring]:
    """Flatten absolute M/H/V/L/Q/C/Z path data; each subpath is one closed ring."""
    rings: list[Ring] = []
    ring: list[Point] = []
    for command, body in re.findall(r"([MHVLQCZ])([^MHVLQCZ]*)", path):
        n = [float(value) for value in re.findall(r"-?\d*\.?\d+", body)]
        if command == "Z":
            rings.append(tuple(ring[:-1] if ring[0] == ring[-1] else ring))
        elif command == "M":
            ring = [(n[0], n[1])]
        elif command in "HV":
            x, y = ring[-1]
            ring.append((n[0], y) if command == "H" else (x, n[0]))
        elif command == "L":
            ring.append((n[0], n[1]))
        else:
            points = [ring[-1], *zip(n[::2], n[1::2], strict=True)]
            ring += [_bezier(points, step / CURVE_STEPS) for step in range(1, CURVE_STEPS + 1)]
    return rings


def _bezier(points: Sequence[Point], t: float) -> Point:
    while len(points) > 1:
        points = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                  for a, b in zip(points, points[1:], strict=False)]
    return points[0]


def _dot(x: float, y: float, r: float) -> str:
    k = r * _KAPPA
    return (f"M{x + r} {y}C{x + r} {y + k} {x + k} {y + r} {x} {y + r}"
            f"C{x - k} {y + r} {x - r} {y + k} {x - r} {y}"
            f"C{x - r} {y - k} {x - k} {y - r} {x} {y - r}"
            f"C{x + k} {y - r} {x + r} {y - k} {x + r} {y}Z")


def template_rings(name: str, length: float = 72.0) -> list[Ring]:
    """The template's closed shapes with its top-left corner at the origin, y down.

    A column's ``length`` runs its flutes out; the capital and plinth keep their shape.
    """
    if name == "column":
        extra = length - 72.0
        rings = [tuple((x, y + extra if y > 36 else y) for x, y in ring)
                 for ring in _rings(_COLUMN)]
    else:
        half = _rings(_CREST_HALF)
        rings = [*half, *(tuple((-x, y) for x, y in ring) for ring in half),
                 *_rings(_CREST_CENTRE + "".join(_dot(*dot) for dot in _CREST_DOTS))]
    left = min(x for ring in rings for x, _ in ring)
    top = min(y for ring in rings for _, y in ring)
    return [tuple((x - left, y - top) for x, y in ring) for ring in rings]


def _film(ring: Ring, depth: float) -> Part:
    """One shape as a closed plate through the footprint depth."""
    count = len(ring)
    positions = [(x, y, z) for y in (-depth / 2, depth / 2) for x, z in ring]
    front = planar_ring_triangles(positions[:count])
    triangles = [*front, *((a + count, c + count, b + count) for a, b, c in front)]
    # The front cap runs i -> j along the ring, so each side runs j -> i.
    for i in range(count):
        j = (i + 1) % count
        triangles += [(j, i, i + count), (j, i + count, j + count)]
    return mesh_part(positions, outward(positions, triangles), FINISH)


def _stencil(name: str, width: float, depth: float, height: float) -> Geometry:
    # The column template is 10 wide, so its length follows the type's own proportion.
    rings = template_rings(name, 10 * height / width)
    span_x = max(x for ring in rings for x, _ in ring)
    span_y = max(y for ring in rings for _, y in ring)
    placed = [tuple(((x / span_x - 0.5) * width, (1 - y / span_y) * height) for x, y in ring)
              for ring in rings]
    return ((rect(0, 0, width, depth, weight=DETAIL_WEIGHT, fill=FINISH),),
            tuple(_film(ring, depth) for ring in placed))


@register_symbol("stencil-fluted-column")
def fluted_column(width: float, depth: float, height: float) -> Geometry:
    return _stencil("column", width, depth, height)


@register_symbol("stencil-folk-crest")
def folk_crest(width: float, depth: float, height: float) -> Geometry:
    return _stencil("crest", width, depth, height)
