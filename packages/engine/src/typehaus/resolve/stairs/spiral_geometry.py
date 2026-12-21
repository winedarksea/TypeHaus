"""Spiral stair geometry: one resolved record every reader measures off.

Angles are plan-frame radians, counter-clockwise from +x. ``sign`` is +1 for a stair that
climbs clockwise, so the climber's angle falls as the stair rises.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from shapely.geometry import LineString, Polygon

from typehaus.model.stair_spiral import SpiralDetail, SpiralSpec
from typehaus.quantities import inch
from typehaus.resolve.geometry import circle_outline
from typehaus.resolve.overlay import difference
from typehaus.resolve.stairs.winder_geometry import WALKLINE_OFFSET_M

Point2 = tuple[float, float]
Segment = tuple[Point2, Point2]

SPIRAL_FACETS = 48
#: Plan step of a faceted arc: one facet of the ring above.
_ARC_STEP = 2 * math.pi / SPIRAL_FACETS
#: A quadrant's first (counter-clockwise start) edge angle.
_QUADRANT = {"ne": 0.0, "nw": math.pi / 2, "sw": math.pi, "se": 1.5 * math.pi}


@dataclass(frozen=True)
class ResolvedSpiralRail:
    height_m: float
    platform_height_m: float
    diameter_m: float
    baluster_gap_m: float | None
    baluster_diameter_m: float
    ends: str | None
    platform_sides: tuple[str, ...]
    platform_baluster_gap_m: float | None = None
    guard_ties: tuple[Point2, ...] = ()


@dataclass(frozen=True)
class ResolvedSpiral:
    center: Point2
    radius_m: float
    column_radius_m: float
    hub_radius_m: float | None
    base_plate_radius_m: float | None
    tread_angle: float
    tread_count: int
    sign: int
    arrival_angle: float
    platform: tuple[Point2, ...]  # the plate's plan, the column's quarter cut out
    platform_z0_m: float
    platform_z1_m: float
    column_z0_m: float
    column_z1_m: float
    published_width_m: float
    rail: ResolvedSpiralRail | None
    product_ref: str | None
    detail: SpiralDetail = SpiralDetail()  # drawn shapes only; no check reads it
    cover_thickness_m: float = 0.0

    @property
    def inner_radius_m(self) -> float:
        """The clear path's inner edge: the hub where published, else the bare column."""
        return self.hub_radius_m or self.column_radius_m

    @property
    def drawn_width_m(self) -> float:
        rail = self.rail.diameter_m if self.rail is not None else 0.0
        return self.radius_m - rail - self.inner_radius_m

    @property
    def walkline_radius_m(self) -> float:
        return self.inner_radius_m + WALKLINE_OFFSET_M

    @property
    def walkline_depth_m(self) -> float:
        """The chord between consecutive nosings at the walkline."""
        return 2 * self.walkline_radius_m * math.sin(self.tread_angle / 2)

    @property
    def walkline_square_depth_m(self) -> float:
        """The same depth measured square to the nosing, always the smaller reading."""
        return self.walkline_radius_m * math.sin(self.tread_angle)

    def nosing_angle(self, tread: int) -> float:
        """Tread ``tread``'s nosing, 1 at the bottom; ``tread_count + 1`` is the arrival."""
        return self.arrival_angle + self.sign * (self.tread_count + 1 - tread) * self.tread_angle

    def ray(self, angle: float) -> Segment:
        (x, y), (c, s) = self.center, (math.cos(angle), math.sin(angle))
        r0, r1 = self.inner_radius_m, self.radius_m
        return (x + r0 * c, y + r0 * s), (x + r1 * c, y + r1 * s)

    def wedge(self, tread: int) -> list[Point2]:
        """The tread's plan: nosing to the next nosing, hub to rim. Exact at both edges."""
        a = self.nosing_angle(tread)
        b = self.nosing_angle(tread + 1)
        steps = max(1, math.ceil(abs(b - a) / _ARC_STEP - 1e-9))
        angles = [a + (b - a) * k / steps for k in range(steps + 1)]
        rays = [self.ray(angle) for angle in angles]
        ring = [ray[1] for ray in rays] + [ray[0] for ray in reversed(rays)]
        return ring if self.sign < 0 else ring[::-1]

    def arrival_line(self) -> Segment:
        """The platform edge the climber steps over, column to platform corner."""
        (x, y), (c, s) = self.center, (math.cos(self.arrival_angle),
                                       math.sin(self.arrival_angle))
        reach = max((px - x) * c + (py - y) * s for px, py in self.platform)
        r0 = self.inner_radius_m
        return (x + r0 * c, y + r0 * s), (x + reach * c, y + reach * s)

    def platform_edge(self, side: str) -> Segment:
        """One edge of the platform's rectangle, by compass name, counter-clockwise."""
        xs, ys = zip(*self._platform_box(), strict=True)
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        return {"south": ((x0, y0), (x1, y0)), "east": ((x1, y0), (x1, y1)),
                "north": ((x1, y1), (x0, y1)), "west": ((x0, y1), (x0, y0))}[side]

    def _platform_box(self) -> list[Point2]:
        return [*self.platform, self.center]

    def arrival_side(self) -> str:
        """The compass side the last tread ends at."""
        line = LineString(self.arrival_line())
        mid = line.interpolate(0.5, normalized=True)
        return min(("south", "east", "north", "west"),
                   key=lambda s: LineString(self.platform_edge(s)).distance(mid))


