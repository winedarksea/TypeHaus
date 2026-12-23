"""One sheet on 11x17 pages: laid out first (``plan_sheet``), drawn once every page is numbered.

A drawing that fits is printed whole, two to a page at most; a bigger one is cut at match
lines. The notes keyed on a page's part stand beside it. Then the sheet's keys and tables.
"""

from __future__ import annotations

import logging
from collections.abc import Sequence
from dataclasses import dataclass, field, replace

from typehaus.emit.draw.field.content import Content
from typehaus.emit.draw.field.drawing import Drawing
from typehaus.emit.draw.field.strip import Strip, draw_match_lines, draw_strip
from typehaus.emit.draw.field.tiles import LANE_IN, OVERLAP_IN, Tile, inside, tile
from typehaus.emit.draw.paper import LEDGER, NTS_LABEL
from typehaus.emit.draw.pdf_navigation import add_link, add_place
from typehaus.emit.draw.print_report import on_sheet, on_view, report, report_scene
from typehaus.emit.draw.save_sheet import save_sheet
from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleBlock, ScheduleTable
from typehaus.emit.draw.schedules.paged_tables import Area, Piece, draw_pieces, paginate
from typehaus.emit.draw.schedules.tables import head_height
from typehaus.emit.draw.sheet_furniture import NOTE_STEP_IN, note_paragraph, paper_axes
from typehaus.emit.draw.sheet_geometry import NOTES_W_IN, PAD_IN, Rect, content_box, overlaps
from typehaus.emit.draw.sheet_style import BODY, HEADING, text_kw
from typehaus.emit.draw.view_caption import Caption, draw_caption
from typehaus.emit.draw.view_notes import _flow, dedupe_notes, note_blocks
from typehaus.emit.draw.view_pack import pack
from typehaus.emit.draw.view_sheet import draw_cell, sheet_scale

_LOG = logging.getLogger(__name__)

PER_PAGE = 2             #: whole drawings to a page
_KEY_GAP_IN = 0.35
_COLUMN_ROWS = 2         #: lines the notes column's heading takes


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


@dataclass(frozen=True)
class FieldSheet:
    number: str
    title: str
    pages: tuple[FieldPage, ...]
    also: tuple[str, ...] = ()      #: continuation sheets these pages take in
    tables_on: str = ""

    @property
    def tables_from(self) -> int | None:
        """The first page of tables, from 1."""
        return next((i for i, page in enumerate(self.pages, start=1)
                     if page.pieces or page.keys and not (page.drawings or page.part)), None)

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
                                    notes=self._column(notes), named=named))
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

    def _column(self, paragraphs: list[list[str]]) -> tuple[str, ...]:
        """The notes column; what it cannot hold goes with the tables."""
        if not paragraphs:
            return ()
        rows = int(self.room(True)[1] / NOTE_STEP_IN) - _COLUMN_ROWS - 3
        lines, rest = _flow(paragraphs, rows)
        if rest:
            self.spilled.append(NoteBlock("Notes, continued", tuple(
                " ".join(line.strip() for line in p if line) for p in rest), numbered=False))
            lines += ["", "More notes with the tables of this sheet."]
        return tuple(lines)

    # ------------------------------------------------------------------ drawings in parts
    def parts(self, drawing: Drawing) -> None:
        kept, scaled = self._tiles(drawing), ""
        if len(kept) > 1:
            smaller = self.content.smaller(drawing)
            if smaller is not None and len(tried := self._tiles(smaller)) < len(kept):
                kept, scaled = tried, drawing.frame.scale_label
                drawing = smaller
        if len(kept) == 1 and (self.whole([drawing]) or self.whole([drawing], titled=False)):
            if scaled:
                self.pages[-1] = replace(self.pages[-1], scaled=scaled)
            return
        for i, one in enumerate(kept):
            keys = drawing.marks(one.window)
            self.pages.append(FieldPage(part=(drawing, tuple(kept), i), scaled=scaled,
                                        notes=self._column(self._keyed(keys))))
        self._check(drawing, kept)
        general = [line for _cells, lines in dedupe_notes([("", tuple(self._general(drawing)))])
                   for line in lines]
        if general:
            many = len(self.content.drawings) > 1 and drawing.caption is not None
            self.spilled.append(NoteBlock(
                f"Notes, drawing {drawing.caption.bubble}" if many else "Notes",
                tuple(general), numbered=False))

    def _tiles(self, drawing: Drawing) -> list[Tile]:
        room = self.room(bool(self.content.keyed and drawing.marks()))
        found = tile(drawing.ink, room, list(drawing.letters.values()))
        kept = [one for one in found if not drawing.empty(one.core)]
        for one in list(kept):   # a stub past a match line is already on the page before it
            others = [other.window for other in kept if other is not one]
            if others and drawing.empty(one.core, others):
                kept.remove(one)
        return kept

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

    def tables(self) -> None:
        blocks = [*self.content.blocks, *self.spilled]
        if self.content.keys and not blocks and self._keys_beside():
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
            _clear(drawing, drawing.ink, _under(drawing, rect), room)
            and not (drawing.caption is not None and room[1] < _under(drawing, rect)[1]
                     and overlaps(rect, room))
            for drawing, rect in page.drawings)
    drawing, tiles, here = page.part
    one = tiles[here]
    if one.row or any(t.row == 0 and t.column > one.column for t in tiles):
        return False
    return _clear(drawing, one.window, _corner(one, False), room)


