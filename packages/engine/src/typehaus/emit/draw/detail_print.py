"""A detail as it prints on a sheet: building-section pens, plain words, tidy columns.

The browser and the letter cards keep ``details``' own drawing; the shared sheets and the
authored detail sheets take this one, laid out at the scale they print at.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Sequence
from dataclasses import replace

from shapely.geometry import LineString, Polygon, box
from shapely.geometry.base import BaseGeometry

from typehaus.emit.draw.detail_columns import (
    Callout,
    centre,
    column_height_in,
    column_nodes,
    column_width_in,
    lies,
)
from typehaus.emit.draw.detail_dims import settle
from typehaus.emit.draw.detail_hardware import hardware_callouts
from typehaus.emit.draw.detail_layers import layer_callouts, seen_along
from typehaus.emit.draw.detail_site import beds, over_earth, part_callouts, rim_seal, round_drains
from typehaus.emit.draw.detail_standing import LEVELS_IN, lettering, named_rooms, stand
from typehaus.emit.draw.detail_words import plain, plain_dimension, plain_text, sentence
from typehaus.emit.draw.keyed_notes import PRINT_RADIUS_IN
from typehaus.emit.draw.paper import ARCH_SCALES, scale_for_label
from typehaus.emit.draw.scene import (
    ArchDimension,
    Frame,
    Hatch,
    IRNode,
    Leader,
    Polyline,
    Scene,
    SceneBuilder,
    Text,
)
from typehaus.emit.draw.section import section_plane
from typehaus.emit.draw.section_beyond import BEYOND_LAYER, reach_of
from typehaus.emit.draw.section_levels import Rung, emit_ladder, level_lines
from typehaus.emit.draw.section_place import ClearPaper, broken_round
from typehaus.emit.draw.section_poche import _material, ground_nodes, present
from typehaus.emit.draw.sheet_frame import current_paper, view_scale
from typehaus.emit.draw.sheet_geometry import viewport_box
from typehaus.emit.draw.sheet_style import DIMENSION, text_width
from typehaus.emit.draw.view_caption import CAPTION_IN
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.overlay import union_all

_COMPONENT = "A-DETL-CMPT"
_SOIL = "detail-component:soil"
_OFF_IN = 0.14           #: paper between the drawing or its dimensions and a column
_FAR_IN = 4.0            #: a wall further than this from a column is labelled where it stands
_LONG = 44               #: characters past which a part's name becomes a keyed note
_CELL_COLUMN_IN = 1.3    #: the columns a cell of a shared sheet keeps
_SHORT_IN = 6.0         #: a drawing shorter than this lends its columns paper past it
_OVER_IN = 0.6
_OVER_LINE = 0.5          #: how far labels move from their wall to clear an inch of line beyond
_HARDWARE_SCALE = 1.0    #: below 1" = 1'-0" a strap or a screw is too small to point at
_FLOOR_IN = 1.1          #: a column is never squeezed under this
_COLUMN_IN = 1.7         #: a column where the drawing sets its own width
_TALL_IN = 150.0         #: past this height a detail is a wall section, and 1" is plenty
_TALL_SCALE = 1.0
_DIMS_IN = 1.0           #: and the dimensions either side of it


def printed(model: ResolvedModel, view, bare: Scene, frame: Frame, *, context=(), overlay=(),
            dimensions=(), keyed: Sequence[Callout] = (), notes: Iterable[str] = (),
            cell: bool = True) -> Scene:
    """``bare`` (the raw cut) and what goes over it, laid out on ``frame``; without a ``cell``
    to fill, the frame grows to hold its columns."""
    crop = _crop(view)
    parts = [n for n in bare.nodes if getattr(n, "layer", "") == _COMPONENT]
    cut_nodes = [n for n in bare.nodes if getattr(n, "layer", "") != _COMPONENT
                 and not isinstance(n, (Leader, Text, ArchDimension))]
    along = seen_along(model, cut_nodes)
    cut_nodes = [_blank(n) if isinstance(n, Hatch) and n.boundary in along else n
                 for n in cut_nodes]
    nodes, cut = present(bare.model_copy(update={"nodes": tuple(cut_nodes)}), model,
                         section_plane(view), crop, beyond=not cell,
                         bodies=frozenset(n.uid for n in overlay if getattr(n, "uid", None)))
    nodes = _glass(nodes, has_unit=any("frame" in (getattr(n, "tag", None) or "")
                                       for n in (*parts, *overlay)))
    ground = list(ground_nodes(cut)) if cut is not None else []
    behind = [n for n in _without_soil(context)] if ground else list(context)
    callouts = layer_callouts(model, cut_nodes, cut, along)
    nodes, drains = round_drains(model, nodes)
    stone, bedded = beds(model, section_plane(view), crop, cut)
    nodes = over_earth(nodes, stone)
    callouts += [*drains, *bedded]
    if not cell:
        callouts += part_callouts(model, cut_nodes, section_plane(view))
    if frame.scale >= _HARDWARE_SCALE:
        callouts += hardware_callouts(model, [*cut_nodes, *overlay])
    callouts += rim_seal([*parts, *overlay])
    library = model.plan.library
    behind = [d for n in behind for d in _quiet(n, library)]
    over: list[IRNode] = []
    for node in (*parts, *overlay):
        if isinstance(node, Leader) and node.text:
            callouts.append(_part(node))
        elif isinstance(node, Text):
            callouts.append(Callout(text=plain_text(sentence(node.content)), at=node.anchor))
        else:
            over += _quiet(node, library)
    said = {c.key for c in callouts if c.key}
    callouts += [c for c in keyed if c.key not in said]
    callouts, notes = _keyed(_unrepeated(callouts), list(notes))
    notes = _unkeyed(notes, {c.key for c in callouts if c.key})
    dimensions = [n.model_copy(update={"text": plain_dimension(n.text)}) if n.text else n
                  for n in dimensions]
    solid = cut.solid if cut is not None else Polygon()
    earth = cut.earth if cut is not None else Polygon()
    drawn: Sequence[IRNode] = (*behind, *nodes, *ground, *over)
    standing = None
    if not cell and cut is not None and reach_of(crop) is not None:
        standing = stand(model, section_plane(view), crop, frame, bool(notes), cut,
                         drawn=drawn, dimensions=dimensions, callouts=callouts, pieces=nodes,
                         most=_most(view))
        drawn, dimensions, callouts = standing.drawn, standing.dimensions, standing.callouts
        solid, earth, crop, frame = standing.solid, standing.earth, standing.crop, standing.frame
    dimensions = settle(list(dimensions), frame.scale, over, solid)
    scene = bare.model_copy(update={
        "nodes": (*drawn, *dimensions), "frame": frame,
        "notes": tuple(plain(notes, [c.text for c in callouts])), "annotation_requests": ()})
    laid = _with_columns(scene, callouts, crop, frame, cell, solid, earth,
                         standing.levels if standing is not None else (),
                         standing is not None and standing.ladder)
    if standing is None:
        return laid
    return named_rooms(laid, model, section_plane(view), cut, crop, standing.at_z)


def drawn_key_set(overlay) -> set[str]:
    """Keys the overlay's own leaders carry ("K4 gutter")."""
    return {c.key for n in overlay if isinstance(n, Leader) and (c := _part(n)).key}


