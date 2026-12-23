"""How far a wall's studs step where it changes size: a short figure across the step, so each run
is set out to its own studs."""

from __future__ import annotations

from collections.abc import Iterable

from shapely.geometry import LineString, Point, box

from typehaus.emit.draw.floor_sheet.canvas import HARD, TAG, Canvas, Pt
from typehaus.emit.draw.floor_sheet.outdoor import leader
from typehaus.emit.draw.floor_sheet.wall_stations import Step
from typehaus.emit.draw.lineweights import LIGHT, REFERENCE
from typehaus.quantities import M_PER_IN
from typehaus.takeoff.stone_pieces import inches_text

LAYER = "A-ANNO-DIMS"
_TICK_IN = 0.04
_PAST_IN = 0.05       #: the line runs this far past the far tick
_THROUGH = 1.0        #: what a figure on the wall's other side costs
_TRIES = 14           #: how far along the wall, and out from it, the figure may stand
_TRY_IN = 0.06


def emit_steps(c: Canvas, steps: Iterable[Step], walls) -> bool:
    """One figure a step, beside the set-back run; whether there was one."""
    drawn = False
    for step in steps:
        if c.holds(_at(step, step.near / M_PER_IN, step.where / M_PER_IN)):
            _emit(c, step, walls)
            drawn = True
    return drawn


def _at(step: Step, station: float, across: float) -> Pt:
    return (station, across) if step.axis == 0 else (across, station)


def _emit(c: Canvas, step: Step, walls) -> None:
    p, near, far = c.per, step.near / M_PER_IN, step.far / M_PER_IN
    where, text = step.where / M_PER_IN, inches_text(round((far - near) * 8.0) / 8.0)
    w, h = c.size(text, TAG)
    deep, wide = (w, h) if step.axis == 0 else (h, w)   # of the figure, off the wall and along it
    best = None
    for i in range(1, _TRIES + 1):
        across = where + step.way * i * _TRY_IN * p
        if (across - where) * step.way > step.length / M_PER_IN:
            break
        if not walls.contains(Point(_at(step, far + 1.0, across))):
            continue   # an opening
        for j, out in ((j, out) for out in (-1, 1) for j in range(1, _TRIES + 1)):
            start = near if out < 0 else far
            end = start + out * (_TICK_IN + j * _TRY_IN) * p
            line = _at(step, start, across), _at(step, end, across)
            x, y = _at(step, end + out * (deep / 2.0 + 0.02 * p), across)
            at = ((x - w / 2, y - h / 2, x + w / 2, y + h / 2) if step.axis == 0
                  else (x - wide / 2, y - deep / 2, x + wide / 2, y + deep / 2))
            own = 0.15 * i + 0.3 * j + _THROUGH * (out > 0)
            if best is not None and own >= best[0]:
                continue
            open_side = line if out < 0 else (_at(step, near - _PAST_IN * p, across),
                                                   _at(step, near, across))
            cost = own + c.cost(at) + HARD * c.crosses(*line, walls) \
                + 40.0 * walls.intersection(LineString(open_side)).length / p
            if best is None or cost < best[0]:
                best = (cost, across, end, (x, y))
    if best is not None and best[0] < HARD:
        _cost, across, end, spot = best
        _draw(c, step, near, far, across, end)
        c.text(spot, text, TAG, layer=LAYER)
        return
    across = where + step.way * 2 * _TRY_IN * p
    end = near - 2 * _TRY_IN * p
    _draw(c, step, near, far, across, end)
    leader(c, _at(step, end, across), [(text, TAG)], "setout")


def _draw(c: Canvas, step: Step, near: float, far: float, across: float, end: float) -> None:
    p, k = c.per, _TICK_IN * c.per
    begin = far + _PAST_IN * p if end < near else near - _PAST_IN * p
    c.line([_at(step, begin, across), _at(step, end, across)], LAYER, REFERENCE, fixed=True,
           soft=8.0)
    for station in (near, far):
        x, y = _at(step, station, across)
        c.line([(x - k, y - k), (x + k, y + k)], LAYER, LIGHT * 1.4, fixed=True)
    c.line([_at(step, near, step.where / M_PER_IN), _at(step, near, across + step.way * k)],
           LAYER, REFERENCE, fixed=True)
    (x0, y0), (x1, y1) = _at(step, begin, across), _at(step, end, across)
    c.keep_clear(box(min(x0, x1) - k, min(y0, y1) - k, max(x0, x1) + k, max(y0, y1) + k), HARD)
