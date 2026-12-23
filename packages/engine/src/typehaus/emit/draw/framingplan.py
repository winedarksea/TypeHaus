"""S-101 floor framing: every framed deck on one level, what carries it and what holds it.

One level per sheet, not one deck, so a beam two decks share is one mark. Everything a
schedule lists is marked here; ``_claim`` keeps a shared element to one drawn node.
"""

from __future__ import annotations

import re
from collections.abc import Sequence

from shapely.geometry import LineString, MultiPoint, Polygon

from typehaus.emit.draw._shared import PLAN_RESERVATION_SCALE
from typehaus.emit.draw._shared import to_in as _in
from typehaus.emit.draw.elevation import display_facing
from typehaus.emit.draw.foundation_labels import add_label
from typehaus.emit.draw.foundation_legend import (
    KeyRow,
    _line,
    dot,
    dots,
    emit_legend,
    key_place,
)
from typehaus.emit.draw.framing_hardware import hardware_callouts, level_hardware
from typehaus.emit.draw.framing_labels import (
    hardware_labels,
    header_labels,
    mark_label,
    member_labels,
    opening_label,
    span_labels,
)
from typehaus.emit.draw.framing_layout import (
    SetOut,
    emit_layouts,
    floor_fields,
    layout_notes,
    set_out,
)
from typehaus.emit.draw.framing_levels import FramedLevel, framed_levels
from typehaus.emit.draw.framing_openings import (
    floor_openings,
    opening_marks,
    opening_schedule,
)
from typehaus.emit.draw.framing_schedule import (
    build_storey_framing_schedules,
    framing_open_items,
    storey_framing_notes,
)
from typehaus.emit.draw.framing_walls import emit_walls, wall_rows, walls_under
from typehaus.emit.draw.lineweights import CUT, LIGHT, PROFILE, REFERENCE
from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.open_items import open_items_table
from typehaus.emit.draw.plan_details import emit_plan_details, floor_details
from typehaus.emit.draw.scene import Polyline, Scene, SceneBuilder
from typehaus.emit.draw.schedule_block import (
    BlockMetrics,
    NoteBlock,
    ScheduleBlock,
    ScheduleTable,
    emit_block_columns,
    metrics_for,
)
from typehaus.emit.draw.structural_common import feet_inches
from typehaus.emit.draw.structural_dimensions import (
    BEARING,
    BEARING_WORDS,
    Tier,
    bearing_stations,
    emit_structural_tiers,
    line_stations,
    locating_tier,
    overall_tier,
    work_box,
)
from typehaus.emit.draw.truss_lines import truss_line_labels, with_truss_lines
from typehaus.emit.draw.typography import model_in_per_pt
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel, ResolvedWall

_DOT_PT = 2.2
_SAME_LINE_M = 0.003
_BESIDE_POST_M = 0.1524
_KEY_LAYER = "A-ANNO-SYMB"
_HEAVY = frozenset({"trimmer", "header", "sister_joist"})


