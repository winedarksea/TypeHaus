"""The one table look: a schedule or note block measured into rows, then lettered.

Cells wrap and are never shortened. Light rules between rows, a heavier one under the header,
no verticals. A block is laid into :class:`Row` records at a width; ``paged_tables`` places
runs of them on sheets and :func:`draw_rows` letters them. All sizes are paper inches.
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass, replace
from functools import lru_cache

from typehaus.emit.draw.schedule_block import (
    DrawnBlock,
    DrawnCell,
    NoteBlock,
    ScheduleBlock,
    ScheduleTable,
    Stroke,
)
from typehaus.emit.draw.sheet_style import (
    BODY,
    BODY_HEAD,
    HATCH_PEN,
    HEADING,
    INK,
    OBJECT_PEN,
    SCREEN,
    TextRole,
    text_kw,
    text_width,
    us_spelling,
)

CELL_GAP_IN = 0.20       #: least air between two columns
MAX_CELL_GAP_IN = 0.60   #: past this a row is hard to follow across
PROSE_IN = 3.4           #: the measure a long cell asks for
MAX_CELL_IN = 5.5        #: the longest line a cell sets
NOTE_IN = 5.8            #: the measure a note block asks for
_MAX_NOTE_IN = 8.0
_MAX_WORD_IN = 1.6       #: a longer unbroken word may break at its punctuation
_PAD_IN = 0.035          #: over and under a row's lettering
_INDENT_IN = 0.16
_LEADING = 1.22
_DASHES = {"", "—", "-", "–"}
_NUMBER = re.compile(r"^[~+\-−]?\$?[\d,]*\.?\d+\s?(\"|'|%|[A-Za-z]{1,5}\d?)?$")
_PART_NUMBER = re.compile(r"^\d{5}")
_LABELLED = re.compile(r"^(?![•\d]+\.?\s)(\S(?:.{0,38}?\S)?)\s{2,}(\S.*)$")
_BREAK = re.compile(r"[ \t\r\n]+(?!\d+/\d+\")")
_LEAD = re.compile(r"^(•|\d+\.|K\d+:?|\([a-z\d]\))\s+")


@dataclass(frozen=True)
class Glyphs:
    """One line of lettering: ``x`` from the block's left, ``drop`` from its row's top."""

    x: float
    drop: float
    text: str
    role: TextRole
    align: str = "left"


@dataclass(frozen=True)
class Row:
    height: float
    glyphs: tuple[Glyphs, ...] = ()
    rule_pt: float = 0.0   #: pen of the rule under it; 0 draws none
    keep: bool = False     #: stays with the row after it
    strokes: tuple[Stroke, ...] = ()   #: linework, down from the row's top


@dataclass(frozen=True)
class Laid:
    """A block at one width: a head (its title, and a table's column heads) and its rows."""

    title: tuple[str, ...]
    head: Row | None
    rows: tuple[Row, ...]
    width: float           #: how far its rules run
    pt: float


def _words(text: str) -> list[str]:
    """The pieces a line may break between; ``1'-10 13/16"`` is one."""
    return [word for word in _BREAK.split(text) if word]


def _leading(pt: float) -> float:
    return pt * _LEADING / 72.0


def _chop(word: str, width: float, role: TextRole, pt: float) -> list[str]:
    """``word`` in pieces no wider than ``width``, broken after punctuation where it can be."""
    pieces, line = [], ""
    for part in re.findall(r"[^\-/_,;:|.]*[\-/_,;:|.]?", word):
        for bit in ([part] if text_width(part, role, pt) <= width else list(part)):
            if line and text_width(line + bit, role, pt) > width:
                pieces.append(line)
                line = ""
            line += bit
    return [*pieces, line] if line else pieces or [""]


def fold(text: str, width: float, role: TextRole = BODY, pt: float | None = None) -> list[str]:
    """``text`` wrapped to ``width``; an over-long word breaks rather than overrunning."""
    size = role.pt if pt is None else pt
    space = text_width("n n", role, size) - text_width("nn", role, size)
    lines: list[str] = []
    for paragraph in us_spelling(text).split("\n"):
        line, used = "", 0.0
        for word in _words(paragraph):
            wide = text_width(word, role, size)
            if line and used + space + wide <= width + 1e-6:
                line, used = f"{line} {word}", used + space + wide
                continue
            if line:
                lines.append(line)
            *full, line = _chop(word, width, role, size) if wide > width + 1e-6 else [word]
            lines.extend(full)
            used = text_width(line, role, size)
        lines.append(line)
    return lines


# --- tables ---------------------------------------------------------------------------


def _cells(table: ScheduleTable, index: int) -> list[str]:
    return [row[index] for row in table.rows
            if not isinstance(row, str) and index < len(row)]


@lru_cache(maxsize=65536)
def _cell_widths(cell: str, pt: float) -> tuple[float, float]:
    """The width of a cell on one line, and of its widest word."""
    return (text_width(cell, BODY, pt),
            max((text_width(word, BODY, pt) for word in _words(cell)), default=0.0))


def _natural(table: ScheduleTable, pt: float) -> list[tuple[float, float]]:
    """``(floor, natural)`` width of each column."""
    out = []
    for index, label in enumerate(table.columns):
        head = max((text_width(word, BODY_HEAD, pt) for word in _words(label.upper())),
                   default=0.0)
        floor = widest = head
        for cell in set(_cells(table, index)):
            whole, word = _cell_widths(cell, pt)
            widest, floor = max(widest, whole), max(floor, min(word, _MAX_WORD_IN))
        out.append((floor + 0.01, max(floor, min(widest, MAX_CELL_IN)) + 0.01))
    return out


def preferred_width(block: ScheduleBlock, pt: float = BODY.pt) -> float:
    """The width ``block`` asks for: short columns whole, prose at a readable measure."""
    if isinstance(block, DrawnBlock):
        return drawn_width(block)
    if isinstance(block, NoteBlock) or not block.rows:
        return NOTE_IN
    columns = [min(natural, max(floor, PROSE_IN)) for floor, natural in _natural(table=block,
                                                                                pt=pt)]
    return max(sum(columns) + CELL_GAP_IN * (len(columns) - 1),
               min(text_width(block.title.upper(), HEADING), 3.0))


def least_width(block: ScheduleBlock, pt: float = BODY.pt) -> float:
    """Under this a cell would break inside a word."""
    if isinstance(block, DrawnBlock):
        return drawn_width(block, least=True)
    if isinstance(block, NoteBlock) or not block.rows:
        return NOTE_IN / 2.0
    return sum(f for f, _n in _natural(block, pt)) + CELL_GAP_IN * (len(block.columns) - 1)


def _column_widths(table: ScheduleTable, width: float, pt: float) -> tuple[list[float], float]:
    """Column widths and the gap between them, filling ``width`` up to the gap's ceiling."""
    columns = _natural(table, pt)
    gaps = max(len(columns) - 1, 1)
    room = width - CELL_GAP_IN * gaps
    natural = [n for _f, n in columns]
    if sum(natural) <= room:
        return natural, min(MAX_CELL_GAP_IN, CELL_GAP_IN + (room - sum(natural)) / gaps)
    floors = [f for f, _n in columns]
    if sum(floors) >= room:
        return [f * room / sum(floors) for f in floors], CELL_GAP_IN
    low, high = 0.0, max(natural)
    for _ in range(40):  # the widest columns give way first
        cap = (low + high) / 2.0
        used = sum(min(n, max(f, cap)) for f, n in columns)
        low, high = (cap, high) if used <= room else (low, cap)
    return [min(n, max(f, low)) for f, n in columns], CELL_GAP_IN


def _is_numeric(cells: Sequence[str]) -> bool:
    told = [cell.strip() for cell in cells if cell.strip() not in _DASHES]
    return bool(told) and all(_NUMBER.match(cell) and not _PART_NUMBER.match(cell)
                              for cell in told)


def _row(cells: Sequence[str], starts: Sequence[float], widths: Sequence[float],
         right: Sequence[bool], role: TextRole, pt: float, rule_pt: float, *,
         from_foot: bool = False, keep: bool = False) -> Row:
    lead = _leading(pt)
    folded = [fold(cell, width, role, pt) for cell, width in zip(cells, widths, strict=True)]
    lines = max((len(cell) for cell in folded), default=1)
    glyphs = []
    for index, cell in enumerate(folded):
        skip = lines - len(cell) if from_foot else 0
        x = starts[index] + (widths[index] if right[index] else 0.0)
        glyphs += [Glyphs(x, _PAD_IN + (skip + k + 0.78) * lead, text, role,
                          "right" if right[index] else "left")
                   for k, text in enumerate(cell) if text]
    return Row(lines * lead + 2 * _PAD_IN, tuple(glyphs), rule_pt, keep)


def _lay_table(table: ScheduleTable, width: float, pt: float) -> Laid:
    if not table.rows:  # its notes still print
        return _lay_notes(NoteBlock(table.title, table.notes, numbered=False), width, pt)
    widths, gap = _column_widths(table, width, pt)
    starts = [sum(widths[:i]) + gap * i for i in range(len(widths))]
    used = sum(widths) + gap * (len(widths) - 1)
    if used > 0.7 * width:
        used = width  # the last column's air, so stacked tables end on one line
    right = [_is_numeric(_cells(table, i)) for i in range(len(widths))]
    head = None
    if any(label.strip() for label in table.columns):
        head = _row([label.upper() for label in table.columns], starts, widths, right, BODY_HEAD,
                    pt, OBJECT_PEN, from_foot=True)
    rows = []
    for row in table.rows:
        if isinstance(row, str):  # a section row
            made = _row((row,), (0.0,), (used,), (False,), BODY_HEAD, pt, HATCH_PEN, keep=True)
            drop = 0.08
            rows.append(Row(made.height + drop, tuple(
                Glyphs(g.x, g.drop + drop, g.text, g.role) for g in made.glyphs),
                HATCH_PEN, True))
        else:
            rows.append(_row(row, starts, widths, right, BODY, pt, HATCH_PEN))
    if table.notes:
        rows.append(Row(0.06, keep=True))
        for note in table.notes:
            rows.extend(_paragraph(note, 0.0, min(used, _MAX_NOTE_IN), pt))
    return Laid(tuple(fold(table.title.upper(), max(used, min(width, 3.0)), HEADING)), head,
                tuple(rows), used, pt)


# --- notes ----------------------------------------------------------------------------


def _lines(texts: Sequence[str], x: float, pt: float, after: float) -> list[Row]:
    """One row a line, so a long note may cross a column but never leaves a line alone."""
    lead = _leading(pt)
    last = len(texts) - 1
    return [Row(lead + (after if k == last else 0.0), (Glyphs(x, 0.78 * lead, text, BODY),),
                keep=k < last and (k == 0 or k == last - 1))
            for k, text in enumerate(texts)]


def _paragraph(note: str, x: float, width: float, pt: float, after: float = 0.05) -> list[Row]:
    """A note, hanging under its bullet or number."""
    match = _LEAD.match(note)
    if match is None:
        return _lines(fold(note, width - x, BODY, pt), x, pt, after)
    mark = match.group(1)
    hang = max(0.14 if mark == "•" else 0.24, text_width(mark, BODY, pt) + 0.07)
    rows = _lines(fold(note[match.end():], width - x - hang, BODY, pt), x + hang, pt, after)
    first = Glyphs(x, 0.78 * _leading(pt), mark, BODY)
    return [Row(rows[0].height, (first, *rows[0].glyphs), 0.0, rows[0].keep), *rows[1:]]


@dataclass(frozen=True)
class _Note:
    depth: int
    label: str | None   #: a ``LABEL    value`` line's label; ``""`` continues the one above
    text: str


def _parse(note: str) -> _Note:
    lead = len(note) - len(note.lstrip())
    text = note.strip()
    if lead >= 12:
        return _Note(0, "", re.sub(r"\s{2,}", " · ", text))
    match = _LABELLED.match(text)
    if match:
        return _Note(lead // 2, match.group(1), re.sub(r"\s{2,}", " · ", match.group(2)))
    return _Note(lead // 2, None, text)


def _lay_notes(block: NoteBlock, width: float, pt: float) -> Laid:
    width = min(width, _MAX_NOTE_IN)
    if block.numbered:
        notes = [_Note(0, None, f"{i}. {note}") for i, note in enumerate(block.notes, start=1)]
    else:
        notes = [_parse(note) for note in block.notes]
    labels: dict[int, float] = {}
    for note in notes:
        if note.label:
            labels[note.depth] = min(max(labels.get(note.depth, 0.0),
                                         text_width(note.label, BODY_HEAD, pt)), 0.42 * width)
    rows: list[Row] = []
    for index, note in enumerate(notes):
        x = note.depth * _INDENT_IN
        if not note.text:
            rows.append(Row(_leading(pt) * 0.5))
        elif note.label is not None:
            at = x + labels.get(note.depth, 0.0) + 0.14
            body = _lines(fold(note.text, width - at, BODY, pt), at, pt, 0.05)
            names = fold(note.label, max(at - x - 0.14, 0.5), BODY_HEAD, pt) if note.label else []
            body += [Row(_leading(pt))] * (len(names) - len(body))
            for k, name in enumerate(names):
                glyph = Glyphs(x, 0.78 * _leading(pt), name, BODY_HEAD)
                body[k] = Row(body[k].height, (glyph, *body[k].glyphs), 0.0, body[k].keep)
            rows += body
        elif (index + 1 < len(notes) and notes[index + 1].depth > note.depth
              and not _LEAD.match(note.text)):
            # A line with others under it heads them.
            rows += [Row(row.height, tuple(Glyphs(g.x, g.drop, g.text, BODY_HEAD)
                                           for g in row.glyphs), 0.0, True)
                     for row in _lines(fold(note.text, width - x, BODY_HEAD, pt), x, pt, 0.02)]
        else:
            rows += _paragraph(note.text, x, width, pt)
    return Laid(tuple(fold(block.title.upper(), width, HEADING)), None, tuple(rows), width, pt)


def lay(block: ScheduleBlock, width: float, pt: float = BODY.pt) -> Laid:
    """``block`` measured at ``width``."""
    if isinstance(block, DrawnBlock):
        return lay_drawn(block, width, pt)
    return (_lay_notes if isinstance(block, NoteBlock) else _lay_table)(block, width, pt)


def broken(laid: Laid, tallest: float) -> Laid:
    """``laid`` with every row over ``tallest`` cut between its lines, so it can cross pages."""
    if all(row.height <= tallest or row.strokes for row in laid.rows):
        return laid
    lead, rows = _leading(laid.pt), []
    step = int((tallest - 2 * _PAD_IN) / lead) * lead
    for row in laid.rows:
        start = 0.0
        while row.height - start > tallest and not row.strokes:
            rows.append(_slice(row, start, start + step + _PAD_IN, 0.0, False))
            start += step
        rows.append(_slice(row, start, row.height, row.rule_pt, row.keep) if start else row)
    return replace(laid, rows=tuple(rows))


def _slice(row: Row, top: float, bottom: float, rule_pt: float, keep: bool) -> Row:
    """The lines of ``row`` whose baselines fall in ``top:bottom``."""
    lines = tuple(replace(g, drop=g.drop - top) for g in row.glyphs if top < g.drop <= bottom)
    return Row(bottom - top, lines, rule_pt, keep)


# --- small drawings -------------------------------------------------------------------

_CELL_AIR_IN = 0.30
_BASE_AIR_IN = 0.08    #: between a drawing and its caption
_ROW_AIR_IN = 0.22


def _cell_width(cell: DrawnCell) -> float:
    return max(cell.width, *(text_width(line, BODY_HEAD if k == 0 else BODY)
                             for k, line in enumerate(cell.caption)))


def drawn_width(block: DrawnBlock, least: bool = False) -> float:
    widths = [_cell_width(cell) for cell in block.rows]
    widths += [_scale_width(block), text_width(block.title.upper() + CONTINUED, HEADING)]
    if least:
        return max(widths)
    whole = max(sum(widths[:-2]) + _CELL_AIR_IN * (len(block.rows) - 1), *widths[-2:])
    return whole if block.measure is None else max(min(whole, block.measure), *widths, 0.0)


def lay_drawn(block: DrawnBlock, width: float, pt: float) -> Laid:
    """Its drawings in rows on common base lines, then a graphic scale and its notes."""
    lines: list[list[DrawnCell]] = [[]]
    used = 0.0
    for cell in block.rows:
        wide = _cell_width(cell)
        if lines[-1] and used + wide > width + 1e-6:
            lines.append([])
            used = 0.0
        lines[-1].append(cell)
        used += wide + _CELL_AIR_IN
    rows = [_drawn_row(cells, pt) for cells in lines]
    rows[-1] = replace(rows[-1], keep=True)
    rows.append(_scale_row(block, pt))
    if block.notes:
        for note in block.notes:
            rows.extend(_paragraph(note, 0.0, min(width, _MAX_NOTE_IN), pt))
    return Laid((block.title.upper(),), None, tuple(rows), width, pt)


def _drawn_row(cells: Sequence[DrawnCell], pt: float) -> Row:
    lead, base = _leading(pt), _ROW_AIR_IN / 2.0 + max(cell.height for cell in cells)
    strokes, glyphs, x = [], [], 0.0
    for cell in cells:
        wide = _cell_width(cell)
        at = x + (wide - cell.width) / 2.0
        strokes += [replace(s, points=tuple((at + u, base - v) for u, v in s.points))
                    for s in cell.strokes]
        glyphs += [Glyphs(at + u, base - v, text, BODY_HEAD, "center")
                   for u, v, text in cell.inside]
        glyphs += [Glyphs(x + wide / 2.0, base + _BASE_AIR_IN + (k + 0.78) * lead, text,
                          BODY_HEAD if k == 0 else BODY, "center")
                   for k, text in enumerate(cell.caption)]
        x += wide + _CELL_AIR_IN
    captions = max(len(cell.caption) for cell in cells)
    return Row(base + _BASE_AIR_IN + captions * lead + _ROW_AIR_IN / 2.0, tuple(glyphs),
               strokes=tuple(strokes))


_SCALE_GAP_IN = 0.25   #: between the graphic scale and its words


def _scale_width(block: DrawnBlock) -> float:
    return 4 * block.scale + _SCALE_GAP_IN + text_width(f"SCALE {block.scale_label}", BODY)


def _scale_row(block: DrawnBlock, pt: float) -> Row:
    """Four one-foot segments and the scale in words."""
    foot, top, deep = block.scale, 0.10, 0.08
    strokes = [Stroke(((k * foot, top), ((k + 1) * foot, top), ((k + 1) * foot, top + deep),
                       (k * foot, top + deep)), HATCH_PEN, closed=True, solid=k % 2 == 0)
               for k in range(4)]
    drop = top + deep + 0.04 + 0.78 * _leading(pt)
    glyphs = [Glyphs(k * foot, drop, f"{k}'" if k else "0", BODY, "center" if k else "left")
              for k in range(5)]
    glyphs.append(Glyphs(4 * foot + _SCALE_GAP_IN, drop, f"SCALE {block.scale_label}", BODY))
    return Row(drop + 0.15, tuple(glyphs), strokes=tuple(strokes))


# --- drawing --------------------------------------------------------------------------

_TITLE_LEAD_IN = HEADING.pt * 1.25 / 72.0
CONTINUED = " (continued)"


def head_height(laid: Laid) -> float:
    """The title and column heads over a run of the block's rows."""
    return (len(laid.title) * _TITLE_LEAD_IN + 0.06 if laid.title != ("",) else 0.0) + (
        laid.head.height if laid.head else 0.0)


def reach(laid: Laid, start: int, stop: int) -> float:
    """How far right of its left edge the lettering of rows ``start:stop`` and their head runs."""
    tail = CONTINUED if start else ""
    ends = [text_width(text + tail, HEADING) for text in laid.title]
    for row in (*([laid.head] if laid.head else []), *laid.rows[start:stop]):
        ends += [g.x + text_width(g.text, g.role, laid.pt)
                 * {"left": 1.0, "center": 0.5, "right": 0.0}[g.align] for g in row.glyphs]
    return max(ends, default=0.0)


def draw_rows(fig, laid: Laid, start: int, stop: int, x: float, top: float) -> None:
    """Letter ``laid``'s head and its rows ``start:stop`` with the top-left at ``(x, top)``."""
    from matplotlib.lines import Line2D
    from matplotlib.patches import Polygon

    width_in, height_in = fig.get_size_inches()

    def letter(glyph: Glyphs, y: float, pt: float) -> None:
        fig.text((x + glyph.x) / width_in, (y - glyph.drop) / height_in, glyph.text,
                 ha=glyph.align, va="baseline", parse_math=False,
                 **text_kw(glyph.role, fontsize=pt))

    def rule(y: float, pen: float, ink: str) -> None:
        fig.add_artist(Line2D([x / width_in, (x + laid.width) / width_in],
                              [y / height_in] * 2, linewidth=pen, color=ink,
                              solid_capstyle="butt"))

    y = top
    if laid.title != ("",):
        for index, text in enumerate(laid.title):
            tail = CONTINUED if start and index == len(laid.title) - 1 else ""
            letter(Glyphs(0.0, 0.78 * _TITLE_LEAD_IN, text + tail, HEADING), y, HEADING.pt)
            y -= _TITLE_LEAD_IN
        y -= 0.06
    if laid.head is not None:
        for glyph in laid.head.glyphs:
            letter(glyph, y, laid.pt)
        y -= laid.head.height
        rule(y, laid.head.rule_pt, INK)
    for row in laid.rows[start:stop]:
        for stroke in row.strokes:
            fig.add_artist(Polygon(
                [((x + u) / width_in, (y - drop) / height_in) for u, drop in stroke.points],
                closed=stroke.closed, fill=stroke.solid, facecolor=INK, edgecolor=INK,
                linewidth=stroke.pen_pt, linestyle=(0, (6, 4)) if stroke.dashed else "-",
                joinstyle="miter", transform=fig.transFigure))
        for glyph in row.glyphs:
            letter(glyph, y, laid.pt)
        y -= row.height
        if row.rule_pt:
            rule(y, row.rule_pt, SCREEN)


def _number(value: object, fmt: str) -> str:
    """A stated number in ``fmt``, or blank — never a plausible-looking zero."""
    return fmt.format(value) if isinstance(value, (int, float)) else ""
