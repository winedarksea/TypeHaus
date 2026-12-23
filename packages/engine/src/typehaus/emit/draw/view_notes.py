"""The notes column of a sheet several views share: each line once, under the views it serves."""

from __future__ import annotations

from typehaus.emit.draw.sheet_furniture import NOTE_STEP_IN, note_paragraph
from typehaus.emit.draw.sheet_geometry import NOTES_W_IN, column_floor
from typehaus.emit.draw.sheet_style import BODY, HEADING, text_kw

BAND_GAP_IN = 0.3       #: air between the columns of a continued-notes band


def _heading(line: str) -> bool:
    """``NOTES:`` / ``KEYED NOTES:`` — a card's own heads; the column prints its own."""
    return line.endswith(":") and line.upper() == line


def dedupe_notes(notes: list[tuple[str, tuple[str, ...]]]) -> list[tuple[list[str], list[str]]]:
    """Each note line once, under every cell that carries it.

    Six details in one family repeat most of a note file (the roof build-up on every
    partition-to-roof cut), so a block of six near-identical copies would not fit the
    column. Lines group by the cells they serve, in first-appearance order.
    """
    cells_of: dict[str, list[str]] = {}
    for index, block in notes:
        for raw in block:
            line = str(raw).strip()
            if line and not _heading(line) and index not in cells_of.setdefault(line, []):
                cells_of[line].append(index)
    groups: dict[tuple[str, ...], list[str]] = {}
    for line, cells in cells_of.items():
        groups.setdefault(tuple(cells), []).append(line)
    return [(list(cells), lines) for cells, lines in groups.items()]


def note_blocks(blocks: list[tuple[list[str], list[str]]], noun: str = "DETAIL",
                ) -> list[list[str]]:
    """The column's paragraphs, wrapped: a group's ``DETAILS 1, 3`` head stays with its first
    note; a group naming no cell is the sheet's one keyed list."""
    out: list[list[str]] = []
    for cells, block in blocks:
        head = [""] if out else []
        head.append(f"{noun}{'' if len(cells) == 1 else 'S'} " + ", ".join(cells)
                    if cells else "KEYED NOTES")
        for line in block:
            out.append([*head, *note_paragraph(line)])
            head = []
    return out


def note_lines(blocks: list[tuple[list[str], list[str]]], noun: str = "DETAIL") -> list[str]:
    return [line for paragraph in note_blocks(blocks, noun) for line in paragraph]


def _room(left: float, top: float, size) -> int:
    """Lines the column holds under its heading."""
    return int((top - column_floor(size, left, left + NOTES_W_IN)) / NOTE_STEP_IN + 1e-6) - 2


def notes_band(blocks, left: float, top: float, size, width: float) -> list[list[str]]:
    """What the column cannot hold, as even columns across ``width`` of paper; ``[]`` when it
    all fits."""
    rest = _flow(note_blocks(blocks), _room(left, top, size))[1]
    if not rest:
        return []
    count = max(1, int((width + BAND_GAP_IN) / (NOTES_W_IN + BAND_GAP_IN)))
    rows = max(len(p) - (p[0] == "") for p in rest)   # a column starts with no blank line
    while True:
        columns, left_over = [], rest
        while left_over and len(columns) < count:
            column, left_over = _flow(left_over, rows)
            columns.append(column)
        if not left_over:
            return columns
        rows += 1


def _flow(paragraphs: list[list[str]], rows: int) -> tuple[list[str], list[list[str]]]:
    column: list[str] = []
    for i, paragraph in enumerate(paragraphs):
        lines = paragraph if column else paragraph[paragraph[0] == "":]
        if len(column) + len(lines) > rows:
            return column, paragraphs[i:]
        column += lines
    return column, []


def draw_notes_band(fig, columns: list[list[str]], left: float, top: float, size) -> None:
    fig.text(left / size[0], top / size[1], "NOTES, CONTINUED", va="top", **text_kw(HEADING))
    for i, column in enumerate(columns):
        x = left + i * (NOTES_W_IN + BAND_GAP_IN)
        for row, line in enumerate(column):
            fig.text(x / size[0], (top - (row + 2) * NOTE_STEP_IN) / size[1], line, va="top",
                     **text_kw(BODY))


def draw_notes(fig, blocks, left: float, top: float, size, noun: str = "DETAIL",
               continued: bool = False) -> None:
    """The sheet's notes column. Past its foot the caller draws the rest (``notes_band``,
    ``continued``); otherwise it raises rather than drop a line off the sheet."""
    room = _room(left, top, size)
    lines, rest = _flow(note_blocks(blocks, noun), room)
    if rest and not continued:
        raise ValueError(f"sheet notes overflow: {len(note_lines(blocks, noun))} lines in a "
                         f"column of {room}")
    if not lines:
        return
    fig.text(left / size[0], top / size[1], "NOTES", va="top", **text_kw(HEADING))
    for row, line in enumerate(lines):
        fig.text(left / size[0], (top - (row + 2) * NOTE_STEP_IN) / size[1], line, va="top",
                 **text_kw(BODY))
