"""One sheet laid out on 11x17 pages (``plan_sheet``); ``draw`` draws them.

A drawing that fits is printed whole, two to a page at most; a bigger one is cut at match
lines. The notes keyed on a page's part stand beside it. Then the sheet's keys and tables.
"""

from __future__ import annotations

import logging
from collections.abc import Sequence
from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING

from typehaus.emit.draw.field.clear import clear_rooms, corner, in_room, under_cell
from typehaus.emit.draw.field.content import Content
from typehaus.emit.draw.field.drawing import Drawing
from typehaus.emit.draw.field.tiles import (
    RIGHT,
    TOP,
    Tile,
    beside,
    inside,
    tilings,
    trimmed,
    without_ends,
)
from typehaus.emit.draw.paper import LEDGER
from typehaus.emit.draw.print_report import on_view, report
from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleBlock
from typehaus.emit.draw.schedules.paged_tables import Area, Piece, paginate
from typehaus.emit.draw.sheet_furniture import NOTE_STEP_IN, note_paragraph
from typehaus.emit.draw.sheet_geometry import NOTES_W_IN, PAD_IN, Rect, content_box, overlaps
from typehaus.emit.draw.view_caption import Caption
from typehaus.emit.draw.view_notes import _flow, dedupe_notes, note_blocks
from typehaus.emit.draw.view_pack import pack

if TYPE_CHECKING:
    from typehaus.emit.draw.field.overview import Zone

_LOG = logging.getLogger(__name__)

PER_PAGE = 2             #: whole drawings to a page
_KEY_GAP_IN = 0.35
COLUMN_ROWS = 2         #: lines the notes column's heading takes


@dataclass(frozen=True)
class FieldPage:
    drawings: tuple[tuple[Drawing, Rect], ...] = ()       #: whole ones, each in its cell
    part: tuple[Drawing, tuple[Tile, ...], int] | None = None
    keys: tuple[tuple[Drawing, Rect], ...] = ()
    pieces: tuple[Piece, ...] = ()
    notes: tuple[str, ...] = ()                            #: the column's lines
    legend: tuple = ()                                     #: ``front.legend_columns``' columns
    named: Caption | None = None                           #: a whole drawing's, in the strip
    goes_on: bool = False                                  #: tables run on to the next page
    scaled: str = ""                                       #: the sheet's scale, where not kept
    heading: tuple[str, ...] = ()                          #: a packet front's name and its lines
    zones: tuple[Zone, ...] = ()                           #: an overview's, each another page
    back: int = 0                                          #: pages back to its overview
    key: tuple[Drawing, tuple[Rect, ...]] | None = None    #: a task page's parts of a drawing


@dataclass(frozen=True)
class FieldSheet:
    number: str
    title: str
    pages: tuple[FieldPage, ...]
    also: tuple[str, ...] = ()      #: continuation sheets these pages take in
    tables_on: str = ""
    # A task page's (``tasks``): the sheets it is off, the marks it covers, when, and for whom.
    parents: tuple[str, ...] = ()
    covers: str = ""
    phase: str = ""
    trades: frozenset[str] = frozenset()

    @property
    def table_pages(self) -> tuple[int, ...]:
        """The pages with its notes and tables, from 1."""
        return tuple(i for i, page in enumerate(self.pages, start=1)
                     if page.pieces or page.keys and not (page.drawings or page.part))

    def label(self, page: int) -> str:
        return f"{self.number} - {page + 1} of {len(self.pages)}"


