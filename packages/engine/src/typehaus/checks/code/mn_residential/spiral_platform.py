"""How wide a way a spiral's platform keeps from the last tread to the floor it steps onto."""

from __future__ import annotations

import math
from typing import Any

from shapely.geometry import LineString, Polygon

from typehaus.resolve.overlay import difference, intersection, union_all

Point2 = tuple[float, float]
_STEPS = 12  # bisection: a 36" bracket to under 0.01"
_REACH_M = 0.9144


def _strip(a: Point2, b: Point2, nx: float, ny: float) -> Polygon:
    """The ground past edge ``a``-``b``, the way ``(nx, ny)`` points."""
    dx, dy = nx * _REACH_M, ny * _REACH_M
    return Polygon([a, b, (b[0] + dx, b[1] + dy), (a[0] + dx, a[1] + dy)])


def clear_way(stair: Any, walking: Any, exits: list[tuple[Point2, Point2, Point2]]) -> float:
    """The widest round body that gets from the arrival edge to an ``exits`` stretch of floor
    (each ``(a, b, outward normal)``) without leaving the walking surface, in metres."""
    spiral = stair.spiral
    if spiral.rail is not None:
        for side in spiral.rail.platform_sides:
            walking = difference(walking, LineString(spiral.platform_edge(side)).buffer(
                spiral.rail.diameter_m, cap_style="square"))
    if walking.is_empty or not exits:
        return 0.0
    (ax, ay), (bx, by) = spiral.arrival_line()
    run = math.hypot(bx - ax, by - ay)
    # Behind the arrival edge, against the way the climber turns through it.
    back = (-spiral.sign * (by - ay) / run, spiral.sign * (bx - ax) / run)
    arrival = _strip((ax, ay), (bx, by), *back)
    floor = union_all([_strip(a, b, *normal) for a, b, normal in exits])
    # Hairline seams between touching shapes would close under the erosion.
    ground = union_all([walking, arrival, floor]).buffer(1e-5)

    def passes(width: float) -> bool:
        room = ground.buffer(-width / 2)
        return any(intersection(part, arrival).area > 0 and intersection(part, floor).area > 0
                   for part in getattr(room, "geoms", (room,)) if not part.is_empty)

    low, high = 0.0, _REACH_M
    for _ in range(_STEPS):
        mid = (low + high) / 2
        low, high = (mid, high) if passes(mid) else (low, mid)
    return low