def build_framing_plan(model: ResolvedModel, storey: str,
                       metrics: BlockMetrics | None = None,
                       dimension_scale: float = PLAN_RESERVATION_SCALE,
                       collect: list[ScheduleBlock] | None = None) -> Scene:
    """The S-101 scene for every framed deck on ``storey``."""
    b = SceneBuilder(name=f"framing-{storey}", units="in")
    levels = memo(model, ("framed_levels", storey), lambda: framed_levels(model, storey))
    if not levels:
        return b.build()
    scale = dimension_scale
    heavy = {wall.tag for level in levels
             for wall in (*level.declared_bearing_walls, *level.role_bearing_walls)}
    below = walls_below(model, levels)
    bearing = emit_walls(b, model, below, heavy)
    for level in levels:
        for member in level.floor.members:
            b.add(Polyline(points=(_in(member.p0), _in(member.p1)), layer="S-FRAM",
                           lineweight=PROFILE if member.category in _HEAVY else LIGHT,
                           uid=level.floor.uid, tag=member.child_key))

    from typehaus.emit.draw.winder_detail import emit_winder_framing

    for stair in model.stairs:
        if stair.storey == storey and stair.winder_turn is not None:
            emit_winder_framing(b, stair)
    seen: set[str] = set()
    marks = opening_marks(model, levels)
    labels = [label for level in levels for label in (
        *_openings(b, model, level, scale, seen, marks),
        *_beams_and_posts(b, model, level, scale, seen))]
    _headers(b, levels, seen)
    places = memo(model, ("level_hardware", storey), lambda: level_hardware(model, levels))
    per_pt = model_in_per_pt(scale)
    for point in dict.fromkeys(p for place in places for p in place.points):
        for node in dots(_in(point), _DOT_PT * per_pt, _KEY_LAYER):
            b.add(node)

    points = [p for n in b.build().nodes if isinstance(n, Polyline) for p in n.points]
    within = _bounds(points)
    blocked = [*bearing, *(Polygon([p.xy_m for p in opening.outline]) for opening in
                           floor_openings(model, levels))]
    for level in levels:
        labels += span_labels(b, level, scale, within, blocked)
    labels += header_labels(levels, scale, within)
    labels += member_labels(levels, scale, within)
    labels += truss_line_labels(model, levels, scale, within,
                                [p for place in places for p in place.points])
    labels += hardware_labels(hardware_callouts(places), scale, within)
    emit_plan_details(b, floor_details(model, levels, below), scale,
                      [label.target for label in labels])
    found = set_out(model, floor_fields(levels), below)
    inner = emit_layouts(b, found, scale, work_box(b, scale), within)
    emit_structural_tiers(b, _framing_tiers(model, levels, below), scale, inner=inner)
    for label in labels:
        add_label(b, label)
    rows = _key_rows(b, model, levels, bool(places), bool(heavy), len(below) > len(heavy))
    emit_legend(b, rows, key_place(b, rows, within, scale), scale)
    emit_block_columns(b, _blocks(model, levels, places, found), points,
                       metrics or metrics_for(points), collect=collect)
    return b.build()


#: A joist plan gains nothing past this, and its schedules need the paper.
build_framing_plan.largest = 0.375  # type: ignore[attr-defined]


def _bounds(points: Sequence[tuple[float, float]]) -> tuple[float, float, float, float]:
    xs, ys = zip(*points, strict=True)
    return min(xs), min(ys), max(xs), max(ys)


def _framing_tiers(model: ResolvedModel, levels: tuple[FramedLevel, ...],
                   below: Sequence[ResolvedWall]) -> list[Tier | None]:
    """Locating (bearing lines, posts, beams but not ledgers), the declared bearing lines c/c,
    and the overall of the walls below to their faces."""
    bearing = {wall.tag: wall for level in levels for wall in level.declared_bearing_walls}
    bearing_xs, bearing_ys = bearing_stations(model, bearing)
    others: tuple[dict[str, list[float]], ...] = ({"BEAM": [], "POST": []},
                                                  {"BEAM": [], "POST": []})
    beside = {beam.tag for beam, _post, _axis, _off in _beams_beside_posts(model, levels)}
    for level in levels:
        for post in level.posts:
            for kinds, at in zip(others, post.position.xy_m, strict=True):
                kinds["POST"].append(at)
        for beam, _span in level.beams:
            start, end = model.plan.by_tag(beam.start_node), model.plan.by_tag(beam.end_node)
            if start is not None and end is not None and not (beam.ledger_on
                                                              or beam.tag in beside):
                lines = line_stations([(start.position.xy_m, end.position.xy_m)])
                for kinds, found in zip(others, lines, strict=True):
                    kinds["BEAM"].extend(found)
    return [locating_tier((bearing_xs, others[0]), (bearing_ys, others[1])),
            Tier(BEARING, tuple(bearing_xs), tuple(bearing_ys), BEARING_WORDS),
            overall_tier(model, below)]


