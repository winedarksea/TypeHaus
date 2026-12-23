"""Bookmarks, page labels and sheet links for a printed set, added after it is composed.

A drawing registers a link while it letters the reference::

    add_link("A-102", (x0, y0, x1, y1), "A-501")   # paper inches, lower-left origin

``sheet`` is the page being drawn, ``target`` a sheet number; both as the index spells them.
A reference written in words needs no call: ``sheet_references`` finds those as the page is
saved. A drawing that shares its sheet says where it stands (:func:`add_place`), so ``3/A-501``
opens on it. Coordinates are the composed (24x36) sheet's: :func:`add_navigation` follows them
onto a reduced page. Outside :func:`collect_links` the calls do nothing, so a drawing never has
to know whether a PDF is being written.
"""

from __future__ import annotations

import logging
from collections.abc import Collection, Iterable, Iterator, Mapping, Sequence
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from pathlib import Path

from typehaus.emit.draw.print_report import report
from typehaus.emit.draw.reading_route import FIRST_LOOK, Stop
from typehaus.emit.draw.view_index import DEFAULT_SHEETS, SERIES_SHEETS

_LOG = logging.getLogger(__name__)

Rect = tuple[float, float, float, float]

#: Discipline letters in the order the set is bound: what the house is, then how it stands up.
#: The cover's index and the PDF outline group by them.
DISCIPLINES = {"G": "General", "C": "Site", "A": "Architectural", "S": "Structural",
               "P": "Plumbing", "M": "Mechanical", "E": "Electrical",
               "PKT": "Trade packet", "TASK": "By task"}


def discipline(number: str) -> str:
    letter = number.partition("-")[0].partition(".")[0]
    return DISCIPLINES.get(letter, letter)


#: The number series this engine draws, ``S-1`` for S-1xx. Letters and three digits outside them
#: that name no sheet are a product's (a G-209 shackle), not a lost reference.
_DRAWN_SERIES = frozenset(n[:3] for n in (*DEFAULT_SHEETS.values(), *SERIES_SHEETS.values(),
                                          "A-501"))
_ROUND_IN = 0.25   #: paper shown round a drawing a link opens on


@dataclass(frozen=True)
class SheetLink:
    sheet: str         #: the page the reference is drawn on
    rect: Rect         #: composed paper inches
    target: str        #: the sheet it opens
    bubble: str = ""   #: the drawing on that sheet, "" for the whole sheet

    @property
    def words(self) -> str:
        return f"{self.bubble}/{self.target}" if self.bubble else self.target


@dataclass(frozen=True)
class ViewPlace:
    """Where drawing ``bubble`` of sheet ``number`` stands: on the page ``sheet``."""

    sheet: str
    number: str
    bubble: str
    rect: Rect


Mark = SheetLink | ViewPlace
_LINKS: ContextVar[list[Mark] | None] = ContextVar("_LINKS", default=None)


@contextmanager
def collect_links() -> Iterator[list[Mark]]:
    """Gather every :func:`add_link` and :func:`add_place` made while composing a set."""
    links: list[Mark] = []
    token = _LINKS.set(links)
    try:
        yield links
    finally:
        _LINKS.reset(token)


def collected_links() -> list[Mark] | None:
    """The list being gathered, ``None`` when nobody wants one."""
    return _LINKS.get()


def add_link(sheet: str, rect: Rect, target: str, bubble: str = "") -> None:
    """Make ``rect`` on ``sheet`` open ``target``, at its drawing ``bubble`` if one is named."""
    links = _LINKS.get()
    if links is not None:
        links.append(SheetLink(sheet, rect, target, bubble))


def add_place(sheet: str, bubble: str, rect: Rect, number: str = "") -> None:
    """``rect`` of the page ``sheet`` holds drawing ``bubble`` of sheet ``number`` (the page's
    own unless it is a field page)."""
    links = _LINKS.get()
    if links is not None:
        links.append(ViewPlace(sheet, number or sheet, bubble, rect))


def _places(links: Iterable[Mark]) -> dict[tuple[str, str], ViewPlace]:
    found: dict[tuple[str, str], ViewPlace] = {}
    for mark in links:
        if isinstance(mark, ViewPlace):
            found.setdefault((mark.number, mark.bubble), mark)
    return found


