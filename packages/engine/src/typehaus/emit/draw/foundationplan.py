"""S-100 foundation sheet → drawing IR.

What a foundation crew forms and pours: walls, footings, pads, slabs, drain tile, cast-in
anchors, straps and sleeves, each keyed by a mark to a schedule beside the plan. Every value is
read off the ``ResolvedModel``; what it does not carry is an open item on the sheet.
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

from shapely.geometry import LineString, Point, Polygon

from typehaus.emit.draw._shared import PLAN_RESERVATION_SCALE
from typehaus.emit.draw.foundation_cuts import emit_wall_cuts
from typehaus.emit.draw.foundation_dimensions import foundation_tiers
from typehaus.emit.draw.foundation_geometry import foundation_runs
from typehaus.emit.draw.foundation_holds import cast_holds
from typehaus.emit.draw.foundation_labels import (
    LANE_PT,
    Label,
    add_label,
    area_label,
    point_label,
    run_label,
)
from typehaus.emit.draw.foundation_legend import (
    KeyRow,
    clear_corner,
    emit_legend,
    key_rows,
    legend_size,
)
from typehaus.emit.draw.foundation_linework import plan_geometry, standing_posts, sumps, tile_lines
from typehaus.emit.draw.foundation_locations import step_station
from typehaus.emit.draw.foundation_marks import (
    FoundationMarks,
    bearing_solids,
    cast_sleeves,
    footing_steps,
    foundation_marks,
)
from typehaus.emit.draw.foundation_notes import foundation_general_notes, radon_control_notes
from typehaus.emit.draw.foundation_open_items import foundation_open_items
from typehaus.emit.draw.foundation_openings import opening_labels
from typehaus.emit.draw.foundation_reinforcement import column_size_text, electrode_footings
from typehaus.emit.draw.foundation_schedule import build_foundation_schedules, slab_use
from typehaus.emit.draw.foundation_views import (
    VIEW,
    WHOLE,
    Part,
    clipped,
    emit_match_line,
    match_line,
)
from typehaus.emit.draw.open_items import open_items_table
from typehaus.emit.draw.place import by_rule, drawn_place
from typehaus.emit.draw.plan_details import emit_plan_details, foundation_details
from typehaus.emit.draw.plan_series import drawn_once
from typehaus.emit.draw.scene import Hatch, Polyline, Scene, SceneBuilder
from typehaus.emit.draw.schedule_block import (
    BlockMetrics,
    NoteBlock,
    ScheduleBlock,
    emit_block_columns,
    metrics_for,
)
from typehaus.emit.draw.structural_common import elevation_text
from typehaus.emit.draw.structural_dimensions import drawn_box, emit_structural_tiers
from typehaus.emit.draw.typography import DIM_STRING_PT, inches_16th_m, model_in_per_pt
from typehaus.emit.draw.view_index import view_index
from typehaus.model.mep import Sump
from typehaus.quantities import M_PER_IN
from typehaus.resolve.ground_slabs import slabs_on_grade
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.overlay import polygons
from typehaus.resolve.solid_categories import in_slab_family

if TYPE_CHECKING:
    from typehaus.jurisdictions import JurisdictionProfile

_ABREAST_M = 6.0 * M_PER_IN
_BLOCK_ORDER = ("FOOTING AND PAD", "LOCATIONS", "WALL SCHEDULE", "REINFORCEMENT", "HOLD-DOWNS",
                "COLUMN", "NOTES", "OPEN ITEMS", "SLEEVE", "BED", "ANCHOR", "RADON", "SLAB")
#: A leader runs up or down off a step, not along the wall it is in.
_STEP_ANGLES = (*range(30, 121, 15), *range(240, 331, 15))
TIE_TEXT = "TIE POINT T"  #: the corner that registers the two sheets


def has_foundation_content(model: ResolvedModel) -> bool:
    """Whether S-100 has anything real to show."""
    return (
        any(wall.is_foundation for wall in model.walls)
        or any(solid.category in {"footing", "pad"} or in_slab_family(solid.category)
               for solid in model.solids)
    )


def build_foundation_plan(model: ResolvedModel,
                          profile: JurisdictionProfile | None = None,
                          metrics: BlockMetrics | None = None,
                          dimension_scale: float = PLAN_RESERVATION_SCALE,
                          collect: list[ScheduleBlock] | None = None,
                          part: Part = WHOLE) -> Scene:
    """The foundation plan with its schedules and notes; with ``collect`` the plan alone, the
    blocks handed over. ``part`` draws one side of the match line, where it stands."""
    if not has_foundation_content(model):
        return SceneBuilder(name="foundation-plan", units="in").build()
    marks = foundation_marks(model)
    scale = dimension_scale
    geometry = plan_geometry(model, marks, scale)
    b = SceneBuilder(name="foundation-plan", units="in")
    _emit_part(b, model, marks, geometry, part, scale)
    _emit_key(b, model, marks, part, scale)
    points = [p for n in clipped(geometry.nodes, part) if isinstance(n, Polyline)
              for p in n.points]
    # No trial scale changes the schedules.
    blocks = drawn_once(("foundation schedules", part), lambda: _schedule_blocks(
        model, marks, profile, part))
    emit_block_columns(b, blocks, points,
                       metrics or metrics_for(points), collect=collect)
    return b.build()


def _emit_part(b: SceneBuilder, model: ResolvedModel, marks: FoundationMarks, geometry: Scene,
               part: Part, scale: float) -> None:
    """Its linework, callouts, dimensions, and match line or title."""
    per_pt = model_in_per_pt(scale)
    for node in clipped(geometry.nodes, part):
        b.add(node)
    # Extents of the work itself, not of anything lettered.
    xs = [p[0] for n in b.build().nodes if isinstance(n, Polyline) for p in n.points]
    ys = [p[1] for n in b.build().nodes if isinstance(n, Polyline) for p in n.points]
    within = (min(xs), min(ys), max(xs), max(ys))
    match = SceneBuilder(name="match-line", units="in")
    if part is not WHOLE:
        emit_match_line(match, part, within[0] - 20.0 * per_pt, within[2] + 30.0 * per_pt,
                        _past_the_line(model, part), DIM_STRING_PT, 8.0 * per_pt)
    emit_wall_cuts(b, model, part, scale)
    emit_plan_details(b, [found for found in foundation_details(model)
                          if part.holds(found.run.at(0.5)[1])], scale,
                      [at for _lower, _upper, at in footing_steps(model)], match.build().nodes)
    emit_structural_tiers(b, foundation_tiers(model, part), scale, kind="foundation")
    for node in match.build().nodes:
        b.add(node)
    # No callout past a match line; the lane outside the work is only on the free sides.
    lane = LANE_PT * per_pt
    room = (within[0], part.lo / M_PER_IN + lane if part.beyond is not None else within[1],
            within[2], part.hi / M_PER_IN - lane if part.beyond is None and part is not WHOLE
            else within[3])
    for label in _labels(model, marks, part, scale, room, within):
        add_label(b, label)
    if part.tie is not None:
        add_label(b, point_label(f"foundation:tie-{part.name}", TIE_TEXT, part.tie, 0.0,
                                 scale, within, 95, first=150))


def _past_the_line(model: ResolvedModel, part: Part) -> str:
    other = next(p for p in match_line(model) or () if p.view != part.view)
    side = "SOUTH" if part.beyond is not None else "NORTH"
    where = view_index(model).where(other.view)
    return (f"MATCH LINE. {other.name} FOUNDATION, {side}" + (f": SEE {where}" if where else "")
            + f". {TIE_TEXT} IS ON BOTH SHEETS.")


# --- callouts ---------------------------------------------------------------------------


def _labels(model: ResolvedModel, marks: FoundationMarks, part: Part, scale: float,
            within, outer) -> list[Label]:
    out = [run_label(run, index, scale, within)
           for index, run in enumerate(foundation_runs(model, marks)) if part.holds(run.at(0.5)[1])]
    posts = standing_posts(model)
    on_pad: dict[str, list] = {}
    for post in posts:
        on_pad.setdefault(post.supported_by or "", []).append(post)
    pads = [s for s in bearing_solids(model) if s.category == "pad"]
    for solid in pads:
        shape = Polygon(solid.outline)
        carried = sorted({marks.column.get(p.tag) or f"{column_size_text(p)} POST"
                          for p in on_pad.get(solid.tag, ())})
        at = (shape.centroid.x, shape.centroid.y)
        half = max(shape.bounds[2] - at[0], shape.bounds[3] - at[1])
        if part.holds(at[1]):
            out.append(point_label(f"foundation:pad-{solid.tag}",
                                   " / ".join([marks.pad[solid.tag], *carried]), at, half, scale,
                                   within, 70))
    pad_tags = {s.tag for s in pads}
    for post in posts:
        x, y = post.position.xy_m
        if post.tag in marks.column and post.supported_by not in pad_tags and part.holds(y):
            out.append(point_label(f"foundation:post-{post.tag}", marks.column[post.tag], (x, y),
                                   0.15, scale, within, 65))
    out += opening_labels(model, part, scale, within)
    out += _slab_labels(model, marks, part, scale, within)
    for well in model.window_wells:
        shape = Polygon(well.inner_ring)
        if well.cast is not None and part.holds(shape.centroid.y):
            slab = f"{inches_16th_m(well.cast.slab_thickness_m)} SLAB, SEE NOTE"
            name = well.name.upper()
            out.append(area_label(f"foundation:court-{well.tag}", f"{name}\n{slab}",
                                  name, shape, scale, within,
                                  [Polygon(r) for r in well.cast.opening_rings]))
            for n, ring in enumerate(well.cast.opening_rings):
                spot = Polygon(ring).centroid
                out.append(point_label(f"foundation:court-{well.tag}-open-{n}", "STONE",
                                       (spot.x, spot.y), 0.15, scale, within, 65))
            if well.cast.notch_ring is not None:
                spot = Polygon(well.cast.notch_ring).centroid
                out.append(point_label(f"foundation:court-{well.tag}-notch", "LOW WALL, SEE NOTE",
                                       (spot.x, spot.y), 0.15, scale, within, 65))
    for index, (lower, upper, at) in enumerate(footing_steps(model)):
        if part.holds(at[1]):
            out.append(point_label(
                f"foundation:step-{index}",
                "\n".join(filter(None, (
                    f"STEP {inches_16th_m(upper.z0_m - lower.z0_m)}",
                    step_station(model, lower, upper),
                    f"{elevation_text(lower.z0_m)} TO", elevation_text(upper.z0_m)))), at,
                0.2, scale, within, 47, _STEP_ANGLES))
    for hold in cast_holds(model):
        if part.holds(hold.at[1]):
            out.append(point_label(f"foundation:hold-{hold.tag}", hold.mark, hold.at, 0.05, scale,
                                   outer, 90, bare=True, first=45))
    groups = _sleeve_groups(model)
    spots = [Point([s.center for s in group][0]) if len(group) == 1
             else LineString([s.center for s in group]).centroid for group in groups]
    for group, spot in zip(groups, spots, strict=True):
        x, y = spot.x, spot.y
        near = min((p for p in spots if p is not spot), key=spot.distance, default=None)
        # A number stands on the side away from the next sleeve, so the two are never confused.
        away = (round(math.degrees(math.atan2(y - near.y, x - near.x)) / 30.0) * 30 % 360
                if near is not None and spot.distance(near) < 1.0 else 90)
        if part.holds(y):
            out.append(point_label(f"foundation:sleeve-{group[0].tag}",
                                   ", ".join(marks.sleeve[s.tag] for s in group), (x, y), 0.03,
                                   scale, outer, 85, bare=True, first=away))
    for solid in model.solids:
        words = ("DISHED TO FLOOR DRAIN" if solid.dish is not None and solid.category == "slab"
                 else "AREA DRAIN" if solid.category == "area_drain" else "")
        at = Polygon(solid.outline).centroid if words else None
        if at is not None and part.holds(at.y):
            out.append(point_label(f"foundation:drain-{solid.tag}", words, (at.x, at.y), 0.1,
                                   scale, within, 45))
    elements = {e.tag: e for e in model.plan.all_elements() if isinstance(e, Sump)}
    for sump in sumps(model):
        shape = Polygon(sump.outline)
        radon = getattr(elements.get(sump.tag), "radon_vent", False)
        if part.holds(shape.centroid.y):
            out.append(point_label(f"foundation:sump-{sump.tag}",
                                   "SUMP, RADON VENT" if radon else "SUMP",
                                   (shape.centroid.x, shape.centroid.y), 0.24, scale, within, 90))
    return out


def _sleeve_groups(model: ResolvedModel) -> list[list]:
    """Sleeves set side by side share one label; their numbers run on."""
    groups: list[list] = []
    for sleeve in cast_sleeves(model):
        if groups and Point(sleeve.center).distance(Point(groups[-1][-1].center)) < _ABREAST_M:
            groups[-1].append(sleeve)
        else:
            groups.append([sleeve])
    return groups


def _slab_labels(model: ResolvedModel, marks: FoundationMarks, part: Part, scale: float,
                 within) -> list[Label]:
    slabs = slabs_on_grade(model)
    out = []
    for slab in slabs:
        shape = Polygon(slab.outline)
        for hole in slab.voids:
            shape = shape.difference(Polygon(hole))
        for other in slabs:
            if other.z1_m > slab.z1_m + 0.02 and other.tag != slab.tag:
                shape = shape.difference(Polygon(other.outline))
        visible = max(polygons(shape), key=lambda p: p.area, default=None)
        if visible is None or not part.holds(visible.representative_point().y):
            continue
        mark = marks.slab[slab.tag]
        long = (f"{mark} {slab_use(model, slab).upper()}\n{inches_16th_m(slab.z1_m - slab.z0_m)} "
                f"CONCRETE\nTOP EL. {elevation_text(slab.z1_m)}")
        taken = [Polygon(f.outline) for f in bearing_solids(model)
                 if Polygon(f.outline).intersects(visible)]
        taken += [LineString(pair).buffer(0.02) for line in tile_lines(model)
                  for pair in zip(line, line[1:], strict=False)]
        taken += [Point(s.center).buffer(0.25) for s in cast_sleeves(model)]
        out.append(area_label(f"foundation-slab:{slab.tag}", long, mark, visible, scale, within,
                              taken))
    return out


# --- key, schedules ---------------------------------------------------------------------


def _key(model: ResolvedModel, prefixes: set[str], *, sleeves: bool, tile: bool = True,
         straps: bool = True, anchors: bool = True, electrode: bool = True) -> list[KeyRow]:
    """The key's rows; a flag is False where the plan it stands on draws none."""
    spec = next((bed.drain_tile_spec for bed in model.footing_beddings
                 if bed.drain_tile and bed.drain_tile_spec is not None), None)
    size = f"{inches_16th_m(spec.diameter_m)} drain tile" if spec is not None else "Drain tile"
    cast = sum(1 for s in model.solids if s.category == "connector_embedded")
    return key_rows(
        prefixes, sleeves=sleeves,
        tile=(f"{size} at the footing edge, drawn off it"
              if tile and any(bed.drain_tile for bed in model.footing_beddings) else ""),
        straps=straps and bool(cast_holds(model)),
        anchors=anchors and cast > len(model.embedded_straps),
        electrode=electrode and bool(electrode_footings(model)))


