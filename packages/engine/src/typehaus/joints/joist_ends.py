"""Joist ends nothing keeps from rolling over, read with the hangers the take-off bills."""

from __future__ import annotations

from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG
from typehaus.joints.hung import hung_connections
from typehaus.resolve.joist_end_blocks import End, end_key, loose_ends
from typehaus.resolve.model import ResolvedFloor, ResolvedModel


def loose_joist_ends(model: ResolvedModel, floors: list[ResolvedFloor]) -> dict[str, list[End]]:
    """``{deck tag: [(joist, plan point), ...]}`` of each end no hanger, rim, header, block or
    doubled joist holds upright. A hanger holds the end it carries, not every end in its line."""
    hung = {end_key(c.member_key, c.point_m) for c in
            hung_connections(model, DEFAULT_HARDWARE_TAKEOFF_CONFIG.hanger_detection)}
    return {floor.tag: loose_ends(model, floor, hung) for floor in floors}
