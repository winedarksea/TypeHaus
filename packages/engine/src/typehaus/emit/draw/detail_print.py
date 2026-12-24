"""A detail as it prints on a sheet: building-section pens, plain words, tidy columns.

The browser and the letter cards keep ``details``' own drawing; the shared sheets and the
authored detail sheets take this one, laid out at the scale they print at.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Sequence
from dataclasses import replace

from shapely.geometry import Point, Polygon, box

from typehaus.emit.draw.detail_columns import Callout
from typehaus.emit.draw.detail_dims import settle
from typehaus.emit.draw.detail_flashing import opening_of, part_labels
from typehaus.emit.draw.detail_ground import dug, grade_line, wells, without_soil
from typehaus.emit.draw.detail_hardware import hardware_callouts
from typehaus.emit.draw.detail_key_dims import key_dimensions, level_callouts
from typehaus.emit.draw.detail_layers import layer_callouts, seen_along
from typehaus.emit.draw.detail_layout import COLUMN_IN, OFF_IN, with_columns
from typehaus.emit.draw.detail_lines import control_lines, line_key, part_lines
from typehaus.emit.draw.detail_site import beds, over_earth, part_callouts, rim_seal, round_drains
from typehaus.emit.draw.detail_standing import fit_cell, named_rooms, stand
from typehaus.emit.draw.detail_strap import heavy
from typehaus.emit.draw.detail_textures import textured
from typehaus.emit.draw.detail_visible import visible
from typehaus.emit.draw.detail_words import plain, plain_dimension, plain_text, sentence
from typehaus.emit.draw.palette import detail_fill
from typehaus.emit.draw.paper import ARCH_SCALES, scale_for_label
from typehaus.emit.draw.scene import (
    ArchDimension,
    Frame,
    Hatch,
    IRNode,
    Leader,
    Polyline,
    Scene,
    Text,
)
from typehaus.emit.draw.section import section_plane
from typehaus.emit.draw.section_beyond import reach_of
from typehaus.emit.draw.section_breaks import crop_breaks
from typehaus.emit.draw.section_ceilings import without_lids
from typehaus.emit.draw.section_ground import ground_nodes
from typehaus.emit.draw.section_poche import (
    _RUNS,
    _material,
    _thickness,
    present,
)
from typehaus.emit.draw.sheet_frame import current_paper, view_scale
from typehaus.emit.draw.sheet_geometry import viewport_box
from typehaus.emit.draw.view_caption import CAPTION_IN
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.overlay import union_all
from typehaus.resolve.solid_categories import SOLID_CATEGORIES

_COMPONENT = "A-DETL-CMPT"
_LONG = 44               #: characters past which a part's name becomes a keyed note
_CELL_COLUMN_IN = 1.3    #: the columns a cell of a shared sheet keeps
_HARDWARE_SCALE = 1.0    #: below 1" = 1'-0" a strap or a screw is too small to point at
_BOARD_IN = 0.4          #: no sheet metal is this thick: it is a board
_TALL_IN = 150.0         #: past this height a detail is a wall section, and 1" is plenty
_TALL_SCALE = 1.0
_DIMS_IN = 1.0           #: and the dimensions either side of it


def printed(model: ResolvedModel, view, bare: Scene, frame: Frame, *, context=(), overlay=(),
            dimensions=(), keyed: Sequence[Callout] = (), notes: Iterable[str] = (),
            cell: bool = True, derived=None, most: float = 1.5) -> Scene:
    """``bare`` (the raw cut) and what goes over it, laid out on ``frame``; without a ``cell``
    to fill, the frame grows to hold its columns. A cell is of a ``derived`` detail and
    prints no larger than ``most``."""
    crop, plane, library = _crop(view), section_plane(view), model.plan.library
    parts = without_lids([n for n in bare.nodes if getattr(n, "layer", "") == _COMPONENT])
    overlay = without_lids(overlay)
    dimensions = [*dimensions, *(n for n in overlay if isinstance(n, ArchDimension))]
    overlay = [n for n in overlay if not isinstance(n, ArchDimension)]
    cut_nodes = [n for n in bare.nodes if getattr(n, "layer", "") != _COMPONENT
                 and not isinstance(n, (Leader, Text, ArchDimension))]
    if cell:
        cut_nodes = _without_runs(model, cut_nodes)
    along = seen_along(model, cut_nodes)
    cut_nodes = [_blank(n) if isinstance(n, Hatch) and n.boundary in along else n
                 for n in cut_nodes]
    nodes, cut = present(bare.model_copy(update={"nodes": tuple(cut_nodes)}), model,
                         plane, crop, beyond=not cell,
                         bodies=frozenset(n.uid for n in overlay if getattr(n, "uid", None)))
    nodes = _glass(nodes, has_unit=any("frame" in (getattr(n, "tag", None) or "")
                                       for n in (*parts, *overlay)))
    ground = grade_line(list(ground_nodes(cut))) if cut is not None else []
    soiled = ground or wells(model, plane, crop) or (cut is not None and not cut.earth.is_empty)
    behind = without_soil(context) if soiled else list(context)
    callouts = layer_callouts(model, cut_nodes, cut, along)
    nodes, drains = round_drains(model, nodes)
    stone, bedded = beds(model, plane, crop, cut)
    nodes = over_earth(nodes, stone)
    if cut is not None:
        nodes, dry = dug(model, plane, crop, cut, nodes, getattr(derived, "part", None))
        callouts += dry
    callouts += [*drains, *bedded]
    callouts += level_callouts(model, derived, plane, cut, crop) if cell and derived else \
        part_callouts(model, cut_nodes, plane)
    behind = [d for n in behind for d in _quiet(n, library)]
    nodes, straps = heavy(model, nodes)
    over: list[IRNode] = []
    drawn_parts = part_lines([n for n in (*parts, *overlay)
                              if not (isinstance(n, Leader) and n.text or isinstance(n, Text))])
    for node in (*parts, *overlay):
        if isinstance(node, Leader) and node.text:
            callouts.append(_part(node))
        elif isinstance(node, Text):
            callouts.append(Callout(text=plain_text(sentence(node.content)), at=node.anchor))
    for node in drawn_parts:
        over += _quiet(node, library)
    over += straps
    callouts = visible(callouts, [*nodes, *over])
    if (here := opening_of(model, derived)) is not None:
        shown = box(*(v / M_PER_IN for corner in crop for v in corner))
        callouts += [c for c in part_labels(model, *here, [*nodes, *parts, *overlay])
                     if shown.covers(Point(c.at))]
    short = None
    if cell:
        short, frame = fit_cell([*nodes, *over], cut, crop, frame, most,
                                2.0 * (_CELL_COLUMN_IN + OFF_IN))
    per = 12.0 / frame.scale
    nodes = control_lines(model, nodes, per, crop)
    if frame.scale >= _HARDWARE_SCALE:
        callouts += hardware_callouts(model, [*cut_nodes, *overlay])
    callouts += rim_seal(model, [*parts, *overlay])
    said = {c.key for c in callouts if c.key}
    callouts += [c for c in keyed if c.key not in said]
    callouts, notes = _keyed(_unrepeated(callouts), list(notes))
    notes = _unkeyed(notes, {c.key for c in callouts if c.key})
    notes += line_key([*nodes, *over])
    dimensions = [n.model_copy(update={"text": plain_dimension(n.text)}) if n.text else n
                  for n in dimensions]
    if derived is not None:
        dimensions += key_dimensions(model, derived, cut, crop, per)
    solid = cut.solid if cut is not None else Polygon()
    earth = cut.earth if cut is not None else Polygon()
    drawn: Sequence[IRNode] = (*behind, *nodes, *ground, *over)
    standing = None
    if cell and cut is not None:
        breaks = crop_breaks(model, plane, cut, crop, per, view_beyond=False)
        if short is not None:
            drawn = short.nodes(drawn)
            breaks = short.nodes(breaks) + short.marks(
                short.shape(union_all([solid, earth, *_unit_shapes(over)])), per)
            dimensions, callouts = short.nodes(dimensions), [short.callout(c) for c in callouts]
            solid, earth = short.shape(solid), short.shape(earth)
            crop = tuple((u, short.z(z / M_PER_IN) * M_PER_IN) for u, z in crop)
            frame = frame.model_copy(update={"center": (frame.center[0], (
                crop[0][1] + crop[1][1]) / 2.0 / M_PER_IN)})
        drawn = (*drawn, *breaks)
    elif not cell and cut is not None and reach_of(crop) is not None:
        standing = stand(model, plane, crop, frame, bool(notes), cut,
                         drawn=drawn, dimensions=dimensions, callouts=callouts, pieces=nodes,
                         most=_most(view))
        drawn, dimensions, callouts = standing.drawn, standing.dimensions, standing.callouts
        solid, earth, crop, frame = standing.solid, standing.earth, standing.crop, standing.frame
    drawn = textured(list(drawn), library, 12.0 / frame.scale)
    dimensions = settle(list(dimensions), frame.scale, over, solid)
    scene = bare.model_copy(update={
        "nodes": (*drawn, *dimensions), "frame": frame,
        "notes": tuple(plain(notes, [c.text for c in callouts])), "annotation_requests": ()})
    laid = with_columns(scene, callouts, crop, frame, cell, solid, earth,
                        standing.levels if standing is not None else (),
                        standing is not None and standing.ladder)
    if standing is None:
        return laid
    return named_rooms(laid, model, plane, cut, crop, standing.at_z)


def _without_runs(model: ResolvedModel, nodes: list[IRNode]) -> list[IRNode]:
    """A joint's cut without the pipes, ducts and wires that happen to pass; the drain pipe at
    a footing is part of the joint."""
    runs = {s.uid for s in model.solids if s.category != "drain_tile"
            and (row := SOLID_CATEGORIES.get(s.category)) is not None and row.trade in _RUNS}
    rings = {n.points for n in nodes if isinstance(n, Polyline) and n.uid in runs}
    return [n for n in nodes if getattr(n, "uid", None) not in runs
            and getattr(n, "boundary", None) not in rings]


def _unit_shapes(nodes: Iterable[IRNode]) -> list[Polygon]:
    return [Polygon(n.points).buffer(0) for n in nodes if isinstance(n, Polyline) and n.closed
            and "opening-unit" in (n.tag or "")]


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
    """One label a thing: a part whose name opens as a layer's does ("Laminated asphalt
    shingle, ...") is that layer, whose label takes on what else the part's says; and the
    same words are said once."""
    heads = {i: c.text for i, c in enumerate(callouts) if c.shape is not None}
    same = {i: at for i, c in enumerate(callouts) if c.shape is None and not c.label and (
        at := next((h for h, head in heads.items() if _same_thing(c.text, head)), None))
        is not None}
    for i, at in same.items():
        heads[at] = _with_facts(heads[at], callouts[i].text)
    out: list[Callout] = []
    said: set[str] = set()
    for i, item in enumerate(callouts):
        item = replace(item, text=heads[i]) if i in heads else item
        words = item.text.lower()
        if words and (words in said or i in same):
            continue
        said.add(words)
        out.append(item)
    return out


def _with_facts(layer: str, part: str) -> str:
    """``layer`` and each fact after ``part``'s own name that it does not already state."""
    for fact in (f.strip() for f in re.split(r"[,:;]\s", part)[1:]):
        if not _words_of(fact) <= _words_of(layer):
            layer += f", {fact}"
    return layer


