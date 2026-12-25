"""Where each view of the set is drawn: view id -> bubble over sheet, ``3/A-501``.

A view keeps its id ("schedule.windows", "elevation.north", "detail.<key>") when a house moves
it to another sheet, so everything that points at a drawing asks here and nothing spells a
sheet number. Base numbers are settled before any scene is drawn, and a reference cites the
base sheet, never a continuation page: a schedule growing by a page cannot renumber the text
that decided its length.

While a set prints, ``set_view_index`` holds its index: a view the set leaves out reads as
``None`` and an id nothing answers to raises. Anywhere else ``view_index`` lays the house's full
set out (undrawn) and answers from that.
"""

from __future__ import annotations

import weakref
from collections.abc import Iterable, Iterator, Mapping
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from typehaus.emit.draw.callouts import sheet_sort_key

if TYPE_CHECKING:
    from typehaus.emit.draw.open_item_register import Register
    from typehaus.emit.draw.plan_series import PlanSet
    from typehaus.jurisdictions import JurisdictionProfile
    from typehaus.resolve.model import ResolvedModel

#: The sheet each one-of-a-kind view takes unless the house lays it out.
DEFAULT_SHEETS: dict[str, str] = {
    "general.cover": "G-001", "general.notes": "G-002", "general.symbols": "G-003",
    "general.energy": "G-004", "general.ventilation": "G-005", "general.open_items": "G-006",
    "site.plan": "C-101",
    "notes.structural": "S-001", "notes.specifications": "A-002",
    "foundation.plan": "S-100",
    "elevation.north": "A-201", "elevation.south": "A-202",
    "elevation.east": "A-203", "elevation.west": "A-204",
    "section.center": "A-301", "section.cross": "A-310", "section.garage": "A-315",
    "detail.guards": "A-606",
    "schedule.framing": "S-601", "schedule.hardware": "S-602", "schedule.engineering": "S-603",
    "schedule.fasteners": "S-604",
    "schedule.doors": "A-601", "schedule.windows": "A-602", "schedule.finishes": "A-603",
    "schedule.paint": "A-604", "schedule.stairs": "A-605", "schedule.casework": "A-607",
    "schedule.plumbing": "P-601", "schedule.ducts": "M-601", "schedule.duct_parts": "M-602",
    "schedule.panel": "E-601", "schedule.luminaires": "E-602", "schedule.data": "E-603",
    "schedule.grounding": "E-604", "schedule.labels": "E-605", "schedule.backup": "E-606",
}

#: The number a series starts from: one view per storey, roof, stair, slice or room group.
SERIES_SHEETS: dict[str, str] = {
    "framing": "S-101", "roof_framing": "S-102", "bracing": "S-103", "winder": "S-501",
    "section.stair": "A-320", "section.walls": "A-330",
    "plan": "A-101", "enlarged.bath": "A-401", "enlarged.mechanical": "A-402",
    "enlarged.plumbing": "P-401", "plumbing": "P-101", "drainage": "P-201",
    "hvac": "M-101", "electrical": "E-101", "lighting": "E-201",
}

#: Views a house may not have; asking for one is a question, not a mistake.
_OPTIONAL = frozenset(DEFAULT_SHEETS) | {"roof.plan"}


class UnknownViewError(LookupError):
    """A drawing or note refers to a view this house does not have."""


@dataclass(frozen=True)
class ViewRef:
    bubble: str
    sheet: str
    alone: bool = True  #: the sheet's only drawing, or a table, so its number is reference enough

    def __str__(self) -> str:
        return self.sheet if self.alone else f"{self.bubble}/{self.sheet}"


