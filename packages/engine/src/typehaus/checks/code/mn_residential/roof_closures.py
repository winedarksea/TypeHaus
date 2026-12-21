"""Walls that close a stair-well edge: guard height, or built up to the roof over them.

A knee wall that meets the roof encloses its edge however low the roof is. The authored
``ToRoof`` alone does not show that: one raked wall laid under a ridge tops out at its two
eave ends and leaves the gable open over it. So the wall is read along the well.
"""

from __future__ import annotations

import math
from typing import Any

from shapely.geometry import LineString, box

from typehaus.checks.code.mn_residential.edge_coverage import _GUARD_MIN_HEIGHT
from typehaus.checks.registry import CheckContext
from typehaus.model.refs import ToRoof
from typehaus.resolve.geometry_walls import wall_top_at
from typehaus.resolve.partition import DEFLECTION_GAP_M
from typehaus.resolve.roof_geometry import roof_slope_factor, roof_underside_at

_GUARD_SLOP_M = 0.02
_STEP_M = 0.25
_REACH_M = 0.05  # past the well, as far as a wall face may stand off its edge


def well_closures(ctx: CheckContext, storey: str, surface: float,
                  bounds: tuple[float, float, float, float]) -> list[list[tuple[float, float]]]:
    """Plan footprints of ``storey``'s walls that close the well ``(minx, miny, maxx, maxy)``."""
    tops = {e.tag: e.top for e in ctx.plan.all_elements()
            if isinstance(getattr(e, "top", None), ToRoof)}
    return [[point for layer in wall.layers for point in layer.polygon]
            for wall in ctx.model.walls
            if wall.storey == storey and wall.z0_m <= surface + 0.1
            and _closes(ctx, wall, tops.get(wall.tag), surface, bounds)]


def _closes(ctx: CheckContext, wall: Any, top: ToRoof | None, surface: float,
            bounds: tuple[float, float, float, float]) -> bool:
    need = surface + _GUARD_MIN_HEIGHT.meters - _GUARD_SLOP_M
    roof = (next((r for r in ctx.model.roofs if r.tag == top.roof_ref), None)
            if top is not None else None)
    if roof is None:
        return bool(wall.z1_m >= need)
    beside = LineString(wall.axis).intersection(
        box(*bounds).buffer(wall.thickness_m + _REACH_M, join_style=2))
    if beside.length <= 1e-6:  # clear of the well, or touching its corner
        return False
    # A partition stops a deflection gap under the rafter over its LOW face; this reads its axis.
    pitch = math.sqrt(max(roof_slope_factor(roof) ** 2 - 1.0, 0.0))
    gap = DEFLECTION_GAP_M + wall.thickness_m * pitch + _GUARD_SLOP_M
    steps = max(2, int(beside.length / _STEP_M) + 1)
    for index in range(steps + 1):
        x, y = beside.interpolate(index / steps, normalized=True).coords[0]
        height = wall_top_at(wall, x, y)
        if height < need and height < roof_underside_at(ctx.model, roof, (x, y)) - gap:
            return False
    return True
