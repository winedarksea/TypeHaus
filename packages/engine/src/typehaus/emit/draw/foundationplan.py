"""S-100 foundation sheet → drawing IR (→ 20 §Drawing IR, → 30 §Sheets).

What a foundation crew forms and pours: walls, footings, pads, slabs, drain tile, cast-in
anchors, straps and sleeves, each keyed by a mark to a schedule beside the plan. Every value is
read off the ``ResolvedModel``; what it does not carry is an open item on the sheet.
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

from shapely.geometry import LineString, Point, Polygon

from typehaus.emit.draw._shared import PLAN_RESERVATION_SCALE
from typehaus.emit.draw.annotation_scene import resolve_scene_annotations
from typehaus.emit.draw.foundation_dimensions import foundation_tiers
from typehaus.emit.draw.foundation_frost_notes import frost_notes
from typehaus.emit.draw.foundation_geometry import (
    foundation_runs,
    polygons,
)
from typehaus.emit.draw.foundation_labels import (
    LANE_PT,
    Label,
    add_label,
    area_label,
    emit_detail_refs,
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
from typehaus.emit.draw.foundation_linework import (
    plan_geometry,
    standing_posts,
    sumps,
    tile_lines,
)
from typehaus.emit.draw.foundation_marks import (
    FoundationMarks,
    bearing_solids,
    cast_sleeves,
    footing_steps,
    foundation_marks,
    slabs_on_grade,
)
from typehaus.emit.draw.foundation_notes import foundation_general_notes, radon_control_notes
from typehaus.emit.draw.foundation_open_items import open_items_schedule
from typehaus.emit.draw.foundation_reinforcement import column_size_text, electrode_footings
from typehaus.emit.draw.foundation_schedule import build_foundation_schedules, slab_use
from typehaus.emit.draw.foundation_views import (
    WHOLE,
    Part,
    clipped,
    emit_match_line,
    emit_view_title,
    match_line,
    merged_scenes,
)
from typehaus.emit.draw.scene import Frame, Polyline, Scene, SceneBuilder
from typehaus.emit.draw.schedule_block import (
    BlockMetrics,
    NoteBlock,
    ScheduleBlock,
    emit_block_columns,
    metrics_for,
)
from typehaus.emit.draw.structural_common import elevation_feet, inches
from typehaus.emit.draw.structural_dimensions import drawn_box, emit_structural_tiers
from typehaus.emit.draw.typography import DIM_STRING_PT, ROOM_NAME_PT, model_in_per_pt
from typehaus.model.mep import Sump
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.solid_categories import in_slab_family

if TYPE_CHECKING:
    from typehaus.checks.jurisdiction import JurisdictionProfile

_ABREAST_M = 6.0 * M_PER_IN
_BLOCK_ORDER = ("FOOTING AND PAD", "WALL SCHEDULE", "REINFORCEMENT", "COLUMN", "NOTES",
                "OPEN ITEMS", "SLAB", "BED", "ANCHOR", "RADON", "SLEEVE")
TIE_TEXT = "TIE POINT T"  #: the corner that registers the two parts
_VIEW_GAP_IN = 0.55  #: paper, between the parts of a broken plan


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
                          split: bool = False) -> Scene:
    """The foundation plan with its schedules and notes; with ``collect`` the plan alone, the
    blocks handed over. ``split`` breaks a long plan at a match line into two parts side by
    side (nothing changes where no clean break exists)."""
    if not has_foundation_content(model):
        return SceneBuilder(name="foundation-plan", units="in").build()
    marks = foundation_marks(model)
    scale = dimension_scale
    geometry = plan_geometry(model, marks, scale)
    parts = (match_line(model) if split else None) or (WHOLE,)
    placed, at_x, top = [], 0.0, 0.0
    for part in parts:
        scene = _part_scene(model, marks, geometry, part, scale)
        box = drawn_box(scene.nodes, scale)
        assert box is not None
        by = (0.0, 0.0) if not placed else (at_x - box[0], top - box[3])
        if not placed:
            top = box[3]
        placed.append((scene, by))
        at_x = box[2] + by[0] + _VIEW_GAP_IN * 12.0 / scale
    b = merged_scenes("foundation-plan", placed)
    _emit_key(b, model, marks, scale, split=len(parts) > 1)
    points = [p for n in geometry.nodes if isinstance(n, Polyline) for p in n.points]
    emit_block_columns(b, _schedule_blocks(model, marks, profile), points,
                       metrics or metrics_for(points), collect=collect)
    return b.build()


def splits(model: ResolvedModel) -> bool:
    """Whether this foundation is longer than a sheet likes and breaks cleanly in two."""
    return has_foundation_content(model) and match_line(model) is not None


build_foundation_plan.splits = splits  # type: ignore[attr-defined]


def _part_scene(model: ResolvedModel, marks: FoundationMarks, geometry: Scene, part: Part,
                scale: float) -> Scene:
    """One part: its linework, callouts, dimensions, match line and title."""
    per_pt = model_in_per_pt(scale)
    b = SceneBuilder(name="part", units="in")
    for node in clipped(geometry.nodes, part):
        b.add(node)
    # Extents of the work itself, not of anything lettered.
    xs = [p[0] for n in b.build().nodes if isinstance(n, Polyline) for p in n.points]
    ys = [p[1] for n in b.build().nodes if isinstance(n, Polyline) for p in n.points]
    within = (min(xs), min(ys), max(xs), max(ys))
    emit_detail_refs(b, model, scale, (part.lo, part.hi),
                     [at for _lower, _upper, at in footing_steps(model)])
    reach = emit_structural_tiers(b, foundation_tiers(model, part), scale)
    if part is not WHOLE:
        south = part.lo < -1e3
        other = "NORTH" if south else "SOUTH"
        emit_match_line(b, part, within[0] - 20.0 * per_pt, within[2] + 30.0 * per_pt,
                        f"MATCH LINE: SEE {other} PART. BOTH PARTS SHOW TIE POINT T.",
                        DIM_STRING_PT, 8.0 * per_pt)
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
    title = "FOUNDATION PLAN" + (f", {part.name}" if part.name else "")
    foot = (reach[1] if reach else within[1]) - 30.0 * per_pt
    emit_view_title(b, (within[0], foot), title, 190.0 * per_pt, ROOM_NAME_PT, per_pt)
    return b.build() if part is WHOLE else _settled(b.build(), scale)


def _settled(scene: Scene, scale: float) -> Scene:
    """``scene`` with its callouts placed, each part's kept to its own side of the sheet."""
    from typehaus.emit.draw.sheet_writer import ARCH_D

    box = drawn_box(scene.nodes, scale)
    assert box is not None
    return resolve_scene_annotations(scene, Frame(
        paper=ARCH_D, scale=scale, scale_label="",
        center=((box[0] + box[2]) / 2.0, (box[1] + box[3]) / 2.0),
        viewport=(0.0, 0.0, (box[2] - box[0]) * scale / 12.0,
                  (box[3] - box[1]) * scale / 12.0)))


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
    out += _slab_labels(model, marks, part, scale, within)
    for index, (lower, upper, at) in enumerate(footing_steps(model)):
        if part.holds(at[1]):
            out.append(point_label(
                f"foundation:step-{index}",
                f"STEP {inches(upper.z0_m - lower.z0_m)}\n{elevation_feet(lower.z0_m)} TO "
                f"{elevation_feet(upper.z0_m)}", at, 0.2, scale, within, 55))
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
        long = (f"{mark} {slab_use(model, slab).upper()}\n{inches(slab.z1_m - slab.z0_m)} "
                f"CONCRETE\nTOP EL. {elevation_feet(slab.z1_m)}")
        taken = [Polygon(f.outline) for f in bearing_solids(model)
                 if Polygon(f.outline).intersects(visible)]
        taken += [LineString(pair).buffer(0.02) for line in tile_lines(model)
                  for pair in zip(line, line[1:], strict=False)]
        taken += [Point(s.center).buffer(0.25) for s in cast_sleeves(model)]
        out.append(area_label(f"foundation-slab:{slab.tag}", long, mark, visible, scale, within,
                              taken))
    return out