@dataclass(frozen=True)
class ViewIndex:
    #: Views this set prints, in sheet order.
    refs: Mapping[str, ViewRef]
    #: Every view of the house, printed here or not.
    known: frozenset[str] = frozenset()
    #: Every page of a view that runs past its sheet, ``S-602, S-602.1``.
    pages: Mapping[str, tuple[str, ...]] = field(default_factory=dict)
    #: The title of each sheet it prints.
    titles: Mapping[str, str] = field(default_factory=dict)
    #: The house's numbered open items, once ``open_item_sources`` has them.
    holds: Register | None = None
    #: Where its plans land (``plan_series``); ``placing`` once every sheet is numbered.
    plans: PlanSet | None = field(default=None, compare=False, repr=False)
    placing: bool = False
    #: The place the set is checked for (``place.drawn_place``).
    place: JurisdictionProfile | None = field(default=None, compare=False, repr=False)

    def ref(self, view_id: str) -> ViewRef | None:
        """Where ``view_id`` is drawn; ``None`` when this set leaves it out."""
        found = self.refs.get(view_id)
        if found is None and view_id not in self.known and view_id not in _OPTIONAL:
            raise UnknownViewError(f"the set refers to view {view_id!r}, which does not exist")
        return found

    def cite(self, *view_ids: str, sep: str = " / ") -> str:
        """The printed references, ``""`` when the set has none of them."""
        found = [str(ref) for view_id in view_ids if (ref := self.ref(view_id)) is not None]
        return sep.join(dict.fromkeys(found))

    def elsewhere(self, view_id: str, here: str) -> str:
        """``cite`` as a note of view ``here`` gives it: ``""`` when both are on one sheet."""
        there, own = self.ref(view_id), self.ref(here)
        return "" if there and own and there.sheet == own.sheet else self.cite(view_id)

    def where(self, view_id: str) -> str:
        """``cite``, or "the full set" for a view this set leaves out, "" for one the house
        does not have: a note may not send a reader nowhere, nor deny a sheet that exists."""
        return self.cite(view_id) or ("the full set" if view_id in self.known else "")

    def series(self, *families: str) -> str:
        """The sheets a family of views is on: ``S-101.1 to S-101.4``. A view drawn in parts is
        a family with its own id: ``series("foundation.plan")`` takes in the garage's."""
        return self.span(view_id for view_id in self.refs if any(
            view_id == family or view_id.startswith(f"{family}.") for family in families))

    def span(self, view_ids: Iterable[str]) -> str:
        """The sheets of several views, every one that exists and no other: ``A-101``,
        ``S-101.1 and S-101.2``, ``S-101.1 to S-101.3, S-102.2``."""
        return sheet_runs(
            {ref.sheet for view_id in view_ids if (ref := self.ref(view_id)) is not None},
            {ref.sheet for ref in self.refs.values()})

    def sheets(self, *selectors: str) -> tuple[str, ...]:
        """Every sheet ``selectors`` (view ids, or a prefix ending ``*``) print on."""
        return tuple(dict.fromkeys(
            number for view_id, ref in self.refs.items()
            if any(selects(selector, view_id) for selector in selectors)
            for number in self.pages.get(view_id, (ref.sheet,))))


def sheet_runs(wanted: Iterable[str], every: Iterable[str]) -> str:
    """``wanted`` out of ``every`` sheet of the set, three in a row as ``S-101.1 to S-101.3``."""
    wanted = set(wanted)
    runs: list[list[str]] = [[]]
    for number in sorted(every, key=sheet_sort_key):
        if number in wanted:
            runs[-1].append(number)
        elif runs[-1]:
            runs.append([])
    said = [text for run in runs
            for text in ([f"{run[0]} to {run[-1]}"] if len(run) > 2 else run)]
    return " and ".join(said) if len(wanted) == 2 else ", ".join(said)


def selects(selector: str, view_id: str) -> bool:
    if selector.endswith("*"):
        return view_id.startswith(selector[:-1])
    return view_id == selector


_ACTIVE: ContextVar[ViewIndex | None] = ContextVar("_ACTIVE", default=None)
#: ``id(model) -> (weakref, signature, index)``: a section asks once per callout.
_HOUSES: dict[int, tuple[weakref.ref, tuple, ViewIndex]] = {}


@contextmanager
def set_view_index(index: ViewIndex) -> Iterator[None]:
    """Resolve every reference in this block against the set being printed."""
    token = _ACTIVE.set(index)
    try:
        yield
    finally:
        _ACTIVE.reset(token)


def printed_index() -> ViewIndex | None:
    """The index of the set being printed, ``None`` outside a print."""
    return _ACTIVE.get()


def view_index(model: ResolvedModel) -> ViewIndex:
    """The set being printed, else where this house's full set draws each view."""
    active = _ACTIVE.get()
    if active is not None:
        return active
    if getattr(getattr(model, "plan", None), "levels", None) is None:  # a stand-in model
        return ViewIndex(refs={v: ViewRef("1", n) for v, n in DEFAULT_SHEETS.items()})
    signature = tuple(len(getattr(model, name, ()) or ())
                      for name in ("walls", "solids", "junctions", "conditions"))
    hit = _HOUSES.get(id(model))
    if hit is not None and hit[0]() is model and hit[1] == signature:
        return hit[2]
    from typehaus.emit.draw.house_layout import index_of
    from typehaus.emit.draw.sheets import house_sheets

    sheets = house_sheets(model)
    index = index_of(sheets, sheets)
    if hit is None or hit[0]() is not model:
        weakref.finalize(model, _HOUSES.pop, id(model), None)
    _HOUSES[id(model)] = (weakref.ref(model), signature, index)
    return index
