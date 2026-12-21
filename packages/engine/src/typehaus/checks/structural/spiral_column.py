"""What a spiral stair's one column stands on.

The whole kit and everyone on it comes down on a plate a few inches across. Subfloor between
joists is not a load path; a reinforced, blocked joist line, a slab, a beam or a wall top is.
This grades the geometry alone. The pack's strength is the calculation its reinforcement names.
"""

from __future__ import annotations

from typing import Any

from shapely.geometry import Point, Polygon

from typehaus.checks._authoring import structural_advisory
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.checks.structural.stairs import _bearing_element_under
from typehaus.findings import Finding, Result, not_applicable
from typehaus.model.floors import FloorSystem
from typehaus.quantities import inch
from typehaus.resolve.framing.footprint import member_footprint
from typehaus.resolve.geometry import circle_outline
from typehaus.resolve.overlay import intersection, union_all

CHECK_ID = "structural.spiral_column_bearing"
_PLY_GAP_M = inch(0.25).meters  # sisters this close to a joist are one pack with it
#: The column's foot may stand on the finish over the sheet it is lagged to.
_FINISH_M = inch(1.5).meters


def _polygon(member: Any) -> Polygon:
    return Polygon(member_footprint(member)[0])


def reinforced_pack(floor: Any, index: int) -> Any | None:
    """The joist and sisters of reinforcement ``index``, as one plan shape."""
    sisters = [_polygon(m) for m in floor.members
               if m.category == "sister_joist" and m.child_key.startswith(f"sister-{index}-")]
    if not sisters:
        return None
    reach = union_all(sisters).buffer(_PLY_GAP_M)
    joists = [p for m in floor.members if m.category == "joist"
              for p in (_polygon(m),) if intersection(p, reach).area > 1e-6]
    return union_all([*sisters, *joists]).buffer(_PLY_GAP_M / 2)


@check(Tier.STRUCTURAL, CHECK_ID)
def spiral_column_bearing(ctx: CheckContext) -> list[Finding]:
    spirals = [stair for stair in ctx.model.stairs if stair.spiral is not None]
    if not spirals:
        return [not_applicable(CHECK_ID, "no stair stands on a single spiral column")]
    return [_grade(ctx, stair) for stair in spirals]


def _grade(ctx: CheckContext, stair: Any) -> Finding:
    spiral = stair.spiral
    radius = spiral.base_plate_radius_m
    foot = Polygon(circle_outline(spiral.center, radius or spiral.column_radius_m, 24))
    x, y = spiral.center
    what = (f"{stair.tag}'s column at ({x / .0254:.1f}\", {y / .0254:.1f}\")"
            + ("" if radius else ", read on the bare column (plate size unpublished),"))

    def say(message: str, result: Result, *tags: str) -> Finding:
        return structural_advisory(CHECK_ID, f"{what} {message}", (stair.tag, *tags), result)

    base = spiral.column_z0_m
    solid = _bearing_element_under(ctx, spiral.center, base)
    if solid is not None:
        return say(f"bears on {solid}", Result.PASS, solid)
    for floor in ctx.model.floors:
        if (not floor.deck_outline or not -1e-6 <= base - floor.deck_top_at(x, y) <= _FINISH_M
                or not Polygon(floor.deck_outline, [list(v) for v in floor.open_voids]
                               ).covers(foot)):
            continue
        system = ctx.plan.by_tag(floor.tag)
        entries = system.reinforcements if isinstance(system, FloorSystem) else ()
        for index, entry in enumerate(entries):
            pack = reinforced_pack(floor, index)
            if entry.plies < 2 or pack is None or not pack.covers(Point(x, y)):
                continue
            if not entry.blocking:
                return say(f"stands on {floor.tag}'s {entry.plies}-ply joist line, which is "
                           "not blocked to its neighbours", Result.FAIL, floor.tag)
            if not entry.source:
                return say(f"stands on {floor.tag}'s blocked {entry.plies}-ply joist line, "
                           "whose reinforcement names no calculation for the load",
                           Result.UNKNOWN, floor.tag)
            return say(f"stands on {floor.tag}'s blocked {entry.plies}-ply joist line; "
                       f"strength by hand: {entry.source}", Result.PASS, floor.tag)
        return say(f"stands on {floor.tag}'s subfloor with no reinforced joist line under it",
                   Result.FAIL, floor.tag)
    return say("has no floor, slab, beam or wall modelled under it", Result.UNKNOWN)