def _part(node: Leader) -> Callout:
    text = " ".join(node.text.split())
    match = re.match(r"(K\d+)\b", text)
    if match:
        return Callout(key=match.group(1), at=node.to)
    return Callout(text=plain_text(text[:1].upper() + text[1:]), at=node.to)


def _unrepeated(callouts: list[Callout]) -> list[Callout]:
    """A part the layers already name ("Metal Sales Image II ...") is not named twice."""
    heads = [c.text.lower()[:28] for c in callouts if c.shape is not None and len(c.text) >= 28]
    return [c for c in callouts if c.shape is not None or not c.text
            or not any(c.text.lower().startswith(head) for head in heads)]


def _keyed(callouts: list[Callout], notes: list[str]) -> tuple[list[Callout], list[str]]:
    """A long name moves to the notes under a number of its own."""
    used = [int(m.group(1)) for line in notes if (m := re.match(r"K(\d+)\b", line.strip()))]
    top = max(used, default=0)
    out = []
    for item in callouts:
        if item.at is not None and not item.label and len(item.text) > _LONG:
            top += 1
            notes.append(f"K{top}  {item.text}")
            item = Callout(key=f"K{top}", at=item.at)
        out.append(item)
    return out, notes


def _unkeyed(notes: list[str], drawn: set[str]) -> list[str]:
    """A keyed line whose bubble this drawing does not carry is a plain note."""
    out = []
    for line in notes:
        match = re.match(r"(K\d+)\s+(.*)", line.strip(), re.S)
        out.append(line if match is None or match[1] in drawn else f"• {match[2]}")
    if not drawn:
        out = [line for line in out if line.strip().rstrip(":").upper() != "KEYED NOTES"]
    return out


