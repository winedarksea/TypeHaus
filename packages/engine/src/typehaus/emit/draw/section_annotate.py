"""The building section as a sheet: datums, ground, room names, keys and detail bubbles.

Takes the cut with a building section's pens (``section_poche.present``) and lays the
annotation on the paper it leaves, at the scale the sheet prints at. Nothing is lettered over
the drawing: every name, key and bubble asks ``section_place.ClearPaper`` for its place.
"""

from __future__ import annotations

import logging
import math
from collections.abc import Callable, Iterable, Iterator
from functools import partial

from shapely.geometry import LineString, Point, box
from shapely.geometry.base import BaseGeometry

from typehaus.emit.draw.annotate import dim_label
from typehaus.emit.draw.detail_components.stack_dimensions import dim_text
from typehaus.emit.draw.foundation_marks import foundation_marks
from typehaus.emit.draw.key_marks import lead_key, pitch_marks, slope_words
from typehaus.emit.draw.plan_labels import _ceiling_planes, room_name
from typehaus.emit.draw.print_report import report
from typehaus.emit.draw.scene import ArchDimension, IRNode, Polyline, Pt, SceneBuilder, Text
from typehaus.emit.draw.section_beyond import BEYOND_LAYER
from typehaus.emit.draw.section_breaks import crop_breaks
from typehaus.emit.draw.section_callouts import _detail_callouts, callout_anchors
from typehaus.emit.draw.section_ground import ground_nodes
from typehaus.emit.draw.section_keys import Key
from typehaus.emit.draw.section_levels import emit_ladder, foundation_rungs, rungs, rungs_met
from typehaus.emit.draw.section_linings import name_linings
from typehaus.emit.draw.section_marks import cut_marks, headroom_dimensions
from typehaus.emit.draw.section_own_levels import own_rungs
from typehaus.emit.draw.section_paving import name_paving
from typehaus.emit.draw.section_place import LEVEL_LINE, TEXTURE, ClearPaper, broken_round
from typehaus.emit.draw.section_poche import Cut
from typehaus.emit.draw.section_runs import named_runs
from typehaus.emit.draw.typography import (
    DIM_STRING_PT,
    ROOM_NAME_PT,
    TAG_PT,
    clear_height,
    feet_inches_8th,
)
from typehaus.quantities import M_PER_IN
from typehaus.resolve.geometry_slice import CutPlane, ring_intervals
from typehaus.resolve.model import ResolvedModel, ResolvedRoom
from typehaus.resolve.overlay import union_all
from typehaus.resolve.room_floor import room_finished_floor_elevation

__all__ = ["annotate_building_section", "dimension_box", "drawn_shapes", "faint_shapes",
           "room_names"]

#: Paper inches per model foot a section drawn off its sheet is laid out for.
SECTION_RESERVATION_SCALE = 0.1875

_BUBBLE_GUTTER_IN = 0.80  #: between the building and the ladder where no soil is drawn
_ROOM_LEAST_IN = 30.0     #: a room narrower than this at the cut goes unnamed
_ROOM_RISES_IN = (54.0, 60.0, 48.0, 66.0, 42.0, 72.0, 36.0, 30.0, 24.0, 78.0)
_TICKS_IN = 5.0           #: how far the ground's ticks reach under it
_LOG = logging.getLogger(__name__)


