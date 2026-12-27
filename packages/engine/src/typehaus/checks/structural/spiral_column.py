"""What a spiral stair's one column stands on.

The whole kit and everyone on it comes down on a plate a few inches across. Subfloor between
joists is not a load path; a flush beam, a reinforced, blocked joist line, a slab or a wall top is.
The whole plate has to bear: on the solid, or on the plies and the blocking tight under it.
This grades the geometry alone. A beam's strength is ``floor_beam_span``'s; a pack's is the
calculation its reinforcement names.
"""

from __future__ import annotations

import math
from typing import Any

from shapely.geometry import Point, Polygon

from typehaus.checks._authoring import structural_advisory
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.checks.structural.floor_beam_span import floor_beams
from typehaus.checks.structural.stairs import (
    _BEARING_SOLID_CATEGORIES,
    _BEARING_TOLERANCE_M,
)
from typehaus.findings import Finding, Result, not_applicable
from typehaus.model.floors import FloorSystem
from typehaus.quantities import inch
from typehaus.resolve.beam_bearings import beam_lines
from typehaus.resolve.beam_points import spirals_on
from typehaus.resolve.framing.footprint import member_footprint
from typehaus.resolve.geometry import circle_outline
from typehaus.resolve.overlay import intersection, union_all
from typehaus.resolve.solid_categories import in_slab_family

CHECK_ID = "structural.spiral_column_bearing"
_PLY_GAP_M = inch(0.25).meters  # sisters this close to a joist are one pack with it
_SLIVER_M = inch(0.05).meters  # two faces drawn in contact
#: The column's foot may stand on the finish over the sheet it is lagged to.
_FINISH_M = inch(1.5).meters


def _polygon(member: Any) -> Polygon:
    return Polygon(member_footprint(member)[0])


def _closed(shapes: list[Any], gap: float) -> Any:
    """The union with gaps up to ``gap`` filled and its outer edges where they stand."""
    return union_all(shapes).buffer(gap / 2, join_style=2).buffer(-gap / 2, join_style=2)


def reinforced_pack(floor: Any, index: int) -> tuple[Any, Any] | None:
    """Reinforcement ``index`` in plan: ``(joist and sisters, that plus the blocking)``."""
    sisters = [_polygon(m) for m in floor.members
               if m.category == "sister_joist" and m.child_key.startswith(f"sister-{index}-")]
    if not sisters:
        return None
    reach = union_all(sisters).buffer(_PLY_GAP_M)
    joists = [p for m in floor.members if m.category == "joist"
              for p in (_polygon(m),) if intersection(p, reach).area > 1e-6]
    pack = _closed([*sisters, *joists], _PLY_GAP_M)
    top = max(m.z1_m for m in floor.members if m.category == "sister_joist")
    blocks = [_polygon(m) for m in floor.members
              if m.category == "blocking" and abs(m.z1_m - top) <= _PLY_GAP_M]
    return pack, _closed([pack, *blocks], _PLY_GAP_M)


def _solid_bearing(ctx: CheckContext, foot: Polygon, base: float) -> tuple[Any, str] | None:
    """``(plan shape, tag)`` of the solids and wall tops at ``base`` the foot stands on."""
    shapes: list[tuple[Any, str]] = []
    for solid in ctx.model.solids:
        if ((solid.category in _BEARING_SOLID_CATEGORIES or in_slab_family(solid.category))
                and abs(solid.z1_m - base) <= _BEARING_TOLERANCE_M and len(solid.outline) >= 3):
            shapes.append((Polygon(solid.outline, [list(v) for v in solid.voids]), solid.tag))
    for wall in ctx.model.walls:
        points = [point for layer in wall.layers for point in layer.polygon]
        if abs(wall.z1_m - base) <= _BEARING_TOLERANCE_M and len(points) >= 3:
            shapes.append((Polygon(points).convex_hull, wall.tag))
    under = [(shape, tag) for shape, tag in shapes if intersection(shape, foot).area > 1e-6]
    if not under:
        return None
    return (_closed([shape for shape, _ in under], _SLIVER_M),
            ", ".join(sorted(tag for _, tag in under)))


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
            + ("" if radius else ", read on the bare column (plate size not given),"))

    def say(message: str, result: Result, *tags: str) -> Finding:
        return structural_advisory(CHECK_ID, f"{what} {message}",
                                   tuple(dict.fromkeys((stair.tag, *tags))), result)

    base = spiral.column_z0_m

    def whole(shape: Any, on: str, passes: str, *tags: str) -> Finding:
        """The whole plate must bear; an unsized one is told the most that would."""
        share = intersection(foot, shape).area / foot.area
        if not shape.buffer(_SLIVER_M).covers(foot):
            return say(f"overhangs {on}: {share * 100:.0f}% of its foot bears", Result.FAIL,
                       *tags)
        if radius is None:
            most = math.floor(20 * Point(x, y).distance(shape.boundary) / .0254 + 1e-6) / 10
            return say(f"{passes}; a base plate up to {most:.1f}\" across bears whole here, "
                       "to confirm when the kit is ordered", Result.PASS, *tags)
        return say(passes, Result.PASS, *tags)

    solid = _solid_bearing(ctx, foot, base)
    if solid is not None:
        return whole(solid[0], solid[1], f"bears whole on {solid[1]}", stair.tag)
    for beam in beam_lines(ctx.plan, ctx.model):
        if any(found is stair for _, found, _ in spirals_on(ctx.plan, ctx.model, beam)):
            tag = beam.beam.tag
            if tag not in {b.tag for b in floor_beams(ctx.plan, ctx.model)}:
                return say(f"stands on {tag}, whose strength nothing here grades",
                           Result.UNKNOWN, tag)
            return whole(Polygon(beam.ring(0.0, beam.length_m)), tag,
                         f"stands whole on {tag}, flush under the sheet; its strength is "
                         "structural.floor_beam_span's", tag)
    for floor in ctx.model.floors:
        if (not floor.deck_outline or not -1e-6 <= base - floor.deck_top_at(x, y) <= _FINISH_M
                or not Polygon(floor.deck_outline, [list(v) for v in floor.open_voids]
                               ).covers(foot)):
            continue
        system = ctx.plan.by_tag(floor.tag)
        entries = system.reinforcements if isinstance(system, FloorSystem) else ()
        for index, entry in enumerate(entries):
            pack = reinforced_pack(floor, index)
            if entry.plies < 2 or pack is None or not pack[0].covers(Point(x, y)):
                continue
            if not entry.blocking:
                return say(f"stands on {floor.tag}'s {entry.plies}-ply joist line, which is "
                           "not blocked to its neighbours", Result.FAIL, floor.tag)
            if not entry.source:
                return say(f"stands on {floor.tag}'s blocked {entry.plies}-ply joist line, "
                           "whose reinforcement names no calculation for the load",
                           Result.UNKNOWN, floor.tag)
            line = f"{floor.tag}'s blocked {entry.plies}-ply joist line"
            return whole(pack[1], line, f"stands whole on {line}; strength by hand: "
                         f"{entry.source}", floor.tag)
        return say(f"stands on {floor.tag}'s subfloor with no reinforced joist line under it",
                   Result.FAIL, floor.tag)
    return say("has no floor, slab, beam or wall modelled under it", Result.UNKNOWN)