@dataclass
class _Plan:
    content: Content
    pages: list[FieldPage] = field(default_factory=list)
    spilled: list[ScheduleBlock] = field(default_factory=list)

    @property
    def area(self) -> Rect:
        return content_box(LEDGER)

    def room(self, notes: bool) -> tuple[float, float]:
        x0, y0, x1, y1 = self.area
        return x1 - x0 - (NOTES_W_IN + 2 * PAD_IN if notes else 0.0), y1 - y0

    # ------------------------------------------------------------------- whole drawings
    def whole(self, drawings: Sequence[Drawing], titled: bool = True) -> bool:
        """One page of ``drawings``, if it holds them; not ``titled``, one alone and named in
        the strip."""
        notes = self._paragraphs(drawings)
        named = None if titled else drawings[0].caption
        bubbles = [item.caption.bubble for item in drawings if item.caption is not None]
        of = f"drawing {bubbles[0]}, " if len(bubbles) == 1 < len(self.content.drawings) else ""
        if not titled:
            drawings = [replace(drawings[0], caption=None)]
        room = self.room(bool(notes))
        cells = []
        for item in drawings:
            wide = max(item.size[0], min(5.0, room[0]))
            under = item.caption.size(wide)[1] + PAD_IN if item.caption else 0.0
            cells.append((wide, item.size[1] + under))
        x0, y0, _x1, y1 = self.area
        rects = pack(cells, (x0, y0, x0 + room[0], y1), None)
        if rects is None:
            return False
        self.pages.append(FieldPage(drawings=tuple(zip(drawings, rects, strict=True)),
                                    notes=self._column(notes, of), named=named))
        return True

    def _paragraphs(self, drawings: Sequence[Drawing]) -> list[list[str]]:
        """The keyed notes bubbled on ``drawings``, then their general ones."""
        keys = {key for item in drawings for key in item.marks()}
        out = self._keyed(keys)
        general = [(item.caption.bubble if item.caption else "", tuple(self._general(item)))
                   for item in drawings]
        if len(self.content.drawings) == 1:
            return out + [note_paragraph(line) for _b, lines in general for line in lines]
        found = note_blocks(dedupe_notes(general))
        if out and found:
            found[0] = ["", *found[0]]
        return out + found

    def _keyed(self, keys: set[str]) -> list[list[str]]:
        lines = [line for line in self.content.keyed if line.split()[0] in keys]
        return note_blocks([([], lines)]) if lines else []

    def _general(self, drawing: Drawing) -> list[str]:
        return [text for note in drawing.scene.notes
                if (text := str(note).strip()) and text not in self.content.keyed]

    def _column(self, paragraphs: list[list[str]], of: str = "") -> tuple[str, ...]:
        """The notes column; what it cannot hold goes with the tables."""
        if not paragraphs:
            return ()
        rows = int(self.room(True)[1] / NOTE_STEP_IN) - COLUMN_ROWS - 3
        lines, rest = _flow(paragraphs, rows)
        if rest:
            self.spilled.append(NoteBlock(f"Notes, {of}continued", tuple(
                " ".join(line.strip() for line in p if line) for p in rest), numbered=False))
            lines += ["", "More notes: the foot of the page says where."]
        return tuple(lines)

    # ------------------------------------------------------------------ drawings in parts
    def parts(self, drawing: Drawing) -> None:
        kept, scaled, apart = self._tiles(drawing), "", False
        if len(kept) > 1:
            smaller = self.content.smaller(drawing)
            if smaller is not None and len(tried := self._tiles(smaller)) < len(kept):
                kept, scaled = tried, drawing.frame.scale_label
                drawing = smaller
            elif drawing.marks():
                # Its few keyed notes on a page of their own, not a column off every page.
                for item in filter(None, (drawing, smaller)):
                    tried = self._tiles(item, keyed=False)
                    if len(tried) + 1 < len(kept):
                        kept, apart = tried, True
                        scaled = drawing.frame.scale_label if item is smaller else ""
                        drawing = item
                        break
        if len(kept) == 1 and kept[0].core == drawing.ink and (
                self.whole([drawing]) or self.whole([drawing], titled=False)):
            if scaled:
                self.pages[-1] = replace(self.pages[-1], scaled=scaled)
            return
        for i, one in enumerate(kept):
            keys = drawing.marks(one.window)
            self.pages.append(FieldPage(part=(drawing, tuple(kept), i), scaled=scaled,
                                        notes=() if apart else self._column(
                                            self._keyed(keys))))
        if apart:
            self.spilled.append(NoteBlock("Keyed notes", tuple(
                line for line in self.content.keyed if line.split()[0] in drawing.marks()),
                numbered=False))
        self._check(drawing, kept)
        general = [line for _cells, lines in dedupe_notes([("", tuple(self._general(drawing)))])
                   for line in lines]
        if general:
            many = len(self.content.drawings) > 1 and drawing.caption is not None
            self.spilled.append(NoteBlock(
                f"Notes, drawing {drawing.caption.bubble}" if many else "Notes",
                tuple(general), numbered=False))

    def _tiles(self, drawing: Drawing, keyed: bool = True) -> list[Tile]:
        """The pages it takes: the fewest that print every word, a plain grid if it is one of
        them. A page that says nothing the others do not is left out."""
        room = self.room(bool(keyed and self.content.keyed and drawing.marks()))
        best: tuple[tuple[int, int], list[Tile]] | None = None
        lettering = list(drawing.letters.values())
        choices = tilings(drawing.ink, room, lettering, drawing.within)
        ink, cut = trimmed(drawing.ink, drawing.subject)
        if any(cut) and len(choices[0]) > 1:
            choices += [without_ends(found, ink, cut)
                        for found in tilings(ink, room, lettering, drawing.within)]
        for found in choices:
            kept = list(found)
            for one in found:
                others = [other.window for other in kept if other is not one]
                if others and not drawing.says(one.window, one.core, others):
                    kept.remove(one)
            missed = drawing.missed([one.window for one in kept])
            if best is None or (missed, len(kept)) < best[0]:
                best = (missed, len(kept)), kept
        assert best is not None
        return best[1]

    def _check(self, drawing: Drawing, kept: Sequence[Tile]) -> None:
        torn = [i for i, (letters, _w) in drawing.letters.items()
                if inside(letters, drawing.ink)
                and not any(inside(letters, one.window) for one in kept)]
        for i in torn:
            node = drawing.scene.nodes[i]
            words = getattr(node, "content", None) or getattr(node, "text", "")
            with on_view(drawing.id):
                report(_LOG, "lost", str(words), "a match line cuts it on every page",
                       "%s: a match line cuts %r on every page", drawing.id, words)

    # -------------------------------------------------------------------- keys and tables
    def _keys_beside(self) -> bool:
        """The keys at the top right of a drawing's page, where they are all that is left."""
        keys = self.content.keys
        _x0, y0, x1, y1 = self.area
        left = x1 - max(key.size[0] for key in keys)
        foot = y1 - sum(key.size[1] + _KEY_GAP_IN for key in keys) + _KEY_GAP_IN
        room = (left - _KEY_GAP_IN, foot - _KEY_GAP_IN, x1, y1)
        at = next((i for i, page in enumerate(self.pages) if foot >= y0 and _free(page, room)),
                  None)
        if at is None:
            return False
        placed, top = [], y1
        for key in keys:
            placed.append((key, (left, top - key.size[1], left + key.size[0], top)))
            top -= key.size[1] + _KEY_GAP_IN
        self.pages[at] = replace(self.pages[at], keys=tuple(placed))
        return True

    def _share(self, blocks: Sequence[ScheduleBlock]) -> bool:
        """All of ``blocks`` in the clear paper round one page's drawing, if any page has it."""
        for i, page in enumerate(self.pages):
            for room in clear_rooms(page, self.area):
                if pieces := in_room(blocks, room):
                    self.pages[i] = replace(page, pieces=pieces)
                    return True
        return False

    def tables(self) -> None:
        blocks = [*self.content.blocks, *self.spilled]
        if self.content.keys and not blocks and self._keys_beside():
            return
        if blocks and not self.content.keys and self._share(blocks):
            return
        x0, y0, x1, y1 = self.area
        placed, top, right = [], y1, x1
        keys = self.content.keys
        if keys:
            column = max(key.size[0] for key in keys)
            for key in keys:
                w, h = key.size
                if placed and top - h < y0:   # a second column of keys
                    right, top = min(r[0] for _k, r in placed) - _KEY_GAP_IN, y1
                placed.append((key, (right - column, top - h, right - column + w, top)))
                top -= h + _KEY_GAP_IN
        beside = ()
        if placed:
            taken = tuple((r[0] - _KEY_GAP_IN, r[1] - _KEY_GAP_IN, x1 + 1.0, r[3] + 1.0)
                          for _k, r in placed)
            beside = (Area(x0, y0, x1, y1, taken),)
        pages = paginate(blocks, LEDGER, beside) if blocks or placed else []
        for i, pieces in enumerate(pages):
            if pieces or (i == 0 and placed):
                self.pages.append(FieldPage(pieces=tuple(pieces), keys=tuple(placed if i == 0
                                                                             else ()),
                                            goes_on=i < len(pages) - 1))