def annotate_building_section(nodes: list[IRNode], cut: Cut, model: ResolvedModel,
                              plane: CutPlane, scale: float, *, keys: list[Key],
                              dimensions: list[IRNode] = (), crop=None,
                              met_only: bool = False) -> list[IRNode]:
    """``nodes`` with the sheet annotation after them. ``crop`` is the authored window, metres;
    ``met_only`` leaves out the levels nothing it draws stands at."""
    b = SceneBuilder(name="section", units="in")
    b.extend(nodes)
    breaks = crop_breaks(model, plane, cut, crop, 12.0 / scale)
    paper = ClearPaper(scale, drawn_shapes(model, cut, [*nodes, *breaks]), faint_shapes(nodes))
    dimensions = [*dimensions, *headroom_dimensions(model, plane, crop, paper)]
    for node in dimensions:
        paper.take(dimension_box(paper, node))
    b.extend(list(ground_nodes(cut)))
    b.extend(breaks)
    u0, z0, u1, _z1 = cut.bounds
    soil = cut.earth.bounds if not cut.earth.is_empty else None
    soil_right = max(u1, soil[2]) if soil else u1
    room = paper.inches(0.15)
    right_bubbles = any(at[0] > (u0 + u1) / 2.0 for _d, at in callout_anchors(model, plane, crop))
    edge = max(u1 + (paper.inches(_BUBBLE_GUTTER_IN) if right_bubbles else room),
               soil_right + room)
    ground_top = max((z for run in cut.ground for _u, z in run), default=z0)
    apart = own_rungs(model, plane, cut, crop) if crop is not None and not met_only else []
    ladder = apart or (rungs_met if met_only else rungs)(model, plane, cut, crop)
    if crop is not None:   # an uncropped cut says it under each footing
        ladder = sorted([*ladder, *foundation_rungs(model, cut)], key=lambda rung: rung.z_in)
    emit_ladder(b, paper, ladder, edge,
                lambda z: (soil_right if soil and z <= ground_top + 1.0 else u1) + room)
    roofs = union_all([cut.by_uid[r.uid] for r in model.roofs if r.uid in cut.by_uid])
    room_names(b, paper, model, plane, crop, roofs)
    _exposed_runs(b, paper, cut)
    _grade_caption(b, paper, cut, said=any(rung.grade for rung in ladder))
    if crop is None:
        _footings(b, paper, model, cut)
    for roof in pitch_marks(b, paper, model, plane.axis, cut.by_uid):
        text = slope_words(model, roof)
        report(_LOG, "lost", text, "no clear paper", "no clear paper for %r", text)
    b.extend(_detail_callouts(model, paper, plane, scale, (u0 + u1) / 2.0, crop))
    if met_only:
        from typehaus.emit.draw.section_stone import ground_names

        ground_names(b, paper, model, plane, crop, cut)
    name_paving(b, paper, model, cut, crop, keys)
    name_linings(b, paper, model, plane, cut)
    _keys(b, paper, keys)
    cut_marks(b, paper, model, plane, cut, crop)
    b.extend(list(dimensions))
    return broken_round(b.build().nodes, BEYOND_LAYER, paper.labels())


def faint_shapes(nodes: Iterable[IRNode]) -> Iterator:
    """What stands beyond the cut, and level lines: lettering crosses them only where no
    paper is clear."""
    for node in nodes:
        if isinstance(node, Polyline) and _faint(node):
            yield LineString([*node.points, node.points[0]] if node.closed else node.points)


def _faint(node: Polyline) -> bool:
    return node.layer == BEYOND_LAYER or node.tag == LEVEL_LINE


def drawn_shapes(model: ResolvedModel, cut: Cut, nodes: Iterable[IRNode]) -> Iterator:
    """Everything a label keeps off: the cut, the soil, a floor's whole depth, the ground."""
    yield from getattr(cut.solid, "geoms", [cut.solid])
    yield from getattr(cut.earth, "geoms", [cut.earth])
    for floor in model.floors:
        if (shape := cut.by_uid.get(floor.uid)) is not None:
            u0, z0, u1, z1 = shape.bounds
            yield box(u0, z0 - 1.0, u1, z1)
    for node in nodes:   # runs, glazing and sheet metal: lines, not cut areas
        if isinstance(node, Polyline) and len(node.points) > 1 and not _faint(node) \
                and node.tag != TEXTURE:
            yield LineString([*node.points, node.points[0]] if node.closed else node.points)


