"""A side of the match line with one thing on it: drawn as an inset on its neighbor's sheet.

The inset prints at the neighbor's scale in the paper its plan and tables leave, the whole side
where that fits, else the ground round the thing. Its key, tables and notes join the neighbor's.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import replace

from shapely.geometry import box

from typehaus.emit.draw.elevation_inset import _moved
from typehaus.emit.draw.floor_sheet.canvas import NAME, NOTE, Box, Canvas
from typehaus.emit.draw.lineweights import LIGHT
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.trade_sheet.marks import mark_key

Rect = tuple[float, float, float, float]
Pt = tuple[float, float]

_ROUND_FT = (9.0, 6.0, 4.0)     #: ground shown each way from the thing, where the side is too big
_EDGE_IN, _CAPTION_IN, _AIR_IN = 0.12, 0.5, 0.3
_STEP_IN = 0.25


def windows(side: Box, at: Pt) -> list[Box]:
    """What an inset may show, model inches: all of ``side``, then less and less round ``at``."""
    out = [side]
    for feet in _ROUND_FT:
        reach = feet * 12.0
        near = box(at[0] - reach, at[1] - reach, at[0] + reach, at[1] + reach)
        out.append(near.intersection(box(*side)).bounds)
    return out


def captioned(c: Canvas, title: str, label: str) -> None:
    """A frame round everything on ``c``, its name and scale over it."""
    b = c.bounds()
    assert b is not None
    e = _EDGE_IN * c.per
    x0, y0, x1, y1 = b[0] - e, b[1] - e, b[2] + e, b[3] + e
    frame = Canvas(c.scale)
    frame.line([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], "A-ANNO-SYMB", LIGHT, closed=True)
    frame.text((x0, y1 + 0.34 * c.per), title, NAME, align="left")
    frame.text((x0, y1 + 0.12 * c.per), label, NOTE, align="left")
    c.nodes += frame.finished()


def size(c: Canvas) -> tuple[float, float]:
    """The paper ``c`` and its caption take."""
    b = c.bounds() or (0.0, 0.0, 1.0, 1.0)
    return ((b[2] - b[0]) / c.per + 2 * _EDGE_IN,
            (b[3] - b[1]) / c.per + 2 * _EDGE_IN + _CAPTION_IN)


def free_spot(want: tuple[float, float], area: Rect, taken: Sequence[Rect]) -> Pt | None:
    """The lower left corner of the highest clear paper in ``area`` that holds ``want``."""
    w, h = want
    top = area[3]
    while top - h >= area[1]:
        x = area[0]
        while x + w <= area[2]:
            spot = (x - _AIR_IN, top - h - _AIR_IN, x + w + _AIR_IN, top + _AIR_IN)
            if not any(spot[0] < r[2] and r[0] < spot[2] and spot[1] < r[3] and r[1] < spot[3]
                       for r in taken):
                return (x, top - h)
            x += _STEP_IN
        top -= _STEP_IN
    return None


def set_down(c: Canvas, corner: Pt, model_at: Callable[[float, float], Pt]) -> list:
    """``c``'s nodes with the frame's lower left at ``corner``, paper inches."""
    b = c.bounds()
    assert b is not None
    e = _EDGE_IN * c.per
    x, y = model_at(*corner)
    by = (x - (b[0] - e), y - (b[1] - e))
    return [_moved(node, by) for node in c.finished()]


def joined(drawn, extra):
    """``drawn`` with the inset's key rows, table rows and notes among its own."""
    said = {text for _glyph, text in drawn.key}
    tables, more = [], {t.title: t for t in extra.tables if isinstance(t, ScheduleTable)}
    for table in drawn.tables:
        other = more.pop(table.title, None) if isinstance(table, ScheduleTable) else None
        if other is not None and other.columns == table.columns:
            rows = sorted(dict.fromkeys((*table.rows, *other.rows)), key=lambda r: mark_key(r[0]))
            table = replace(table, rows=tuple(rows),
                            notes=tuple(dict.fromkeys((*table.notes, *other.notes))))
        tables.append(table)
    return replace(drawn, key=[*drawn.key, *(row for row in extra.key if row[1] not in said)],
                   tables=[*tables, *more.values()],
                   notes=list(dict.fromkeys((*drawn.notes, *extra.notes))))
