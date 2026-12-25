"""Site-plan drawing IR derived from the shared project coordinate frame.

Real C-101: a contour basemap under the parcel ring, setback lines +
dimensions, utility runs, spot elevations, downhill drainage arrows, and foundation
grade-away callouts (R401.3), layered on top of the footprint/footing content
(→ Permit-ready plan set Phase 4).

This module draws the site's **geometry**. Everything the sheet *says about the parcel* —
lot-line dimensions and bearings, setback numbers, easements, street/right-of-way, erosion
control, benchmark, and the zoning coverage table — lives in ``siteplan_annotate``, split
out when C3's zoning content would have pushed this file past the 500-line rule.
"""

from __future__ import annotations

import math

from typehaus.emit.draw._shared import to_in as _in
from typehaus.emit.draw.grounding_plan import emit_site as emit_site_grounding
from typehaus.emit.draw.lineweights import CUT, LIGHT, PROFILE
from typehaus.emit.draw.plan_window_wells import emit_site_window_wells
from typehaus.emit.draw.scene import (
    Polyline,
    Scene,
    SceneBuilder,
    Symbol,
)
from typehaus.emit.draw.schedule_block import ScheduleBlock
from typehaus.emit.draw.siteplan_annotate import emit_site_annotations
from typehaus.emit.draw.siteplan_labels import add_point_label
from typehaus.emit.draw.siteplan_planting import emit_site_planting
from typehaus.emit.draw.siteplan_topo import emit_contours, emit_spot_elevations
from typehaus.emit.draw.typography import TEXT_PT
from typehaus.resolve.assembly_material import is_flatwork
from typehaus.resolve.building_enclosures import foundation_enclosures
from typehaus.resolve.lot_falls import paving_falls, spot_falls
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.solid_categories import in_slab_family


def build_site_plan(model: ResolvedModel,
                    collect: list[ScheduleBlock] | None = None) -> Scene:
    """Show every freestanding footprint together instead of reusing a floor plan for C-101.

    A house can intentionally contain disconnected structures. The site sheet projects
    footprints in their shared north-coordinate frame; it does not infer that the garage,
    garden, or breezeway belong to the main building envelope.
    """
    builder = SceneBuilder(name="site-plan", units="in")
    site = model.plan.project.site
    emit_contours(builder, site)  # drawn under everything else
    _emit_roofs_or_wall_footprints(builder, model)
    _emit_foundation_and_post_supports(builder, model)
    emit_site_window_wells(builder, model)
    _emit_flatwork(builder, model)
    _emit_drainage_overlay(builder, model)
    emit_site_planting(builder, model)
    emit_site_annotations(builder, model, site, collect)
    _emit_utilities(builder, site, model)
    emit_spot_elevations(builder, site)
    _emit_foundation_grading(builder, model, site)
    _emit_impervious_grading(builder, model, site)
    return builder.build()


def _emit_foundation_grading(builder: SceneBuilder, model: ResolvedModel, site) -> None:
    """Arrow + slope callout at each grade spot within 10' of a building's foundation: the
    falls ``code.R401_3_grading`` grades (``resolve/lot_falls``)."""
    for index, fall in enumerate(spot_falls(site, foundation_enclosures(model))):
        if fall.spot.kind == "grade":
            _fall_arrow(builder, fall.foot, fall.at, "C-TOPO-GRAD")
            add_point_label(builder, key=f"foundation-grade-{index}",
                            text=f"{fall.slope * 100:.0f}% AWAY", target=_in(fall.at),
                            layer="C-TOPO-GRAD", height_pt=TEXT_PT, priority=55,
                            preferred_direction=(1.0, -1.0))


