"""A hatch's cut through a swept gable fill (decision #173).

A sweep cannot carry a void, so the fill is split along its path: the run before the cut,
the run after it, and across the cut the section either side of it. Every piece is a plain
sweep, so the model, the IR and the glTF/IFC emitters agree on the hole.
"""

from __future__ import annotations

import math
from dataclasses import replace

from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient

from typehaus.resolve.model import ResolvedSolid, SolidSweep
from typehaus.resolve.sweep import leg_frame

_EPS = 1e-6


def _ring(polygon: Polygon) -> tuple[tuple[float, float], ...]:
    coords = list(orient(polygon, 1.0).exterior.coords)[:-1]
    return tuple((float(u), float(v)) for u, v in coords)


def split_swept_fill(solid: ResolvedSolid, cut: Polygon) -> list[ResolvedSolid]:
    """``solid`` (a straight two-point sweep) less the plan rectangle around ``cut``."""
    sweep = solid.sweep
    assert sweep is not None
    if len(sweep.path) != 2:
        return [solid]
    p0, p1 = sweep.path
    length = math.dist(p0[:2], p1[:2])
    if length <= _EPS:
        return [solid]
    d = ((p1[0] - p0[0]) / length, (p1[1] - p0[1]) / length)
    right, _up = leg_frame((d[0], d[1], 0.0), sweep.vertical_up)
    r = (right[0], right[1])
    coords = list(cut.exterior.coords)
    ts = [(x - p0[0]) * d[0] + (y - p0[1]) * d[1] for x, y in coords]
    us = [(x - p0[0]) * r[0] + (y - p0[1]) * r[1] for x, y in coords]
    ta, tb = max(0.0, min(ts)), min(length, max(ts))
    section = Polygon(sweep.profile)
    umin, vmin, umax, vmax = section.bounds
    ua, ub = max(umin, min(us)), min(umax, max(us))
    if tb - ta <= _EPS or ub - ua <= _EPS:
        return [solid]

    def piece(t0: float, t1: float, profile: Polygon) -> tuple[SolidSweep, list, float, float]:
        a = (p0[0] + d[0] * t0, p0[1] + d[1] * t0, p0[2])
        b = (p0[0] + d[0] * t1, p0[1] + d[1] * t1, p0[2])
        u0, v0, u1, v1 = profile.bounds
        outline = [(a[0] + r[0] * u, a[1] + r[1] * u) for u in (u0, u1)]
        outline += [(b[0] + r[0] * u, b[1] + r[1] * u) for u in (u1, u0)]
        return (replace(sweep, path=(a, b), profile=_ring(profile)), outline,
                p0[2] + v0, p0[2] + v1)

    parts = []
    if ta > _EPS:
        parts.append(piece(0.0, ta, section))
    if length - tb > _EPS:
        parts.append(piece(tb, length, section))
    for side in (box(umin - 1, vmin - 1, ua, vmax + 1), box(ub, vmin - 1, umax + 1, vmax + 1)):
        part = section.intersection(side)
        if isinstance(part, Polygon) and part.area > _EPS:
            parts.append(piece(ta, tb, part))
    out = []
    for index, (cut_sweep, outline, z0, z1) in enumerate(parts):
        nth = "" if index == 0 else f"-{index + 1}"
        out.append(replace(solid, uid=f"{solid.uid}{nth}", tag=f"{solid.tag}{nth}",
                           outline=outline, z0_m=z0, z1_m=z1, sweep=cut_sweep, voids=()))
    return out
