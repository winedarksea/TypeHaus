"""R310.1 / R310.3.2.1: where an escape DOOR opens, can you get from that floor to grade?

An exterior door satisfies R310.1 only if it opens "into a public way, yard or court" and, when
that floor is an area well deeper than 44", the well has a permanently affixed ladder or steps
(R310.3.2.1; Minn. R. 1309.0310 amends R310.1's "yard or court that opens to a public way").
The door's own floor is not enough: the sunken garden's door opens 75" below grade into a court
closed by walls on every side. This follows the chain from that floor: a stair that reaches
grade, or a ladder graded on its rung rules whose exit surface is joined by stairs to grade.
A ``side_step`` is taken from the highest rung at or below the exit surface, rungs above it
being hand holds, and needs one side of the ladder clear (``egress_side_step``). Every other
exit is from the top rung.
A ladder that exits up through a floor (``LadderSpec.exit == "hatch"``) needs a hatch in that
floor over its rungs, and the hatch is a device on the route: R310.4 wants it released from
inside without key, tool or special knowledge. A ladder that exits over the top
(``exit == "top"``) or steps off its side onto a ``PlantingBed``'s open ground has reached a
yard, and the route ends.
Paraphrase only (IRC 2018 R310.3.2.1, R310.4; the text read on UpCodes 2026-11-27).
"""

from __future__ import annotations

from shapely import affinity
from shapely.geometry import LineString, Polygon

from typehaus.checks.code.residential._common import MAX_STAIR_RISER
from typehaus.checks.code.residential.egress_side_step import side_step_sides
from typehaus.model.landscape import PlantingBed
from typehaus.quantities import inch

_MAX_DEPTH_WITHOUT_ROUTE = inch(44).meters
_MIN_RUNG_WIDTH = inch(12).meters
_MIN_RUNG_PROJECTION = inch(3).meters
_MAX_RUNG_SPACING = inch(18).meters
#: A ladder base stands on the floor it climbs from: within this of that floor, in z and plan.
_ON_FLOOR_TOL_M = 0.15
#: How far from the ladder an exit surface or a guard may lie and still be its side step.
_EXIT_REACH_M = 0.6
#: A wall-top threshold between a deck edge and the stair head it joins (12 1/4" wall).
_JOIN_REACH_M = 0.4


def well_route_verdict(ctx, opening, landing_top_m: float, landing_poly: Polygon,
                       surfaces) -> tuple[str, str]:
    """``(result, text)`` with result ``pass``/``fail``/``unknown``.

    ``surfaces`` is ``(name, polygon, top_m)`` for every walkable plane the plan models. Pass
    only on a complete chain; FAIL only when the floor is deep and no stair or ladder starts on
    it, or a chain element is positively wrong; UNKNOWN where an input is not resolved.
    """
    grade = ctx.plan.project.site.grade.meters
    depth = grade - landing_top_m
    where = f"{opening.tag} opens {depth / .0254:.0f}\" below grade"
    if depth <= _MAX_DEPTH_WITHOUT_ROUTE + 1e-6:
        return "pass", f"{where}, within R310.3.2.1's 44\""
    stairs = [s for s in ctx.model.stairs if _stair_on_floor(s, landing_top_m, landing_poly)]
    for stair in stairs:
        if stair.arrival_elevation_m >= grade - MAX_STAIR_RISER.meters - 1e-6:
            return "pass", f"{where}; {stair.tag} climbs from that floor to grade"
    ladders = [o for o in ctx.model.canvas_objects if _ladder_spec(ctx, o) is not None
               and _on_floor(o, landing_top_m, landing_poly)]
    if not ladders:
        return "fail", (f"{where} onto a floor with no stair or ladder leaving it; "
                        "R310.1 needs the opening to reach a yard or court that opens to a "
                        "public way, and R310.3.2.1 a permanently affixed ladder or steps "
                        "in an area well deeper than 44\"")
    notes: list[str] = []
    for obj in ladders:
        result, text = _ladder_chain(ctx, opening, obj, grade, surfaces)
        if result == "pass":
            return "pass", f"{where}; {text}"
        notes.append(f"{obj.tag}: {text}")
        if result == "unknown":
            return "unknown", f"{where}; " + "; ".join(notes)
    return "fail", f"{where}; " + "; ".join(notes)


