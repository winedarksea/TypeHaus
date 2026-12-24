"""What the drawings leave open: one item, its number in the set's register, and the table a
sheet prints of its own.

A gap is one :class:`OpenItem`. ``open_item_register`` numbers every item of the house once;
the sheets, the cells that would otherwise be blank and G-006 all print that number. A drawing
made outside a set has no register: its table counts for itself and a cell says "Not stated".
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Iterator, Sequence
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING

from typehaus.emit.draw.schedule_block import ScheduleBlock, ScheduleTable
from typehaus.emit.draw.view_index import printed_index, view_index

if TYPE_CHECKING:
    from typehaus.emit.draw.open_item_register import Register
    from typehaus.resolve.model import ResolvedModel

TITLE = "OPEN ITEMS ON THIS SHEET"
COLUMNS = ("NO.", "ITEM", "WHO CLOSES IT (PROPOSED)", "DUE")
NOT_STATED = "Not stated"
#: The item the cover and the site plan cite for the owner's and the lot's own data.
PROJECT_DATA = "project.data"

BEFORE_PERMIT, BEFORE_ORDER, BEFORE_WORK = "Before permit", "Before ordering", "Before the work"
#: The register's groups: an item due sooner has a lower number.
STAGES = (BEFORE_PERMIT, BEFORE_ORDER, BEFORE_WORK)
#: Every phrase DUE prints, soonest first, and its group. Work due earlier takes the one before it.
DUE = {BEFORE_PERMIT: 0, BEFORE_ORDER: 1, "Before the pour": 2, "Before framing": 2,
       "Before rough-in": 2}


@dataclass(frozen=True)
class OpenItem:
    text: str
    #: ``Engineer``, or ``Engineer, before the pour`` with ``due`` left empty.
    who: str
    due: str = ""
    #: What a cell asks for this item's number by; items of one key are one item.
    key: str = ""
    #: The permit checklist's bare line: a drawing's own words for the same item replace it.
    broad: bool = False
    #: Items of one ``row`` print as one: ``whole`` with every ``names`` where it says ``{}``.
    row: str = ""
    names: tuple[str, ...] = ()
    whole: str = ""

    def __post_init__(self) -> None:
        if not self.due:
            who, _comma, due = self.who.partition(", before ")
            object.__setattr__(self, "who", who)
            object.__setattr__(self, "due", f"Before {due}" if due else BEFORE_PERMIT)
        if self.due not in DUE:
            raise ValueError(f"open item due {self.due!r}: say one of {', '.join(DUE)}")

    @property
    def same(self) -> str:
        """What makes two sheets' items one."""
        return self.key or self.text

    @property
    def stage(self) -> int:
        return DUE[self.due]


def one_row(items: Sequence[OpenItem]) -> OpenItem:
    """The items of one ``row`` as it prints them, due when the first of them is."""
    said = [item for item in items if not item.broad] or list(items)
    names = tuple(dict.fromkeys(name for item in said for name in item.names))
    if len({item.text for item in said}) == 1:
        return said[0]
    listed = ("; " if any("," in name or " and " in name for name in names) else ", ").join(names)
    return replace(said[0], text=said[0].whole.format(listed), names=names,
                   due=min((item.due for item in items), key=list(DUE).index))


@dataclass
class Found:
    """What the tables of one view list, and the keys its cells cite."""

    items: list[OpenItem] = field(default_factory=list)
    cited: set[str] = field(default_factory=set)


#: Where the tables say so while the register is being made.
_FOUND: ContextVar[Found | None] = ContextVar("_FOUND", default=None)


@contextmanager
def found_items() -> Iterator[Found]:
    """The items of every table built in this block."""
    found = Found()
    token = _FOUND.set(found)
    try:
        yield found
    finally:
        _FOUND.reset(token)


def register() -> Register | None:
    """The numbered items of the set being printed."""
    index = printed_index()
    return index.holds if index is not None else None


def item_number(key: str) -> int | None:
    """The number of the item of ``key``, or with that text."""
    if (found := _FOUND.get()) is not None:
        found.cited.add(key)
    held = register()
    hold = held.find(key) if held is not None else None
    return hold.number if hold is not None else None


def open_cell(key: str, blank: str = NOT_STATED) -> str:
    """What a cell prints for a value nobody has given: ``Open item 14``."""
    number = item_number(key)
    return f"Open item {number}" if number else blank


def item_ref(*keys: str) -> str:
    """``open item 14`` or ``open items 14 and 15``, in a sentence or after a cell's value."""
    numbers = sorted({n for key in keys if (n := item_number(key))})
    if not numbers:
        return "open item"
    said = " and ".join(filter(None, (", ".join(map(str, numbers[:-1])), str(numbers[-1]))))
    return f"open item{'s' if len(numbers) > 1 else ''} {said}"


def cited(*keys: str) -> str:
    """``, open item 14`` after words that already say what is missing; ``""`` outside a set."""
    return f", {item_ref(*keys)}" if any([item_number(key) for key in keys]) else ""


def house_address(model: ResolvedModel) -> str:
    """The address of the house; ``""`` for none, or for one its owner still marks TBD."""
    project = model.plan.project
    said = getattr(project.site, "address", None) or getattr(project, "address", None)
    text = " ".join(str(said or "").split())
    return "" if re.search(r"\bTBD\b", text, re.I) else text


def open_items_table(model: ResolvedModel, items: Iterable[OpenItem]) -> ScheduleTable | None:
    """A sheet's own open items under their register numbers; ``None`` for none."""
    items = list({item.same: item for item in items}.values())
    if not items:
        return None
    if (found := _FOUND.get()) is not None:
        found.items += items
    held = register()
    if held is None:
        parts: dict[str, list[OpenItem]] = {}
        for item in items:
            parts.setdefault(item.row or item.same, []).append(item)
        return _table([(n, one_row(made)) for n, made in enumerate(parts.values(), 1)])
    # Two items of one row are one line of the register, and one here.
    rows = sorted(dict.fromkeys(held.number_of(item) for item in items), key=lambda row: row[0])
    where = view_index(model).cite("general.open_items")
    return _table(rows, (f"Numbers are those of the open item register, {where}.",)
                  if where else ())


def _table(rows: Sequence[tuple[int, OpenItem]], notes: tuple[str, ...] = ()) -> ScheduleTable:
    return ScheduleTable(TITLE, COLUMNS, tuple(
        (str(n) if n else "—", item.text, item.who, item.due) for n, item in rows), notes=notes)


def one_list(views: Sequence[Sequence[ScheduleBlock]]) -> list[ScheduleBlock]:
    """The blocks of the views of one sheet, their open items in one table where the last of
    them stood."""
    blocks = [block for view in views for block in view]
    lists = [b for b in blocks if isinstance(b, ScheduleTable) and b.title == TITLE]
    if len(lists) < 2:
        return blocks
    rows = [row for block in lists for row in block.rows]
    if register() is None:   # counted for themselves: count again
        rows = [(str(n), *row) for n, row in enumerate(dict.fromkeys(r[1:] for r in rows), 1)]
    else:
        rows = sorted(dict.fromkeys(rows), key=lambda row: int(row[0]) if row[0].isdigit() else 0)
    whole = replace(lists[-1], rows=tuple(rows))
    dropped = {id(block) for block in lists[:-1]}
    return [whole if b is lists[-1] else b for b in blocks if id(b) not in dropped]