def dimension_box(paper: ClearPaper, node: IRNode):
    if not isinstance(node, ArchDimension):
        return Point(node.anchor).buffer(paper.inches(0.1)) if isinstance(node, Text) \
            else Point(0.0, 1e9)
    (a, b), (c, d) = node.p0, node.p1
    if abs(c - a) < abs(d - b):   # upright: the string stands ``offset`` across, figure at left
        half = paper.text_size(dim_label(node), DIM_STRING_PT)[0] / 2.0
        x, mid = a + node.offset, (b + d) / 2.0 + node.text_along
        return box(x - paper.inches(0.2), min(b, d, mid - half), x, max(b, d, mid + half))
    up = (0.0, paper.inches(0.2))
    lo = (min(a, c), min(b, d) + min(0.0, node.offset))
    hi = (max(a, c), max(b, d) + up[1] + max(0.0, node.offset))
    half = abs(node.text_along) + paper.text_size(dim_label(node), DIM_STRING_PT)[0] / 2.0
    mid = (a + c) / 2.0
    return box(min(lo[0], mid - half), lo[1], max(hi[0], mid + half), hi[1])


# --- names ------------------------------------------------------------------------------
def room_names(b: SceneBuilder, paper: ClearPaper, model: ResolvedModel, plane: CutPlane,
               crop, roofs: BaseGeometry, at_z: Callable[[float], float] = lambda z: z,
               beside: bool = True) -> None:
    """Each volume the cut passes through, named where its name clears everything drawn.

    A room with no paper for its name is named beside it with a leader; one the cut only
    clips is left to its floor plan. ``at_z`` maps heights on a shortened drawing.
    """
    for room in model.rooms:
        spans = [(u0 / M_PER_IN, u1 / M_PER_IN)
                 for u0, u1 in ring_intervals(tuple(room.clear_face), plane)]
        floor = room_finished_floor_elevation(model, room) / M_PER_IN
        name = room_name(model, room.tag)
        ceiling = _ceiling_caption(model, room, plane)
        for lines in _name_blocks(name, ceiling):
            at = paper.either(partial(_name_spot, paper, spans, floor, lines, crop, roofs,
                                      at_z))
            if at is None:
                continue
            z = at[1]
            for text, pt in lines:
                b.add(Text(anchor=(at[0], z), content=text, height=pt * paper.per_pt,
                           height_pt=pt, align="center",
                           # A ceiling height is a dimension that sits under a name.
                           layer="A-AREA-IDEN" if text == name else "A-ANNO-DIMS"))
                paper.take(paper.text_box((at[0], z), text, pt))
                z -= 1.45 * pt * paper.per_pt
            break
        else:
            if beside:
                _name_beside(b, paper, name, spans, floor, crop)


def _name_beside(b: SceneBuilder, paper: ClearPaper, name: str,
                 spans: list[tuple[float, float]], floor: float, crop) -> None:
    """A room's name led to a dot in it, or a word to the reviewer that it has none."""
    wide = [(u1 - u0, (u0 + u1) / 2.0) for u0, u1 in spans if u1 - u0 > _ROOM_LEAST_IN]
    at = (max(wide)[1], floor + 48.0) if wide else None
    if at is None or crop is not None and not (
            crop[0][0] < at[0] * M_PER_IN < crop[1][0] and crop[0][1] < at[1] * M_PER_IN
            < crop[1][1]):
        return
    if not lead_key(b, paper, name, at, boxed=False):
        report(_LOG, "lost", f"room name {name}", "no clear paper",
               "no clear paper for the room name %s", name, box=(*at, *at))


def _name_blocks(name: str, ceiling: str) -> Iterator[list[tuple[str, float]]]:
    if ceiling:
        yield [(name, ROOM_NAME_PT), (ceiling, TAG_PT)]
        yield [(name, TAG_PT), (ceiling, TAG_PT)]
        yield [(name, TAG_PT), *((word, TAG_PT) for word in ceiling.split(" ", 1))]
    yield [(name, ROOM_NAME_PT)]
    yield [(name, TAG_PT)]


