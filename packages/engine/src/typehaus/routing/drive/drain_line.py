"""``--fixture``: a branch ties in anywhere along a drain on its floor, not only at a vertex.

The invert at a mid-leg point is the line's own there. Up a plumb leg the pipe passes every
height, so the tie heights are rungs, tried highest first, as a drain tree tries its stack's
(``route_tree._stack_rungs``). See docs/routing.md."""

from __future__ import annotations

import math
from dataclasses import replace
from typing import TYPE_CHECKING, Any

from typehaus.planmath import nearest_on_segment
from typehaus.routing.drive.lattice_nodes import TIE_TOLERANCE_M
from typehaus.routing.gravity import minimum_slope

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.resolve.model import ResolvedModel
    from typehaus.routing.drive.endpoints import Endpoints

Point3 = tuple[float, float, float]
Leg = tuple[Point3, Point3]

#: ``mep.fixture_drain_reach``'s band round a fixture: two feet below to six inches above.
BELOW_M, ABOVE_M = 2.0 * 0.3048, 0.5 * 0.3048
#: Between two heights tried up one plumb leg.
_RUNG_M = 6 * 0.0254
#: Labels one such search may expand. On two houses every tie found took under 7,000, and a
#: search that finds none would walk ``GravityProblem``'s 1.5 million at every rung.
MAX_LABELS = 60_000
_EPS_M = 1e-9
_GRID_M = 0.0254 / 16


def legs_in_band(path: Any, z_m: Any, low: float, high: float) -> tuple[Leg, ...]:
    """Each leg of a run clipped to the part of it between two elevations."""
    out: list[Leg] = []
    for (ax, ay), az, (bx, by), bz in zip(path, z_m, path[1:], z_m[1:], strict=False):
        if max(az, bz) < low or min(az, bz) > high:
            continue
        ends = []
        for z in (az, bz):
            at = min(max(z, low), high)
            t = 0.0 if abs(bz - az) < _EPS_M else (at - az) / (bz - az)
            ends.append((ax + t * (bx - ax), ay + t * (by - ay), at))
        if abs(bz - az) < _EPS_M:  # level: the whole leg
            ends = [(ax, ay, az), (bx, by, bz)]
        out.append((ends[0], ends[1]))
    return tuple(out)


def _plumb(leg: Leg) -> bool:
    return math.dist(leg[0][:2], leg[1][:2]) < 1e-6


def tie_heights(legs: Any, at: Any) -> tuple[float, float] | None:
    """``(invert, top)`` of the line at a plan point: equal but on a plumb leg, which takes a
    wye anywhere up to its top. None off the line."""
    found: tuple[float, float] | None = None
    for a, b in legs:
        distance, t = nearest_on_segment(tuple(at[:2]), a[:2], b[:2])
        if distance > TIE_TOLERANCE_M:
            continue
        low, high = (sorted((a[2], b[2])) if _plumb((a, b))
                     else (a[2] + t * (b[2] - a[2]),) * 2)
        found = (low, high) if found is None else (min(found[0], low), max(found[1], high))
    return found


def arrival_m(ends: Endpoints, at: Any, start_m: float | None, fall_m: float) -> float:
    """Where a branch lands at ``at``: the line's invert, or into the side of a plumb leg at
    the branch's own height, with no second drop beside the pipe already there."""
    heights = tie_heights(ends.root_paths, at)
    if heights is None:
        return float(ends.root[2])
    low, top = heights
    # Drawn to the sixteenth, and never under the line it enters.
    low = min(top, math.ceil(low / _GRID_M - 1e-6) * _GRID_M) if top > low else (
        math.ceil(low / _GRID_M - 1e-6) * _GRID_M)
    return low if start_m is None else min(top, max(low, start_m - fall_m))


def along_lines(model: ResolvedModel, ends: Endpoints, *, only: frozenset[str] | None = None,
                most: int = 1) -> list[list[Endpoints]]:
    """``ends`` tied anywhere along each of the ``most`` nearest drains in its band, nearest
    in plan first; per drain, one ``Endpoints`` per rung. ``only`` names the drains offered;
    without it, all but those already serving the fixture."""
    from typehaus.routing.drive.model_reads import storey_datum

    station, datum = ends.origin[2], storey_datum(model, ends.storey)
    low, high = min(station, datum) - BELOW_M, max(station, datum) + ABOVE_M
    near = []
    for run in model.pipe_runs:
        if (run.system != "drain" or not run.z_m or len(run.z_m) != len(run.path)
                or not getattr(run, "sanitary", True)
                or (run.tag not in only if only is not None else ends.fixture in run.serves)):
            continue
        legs = legs_in_band(run.path, run.z_m, low, high)
        if legs:
            near.append((min(nearest_on_segment(ends.origin[:2], a[:2], b[:2])[0]
                             for a, b in legs), run.tag, legs))
    return [_rungs(ends, tag, legs) for _d, tag, legs in sorted(near)[:most]]


def _rungs(ends: Endpoints, tag: str, legs: tuple[Leg, ...]) -> list[Endpoints]:
    """One ``Endpoints`` per height tried up the line's plumb legs, highest first."""
    plumb = [sorted((a[2], b[2])) for a, b in legs if _plumb((a, b))]
    cuts = [ends.weir]
    if plumb:
        foot = min(low for low, _top in plumb)
        # The highest a straight arm to it can arrive, with the 1/16" grid's rounding.
        straight_ft = min(_foot(leg, ends.origin)[0] for leg in legs if _plumb(leg)) / 0.3048
        fall_m = minimum_slope(ends.diameter_m) * straight_ft * 0.0254 + 2.0 * _GRID_M
        cuts = [min(ends.weir - fall_m, max(top for _low, top in plumb))]
        while cuts[-1] - _RUNG_M > foot:
            cuts.append(cuts[-1] - _RUNG_M)
        if cuts[-1] > foot + _EPS_M:
            cuts.append(foot)
    out = []
    for cut in cuts:
        offered = tuple(_above(leg, cut) if _plumb(leg) else leg for leg in legs)
        if min(p[2] for leg in offered for p in leg) > ends.weir:
            continue  # all of it over the trap: nothing falls to it
        _d, foot_xy = min(_foot(leg, ends.origin) for leg in offered)
        heights = tie_heights(offered, foot_xy)
        # The foot is a terminal, so a skew line has a lattice node abreast the fixture.
        root = (*foot_xy, heights[0] if heights is not None else ends.root[2])
        out.append(replace(ends, root=root, root_paths=offered,
                           touch=ends.touch | {tag}, max_labels=MAX_LABELS))
    return out


def _above(leg: Leg, cut: float) -> Leg:
    """A plumb leg from ``cut`` up: the lowest a branch may arrive on it at this rung."""
    low, high = sorted((leg[0][2], leg[1][2]))
    x, y = leg[0][:2]
    return ((x, y, high), (x, y, max(low, min(cut, high))))


def _foot(leg: Leg, point: Any) -> tuple[float, tuple[float, float]]:
    (ax, ay, _az), (bx, by, _bz) = leg
    distance, t = nearest_on_segment(tuple(point[:2]), (ax, ay), (bx, by))
    return distance, (ax + t * (bx - ax), ay + t * (by - ay))
