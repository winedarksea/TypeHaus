"""The finished-grade surface: ``Site.grade`` at the buildings, falling through the stations.

What the ground sheet is draped on, what a plant stands on and what an escape well's rim
clears. ``site_earth.local_grade_elevation_m`` stays the reading for frost cover, burial and
exposure: it takes the lowest ground nearby, this gives the ground AT a point.

A fall profile (drop against distance from the nearest building, off every ``kind="grade"``
spot) carries the shape R401.3 asks for; each station's residual from it is spread by inverse
distance, so the surface reads every station exactly and the site grade at every wall. Past
the last station it holds. No survey is implied: these are design elevations.
"""

from __future__ import annotations

import math
from typing import Any

from shapely.geometry import LineString, Point, Polygon, box

from typehaus.resolve.geometry_ir import GMesh
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.overlay import difference, intersection, union_all
from typehaus.resolve.site_earth import earth_plane_void_rings, site_grade_elevation_m
from typehaus.resolve.solid_categories import is_pour_slab

_CELL_M = 1.0
_SAMPLE_M = 0.3
_EPS = 1e-6


class GroundSurface:
    """``z_at(x, y)``; flat at the site grade where no station says otherwise."""

    def __init__(self, grade: float, stations: list[tuple[float, float, float]],
                 buildings: Any | None) -> None:
        self.grade = grade
        self._buildings = buildings
        read = [(x, y, z, self._distance(x, y)) for x, y, z in stations]
        # A station inside a building is not open ground.
        read = [s for s in read if s[3] is None or s[3] > _EPS]
        by_distance: dict[float, list[float]] = {}
        for _x, _y, z, d in read:
            by_distance.setdefault(round(d or 0.0, 3), []).append(z)
        profile = [(d, sum(zs) / len(zs)) for d, zs in sorted(by_distance.items())]
        self._profile = profile if buildings is None else [(0.0, grade), *profile]
        self._residuals = [(x, y, z - self._fall(d)) for x, y, z, d in read]
        self._taper = min((d for *_xyz, d in read if d), default=0.0)
        self.flat = all(abs(z - grade) < _EPS for _x, _y, z, _d in read)

    def _distance(self, x: float, y: float) -> float | None:
        return None if self._buildings is None else self._buildings.distance(Point(x, y))

    def _fall(self, d: float | None) -> float:
        d = d or 0.0
        for (d0, z0), (d1, z1) in zip(self._profile, self._profile[1:], strict=False):
            if d <= d1:
                return z0 + (z1 - z0) * (d - d0) / (d1 - d0)
        return self._profile[-1][1]

    def z_at(self, x: float, y: float) -> float:
        if self.flat:
            return self.grade
        d = self._distance(x, y)
        total = weight = 0.0
        for sx, sy, residual in self._residuals:
            gap = (x - sx) ** 2 + (y - sy) ** 2
            if gap < _EPS:
                total, weight = residual, 1.0
                break
            total += residual / gap
            weight += 1.0 / gap
        near = 1.0 if d is None or self._taper <= 0.0 else min(1.0, d / self._taper)
        return self._fall(d) + near * total / weight

    def highest_along(self, ring: Any) -> float:
        """The highest ground against ``ring``, sampled along its edges."""
        edge = LineString([*ring, ring[0]])
        steps = max(1, math.ceil(edge.length / _SAMPLE_M))
        points = [*edge.coords, *(edge.interpolate(k / steps, normalized=True).coords[0]
                                  for k in range(steps))]
        return max(self.z_at(x, y) for x, y in points)


def ground_surface(model: ResolvedModel) -> GroundSurface:
    """Build after ``resolve_rooms``: a heated basement is told from an open court by its rooms."""
    grade = site_grade_elevation_m(model)
    stations = [(*spot.position.xy_m, spot.elevation.meters)
                for spot in model.plan.project.site.spot_elevations if spot.kind == "grade"]
    return GroundSurface(grade, stations, _buildings(model) if stations else None)


