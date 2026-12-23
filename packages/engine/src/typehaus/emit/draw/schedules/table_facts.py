"""A schedule prints only the rows and columns that say something."""

from __future__ import annotations

from dataclasses import replace

from typehaus.emit.draw.schedule_block import ScheduleBlock, ScheduleTable

_DASHES = {"—", "-", "–"}
_NOTHING = {"", *_DASHES}


def informative(block: ScheduleBlock) -> ScheduleBlock:
    """``block`` without its columns of dashes and its rows that only name themselves.

    An empty cell alone is a place to write, so a column of them stays; so does a table that
    would lose every row. A value nobody has given prints its open item's number, not a dash.
    """
    if not isinstance(block, ScheduleTable):
        return block
    told = [row for row in block.rows if isinstance(row, str) or len(row) < 2
            or any(cell.strip() not in _NOTHING for cell in row[1:])
            or not any(cell.strip() in _DASHES for cell in row[1:])]
    if len(told) < len(block.rows):  # a section row left with nothing under it
        told = [row for at, row in enumerate(told) if not isinstance(row, str)
                or not isinstance((*told, "")[at + 1], str)]
    rows = tuple(told)
    cells = [row for row in rows if not isinstance(row, str)]
    if not cells:
        return block
    keep = [index for index in range(len(block.columns)) if index == 0
            or any(row[index].strip() not in _NOTHING for row in cells)
            or not any(row[index].strip() in _DASHES for row in cells)]
    if len(keep) == len(block.columns) and len(rows) == len(block.rows):
        return block
    return replace(block, columns=tuple(block.columns[i] for i in keep), rows=tuple(
        row if isinstance(row, str) else tuple(row[i] for i in keep) for row in rows))
