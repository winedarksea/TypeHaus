"""Where each view of the set is drawn: view id -> bubble over sheet, ``3/A-501``.

A view keeps its id ("schedule.windows", "elevation.north", "detail.<key>") when a house moves
it to another sheet, so everything that points at a drawing asks here and nothing spells a
sheet number. Base numbers are settled before any scene is drawn, and a reference cites the
base sheet, never a continuation page: a schedule growing by a page cannot renumber the text
that decided its length.

While a set prints, ``set_view_index`` holds its index: a view the set leaves out reads as
``None`` and an id nothing answers to raises. Anywhere else ``view_index`` works out where the
house's full set would put it.
"""

from __future__ import annotations

import weakref
from collections.abc import Iterable, Iterator, Mapping
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from typehaus.checks.print_layout import SheetLayout
    from typehaus.resolve.model import ResolvedModel

#: The sheet each one-of-a-kind view takes unless the house lays it out.
DEFAULT_SHEETS: dict[str, str] = {
    "general.cover": "G-001", "general.notes": "G-002", "general.symbols": "G-003",
    "general.energy": "G-004", "general.ventilation": "G-005",
    "site.plan": "C-101",
    "notes.structural": "S-001", "notes.specifications": "A-002",
    "foundation.plan": "S-100",
    "elevation.north": "A-201", "elevation.south": "A-202",
    "elevation.east": "A-203", "elevation.west": "A-204",
    "section.center": "A-301", "detail.guards": "A-606",
    "schedule.framing": "S-601", "schedule.hardware": "S-602", "schedule.engineering": "S-603",
    "schedule.doors": "A-601", "schedule.windows": "A-602", "schedule.finishes": "A-603",
    "schedule.paint": "A-604", "schedule.stairs": "A-605", "schedule.casework": "A-607",
    "schedule.plumbing": "P-601", "schedule.ducts": "M-601",
    "schedule.panel": "E-601", "schedule.luminaires": "E-602", "schedule.data": "E-603",
    "schedule.grounding": "E-604", "schedule.labels": "E-605",
}

#: The number a series starts from: one view per storey, roof, stair, slice or room group.
SERIES_SHEETS: dict[str, str] = {
    "framing": "S-101", "roof_framing": "S-102", "bracing": "S-103", "winder": "S-501",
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
    alone: bool = True  #: the sheet's only view, so its number is reference enough

    def __str__(self) -> str:
        return self.sheet if self.alone else f"{self.bubble}/{self.sheet}"


@dataclass(frozen=True)
class ViewIndex:
    #: Views this set prints, in sheet order.
    refs: Mapping[str, ViewRef]
    #: Every view of the house, printed here or not.
    known: frozenset[str] = frozenset()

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

    def where(self, view_id: str) -> str:
        """``cite``, or "the full set" for a view this set leaves out, "" for one the house
        does not have: a note may not send a reader nowhere, nor deny a sheet that exists."""
        return self.cite(view_id) or ("the full set" if view_id in self.known else "")

    def series(self, *families: str) -> str:
        """The sheets a family of views is on: ``S-101`` for S-101.1 .. S-101.4."""
        numbers = dict.fromkeys(
            ref.sheet for view_id, ref in self.refs.items()
            if any(view_id.startswith(f"{family}.") for family in families))
        heads = list(dict.fromkeys(n.partition(".")[0] for n in numbers))
        if len(numbers) == 1:
            return next(iter(numbers))
        return ", ".join(heads) if len(heads) < 3 else f"{heads[0]} to {heads[-1]}"

    def sheets(self, *selectors: str) -> tuple[str, ...]:
        """Base sheets holding ``selectors``: view ids, or a prefix ending ``*``."""
        return tuple(dict.fromkeys(
            ref.sheet for view_id, ref in self.refs.items()
            if any(selects(selector, view_id) for selector in selectors)))


def selects(selector: str, view_id: str) -> bool:
    if selector.endswith("*"):
        return view_id.startswith(selector[:-1])
    return view_id == selector


@dataclass(frozen=True)
class _HouseIndex(ViewIndex):
    """The full set's numbering without building the set: the defaults, the house's layout
    over them, and the details and sections numbered on first use."""

    model: Any = None
    layout: tuple[SheetLayout, ...] = ()
    _derived: dict[str, ViewRef] = field(default_factory=dict)

    def ref(self, view_id: str) -> ViewRef | None:
        found = self.refs.get(view_id)
        if found is not None:
            return found
        if not self._derived:
            self._derived.update(_details_and_sections(self.model, self.refs))
        found = self._derived.get(view_id)
        if found is None and view_id not in _OPTIONAL:
            raise UnknownViewError(f"no view {view_id!r} in this house")
        return found

    def series(self, *families: str) -> str:
        placed = super().series(*families)
        return placed or ", ".join(SERIES_SHEETS[f] for f in families if f in SERIES_SHEETS)


def _details_and_sections(model, placed: Mapping[str, ViewRef]) -> dict[str, ViewRef]:
    from typehaus.emit.draw.callouts import (
        authored_detail_sheets,
        callout_label,
        detail_pages,
        detail_view_id,
    )

    out = {f"detail.{item.tag}": ViewRef("1", number)
           for number, item in authored_detail_sheets(model)}
    for page in detail_pages(model, listed=frozenset(placed)):
        for number, item in page.cells:
            out[detail_view_id(item)] = ViewRef(callout_label(number)[0], page.sheet, alone=False)
    base = DEFAULT_SHEETS["section.center"]
    sections = [s for s in model.plan.elements_of_kind("Slice") if s.kind.value == "section"]
    out.update({f"section.{item.tag}": ViewRef("1", f"{base}.{i}")
                for i, item in enumerate(sections, start=1)})
    return out


def layout_refs(layout: Iterable[SheetLayout]) -> dict[str, ViewRef]:
    return {view_id: ViewRef(str(i), sheet.number, alone=len(sheet.views) == 1)
            for sheet in layout for i, (view_id, _scale) in enumerate(sheet.views, start=1)}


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
    root = getattr(getattr(model, "plan", None), "source_root", None)
    layout = _house_layout(root)
    signature = (layout, *(len(getattr(model, name, ()) or ())
                           for name in ("walls", "solids", "junctions", "conditions")))
    hit = _HOUSES.get(id(model))
    if hit is not None and hit[0]() is model and hit[1] == signature:
        return hit[2]
    refs = {view_id: ViewRef("1", number) for view_id, number in DEFAULT_SHEETS.items()}
    index = _HouseIndex(refs={**refs, **layout_refs(layout)}, model=model, layout=layout)
    try:
        key, ref = id(model), weakref.ref(model)
    except TypeError:  # a stand-in model
        return index
    weakref.finalize(model, _HOUSES.pop, key, None)
    _HOUSES[key] = (ref, signature, index)
    return index


def _house_layout(root) -> tuple[SheetLayout, ...]:
    if not root:
        return ()
    from typehaus.checks.run import load_preferences

    return load_preferences(Path(root)).print_options.sheets
