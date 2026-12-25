"""Where a printed detail's labels, dimensions and levels stand round the drawing."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import replace

from shapely.geometry import LineString, Point, box
from shapely.geometry.base import BaseGeometry

from typehaus.emit.draw.annotate import dim_label, dim_text_box
from typehaus.emit.draw.detail_columns import (
    WINDOW_PAD_IN,
    Callout,
    centre,
    column_height_in,
    column_nodes,
    column_width_in,
    lies,
    tallest,
)
from typehaus.emit.draw.detail_dims import settle
from typehaus.emit.draw.detail_lines import UNIT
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
from typehaus.emit.draw.section_poche import _polygon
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
_OVER_STRINGS_IN = 2.0   #: but where leaders to that column would cross a string, past this
_OFF_WALL_IN = 3.0       #: how far past a wall's ends its labels may stand
_ACROSS_IN = 1.0         #: what the wall's other side costs them
_STEPS = 48
_BUCK = "detail-component:opening-buck"   #: cast in, so not something seen past the cut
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
    pad = WINDOW_PAD_IN * per
    window = (max(z0, middle - tall / 2.0) + pad, min(z1, middle + tall / 2.0) - pad)
    beyond = [LineString([*n.points, n.points[0]] if n.closed else n.points)
              for n in scene.nodes if getattr(n, "layer", "") == BEYOND_LAYER]
    unit = [ring for n in scene.nodes if isinstance(n, Polyline)
            and (n.tag or "").startswith((UNIT, _BUCK))
            and (ring := _polygon(n.points)) is not None]
    strings = [box(*dim_text_box(n, n.offset, n.text_along, frame.scale)).union(
        LineString([n.p0, n.p1])).envelope for n in scene.nodes if isinstance(n, ArchDimension)]
    near, nodes = _beside(callouts, (u0, z0, u1, z1), (left, right), window,
                          union_all([solid, *unit]), earth, union_all(beyond), strings,
                          frame.scale)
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
        to, cut = edge if ladder else solid.bounds[2], union_all([solid, earth])
        nodes += level_lines([(_clear_of(cut, r.met_u, to, r.z_in) + 0.06 * per, to, r.z_in)
                              for r in levels if r.met_u is not None], lettering(nodes, per))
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


def _clear_of(cut, met_u: float, to: float, z: float) -> float:
    """Where a level's line may start: past everything cut between what it measures and its
    mark, so it never runs through another wall or the ground."""
    if to - met_u < 0.5:
        return met_u
    crossed = cut.intersection(LineString([(met_u + 0.5, z), (to, z)]))
    return met_u if crossed.is_empty else max(met_u, crossed.bounds[2])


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
    half = text_width(dim_label(node), DIMENSION) / 2.0 * per
    middle = sum(zs) / 2.0 + node.text_along
    return min(middle - half, *zs), max(middle + half, *zs)


def _reach(node: ArchDimension, per: float) -> tuple[float, float]:
    """The span across the sheet of a dimension's line and lettering."""
    us = (node.p0[0], node.p1[0])
    if abs(us[0] - us[1]) < abs(node.p0[1] - node.p1[1]):
        x = us[0] + node.offset
        return min(x - 0.22 * per, *us), max(x, *us)
    half = text_width(dim_label(node), DIMENSION) / 2.0 * per
    middle = sum(us) / 2.0 + node.text_along
    return min(middle - half, *us), max(middle + half, *us)


def _beside(callouts: list[Callout], drawing, outer, window, solid, earth, beyond, strings,
            scale: float):
    """Labels of a wall standing far inside the drawing go in the clear space next to it, the
    soil or the air, off the dimension ``strings``; where the lines ``beyond`` fill that, to
    the outside column."""
    per = 12.0 / scale
    near, groups = [], {-1: [], 1: []}
    for item in callouts:
        u = centre(item)[0]
        side = item.side or (-1 if u < (drawing[0] + drawing[2]) / 2.0 else 1)
        reach = abs((outer[0] if side < 0 else outer[1]) - u) / per
        far = item.shape is not None and not lies(item) and reach > _FAR_IN \
            or _in_the_open(item, solid, earth) and _led_across([item], outer[side > 0], strings)
        (groups[side] if far else near).append(item)
    out: list[IRNode] = []
    for side, items in groups.items():
        for wall, face in ((part, face) for every in _walls(items) for lift in _lifts(every)
                           for face, part in _faces(lift, side)):
            most = _OVER_STRINGS_IN if _led_across(wall, outer[side > 0], strings) \
                else _OVER_MOST_IN
            spot = _clear_spot(wall, face, window, solid, earth, beyond, strings, per, most)
            if spot is None:
                near += [replace(i, side=side) for i in wall]
                continue
            way, x, low, high, width = spot
            solid = solid.union(box(min(x, x + way * width * per), low,
                                    max(x, x + way * width * per), high))
            out += column_nodes([replace(i, side=way) for i in wall], drawing, (x, x),
                                (low, high), width, scale)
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


