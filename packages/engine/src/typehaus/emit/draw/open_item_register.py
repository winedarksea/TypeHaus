"""G-006: every open item of the house, numbered once, in the order it falls due.

``open_item_sources`` lists the items and the views that print them. The number is the house's,
not the set's: a permit set and a full set give an item the same one, and an item whose sheet a
set leaves out is still in the list and in the cover's count.
"""

from __future__ import annotations

import logging
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from typehaus.emit.draw.open_items import STAGES, OpenItem, register
from typehaus.emit.draw.print_report import report
from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleBlock, ScheduleTable
from typehaus.emit.draw.schedules.paged_tables import write_tables
from typehaus.emit.draw.view_index import ViewIndex, printed_index, view_index

if TYPE_CHECKING:
    from typehaus.resolve.model import ResolvedModel

_LOG = logging.getLogger(__name__)
VIEW = "general.open_items"
TITLE = "Open item register"


@dataclass(frozen=True)
class Hold:
    """One numbered item and the views it is on."""

    number: int
    item: OpenItem
    views: tuple[str, ...] = ()


@dataclass(frozen=True)
class Register:
    holds: tuple[Hold, ...] = ()
    _by: dict[str, Hold] = field(default_factory=dict, compare=False, repr=False)

    def __post_init__(self) -> None:
        for hold in self.holds:
            for name in (hold.item.key, hold.item.text):
                if name:
                    self._by.setdefault(name, hold)

    def find(self, name: str) -> Hold | None:
        return self._by.get(name)

    def number_of(self, item: OpenItem) -> tuple[int, OpenItem]:
        """``item`` as the register has it. One it does not have is a mistake in
        ``open_item_sources``: it prints without a number and the print says so."""
        hold = self.find(item.same) or self.find(item.text)
        if hold is None:
            report(_LOG, "note", "open item", f"not in the register: {item.text}",
                   "open item not in the register: %s", item.text)
            return 0, item
        return hold.number, hold.item

    def counts(self) -> tuple[int, ...]:
        """How many fall due at each of ``STAGES``."""
        return tuple(sum(h.item.stage == at for h in self.holds) for at in range(len(STAGES)))


def numbered(found: Iterable[tuple[str, OpenItem]]) -> Register:
    """``(view, item)`` pairs as one register: an item on two sheets once, the first due first,
    and otherwise in the order found."""
    items: dict[str, tuple[OpenItem, dict[str, None]]] = {}
    for view, item in found:
        kept, views = items.setdefault(item.same, (item, {}))
        views[view] = None
        if kept.broad and not item.broad:
            items[item.same] = (item, views)
    order = sorted(items.values(), key=lambda pair: pair[0].stage)
    return Register(tuple(Hold(n, item, tuple(v for v in views if v))
                          for n, (item, views) in enumerate(order, 1)))


def register_blocks(model: ResolvedModel) -> list[ScheduleBlock]:
    """The whole list, a section to each stage."""
    held, index = register(), view_index(model)
    if held is None or not held.holds:
        return [NoteBlock("OPEN ITEM REGISTER", ("Nothing is open in this set.",),
                          numbered=False)]
    rows: list[tuple[str, ...] | str] = []
    for at, stage in enumerate(STAGES):
        due = [hold for hold in held.holds if hold.item.stage == at]
        if due:
            rows.append(f"{stage.upper()}: {len(due)}")
            rows += [(str(hold.number), hold.item.text, hold.item.who, hold.item.due,
                      _sheets(index, hold)) for hold in due]
    total = len(held.holds)
    return [ScheduleTable(
        f"OPEN ITEM REGISTER: {total} OPEN", ("NO.", "ITEM", "WHO CLOSES IT (PROPOSED)", "DUE",
                                              "SHEET"), tuple(rows),
        notes=("An item is something a person still has to decide, supply or confirm. "
               "\"Open item 5\" anywhere in this set is number 5 here.",
               "The numbers are for this issue of the drawings: a later issue counts again.",
               *(("Full set: drawn in the full set, not in this one.",)
                 if any("Full set" in row[-1] for row in rows if not isinstance(row, str))
                 else ())))]


def _sheets(index: ViewIndex, hold: Hold) -> str:
    here = index.span(v for v in hold.views if v in index.refs)
    return here or ("Full set" if any(v in index.known for v in hold.views) else "—")


def count_line() -> str:
    """The cover's last word on them: the count, and where the whole list is."""
    held, index = register(), printed_index()
    if held is None or index is None or not held.holds:
        return ""
    total, first = len(held.holds), held.counts()[0]
    where = index.cite(VIEW)
    return (f"{total} open item{'' if total == 1 else 's'} in all"
            + (f", {first} due before permit" if first else "")
            + (f". {where} lists every one." if where else "."))


def write_register(pdf, model: ResolvedModel, number: str, name: str, *, page: int = 0) -> None:
    write_tables(pdf, model, number, name, register_blocks(model), page)


__all__: Sequence[str] = ("Hold", "Register", "TITLE", "VIEW", "count_line", "numbered",
                          "register_blocks", "write_register")
