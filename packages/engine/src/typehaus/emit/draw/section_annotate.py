"""The building section as a sheet: datums, ground, room names, keys and detail bubbles.

Takes the cut with a building section's pens (``section_poche.present``) and lays the
annotation on the paper it leaves, at the scale the sheet prints at. Nothing is lettered over
the drawing: every name, key and bubble asks ``section_place.ClearPaper`` for its place.
"""

from __future__ import annotations

import logging
import math
from collections.abc import Iterator

from shapely.geometry import LineString, Point, box
from shapely.geometry.base import BaseGeometry

from typehaus.emit.draw.detail_components.stack_dimensions import dim_text
from typehaus.emit.draw.lineweights import CUT, LIGHT, REFERENCE
from typehaus.emit.draw.plan_labels import _ceiling_planes, feet_inches, room_name
from typehaus.emit.draw.scene import ArchDimension, IRNode, Polyline, Pt, SceneBuilder, Text
from typehaus.emit.draw.section_callouts import _detail_callouts, callout_anchors
from typehaus.emit.draw.section_keys import Key
from typehaus.emit.draw.section_levels import emit_ladder, rungs
from typehaus.emit.draw.section_place import ClearPaper, leader
from typehaus.emit.draw.section_poche import Cut, ground_nodes
from typehaus.emit.draw.typography import DIM_STRING_PT, ROOM_NAME_PT, TAG_PT
from typehaus.quantities import M_PER_IN
from typehaus.resolve.geometry_slice import CutPlane, ring_intervals
from typehaus.resolve.model import ResolvedModel, ResolvedRoom
from typehaus.resolve.overlay import union_all
from typehaus.resolve.room_floor import room_finished_floor_elevation

__all__ = ["annotate_building_section"]

#: Paper inches per model foot a section drawn off its sheet is laid out for.
SECTION_RESERVATION_SCALE = 0.1875

KEY_LAYER = "A-ANNO-KEYN"
_KEY_HALF_IN = 0.115      #: half a key box, paper inches
_KEY_REACH_IN = 1.5
_BUBBLE_GUTTER_IN = 0.80  #: between the building and the ladder where no soil is drawn
_PITCH_RUN_IN = 0.45
_PITCH_ROOF_IN = 60.0
_ROOM_RISES_IN = (54.0, 60.0, 48.0, 66.0, 42.0, 72.0, 36.0, 30.0, 24.0, 78.0)
_LOG = logging.getLogger(__name__)


def annotate_building_section(nodes: list[IRNode], cut: Cut, model: ResolvedModel,
                              plane: CutPlane, scale: float, *, keys: list[Key],
                              dimensions: list[IRNode] = (), crop=None) -> list[IRNode]:
    """``nodes`` with the sheet annotation after them. ``crop`` is the authored window, metres."""
    b = SceneBuilder(name="section", units="in")
    b.extend(nodes)
    paper = ClearPaper(scale, _drawn(model, cut, nodes))
    for node in dimensions:
        paper.take(_dimension_box(paper, node))
    b.extend(list(ground_nodes(cut)))
    u0, z0, u1, _z1 = cut.bounds
    soil = cut.earth.bounds if not cut.earth.is_empty else None
    soil_right = max(u1, soil[2]) if soil else u1
    room = paper.inches(0.15)
    right_bubbles = any(at[0] > (u0 + u1) / 2.0 for _d, at in callout_anchors(model, plane, crop))
    edge = max(u1 + (paper.inches(_BUBBLE_GUTTER_IN) if right_bubbles else room),
               soil_right + room)
    ground_top = max((z for run in cut.ground for _u, z in run), default=z0)
    emit_ladder(b, paper, rungs(model, plane, cut, crop), edge,
                lambda z: (soil_right if soil and z <= ground_top + 1.0 else u1) + room)
    roofs = union_all([cut.by_uid[r.uid] for r in model.roofs if r.uid in cut.by_uid])
    _room_names(b, paper, model, plane, crop, roofs)
    _grade_caption(b, paper, cut)
    if crop is None:
        _footings(b, paper, model, cut)
    _pitches(b, paper, model, plane, cut)
    b.extend(_detail_callouts(model, paper, plane, scale, (u0 + u1) / 2.0, crop))
    _keys(b, paper, keys)
    b.extend(list(dimensions))
    return list(b.build().nodes)