def _quiet(node: IRNode, library) -> list[IRNode]:
    """A component's fill in the section's light tones; sheet metal and sealant stay dark."""
    if isinstance(node, Hatch) and node.pattern and node.pattern != "SOLID" \
            and node.material not in ("flashing", "gutter", "metal", "sealant"):
        return _material(node, library)
    return [node]


def _blank(node: Hatch) -> Hatch:
    return node.model_copy(update={"material": None, "pattern": "airgap"})


def _beside(callouts: list[Callout], drawing, outer, window, solid, beyond, scale: float):
    """Labels of a wall standing far inside the drawing go in the clear space next to it,
    over the lines ``beyond`` where there is none."""
    per = 12.0 / scale
    near, groups = [], {-1: [], 1: []}
    for item in callouts:
        u = centre(item)[0]
        side = item.side or (-1 if u < (drawing[0] + drawing[2]) / 2.0 else 1)
        reach = abs((outer[0] if side < 0 else outer[1]) - u) / per
        far = item.shape is not None and not lies(item) and reach > _FAR_IN
        (groups[side] if far else near).append(item)
    out: list[IRNode] = []
    for side, items in groups.items():
        for wall in _walls(items):
            group = [replace(i, side=side) for i in wall]
            spot = _clear_spot(group, side, window, solid, beyond, per)
            if spot is None:
                near += group
                continue
            x, low, high, width = spot
            solid = solid.union(box(min(x, x + side * width * per), low,
                                    max(x, x + side * width * per), high))
            out += column_nodes(group, drawing, (x, x), (low, high), width, scale)
    return near, out


def _walls(items: list[Callout]) -> list[list[Callout]]:
    """The labels wall by wall: layers a foot apart belong to different walls."""
    out: list[list[Callout]] = []
    for item in sorted(items, key=lambda i: centre(i)[0]):
        if out and centre(item)[0] - centre(out[-1][-1])[0] < 12.0:
            out[-1].append(item)
        else:
            out.append([item])
    return out


def _clear_spot(group: list[Callout], side: int, window, solid, beyond, per: float):
    """``(x, low, high, line width)`` of a clear block of paper beside the group's wall."""
    width = column_width_in(group, _COLUMN_IN)
    tall = column_height_in(group, width) * per
    shapes = [i.shape.bounds for i in group if i.shape is not None]
    edge = max(b[2] for b in shapes) if side > 0 else min(b[0] for b in shapes)
    x = edge + side * 0.45 * per
    low0 = max(window[0], min(b[1] for b in shapes))
    high0 = min(window[1], max(b[3] for b in shapes))
    steps = 24
    best = None
    for i in range(steps + 1):
        low = low0 + (max(low0, high0 - tall) - low0) * i / steps
        block = box(min(x, x + side * width * per), low, max(x, x + side * width * per),
                    low + tall)
        if low + tall > window[1] or block.intersects(solid):
            continue
        cost = _OVER_LINE * block.intersection(beyond).length + low - low0
        if best is None or cost < best[0]:
            best = (cost, (x, low, low + tall, width))
    return best[1] if best is not None else None


def _crop(view):
    (u0, z0), (u1, z1) = view.crop[0].xy_m, view.crop[1].xy_m
    return ((min(u0, u1), min(z0, z1)), (max(u0, u1), max(z0, z1)))


