"""Where a printed detail's dimension text stands: on its own line, else just past an end."""

from __future__ import annotations

import math
from collections.abc import Sequence

from shapely.geometry import LineString, Polygon, box
from shapely.geometry.base import BaseGeometry

from typehaus.emit.draw.annotate import (
    dim_text_box,
    dim_text_size,
    is_upright,
    leader_box,
)
from typehaus.emit.draw.keyed_notes import KEY_LAYER
from typehaus.emit.draw.scene import ArchDimension, IRNode, Leader, Polyline
from typehaus.emit.draw.sheet_frame import view_scale
from typehaus.emit.draw.typography import model_in_per_pt

_LINE_PT = 12.0   #: one dimension line's step
_WIDER = 1.35        #: text this much longer than its line still reads as centred on it
_HIT, _CROSS, _OVER = 100.0, 60.0, 30.0   #: text on lettering, a line through text, two lines
_STEP, _SLIDE, _INK = 12.0, 1.5, 4.0
_ON_WALL = 45.0      #: lettering slid past its line onto what is cut
_PAST, _FORCED = 25.0, 6.5   #: past an end by choice, and where nothing else fits


def settle(dims: Sequence[ArchDimension], scale: float, labels: Sequence[IRNode] = (),
           solid: BaseGeometry | None = None) -> list[ArchDimension]:
    """Each string where it reads as its own line's, clear of ``labels`` and one another."""
    taken: list = [box(*leader_box(n, scale)) for n in labels
                   if isinstance(n, Leader) and n.text]
    taken += [Polygon(n.points) for n in labels
              if isinstance(n, Polyline) and n.closed and n.layer == KEY_LAYER]
    leaders = [LineString([n.at, n.to]) for n in labels if isinstance(n, Leader)]
    units = [Polygon(n.points) for n in labels if isinstance(n, Polyline) and n.closed
              and "opening-unit" in (n.tag or "")]
    taken += units
    own = [_line(d, d.offset) for d in dims]
    out = []
    for index, node in enumerate(dims):
        others = [*own[:index], *own[index + 1:]]
        best = min(_tries(node, scale),
                   key=lambda t: _cost(node, t, scale, taken, others, [*leaders, *units], solid))
        own[index] = _line(node, best[0])
        taken.append(box(*dim_text_box(node, best[0], best[1], scale)))
        out.append(node.model_copy(update={"offset": best[0], "text_along": best[1]}))
    return out


def _within(line: LineString, solid: BaseGeometry) -> float:
    return line.intersection(solid).length / line.length if line.length else 0.0


def _line(node: ArchDimension, offset: float) -> LineString:
    if is_upright(node):
        x = node.p0[0] + offset
        return LineString([(x, node.p0[1]), (x, node.p1[1])])
    y = node.p0[1] + offset
    return LineString([(node.p0[0], y), (node.p1[0], y)])


def _tries(node: ArchDimension, scale: float) -> list[tuple[float, float, float]]:
    """``(offset, along, what it costs before anything is in the way)``."""
    width, length = dim_text_size(node, scale)[0], math.dist(node.p0, node.p1)
    alongs = []
    if width <= length * _WIDER:
        alongs.append((0.0, 0.0))
    for k in range(1, 5):
        slide = (length - width) / 2.0 * k / 4.0
        if slide > 0.0:
            alongs += [(slide, _SLIDE * k), (-slide, _SLIDE * k)]
    past = (length + width) / 2.0
    cost = _PAST if alongs else _FORCED
    alongs += [(past, cost), (-past, cost)]
    if view_scale() is not None and abs(node.text_along) > past:   # where its author slid it
        alongs.append((node.text_along, cost - 1.0))
    pitch = _LINE_PT * 1.5 * model_in_per_pt(scale)
    return [(node.offset + step * pitch, along, cost + abs(step) * _STEP)
            for step in (0, 1, -1, 2, -2, -3, -4, -5) for along, cost in alongs]


def _cost(node, spot, scale: float, taken, others, crossed, solid) -> float:
    offset, along, cost = spot
    text = box(*dim_text_box(node, offset, along, scale))
    line = _line(node, offset)
    cost += _HIT * sum(text.intersects(shape) for shape in taken)
    cost += _CROSS * sum(text.intersects(other) for other in (*others, *crossed))
    cost += _OVER * any(line.intersects(other) for other in crossed)
    if offset != node.offset:   # a moved line keeps off the lettering too
        cost += _CROSS * sum(line.intersects(shape) for shape in taken)
    if solid is not None and not solid.is_empty:
        past = abs(along) > math.dist(node.p0, node.p1) / 2.0
        if offset != node.offset and _within(line, solid) > 0.5 > _within(
                _line(node, node.offset), solid):
            cost += _ON_WALL
        cost += (_ON_WALL if past else _INK) * text.intersection(solid).area / text.area
    return cost