def resolve_spiral(spec: SpiralSpec, turn_direction: str, width_m: float,
                   z0: float, z_top: float) -> ResolvedSpiral:
    sign = 1 if turn_direction == "right" else -1
    first = _QUADRANT[spec.platform_quadrant]
    x, y = spec.center.xy_m
    dx = spec.platform_size[0].meters * (1 if spec.platform_quadrant[1] == "e" else -1)
    dy = spec.platform_size[1].meters * (1 if spec.platform_quadrant[0] == "n" else -1)
    column = spec.column_diameter.meters / 2
    hub = spec.hub_diameter.meters / 2 if spec.hub_diameter is not None else None
    ring = [(x, y), (x + dx, y), (x + dx, y + dy), (x, y + dy)]
    plate = difference(Polygon(ring), Polygon(
        circle_outline((x, y), hub or column, SPIRAL_FACETS)))
    if not isinstance(plate, Polygon) or plate.is_empty:
        raise ValueError("the platform is smaller than the column it stands on")
    coords = tuple(plate.exterior.coords)[:-1]
    rail = spec.rail
    return ResolvedSpiral(
        center=(x, y), radius_m=spec.diameter.meters / 2, column_radius_m=column,
        hub_radius_m=hub,
        base_plate_radius_m=(spec.base_plate_diameter.meters / 2
                             if spec.base_plate_diameter is not None else None),
        tread_angle=spec.tread_angle.radians, tread_count=spec.tread_count, sign=sign,
        arrival_angle=first + (math.pi / 2 if sign > 0 else 0.0),
        platform=coords if plate.exterior.is_ccw else coords[::-1],
        platform_z0_m=z_top - spec.platform_thickness.meters, platform_z1_m=z_top,
        column_z0_m=z0, column_z1_m=z_top + spec.column_above_platform.meters,
        published_width_m=width_m,
        rail=ResolvedSpiralRail(
            rail.height.meters, rail.platform_height.meters, rail.diameter.meters,
            rail.baluster_gap.meters if rail.baluster_gap is not None else None,
            rail.baluster_diameter.meters, rail.ends, rail.platform_sides,
            rail.platform_baluster_gap.meters if rail.platform_baluster_gap is not None else None,
            tuple(point.xy_m for point in rail.guard_ties))
        if rail is not None else None,
        product_ref=spec.product_ref, detail=spec.detail or SpiralDetail(),
        cover_thickness_m=(spec.cover_thickness.meters
                           if spec.cover_thickness is not None else 0.0))


#: R311.7.10.1's headroom, in place of R311.7.2's 6'-8".
SPIRAL_HEADROOM_M = inch(78).meters
