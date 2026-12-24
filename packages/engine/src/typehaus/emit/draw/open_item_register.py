"""G-006: every open item of the house, numbered once, in the order it falls due.

``open_item_sources`` lists the items and the views that print them. An item has one number in
every set of the house. Those only on sheets the permit set leaves out are numbered last, so
the permit set lists 1 to N and counts its own.
"""

from __future__ import annotations

import logging
from collections.abc import Container, Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from typehaus.emit.draw.open_items import DUE, STAGES, OpenItem, one_row, register
from typehaus.emit.draw.print_report import report
from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleBlock, ScheduleTable
from typehaus.emit.draw.schedules.paged_tables import write_tables
from typehaus.emit.draw.view_index import ViewIndex, printed_index, sheet_runs, view_index

if TYPE_CHECKING:
    from typehaus.resolve.model import ResolvedModel

_LOG = logging.getLogger(__name__)
VIEW = "general.open_items"
TITLE = "Open item register"
_DUE_ORDER = tuple(DUE)


@dataclass(frozen=True)
class Hold:
    """One numbered item and the views it is on."""

    number: int
    item: OpenItem
    views: tuple[str, ...] = ()
    #: Whether it is on a sheet of the permit set.
    permit: bool = True
    #: Every name it answers to: the keys and texts of the items it was made from.
    also: tuple[str, ...] = ()


@dataclass(frozen=True)
class Register:
    #: The items of the set being printed.
    holds: tuple[Hold, ...] = ()
    #: How many more the full set has.
    elsewhere: int = 0
    #: The sheets each number prints on, once the set is laid out (``open_item_places``).
    places: dict[int, tuple[str, ...]] = field(default_factory=dict, compare=False, repr=False)
    _by: dict[str, Hold] = field(default_factory=dict, compare=False, repr=False)

    def __post_init__(self) -> None:
        for hold in self.holds:
            for name in (hold.item.key, hold.item.text, *hold.also):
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
        """How many of the permit set's fall due at each of ``STAGES``."""
        return tuple(sum(h.permit and h.item.stage == at for h in self.holds)
                     for at in range(len(STAGES)))


def numbered(found: Iterable[tuple[str, OpenItem]], permit: Container[str] | None = None,
             cited: Mapping[str, Sequence[str]] | None = None, *, full: bool = True) -> Register:
    """``(view, item)`` pairs as one register: an item on two sheets once, items of one ``row``
    together, those on a view of the ``permit`` set first, then the first due first, then in the
    order found.

    ``cited`` is the views whose cells name an item's key: they are its views too. ``full``
    keeps the items the permit set does not have."""
    items: dict[str, tuple[OpenItem, dict[str, None]]] = {}
    for view, item in found:
        kept, views = items.setdefault(item.same, (item, {}))
        views[view] = None
        if kept.broad and not item.broad:
            items[item.same] = (item, views)
        elif not item.broad and kept.text != item.text:
            report(_LOG, "note", "open item", f"one key, two items: {item.text}",
                   "open item %s says two things: %s", item.same, item.text)

    parts: dict[str, list[tuple[OpenItem, dict[str, None]]]] = {}
    for item, views in items.values():
        parts.setdefault(item.row or item.same, []).append((item, views))
    rows = []
    for made in parts.values():
        names = tuple(dict.fromkeys(name for item, _views in made
                                    for name in (item.key, item.text) if name))
        here = tuple(dict.fromkeys([v for _item, views in made for v in views]
                                   + [v for name in names for v in (cited or {}).get(name, ())]))
        rows.append((permit is None or any(v in permit for v in here),
                     one_row([item for item, _views in made]), here, names))
    rows.sort(key=lambda row: (not row[0], _DUE_ORDER.index(row[1].due)))
    holds = tuple(Hold(n, item, views, ours, names)
                  for n, (ours, item, views, names) in enumerate(rows, 1))
    shown = holds if full else tuple(hold for hold in holds if hold.permit)
    return Register(shown, len(holds) - len(shown))


def register_blocks(model: ResolvedModel, held: Register | None = None) -> list[ScheduleBlock]:
    """The whole list, a section to each stage: the printed set's, or ``held``."""
    held, index = held or register(), view_index(model)
    if held is None or not held.holds:
        return [NoteBlock("OPEN ITEM REGISTER", ("Nothing is open in this set.",),
                          numbered=False)]
    rows: list[tuple[str, ...] | str] = []
    groups = [(stage.upper(), [h for h in held.holds if h.permit and h.item.stage == at])
              for at, stage in enumerate(STAGES)]
    groups.append(("ON SHEETS OF THE FULL SET ONLY", [h for h in held.holds if not h.permit]))
    for title, due in groups:
        if due:
            rows.append(f"{title}: {len(due)}")
            rows += [(str(hold.number), hold.item.text, hold.item.who, hold.item.due,
                      _sheets(index, held, hold)) for hold in due]
    total = len(held.holds)
    return [ScheduleTable(
        f"OPEN ITEM REGISTER: {total} OPEN", ("NO.", "ITEM", "WHO CLOSES IT (PROPOSED)", "DUE",
                                              "SHEET"), tuple(rows),
        notes=("An item is something a person still has to decide, supply or confirm. "
               "\"Open item 5\" anywhere in this set is number 5 here.",
               *(("\"Not yet shown to meet the code\": show how the design meets it, or that this "
                  "house has none.",) if any("Not yet shown to meet the code" in h.item.text
                                             for h in held.holds) else ()),
               "The numbers are for this issue of the drawings: a later issue counts again.",
               *((f"The full set has {held.elsewhere} more, on sheets that are not in this "
                  "one.",) if held.elsewhere else ())))]


def _sheets(index: ViewIndex, held: Register, hold: Hold) -> str:
    if (placed := held.places.get(hold.number)) is not None:
        return sheet_runs(placed, {*index.titles, *(n for on in held.places.values() for n in on)})
    return index.span(v for v in hold.views if v in index.refs) or "—"


def count_line() -> str:
    """The cover's last word on them: the count, and where the whole list is."""
    held, index = register(), printed_index()
    if held is None or index is None or not held.holds:
        return ""
    total, first = sum(hold.permit for hold in held.holds), held.counts()[0]
    where = index.cite(VIEW)
    return " · ".join(filter(None, (
        f"{total} open item{'' if total == 1 else 's'}",
        f"{first} due before permit" if first else "", f"See {where}" if where else "")))


def write_register(pdf, model: ResolvedModel, number: str, name: str, *, page: int = 0) -> None:
    write_tables(pdf, model, number, name, register_blocks(model), page)


__all__: Sequence[str] = ("Hold", "Register", "TITLE", "VIEW", "count_line", "numbered",
                          "register_blocks", "write_register")