def report_dead_references(numbers: Collection[str]) -> None:
    """Record every reference drawn so far that names no sheet of ``numbers``, or no drawing on
    the sheet it does name."""
    links = _LINKS.get() or []
    places = _places(links)
    lettered = {number for number, _bubble in places}
    series = _DRAWN_SERIES | {number[:3] for number in numbers}
    for link in links:
        if not isinstance(link, SheetLink):
            continue
        if link.target not in numbers:
            if link.target[:3] not in series:
                continue
            why = "no such sheet in this set"
        elif link.bubble and link.target in lettered \
                and (link.target, link.bubble) not in places:
            why = "no drawing of that number on the sheet"
        else:
            continue
        report(_LOG, "reference", link.words, why, "%s refers to %s: %s", link.sheet,
               link.words, why, sheet=link.sheet, crop=link.rect)


def add_navigation(path: Path, index: Sequence[tuple[str, str]], links: Sequence[Mark],
                   composed: tuple[float, float], title: str = "",
                   opens: Mapping[str, str] | None = None,
                   route: Sequence[Stop] = ()) -> Path:
    """Outline, page labels and links for the set at ``path``, one page per ``index`` row.
    ``route`` is the sheets to read first, a bookmark group ahead of the disciplines.

    ``composed`` is the paper the sheets were laid out on; each page's own size gives the
    reduction ``pdf_reduce`` applied (uniform, centred). ``opens`` gives the page of a sheet
    whose pages go by other names (the field set). A target with no page here is left alone.
    """
    from pypdf import PdfWriter
    from pypdf.annotations import Link
    from pypdf.generic import (
        ArrayObject,
        DictionaryObject,
        Fit,
        NameObject,
        NumberObject,
        TextStringObject,
    )

    writer = PdfWriter(clone_from=path)
    if len(writer.pages) != len(index):
        raise ValueError(f"{path.name}: {len(writer.pages)} pages for {len(index)} sheets")
    page_of = {number: page for page, (number, _) in enumerate(index)}

    opens, places = opens or {}, _places(links)

    parent = None
    for ordinal, stop in enumerate(route, start=1):
        place = places.get((stop.number, stop.bubble)) if stop.bubble else None
        page = page_of.get(place.sheet if place else opens.get(stop.number, stop.number))
        if page is not None:
            parent = parent or writer.add_outline_item(FIRST_LOOK, page)
            writer.add_outline_item(f"{ordinal}  {stop.number}  {stop.title}", page,
                                    parent=parent)
    parent = None
    group = ""
    for page, (number, name) in enumerate(index):
        if discipline(number) != group:
            group = discipline(number)
            parent = writer.add_outline_item(group, page)
        writer.add_outline_item(f"{number}  {name}", page, parent=parent)
    writer.page_mode = "/UseOutlines"

    # One label range per page: the sheet number itself, as a prefix with no counter.
    ranges = ArrayObject()
    for page, (number, _) in enumerate(index):
        ranges.append(NumberObject(page))
        ranges.append(DictionaryObject({NameObject("/P"): TextStringObject(number)}))
    writer.root_object[NameObject("/PageLabels")] = DictionaryObject(
        {NameObject("/Nums"): ranges})

    def on_page(page: int, rect: Rect) -> Rect:
        box = writer.pages[page].mediabox
        w, h = float(box.width), float(box.height)
        cw, ch = composed if (composed[0] >= composed[1]) == (w >= h) else composed[::-1]
        k = min(w / cw, h / ch)
        ox, oy = (w - cw * k) / 2.0, (h - ch * k) / 2.0
        return ox + rect[0] * k, oy + rect[1] * k, ox + rect[2] * k, oy + rect[3] * k

    for link in links:
        if not isinstance(link, SheetLink) or link.sheet not in page_of:
            continue
        place = places.get((link.target, link.bubble))
        there = page_of.get(place.sheet if place else opens.get(link.target, link.target))
        here = page_of[link.sheet]
        if there is None or (there == here and place is None):
            continue
        fit = Fit.fit()
        if place is not None:
            x0, y0, x1, y1 = place.rect
            u0, v0, u1, v1 = on_page(there, (x0 - _ROUND_IN, y0 - _ROUND_IN, x1 + _ROUND_IN,
                                             y1 + _ROUND_IN))
            fit = Fit.fit_rectangle(left=u0, bottom=v0, right=u1, top=v1)
        writer.add_annotation(here, Link(rect=on_page(here, link.rect), border=[0, 0, 0],
                                         target_page_index=there, fit=fit))
    if title:
        writer.add_metadata({"/Title": title})
    with path.open("wb") as handle:
        writer.write(handle)
    return path
