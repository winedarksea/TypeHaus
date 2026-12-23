"""One task page composed: crops of the plan, the rows about them and the details they cite.

The crops stand at the upper left, the details in a block at another corner, the tables in the
clear paper left. Of the arrangements that hold everything the best shows the details largest,
then the most floor inside the wall. None shrinks lettering: what does not fit is split.
"""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from dataclasses import replace
from itertools import permutations
from typing import NamedTuple, Protocol

from typehaus.emit.draw.field.drawing import Drawing
from typehaus.emit.draw.field.pages import FieldPage
from typehaus.emit.draw.field.tasks.details import footprint
from typehaus.emit.draw.paper import LEDGER
from typehaus.emit.draw.schedule_block import ScheduleBlock
from typehaus.emit.draw.schedules.paged_tables import Area, Piece, paginate
from typehaus.emit.draw.schedules.tables import head_height, lay, preferred_width
from typehaus.emit.draw.sheet_geometry import PAD_IN, Rect, content_box, overlaps
from typehaus.emit.draw.sheet_style import BODY
from typehaus.emit.draw.view_caption import Caption

GAP_IN = 0.24
_STEP_IN = 0.25           #: more floor inside the wall, tried at a time
_LEAST_ROOM = (3.2, 0.8)
_ROOMS = 6                #: the biggest clear rooms worth trying
_TIGHTEST = 0.8          #: of the paper tables ask for, the least worth trying
_TOL = 1e-6


class Crop(Protocol):
    def size(self) -> tuple[float, float]: ...
    def deeper(self, by: float) -> Crop: ...
    def placed(self, drawing: Drawing, x: float, top: float) -> list[tuple[Drawing, Rect]]: ...


Captioned = tuple[Crop, Drawing, Caption]


def compose(crops: Sequence[Sequence[Captioned]], details: Sequence[Sequence[Drawing]],
            choices: Sequence[Sequence[ScheduleBlock]], *, smaller: bool = True,
            ) -> FieldPage | None:
    """The page, or ``None`` where one does not hold it. ``crops`` are the ways to cut the plan,
    best first; ``details`` each detail at its scales, largest first and, unless ``smaller``,
    only so; ``choices`` the tables, fullest first."""
    levels = max((len(sizes) for sizes in details), default=1)
    if any(not sizes for sizes in details):
        return None
    tables = [Asked(blocks, _area(blocks)) for blocks in choices]
    for level in range(levels if smaller else 1):
        drawn = [sizes[min(level, len(sizes) - 1)] for sizes in details]
        for asked in tables:
            for cut in crops:
                for down in (False, True) if len(cut) > 1 else (False,):
                    found = [page for grid in _grids(drawn)
                             for corner in (_CORNERS if drawn else _CORNERS[:1])
                             if (page := _arranged(cut, down, grid, corner, asked)) is not None]
                    if found:
                        return _deepest(cut, down, asked, found)
    return None


# --- one arrangement -----------------------------------------------------------------------

_CORNERS = ("under", "foot right", "top right")
Grid = tuple[list[tuple[Drawing, Rect]], float, float]


def _grids(drawn: Sequence[Drawing]) -> list[Grid]:
    """The details in one, two or three columns, from ``(0, 0)`` down; with their extent."""
    out: list[Grid] = []
    cells = [footprint(d) for d in drawn]
    for columns in range(1, min(3, len(drawn)) + 1):
        wide = [max(w for w, _h in cells[c::columns]) for c in range(columns)]
        placed, top = [], 0.0
        for row in range(0, len(drawn), columns):
            high = max(h for _w, h in cells[row:row + columns])
            for c, item in enumerate(drawn[row:row + columns]):
                x = sum(wide[:c]) + GAP_IN * c
                placed.append((item, (x, top - high, x + wide[c],
                                      top - high + cells[row + c][1])))   # captions in line
            top -= high + GAP_IN
        out.append((placed, sum(wide) + GAP_IN * (columns - 1), -top - GAP_IN))
    return out or [([], 0.0, 0.0)]


Arranged = tuple[FieldPage, Grid, str, int]   #: the last, how far its tables wander


def _arranged(crops: Sequence[Captioned], down: bool, grid: Grid, corner: str,
              asked: Asked) -> Arranged | None:
    x0, y0, x1, y1 = content_box(LEDGER)
    shown = _crops(crops, down, (x0, y0, x1, y1))
    if shown is None:
        return None
    taken = [rect for _d, rect in shown]
    cells, wide, high = grid
    if cells:
        foot = min((r[1] for r in taken), default=y1 + GAP_IN) - GAP_IN
        left, top = {"under": (x0, foot), "foot right": (x1 - wide, y0 + high),
                     "top right": (x1 - wide, y1)}[corner]
        block = (left, top - high, left + wide, top)
        if left < x0 - _TOL or block[1] < y0 - _TOL or top > y1 + _TOL or any(
                overlaps(_grown(rect), block) for rect in taken):
            return None
        cells = [(d, (r[0] + left, r[1] + top, r[2] + left, r[3] + top)) for d, r in cells]
        taken = [*taken, block]
    laid = _tables(asked, taken, (x0, y0, x1, y1))
    if laid is None:
        return None
    pieces, wander = laid
    key = tuple(d.ink for d, _rect in shown if d.caption is not None)
    return FieldPage(drawings=(*shown, *cells), pieces=pieces,
                     key=(crops[0][1], key) if key else None), grid, corner, wander