def _free(page: FieldPage, room: Rect) -> bool:
    """Whether the page draws nothing in ``room``, at its top right corner."""
    if page.notes or page.pieces:
        return False
    if page.part is None:
        return bool(page.drawings) and all(
            _clear(drawing, drawing.ink, under_cell(drawing, rect), room)
            and not (drawing.caption is not None and room[1] < under_cell(drawing, rect)[1]
                     and overlaps(rect, room))
            for drawing, rect in page.drawings)
    drawing, tiles, here = page.part
    one = tiles[here]
    if beside(one, tiles, TOP) or beside(one, tiles, RIGHT):
        return False
    return _clear(drawing, one.window, corner(one, False), room)


def _clear(drawing: Drawing, window: Rect, at: tuple[float, float], room: Rect) -> bool:
    x, y = window[0] - at[0], window[1] - at[1]
    return drawing.empty((room[0] + x, room[1] + y, room[2] + x, room[3] + y))


def plan_sheet(number: str, title: str, content: Content,
               also: Sequence[str] = ()) -> FieldSheet:
    """``content`` laid out on 11x17 pages, under ``set_title_strip``."""
    plan = _Plan(content)
    waiting: list[Drawing] = []

    def flush() -> None:
        while waiting:
            for count in range(min(PER_PAGE, len(waiting)), 0, -1):
                if plan.whole(waiting[:count]):
                    del waiting[:count]
                    break
            else:
                plan.parts(waiting.pop(0))

    for drawing in content.drawings:
        if not plan.room(True)[1] >= drawing.size[1] or drawing.size[0] > plan.room(True)[0]:
            refit = content.refit(drawing, (plan.room(True)[0], plan.room(True)[1] - 0.9))
            drawing = refit or drawing
        waiting.append(drawing)
    flush()
    plan.tables()
    return FieldSheet(number, title, tuple(plan.pages), tuple(also), content.tables_on)
