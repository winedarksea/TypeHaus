"""The one paginator: tables and note blocks flowed into columns, then onto further sheets.

Lettering is fixed and rows are whole, so the PAGE count is what gives: columns fill top to
bottom, left to right, each as wide as its table asks for on a shared grid; short blocks under
a wide table divide its width; a flow that fits its sheet is levelled across it. Nothing enters
``keep_out``. ``page_count`` is the same flow undrawn, which is how ``build_sheet_index``
numbers the continuation sheets (``S-602.1``, …) before any page is written.
"""

from __future__ import annotations

import logging
from collections.abc import Sequence
from dataclasses import dataclass, replace

from typehaus.emit.draw.print_report import report
from typehaus.emit.draw.schedule_block import DrawnBlock, NoteBlock, ScheduleBlock
from typehaus.emit.draw.schedules.table_facts import informative
from typehaus.emit.draw.schedules.tables import (
    Laid,
    broken,
    draw_rows,
    head_height,
    lay,
    least_width,
    preferred_width,
    reach,
)
from typehaus.emit.draw.sheet_geometry import (
    BAR_LANE_IN,
    PAD_IN,
    Rect,
    content_box,
    keep_out,
    table_box,
)
from typehaus.emit.draw.sheet_style import BODY, BODY_FLOOR, INK, OBJECT_PEN, text_kw

_LOG = logging.getLogger(__name__)

COLUMN_GAP_IN = 0.35
BLOCK_GAP_IN = 0.30
_CLOSE_GAP_IN = 0.22       #: between tables where only that saves a sheet
BOX_AIR_IN = 0.12          #: inside the border of a ``boxed`` table
CONTINUES_LANE_IN = 0.25   #: at a page's foot, for "Continues on S-602.1"
_SPANS = (1 / 5, 1 / 4, 1 / 3, 1 / 2, 2 / 3, 3 / 4, 1.0)
#: Share of the width it asks for that a block accepts; a tighter one, which only wraps more,
#: where it saves a sheet.
_SQUEEZES = (0.92, 0.86, 0.8, 0.74, 0.7, 0.68)
_WHOLE = 0.25              #: a block shorter than this much of the page is not split
_MAX_ROW_IN = 4.0          #: a taller row may break between its lines
_MIN_ROWS = 4              #: fewest rows a split leaves on either side
_TAIL_ROWS = 3             #: fewest rows of a table that go on without the rest
_LEVEL_STEP_IN = 0.4
_MIN_BAND_IN = 1.5         #: least depth worth a second band under a page's columns


@dataclass(frozen=True)
class Area:
    """Paper a flow may use, and the rectangles in it that it may not."""

    x0: float
    y0: float
    x1: float
    y1: float
    avoid: tuple[Rect, ...] = ()

    def span(self, x0: float, x1: float, top: float) -> tuple[float, float]:
        """``(top, floor)`` of a column between ``x0`` and ``x1`` that starts at ``top``."""
        floor = self.y0
        for rect in self.avoid:
            if x0 < rect[2] and rect[0] < x1:
                if rect[1] < top <= rect[3]:
                    top = rect[1]
                elif rect[3] < top:
                    floor = max(floor, rect[3])
        return top, floor


@dataclass(frozen=True)
class Piece:
    """Rows ``start:stop`` of one block, with their head, at a place on the sheet."""

    start: int
    stop: int
    x: float
    top: float
    bottom: float
    laid: Laid
    block: ScheduleBlock | None = None


@dataclass(frozen=True)
class _At:
    """Where a flow has got to: the block, its next row, and the width it was begun at."""

    block: int = 0
    row: int = 0
    width: float = 0.0


def table_area(size: tuple[float, float]) -> Area:
    x0, y0, x1, y1 = table_box(size)
    stamp = keep_out(size)
    return Area(x0, y0 + CONTINUES_LANE_IN, x1, y1, (stamp,) if stamp else ())