def _deepest(crops: Sequence[Captioned], down: bool, asked: Asked,
             found: Sequence[Arranged]) -> FieldPage:
    """The arrangement that leaves room for the most floor, showing it."""
    least = min(wander for *_rest, wander in found)
    kept = [one for one in found if one[3] == least]
    best = kept[0][0]
    grids = [(grid, corner) for _page, grid, corner, _w in kept]
    while grids:
        deeper = [(crop.deeper(_STEP_IN), plan, caption) for crop, plan, caption in crops]
        if [c.size() for c, *_r in deeper] == [c.size() for c, *_r in crops]:
            break
        crops, still = deeper, []
        for grid, corner in grids:
            page = _arranged(crops, down, grid, corner, asked)
            if page is not None and page[3] <= least:
                still.append((grid, corner))
                if len(still) == 1:
                    best = page[0]
        grids = still
    return best


def _crops(crops: Sequence[Captioned], down: bool, area: Rect,
           ) -> list[tuple[Drawing, Rect]] | None:
    """The crops from the upper left, one under another where ``down``, else side by side while
    they fit; each captioned under."""
    x0, y0, x1, y1 = area
    x, top, foot = x0, y1, y1
    out: list[tuple[Drawing, Rect]] = []
    for crop, drawing, caption in crops:
        w, h = crop.size()
        if x > x0 and (down or x + w > x1 + _TOL):
            x, top = x0, foot - GAP_IN
        windows = crop.placed(drawing, x, top)
        # Under the lowest; of those side by side, under the widest.
        i = min(range(len(windows)), key=lambda k: (
            round(windows[k][1][1], 3), windows[k][1][0] - windows[k][1][2]))
        item, rect = windows[i]
        under = caption.size(rect[2] - rect[0])[1] + PAD_IN
        windows[i] = replace(item, caption=caption), (rect[0], rect[1] - under, *rect[2:])
        low = min(r[1] for _d, r in windows)
        if x + w > x1 + _TOL or low < y0 - _TOL:
            return None
        out += windows
        x, foot = x + w + GAP_IN, min(foot, low)
    return out


# --- the tables ----------------------------------------------------------------------------


class Asked(NamedTuple):
    """Tables, and about the paper they take."""

    blocks: Sequence[ScheduleBlock]
    area: float


def _area(blocks: Sequence[ScheduleBlock]) -> float:
    """Each at the width it asks for: square inches."""
    out = 0.0
    for block in blocks:
        wide = min(preferred_width(block), content_box(LEDGER)[2] - content_box(LEDGER)[0])
        laid = lay(block, wide, BODY.pt)
        out += wide * (head_height(laid) + sum(row.height for row in laid.rows))
    return out


def _tables(asked: Asked, taken: Sequence[Rect], area: Rect,
            ) -> tuple[tuple[Piece, ...], int] | None:
    """The tables placed, and 0 where they read down one room, 1 from one to the next, 2 from
    a room to one above it."""
    if not asked.blocks:
        return (), 0
    rooms = _rooms(taken, area)
    pairs = [pair for pair in permutations(rooms, 2) if not overlaps(*pair)]
    up = [first[3] < then[3] - 0.5 for first, then in pairs]
    for wander, choices in enumerate((
            [(room,) for room in rooms],
            [pair for pair, back in zip(pairs, up, strict=True) if not back],
            [pair for pair, back in zip(pairs, up, strict=True) if back])):
        for chosen in choices:
            if sum((r[2] - r[0]) * (r[3] - r[1]) for r in chosen) < _TIGHTEST * asked.area:
                continue
            pages = paginate(asked.blocks, LEDGER, [Area(*room) for room in chosen])
            if len(pages) == len(chosen) and _whole(pages):
                return tuple(piece for page in pages for piece in page), wander
    return None


def _whole(pages: Sequence[Sequence[Piece]]) -> bool:
    """Whether every table stands in one piece."""
    return all(piece.start == 0 and piece.stop == len(piece.laid.rows)
               for page in pages for piece in page)


def _rooms(taken: Sequence[Rect], area: Rect) -> list[Rect]:
    """The clear rectangles between the drawings that no other clear one holds."""
    x0, y0, x1, y1 = area
    grown = [_grown(rect) for rect in taken]
    lefts = sorted({x0, *(r[2] for r in grown)})
    rights = sorted({x1, *(r[0] for r in grown)})
    feet = sorted({y0, *(r[3] for r in grown)})
    tops = sorted({y1, *(r[1] for r in grown)})

    def clear() -> Iterator[Rect]:
        for left in lefts:
            for right in rights:
                for foot in feet:
                    for top in tops:
                        room = (left, foot, right, top)
                        if (right - left >= _LEAST_ROOM[0] and top - foot >= _LEAST_ROOM[1]
                                and left >= x0 and right <= x1 and foot >= y0 and top <= y1
                                and not any(overlaps(_shrunk(r), room) for r in grown)):
                            yield room

    found = sorted(clear(), key=lambda r: -(r[2] - r[0]) * (r[3] - r[1]))
    kept: list[Rect] = []
    for room in found:
        if not any(k[0] <= room[0] and k[1] <= room[1] and k[2] >= room[2] and k[3] >= room[3]
                   for k in kept):
            kept.append(room)
    return kept[:_ROOMS]


def _grown(rect: Rect) -> Rect:
    return rect[0] - GAP_IN, rect[1] - GAP_IN, rect[2] + GAP_IN, rect[3] + GAP_IN


def _shrunk(rect: Rect) -> Rect:
    return rect[0] + 0.01, rect[1] + 0.01, rect[2] - 0.01, rect[3] - 0.01