def door_well_verdict(ctx, opening, wall, rooms_by_storey) -> tuple[str, str]:
    """Find the floor ``opening`` lands on (R311.3's patch and coverage test), then grade its
    route. UNKNOWN where the threshold or the landing cannot be resolved."""
    # Lazy: egress.py imports this module, and these helpers live there.
    from typehaus.checks.code.residential.egress import _landing_patch, _landing_surfaces
    from typehaus.resolve.doorway_heights import installed_threshold_elevation

    surfaces = _landing_surfaces(ctx, union=True)
    patch = _landing_patch(ctx, wall, opening, rooms_by_storey)
    threshold, basis = installed_threshold_elevation(opening, wall)
    if patch is None or threshold is None:
        return "unknown", f"{opening.tag}: no landing patch or threshold ({basis})"
    covered = [(name, poly, top) for name, poly, top in surfaces
               if poly.intersection(patch).area >= patch.area * 0.85
               and threshold - MAX_STAIR_RISER.meters - 1e-6 <= top <= threshold + 0.05]
    if not covered:
        return "unknown", f"{opening.tag}: no modelled surface at its threshold to land on"
    name, poly, top = max(covered, key=lambda item: item[2])
    return well_route_verdict(ctx, opening, top, poly, surfaces)


def _stair_on_floor(stair, floor_top_m: float, floor_poly: Polygon) -> bool:
    if (stair.base_elevation_m is None or stair.arrival_elevation_m is None
            or abs(stair.base_elevation_m - floor_top_m) > _ON_FLOOR_TOL_M
            or len(stair.outline) < 3):
        return False
    ring = Polygon(stair.outline)
    return ring.is_valid and ring.distance(floor_poly) <= _ON_FLOOR_TOL_M


def _furniture_type(ctx, obj):
    return next((f for f in ctx.plan.library.furniture_types if f.tag == obj.type_ref), None)


def _ladder_spec(ctx, obj):
    furniture = _furniture_type(ctx, obj)
    return furniture.ladder if furniture is not None else None


def _local_ring(obj, width: float, y0: float, y1: float) -> Polygon:
    """A rectangle in ``obj``'s own frame (x across, +y to its back), placed in plan."""
    ring = Polygon([(-width / 2, y0), (width / 2, y0), (width / 2, y1), (-width / 2, y1)])
    ring = affinity.rotate(ring, obj.rotation_degrees, origin=(0, 0))
    return affinity.translate(ring, *obj.position)


def _rung_line(ctx, obj, spec) -> LineString:
    """The rungs in plan: the inside width, ``rung_projection`` in front of the wall (+y)."""
    furniture = _furniture_type(ctx, obj)
    y = furniture.footprint[1].meters / 2 - spec.rung_projection.meters
    line = LineString([(-spec.rung_inside_width.meters / 2, y),
                       (spec.rung_inside_width.meters / 2, y)])
    line = affinity.rotate(line, obj.rotation_degrees, origin=(0, 0))
    return affinity.translate(line, *obj.position)


def _hatch_over(ctx, rungs: LineString, top: float):
    """``(placeable, spec)`` for a hatch at ``top`` whose clear opening holds ``rungs``."""
    for obj in ctx.model.canvas_objects:
        furniture = _furniture_type(ctx, obj) if obj.type_ref else None
        spec = getattr(furniture, "hatch", None)
        if spec is None or abs(obj.z_m - top) > _ON_FLOOR_TOL_M:
            continue
        clear = _local_ring(obj, spec.clear_width.meters, -spec.clear_depth.meters / 2,
                            spec.clear_depth.meters / 2)
        if clear.buffer(1e-6).contains(rungs):
            return obj, spec
    return None