class _Flow:
    def __init__(self, blocks: Sequence[ScheduleBlock], full_width: float,
                 squeeze: float = _SQUEEZES[0], laid: dict | None = None,
                 gap: float = BLOCK_GAP_IN) -> None:
        self.blocks, self.gap = blocks, gap
        self._laid: dict[tuple[int, float], Laid] = {} if laid is None else laid
        self._pt = [BODY.pt if preferred_width(b) <= full_width else BODY_FLOOR.pt
                    for b in blocks]
        self.needs = [max(preferred_width(b, pt) * squeeze, least_width(b, pt)) + 2 * _air(b)
                      for b, pt in zip(blocks, self._pt, strict=True)]

    def laid(self, block: int, width: float) -> Laid:
        key = (id(self.blocks[block]), round(width, 4))
        if key not in self._laid:
            inner = width - 2 * _air(self.blocks[block])
            self._laid[key] = broken(lay(self.blocks[block], inner, self._pt[block]),
                                     _MAX_ROW_IN)
        return self._laid[key]

    def height(self, at: _At, width: float) -> float:
        laid = self.laid(at.block, width)
        return (head_height(laid) + sum(row.height for row in laid.rows[at.row:])
                + 2 * _air(self.blocks[at.block]))

    def _column(self, at: _At, total: float, left: float) -> float | None:
        """The grid width for the block at ``at`` in an area ``total`` wide with ``left`` to go."""
        if at.row:
            return at.width if at.width <= left + 1e-6 else None
        want = self.needs[at.block]
        for part in _SPANS:
            width = total * part - COLUMN_GAP_IN * (1.0 - part)
            if width >= want:
                return width if width <= left + 1e-6 else left if left >= want else None
        return left if left >= total - 1e-6 else None

    def fill(self, at: _At, end: int, area: Area, whole_in: float) -> tuple[list[Piece], _At]:
        """One pass over ``area``; blocks shorter than ``whole_in`` are not split."""
        pieces: list[Piece] = []
        x, total = area.x0, area.x1 - area.x0
        while at.block < end and x < area.x1 - 1.0:
            width = self._column(at, total, area.x1 - x)
            if width is None:
                break
            # A column that only just reaches the kept-clear space stops short of it.
            for rect in area.avoid:
                room = rect[0] - x
                if (x < rect[0] < x + width and not at.row
                        and room >= self.needs[at.block]
                        and self.height(at, width) > area.y1 - rect[3] > 0.0):
                    width = room
            got, at = self._strip(at, end, x, width, area, whole_in)
            pieces += got
            x += width + COLUMN_GAP_IN
        if pieces and at.block < end and not at.row:  # the next may be wider than what is left
            y = min(piece.bottom for piece in pieces) - self.gap
            if y - area.y0 >= _MIN_BAND_IN:
                got, at = self.fill(at, end, replace(area, y1=y), whole_in)
                pieces += got
        return pieces, at

    def _strip(self, at: _At, end: int, x: float, width: float, area: Area,
               whole_in: float) -> tuple[list[Piece], _At]:
        pieces: list[Piece] = []
        y = area.y1
        while at.block < end:
            top, floor = area.span(x, x + width, y)
            if at.row and abs(at.width - width) > 1e-6:
                break
            if not at.row and self.needs[at.block] > width:
                break
            stop = self._narrow_run(at, end, width)
            if stop > at.block:
                inner = replace(area, x0=x, x1=x + width, y1=y)
                got, at = self.level(at, stop, inner)
                pieces += got
                if at.block < stop or not got:
                    break
                y = min(piece.bottom for piece in got) - self.gap
                continue
            piece, after = self._take(at, x, width, top, floor, whole_in)
            if piece is None:
                break
            pieces.append(piece)
            at = after
            if at.row:
                break
            y = piece.bottom - self.gap
        return pieces, at

    def _narrow_run(self, at: _At, end: int, width: float) -> int:
        """The end of the run of blocks from ``at`` that fit two or more abreast in ``width``."""
        stop = at.block
        half = (width - COLUMN_GAP_IN) / 2.0
        while not at.row and stop < end and self.needs[stop] <= half:
            stop += 1
        many = stop - at.block > 1 or (
            stop > at.block and isinstance(self.blocks[at.block], NoteBlock)
            and self.height(at, half) > 4.0)
        return stop if many else at.block

    def _take(self, at: _At, x: float, width: float, top: float, floor: float,
              whole_in: float, force: bool = False) -> tuple[Piece | None, _At]:
        laid = self.laid(at.block, width)
        block = self.blocks[at.block]
        rows, head = laid.rows, head_height(laid) + 2 * _air(block)
        y, stop = top - head, at.row
        while stop < len(rows) and y - rows[stop].height >= floor - 1e-6:
            y -= rows[stop].height
            stop += 1
        if stop < len(rows):
            if not force and not at.row and (_air(block) or self.height(at, width) <= whole_in):
                return None, at
            stop = min(stop, max(at.row + 1, _tail(laid)))
            while stop > at.row + 1 and rows[stop - 1].keep:
                stop -= 1
            least = 1 if rows[at.row].strokes else _MIN_ROWS  # a row of drawings stands alone
            if stop - at.row < min(least, len(rows) - at.row) and not force:
                return None, at
            stop = max(stop, at.row + 1)
        bottom = top - head - sum(row.height for row in rows[at.row:stop])
        piece = Piece(at.row, stop, x, top, bottom, laid, block)
        after = _At(at.block, stop, width) if stop < len(rows) else _At(at.block + 1)
        return piece, after

    def level(self, at: _At, end: int, area: Area) -> tuple[list[Piece], _At]:
        """``fill``, and when everything fits, in the shallowest area that still holds it."""
        depth = area.y1 - area.y0
        pieces, after = self.fill(at, end, area, _WHOLE * depth)
        if after.block < end or not pieces:
            return pieces, after
        found = self._shallowest(at, end, area, depth) or (pieces, after)
        if _narrow(found[0], area):   # one long table: two columns of it read better than one
            found = self._shallowest(at, end, area, _WHOLE * depth) or found
        return found

    def _shallowest(self, at: _At, end: int, area: Area,
                    whole_in: float) -> tuple[list[Piece], _At] | None:
        tried = _LEVEL_STEP_IN * 2
        while tried < area.y1 - area.y0:
            got, done = self.fill(at, end, replace(area, y0=area.y1 - tried), whole_in)
            if done.block >= end:
                return got, done
            tried += _LEVEL_STEP_IN
        return None

    def force(self, at: _At, area: Area) -> tuple[list[Piece], _At]:
        """A page nothing would start on takes the next block's rows whatever its width."""
        width = at.width if at.row else area.x1 - area.x0
        top, floor = area.span(area.x0, area.x0 + width, area.y1)
        piece, after = self._take(at, area.x0, width, top, floor, 0.0, force=True)
        return [piece] if piece else [], after