def _emit_impervious_grading(builder: SceneBuilder, model: ResolvedModel, site) -> None:
    """Each walk, patio and slab dashed, and an arrow with its slope from the edge nearest a
    foundation to the farthest: the falls ``code.R401_3_impervious`` grades."""
    for surface in site.impervious_surfaces:
        if len(surface.outline) >= 2:
            builder.add(Polyline(points=tuple(_in(p.xy_m) for p in surface.outline), closed=True,
                                 layer="C-TOPO-IMPV", lineweight=PROFILE, linetype="DASHED"))
    for fall in paving_falls(site, foundation_enclosures(model)):
        _fall_arrow(builder, fall.near, fall.far, "C-TOPO-IMPV")
        mid = ((fall.near[0] + fall.far[0]) / 2, (fall.near[1] + fall.far[1]) / 2)
        add_point_label(builder, key=f"impervious-grade-{fall.surface.label}",
                        text=f"{fall.surface.label.upper()} {fall.slope * 100:.0f}% AWAY",
                        target=_in(mid), layer="C-TOPO-IMPV", height_pt=TEXT_PT,
                        priority=55, preferred_direction=(1.0, -1.0))


def _fall_arrow(builder: SceneBuilder, tail, tip, layer: str) -> None:
    builder.add(Polyline(points=(_in(tail), _in(tip)), layer=layer, lineweight=PROFILE))
    builder.add(Symbol(name="span-arrow", insert=_in(tip),
                       rotation=math.degrees(math.atan2(tip[1] - tail[1], tip[0] - tail[0])),
                       scale=10.0, layer=layer))


#: How far over grade a ground floor may stand; the floor above it is a storey higher.
_GROUND_FLOOR_OVER_GRADE_M = 1.5


def _ground_storeys(model: ResolvedModel) -> set[str]:
    """Storeys at or below the ground floor that have rooms: basements and the floor at grade.
    A dwelling with no room and no roof anywhere (a walled garden, a house not yet roomed)
    counts them without."""
    plan = model.plan
    grade = plan.project.site.grade
    limit = (grade.meters if grade else 0.0) + _GROUND_FLOOR_OVER_GRADE_M
    roomed = {room.storey for room in model.rooms}
    built = {plan.building_of(tag) for tag in roomed | {roof.storey for roof in model.roofs}}
    bare = {b.tag for b in plan.buildings() if b.kind == "dwelling"} - built
    return {s.tag for s in plan.storeys if s.elevation.meters <= limit
            and (s.tag in roomed or plan.building_of(s.tag) in bare)}


def _emit_roofs_or_wall_footprints(builder: SceneBuilder, model: ResolvedModel) -> None:
    roofs_by_storey = {roof.storey for roof in model.roofs}
    for roof in model.roofs:
        builder.add(Polyline(points=tuple(_in(point) for point in roof.footprint), closed=True,
                             layer="A-SITE-ROOF", lineweight=CUT, uid=roof.uid, tag=roof.tag))
        _label(builder, roof.uid, roof.tag, roof.footprint)

    # A structure with no roof on its ground storeys shows their walls instead.
    bare = _ground_storeys(model) - roofs_by_storey
    for wall in model.walls:
        if wall.storey not in bare:
            continue
        builder.add(Polyline(points=(_in(wall.axis[0]), _in(wall.axis[1])), layer="A-SITE-WALL",
                             lineweight=CUT, uid=wall.uid, tag=wall.tag))


def _emit_foundation_and_post_supports(builder: SceneBuilder, model: ResolvedModel) -> None:
    for solid in model.solids:
        if solid.category not in {"footing", "pad"}:
            continue
        builder.add(Polyline(points=tuple(_in(point) for point in solid.outline),
                             closed=True, layer="A-SITE-FOUND", lineweight=PROFILE,
                             uid=solid.uid, tag=solid.tag))


def _emit_flatwork(builder: SceneBuilder, model: ResolvedModel) -> None:
    """Walks and drives, with their planting voids: site work, drawn here and on no floor plan."""
    for solid in sorted(model.solids, key=lambda s: s.uid):
        if not in_slab_family(solid.category) or not is_flatwork(model.plan, solid):
            continue
        builder.add(Polyline(points=tuple(_in(p) for p in solid.outline), closed=True,
                             layer="A-SLAB", lineweight=PROFILE, uid=solid.uid, tag=solid.tag))
        for tag in getattr(model.plan.by_tag(solid.tag), "openings", ()):
            ring = getattr(model.plan.by_tag(tag), "outline", ())
            if len(ring) >= 3:
                builder.add(Polyline(points=tuple(_in(p.xy_m) for p in ring), closed=True,
                                     layer="A-SLAB", lineweight=LIGHT, tag=tag))


