"""The tables of a sheet several views share, set in the paper the views leave.

A view's scene function may carry ``sheet_blocks(model, members)``: the tables all its views on
the sheet need, once. ``members`` are ``(bubble, scene function, scale)``.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from typehaus.emit.draw.schedule_block import ScheduleBlock
from typehaus.emit.draw.schedules.paged_tables import Area, Piece, paginate
from typehaus.emit.draw.sheet_geometry import Rect, Size, keep_out, overlaps
from typehaus.emit.draw.view_pack import GAP_IN, Box, pack

_COLUMNS_IN = (12.0, 10.0, 8.5, 7.0, 6.0, 5.0)   #: widths tried for tables beside the views
_BAND_STEP_IN = 0.5
_MIN_BAND_IN = 2.0


def shared_blocks(model: Any, views: Sequence[tuple[str, Any, float]]) -> list[ScheduleBlock]:
    """Every table the views ask for, kinds of view in first-appearance order."""
    kinds: dict[Any, list[tuple[str, Any, float]]] = {}
    for view in views:
        make = getattr(view[1], "sheet_blocks", None)
        if make is not None:
            kinds.setdefault(make, []).append(view)
    return [block for make, members in kinds.items() for block in make(model, members)]


def place(boxes: Sequence[Box], blocks: Sequence[ScheduleBlock], area: Rect, size: Size,
          drops: Sequence[float] | None = None) -> tuple[list[Rect], list[Piece]] | None:
    """The views' cells and the tables, all on this sheet; ``None`` when no split holds both.

    Views in one row stand on one line with the tables under them, each hung ``drops`` below
    the top so one level runs across them; stacked views line up on their left edge with the
    tables beside them.
    """
    keep = keep_out(size)
    x0, y0, x1, y1 = area
    avoid = (keep,) if keep else ()
    drops = drops or [0.0] * len(boxes)
    wide = max(w for w, _h in boxes)
    deep = max(h + drop for (_w, h), drop in zip(boxes, drops, strict=True))
    row = sum(w for w, _h in boxes) + GAP_IN * (len(boxes) - 1)
    stack = sum(h for _w, h in boxes) + GAP_IN * (len(boxes) - 1)
    if row <= x1 - x0 and y1 - y0 - deep - GAP_IN >= _MIN_BAND_IN:
        spare = (x1 - x0 - row) / len(boxes)
        rects, at = [], x0
        for (w, _h), drop in zip(boxes, drops, strict=True):
            rects.append((at, y1 - deep, at + w, y1 - drop))
            at += w + GAP_IN + spare
        got = _one_page(blocks, Area(x0, y0, x1, y1 - deep - GAP_IN, avoid), size)
        if got is not None and not _hits(rects, keep):
            return rects, got
    if stack <= y1 - y0 and x1 - x0 - wide - GAP_IN >= _COLUMNS_IN[-1]:
        spare = (y1 - y0 - stack) / len(boxes)
        rects, top = [], y1
        for w, h in boxes:
            rects.append((x0, top - h, x0 + w, top))
            top -= h + GAP_IN + spare
        got = _one_page(blocks, Area(x0 + wide + GAP_IN, y0, x1, y1, avoid), size)
        if got is not None and not _hits(rects, keep):
            return rects, got
    for column in _COLUMNS_IN:
        packed = pack(boxes, (x0, y0, x1 - column - GAP_IN, y1), keep)
        if packed is None:
            continue
        got = _one_page(blocks, Area(x1 - column, y0, x1, y1, avoid), size)
        if got is not None:
            return packed, got
    return None


def _one_page(blocks: Sequence[ScheduleBlock], area: Area, size: Size) -> list[Piece] | None:
    pages = paginate(blocks, size, first=area)
    return pages[0] if len(pages) == 1 else None


def _hits(rects: Sequence[Rect], keep: Rect | None) -> bool:
    return keep is not None and any(overlaps(rect, keep) for rect in rects)
