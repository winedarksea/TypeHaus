"""S-102 roof framing: rafters or trusses, what carries them, and what holds them down.

One roof, or roofs that meet drawn in place together. ``roofplan`` (A-1xx) draws the roof's
surfaces, edges and drainage.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING

from shapely.geometry import LineString, Polygon, box

from typehaus.emit.draw._shared import PLAN_RESERVATION_SCALE
from typehaus.emit.draw._shared import to_in as _in
from typehaus.emit.draw.braced_wall_minimum import emit_panel_minimums
from typehaus.emit.draw.foundation_labels import Bounds, Label, add_label
from typehaus.emit.draw.foundation_legend import (
    KeyRow,
    _line,
    dot,
    dots,
    emit_legend,
    key_place,
)
from typehaus.emit.draw.framing_hardware import Place, hardware_callouts
from typehaus.emit.draw.framing_labels import (
    clear_point,
    field_label,
    hardware_labels,
    mark_label,
    middle,
)
from typehaus.emit.draw.framing_layout import emit_layouts, layout_notes, roof_fields, set_out
from typehaus.emit.draw.framing_schedule import (
    beam_post_schedule,
    hardware_schedule,
    header_schedule,
)
from typehaus.emit.draw.framing_walls import emit_walls, polygons, ring, wall_rows
from typehaus.emit.draw.lineweights import CUT, LIGHT, PROFILE
from typehaus.emit.draw.open_items import open_items_table
from typehaus.emit.draw.plan_details import emit_plan_details, roof_details
from typehaus.emit.draw.roof_framing_level import (
    RIDGE,
    RIDGE_BOARD,
    TRUSS,
    VALLEY_PLATE,
    RoofFrame,
    drawn_members,
    member_kind,
    roof_frame,
    roof_sheet,
    spacing_words,
)
from typehaus.emit.draw.roof_framing_notes import (
    roof_framing_notes,
    roof_open_items,
)
from typehaus.emit.draw.roof_framing_schedule import (
    build_roof_framing_schedule,
    roof_hardware,
    truss_schedule,
)
from typehaus.emit.draw.scene import Polyline, Scene, SceneBuilder
from typehaus.emit.draw.schedule_block import (
    BlockMetrics,
    NoteBlock,
    ScheduleBlock,
    emit_block_columns,
    metrics_for,
)
from typehaus.emit.draw.structural_common import feet_inches, roof_snow_drift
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
from typehaus.emit.draw.structural_words import member_words
from typehaus.emit.draw.typography import model_in_per_pt
from typehaus.emit.draw.view_titles import roof_name
from typehaus.quantities import M_PER_FT
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.overlay import difference, intersection, union_all
from typehaus.resolve.roof_intersection import dormers
from typehaus.resolve.roof_planes import plan_shape

if TYPE_CHECKING:
    from typehaus.jurisdictions import JurisdictionProfile

_DOT_PT = 2.2
_KEY_LAYER = "A-ANNO-SYMB"
_DRIFT_LAYER = "S-LOAD-SNOW"
_UNDER_LAYER = "S-FRAM-BELW"
_PAST_VALLEY_M = 0.45


def build_roof_framing_plan(model: ResolvedModel, roof_tag: str | Sequence[str],
                            metrics: BlockMetrics | None = None,
                            dimension_scale: float = PLAN_RESERVATION_SCALE,
                            preferences: object = None,
                            collect: list[ScheduleBlock] | None = None,
                            profile: JurisdictionProfile | None = None) -> Scene:
    """The S-102 scene for the roof ``roof_tag``, or for several that meet."""
    tags = (roof_tag,) if isinstance(roof_tag, str) else tuple(roof_tag)
    b = SceneBuilder(name=f"roof-framing-{'-'.join(tags)}", units="in")
    frame = roof_frame(model, tags, preferences)
    if frame is None:
        return b.build()
    scale = dimension_scale
    bearing = emit_walls(b, model, frame.walls, frame.bearing)
    _host_framing(b, model, frame)
    for roof in frame.roofs:
        edge = (ring(plan_shape(roof)) if roof.host_roof and roof.planes
                else tuple(_in(p) for p in roof.footprint))
        b.add(Polyline(points=edge, layer="A-ROOF",
                       closed=True, lineweight=PROFILE, uid=roof.uid, tag=roof.tag))
        for member in drawn_members(roof):
            if member_kind(member) == VALLEY_PLATE:
                flat = LineString([member.p0, member.p1]).buffer(
                    cross_section(member.profile).depth_m / 2.0, cap_style=2)
                b.add(Polyline(points=ring(flat), layer="S-FRAM", closed=True, lineweight=PROFILE,
                               uid=roof.uid, tag=member.child_key))
                continue
            ridge = member_kind(member) in (RIDGE, RIDGE_BOARD)
            b.add(Polyline(points=(_in(member.p0), _in(member.p1)),
                           layer="S-BEAM" if ridge else "S-FRAM",
                           lineweight=CUT if ridge else
                           PROFILE if member.category == TRUSS else LIGHT,
                           uid=roof.uid, tag=member.child_key))
    _dormer_outline(b, frame)
    beams = _beams(b, model, frame, scale)
    places, samples = roof_hardware(model, frame)
    per_pt = model_in_per_pt(scale)
    for point in dict.fromkeys([p for place in places for p in place.points]
                               + [p for _m, p in samples]):
        for node in dots(_in(point), _DOT_PT * per_pt, _KEY_LAYER):
            b.add(node)
    points = [p for n in b.build().nodes if isinstance(n, Polyline) for p in n.points]
    xs, ys = zip(*points, strict=True)
    within = (min(xs), min(ys), max(xs), max(ys))
    labels = _drift_zone(b, model, frame, preferences, scale, within)
    taken = [p for place in places for p in place.points] + [p for _m, p in samples] + [
        middle(m) for _wall, m, _opening in frame.headers]
    labels += _member_labels(b, model, frame, scale, within, bearing, taken) + beams(within)
    labels += _dormer_labels(model, frame, scale, within)
    labels += _header_labels(b, frame, scale, within)
    labels += hardware_labels(hardware_callouts(places), scale, within)
    labels += [mark_label(f"framing:typical-{mark}", f"{mark} TYP", point, 0.03, scale, within, 45)
               for mark, point in samples]
    emit_plan_details(b, roof_details(model, frame), scale, [label.target for label in labels])
    emit_panel_minimums(b, model, frame.walls, scale)
    found = set_out(model, roof_fields(model, frame), frame.walls)
    inner = emit_layouts(b, found, scale, work_box(b, scale), within)
    emit_structural_tiers(b, _roof_tiers(model, frame), scale, inner=inner)
    for label in labels:
        add_label(b, label)
    rows = _key_rows(b, frame, bool(places or samples))
    emit_legend(b, rows, key_place(b, rows, within, scale), scale)
    emit_block_columns(b, _blocks(model, frame, places, preferences,
                                  layout_notes(model, found), profile), points,
                       metrics or metrics_for(points), collect=collect)
    return b.build()


#: A roof plan gains nothing past this, and its schedules need the paper.
build_roof_framing_plan.largest = 0.75  # type: ignore[attr-defined]
build_roof_framing_plan.together = True  # type: ignore[attr-defined]


def _host_framing(b: SceneBuilder, model: ResolvedModel, frame: RoofFrame) -> None:
    """The trusses or rafters under a dormer's valleys, where it lands on another roof's deck.
    That roof's own plan shows them under the walls."""
    for found, roof, host in _overframed(model, frame):
        plates = [LineString([m.p0, m.p1]) for m in roof.members if member_kind(m) == VALLEY_PLATE]
        if not plates:
            continue
        over = intersection(plan_shape(roof), box(*union_all(plates).bounds).buffer(
            _PAST_VALLEY_M, join_style=2))
        for member in host.members:
            if member.child_key not in found.members:
                continue
            under = intersection(LineString([member.p0, member.p1]), over)
            for line in getattr(under, "geoms", (under,)):
                if line.length > 0.0:
                    b.add(Polyline(points=tuple(_in(p) for p in line.coords), layer=_UNDER_LAYER,
                                   lineweight=LIGHT, linetype="DASHED", uid=host.uid,
                                   tag=member.child_key))


