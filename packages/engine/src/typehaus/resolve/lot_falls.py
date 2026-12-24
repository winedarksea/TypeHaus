"""How the ground falls away from each building in its first ten feet (R401.3).

The checks grade these and C-101 draws them, so the sheet shows an arrow for every fall that is
graded. A fall is measured from the nearest foundation enclosure: a point between two buildings
cannot slope away from both, and the nearer foundation is what a grading plan names.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from shapely.geometry import Point

BAND_M = 10.0 * 0.3048
_MIN_RUN_M = 1e-3   #: a surface reaching less than this away from the wall has no slope

XY = tuple[float, float]


@dataclass(frozen=True)
class SpotFall:
    """A spot elevation in the band: ``fall_m`` below average grade."""

    spot: Any
    enclosure: Any
    foot: XY    #: nearest point on the foundation ring
    at: XY
    distance_m: float
    fall_m: float

    @property
    def slope(self) -> float:
        return self.fall_m / self.distance_m


@dataclass(frozen=True)
class PavingFall:
    """An ``ImperviousSurface`` in the band, from its vertex nearest the wall to its farthest."""

    surface: Any
    near: XY
    far: XY
    run_m: float
    drop_m: float

    @property
    def slope(self) -> float:
        return self.drop_m / self.run_m


def _nearest(enclosures: Sequence[Any], points: Sequence[XY]) -> Any:
    return min(enclosures, key=lambda e: min(e.exterior.distance(Point(p)) for p in points))


def spot_falls(site: Any, enclosures: Sequence[Any]) -> list[SpotFall]:
    """Each spot elevation outside every enclosure and within ten feet of one."""
    out = []
    for spot in site.spot_elevations if site.grade is not None and enclosures else ():
        at = spot.position.xy_m
        point = Point(at)
        if any(enclosure.covers(point) for enclosure in enclosures):
            continue
        enclosure = _nearest(enclosures, [at])
        ring = enclosure.exterior
        distance = ring.distance(point)
        if not 1e-6 < distance <= BAND_M + 1e-9:
            continue
        foot = ring.interpolate(ring.project(point))
        out.append(SpotFall(spot, enclosure, (foot.x, foot.y), at, distance,
                            site.grade.meters - spot.elevation.meters))
    return out


def paving_falls(site: Any, enclosures: Sequence[Any]) -> list[PavingFall]:
    """Each impervious surface that starts within ten feet of an enclosure.

    One enclosure a surface, the one a vertex comes closest to: a run measured off two rings
    at once would compare reaches that share no origin.
    """
    out = []
    for surface in site.impervious_surfaces if enclosures else ():
        points = [p.xy_m for p in surface.outline]
        if len(points) < 2:
            continue
        ring = _nearest(enclosures, points).exterior
        away = [ring.distance(Point(p)) for p in points]
        near, far = min(away), max(away)
        if near > BAND_M + 1e-9 or far - near <= _MIN_RUN_M:
            continue
        out.append(PavingFall(surface, points[away.index(near)], points[away.index(far)],
                              far - near,
                              surface.near_elevation.meters - surface.far_elevation.meters))
    return out
