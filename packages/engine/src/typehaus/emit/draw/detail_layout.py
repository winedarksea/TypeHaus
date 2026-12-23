"""Where a printed detail's labels, dimensions and levels stand round the drawing."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import replace

from shapely.geometry import LineString, box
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
from typehaus.emit.draw.detail_standing import LEVELS_IN, lettering
from typehaus.emit.draw.keyed_notes import PRINT_RADIUS_IN
from typehaus.emit.draw.scene import (
    ArchDimension,
    Frame,
    Hatch,
    IRNode,
    Polyline,
    Scene,
    SceneBuilder,
)
from typehaus.emit.draw.section_beyond import BEYOND_LAYER, reach_of
from typehaus.emit.draw.section_levels import Rung, emit_ladder, level_lines
from typehaus.emit.draw.section_place import ClearPaper, broken_round
from typehaus.emit.draw.sheet_style import DIMENSION, text_width
from typehaus.quantities import M_PER_IN
from typehaus.resolve.overlay import union_all

OFF_IN = 0.14            #: paper between the drawing or its dimensions and a column
COLUMN_IN = 1.7          #: a column where the drawing sets its own width
_FAR_IN = 4.0            #: a wall further than this from a column is labelled where it stands
_SHORT_IN = 6.0          #: a drawing shorter than this lends its columns paper past it
_OVER_IN = 0.6
_OVER_LINE = 0.5         #: how far labels move from their wall to clear an inch of line beyond
_OVER_MOST_IN = 0.5      #: and past this much line they go to the outside column
_EDGE_IN = 0.08          #: paper kept at a cell's edge
_FLOOR_IN = 1.1          #: a column is never squeezed under this


def with_columns(scene: Scene, callouts: list[Callout], crop, frame: Frame,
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
    left, right = left - OFF_IN * per, right + OFF_IN * per
    _x, _y, w, h = frame.viewport
    room = max(_FLOOR_IN, (w - (right - left) / per) / 2.0 - _EDGE_IN) if cell else COLUMN_IN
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
        # The strings slid once more to clear the labels: the frame follows their lettering.
        heights = [z for n in dims for z in _rise(n, per)]
        z0, z1 = (min([z0, *(z - pad for z in heights)]), max([z1, *(z + pad for z in heights)]))
        h = max(h, (z1 - z0) / per)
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


def _beside(callouts: list[Callout], drawing, outer, window, solid, beyond, scale: float):
    """Labels of a wall standing far inside the drawing go in the clear space next to it; where
    the lines ``beyond`` fill that, to the outside column."""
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
    width = column_width_in(group, COLUMN_IN)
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
        over = block.intersection(beyond).length
        if over > _OVER_MOST_IN * per:
            continue
        cost = _OVER_LINE * over + low - low0
        if best is None or cost < best[0]:
            best = (cost, (x, low, low + tall, width))
    return best[1] if best is not None else None