def _name_spot(paper: ClearPaper, spans: list[tuple[float, float]], floor: float,
               lines: list[tuple[str, float]], crop, roofs: BaseGeometry,
               at_z: Callable[[float], float], fine: int = 1) -> Pt | None:
    sizes = [paper.text_size(text, pt) for text, pt in lines]
    half = max(w for w, _h in sizes) / 2.0 + 3.0 * paper.per_pt
    drop = sum(1.45 * pt * paper.per_pt for _t, pt in lines[:-1])
    pad = lines[0][1] * 0.7 * paper.per_pt
    best: tuple[float, Pt] | None = None
    for u0, u1 in spans:
        if crop is not None:
            u0, u1 = max(u0, crop[0][0] / M_PER_IN), min(u1, crop[1][0] / M_PER_IN)
        slack = (u1 - u0) / 2.0 - half
        if slack < 0.0:
            continue
        for rank, rise in enumerate(_ROOM_RISES_IN):
            z = at_z(floor + rise)
            for step in range(8 * fine + 1):
                shift = slack * (step + 1) // 2 / (4.0 * fine) * (1 if step % 2 else -1)
                shift = max(-slack, min(slack, shift))
                at = ((u0 + u1) / 2.0 + shift, z)
                block = box(at[0] - half, z - drop - pad, at[0] + half, z + pad)
                if crop is not None and not (crop[0][1] / M_PER_IN < block.bounds[1]
                                             and block.bounds[3] < crop[1][1] / M_PER_IN):
                    continue
                cost = abs(shift) + 4.0 * rank - 0.05 * (u1 - u0)
                under = box(at[0] - half, at_z(floor), at[0] + half, z + pad)
                if (best is None or cost < best[0]) and paper.free(block) \
                        and not under.intersects(roofs):
                    best = (cost, at)
    if best is None and fine == 1:   # a gap barely wide enough falls between the steps
        return _name_spot(paper, spans, floor, lines, crop, roofs, at_z, 4)
    return best[1] if best is not None else None


def _ceiling_caption(model: ResolvedModel, room: ResolvedRoom, plane: CutPlane) -> str:
    """The floor plan's caption for the ceiling plane the cut crosses longest."""
    floor = room_finished_floor_elevation(model, room)
    best = max(((sum(hi - lo for record in records
                     for lo, hi in ring_intervals(tuple(record.outline), plane)), caption)
                for caption, _area, records in _ceiling_planes(model, room, floor)),
               default=(0.0, ""), key=lambda item: item[0])
    if best[0] > 0.0:
        return best[1]
    clear = getattr(room, "clear_height_m", None)
    return f"CLG {clear_height(clear / M_PER_IN)}" if clear else ""


# --- on and under the drawing -------------------------------------------------------------
def _grade_caption(b: SceneBuilder, paper: ClearPaper, cut: Cut, said: bool) -> None:
    """GRADE over the ground line, else under it in the soil; ``said`` is the ladder's own. With
    no grade on the ladder, level ground gives its elevation here."""
    levels = {round(z) for run in cut.ground for _u, z in run}
    text = "GRADE" if said or len(levels) != 1 else f"GRADE {_signed(cut.ground[0][0][1])}"
    wide, up = paper.text_size(text, TAG_PT)[0], 0.9 * TAG_PT * paper.per_pt
    air = 0.5 * TAG_PT * paper.per_pt   # off the wall the ground dies into
    for over in (False, True):
        for run in cut.ground:
            top, low = max(z for _u, z in run) + up, min(z for _u, z in run) - _TICKS_IN - up
            for share in (0.0, 1.0, 0.5):
                at = (run[0][0] + air + share * (run[-1][0] - run[0][0] - wide - 2.0 * air),
                      low if over else top)
                spot = paper.text_box(at, text, TAG_PT, "left", pad_pt=1.5)
                need = wide + 2.0 * air if over else 0.4 * wide if said else 0.0
                if run[-1][0] - run[0][0] > need and paper.free(spot, over):
                    b.add(Text(anchor=at, content=text, height=TAG_PT * paper.per_pt,
                               height_pt=TAG_PT, layer="L-SITE-GRAD"))
                    paper.take(spot)
                    return
    if cut.ground and not said:
        at = cut.ground[0][0]
        report(_LOG, "lost", "GRADE", "no clear paper", "no clear paper for the grade caption",
               box=(*at, *at))