# --- key, schedules ---------------------------------------------------------------------


def foundation_key(model: ResolvedModel, prefixes: set[str]) -> list[KeyRow]:
    """The plan's key, and the symbol sheet's."""
    tile = next((bed.drain_tile_spec for bed in model.footing_beddings
                 if bed.drain_tile and bed.drain_tile_spec is not None), None)
    any_tile = any(bed.drain_tile for bed in model.footing_beddings)
    size = f"{inches(tile.diameter_m)} drain tile" if tile is not None else "Drain tile"
    anchors = sum(1 for s in model.solids if s.category == "connector_embedded")
    return key_rows(prefixes, sleeves=bool(cast_sleeves(model)),
                    tile=f"{size} at the footing edge, drawn off it" if any_tile else "",
                    straps=bool(model.embedded_straps),
                    anchors=anchors > len(model.embedded_straps),
                    electrode=bool(electrode_footings(model)))


def _emit_key(b: SceneBuilder, model: ResolvedModel, marks: FoundationMarks, scale: float,
              *, split: bool) -> None:
    scene = b.build()
    rows = foundation_key(model, _prefixes(marks))
    box = drawn_box(scene.nodes, scale)
    assert box is not None
    width, height = legend_size(rows, scale)
    per_pt = model_in_per_pt(scale)
    if split:  # under the second part's title
        titles = [n for n in scene.nodes
                  if getattr(n, "content", "").startswith("FOUNDATION PLAN,")]
        last = max(titles, key=lambda n: n.anchor[0])
        at = (last.anchor[0], last.anchor[1] - 26.0 * per_pt)
    else:
        at = clear_corner(scene, (width, height), box, scale) or (
            box[2] + 30.0 * per_pt, box[1] + height)
    emit_legend(b, rows, at, scale)


def _prefixes(marks: FoundationMarks) -> set[str]:
    every = (marks.wall, marks.footing, marks.bed, marks.pad, marks.column, marks.slab, marks.beam)
    return {mark.rstrip("0123456789") for table in every for mark in table.values()}


def _schedule_blocks(model: ResolvedModel, marks: FoundationMarks,
                     profile: JurisdictionProfile | None = None) -> list[ScheduleBlock]:
    """What the plan is read with first; what overflows is what can be read apart from it."""
    from typehaus.checks.code.mn_residential.profile import DEFAULT_PROFILE_NAME, get_profile

    depth = (profile or get_profile(DEFAULT_PROFILE_NAME)).frost_depth_in
    replaced = frost_notes(model, depth, marks)[1] if depth is not None else []
    blocks: list[ScheduleBlock] = [
        *build_foundation_schedules(model),
        NoteBlock(title="FOUNDATION NOTES", notes=tuple(foundation_general_notes(model, profile))),
        open_items_schedule(model, replaced),
        NoteBlock(title="RADON CONTROL (MINN. R. 1303.2400 TO .2402)",
                  notes=tuple(radon_control_notes(model)))]
    return sorted(blocks, key=lambda block: next(
        (i for i, name in enumerate(_BLOCK_ORDER) if name in block.title), 0))


__all__ = ["build_foundation_plan", "has_foundation_content"]