def symbol_key(model: ResolvedModel) -> list[KeyRow]:
    """Every row the foundation sheets may key, for the symbol sheet."""
    return _key(model, _prefixes(foundation_marks(model)), sleeves=bool(cast_sleeves(model)))


def _emit_key(b: SceneBuilder, model: ResolvedModel, marks: FoundationMarks, part: Part,
              scale: float) -> None:
    scene = b.build()
    drawn = {getattr(n, "layer", "") for n in scene.nodes}
    set_in = [len(n.boundary) for n in scene.nodes
              if isinstance(n, Hatch) and n.layer == "S-FNDN-ANCH"]  # a strap is a triangle
    rows = _key(model, _prefixes(marks),
                sleeves=any(part.holds(s.center[1]) for s in cast_sleeves(model)),
                tile="P-STRM-TILE" in drawn, straps=3 in set_in, anchors=4 in set_in,
                electrode="E-GRND" in drawn)
    if part.view != VIEW and (where := view_index(model).cite(VIEW)):
        rows.append(KeyRow(f"Schedules and notes are on {where} and this sheet",
                           lambda _at, _pt: []))
    box = drawn_box(scene.nodes, scale)
    assert box is not None
    width, height = legend_size(rows, scale)
    per_pt = model_in_per_pt(scale)
    at = clear_corner(scene, (width, height), box, scale) or (
        box[2] + 30.0 * per_pt, box[1] + height)
    emit_legend(b, rows, at, scale)


def _prefixes(marks: FoundationMarks) -> set[str]:
    every = (marks.wall, marks.footing, marks.bed, marks.pad, marks.column, marks.slab, marks.beam)
    return {mark.rstrip("0123456789") for table in every for mark in table.values()}


def _schedule_blocks(model: ResolvedModel, marks: FoundationMarks,
                     profile: JurisdictionProfile | None = None,
                     part: Part = WHOLE) -> list[ScheduleBlock]:
    """What the plan is read with first; what overflows is what can be read apart from it."""
    blocks: list[ScheduleBlock] = [
        *build_foundation_schedules(model, part),
        NoteBlock(title="FOUNDATION NOTES", notes=tuple(foundation_general_notes(model, profile))),
        *([table] if (table := open_items_table(
            model, foundation_open_items(model, profile))) else []),
        *([NoteBlock(title=f"RADON CONTROL{by_rule(drawn_place(model).rules.radon).upper()}",
                     notes=tuple(radon))] if (radon := radon_control_notes(model)) else [])]
    return sorted(blocks, key=lambda block: next(
        (i for i, name in enumerate(_BLOCK_ORDER) if name in block.title), 0))


__all__ = ["build_foundation_plan", "has_foundation_content"]
