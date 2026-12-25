"""``Scene.notes`` wrapped, paged and lettered on a review card.

The viewer lays the same card out, so this wraps by its character measure, not the printed
face's. A sheet's own notes column is ``sheet_furniture``'s.
"""

from __future__ import annotations

from typehaus.emit.draw.sheet_style import BODY, text_kw, us_spelling
from typehaus.emit.draw.typography import CHAR_ASPECT, LINE_SPACING, NOTES_PT, wrap_columns_for

# Notes panel proportions, from the reference detail scripts (roof_wall_eave_detail_ifc.py:
# gridspec width_ratios=[2.9, 1.1]). The panel never drops below the width _NOTES_WRAP
# monospace characters need at _NOTES_PT points, so a small detail still prints legible notes.
_NOTES_RATIO = 1.1 / 2.9
_NOTES_PT = NOTES_PT
_NOTES_WRAP = 58
_NOTES_MIN_W = _NOTES_WRAP * _NOTES_PT * CHAR_ASPECT / 72.0 + 0.6  # inches


def _rewrap_notes(lines) -> list[str]:
    """``_wrap_notes`` at the frameless path's own fixed column width."""
    return _wrap_notes(lines, _NOTES_WRAP)


def _wrap_notes(lines, columns: int) -> list[str]:
    """Wrap ``Scene.notes`` to a print column of ``columns`` characters.

    ``Scene.notes`` is *logical* lines — one string per bullet or paragraph (→
    ``detail_annotations._notes_lines``). Wrapping happens here, once, at the width actually
    being printed into. Bullets keep a hanging indent so a wrapped continuation lines up
    under its own text rather than under the bullet.
    """
    import textwrap

    wrapped: list[str] = []
    for line in lines:
        if line.startswith("• "):
            wrapped.extend(textwrap.wrap(us_spelling(line), width=columns,
                                         subsequent_indent="  ") or [line])
        else:
            wrapped.extend(textwrap.wrap(us_spelling(line), width=columns) or [line])
    return wrapped


#: Air between two note columns on the same band, paper inches.
NOTES_COLUMN_GAP_IN = 0.25
#: The column width a notes band is divided into — the same 3.4" ``sheet_writer`` reserves,
#: because a note column that varies per drawing is worse than one that does not.
NOTES_COLUMN_W_IN = 3.4


def _band_grid(band) -> tuple[int, float, int]:
    """``(columns, column_width_in, rows_per_column)`` for a notes band."""
    _x, _y, w, h = band
    columns = max(1, int((w + NOTES_COLUMN_GAP_IN)
                         / (NOTES_COLUMN_W_IN + NOTES_COLUMN_GAP_IN)))
    col_w = (w - (columns - 1) * NOTES_COLUMN_GAP_IN) / columns
    rows = max(1, int(h * 72.0 / (NOTES_PT * LINE_SPACING)))
    return columns, col_w, rows


def note_pages(notes, band, later_band=None) -> list[list[list[str]]]:
    """Split ``Scene.notes`` into pages of columns of wrapped lines. Never truncate.

    With the lettering fixed by definition, overflow has exactly two honest outcomes:
    shrink the type until nobody can read it, or print another page. The old behaviour was a
    third — silently drop the tail — and dropping the tail of a permit set's construction
    notes is a defect, not a layout. Catlin's eave is a live two-page case.

    ``notes`` is *logical* lines (one string per bullet), and pages break **between** them:
    a bullet is never split across a page, and every page re-wraps to its own band, so a
    continuation sheet with a wider band gets wider lines rather than the first page's.
    That is only possible because wrapping happens here, once, and not in the note loader.
    """
    import textwrap

    remaining = [line for line in notes]
    pages: list[list[list[str]]] = []
    while remaining:
        target = band if not pages or later_band is None else later_band
        columns, col_w, rows = _band_grid(target)
        capacity = columns * rows
        wrap_at = wrap_columns_for(col_w, NOTES_PT)
        taken: list[str] = []
        lines: list[str] = []
        for logical in remaining:
            piece = _wrap_one(logical, wrap_at, textwrap)
            if lines and len(lines) + len(piece) > capacity:
                break
            lines.extend(piece)
            taken.append(logical)
        remaining = remaining[len(taken):]
        pages.append([lines[i:i + rows] for i in range(0, len(lines), rows)] or [[]])
    return pages


def _wrap_one(line: str, columns: int, textwrap) -> list[str]:
    indent = "  " if line.startswith("• ") else ""
    return textwrap.wrap(us_spelling(line), width=columns, subsequent_indent=indent) or [line]


def _draw_notes_band(fig, frame, columns_of_lines, band) -> None:
    paper_w, paper_h = frame.paper
    x, y, _w, h = band
    _columns, col_w, _rows = _band_grid(band)
    for index, lines in enumerate(columns_of_lines):
        cx = x + index * (col_w + NOTES_COLUMN_GAP_IN)
        fig.text(cx / paper_w, (y + h) / paper_h, "\n".join(lines),
                 va="top", ha="left", linespacing=LINE_SPACING,
                 **text_kw(BODY, fontsize=NOTES_PT))