def _beams_beside_posts(model: ResolvedModel, levels: Sequence[FramedLevel]) -> list[tuple]:
    """``(beam, post, axis, offset m)``: a beam a few inches off a post's line, which a note
    sets out from the post, the string having no room for it."""
    posts = {post.tag: post for level in levels for post in level.posts}
    out = {}
    for level in levels:
        for beam, _span in level.beams:
            start, end = model.plan.by_tag(beam.start_node), model.plan.by_tag(beam.end_node)
            if start is None or end is None or beam.ledger_on:
                continue
            for axis, found in enumerate(line_stations([(start.position.xy_m,
                                                         end.position.xy_m)])):
                near = [(abs(at - post.position.xy_m[axis]), post.tag, at) for at in found
                        for post in posts.values()]
                if near and _SAME_LINE_M < min(near)[0] < _BESIDE_POST_M:
                    _gap, tag, at = min(near)
                    out[beam.tag] = (beam, posts[tag], axis, at - posts[tag].position.xy_m[axis])
    return list(out.values())


def _beside_notes(model: ResolvedModel, levels: Sequence[FramedLevel]) -> list[str]:
    marks = levels[0].marks
    return [f"{marks[beam.tag]} is centered {feet_inches(abs(off))} "
            f"{display_facing(model, (('west', 'east'), ('south', 'north'))[axis][off > 0.0])} "
            f"of the center of {marks[post.tag]}."
            for beam, post, axis, off in _beams_beside_posts(model, levels)]


def _bearing_storeys(levels: tuple[FramedLevel, ...]) -> list[str]:
    """The storeys below this one, in a stable order. Usually exactly one."""
    return sorted({level.bearing_storey for level in levels
                   if level.bearing_storey is not None})


def walls_below(model: ResolvedModel, levels: Sequence[FramedLevel]) -> list[ResolvedWall]:
    """The walls under these decks, and any other a schedule here names a header of."""
    decks = [MultiPoint([p for m in level.floor.members for p in (m.p0, m.p1)]).convex_hull
             for level in levels if level.floor.members]
    named = {w.tag for level in levels for w in level.declared_bearing_walls}
    named |= {wall.tag for level in levels for wall, _member, _opening in level.headers}
    storeys = _bearing_storeys(tuple(levels))
    return walls_under([w for w in model.walls if w.storey in storeys], decks, named)


def _openings(b: SceneBuilder, model: ResolvedModel, level: FramedLevel, scale: float,
              seen: set[str], marks: dict[str, str]) -> list:
    """Floor openings crossed, each with its mark, and its use where there is room."""
    labels = []
    for opening in floor_openings(model, (level,)):
        if not _claim(seen, opening.tag):
            continue
        outline = [point.xy_m for point in opening.outline]
        b.add(Polyline(points=tuple(_in(point) for point in outline), layer="S-FRAM-OPEN",
                       closed=True, lineweight=PROFILE, uid=opening.uid, tag=opening.tag))
        x0, y0, x1, y1 = Polygon(outline).bounds
        if len(outline) == 4:
            for ends in (((x0, y0), (x1, y1)), ((x0, y1), (x1, y0))):
                b.add(Polyline(points=tuple(_in(p) for p in ends), layer="S-FRAM-OPEN",
                               lineweight=REFERENCE))
        labels.append(opening_label(model, opening, marks[opening.tag],
                                    Polygon(outline), scale, _bounds([_in(p) for m in
                                    level.floor.members for p in (m.p0, m.p1)])))
    return labels


def _opening_member_marks(level: FramedLevel, opening_tag: str) -> str:
    """``FH1, TR1`` for the members framed round this opening, else ``""``."""
    marks = [level.marks[f"{level.floor.tag}/{member.category}/{member.profile}"]
             for member in level.floor.members if member.category in ("header", "trimmer")
             and re.fullmatch(rf"{member.category}-{re.escape(opening_tag)}(-\d+)+",
                              member.child_key)]
    return ", ".join(sorted(dict.fromkeys(marks)))


