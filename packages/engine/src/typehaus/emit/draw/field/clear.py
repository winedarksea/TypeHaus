"""Where a drawing stands on its field page, and the clear paper that leaves for notes."""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from typing import TYPE_CHECKING

from typehaus.emit.draw.field.drawing import Drawing
from typehaus.emit.draw.field.tiles import LANE_IN, OVERLAP_IN, Tile
from typehaus.emit.draw.paper import LEDGER
from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleBlock
from typehaus.emit.draw.schedules.paged_tables import BLOCK_GAP_IN, Area, Piece, paginate
from typehaus.emit.draw.schedules.tables import NOTE_IN, head_height, lay
from typehaus.emit.draw.sheet_geometry import NOTES_W_IN, PAD_IN, Rect, content_box, overlaps

if TYPE_CHECKING:
    from typehaus.emit.draw.field.pages import FieldPage

_WIDTHS_IN = (8.0, 6.2, 4.6, 3.4, 2.8)          #: rooms tried in each corner, after the full width
_DEPTHS_IN = (8.0, 6.5, 5.0, 4.0, 3.0, 2.4, 2.0, 1.7, 1.4, 1.1, 0.8)
_AIR_IN = 0.2                              #: between a room and the drawing


def clear_rooms(page: FieldPage, area: Rect) -> Iterator[Rect]:
    """The deepest clear room of each width in each corner of a page of drawings."""
    if page.pieces or page.keys or not (page.drawings or page.part):
        return
    x0, y0, x1, y1 = area
    if page.notes:
        x1 -= NOTES_W_IN + 2 * PAD_IN
    if page.part is not None:   # nothing past a match line
        one = page.part[1][page.part[2]]
        at = corner(one, bool(page.part[0].marks() and page.notes))
        lines = [at[i % 2] + one.core[i] - one.window[i % 2] for i in range(4)]
        cut = [abs(one.core[i] - one.window[i]) > OVERLAP_IN / 2.0 for i in range(4)]
        x0, y0 = (lines[i] + PAD_IN if cut[i] else v for i, v in enumerate((x0, y0)))
        x1, y1 = (lines[i] - PAD_IN if cut[i] else v for i, v in enumerate((x1, y1), start=2))
    for wide in (x1 - x0, *(w for w in _WIDTHS_IN if w < x1 - x0)):
        for right, top in ((True, True), (True, False), (False, True), (False, False)):
            for deep in (y1 - y0, *(d for d in _DEPTHS_IN if d < y1 - y0)):
                left = x1 - wide if right else x0
                foot = y1 - deep if top else y0
                room = (left, foot, left + wide, foot + deep)
                if _is_clear(page, room):
                    yield room
                    break


def in_room(blocks: Sequence[ScheduleBlock], room: Rect) -> tuple[Piece, ...]:
    """All of ``blocks`` in ``room``, or nothing. Notes alone go as narrow as a notes column."""
    if not all(isinstance(block, NoteBlock) for block in blocks):
        laid = paginate(blocks, LEDGER, (Area(*room),))
        return tuple(laid[0]) if len(laid) == 1 else ()
    x0, y0, x1, y = room
    out = []
    for block in blocks:
        found = lay(block, min(x1 - x0, NOTE_IN))
        foot = y - head_height(found) - sum(row.height for row in found.rows)
        out.append(Piece(0, len(found.rows), x0, y, foot, found, block))
        y = foot - BLOCK_GAP_IN
    return tuple(out) if out[-1].bottom >= y0 else ()


def _is_clear(page: FieldPage, room: Rect) -> bool:
    room = (room[0] - _AIR_IN, room[1] - _AIR_IN, room[2] + _AIR_IN, room[3] + _AIR_IN)
    shown = [(drawing, drawing.ink, under_cell(drawing, cell)) for drawing, cell in page.drawings]
    if page.part is not None:
        drawing, tiles, here = page.part
        shown = [(drawing, tiles[here].window,
                  corner(tiles[here], bool(drawing.marks() and page.notes)))]
    for drawing, cell in page.drawings:
        foot = under_cell(drawing, cell)[1]
        if drawing.caption is not None and overlaps(room, (
                cell[0], foot - PAD_IN - drawing.caption.size(cell[2] - cell[0])[1],
                cell[2], foot)):
            return False
    for drawing, window, at in shown:
        x, y = window[0] - at[0], window[1] - at[1]
        there = (max(room[0] + x, window[0]), max(room[1] + y, window[1]),
                 min(room[2] + x, window[2]), min(room[3] + y, window[3]))
        if there[0] < there[2] and there[1] < there[3] and not drawing.empty(there):
            return False
    return True


def under_cell(drawing: Drawing, cell: Rect) -> tuple[float, float]:
    """The lower left of a whole drawing at the top middle of its cell."""
    w, h = drawing.size
    return (cell[0] + cell[2] - w) / 2.0, cell[3] - h


def corner(one: Tile, notes: bool) -> tuple[float, float]:
    """The lower left of a tile's window on the page, middled in the room its match lines'
    lanes and a column of ``notes`` leave."""
    x0, y0, x1, y1 = content_box(LEDGER)
    if notes:
        x1 -= NOTES_W_IN + 2 * PAD_IN
    lanes = [LANE_IN if edge > OVERLAP_IN / 2.0 else 0.0 for edge in (
        one.core[0] - one.window[0], one.core[1] - one.window[1],
        one.window[2] - one.core[2], one.window[3] - one.core[3])]
    w, h = one.window[2] - one.window[0], one.window[3] - one.window[1]
    return (x0 + lanes[0] + x1 - lanes[2] - w) / 2.0, (y0 + lanes[1] + y1 - lanes[3] - h) / 2.0
