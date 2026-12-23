"""Machines standing close with ducts all round them, drawn again larger beside the same plan.

The plan boxes the ground and letters it; the enlargement goes in the paper its tables leave. A
plan with no such paper stays as it is: everything on the enlargement is on the plan too.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from copy import copy

from shapely.geometry import Polygon, box

from typehaus.emit.draw.floor_sheet.canvas import NOTE, Box, Canvas
from typehaus.emit.draw.lineweights import LIGHT
from typehaus.emit.draw.paper import ARCH_SCALES
from typehaus.emit.draw.scene import Hatch, IRNode, Polyline, Text
from typehaus.emit.draw.trade_sheet import inset
from typehaus.emit.draw.trade_sheet.place import Labels

Rect = tuple[float, float, float, float]
Rung = tuple[float, str]

_NEAR_IN = 36.0         #: machines this close are one cluster
_ROUND_IN = 24.0        #: ground shown round it
_CROWD = 8              #: marks on that ground before it is drawn again
_MOST = 2.0             #: how much larger, the largest tried first
_LAYER = "A-ANNO-SYMB"


def clusters(machines: Sequence[Polygon], lettered: Sequence) -> list[Box]:
    """The ground round each group of ``machines``, model inches, that holds too many of the
    ``lettered`` things (machines, ducts and risers) to read at the plan's scale."""
    groups: list[list[Polygon]] = []
    for shape in machines:
        near = [g for g in groups if any(shape.distance(other) <= _NEAR_IN for other in g)]
        groups = [g for g in groups if g not in near] + [[shape, *(s for g in near for s in g)]]
    out: list[Polygon] = []
    for group in groups:
        x0, y0, x1, y1 = (f(s.bounds[i] for s in group)
                          for i, f in enumerate((min, min, max, max)))
        ground = box(x0 - _ROUND_IN, y0 - _ROUND_IN, x1 + _ROUND_IN, y1 + _ROUND_IN)
        if len(group) > 1 and sum(ground.intersects(thing) for thing in lettered) >= _CROWD:
            out.append(ground)
    return sorted((g.bounds for g in out), key=lambda b: (-b[3], b[0]))


def rungs(scale: float) -> list[Rung]:
    """The scales over the plan's, up to twice it, largest first."""
    return [rung for rung in ARCH_SCALES if scale < rung[0] <= _MOST * scale]


def beside_plan(c: Canvas, grounds: Sequence[Box], draw: Callable[[Box, float], Canvas],
                scale: float, area: Rect, taken: Sequence[Rect], model_at,
                ) -> tuple[Canvas, list[IRNode]]:
    """``c`` with each ground that found paper boxed and lettered, and the enlargements."""
    taken, nodes, boxed = list(taken), [], []
    for ground in grounds:
        if not c.holds(((ground[0] + ground[2]) / 2.0, (ground[1] + ground[3]) / 2.0)):
            continue        # past the match line
        letter = chr(ord("A") + len(boxed))
        for rung in rungs(scale):
            large = _copied(draw(ground, rung[0]))
            inset.captioned(large, f"ENLARGED PLAN {letter}", f"SCALE {rung[1]}")
            want = inset.size(large)
            spot = inset.free_spot(want, area, taken)
            if spot is not None:
                nodes += _set_down(large, spot, model_at, c.per)
                taken.append((*spot, spot[0] + want[0], spot[1] + want[1]))
                boxed.append((ground, letter))
                break
    return (_boxed(c, boxed) if boxed else c), nodes


def _copied(c: Canvas) -> Canvas:
    """A plan is kept between passes, so nothing is added to it."""
    out = copy(c)
    for name in ("nodes", "ink", "_texts", "_masks", "_things", "_weights", "issues"):
        setattr(out, name, list(getattr(c, name)))
    out._tree = None
    return out


def _boxed(c: Canvas, grounds: Sequence[tuple[Box, str]]) -> Canvas:
    out = _copied(c)
    labels = Labels(out)
    for (x0, y0, x1, y1), letter in grounds:
        out.line([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], _LAYER, LIGHT, closed=True,
                 linetype="DASHED", soft=1.0)
        middle = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        labels.near([(x0, y1), (x1, y1), (x0, y0), (x1, y0), (middle[0], y1), (middle[0], y0),
                     (x0, middle[1]), (x1, middle[1])], f"ENLARGED PLAN {letter}",
                    clear_in=0.02, style=NOTE)
    return out


def _set_down(large: Canvas, corner: tuple[float, float], model_at, per: float) -> list[IRNode]:
    """``large``'s nodes at ``per``, its frame's lower left at ``corner``, paper inches."""
    b = large.bounds()
    assert b is not None
    edge, k = inset._EDGE_IN * large.per, per / large.per
    x, y = model_at(*corner)

    def put(at):
        return (x + (at[0] - b[0] + edge) * k, y + (at[1] - b[1] + edge) * k)

    out: list[IRNode] = []
    for node in large.finished():
        if isinstance(node, Polyline):
            out.append(node.model_copy(update={"points": tuple(map(put, node.points))}))
        elif isinstance(node, Hatch):
            out.append(node.model_copy(update={"boundary": tuple(map(put, node.boundary))}))
        else:
            assert isinstance(node, Text)
            out.append(node.model_copy(update={"anchor": put(node.anchor)}))
    return out
