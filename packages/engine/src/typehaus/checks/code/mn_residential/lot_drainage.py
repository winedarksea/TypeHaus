"""R401.3's fall, graded as written: 6" within the first 10' of the foundation.

A spot within 10' showing 6" of fall proves it for its stretch of wall; a nearer spot on that
stretch is a point on the way down. Where the lot line stands within 10' of the wall, the
exception's drains or swales govern and a 5% (6" per 10') pitch to the line is read as one.
A stretch spotted only short of 6", on pace for it, is UNKNOWN: the 6" point is not spotted.
A rain-garden floor within 10' is finished grade too (``basin_stations``): evidence for the
stretch it lies on, never a station graded in its own right.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import hypot

from shapely.geometry import Point, Polygon
from shapely.ops import nearest_points

from typehaus.checks.code.mn_residential._common import _nearest_enclosure
from typehaus.model.landscape import RainGarden
from typehaus.resolve.rain_garden import floor_ring, floor_z_m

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
    source: str = ""  # the rain garden whose floor this is; "" for a spot elevation

    @property
    def slope(self) -> float:
        return self.fall_m / self.distance_m


def stations(site, enclosures) -> list[Station]:
    out: list[Station] = []
    for spot in site.spot_elevations:
        point = Point(spot.position.xy_m)
        if any(enclosure.covers(point) for enclosure in enclosures):
            continue
        enclosure, distance = _nearest_enclosure(enclosures, point)
        if distance <= 1e-6 or distance > BAND_M + 1e-9:
            continue
        out.append(_station(site, enclosures, enclosure, point, distance,
                            site.grade.meters - spot.elevation.meters))
    return out


def _station(site, enclosures, enclosure, point: Point, distance: float, fall: float,
             source: str = "") -> Station:
    parcel = Polygon([p.xy_m for p in site.parcel]) if len(site.parcel) >= 3 else None
    foot = enclosure.exterior.interpolate(enclosure.exterior.project(point))
    dx, dy = point.x - foot.x, point.y - foot.y
    return Station((point.x, point.y), enclosures.index(enclosure), (foot.x, foot.y),
                   (dx / distance, dy / distance), distance, fall,
                   parcel.exterior.distance(foot) if parcel is not None else None, source)


def basin_stations(plan, enclosures) -> list[Station]:
    """Each rain-garden floor within 10' of a foundation, at its point nearest the wall.

    Only a basin sunk into grade counts: a rim above grade is a berm the ground climbs to,
    and a rim reaching a foundation is not ground falling away from it.
    """
    site = plan.project.site
    out: list[Station] = []
    for storey in plan.storeys:
        for el in plan.storey_elements(storey.tag):
            ring = floor_ring(el) if isinstance(el, RainGarden) else []
            if len(ring) < 3 or el.rim_elevation.meters > site.grade.meters + _EPS_M:
                continue
            rim = Polygon([p.xy_m for p in el.outline])
            if any(e.intersects(rim) for e in enclosures):
                continue
            floor = Polygon(ring)
            enclosure, distance = min(((e, e.distance(floor)) for e in enclosures),
                                      key=lambda pair: pair[1])
            if distance <= 1e-6 or distance > BAND_M + 1e-9:
                continue
            point = nearest_points(floor, enclosure)[0]
            out.append(_station(site, enclosures, enclosure, point, distance,
                                site.grade.meters - floor_z_m(el), el.tag))
    return out


def cited_basins(graded: list[tuple[Station, str]], spots: list[Station],
                 basins: list[Station]) -> list[str]:
    """The basins a ``fall`` verdict needed: its stretch shows 6" only with them."""
    return sorted({b.source for s, v in graded if v == "fall" and verdict(s, spots) != "fall"
                   for b in basins if b.fall_m + _EPS_M >= FALL_M and _same_stretch(s, b)})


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