def _overframed(model: ResolvedModel, frame: RoofFrame) -> list[tuple]:
    """``(record, dormer roof, host roof)`` of every overframed dormer this plan frames."""
    roofs = {roof.tag: roof for roof in model.roofs}
    mine = {roof.tag for roof in frame.roofs}
    of = {dormer.tag: dormer.roof for dormer in dormers(model.plan)}
    return [(found, roofs[of[found.dormer]], roofs[found.host_roof])
            for found in model.overframed_dormers
            if of.get(found.dormer) in mine and found.host_roof in roofs]


def _dormer_outline(b: SceneBuilder, frame: RoofFrame) -> None:
    for piece in polygons(union_all([Polygon(la.polygon) for w in frame.on_deck
                                     for la in w.layers if len(la.polygon) > 2])):
        b.add(Polyline(points=ring(piece), layer="A-ROOF", closed=True, lineweight=LIGHT,
                       linetype="DASHED"))


def _dormer_labels(model: ResolvedModel, frame: RoofFrame, scale: float,
                   within: Bounds) -> list[Label]:
    """Where a dormer standing on this deck is framed."""
    walls = {wall.tag: wall for wall in frame.on_deck}
    out = []
    for dormer in dormers(model.plan):
        cheeks = [walls[tag] for tag in dormer.cheek_walls if tag in walls]
        if not cheeks:
            continue
        sheet = roof_sheet(model, dormer.roof)
        wall = min(cheeks, key=lambda w: w.axis[0][0])
        out.append(mark_label(f"framing:dormer-{dormer.roof}",
                              f"DORMER,\nSEE {sheet}" if sheet else "DORMER",
                              ((wall.axis[0][0] + wall.axis[1][0]) / 2.0,
                               (wall.axis[0][1] + wall.axis[1][1]) / 2.0), 0.0, scale, within, 84))
    return out


