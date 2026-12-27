"""Authored cripples over a header, under a point load (``Door.point_cripples``).

They stand on the header exactly where the plan puts them, and a regular head cripple that
would overlap one gives way. One that cannot stand is an ERROR, never a silent drop: the load
above is counted on it.
"""

from __future__ import annotations

from collections.abc import Sequence

from typehaus.findings import Finding, failed
from typehaus.model.elements import Door, Window
from typehaus.model.plan import PlanModel
from typehaus.quantities import M_PER_IN
from typehaus.resolve.framing.footprint import member_footprint

POINT_CRIPPLE_PREFIX = "cripple-point-"
_ON_POINT_M = 0.05 * M_PER_IN


def point_stations(points: Sequence[tuple[float, float]], start: tuple[float, float],
                   direction: tuple[float, float]) -> tuple[float, ...]:
    """Each plan point projected onto the wall axis, sorted."""
    return tuple(sorted((x - start[0]) * direction[0] + (y - start[1]) * direction[1]
                        for x, y in points))


def clear_of_points(stations: list[tuple[int, float]], points: tuple[float, ...],
                    thickness: float) -> list[tuple[int, float]]:
    """``stations`` less any cripple that would overlap an authored one."""
    return [(i, s) for i, s in stations if all(abs(s - p) >= thickness - 1e-6 for p in points)]


def _covers(ring, point: tuple[float, float]) -> bool:
    xs, ys = [p[0] for p in ring], [p[1] for p in ring]
    return (min(xs) - _ON_POINT_M <= point[0] <= max(xs) + _ON_POINT_M
            and min(ys) - _ON_POINT_M <= point[1] <= max(ys) + _ON_POINT_M)


def point_cripple_findings(plan: PlanModel, model) -> list[Finding]:
    """An ERROR for each authored cripple the framed wall does not hold."""
    out: list[Finding] = []
    for element in plan.all_elements():
        if not isinstance(element, (Door, Window)) or not element.point_cripples:
            continue
        wall = model.wall(element.host)
        laid = [] if wall is None else [
            member_footprint(m)[0] for m in wall.members
            if m.child_key.startswith(POINT_CRIPPLE_PREFIX) and m.opening_tag == element.tag]
        for point in element.point_cripples:
            if any(_covers(ring, point.xy_m) for ring in laid):
                continue
            x, y = (v / M_PER_IN for v in point.xy_m)
            out.append(failed(
                "integrity.point_cripple",
                f"{element.tag}: no cripple stands over its header at ({x:.4g}\", {y:.4g}\")",
                (element.tag, element.host),
                fix="put the point on the wall line inside the rough opening, a stud's "
                    "thickness off the next one, over a header with room for a cripple"))
    return out