def _without_soil(nodes) -> list[IRNode]:
    """The drain and its stone; the soil and grade come off the ground surface."""
    out = []
    for node in nodes:
        if getattr(node, "pattern", "") == "soil" or getattr(node, "tag", "") in (
                _SOIL, "detail-component:grade-line"):
            continue
        out.append(node)
    return out


def _glass(nodes: list[IRNode], has_unit: bool) -> list[IRNode]:
    """One pane line a wall, and none where the window or door itself is drawn."""
    panes = [n for n in nodes if isinstance(n, Polyline) and n.layer == "A-GLAZ"
             and (n.tag or "").endswith("-void")]
    by_wall: dict = {}
    for node in panes:
        by_wall.setdefault((node.uid, round(node.points[0][1], 2)), []).append(node)
    kept = set() if has_unit else {
        id(sorted(lines, key=lambda n: n.points[0][0])[len(lines) // 2])
        for lines in by_wall.values()}
    drop = {id(n) for n in panes} - kept
    return [n for n in nodes if id(n) not in drop]


def _with_columns(scene: Scene, callouts: list[Callout], crop, frame: Frame,
                  cell: bool, solid: BaseGeometry, earth: BaseGeometry,
                  levels: Sequence[Rung] = (), ladder: bool = False) -> Scene:
    """The columns past the dimensions, the levels past those, and the frame centred on the
    lot: ``crop`` for a cell, what is drawn for a sheet of its own."""
    per = 12.0 / frame.scale
    u0, z0, u1, z1 = (v / M_PER_IN for v in (*crop[0], *crop[1]))
    left, right = u0, u1
    for node in scene.nodes:
        if isinstance(node, ArchDimension):
            a, b = _reach(node, per)
            left, right = min(left, a), max(right, b)
    left, right = left - _OFF_IN * per, right + _OFF_IN * per
    _x, _y, w, h = frame.viewport
    room = max(_FLOOR_IN, (w - (right - left) / per) / 2.0) if cell else _COLUMN_IN
    width = max(column_width_in(callouts, room), 2.0 * PRINT_RADIUS_IN)
    if not cell and reach_of(crop) is not None:   # a joint keeps its crop: strings slide in it
        z0, z1 = _drawn_heights(scene.nodes, (z0, z1), per)
        h = (z1 - z0) / per
    if not cell and h < _SHORT_IN:
        h += 2.0 * _OVER_IN
        z0, z1 = z0 - _OVER_IN * per, z1 + _OVER_IN * per
    tall = max(h * per, z1 - z0)
    middle = (z0 + z1) / 2.0
    pad = 0.12 * per
    window = (max(z0, middle - tall / 2.0) + pad, min(z1, middle + tall / 2.0) - pad)
    beyond = [LineString([*n.points, n.points[0]] if n.closed else n.points)
              for n in scene.nodes if getattr(n, "layer", "") == BEYOND_LAYER]
    near, nodes = _beside(callouts, (u0, z0, u1, z1), (left, right), window,
                          union_all([solid, earth]), union_all(beyond), frame.scale)
    if not solid.is_empty:   # sides are taken from what is cut, not from the air beside it
        low, _a, high, _b = solid.bounds
        u0, u1 = max(u0, low), min(u1, high)
    nodes += column_nodes(near, (u0, z0, u1, z1), (left, right), window, width, frame.scale)
    dims = [n for n in scene.nodes if isinstance(n, ArchDimension)]
    drawn = [n for n in scene.nodes if not isinstance(n, ArchDimension)]
    dims = settle(dims, frame.scale, [*drawn, *nodes], solid)
    nodes = [*dims, *nodes]
    middle_of = ((left + right) / 2.0, frame.center[1])
    if not cell:
        w = (right - left) / per + 2.0 * width + 0.1
        middle_of = (middle_of[0], (z0 + z1) / 2.0)
        # A stack of labels opens a line once, not between each two of them.
        drawn = broken_round(drawn, BEYOND_LAYER,
                             lettering(nodes, per).buffer(0.1 * per).buffer(-0.1 * per))
    edge = right + (width + 0.15) * per
    if levels:   # each mark's own line, back to what stands at that height
        to = edge if ladder else solid.bounds[2]
        nodes += level_lines([(r.met_u + 0.06 * per, to, r.z_in) for r in levels
                              if r.met_u is not None], lettering(nodes, per))
    if ladder and levels:
        marks = SceneBuilder(name="levels", units="in")
        emit_ladder(marks, ClearPaper(frame.scale, ()), list(levels), edge,
                    lambda _z: edge, chain=False)
        nodes += marks.build().nodes
        w += LEVELS_IN
        middle_of = (middle_of[0] + LEVELS_IN * per / 2.0, middle_of[1])
    return scene.model_copy(update={
        "nodes": (*drawn, *nodes),
        "frame": frame.model_copy(update={"center": middle_of, "viewport": (_x, _y, w, h)})})


def _drawn_heights(nodes, crop: tuple[float, float], per: float) -> tuple[float, float]:
    """From the lowest thing drawn to the highest, a string slid past its line included."""
    zs = [z for n in nodes for _u, z in (
        n.points if isinstance(n, Polyline) else n.boundary if isinstance(n, Hatch) else ())]
    zs += [z for n in nodes if isinstance(n, ArchDimension) for z in _rise(n, per)]
    pad = 0.2 * per
    return (min(zs) - pad, max(zs) + pad) if zs else crop


def _rise(node: ArchDimension, per: float) -> tuple[float, float]:
    """The heights a dimension's line and lettering take up."""
    zs = (node.p0[1], node.p1[1])
    if abs(zs[0] - zs[1]) <= abs(node.p0[0] - node.p1[0]):
        return min(zs), max(*zs, zs[0] + node.offset)
    half = text_width(node.text or "", DIMENSION) / 2.0 * per
    middle = sum(zs) / 2.0 + node.text_along
    return min(middle - half, *zs), max(middle + half, *zs)


def _reach(node: ArchDimension, per: float) -> tuple[float, float]:
    """The span across the sheet of a dimension's line and lettering."""
    us = (node.p0[0], node.p1[0])
    if abs(us[0] - us[1]) < abs(node.p0[1] - node.p1[1]):
        x = us[0] + node.offset
        return min(x - 0.22 * per, *us), max(x, *us)
    half = text_width(node.text or "", DIMENSION) / 2.0 * per
    middle = sum(us) / 2.0 + node.text_along
    return min(middle - half, *us), max(middle + half, *us)


def _most(view) -> float | None:
    """The scale the house asks for: a detail never prints larger."""
    asked = scale_for_label(view.scale) if "scale" in view.model_fields_set else None
    return asked[0] if asked else None


def print_frame(view, frame: Frame | None = None, notes: bool = True) -> Frame:
    """The frame a detail prints in: ``frame``'s own cell, else the paper at hand."""
    (u0, z0), (u1, z1) = _crop(view)
    at = ((u0 + u1) / 2.0 / M_PER_IN, (z0 + z1) / 2.0 / M_PER_IN)
    span = ((u1 - u0) / M_PER_IN, (z1 - z0) / M_PER_IN)
    if frame is not None:
        _x, _y, w, h = frame.viewport
        scale, label = next(
            ((s, name) for s, name in ARCH_SCALES if s > frame.scale
             and span[0] / 12.0 * s + 2.0 * (_CELL_COLUMN_IN + _OFF_IN) <= w
             and span[1] / 12.0 * s <= h), (frame.scale, frame.scale_label))
        return frame.model_copy(update={"center": at, "scale": scale, "scale_label": label})
    held = view_scale()
    if held is not None:
        scale, label = held
    else:
        box = viewport_box(current_paper(), notes_panel=notes)
        most = _most(view)
        scale, label = next(
            ((s, name) for s, name in ARCH_SCALES
             if s <= (most or (_TALL_SCALE if span[1] > _TALL_IN else 99.0)) + 1e-9
             and span[0] / 12.0 * s + 2.0 * _COLUMN_IN + _DIMS_IN <= box[2]
             and span[1] / 12.0 * s + CAPTION_IN <= box[3]), ARCH_SCALES[-1])
    view_box = (0.0, 0.0, span[0] / 12.0 * scale, span[1] / 12.0 * scale)
    return Frame(paper=current_paper(), viewport=view_box, center=at, scale=scale,
                 scale_label=label)
