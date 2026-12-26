"""A terminal that stands on a run it is plumbed into: the way off it, and no more.

Every existing run is a solid the search keeps clear of, so a vent whose foot is on the
drain it vents, or a duct ending on the trunk that feeds it, began inside a wall it could
not leave. Joined is ``mep.run_interference``'s reading (``resolve/mep_envelopes``): one of
the two ENDS on the other and their systems meet at a fitting. A run merely touched, or of
another system, stays shut, and so does the joined run beyond the fitting."""

from __future__ import annotations

import math
from dataclasses import replace
from typing import TYPE_CHECKING, Any

from typehaus.routing.grid import GRID_M

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.resolve.model import ResolvedModel
    from typehaus.routing.drive.endpoints import Endpoints


def open_joints(model: ResolvedModel, space: Any, ends: Endpoints, target: str) -> None:
    """Cut the joint out of each joined run's solid: at a terminal standing in it, and where a
    branch ends on this run between them."""
    from typehaus.resolve.mep_envelopes import (
        insulation_thickness_m,
        run_polylines,
        run_sections,
        run_systems,
        systems_join,
    )

    standing = {p.tag for end in (ends.origin, ends.root) for p in space.hard
                if p.kind == "run" and p.blocks(end[:2], end[2])}
    systems = run_systems(model)
    mine = systems.get(target)
    branches = {tag: at for tag, at in ends.joins if at is not None and tag not in ends.touch}
    if not (standing or branches) or mine is None:
        return
    sections = run_sections(model)
    for _kind, tag, path, z in run_polylines(model):
        stations = [*((ends.origin, ends.root) if tag in standing else ()),
                    *((branches[tag],) if tag in branches else ())]
        if not stations or tag not in systems or not systems_join(mine, systems[tag]):
            continue
        half_w, half_d, wrap = sections[tag]
        reach = (max(half_w, half_d) + (insulation_thickness_m(wrap) or 0.0)
                 + ends.radius_m + space.clearance_m + GRID_M)
        for end in stations:
            off = _joint_offset(end, path, z)
            if off is not None:
                space.hard = [part for p in space.hard for part in (
                    _cut(p, end, reach + off) if p.kind == "run" and p.tag == tag else (p,))]
                space._hard_index = space._exact = None


def _joint_offset(end: tuple[float, float, float], path: Any, z: Any) -> float | None:
    """How far ``end`` stands off the run it joins, or None where neither ends on the other."""
    from typehaus.planmath import nearest_on_segment
    from typehaus.resolve.mep_envelopes import joint_tolerance_m
    from typehaus.resolve.mep_soffit import duct_joint_index

    tol = joint_tolerance_m()
    if len(path) < 2 or len(z) != len(path):
        return None
    index = duct_joint_index(end[:2], end[2], path, z)
    if index is not None:
        return nearest_on_segment(end[:2], path[index], path[index + 1])[0]
    gaps = [math.dist(end, (*p, h)) for p, h in ((path[0], z[0]), (path[-1], z[-1]))]
    return min(gaps) if min(gaps) <= tol else None


def _cut(prism: Any, end: tuple[float, float, float], reach: float) -> list[Any]:
    """``prism`` less the cube of ``reach`` round ``end``: whole below and above it where it is
    a riser's, and at its height with the square taken out. A level leg's solid is as tall as
    its fall, so there the square goes through."""
    from shapely.geometry import box

    from typehaus.resolve.overlay import difference

    if not prism.blocks(end[:2], end[2]):
        return [prism]
    x0, y0, x1, y1 = prism.footprint.bounds
    low, high = prism.z0_m, prism.z1_m
    if max(x1 - x0, y1 - y0) <= 2.0 * reach:
        low, high = max(low, end[2] - reach), min(high, end[2] + reach)
    parts = []
    if low - prism.z0_m > GRID_M:
        parts.append(replace(prism, z1_m=low))
    if prism.z1_m - high > GRID_M:
        parts.append(replace(prism, z0_m=high))
    left = difference(prism.footprint, box(end[0] - reach, end[1] - reach,
                                           end[0] + reach, end[1] + reach))
    if not left.is_empty:
        parts.append(replace(prism, footprint=left, z0_m=low, z1_m=high))
    return parts