def paginate(blocks: Sequence[ScheduleBlock], size: tuple[float, float],
             beside: Sequence[Area | None] = (), *, level: bool = True,
             own: Sequence[Sequence[ScheduleBlock]] = ()) -> list[list[Piece]]:
    """Every page's pieces; ``beside`` is what each of the first pages has left round a drawing,
    ``None`` for no room. Such a page comes back even when it is empty. ``own`` is what each
    page after the first prints besides the flow; an ``own_sheet`` table of ``blocks`` is the
    first page's. ``level=False`` stacks
    whole tables down each column rather than spreading them across the page; ``True`` does the
    same where only that saves a sheet, after that the gaps between tables close up, and last
    the drawings take their ``tight`` width."""
    best = _fewest(blocks, size, beside, level, own)
    if len(best) > max(1, len(beside)):
        tight = [replace(block, measure=block.tight) if isinstance(block, DrawnBlock)
                 and block.tight else block for block in blocks]
        if tight != list(blocks):
            tighter = _fewest(tight, size, beside, level, own)
            best = tighter if len(tighter) < len(best) else best
    return best


def _fewest(blocks: Sequence[ScheduleBlock], size: tuple[float, float],
            beside: Sequence[Area | None], level: bool,
            own: Sequence[Sequence[ScheduleBlock]]) -> list[list[Piece]]:
    blocks = [informative(block) for block in blocks if _content(block)]
    mine = [block for block in blocks if beside and getattr(block, "own_sheet", False)]
    home = blocks.index(mine[0]) if mine else 0
    flow = _Pages([block for block in blocks if block not in mine], size, beside, home,
                  [mine, *([informative(b) for b in some if _content(b)] for some in own)])
    best = flow.pages(_SQUEEZES[0], level)
    tries = [(squeeze, level) for squeeze in _SQUEEZES[1:]]
    if level:
        tries += [(squeeze, False) for squeeze in _SQUEEZES]
    for gap, (squeeze, spread) in [*((BLOCK_GAP_IN, t) for t in tries),
                                   *((_CLOSE_GAP_IN, t) for t in [(_SQUEEZES[0], level), *tries])]:
        if len(best) <= max(1, len(beside)):
            break
        flow.gap = gap
        tighter = flow.pages(squeeze, spread)
        if len(tighter) < len(best):
            best = tighter
    return best