def _lifts(wall: list[Callout]) -> list[list[Callout]]:
    """A wall's labels, the framing apart from the stem it stands on: no layer spans the two."""
    out: list[list[Callout]] = []
    top = 0.0
    for item in sorted(wall, key=lambda i: tallest(i)[0]):
        low, high = tallest(item)
        if out and low < top - 1.0:
            out[-1].append(item)
            top = max(top, high)
        else:
            out.append([item])
            top = high
    return out


def _faces(lift: list[Callout], side: int) -> list[tuple[int, list[Callout]]]:
    """``(side, labels)``: the layers on the far face of the thickest one lead off that face."""
    def thick(item: Callout) -> float:
        return item.shape.bounds[2] - item.shape.bounds[0] if item.shape is not None else 0.0

    core = centre(max(lift, key=thick))[0]
    far = [i for i in lift if side * (centre(i)[0] - core) < -0.01]
    near = [i for i in lift if i not in far]
    return [(way, part) for way, part in ((side, near), (-side, far)) if part]


def _in_the_open(item: Callout, solid, earth) -> bool:
    """A part named at a point that nothing cut covers: something seen past the cut."""
    return item.at is not None and bool(item.text) and not item.key \
        and not any(s.buffer(0.5).intersects(Point(item.at)) for s in (solid, earth))


def _led_across(group: list[Callout], x: float, strings) -> bool:
    """Whether leaders level with these to the outside column at ``x`` cross a string."""
    heights = [tallest(i) for i in group]
    us = [centre(i)[0] for i in group]
    path = box(min(*us, x), min(low for low, _high in heights), max(*us, x),
               max(high for _low, high in heights))
    return any(path.intersects(string) for string in strings)


def _clear_spot(group: list[Callout], side: int, window, solid, earth, beyond, strings,
                per: float, most: float):
    """``(way, x, low, high, line width)`` of a clear block of paper beside the group's wall:
    ``side`` for choice, level with it for choice, and with no string to lead across."""
    width = column_width_in(group, COLUMN_IN)
    tall = column_height_in(group, width) * per
    shapes = [i.shape.bounds if i.shape is not None else (*centre(i), *centre(i)) for i in group]
    heights = [tallest(i) for i in group]
    low0 = max(window[0], min(low for low, _high in heights))
    high0 = max(low0, min(window[1], max(high for _low, high in heights)) - tall)
    first, last = max(window[0], low0 - _OFF_WALL_IN * per), high0 + _OFF_WALL_IN * per
    best = None
    for way in (side, -side):
        edge = max(b[2] for b in shapes) if way > 0 else min(b[0] for b in shapes)
        x = edge + way * 0.45 * per
        for i in range(_STEPS + 1):
            low = first + (last - first) * i / _STEPS
            ends = (x, x + way * width * per)
            block = box(min(ends), low, max(ends), low + tall)
            if low + tall > window[1] or block.intersects(solid) \
                    or block.intersects(earth) and not earth.contains(block) \
                    or any(block.intersects(string) for string in strings):
                continue
            over = block.intersection(beyond).length
            if over > most * per:
                continue
            between = box(min(edge, x), min(low, high0 + tall), max(edge, x),
                          max(low + tall, low0))
            cost = (_OVER_LINE * over + abs(low - low0) + (way != side) * _ACROSS_IN * per
                    + 1.5 * max(0.0, low0 - low, low - high0)
                    + 9.0 * per * sum(between.intersects(string) for string in strings))
            if best is None or cost < best[0]:
                best = (cost, (way, x, low, low + tall, width))
    return best[1] if best is not None else None