def _under(drawing: Drawing, cell: Rect) -> tuple[float, float]:
    """The lower left of a whole drawing at the top middle of its cell."""
    w, h = drawing.size
    return (cell[0] + cell[2] - w) / 2.0, cell[3] - h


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


# ------------------------------------------------------------------------------- drawing
def draw_page(pdf, model, sheet: FieldSheet, index: int, cover: str = "") -> None:
    """Page ``index`` of ``sheet`` onto ``pdf``."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    page, label = sheet.pages[index], sheet.label(index)
    fig = plt.figure(figsize=LEDGER)
    strip = {"key": None, "scale_label": "", "bar_scale": None, "north": False}
    under: list[str] = []
    for drawing in ([d for d, _rect in page.drawings]
                    or ([page.part[0]] if page.part and page.part[2] == 0 else [])):
        with on_sheet(label, drawing.id):
            report_scene(_LOG, label, drawing.scene, drawing.frame, placed=False)
    for drawing, rect in page.drawings:
        at = _under(drawing, rect)
        _place(fig, drawing, drawing.ink, at, label)
        if drawing.caption is not None:
            draw_caption(fig, drawing.caption, rect[0], at[1] - PAD_IN, rect[2] - rect[0],
                         LEDGER, label)
            add_place(label, drawing.caption.bubble, rect, sheet.number)
        strip["north"] = strip["north"] or drawing.north
    if page.drawings:
        captions = [d.caption for d, _r in page.drawings if d.caption is not None]
        if page.named is not None:
            captions = [page.named]
            under += _names(page.named, sheet.title)
            add_place(label, page.named.bubble, content_box(LEDGER), sheet.number)
        scales = {d.frame.scale for d, _r in page.drawings}
        strip["scale_label"] = sheet_scale(captions) if captions else NTS_LABEL
        strip["bar_scale"] = scales.pop() if len(scales) == 1 else None
    if page.part is not None:
        drawing, tiles, here = page.part
        first = index - here
        _part(fig, page, drawing, tiles, here, label, lambda i: (
            f"{sheet.number}, PAGE {first + i + 1} OF {len(sheet.pages)}",
            sheet.label(first + i)))
        numbers = tuple(first + i + 1 for i in range(len(tiles)))
        strip.update(key=(drawing, tiles, numbers, here) if len(tiles) > 1 else None,
                     scale_label=drawing.frame.scale_label, bar_scale=drawing.frame.scale,
                     north=drawing.north)
        if drawing.caption is not None:
            under += _names(drawing.caption, sheet.title)
            add_place(label, drawing.caption.bubble, content_box(LEDGER), sheet.number)
    for drawing, rect in page.keys:
        _place(fig, drawing, drawing.ink, (rect[0], rect[1]), label)
    if page.legend:
        from typehaus.emit.draw.field.front import draw_legend

        draw_legend(fig, model, page.legend)
    _tables(fig, page.pieces, label)
    if page.notes:
        _notes(fig, page.notes)
    if page.goes_on:
        under.append(f"Continues on page {index + 2}")
    where = sheet.tables_from
    keyed = next((i for i, p in enumerate(sheet.pages) if p.keys), index)
    if where is None and keyed != index:
        under.append(f"Keys: page {keyed + 1}")
    if where is not None and not (page.pieces or page.keys):
        last = len(sheet.pages)
        under.append("Keys, notes and tables: page" + (
            f"s {where} to {last}" if last > where else f" {where}"))
    if sheet.tables_on:
        under.append(f"Schedules: {sheet.tables_on}")
    draw_strip(fig, model, Strip(
        project=str(getattr(model.plan.project, "name", "") or ""), label=label,
        number=sheet.number, also=f"with {', '.join(sheet.also)}" if sheet.also else "",
        at=f"PAGE {index + 1} OF {len(sheet.pages)}", title=sheet.title, under=tuple(under),
        scale_note=f"Sheet {sheet.number} is at {page.scaled}" if page.scaled else "",
        **strip), LEDGER, cover)   # type: ignore[arg-type]
    save_sheet(pdf, fig, label)


def _names(caption: Caption, title: str) -> list[str]:
    """What the strip says of a drawing with no caption under it."""
    named = [f"Drawing {caption.bubble}: {caption.title}"] if (
        caption.title.lower() != title.lower()) else []
    return named + ([f"Called from {caption.called_from}"] if caption.called_from else [])


def _corner(one: Tile, notes: bool) -> tuple[float, float]:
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


def _part(fig, page: FieldPage, drawing: Drawing, tiles, here: int, label: str, name) -> None:
    """One tile and its match lines."""
    one = tiles[here]
    at = _corner(one, bool(drawing.marks() and page.notes))
    _place(fig, drawing, one.window, at, label,
           [t.window for i, t in enumerate(tiles) if i != here])
    ax = paper_axes(fig, LEDGER)
    draw_match_lines(ax, one, tiles, at, label, name)
    ax.set_xlim(0.0, LEDGER[0])
    ax.set_ylim(0.0, LEDGER[1])


def _place(fig, drawing: Drawing, window: Rect, at: tuple[float, float], label: str,
           others: Sequence[Rect] = ()) -> None:
    """``window`` of ``drawing``'s plane with its lower left corner at ``at``."""
    from matplotlib.text import Annotation

    w, h = window[2] - window[0], window[3] - window[1]
    center = ((window[0] + window[2]) / 2.0 / drawing.per,
              (window[1] + window[3]) / 2.0 / drawing.per)
    draw_cell(fig, drawing.part(window, others), drawing.frame.model_copy(
        update={"center": center}), (*at, w, h), LEDGER, label)
    ax = fig.axes[-1]
    for text in ax.texts:   # an arrow with one end past the edge still shows the other
        if isinstance(text, Annotation) and text.arrow_patch is not None:
            text.set_annotation_clip(False)
            text.arrow_patch.set_clip_path(ax.patch)


def _tables(fig, pieces: Sequence[Piece], label: str) -> None:
    """The tables; a row of the sheet index opens its sheet."""
    from typehaus.emit.draw.field.front import INDEX_TITLE

    draw_pieces(fig, pieces)
    for piece in pieces:
        if not isinstance(piece.block, ScheduleTable) or piece.block.title != INDEX_TITLE:
            continue
        y = piece.top - head_height(piece.laid)
        for row, laid in list(zip(piece.block.rows, piece.laid.rows,
                                  strict=False))[piece.start:piece.stop]:
            add_link(label, (piece.x, y - laid.height, piece.x + piece.laid.width, y),
                     row[0].split(",")[0])
            y -= laid.height


def _notes(fig, lines: Sequence[str]) -> None:
    _x0, _y0, x1, y1 = content_box(LEDGER)
    x, top = (x1 - NOTES_W_IN) / LEDGER[0], y1 - 0.05
    fig.text(x, top / LEDGER[1], "NOTES", va="top", **text_kw(HEADING))
    for row, line in enumerate(lines, start=_COLUMN_ROWS):
        fig.text(x, (top - row * NOTE_STEP_IN) / LEDGER[1], line, va="top", **text_kw(BODY))