class _Pages:
    """One flow over a sheet and its companions, with the tables that belong to one page."""

    def __init__(self, blocks: list[ScheduleBlock], size: tuple[float, float],
                 beside: Sequence[Area | None], home: int,
                 own: list[list[ScheduleBlock]]) -> None:
        self.blocks, self.beside, self.home, self.own = blocks, beside, home, own
        self.full = table_area(size)
        self.gap = BLOCK_GAP_IN
        self._laid: dict = {}

    def pages(self, squeeze: float, level: bool) -> list[list[Piece]]:
        blocks, at, due = self.blocks, _At(), []
        pages: list[list[Piece]] = []
        while at.block < len(blocks) or due or len(pages) < max(
                len(self.beside), sum(map(bool, self.own))):
            page = len(pages)
            area = self.beside[page] if page < len(self.beside) else self.full
            due += self.own[page] if page < len(self.own) else []
            if area is None:
                pages.append([])
                continue
            pieces, at, blocks = self._page(blocks, at, due, area, squeeze, level,
                                            self.home if page == 0 else 0)
            due = []
            pages.append(pieces)
        return pages

    def _page(self, blocks: list[ScheduleBlock], at: _At, due: list[ScheduleBlock], area: Area,
              squeeze: float, level: bool, home: int):
        """``due`` goes where the page holds it whole and the flow gets furthest, near ``home``;
        never inside a table a page has cut."""
        first, best = at.block + bool(at.row), None
        places = range(len(blocks) - first + 1) if due else (0,)
        for place in sorted(places, key=lambda n: abs(n - home)):
            here = first + place
            order = [*blocks[:here], *due, *blocks[here:]]
            flow = _Flow(order, self.full.x1 - self.full.x0, squeeze, self._laid,
                         self.gap)
            if at.block >= len(order):
                return [], at, order
            pieces, after = (flow.level(at, len(order), area) if level else
                             flow.fill(at, len(order), area, area.y1 - area.y0))
            if not pieces and area is self.full:
                pieces, after = flow.force(at, area)
            whole = after.block >= here + len(due)
            rank = (whole, after.block, after.row)
            if best is None or rank > best[0]:
                best = (rank, pieces, after, order)
            if whole and after.block >= len(order):
                break
        assert best is not None
        return best[1:]


def _narrow(pieces: Sequence[Piece], area: Area) -> bool:
    """A column down less than half of ``area``, and over half its depth."""
    return (max(p.x + p.laid.width for p in pieces) - area.x0 < (area.x1 - area.x0) / 2.0
            and area.y1 - min(p.bottom for p in pieces) > (area.y1 - area.y0) / 2.0)


def _tail(laid: Laid) -> int:
    """The last row a split may fall on: enough of a table goes on to be worth its heading, and
    never its notes alone."""
    if laid.head is None or any(row.strokes for row in laid.rows):
        return len(laid.rows) - 2
    ruled = [i for i, row in enumerate(laid.rows) if row.rule_pt]
    return ruled[-_TAIL_ROWS] if len(ruled) >= _TAIL_ROWS else 0