def _beams_and_posts(b: SceneBuilder, model: ResolvedModel, level: FramedLevel, scale: float,
                     seen: set[str]) -> list:
    """The load path under the deck: beams and posts at their size, marked."""
    from typehaus.resolve.framing.profiles import cross_section

    labels = []
    within = _bounds([_in(p) for m in level.floor.members for p in (m.p0, m.p1)])
    for beam, _span in level.beams:
        start, end = model.plan.by_tag(beam.start_node), model.plan.by_tag(beam.end_node)
        if start is None or end is None or not _claim(seen, beam.tag):
            continue
        p0, p1 = start.position.xy_m, end.position.xy_m
        half = cross_section(beam.size).width_m / 2.0
        ring = LineString([p0, p1]).buffer(half, cap_style=2).exterior.coords[:-1]
        b.add(Polyline(points=tuple(_in(p) for p in ring), layer="S-BEAM", closed=True,
                       lineweight=CUT, uid=beam.uid, tag=beam.tag))
        at = ((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0)
        labels.append(mark_label(f"framing:{beam.tag}", level.marks[beam.tag], at, half, scale,
                                  within, 90))
    for post in level.posts:
        if not _claim(seen, post.tag):
            continue
        solid = next((s for s in model.solids if s.tag == post.tag), None)
        at = post.position.xy_m
        outline = list(solid.outline) if solid is not None else [
            (at[0] + i * M_PER_IN, at[1] + j * M_PER_IN) for i, j in
            ((-1.75, -1.75), (1.75, -1.75), (1.75, 1.75), (-1.75, 1.75))]
        b.add(Polyline(points=tuple(_in(p) for p in outline), layer="S-COLS", closed=True,
                       lineweight=PROFILE, uid=post.uid, tag=post.tag))
        x0, _y0, x1, _y1 = Polygon(outline).bounds
        labels.append(mark_label(f"framing:{post.tag}", level.marks[post.tag], at,
                                  (x1 - x0) / 2.0, scale, within, 88, bare=True))
    return labels


def _headers(b: SceneBuilder, levels: Sequence[FramedLevel], seen: set[str]) -> None:
    """Every header in the walls below, drawn in the opening it spans."""
    for level in levels:
        for wall, member, _opening in level.headers:
            if _claim(seen, f"{wall.tag}/{member.child_key}"):
                b.add(Polyline(points=(_in(member.p0), _in(member.p1)), layer="S-BEAM",
                               lineweight=CUT, uid=wall.uid, tag=member.child_key))


def _key_rows(b: SceneBuilder, model: ResolvedModel, levels: Sequence[FramedLevel],
              hardware: bool, bearing: bool, other: bool) -> list[KeyRow]:
    rows = [KeyRow("Joist, rim or blocking", _line("S-FRAM", LIGHT, "CONTINUOUS")),
            *wall_rows(bearing, other, "below")]
    if any(level.beams or level.headers for level in levels):
        rows.append(KeyRow("Beam, or header in a wall below",
                           _line("S-BEAM", CUT, "CONTINUOUS")))
    if hardware:
        rows.append(KeyRow("Hanger, seat or tie: HG, BC, AN, TS", lambda at, pt: [
            dot((at[0] + 15.0 * pt, at[1]), _DOT_PT * pt, _KEY_LAYER)]))
    return rows


def _blocks(model: ResolvedModel, levels: tuple[FramedLevel, ...], places,
            found: SetOut) -> list[ScheduleBlock]:
    blocks: list[ScheduleBlock] = list(build_storey_framing_schedules(model, levels, places))
    blocks = [with_truss_lines(block, model, levels, found.strings)
              if isinstance(block, ScheduleTable) and block.title.startswith("JOIST") else block
              for block in blocks]
    below = walls_below(model, levels)
    round_it = {opening.tag: _opening_member_marks(level, opening.tag) for level in levels
                for opening in floor_openings(model, (level,))}
    openings = opening_schedule(model, levels, below, round_it)
    if openings.rows:
        blocks.append(openings)
    blocks.append(NoteBlock(title="FRAMING NOTES", numbered=True,
                            notes=(*layout_notes(model, found), *_beside_notes(model, levels),
                                   *storey_framing_notes(model, levels))))
    if (gaps := open_items_table(model, memo(
            model, ("open_items", levels[0].floor.storey),
            lambda: framing_open_items(model, levels)))) is not None:
        blocks.append(gaps)
    return blocks


def _claim(seen: set[str], tag: str) -> bool:
    """True the first time ``tag`` is asked for: two decks share a beam, one node draws it."""
    if tag in seen:
        return False
    seen.add(tag)
    return True
