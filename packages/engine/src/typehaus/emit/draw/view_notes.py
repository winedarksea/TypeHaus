"""The notes column of a sheet several views share: each line once, under the views it serves."""

from __future__ import annotations

from typehaus.emit.draw.sheet_furniture import NOTE_STEP_IN, note_paragraph
from typehaus.emit.draw.sheet_geometry import NOTES_W_IN, column_floor
from typehaus.emit.draw.sheet_style import BODY, HEADING, text_kw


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


def note_lines(blocks: list[tuple[list[str], list[str]]], noun: str = "DETAIL") -> list[str]:
    """The notes column's lines: a ``DETAILS 1, 3`` head over each group."""
    lines: list[str] = []
    for cells, block in blocks:
        if lines:
            lines.append("")
        lines.append(f"{noun}{'' if len(cells) == 1 else 'S'} " + ", ".join(cells))
        for line in block:
            lines += note_paragraph(line)
    return lines


def draw_notes(fig, blocks, left: float, top: float, size, noun: str = "DETAIL") -> None:
    """The sheet's notes column; raises rather than drop a line off the sheet."""
    lines = note_lines(blocks, noun)
    if not lines:
        return
    x = left / size[0]
    step = NOTE_STEP_IN
    floor = column_floor(size, x * size[0], x * size[0] + NOTES_W_IN)
    if top - (len(lines) + 2) * step < floor:
        raise ValueError(f"sheet notes overflow: {len(lines)} lines in a column of "
                         f"{int((top - floor) / step) - 2}")
    fig.text(x, top / size[1], "NOTES", va="top", **text_kw(HEADING))
    y = top - 2.0 * step
    for line in lines:
        fig.text(x, y / size[1], line, va="top", **text_kw(BODY))
        y -= step