def _air(block: ScheduleBlock | None) -> float:
    return BOX_AIR_IN if getattr(block, "boxed", False) else 0.0


def _content(block: ScheduleBlock) -> tuple:
    return block.notes if isinstance(block, NoteBlock) else (*block.rows, *block.notes)


def continuation_number(number: str, page: int) -> str:
    """``S-602`` for the first page, then ``S-602.1``, ``S-602.2`` …"""
    return number if page == 0 else f"{number}.{page}"


def page_count(blocks: Sequence[ScheduleBlock], size: tuple[float, float], *,
               level: bool = True) -> int:
    return max(1, len(paginate(blocks, size, level=level)))


def draw_pieces(fig, pieces: Sequence[Piece]) -> None:
    from matplotlib.patches import Rectangle

    w, h = fig.get_size_inches()
    _x0, foot, edge, _y1 = content_box((w, h))
    for piece in pieces:
        air = _air(piece.block)
        if air and piece.stop < len(piece.laid.rows):
            report(_LOG, "note", " ".join(piece.laid.title), "too long for one page: cut in parts",
                   "%s is too long for one page", " ".join(piece.laid.title))
        right = piece.x + air + reach(piece.laid, piece.start, piece.stop)
        if right > edge + PAD_IN or piece.bottom < foot - PAD_IN:
            title = " ".join(piece.laid.title) or "a table"
            report(_LOG, "overlap", title, "runs past its part of the sheet",
                   "%s runs past its part of the sheet", title,
                   crop=(piece.x, piece.bottom, right, piece.top))
        draw_rows(fig, piece.laid, piece.start, piece.stop, piece.x + air, piece.top - air)
        if air:
            fig.add_artist(Rectangle(
                (piece.x / w, piece.bottom / h), (piece.laid.width + 2 * air) / w,
                (piece.top - piece.bottom) / h, fill=False, edgecolor=INK,
                linewidth=OBJECT_PEN))


def draw_continues(fig, size: tuple[float, float], number: str) -> None:
    x0, y0, _x1, _y1 = table_box(size)
    fig.text(x0 / size[0], (y0 + 0.04) / size[1], f"Schedule continues on {number}",
             va="baseline", **text_kw(BODY))


def continues_text(number: str) -> str:
    return f"Schedules continue on {number}"


def draw_plan_continues(fig, size: tuple[float, float], number: str) -> None:
    """The same pointer on a plan, in its scale-bar lane and clear of the stamp."""
    _x0, y0, x1, _y1 = content_box(size)
    stamp = keep_out(size)
    right = stamp[0] - 0.1 if stamp and stamp[1] < y0 + BAR_LANE_IN else x1
    fig.text(right / size[0], (y0 + 0.08) / size[1], continues_text(number),
             ha="right", va="baseline", **text_kw(BODY))


def write_tables(pdf, model, number: str, name: str, blocks: Sequence[ScheduleBlock],
                 page: int = 0, *, level: bool = True) -> None:
    """Page ``page`` of a table sheet; ``number`` is that page's own (``S-602.1``)."""
    from typehaus.emit.draw.paper import paper_for
    from typehaus.emit.draw.sheet_frame import current_paper
    from typehaus.emit.draw.table_page import schedule_sheet

    base = number if page == 0 else number.rsplit(".", 1)[0]
    size = paper_for(current_paper())
    pages = paginate(blocks, size, level=level)
    here = pages[page] if page < len(pages) else []
    drawn = {block.scale_label for block in blocks if isinstance(block, DrawnBlock)}
    to_scale = len(drawn) == 1 and any(row.strokes for piece in here for row in piece.laid.rows)
    scale = {"scale_label": drawn.pop()} if to_scale else {}
    with schedule_sheet(pdf, model, number, name, **scale) as fig:
        draw_pieces(fig, here)
        if page < len(pages) - 1:
            draw_continues(fig, size, continuation_number(base, page + 1))
