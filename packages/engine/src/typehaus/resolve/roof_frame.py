"""The slope frame at a point of a roof: what a module, a clamp or a snow rail is set on.

A gable falls away from its ridge on both sides, a shed to its low edge all the way across.
The upward normal leans the way the plane falls, so what stands off a roof moves downhill.
"""

from __future__ import annotations

import math
from typing import NamedTuple

from typehaus.resolve.model import ResolvedRoof
from typehaus.resolve.roof_edge_geometry import roof_slope
from typehaus.resolve.roof_geometry import roof_ridge_coordinate, roof_slope_coordinate

Vec3 = tuple[float, float, float]


class RoofFrame(NamedTuple):
    slope: float  # rise per plan metre
    factor: float  # length on the plane per plan metre, ``hypot(1, slope)``
    direction: float  # downhill in plan along the slope axis: +1.0 or -1.0
    downhill: Vec3  # unit vector down the plane
    normal: Vec3  # unit vector out of it, upward


def roof_frame_at(roof: ResolvedRoof, point: tuple[float, float]) -> RoofFrame:
    """The frame of the plane over ``point``; on the ridge itself, the low-coordinate side."""
    slope = roof_slope(roof)
    factor = math.hypot(1.0, slope)
    ridge = roof_ridge_coordinate(roof)
    direction = 1.0 if ridge is not None and roof_slope_coordinate(roof, point) > ridge else -1.0
    cross, rise = direction / factor, direction * slope / factor
    if roof.ridge_direction == "x":
        return RoofFrame(slope, factor, direction, (0.0, cross, -slope / factor),
                         (0.0, rise, 1.0 / factor))
    return RoofFrame(slope, factor, direction, (cross, 0.0, -slope / factor),
                     (rise, 0.0, 1.0 / factor))
