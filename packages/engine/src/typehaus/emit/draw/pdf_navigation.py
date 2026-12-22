"""Bookmarks, page labels and sheet links for a printed set, added after it is composed.

A drawing registers a link while it letters the reference::

    add_link("A-102", (x0, y0, x1, y1), "A-501")   # paper inches, lower-left origin

``sheet`` is the page being drawn, ``target`` a sheet number; both as the index spells them.
Coordinates are the composed (24x36) sheet's: :func:`add_navigation` follows them onto a
reduced page. Outside :func:`collect_links` the call does nothing, so a drawing never has to
know whether a PDF is being written, and a target this set does not print is dropped.
"""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from pathlib import Path

#: NCS discipline letters, as the cover's index and the PDF outline group them.
DISCIPLINES = {"G": "General", "C": "Site", "S": "Structural", "A": "Architectural",
               "P": "Plumbing", "M": "Mechanical", "E": "Electrical",
               "PKT": "Trade packet"}


def discipline(number: str) -> str:
    letter = number.partition("-")[0].partition(".")[0]
    return DISCIPLINES.get(letter, letter)


@dataclass(frozen=True)
class SheetLink:
    sheet: str                                #: the page the reference is drawn on
    rect: tuple[float, float, float, float]   #: composed paper inches
    target: str                               #: the sheet it opens


_LINKS: ContextVar[list[SheetLink] | None] = ContextVar("_LINKS", default=None)


@contextmanager
def collect_links() -> Iterator[list[SheetLink]]:
    """Gather every :func:`add_link` made while composing a set."""
    links: list[SheetLink] = []
    token = _LINKS.set(links)
    try:
        yield links
    finally:
        _LINKS.reset(token)


def add_link(sheet: str, rect: tuple[float, float, float, float], target: str) -> None:
    """Make ``rect`` on ``sheet`` open ``target``."""
    links = _LINKS.get()
    if links is not None:
        links.append(SheetLink(sheet, rect, target))


def add_navigation(path: Path, index: Sequence[tuple[str, str]], links: Sequence[SheetLink],
                   composed: tuple[float, float], title: str = "") -> Path:
    """Outline, page labels and links for the set at ``path``, one page per ``index`` row.

    ``composed`` is the paper the sheets were laid out on; each page's own size gives the
    reduction ``pdf_reduce`` applied (uniform, centred).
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

    for link in links:
        if link.sheet not in page_of or link.target not in page_of:
            continue
        box = writer.pages[page_of[link.sheet]].mediabox
        w, h = float(box.width), float(box.height)
        cw, ch = composed if (composed[0] >= composed[1]) == (w >= h) else composed[::-1]
        k = min(w / cw, h / ch)
        ox, oy = (w - cw * k) / 2.0, (h - ch * k) / 2.0
        rect = tuple(o + v * k for o, v in zip((ox, oy, ox, oy), link.rect, strict=True))
        writer.add_annotation(page_of[link.sheet], Link(
            rect=rect, border=[0, 0, 0], target_page_index=page_of[link.target],
            fit=Fit.fit()))
    if title:
        writer.add_metadata({"/Title": title})
    with path.open("wb") as handle:
        writer.write(handle)
    return path
