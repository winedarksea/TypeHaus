"""One table for what a sheet leaves open: the item, who closes it, and where it stands."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING

from typehaus.emit.draw.schedule_block import ScheduleBlock, ScheduleTable
from typehaus.emit.draw.view_index import view_index

if TYPE_CHECKING:
    from typehaus.resolve.model import ResolvedModel

TITLE = "OPEN ITEMS ON THIS SHEET"
COLUMNS = ("NO.", "ITEM", "TO BE CLOSED BY (PROPOSED)", "STATUS")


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


def one_list(blocks: Sequence[ScheduleBlock]) -> list[ScheduleBlock]:
    """``blocks`` of one sheet with the open items of its several views in one numbered table,
    where the last of them stood. A table whose note cites its numbers stays as it is."""
    lists = [block for block in blocks if isinstance(block, ScheduleTable)
             and block.title == TITLE and not block.notes]
    if len(lists) < 2 or len({block.columns for block in lists}) > 1:
        return list(blocks)
    rows = [row[1:] for block in lists for row in block.rows]
    whole = replace(lists[-1], rows=tuple((str(n), *row) for n, row in enumerate(rows, 1)))
    dropped = {id(block) for block in lists[:-1]}
    return [whole if block is lists[-1] else block for block in blocks if id(block) not in dropped]


def count_note(model: ResolvedModel, counted: Sequence[int], total: int) -> str:
    cover = view_index(model).cite("general.cover") or "the cover sheet"
    if not counted:
        return f"These items are not part of the open-item count on {cover}."
    several = len(counted) > 1
    which = (f"Items {' and '.join(map(str, counted))} are" if several
             else f"Item {counted[0]} is")
    rest = "" if len(counted) == total else " The other items on this sheet are not."
    return f"{which} part of the open-item count on {cover}.{rest}"