def _words_of(text: str) -> set[str]:
    return set(re.sub(r"[^a-z0-9%/. ]", " ", text.lower()).split())


def _same_thing(part: str, layer: str) -> bool:
    """Whether the name before the first comma or colon is the layer's own."""
    a, b = (re.sub(r"[^a-z0-9 ]", "", re.split(r"[,:;]", text)[0].lower()).split()
            for text in (part, layer))
    short = min(len(a), len(b))
    return short > 2 and a[:short] == b[:short]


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
        if node.pattern == "metal" and node.material and _thickness(node.boundary) > _BOARD_IN:
            return [node.model_copy(update={
                "fill": detail_fill(node.material, None), "pattern": "SOLID"})]
        return _material(node, library)
    return [node]


def _blank(node: Hatch) -> Hatch:
    return node.model_copy(update={"material": None, "pattern": "airgap"})


def _crop(view):
    (u0, z0), (u1, z1) = view.crop[0].xy_m, view.crop[1].xy_m
    return ((min(u0, u1), min(z0, z1)), (max(u0, u1), max(z0, z1)))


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


def _most(view) -> float | None:
    """The scale the house asks for: a detail never prints larger."""
    asked = scale_for_label(view.scale) if "scale" in view.model_fields_set else None
    return asked[0] if asked else None