def _on_floor(obj, floor_top_m: float, floor_poly: Polygon) -> bool:
    return (abs(obj.z_m - floor_top_m) <= _ON_FLOOR_TOL_M and len(obj.footprint) >= 3
            and Polygon(obj.footprint).distance(floor_poly) <= _ON_FLOOR_TOL_M)


def _ladder_chain(ctx, opening, obj, grade: float, surfaces) -> tuple[str, str]:
    spec = _ladder_spec(ctx, obj)
    foot = Polygon(obj.footprint)
    # The rung rules of R310.3.2.1, read off the spec; a failing figure is positive evidence.
    problems = []
    if spec.rung_inside_width.meters + 1e-9 < _MIN_RUNG_WIDTH:
        problems.append(f"rungs {spec.rung_inside_width.inches:.0f}\" inside, 12\" required")
    if spec.rung_projection.meters + 1e-9 < _MIN_RUNG_PROJECTION:
        problems.append(f"rungs project {spec.rung_projection.inches:.1f}\", 3\" required")
    if spec.rung_spacing.meters > _MAX_RUNG_SPACING + 1e-9:
        problems.append(f"rungs {spec.rung_spacing.inches:.0f}\" o.c., 18\" allowed")
    if spec.first_rung_height.meters > _MAX_RUNG_SPACING + 1e-9:
        problems.append(f"first rung {spec.first_rung_height.inches:.0f}\" up, 18\" allowed")
    if problems:
        return "fail", "; ".join(problems)
    sweep = getattr(opening, "swing_clearance", None)
    if sweep and len(sweep) >= 3:
        leaf = Polygon(sweep)
        if leaf.is_valid and leaf.intersection(foot).area > 1e-6:
            return "fail", "the ladder stands in the door's swing"
    rungs = [obj.z_m + spec.first_rung_height.meters + i * spec.rung_spacing.meters
             for i in range(spec.rung_count)]

    def stepped(top: float) -> float | None:
        """The rung stepped from onto a surface at ``top``, if within one spacing of it."""
        rung = (max((r for r in rungs if r <= top + 0.05), default=None)
                if spec.exit == "side_step" else rungs[-1])
        if (rung is None or not rung - 0.05 <= top <= rung + _MAX_RUNG_SPACING
                or top < grade - MAX_STAIR_RISER.meters):
            return None
        return rung

    def sides(poly: Polygon, top: float) -> tuple[list[str], list[str]]:
        width, depth = (v.meters for v in _furniture_type(ctx, obj).footprint)
        return side_step_sides(ctx, obj, depth, width, poly, top, _EXIT_REACH_M)

    blocked: list[str] = []
    if spec.exit in ("top", "side_step"):
        for name, poly, top in _beds(ctx, foot, grade):
            rung = stepped(top)
            if rung is None:
                continue
            gap = (top - rung) / .0254
            if spec.exit == "top":
                return "pass", (f"{_ladder_text(obj, spec)} exits over the top onto {name}'s "
                                f"open ground ({gap:.1f}\" above the top rung), a yard")
            clear, why = sides(poly, top)
            if clear:
                return "pass", (f"{_ladder_text(obj, spec)} steps off to the "
                                f"{' or '.join(clear)} onto {name}'s open ground"
                                f"{_planted(ctx, name)} "
                                f"({gap:.1f}\" above the rung stepped from), a yard")
            blocked = why
    # The exit surface: a walkable plane beside the ladder, within one rung spacing above the
    # rung stepped from (or a hair below), and standing at or above grade less one riser.
    exits = [(name, poly, top) for name, poly, top in surfaces
             if poly.distance(foot) <= _EXIT_REACH_M and stepped(top) is not None]
    if not exits and not blocked:
        return "fail", (f"its top rung ({(rungs[-1] - grade) / .0254:+.0f}\" to grade) meets no "
                        "walkable surface beside it within 18\"")
    if spec.exit == "side_step":
        open_exits = []
        for item in exits:
            clear, why = sides(item[1], item[2])
            if clear:
                open_exits.append(item)
            else:
                blocked = why
        exits = open_exits
        if not exits:
            return "fail", "no clear side step; " + "; ".join(blocked)
    via = ""
    if spec.exit == "hatch":
        # The floor overlies the ladder; its rungs must stand in a hatch's clear opening.
        rungs = _rung_line(ctx, obj, spec)
        exits = [item for item in exits if item[1].intersects(rungs)]
        if not exits:
            return "fail", "no floor over the ladder for its hatch exit to open in"
        name, poly, top = max(exits, key=lambda item: item[2])
        found = _hatch_over(ctx, rungs, top)
        if found is None:
            return "fail", (f"{name} covers its rungs with no hatch (FurnitureType.hatch) "
                            "whose clear opening holds them")
        hatch, hspec = found
        if hspec.inside_release is False:
            return "fail", (f"hatch {hatch.tag} does not release from inside; R310.4 wants "
                            "no key, tool or special knowledge")
        if hspec.inside_release is None:
            return "unknown", (f"hatch {hatch.tag} states no inside release (R310.4: no "
                               "key, tool or special knowledge)")
        via = (f" through hatch {hatch.tag} ({hspec.clear_width.inches:.1f}\" x "
               f"{hspec.clear_depth.inches:.1f}\" clear, inside release)")
    else:
        name, poly, top = max(exits, key=lambda item: item[2])
    gap = (top - stepped(top)) / .0254
    onward = _onward(ctx, poly, top, grade)
    if onward is None:
        return "unknown" if not ctx.model.stairs else "fail", (
            f"exits onto {name} ({gap:.1f}\" above the rung stepped from) but no stair joins it "
            "to "
            "grade")
    return "pass", f"{_ladder_text(obj, spec)} exits{via} onto {name}, then {onward} to grade"


