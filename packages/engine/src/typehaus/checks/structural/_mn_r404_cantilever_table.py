"""Minn. R. 1309.0404 Tables R404.1.1(5), (6) and (7), transcribed: foundation walls with no
permanent support at the top. revisor.mn.gov/rules/1309.0404, read 2026-12-23.

``(nominal thickness in, wall height ft, unbalanced backfill ft) -> one cell per soil column``;
a cell is ``(bar number, spacing in, notes g/h)`` or None where no steel is required.
The table-wide notes are graded in ``cast_well.py``.
"""

from __future__ import annotations

Cell = tuple[int, int, str] | None

#: Note d, off the column heads. A class in no column has no row.
SOIL_COLUMN: dict[str, int] = {
    **dict.fromkeys(("GW", "GP", "SW", "SP"), 0),
    **dict.fromkeys(("GM", "GC", "SM", "SM-SC", "ML"), 1),
    **dict.fromkeys(("SC", "MH", "ML-CL", "CL"), 2),
}

_NONE: tuple[Cell, Cell, Cell] = (None, None, None)

ROWS: dict[tuple[int, int, int], tuple[Cell, Cell, Cell]] = {
    (8, 4, 3): _NONE,
    (8, 4, 4): (None, None, (4, 72, "")),
    (8, 5, 3): _NONE,
    (8, 5, 4): ((4, 72, ""), (4, 56, "h"), (4, 40, "g")),
    (8, 5, 5): ((4, 72, ""), (4, 56, "h"), (4, 40, "g")),
    (10, 4, 3): _NONE,
    (10, 4, 4): _NONE,
    (10, 5, 3): _NONE,
    (10, 5, 4): (None, (4, 72, ""), (4, 64, "g")),
    (10, 5, 5): ((4, 72, ""), (4, 72, ""), (4, 56, "g")),
    (10, 6, 3): (None, (4, 72, ""), (4, 72, "")),
    (10, 6, 4): ((4, 72, ""), (4, 72, ""), (4, 64, "h")),
    (10, 6, 5): ((4, 64, "h"), (4, 40, "gh"), (5, 48, "gh")),
    (10, 6, 6): ((4, 64, "h"), (4, 40, "gh"), (5, 48, "gh")),
    (12, 4, 3): _NONE,
    (12, 4, 4): _NONE,
    (12, 5, 3): _NONE,
    (12, 5, 4): (None, None, (4, 72, "")),
    (12, 5, 5): ((4, 72, ""), (4, 72, ""), (4, 72, "")),
    (12, 6, 3): _NONE,
    (12, 6, 4): (None, None, (4, 72, "")),
    (12, 6, 5): ((4, 72, ""), (4, 56, "h"), (4, 40, "g")),
    (12, 6, 6): ((4, 72, ""), (4, 56, "g"), (4, 32, "gh")),
    (12, 7, 3): _NONE,
    (12, 7, 4): (None, (4, 72, ""), (4, 72, "")),
    (12, 7, 5): ((4, 72, ""), (4, 56, "h"), (4, 40, "g")),
    (12, 7, 6): ((4, 48, "h"), (5, 48, "gh"), (6, 48, "gh")),
    (12, 7, 7): ((4, 48, "h"), (5, 40, "gh"), (6, 48, "gh")),
}

TABLE_NUMBER = {8: "R404.1.1(5)", 10: "R404.1.1(6)", 12: "R404.1.1(7)"}
#: Note c: soil face to bar centre, most.
MAX_BAR_CENTRE_IN = {8: 2.5, 10: 2.5, 12: 3.0}


def row_for(thickness_in: float, height_ft: float, fill_ft: float
            ) -> tuple[tuple[int, int, int], tuple[Cell, Cell, Cell]] | None:
    """The smallest published row at or above both; None outside the table."""
    fits = [key for key in ROWS if abs(key[0] - thickness_in) < 0.05
            and key[1] >= height_ft - 1e-6 and key[2] >= fill_ft - 1e-6]
    key = min(fits, default=None)
    return (key, ROWS[key]) if key is not None else None