def _buildings(model: ResolvedModel) -> Any | None:
    """The enclosures out to their foundation walls' exterior faces."""
    from typehaus.resolve.building_enclosures import foundation_enclosures
    from typehaus.resolve.earthwork_outline import wall_body

    enclosures = foundation_enclosures(model)
    if not enclosures:
        return None
    reach = union_all(enclosures).buffer(0.01)
    bodies = [body for wall in model.walls
              if wall.is_foundation and reach.covers(LineString(wall.axis[:2]))
              and (body := wall_body(wall)) is not None]
    return union_all([*enclosures, *bodies])


def open_ground_along(model: ResolvedModel, line: LineString) -> list[LineString]:
    """The stretches of ``line`` that cross open ground: no building, excavation or slab."""
    grade = site_grade_elevation_m(model)
    voids = [Polygon(ring) for ring in earth_plane_void_rings(model)]
    voids += [Polygon(s.outline) for s in model.solids  # a walk stands a little proud of it
              if is_pour_slab(s.category) and s.z0_m <= grade <= s.z1_m]
    if (buildings := _buildings(model)) is not None:
        voids.append(buildings)
    open_line = difference(line, union_all(voids)) if voids else line
    return [part for part in getattr(open_line, "geoms", [open_line])
            if part.geom_type == "LineString" and part.length > _EPS]


def earth_sheet_mesh(model: ResolvedModel) -> GMesh | None:
    """The parcel less every excavation, draped on the surface; ``None`` where it is flat.

    An open surface, wound up. Cut on a grid into convex pieces, so it needs no constrained
    Delaunay (Pyodide's Shapely has none).
    """
    parcel = [point.xy_m for point in model.plan.project.site.parcel]
    if len(parcel) < 3:
        return None
    surface = ground_surface(model)
    if surface.flat:
        return None
    sheet = Polygon(parcel)
    voids = [Polygon(ring) for ring in earth_plane_void_rings(model)]
    if voids:
        sheet = difference(sheet, union_all(voids))
    positions: list[tuple[float, float, float]] = []
    index: dict[tuple[float, float], int] = {}
    triangles: list[tuple[int, int, int]] = []

    def vertex(x: float, y: float) -> int:
        key = (round(x, 5), round(y, 5))
        if key not in index:
            index[key] = len(positions)
            positions.append((x, y, surface.z_at(x, y)))
        return index[key]

    x0, y0, x1, y1 = sheet.bounds
    for cell in _cells(x0, y0, x1, y1):
        for ring in _convex_pieces(intersection(sheet, cell)):
            ids = [vertex(x, y) for x, y in ring]
            triangles += [(ids[0], b, c) for b, c in zip(ids[1:-1], ids[2:], strict=True)
                          if len({ids[0], b, c}) == 3]
    return GMesh(positions=tuple(positions), triangles=tuple(triangles))


def _cells(x0: float, y0: float, x1: float, y1: float) -> list[Polygon]:
    nx, ny = math.ceil((x1 - x0) / _CELL_M), math.ceil((y1 - y0) / _CELL_M)
    dx, dy = (x1 - x0) / nx, (y1 - y0) / ny
    return [box(x0 + i * dx, y0 + j * dy, x0 + (i + 1) * dx, y0 + (j + 1) * dy)
            for j in range(ny) for i in range(nx)]


def _polygons(geometry: Any) -> list[Polygon]:
    return [g for g in getattr(geometry, "geoms", [geometry])
            if g.geom_type == "Polygon" and g.area > _EPS]


def _convex_pieces(geometry: Any) -> list[list[tuple[float, float]]]:
    """CCW convex rings tiling ``geometry``: a piece with a notch or hole is cut into strips
    at its own vertices, each strip a trapezoid."""
    out = []
    for piece in _polygons(geometry):
        parts = [piece]
        if piece.interiors or piece.convex_hull.area - piece.area > _EPS:
            _x0, low, _x1, high = piece.bounds
            rings = [piece.exterior, *piece.interiors]
            xs = sorted({round(x, 6) for ring in rings for x, _y in ring.coords})
            parts = [part for a, b in zip(xs, xs[1:], strict=False)
                     for part in _polygons(intersection(piece, box(a, low - 1, b, high + 1)))]
        for part in parts:
            ring = list(part.exterior.coords)[:-1]
            out.append(ring if part.exterior.is_ccw else ring[::-1])
    return out
