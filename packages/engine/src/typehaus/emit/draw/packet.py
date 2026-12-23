"""Which sheets of the full set one crew works from. Selection only: ``packet_writer`` draws.

A packet is the set's own sheets under their own numbers. What its sheets refer to and it
does not carry is listed on its front page (:func:`cited_elsewhere`).
"""

from __future__ import annotations

import re
from collections.abc import Collection, Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Any

from typehaus.emit.draw.callouts import sheet_sort_key
from typehaus.emit.draw.sheet_spec import SheetSpec
from typehaus.takeoff.trade_sheets import EVERY_PACKET, item_trades, views_for

if TYPE_CHECKING:
    from pathlib import Path

    from typehaus.checks.permit import PermitChecklist
    from typehaus.resolve.model import ResolvedModel
    from typehaus.takeoff.crews import Crew

#: The front page's own number. No discipline letter: it belongs to the packet, not the set.
FRONT = "PKT"

_NUMBER = re.compile(r"(?<![\w-])([GCSAPME]-\d+(?:\.\d+)*)"
                     r"(?:\s+to\s+([GCSAPME]-)?(\d+(?:\.\d+)*))?")


#: General sheets that index the whole set: what only they name is one line, not a row each.
INDEXES = ("general.notes",)

#: Sheets that name others as an index or a sample, not as somewhere to look.
_NOT_CITING = frozenset(EVERY_PACKET) - frozenset(INDEXES)


@dataclass(frozen=True)
class Bound:
    """One crew's packet on disk; ``index`` is a ``(number, title)`` row a page."""

    crew: Crew
    path: Path
    index: tuple[tuple[str, str], ...]


@dataclass(frozen=True)
class Citation:
    number: str
    title: str
    cited_on: tuple[str, ...]


@dataclass(frozen=True)
class LeftOut:
    """Drawings a crew could ask for and was not handed; no ``bubbles`` is the whole sheet."""

    number: str
    title: str
    bubbles: tuple[str, ...]
    why: str


def crew_levels(model: ResolvedModel, crew: Crew,
                packages: Mapping[str, Any]) -> tuple[str, ...]:
    """The plan levels ``crew`` works on, off its bid lines; every level when no line says."""
    found = {storey for trade in crew.trades if trade in packages
             for storey in packages[trade].storeys}
    levels = [(primary.tag, {s.tag for s in here}) for primary, here in model.plan.levels()]
    worked = tuple(tag for tag, here in levels if found & (here | {tag}))
    return worked or tuple(tag for tag, _here in levels)


def packet_views(index: Sequence[SheetSpec], trades: Iterable[str], levels: Collection[str],
                 named: Mapping[str, tuple[str, ...]],
                 unframed: Collection[str] = ()) -> frozenset[str]:
    """The views of ``index`` a crew of ``trades`` works from; ``views_for`` has the rest."""
    ids = list(dict.fromkeys(view.id for sheet in index for view in sheet.views))
    return frozenset((*EVERY_PACKET, *views_for(trades, ids, named, unframed),
                      *(view_id for view_id in ids for level in levels
                        if view_id == f"plan.{level}" or view_id.startswith(f"plan.{level}."))))


def packet_sheets(index: Sequence[SheetSpec], views: Collection[str]) -> list[SheetSpec]:
    """The sheets with any of ``views``, whole and in the set's order."""
    return [sheet for sheet in index if any(view.id in views for view in sheet.views)]


def is_cut(view_id: str) -> bool:
    """A section or a detail: what a site-page packet leaves out one by one."""
    return view_id.startswith(("section.", "detail."))


def left_out(index: Sequence[SheetSpec], views: Collection[str], unframed: Mapping[str, str],
             *, whole: bool) -> tuple[LeftOut, ...]:
    """What the framing rules (``unframed``, view -> why) took from a crew with ``views``;
    ``whole`` where only a whole sheet is ever left out."""
    here = {sheet.number for sheet in packet_sheets(index, views)}
    found = []
    for sheet in index:
        if whole and sheet.number in here:
            continue
        by_why: dict[str, list[str]] = {}
        for view in sheet.views:
            if view.id in unframed and view.id not in views:
                by_why.setdefault(unframed[view.id], []).append(view.bubble)
        found += [LeftOut(sheet.number, sheet.title,
                          tuple(bubbles) if sheet.number in here else (), why)
                  for why, bubbles in by_why.items()]
    return tuple(found)


def sheets_named(text: str, numbers: Collection[str]) -> set[str]:
    """The sheets of ``numbers`` that ``text`` refers to. ``S-101`` is S-101.1, S-101.2 …
    where the set has no plain S-101, and ``S-101 to S-103`` is everything between."""
    found: set[str] = set()
    for match in _NUMBER.finditer(text):
        first, letter, last = match.groups()
        if first in numbers:
            found.add(first)
        else:
            found.update(n for n in numbers if n.startswith(f"{first}."))
        if last is not None:
            low = sheet_sort_key(first)
            high = sheet_sort_key((letter or first.partition("-")[0] + "-") + last)
            found.update(n for n in numbers if low <= sheet_sort_key(n)
                         and sheet_sort_key(n)[:len(high)] <= high)
    return found


def not_citing(sheet: SheetSpec) -> bool:
    return any(view.id in _NOT_CITING for view in sheet.views)


def lists_open_items(texts: Iterable[str]) -> bool:
    """Whether a sheet lettered with ``texts`` has a table of its own open items."""
    return any(text.startswith("OPEN ITEMS ") for text in texts)


def cited_elsewhere(sheets: Sequence[SheetSpec], index: Sequence[SheetSpec],
                    cites: Mapping[str, Collection[str]]) -> tuple[Citation, ...]:
    """What ``sheets`` refer to and leave out. ``cites`` is sheet number -> numbers named."""
    here = {sheet.number for sheet in sheets}
    on: dict[str, list[str]] = {}
    for sheet in sheets:
        for number in cites.get(sheet.number, ()):
            if number not in here:
                on.setdefault(number, []).append(sheet.number)
    return tuple(Citation(sheet.number, sheet.title, tuple(on[sheet.number]))
                 for sheet in index if sheet.number in on)


def crew_checklist(checklist: PermitChecklist, trades: Iterable[str]) -> PermitChecklist:
    """``checklist`` narrowed to the lines that concern ``trades``."""
    mine = set(trades)
    return replace(checklist, items=tuple(
        item for item in checklist.items
        if (concerned := item_trades(item.check_ids)) is None or concerned & mine))
