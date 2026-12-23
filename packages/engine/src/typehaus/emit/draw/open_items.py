"""One table for what a sheet leaves open: the item, who closes it, and where it stands."""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, TypeGuard

from typehaus.emit.draw.schedule_block import ScheduleBlock, ScheduleTable
from typehaus.emit.draw.view_index import view_index

if TYPE_CHECKING:
    from typehaus.resolve.model import ResolvedModel

TITLE = "OPEN ITEMS ON THIS SHEET"
COLUMNS = ("NO.", "ITEM", "TO BE CLOSED BY (PROPOSED)", "STATUS")


#: "open item 2", "open items 2 and 3" in a table or a note.
_CITED = re.compile(r"\bopen items? \d+(?:(?:, and |, | and )\d+)*", re.IGNORECASE)


@dataclass(frozen=True)
class OpenItem:
    text: str
    who: str
    status: str = "Open"
    counted: bool = False  #: one of the items the cover counts


def open_items_table(model: ResolvedModel, items: Sequence[OpenItem]) -> ScheduleTable | None:
    """``items`` numbered, with a line saying which the cover counts; ``None`` for none."""
    if not items:
        return None
    return ScheduleTable(TITLE, COLUMNS,
                         tuple((str(n), item.text, item.who, item.status)
                               for n, item in enumerate(items, 1)),
                         notes=(count_note(model, [n for n, item in enumerate(items, 1)
                                                   if item.counted], len(items)),))


def one_list(views: Sequence[Sequence[ScheduleBlock]]) -> list[ScheduleBlock]:
    """The blocks of the views of one sheet, their open items in one numbered table where the
    last of them stood; "open item 2" in a view's own tables follows its item. A table whose
    note counts its items stays as it is."""
    blocks = [block for view in views for block in view]
    lists = [block for block in blocks if _is_list(block)]
    if len(lists) < 2 or len({block.columns for block in lists}) > 1:
        return blocks
    out: list[ScheduleBlock] = []
    rows: list[tuple[str, ...]] = []
    last = 0
    for view in views:
        before = len(rows)
        for block in view:
            if _is_list(block):
                rows += [row[1:] for row in block.rows]
                last = len(out)
            else:
                out.append(_moved(block, before) if before else block)
    whole = tuple((str(n), *row) for n, row in enumerate(rows, 1))
    return [*out[:last], replace(lists[-1], rows=whole), *out[last:]]


def _is_list(block: ScheduleBlock) -> TypeGuard[ScheduleTable]:
    return isinstance(block, ScheduleTable) and block.title == TITLE and not block.notes


def _moved(block: ScheduleBlock, by: int) -> ScheduleBlock:
    """``block`` with the open items it cites ``by`` numbers on."""
    def said(text: str) -> str:
        return _CITED.sub(lambda cite: re.sub(
            r"\d+", lambda n: str(int(n[0]) + by), cite[0]), text)

    block = replace(block, notes=tuple(map(said, block.notes)))
    if isinstance(block, ScheduleTable):
        block = replace(block, rows=tuple(
            said(row) if isinstance(row, str) else tuple(map(said, row)) for row in block.rows))
    return block


def count_note(model: ResolvedModel, counted: Sequence[int], total: int) -> str:
    cover = view_index(model).cite("general.cover") or "the cover sheet"
    if not counted:
        return f"These items are not part of the open-item count on {cover}."
    several = len(counted) > 1
    which = (f"Items {' and '.join(map(str, counted))} are" if several
             else f"Item {counted[0]} is")
    rest = "" if len(counted) == total else " The other items on this sheet are not."
    return f"{which} part of the open-item count on {cover}.{rest}"