def _beams(b: SceneBuilder, model: ResolvedModel, frame: RoofFrame, scale: float):
    """Draw the beams and posts at their size; returns their labels, given the bounds."""
    spots = []
    for beam, _span in frame.beams:
        ends = [model.plan.by_tag(t).position.xy_m for t in (beam.start_node, beam.end_node)]
        half = cross_section(beam.size).width_m / 2.0
        shape = LineString(ends).buffer(half, cap_style=2)
        b.add(Polyline(points=ring(shape), layer="S-BEAM", closed=True, lineweight=CUT,
                       uid=beam.uid, tag=beam.tag))
        spots.append((beam.tag, (shape.centroid.x, shape.centroid.y), half, 90))
    for post in frame.posts:
        solid = next((s for s in model.solids if s.tag == post.tag), None)
        if solid is None:
            continue
        b.add(Polyline(points=tuple(_in(p) for p in solid.outline), layer="S-COLS", closed=True,
                       lineweight=PROFILE, uid=post.uid, tag=post.tag))
        x0, _y0, x1, _y1 = Polygon(solid.outline).bounds
        spots.append((post.tag, post.position.xy_m, (x1 - x0) / 2.0, 88))
    return lambda within: [mark_label(f"framing:{tag}", frame.marks[tag], at, half, scale,
                                      within, priority) for tag, at, half, priority in spots]


def _member_labels(b: SceneBuilder, model: ResolvedModel, frame: RoofFrame, scale: float,
                   within: Bounds, blocked: Sequence[Polygon],
                   taken: Sequence[tuple[float, float]]) -> list[Label]:
    """Rafters and repeated trusses in a bay on their span arrow; the rest by mark, and each
    truss that is one of a pair (the gables) on its own."""
    out: list[Label | None] = []
    for roof in frame.roofs:
        across = 1 if roof.ridge_direction == "x" else 0
        ridge = sum(p[across] for p in roof.footprint) / len(roof.footprint)
        fields: dict[tuple, list] = {}
        for m in drawn_members(roof):
            side = middle(m)[across] > ridge if m.category == "rafter" else False
            fields.setdefault((frame.marks[roof.tag, m.child_key], member_kind(m), side), []
                              ).append(m)
        for (mark, category, side), members in fields.items():
            key = f"framing:roof-{roof.tag}-{mark}-{int(side)}"
            if category == TRUSS and len(members) < 3:
                out += [mark_label(f"{key}-{i}", mark,
                                   clear_point(m, taken), 0.0, scale, within, 80)
                        for i, m in enumerate(members)]
                continue
            if category in ("rafter", TRUSS) and len(members) > 1:
                longest = feet_inches(max(m.length_m for m in members))
                spaced = spacing_words(model, roof).upper()
                words = ((f"{mark}: {member_words(members[0].profile)} @ {spaced}",
                          f"LONGEST {longest} ON THE SLOPE") if category == "rafter" else
                         (f"{mark}: TRUSSES @ {spaced}", f"SPAN {longest}"))
                out.append(field_label(b, key, words, members, across, scale, within, blocked))
                continue
            member = max(members, key=lambda m: m.length_m)
            out.append(mark_label(key, mark if len(members) == 1 else f"{mark} TYP",
                                  middle(member), 0.0, scale, within,
                                  80 if category in (TRUSS, RIDGE, RIDGE_BOARD, VALLEY_PLATE)
                                  else 40))
    seen: set[str] = set()
    kept = []
    for label in out:  # two roofs that share a mark say it once
        if label is None or (label.text.endswith(" TYP") and label.text in seen):
            continue
        seen.add(label.text)
        kept.append(label)
    return kept