#: Buried stormwater draws dashed; the hung/surface family (gutter, leader, pit cover)
#: draws solid — the convention the P-2xx drainage plans use, carried onto the site sheet.
_BURIED_DRAINAGE = frozenset({"drain_tile", "french_drain", "drywell", "leader_extension",
                              "rain_garden_stone", "area_drain_riser"})


def _emit_drainage_overlay(builder: SceneBuilder, model: ResolvedModel) -> None:
    """Where the roof water goes once it leaves the building (R801.3 story, on one sheet).

    The site plan shows grade falling away and the surveyed low points, but nothing of the
    system built to use them: the gutters, the leaders down the walls, the buried tile and
    the drywells were absent, so the sheet answered "which way does water fall" without
    answering "and what carries it there". One overlay, drawn from the same resolved solids
    the stormwater IFC system groups (``vocabulary/trades.py::DRAINAGE_CATEGORIES``).
    """
    from typehaus.vocabulary.trades import DRAINAGE_CATEGORIES

    labelled: set[str] = set()
    for solid in sorted(model.solids, key=lambda s: s.uid):
        category = (solid.category or "").lower()
        if category not in DRAINAGE_CATEGORIES:
            continue
        points = tuple(_in(p) for p in solid.outline)
        if len(points) < 2:
            continue
        builder.add(Polyline(
            points=points, closed=True, layer="C-STRM-DRAN", lineweight=PROFILE,
            linetype="DASHED" if category in _BURIED_DRAINAGE else "CONTINUOUS",
            uid=solid.uid, tag=solid.tag))
        # Pits and wells get a name — they are the destinations the arrows on this sheet
        # point toward; labelling every gutter band would bury the basemap instead.
        base = (solid.tag or "").rstrip("0123456789").rstrip("-")
        if category in {"sump", "drywell", "area_drain"} and base and base not in labelled:
            labelled.add(base)
            x = sum(p[0] for p in points) / len(points)
            y = max(p[1] for p in points)
            add_point_label(builder, key=f"drainage-{base}", text=base, target=(x, y),
                            layer="C-STRM-DRAN", height_pt=TEXT_PT, priority=50,
                            preferred_direction=(0.0, 1.0))


def _emit_utilities(builder: SceneBuilder, site, model: ResolvedModel) -> None:
    emit_site_grounding(builder, model, text_pt=TEXT_PT)  # rods, counterpoise, PV down-lead
    for utility_index, line in enumerate(site.utilities):
        path = [p.xy_m for p in line.path]
        if len(path) < 2:
            continue
        layer = f"C-UTIL-{line.kind.value.upper()}"
        builder.add(Polyline(points=tuple(_in(p) for p in path), layer=layer,
                             lineweight=PROFILE, linetype="DASHED"))
        entry = line.entry.xy_m
        builder.add(Symbol(name="utility-entry", insert=_in(entry), layer=layer))
        add_point_label(builder, key=f"utility-{utility_index}-{line.kind.value}",
                        text=line.kind.value.upper(), target=_in(entry), layer=layer,
                        height_pt=TEXT_PT, priority=75)


def _label(builder: SceneBuilder, key: str, tag: str,
           footprint: list[tuple[float, float]]) -> None:
    if not footprint:
        return
    x = sum(point[0] for point in footprint) / len(footprint)
    y = sum(point[1] for point in footprint) / len(footprint)
    add_point_label(builder, key=f"footprint-{key}", text=tag, target=_in((x, y)),
                    layer="A-SITE-ANNO", height_pt=TEXT_PT, priority=45,
                    preferred_direction=(0.0, 0.0), leader=False,
                    avoid_obstacles=False)
