"""Closed, outward-wound mesh pieces a spiral kit is built from, in project metres."""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence

from typehaus.resolve.connector_geometry.mesh import combine_meshes
from typehaus.resolve.geometry import circle_outline
from typehaus.resolve.geometry_ir import GMesh, Vec3

__all__ = ["FACETS", "bar", "combine_meshes", "cylinder", "hull_prism", "revolve", "tube"]

Point2 = tuple[float, float]
#: Facets of every turned part. The column and what sleeves it share them, so they meet.
FACETS = 24


def revolve(center: Point2, profile: Sequence[Point2], *, closed: bool) -> GMesh:
    """Turn a (radius, z) profile, counter-clockwise round its section, about ``center``.

    An open profile starts and ends on the axis (radius 0); a closed one is a sleeve.
    """
    positions: list[Vec3] = []
    rings: list[list[int]] = []
    for radius, z in profile:
        start = len(positions)
        ring = circle_outline(center, radius, FACETS) if radius > 0 else [center]
        positions.extend((x, y, z) for x, y in ring)
        rings.append([start + (i if radius > 0 else 0) for i in range(FACETS)])
    pairs = list(zip(rings, rings[1:], strict=False))
    if closed:
        pairs.append((rings[-1], rings[0]))
    triangles = []
    for lo, hi in pairs:
        for i in range(FACETS):
            j = (i + 1) % FACETS
            if lo[i] != lo[j]:
                triangles.append((lo[i], lo[j], hi[j]))
            if hi[i] != hi[j]:
                triangles.append((lo[i], hi[j], hi[i]))
    return GMesh(positions=tuple(positions), triangles=tuple(triangles))


def tube(center: Point2, inner: float, outer: float, z0: float, z1: float) -> GMesh:
    return revolve(center, ((inner, z0), (outer, z0), (outer, z1), (inner, z1)), closed=True)


def cylinder(center: Point2, radius: float, z0: float, top: float | Callable[[Point2], float],
             facets: int) -> GMesh:
    """A round bar standing on ``z0``; a callable ``top`` cuts it to a sloped plane."""
    ring = circle_outline(center, radius, facets)
    height = top if callable(top) else lambda _point: top
    positions = ([(x, y, z0) for x, y in ring] + [(*p, height(p)) for p in ring])
    n = facets
    triangles = [(0, i + 1, i) for i in range(1, n - 1)]
    triangles += [(n, n + i, n + i + 1) for i in range(1, n - 1)]
    for i in range(n):
        j = (i + 1) % n
        triangles += [(i, j, n + j), (i, n + j, n + i)]
    return GMesh(positions=tuple(positions), triangles=tuple(triangles))


def hull_prism(lower: Sequence[Vec3], upper: Sequence[Vec3]) -> GMesh:
    """A box between two matching counter-clockwise quads (seen from above).

    Corners that coincide collapse, so a wedge tapering to an edge stays closed.
    """
    n = len(lower)
    points = [*lower, *upper]
    index, positions = [], []
    for point in points:
        found = next((i for i, seen in enumerate(positions) if math.dist(seen, point) < 1e-9),
                     None)
        if found is None:
            found = len(positions)
            positions.append(point)
        index.append(found)
    faces = [(0, i + 1, i) for i in range(1, n - 1)]
    faces += [(n, n + i, n + i + 1) for i in range(1, n - 1)]
    for i in range(n):
        j = (i + 1) % n
        faces += [(i, j, n + j), (i, n + j, n + i)]
    triangles = [tuple(index[k] for k in face) for face in faces]
    return GMesh(positions=tuple(positions),
                 triangles=tuple(t for t in triangles if len(set(t)) == 3))


def bar(a: Point2, b: Point2, width: float, z0: float, z1: float) -> GMesh:
    """A level rectangular bar centred on ``a``-``b``."""
    length = math.dist(a, b)
    nx, ny = -(b[1] - a[1]) / length * width / 2, (b[0] - a[0]) / length * width / 2
    ring = ((a[0] - nx, a[1] - ny), (b[0] - nx, b[1] - ny), (b[0] + nx, b[1] + ny),
            (a[0] + nx, a[1] + ny))
    return hull_prism([(*p, z0) for p in ring], [(*p, z1) for p in ring])