def _header_labels(b: SceneBuilder, frame: RoofFrame, scale: float,
                   within: Bounds) -> list[Label]:
    out = []
    for wall, member, _opening in frame.headers:
        b.add(Polyline(points=(_in(member.p0), _in(member.p1)), layer="S-BEAM", lineweight=CUT,
                       uid=wall.uid, tag=member.child_key))
        key = f"{wall.tag}/{member.child_key}"
        out.append(mark_label(f"framing:{key}", frame.marks[key], middle(member),
                              wall.thickness_m / 2.0,
                              scale, within, 60))
    return out


def _drift_zone(b: SceneBuilder, model: ResolvedModel, frame: RoofFrame, preferences: object,
                scale: float, within: Bounds) -> list[Label]:
    """The plan reach of the snow drift, outlined across every roof it runs over."""
    zone = drift_shape(model, frame, preferences)
    pieces = polygons(zone)
    for piece in pieces:
        b.add(Polyline(points=ring(piece), layer=_DRIFT_LAYER, closed=True, lineweight=PROFILE,
                       linetype="DASHED"))
    if not pieces:
        return []
    eaves = union_all([Polygon(r.footprint) for r in frame.roofs]).boundary.buffer(0.02)
    ends = difference(zone.boundary, eaves)  # where the drift runs out
    line = max(getattr(ends, "geoms", (ends,)), key=lambda g: g.length)
    if line.is_empty:
        line = zone.boundary
    spot = line.interpolate(0.8, normalized=True)
    return [mark_label("framing:drift", "SNOW DRIFT", (spot.x, spot.y), 0.0, scale,
                       within, 86)]


def drift_shape(model: ResolvedModel, frame: RoofFrame, preferences: object) -> Polygon | None:
    from typehaus.engineering.registry import EngineeringContext
    from typehaus.engineering.truss_on_beam import drift_triangle
    from typehaus.resolve.step_drift import drifts_on

    far, found = 1e3, []
    ctx = EngineeringContext(plan=model.plan, model=model, preferences=preferences)
    over = union_all([Polygon(roof.footprint) for roof in frame.roofs])
    if over is None:
        return None
    reach = {roof.tag: roof_snow_drift(model, roof, preferences) for roof in frame.roofs}
    sources = {tag if found.whole else found.source for tag, found in reach.items() if found}
    for roof in model.roofs:
        triangle = drift_triangle(ctx, roof) if roof.tag in sources else None
        if triangle is not None:
            end = triangle.middle_m + (triangle.sign * triangle.mean_psf
                                       / triangle.slope_psf_per_ft * M_PER_FT)
            lo, hi = sorted((end, end - triangle.sign * far))
            band = (box(lo, -far, hi, far) if triangle.along == 0 else box(-far, lo, far, hi))
            found.append(intersection(over, band))
            continue
        for step in drifts_on(model, roof.tag) if roof in frame.roofs else ():
            (ox, oy), (nx, ny) = step.origin, step.normal
            line = LineString([(ox - ny * far, oy + nx * far), (ox + ny * far, oy - nx * far)])
            band = line.buffer(step.width_ft * M_PER_FT, cap_style=2)
            found.append(intersection(Polygon(roof.footprint), band))
    return union_all(found) if found else None