def _ladder_text(obj, spec) -> str:
    return (f"{obj.tag} ({spec.rung_count} rungs at {spec.rung_spacing.inches:.0f}\", "
            f"{spec.rung_inside_width.inches:.0f}\" wide, "
            f"{spec.rung_projection.inches:.0f}\" proud)")


def _beds(ctx, foot: Polygon, grade: float):
    """``(tag, polygon, top)`` of each planting bed beside the ladder: open ground, so a yard.
    An unset ground is site grade."""
    for bed in ctx.plan.all_elements():
        if not isinstance(bed, PlantingBed) or len(bed.outline) < 3:
            continue
        top = bed.ground_elevation.meters if bed.ground_elevation is not None else grade
        poly = Polygon([p.xy_m for p in bed.outline])
        if poly.is_valid and poly.distance(foot) <= _EXIT_REACH_M:
            yield bed.tag, poly, top


def _planted(ctx, bed_tag: str) -> str:
    """What stands on the bed stepped onto; plants are named, not graded as obstacles."""
    bed = ctx.plan.by_tag(bed_tag)
    plant = next((t for t in ctx.plan.library.plant_types if t.tag == bed.type_ref), None)
    if plant is None:
        return ""
    height = plant.mature_height
    tall = f", {height.inches:.0f}\" mature" if height is not None else ""
    return f" (planted with {plant.common_name or plant.tag}{tall}; plants are not graded)"


def _onward(ctx, poly: Polygon, top: float, grade: float) -> str | None:
    """The stair that joins ``poly`` (at ``top``) down to grade, by tag, or ``None``."""
    for stair in ctx.model.stairs:
        if (stair.base_elevation_m is None or stair.arrival_elevation_m is None
                or len(stair.outline) < 3
                or abs(stair.arrival_elevation_m - top) > _ON_FLOOR_TOL_M):
            continue
        ring = Polygon(stair.outline)
        if not ring.is_valid or ring.distance(poly) > _JOIN_REACH_M:
            continue
        if stair.base_elevation_m - grade <= MAX_STAIR_RISER.meters + 1e-6:
            return stair.tag
    return None
