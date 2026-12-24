"""The tables of a sheet several views share, set in the paper the views leave.

A view's scene function may carry ``sheet_blocks(model, members)``: the tables all its views on
the sheet need, once. ``members`` are ``(bubble, scene function, scale)``.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterator, Sequence
from dataclasses import replace
from typing import Any

from typehaus.emit.draw.schedule_block import ScheduleBlock
from typehaus.emit.draw.schedules.paged_tables import Area, Piece, paginate
from typehaus.emit.draw.sheet_geometry import Rect, Size, keep_out, overlaps
from typehaus.emit.draw.view_pack import GAP_IN, Box, pack

_COLUMNS_IN = (12.0, 10.0, 8.5, 7.0, 6.0, 5.0)   #: widths tried for tables beside the views
_BAND_STEP_IN = 0.5
_MIN_BAND_IN = 2.0


def shared_blocks(model: Any, views: Sequence[tuple[str, Any, float]]) -> list[ScheduleBlock]:
    """Every table the views ask for, kinds of view in first-appearance order. Two of one
    heading say which view each is for."""
    kinds: dict[Any, list[tuple[str, Any, float]]] = {}
    for view in views:
        make = getattr(view[1], "sheet_blocks", None)
        if make is not None:
            kinds.setdefault(make, []).append(view)
    found = [(members, block) for make, members in kinds.items() for block in make(model, members)]
    headed = Counter(block.title for _members, block in found)
    return [replace(block, title=f"{block.title}, VIEW {members[0][0]}")
            if headed[block.title] > 1 and len(members) == 1 else block
            for members, block in found]


def place(boxes: Sequence[Box], blocks: Sequence[ScheduleBlock], area: Rect, size: Size,
          drops: Sequence[float] | None = None) -> tuple[list[Rect], list[Piece]] | None:
    """The views' cells and the tables, all on this sheet; ``None`` when no split holds both."""
    for rects, room in _splits(boxes, area, size, drops):
        pages = paginate(blocks, size, (room,))
        if len(pages) == 1:
            return rects, pages[0]
    return None


def flow(boxes: Sequence[Box], blocks: Sequence[ScheduleBlock], area: Rect, size: Size,
         drops: Sequence[float] | None = None) -> tuple[list[Rect], list[list[Piece]]] | None:
    """``place``, with what the views leave no room for on further pages: the split that takes
    fewest. ``None`` when the views leave no room for any."""
    best: tuple[list[Rect], list[list[Piece]]] | None = None
    for rects, room in _splits(boxes, area, size, drops):
        pages = paginate(blocks, size, (room,))
        if pages[0] and (best is None or len(pages) < len(best[1])):
            best = rects, pages
        if len(pages) == 1:
            break
    return best


def leaves_room(boxes: Sequence[Box], area: Rect, size: Size, least: tuple[float, float]) -> bool:
    """Whether views of about these sizes leave a piece of paper ``least`` (w, h) for tables."""
    return any(room.x1 - room.x0 >= least[0] and room.y1 - room.y0 >= least[1]
               for _rects, room in _splits(boxes, area, size, None))


def _splits(boxes: Sequence[Box], area: Rect, size: Size,
            drops: Sequence[float] | None) -> Iterator[tuple[list[Rect], Area]]:
    """The views' cells and the paper left for tables, best first.

    Views in one row stand on one line with the tables under them, each hung ``drops`` below
    the top so one level runs across them, or under the shorter ones at its end; stacked views
    line up on their left edge with the tables beside them; or two rows, beside the lower.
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
        if not _hits(rects, keep):
            yield rects, Area(x0, y0, x1, y1 - deep - GAP_IN, avoid)
    if row <= x1 - x0:   # under the shorter views at the end of a row
        spare = (x1 - x0 - row) / len(boxes)
        rects, at = [], x0
        for (w, h), drop in zip(boxes, drops, strict=True):
            rects.append((at, y1 - drop - h, at + w, y1 - drop))
            at += w + GAP_IN + spare
        if not _hits(rects, keep):
            for first in range(1, len(rects)):
                room = Area(rects[first][0], y0, x1,
                            min(r[1] for r in rects[first:]) - GAP_IN, avoid)
                if room.y1 - y0 >= _MIN_BAND_IN and x1 - room.x0 >= _COLUMNS_IN[-1]:
                    yield rects, room
    if stack <= y1 - y0 and x1 - x0 - wide - GAP_IN >= _COLUMNS_IN[-1]:
        spare = (y1 - y0 - stack) / len(boxes)
        rects, top = [], y1
        for w, h in boxes:
            rects.append((x0, top - h, x0 + w, top))
            top -= h + GAP_IN + spare
        if not _hits(rects, keep):
            yield rects, Area(x0 + wide + GAP_IN, y0, x1, y1, avoid)
    for column in _COLUMNS_IN:
        packed = pack(boxes, (x0, y0, x1 - column - GAP_IN, y1), keep)
        if packed is not None:
            yield packed, Area(x1 - column, y0, x1, y1, avoid)
    for first in range(len(boxes) - 1, 0, -1):   # two rows, beside the views of the lower one
        rects, top = [], y1
        for group in (boxes[:first], boxes[first:]):
            at = x0
            for w, h in group:
                rects.append((at, top - h, at + w, top))
                at += w + GAP_IN
            top = min(rect[1] for rect in rects) - GAP_IN
        room = Area(rects[-1][2] + GAP_IN, y0, x1, min(r[1] for r in rects[:first]) - GAP_IN,
                    avoid)
        if max(r[2] for r in rects) <= x1 and min(r[1] for r in rects) >= y0 \
                and x1 - room.x0 >= _COLUMNS_IN[-1] and room.y1 - y0 >= _MIN_BAND_IN \
                and not _hits(rects, keep):
            yield rects, room


def _hits(rects: Sequence[Rect], keep: Rect | None) -> bool:
    return keep is not None and any(overlaps(rect, keep) for rect in rects)