def print_frame(view, frame: Frame | None = None, notes: bool = True,
                largest: float = 99.0) -> Frame:
    """The frame a detail prints in: ``frame``'s own cell at ``largest`` or less, else the
    paper at hand."""
    (u0, z0), (u1, z1) = _crop(view)
    at = ((u0 + u1) / 2.0 / M_PER_IN, (z0 + z1) / 2.0 / M_PER_IN)
    span = ((u1 - u0) / M_PER_IN, (z1 - z0) / M_PER_IN)
    if frame is not None:
        _x, _y, w, h = frame.viewport
        scale, label = next(
            ((s, name) for s, name in ARCH_SCALES if s <= largest and (
                s <= frame.scale or (span[0] / 12.0 * s + 2.0 * (_CELL_COLUMN_IN + OFF_IN) <= w
                                     and span[1] / 12.0 * s <= h))),
            (frame.scale, frame.scale_label))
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
             and span[0] / 12.0 * s + 2.0 * COLUMN_IN + _DIMS_IN <= box[2]
             and span[1] / 12.0 * s + CAPTION_IN <= box[3]), ARCH_SCALES[-1])
    view_box = (0.0, 0.0, span[0] / 12.0 * scale, span[1] / 12.0 * scale)
    return Frame(paper=current_paper(), viewport=view_box, center=at, scale=scale,
                 scale_label=label)