def _drawn(model: ResolvedModel, cut: Cut, nodes: list[IRNode]) -> Iterator:
    """Everything a label keeps off: the cut, the soil, a floor's whole depth, the ground."""
    yield from getattr(cut.solid, "geoms", [cut.solid])
    yield from getattr(cut.earth, "geoms", [cut.earth])
    for floor in model.floors:
        if (shape := cut.by_uid.get(floor.uid)) is not None:
            u0, z0, u1, z1 = shape.bounds
            yield box(u0, z0 - 1.0, u1, z1)
    for node in nodes:   # runs, glazing and sheet metal: lines, not cut areas
        if isinstance(node, Polyline) and len(node.points) > 1:
            yield LineString([*node.points, node.points[0]] if node.closed else node.points)


def _dimension_box(paper: ClearPaper, node: IRNode):
    if not isinstance(node, ArchDimension):
        return Point(node.anchor).buffer(paper.inches(0.1)) if isinstance(node, Text) \
            else Point(0.0, 1e9)
    (a, b), (c, d) = node.p0, node.p1
    up = (0.0, paper.inches(0.2)) if abs(c - a) >= abs(d - b) else (paper.inches(0.2), 0.0)
    lo = (min(a, c) - up[0], min(b, d) + min(0.0, node.offset))
    hi = (max(a, c), max(b, d) + up[1] + max(0.0, node.offset))
    half = abs(node.text_along) + paper.text_size(node.text or "", DIM_STRING_PT)[0] / 2.0
    if up[1]:
        mid = (a + c) / 2.0
        lo, hi = (min(lo[0], mid - half), lo[1]), (max(hi[0], mid + half), hi[1])
    return box(*lo, *hi)


# --- names ------------------------------------------------------------------------------
def _room_names(b: SceneBuilder, paper: ClearPaper, model: ResolvedModel, plane: CutPlane,
                crop, roofs: BaseGeometry) -> None:
    """Each volume the cut passes through, named where its name clears everything drawn.

    A room too narrow at the cut for its own name is left to its floor plan.
    """
    for room in model.rooms:
        spans = [(u0 / M_PER_IN, u1 / M_PER_IN)
                 for u0, u1 in ring_intervals(tuple(room.clear_face), plane)]
        floor = room_finished_floor_elevation(model, room) / M_PER_IN
        name = room_name(model, room.tag)
        ceiling = _ceiling_caption(model, room, plane)
        for lines in _name_blocks(name, ceiling):
            at = _name_spot(paper, spans, floor, lines, crop, roofs)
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


def _name_blocks(name: str, ceiling: str) -> Iterator[list[tuple[str, float]]]:
    if ceiling:
        yield [(name, ROOM_NAME_PT), (ceiling, TAG_PT)]
        yield [(name, TAG_PT), (ceiling, TAG_PT)]
    yield [(name, ROOM_NAME_PT)]
    yield [(name, TAG_PT)]


def _name_spot(paper: ClearPaper, spans: list[tuple[float, float]], floor: float,
               lines: list[tuple[str, float]], crop, roofs: BaseGeometry) -> Pt | None:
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
            z = floor + rise
            for step in range(9):
                shift = slack * (step + 1) // 2 / 4.0 * (1 if step % 2 else -1)
                shift = max(-slack, min(slack, shift))
                at = ((u0 + u1) / 2.0 + shift, z)
                block = box(at[0] - half, z - drop - pad, at[0] + half, z + pad)
                if crop is not None and not (crop[0][1] / M_PER_IN < block.bounds[1]
                                             and block.bounds[3] < crop[1][1] / M_PER_IN):
                    continue
                cost = abs(shift) + 4.0 * rank - 0.05 * (u1 - u0)
                under = box(at[0] - half, floor, at[0] + half, z + pad)
                if (best is None or cost < best[0]) and paper.free(block) \
                        and not under.intersects(roofs):
                    best = (cost, at)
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
    return f"CLG {feet_inches(clear / M_PER_IN)}" if clear else ""


# --- on and under the drawing -------------------------------------------------------------
def _grade_caption(b: SceneBuilder, paper: ClearPaper, cut: Cut) -> None:
    for run in cut.ground:
        at = (run[0][0], max(z for _u, z in run) + 0.9 * TAG_PT * paper.per_pt)
        spot = paper.text_box(at, "GRADE", TAG_PT, "left", pad_pt=0.0)
        if paper.free(spot):
            b.add(Text(anchor=at, content="GRADE", height=TAG_PT * paper.per_pt,
                       height_pt=TAG_PT, layer="L-SITE-GRAD"))
            paper.take(spot)
            return