def _roof_tiers(model: ResolvedModel, frame: RoofFrame) -> list[Tier | None]:
    """Bearing lines, posts, ridge and the walls of a dormer on the deck; the bearing lines c/c;
    the walls' face overall."""
    refs = [*frame.bearing, *(beam.tag for beam, _s in frame.beams)]
    bearing_xs, bearing_ys = bearing_stations(model, sorted(refs))
    ridge_xs, ridge_ys = line_stations((m.p0, m.p1) for roof in frame.roofs
                                       for m in roof.members
                                       if member_kind(m) in (RIDGE, RIDGE_BOARD))
    on_deck = bearing_stations(model, [w.tag for w in frame.on_deck])
    posts = [post.position.xy_m for post in frame.posts]
    others = [{"RIDGE": ridge, "POST": [at[axis] for at in posts], "DORMER WALL": on_deck[axis]}
              for axis, ridge in enumerate((ridge_xs, ridge_ys))]
    return [locating_tier((bearing_xs, others[0]), (bearing_ys, others[1])),
            Tier(BEARING, tuple(bearing_xs), tuple(bearing_ys), BEARING_WORDS),
            overall_tier(model, frame.walls)]


def _plank(at: tuple[float, float], pt: float) -> list:
    x, y = at
    return [Polyline(points=((x, y - 2.5 * pt), (x + 30.0 * pt, y - 2.5 * pt),
                             (x + 30.0 * pt, y + 2.5 * pt), (x, y + 2.5 * pt)),
                     layer="S-FRAM", closed=True, lineweight=PROFILE)]


def _key_rows(b: SceneBuilder, frame: RoofFrame, hardware: bool) -> list[KeyRow]:
    kinds = {member_kind(m) for roof in frame.roofs for m in drawn_members(roof)}
    rows = []
    if TRUSS in kinds:
        rows.append(KeyRow("Truss", _line("S-FRAM", PROFILE, "CONTINUOUS")))
    rows.append(KeyRow("Rafter or blocking" if "rafter" in kinds else "Blocking or outlooker",
                       _line("S-FRAM", LIGHT, "CONTINUOUS")))
    rows += wall_rows(bool(frame.bearing), len(frame.walls) > len(frame.bearing), "below")
    if VALLEY_PLATE in kinds:
        rows.append(KeyRow("Roof edge, and valley at the deck below",
                           _line("A-ROOF", PROFILE, "CONTINUOUS")))
        rows.append(KeyRow("Valley plate, flat on the deck below", _plank))
    if any(getattr(n, "layer", "") == _UNDER_LAYER for n in b.build().nodes):
        rows.append(KeyRow("Roof framing under the deck", _line(_UNDER_LAYER, LIGHT, "DASHED")))
    ridge = kinds & {RIDGE, RIDGE_BOARD}
    rows.append(KeyRow("Beam, ridge, or header in a wall below" if ridge else
                       "Beam, or header in a wall below", _line("S-BEAM", CUT, "CONTINUOUS")))
    if frame.on_deck:
        rows.append(KeyRow("Dormer wall on the roof deck", _line("A-ROOF", LIGHT, "DASHED")))
    if any(getattr(n, "layer", "") == _DRIFT_LAYER for n in b.build().nodes):
        rows.append(KeyRow("Reach of the snow drift", _line(_DRIFT_LAYER, PROFILE, "DASHED")))
    if hardware:
        rows.append(KeyRow("Tie, strap or post cap", lambda at, pt: [
            dot((at[0] + 15.0 * pt, at[1]), _DOT_PT * pt, _KEY_LAYER)]))
    return rows


def _blocks(model: ResolvedModel, frame: RoofFrame, places: Sequence[Place],
            preferences: object, layout: Sequence[str],
            profile: JurisdictionProfile | None) -> list[ScheduleBlock]:
    tables = [truss_schedule(model, frame), build_roof_framing_schedule(model, frame),
              beam_post_schedule(model, frame.marks, {bm.tag: (bm, s) for bm, s in frame.beams},
                                 {post.tag: post for post in frame.posts}),
              header_schedule(model, [(frame.marks, *row) for row in frame.headers],
                              "WALLS BELOW THIS ROOF", frame.walls),
              hardware_schedule(model, places)]
    blocks: list[ScheduleBlock] = [table for table in tables if table.rows]
    names = " AND ".join(roof_name(model, roof.tag).upper() for roof in frame.roofs)
    blocks.append(NoteBlock(f"{names} FRAMING NOTES", numbered=True,
                            notes=(*layout, *roof_framing_notes(model, frame, preferences))))
    if (gaps := open_items_table(model, roof_open_items(model, frame, profile))) is not None:
        blocks.append(gaps)
    return blocks