def _exposed_runs(b: SceneBuilder, paper: ClearPaper, cut: Cut) -> None:
    """What each big duct or pipe the cut leaves showing in a room carries."""
    for text, ring in named_runs(cut):
        at = (ring.centroid.x, ring.centroid.y)
        if not lead_key(b, paper, text, at, (0.0, -1.0), boxed=False):
            report(_LOG, "lost", text.lower(), "no clear paper", "no clear paper to name the %s",
                   text.lower(), box=(*at, *at))


def _footings(b: SceneBuilder, paper: ClearPaper, model: ResolvedModel, cut: Cut) -> None:
    """Width x depth under each footing, and the elevation it bears at."""
    pt = TAG_PT
    seen: set[tuple[float, float]] = set()
    marks = foundation_marks(model).concrete
    for solid in sorted(model.solids, key=lambda s: s.tag):
        shape = cut.by_uid.get(solid.uid) if solid.category == "footing" else None
        if shape is None:
            continue
        for piece in getattr(shape, "geoms", [shape]):
            u0, z0, u1, z1 = piece.bounds
            middle = ((u0 + u1) / 2.0, z0)
            if any(math.dist(middle, other) < 6.0 for other in seen):
                continue
            seen.add(middle)
            soil = cut.earth.bounds[1] if not cut.earth.is_empty else z0
            strip = LineString(solid.outline).minimum_rotated_rectangle
            sides = sorted(LineString(strip.exterior.coords[i:i + 2]).length for i in (0, 1))
            along = u1 - u0 > 1.2 * sides[0] / M_PER_IN   # its run, not its width
            mark = marks.get(solid.tag, "")
            lines = (f"{dim_text(z1 - z0)} deep footing {mark}" if along else
                     f"{feet_inches_8th(u1 - u0)} x {dim_text(z1 - z0)} footing {mark}",
                     f"bottom {_signed(z0)}")
            z = soil - 1.1 * pt * paper.per_pt
            pitch = 1.35 * pt * paper.per_pt
            for drop in range(5):   # a neighbour's note stands here: one line lower
                top = z - drop * pitch
                spots = [paper.text_box((middle[0], top - k * pitch), text, pt, pad_pt=0.5)
                         for k, text in enumerate(lines)]
                if all(map(paper.free, spots)):
                    break
            else:
                report(_LOG, "lost", lines[0], "no clear paper", "no clear paper for %s", lines[0],
                       box=(*middle, *middle))
                continue
            for k, (text, spot) in enumerate(zip(lines, spots, strict=True)):
                b.add(Text(anchor=(middle[0], top - k * pitch), content=text,
                           height=pt * paper.per_pt, height_pt=pt, align="center",
                           layer="A-ANNO-DIMS"))
                paper.take(spot)


def _signed(z_in: float) -> str:
    from typehaus.emit.draw.elevation_annotate import feet_inches_signed

    return feet_inches_signed(z_in * M_PER_IN)


def _keys(b: SceneBuilder, paper: ClearPaper, keys: list[Key]) -> None:
    """The boxed marks of the assembly table, each led to a dot in what it names."""
    for key in keys:
        for target, prefer, pour in key.targets:
            if not lead_key(b, paper, f"{key.mark} / {pour}" if pour else key.mark, target,
                            prefer):
                report(_LOG, "lost", f"assembly key {key.mark}", "no clear paper",
                       "no clear paper for assembly key %s", key.mark,
                       box=(*target, *target))
