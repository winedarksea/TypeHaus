"""What a re-routed duct keeps: how it meets each register, and where others join it.

The two ends are kept by ``route_endpoints_duct``. A boot, a stack head and a ceiling collar
also fix which WAY the duct arrives (``resolve/terminal_joints``), and a trunk has takeoffs
between its ends: a branch's end, a grille on its side. Those become points to pass, on the
same lattice copies ``--via`` uses. docs/routing.md."""

from __future__ import annotations

import math
from dataclasses import replace
from typing import TYPE_CHECKING, Any

from typehaus.planmath import nearest_on_segment
from typehaus.routing.grid import GRID_M
from typehaus.routing.waypoints import WayPoint

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.resolve.model import ResolvedModel
    from typehaus.routing.drive.endpoints import Endpoints

Point3 = tuple[float, float, float]
_SAME_M = 2.0 * GRID_M


def with_duct_ties(model: ResolvedModel, ends: Endpoints, target: str,
                   takeoffs: bool) -> Endpoints:
    """``ends`` with each register end's heading, and with ``takeoffs`` the points between
    them where a branch or a grille meets the authored duct, in the order it passes them."""
    from typehaus.resolve.terminal_joints import DROP, END, INLET, SIDE, terminal_joints

    duct = next((d for d in model.ducts if d.tag == target), None)
    if duct is None or len(duct.path) != len(duct.z_m) or len(duct.path) < 2:
        return ends
    line = [(p[0], p[1], z) for p, z in zip(duct.path, duct.z_m, strict=True)]
    joints = [j for j in terminal_joints(model).values() if j.run == target]
    at_end = {j.end_index for j in joints if j.kind in (END, DROP, INLET)}
    headings = (_heading(line[0], line[1]) if 0 in at_end else "",
                _heading(line[-2], line[-1]) if len(line) - 1 in at_end else "")
    if not takeoffs:
        return replace(ends, headings=headings)
    met = [(j.point, j.register) for j in joints if j.kind == SIDE and j.point is not None]
    met += [(end, d.tag) for d in model.ducts
            if d.tag != target and d.tag in ends.touch and len(d.z_m) == len(d.path)
            for end in ((*d.path[0], d.z_m[0]), (*d.path[-1], d.z_m[-1]))]
    ties: list[tuple[tuple[int, float], Point3, str]] = []
    for point, tag in met:
        where = _on_line(line, point)
        if where is None:
            continue
        key, at = where
        if min(math.dist(at, line[0]), math.dist(at, line[-1])) <= _SAME_M + ends.radius_m:
            continue  # at an end, which the search keeps anyway
        ties.append((key, at, tag))
    ties.sort()
    pins: list[WayPoint] = []
    for _key, at, _tag in ties:
        if not pins or math.dist(at, (pins[-1].x, pins[-1].y, pins[-1].z or 0.0)) > _SAME_M:
            pins.append(WayPoint(*at))
    return replace(ends, headings=headings, pins=tuple(pins),
                   joined_by=tuple(dict.fromkeys(tag for _k, _p, tag in ties)))


def _heading(a: Point3, b: Point3) -> str:
    """The signed axis of ``a`` to ``b``, or "" for a leg along none."""
    step = [q - p for p, q in zip(a, b, strict=True)]
    k = max(range(3), key=lambda i: abs(step[i]))
    if any(abs(s) > _SAME_M for i, s in enumerate(step) if i != k) or abs(step[k]) <= _SAME_M:
        return ""
    return ("+" if step[k] > 0 else "-") + "xyz"[k]


def _on_line(line: list[Point3], point: Any) -> tuple[tuple[int, float], Point3] | None:
    """``((leg, t), point on the line)`` where ``point`` joins it, or None."""
    from typehaus.resolve.mep_envelopes import joint_tolerance_m
    from typehaus.resolve.mep_soffit import duct_joint_index

    path, z = [p[:2] for p in line], [p[2] for p in line]
    if duct_joint_index(point[:2], point[2], path, z) is None:
        return None
    best = min(((*nearest_on_segment(point, a, b), i)
                for i, (a, b) in enumerate(zip(line, line[1:], strict=False))))
    gap, t, i = best
    if gap > joint_tolerance_m() * math.sqrt(2.0):
        return None
    a, b = line[i], line[i + 1]
    return (i, t), tuple(p + t * (q - p) for p, q in zip(a, b, strict=True))