def _footings(b: SceneBuilder, paper: ClearPaper, model: ResolvedModel, cut: Cut) -> None:
    """Width x depth under each footing, and the elevation it bears at."""
    pt = TAG_PT
    seen: set[tuple[float, float]] = set()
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
            lines = (f"{dim_text(z1 - z0)} deep footing" if along else
                     f"{feet_inches(u1 - u0)} x {dim_text(z1 - z0)} footing",
                     f"bottom {_signed(z0)}")
            z = soil - 1.1 * pt * paper.per_pt
            for text in lines:
                spot = paper.text_box((middle[0], z), text, pt, pad_pt=0.5)
                if paper.free(spot):
                    b.add(Text(anchor=(middle[0], z), content=text, height=pt * paper.per_pt,
                               height_pt=pt, align="center", layer="A-ANNO-DIMS"))
                    paper.take(spot)
                z -= 1.35 * pt * paper.per_pt


def _signed(z_in: float) -> str:
    from typehaus.emit.draw.elevation_annotate import feet_inches_signed

    return feet_inches_signed(z_in * M_PER_IN)


def _pitches(b: SceneBuilder, paper: ClearPaper, model: ResolvedModel, plane: CutPlane,
             cut: Cut) -> None:
    """The rise-over-run triangle over each roof whose slope the cut shows."""
    for roof in model.roofs:
        shape = cut.by_uid.get(roof.uid)
        pitch = getattr(model.plan.by_tag(roof.tag), "pitch", None)
        if shape is None or pitch is None or (roof.ridge_direction == plane.axis):
            continue
        u0, _z0, u1, _z1 = shape.bounds
        if u1 - u0 < _PITCH_ROOF_IN:
            continue   # a sliver at a crop's edge shows no slope
        run = paper.inches(_PITCH_RUN_IN)
        rise = run * pitch.rise / pitch.run
        for share, way in ((0.28, 1.0), (0.72, -1.0)):   # up to the right, up to the left
            u = u0 + share * (u1 - u0)
            chord = shape.intersection(LineString([(u, -1e6), (u, 1e6)]))
            if chord.is_empty:
                continue
            low = (u - way * run / 2.0, chord.bounds[3] + paper.inches(0.22) + rise * 0.2)
            corner = (low[0], low[1] + rise)
            far = (low[0] + way * run, corner[1])
            pad = paper.inches(0.24)
            spot = box(min(low[0], far[0]) - pad, low[1], max(low[0], far[0]) + pad,
                       corner[1] + pad)
            if not paper.free(spot):
                continue
            b.add(Polyline(points=(low, corner, far), closed=True, layer="A-ANNO-DIMS",
                           lineweight=REFERENCE))
            up = 0.75 * TAG_PT * paper.per_pt
            for text, at in ((f"{pitch.run:g}", ((low[0] + far[0]) / 2.0, corner[1] + up)),
                             (f"{pitch.rise:g}", (low[0] - way * 1.1 * up,
                                                  (low[1] + corner[1]) / 2.0))):
                b.add(Text(anchor=at, content=text, height=TAG_PT * paper.per_pt,
                           height_pt=TAG_PT, align="center", layer="A-ANNO-DIMS"))
            paper.take(spot)
            break


def _keys(b: SceneBuilder, paper: ClearPaper, keys: list[Key]) -> None:
    """The boxed letters of the assembly table, each led to a dot in what it names."""
    half = paper.inches(_KEY_HALF_IN)
    dot = paper.inches(0.022)
    for key in keys:
        for target, prefer in key.targets:
            at = next((spot for reach in (1.0, 2.5) if (spot := paper.beside(
                target, half * 1.2, paper.inches(reach * _KEY_REACH_IN), prefer=prefer,
                near=half * 1.8)) is not None), None)
            if at is None:
                _LOG.warning("no clear paper for assembly key %s", key.letter)
                continue
            u, z = at
            line = leader(target, at, half)
            paper.take(box(u - half, z - half, u + half, z + half))
            paper.take_line(line)
            b.add(Polyline(points=tuple(line.coords), layer=KEY_LAYER, lineweight=REFERENCE))
            b.add(Polyline(points=tuple((target[0] + dot * math.cos(k * math.pi / 4.0),
                                         target[1] + dot * math.sin(k * math.pi / 4.0))
                                        for k in range(8)),
                           closed=True, layer=KEY_LAYER, lineweight=CUT))
            b.add(Polyline(points=((u - half, z - half), (u + half, z - half),
                                   (u + half, z + half), (u - half, z + half)),
                           closed=True, layer=KEY_LAYER, lineweight=LIGHT))
            b.add(Text(anchor=at, content=key.letter, height=TAG_PT * paper.per_pt,
                       height_pt=TAG_PT, align="center", layer=KEY_LAYER))
