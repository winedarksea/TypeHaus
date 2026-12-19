"""R401.3's fall, graded as written: 6" within the first 10' of the foundation.

A spot within 10' showing 6" of fall proves it for its stretch of wall; a nearer spot on that
stretch is a point on the way down. Where the lot line stands within 10' of the wall, the
exception's drains or swales govern and a 5% (6" per 10') pitch to the line is read as one.
A stretch spotted only short of 6", on pace for it, is UNKNOWN: the 6" point is not spotted.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import hypot

from shapely.geometry import Point, Polygon

from typehaus.checks.code.mn_residential._common import _nearest_enclosure

FALL_M = 6.0 * 0.0254
BAND_M = 10.0 * 0.3048
EXCEPTION_SLOPE = 0.05
_SAME_STRETCH_M = 15.0 * 0.3048  # two spots this close along the wall share its stretch
_SAME_FACE = 0.7  # ...and face the same way off it
_EPS_M = 1e-4


@dataclass(frozen=True)
class Station:
    xy: tuple[float, float]
    enclosure: int
    foot: tuple[float, float]  # nearest point on the foundation ring
    out: tuple[float, float]  # unit direction from the foot to the spot
    distance_m: float
    fall_m: float
    lot_m: float | None  # foot to the parcel line

    @property
    def slope(self) -> float:
        return self.fall_m / self.distance_m


def stations(site, enclosures) -> list[Station]:
    parcel = Polygon([p.xy_m for p in site.parcel]) if len(site.parcel) >= 3 else None
    out: list[Station] = []
    for spot in site.spot_elevations:
        point = Point(spot.position.xy_m)
        if any(enclosure.covers(point) for enclosure in enclosures):
            continue
        enclosure, distance = _nearest_enclosure(enclosures, point)
        if distance <= 1e-6 or distance > BAND_M + 1e-9:
            continue
        foot = enclosure.exterior.interpolate(enclosure.exterior.project(point))
        dx, dy = point.x - foot.x, point.y - foot.y
        out.append(Station(
            (point.x, point.y), enclosures.index(enclosure), (foot.x, foot.y),
            (dx / distance, dy / distance), distance,
            site.grade.meters - spot.elevation.meters,
            parcel.exterior.distance(foot) if parcel is not None else None))
    return out


def _same_stretch(a: Station, b: Station) -> bool:
    return (a.enclosure == b.enclosure
            and hypot(a.foot[0] - b.foot[0], a.foot[1] - b.foot[1]) <= _SAME_STRETCH_M
            and a.out[0] * b.out[0] + a.out[1] * b.out[1] >= _SAME_FACE)


def verdict(station: Station, every: list[Station]) -> str:
    """``fall`` | ``exception`` | ``unspotted`` | ``short`` for one spot."""
    if any(s.fall_m + _EPS_M >= FALL_M for s in every if _same_stretch(station, s)):
        return "fall"
    on_pace = station.slope + 1e-3 >= EXCEPTION_SLOPE
    if station.lot_m is not None and station.lot_m < BAND_M and on_pace:
        return "exception"
    return "unspotted" if on_pace else "short"
