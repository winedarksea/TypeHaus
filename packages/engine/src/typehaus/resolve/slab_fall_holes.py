"""The mesh of a falling pour with voids (``resolve/slab_fall``): the net plan cut into
vertical strips of trapezoids, so no triangulator has to bridge a hole.

Float math only past the plan difference (Pyodide-safe).
"""

from __future__ import annotations

from itertools import pairwise
from typing import Any

from shapely.geometry import Polygon
from shapely.geometry.polygon import orient

from typehaus.resolve.geometry_ir import GMesh
from typehaus.resolve.overlay import difference, polygons, union_all

_Point = tuple[float, float]


def _snap(value: float) -> float:
    return round(value, 9)


def _net_rings(solid: Any) -> list[list[_Point]]:
    """Rings of outline less voids: shells counter-clockwise, holes clockwise."""
    net = difference(Polygon(solid.outline), union_all([Polygon(v) for v in solid.voids]))
    rings = []
    for part in polygons(net):
        part = orient(part, 1.0)
        for ring in (part.exterior, *part.interiors):
            rings.append([(_snap(x), _snap(y)) for x, y in ring.coords[:-1]])
    return rings


def _split_at_cuts(ring: list[_Point], cuts: list[float]) -> list[_Point]:
    out: list[_Point] = []
    for (ax, ay), (bx, by) in zip(ring, ring[1:] + ring[:1], strict=True):
        out.append((ax, ay))
        inside = [x for x in cuts if min(ax, bx) < x < max(ax, bx)]
        for x in sorted(inside, reverse=bx < ax):
            out.append((x, _snap(ay + (by - ay) * (x - ax) / (bx - ax))))
    return out


def holed_mesh(solid: Any) -> GMesh:
    """Top on the solid's plane, bottom its thickness below, walls round shells and holes."""
    plain = _net_rings(solid)
    cuts = sorted({x for ring in plain for x, _ in ring})
    rings = [_split_at_cuts(ring, cuts) for ring in plain]
    on_cut: dict[float, set[float]] = {x: set() for x in cuts}
    for ring in rings:
        for x, y in ring:
            on_cut[x].add(y)

    def between(x: float, low: float, high: float) -> list[_Point]:
        return [(x, y) for y in sorted(on_cut[x]) if low < y < high]

    edges = [edge for ring in rings for edge in zip(ring, ring[1:] + ring[:1], strict=True)]
    cells = []
    for x0, x1 in pairwise(cuts):
        # The edges spanning this strip, bottom to top; inside lies between each pair.
        spans = sorted((sorted(edge) for edge in edges
                        if sorted((edge[0][0], edge[1][0])) == [x0, x1]),
                       key=lambda e: e[0][1] + e[1][1])
        for (a, b), (d, c) in zip(spans[::2], spans[1::2], strict=True):
            cells.append([a, b, *between(x1, b[1], c[1]), c, d,
                          *reversed(between(x0, a[1], d[1]))])

    index: dict[_Point, int] = {}
    plan: list[_Point] = []

    def at(point: _Point) -> int:
        if point not in index:
            index[point] = len(plan)
            plan.append(point)
        return index[point]

    cap: list[tuple[int, int, int]] = []
    for cell in cells:
        loop = [p for i, p in enumerate(cell) if p != cell[i - 1]]
        centre = at((sum(p[0] for p in loop) / len(loop), sum(p[1] for p in loop) / len(loop)))
        cap.extend((centre, at(a), at(b)) for a, b in zip(loop, loop[1:] + loop[:1], strict=True))
    walls = []
    for ring in rings:
        # A vertical edge takes every point another cell put on its line.
        closed: list[_Point] = []
        for (ax, ay), (bx, by) in zip(ring, ring[1:] + ring[:1], strict=True):
            closed.append((ax, ay))
            if ax == bx:
                middle = between(ax, min(ay, by), max(ay, by))
                closed.extend(middle if by > ay else reversed(middle))
        walls.extend(zip(closed, closed[1:] + closed[:1], strict=True))
    sides = [(at(a), at(b)) for a, b in walls]

    count = len(plan)
    thickness = solid.z1_m - solid.z0_m
    top = [(x, y, solid.top_at(x, y)) for x, y in plan]
    positions = tuple(top) + tuple((x, y, z - thickness) for x, y, z in top)
    triangles = cap + [(a + count, c + count, b + count) for a, b, c in cap]
    for a, b in sides:
        triangles.extend(((a, b + count, b), (a, a + count, b + count)))
    return GMesh(positions=positions, triangles=tuple(triangles))
