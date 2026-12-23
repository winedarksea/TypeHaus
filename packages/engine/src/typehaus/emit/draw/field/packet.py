"""A crew's packet as site pages: its sheets on 11x17 behind a front page of their own.

Each sheet any packet wants is laid out and drawn once. A page's signs (``signs``) are the
crew's, so they go on when the packet is bound.
"""

from __future__ import annotations

from collections.abc import Callable, Collection, Mapping, Sequence
from dataclasses import dataclass
from functools import partial
from io import BytesIO
from pathlib import Path
from typing import TYPE_CHECKING, Any

from typehaus.emit.draw.field.front import PACKET_TITLE, head_lines, index_block, task_block
from typehaus.emit.draw.field.overview import draw_tags
from typehaus.emit.draw.field.pages import FieldPage, FieldSheet
from typehaus.emit.draw.field.signs import InPacket, SignRoom, sign_page
from typehaus.emit.draw.field.strip import STRIP_IN
from typehaus.emit.draw.field.write import (
    draw_sheet_pages,
    folded,
    index_of,
    on_page,
    plan_cover,
    plan_sheets,
    plan_task_pages,
)
from typehaus.emit.draw.packet import (
    FRONT,
    Bound,
    is_cut,
    lists_open_items,
    not_citing,
    sheets_named,
)
from typehaus.emit.draw.packet_front import FrontPage, cited_block, items_block
from typehaus.emit.draw.paper import LEDGER
from typehaus.emit.draw.pdf_navigation import (
    Mark,
    SheetLink,
    ViewPlace,
    add_navigation,
    collect_links,
    report_dead_references,
)
from typehaus.emit.draw.save_sheet import read_sheets, sheet_texts
from typehaus.emit.draw.schedules.paged_tables import Area, paginate
from typehaus.emit.draw.sheet_geometry import (
    content_box,
    review_stamp_for,
    set_review_stamp,
    set_title_strip,
)
from typehaus.emit.draw.sheet_spec import SheetSpec

if TYPE_CHECKING:
    from typehaus.resolve.model import ResolvedModel
    from typehaus.takeoff.crews import Crew

_META = {"CreationDate": None}   #: no clock in the file
_HEAD_GAP_IN = 0.15
_ABSENT = "Not in packet"
_NOTE = ("Drawings print at the sheet's own scale on 11x17 paper. A drawing bigger than a page is "
         "cut at match lines; the small plan at the foot of the page shows which part it is.")

#: ``(crew, sheet number -> the sheets it names, sheets with open items) -> its front page``.
MakeFront = Callable[["Crew", Mapping[str, frozenset[str]], Collection[str]], FrontPage]


@dataclass(frozen=True)
class _Drawn:
    """Sheets drawn without their signs, by sheet number; rooms and names by page label."""

    pdf: Mapping[str, bytes]
    rooms: Mapping[str, SignRoom]
    names: Mapping[str, frozenset[str]]
    open_on: frozenset[str]     #: sheets that list open items of their own
    links: tuple[Mark, ...]


def write_field_packets(model: ResolvedModel, index: Sequence[SheetSpec],
                        chosen: Sequence[tuple[Crew, Sequence[SheetSpec]]],
                        views: Mapping[str, Collection[str]], make: MakeFront,
                        folder: Path, preferences: Any) -> list[Bound]:
    """One PDF per crew. ``index`` is the full set's; ``chosen`` the sheets each crew gets of
    it, ``views`` its drawings by crew key: a page of other sections and details stays out."""
    wanted = {sheet.number for _crew, sheets in chosen for sheet in sheets}
    specs = [spec for spec in index if spec.number in wanted]
    stamp, contents = review_stamp_for(preferences), {}
    planned, cover = plan_sheets(specs, model, stamp, contents)
    planned = [sheet for sheet in planned if sheet.pages]
    called = {trade for crew, _sheets in chosen for trade in crew.trades}
    tasks = [task for task in plan_task_pages(index, model, stamp, contents)
             if called & task.trades]
    numbers = frozenset(spec.number for spec in index)
    drawn = _draw(model, [*tasks, *planned], {spec.number: spec for spec in specs}
                  | {task.number: index[0] for task in tasks}, numbers)
    out = []
    for crew, sheets in chosen:
        numbered = {sheet.number for sheet in sheets}
        mine = {sheet.number: _pages(sheet, views[crew.key]) for sheet in planned
                if sheet.number in numbered}
        ours = [task for task in tasks if task.trades & set(crew.trades)]
        mine |= {task.number: tuple(range(len(task.pages))) for task in ours}
        cites = {sheet.number: frozenset().union(*(
            drawn.names[sheet.label(page)] for page in mine[sheet.number]))
            for sheet in (*ours, *planned) if sheet.number in mine}
        packet = _Packet(model, make(crew, cites, drawn.open_on),
                         [s for s in (*ours, *planned) if mine.get(s.number)], mine, index,
                         cover)
        path = folder / f"{crew.key}_field.pdf"
        out.append(Bound(crew, path, packet.bind(drawn, path, numbers)))
    return out


def _pages(sheet: FieldSheet, views: Collection[str]) -> tuple[int, ...]:
    """The pages of ``sheet`` for a crew with ``views``."""
    def wanted(page: FieldPage) -> bool:
        ids = [drawing.id for drawing, _cell in page.drawings]
        ids += [page.part[0].id] if page.part is not None else []
        return not ids or any(not is_cut(view) or view in views for view in ids)

    return tuple(i for i, page in enumerate(sheet.pages) if wanted(page))


def _draw(model: ResolvedModel, sheets: Sequence[FieldSheet], specs: Mapping[str, SheetSpec],
          numbers: frozenset[str]) -> _Drawn:
    from matplotlib.backends.backend_pdf import PdfPages

    named: dict[str, frozenset[str]] = {}
    open_on: set[str] = set()

    def read(label: str, fig: Any) -> None:
        texts = sheet_texts(fig)
        named[label] = frozenset().union(*(sheets_named(text, numbers) for text in texts))
        if lists_open_items(texts):
            open_on.add(label.split(" - ")[0])

    pdfs, rooms = {}, {}
    with collect_links() as links, read_sheets(read):
        for sheet in sheets:
            spec, target = specs.get(sheet.number), BytesIO()
            with PdfPages(target, metadata=_META) as pdf:
                found = draw_sheet_pages(pdf, model, sheet, index_of(spec) if spec else None,
                                         FRONT, signs=False)
            pdfs[sheet.number] = target.getvalue()
            for page, room in enumerate(found):
                rooms[sheet.label(page)] = room
                if spec is None or not_citing(spec):   # it names sheets as an index does
                    named[sheet.label(page)] = frozenset()
        labels = {sheet.label(page) for sheet in sheets for page in range(len(sheet.pages))}
        report_dead_references({*numbers, *labels, FRONT})
    return _Drawn(pdfs, rooms, named, frozenset(open_on), tuple(links))


@dataclass(frozen=True)
class _Packet:
    model: ResolvedModel
    front: FrontPage
    sheets: Sequence[FieldSheet]
    mine: Mapping[str, tuple[int, ...]]     #: sheet number -> its pages that are the crew's
    index: Sequence[SheetSpec]
    cover: tuple[int, SheetSpec, tuple[str, ...]] | None

    def _of(self, sheet: FieldSheet) -> Sequence[int]:
        return self.mine.get(sheet.number) or range(len(sheet.pages))

    def _opening(self) -> list[FieldSheet]:
        """The front page and the cover, each with the page every sheet opens on."""
        ahead, tables = 1, 1
        while True:
            cover = [self._cover(ahead + 1)] if self.cover is not None else []
            front = self._front([*cover, *self.sheets], ahead)
            if len(front.pages) == ahead or tables > 5:
                return [front, *cover]
            ahead, tables = len(front.pages), tables + 1

    def _cover(self, first: int) -> FieldSheet:
        assert self.cover is not None
        _at, spec, also = self.cover
        here = {sheet.number: len(self._of(sheet)) for sheet in self.sheets}
        rest = [(", ".join((s.number, *more)), s.title, here.get(s.number, 0))
                for s, more in folded(self.index) if s.number != spec.number]
        return plan_cover(spec, also, rest, first=first, column="Packet page", absent=_ABSENT,
                          tasks=[sheet for sheet in self.sheets if sheet.parents],
                          listed=False)   # the front page lists them

    def _front(self, sheets: Sequence[FieldSheet], ahead: int) -> FieldSheet:
        rows, at = [], ahead + 1
        tasks = [sheet for sheet in sheets if sheet.parents]
        by_task = task_block(tasks, ahead + 1 + sum(
            len(self._of(sheet)) for sheet in sheets[:1] if tasks and not sheet.parents),
            "Packet page")
        for sheet in sheets:
            if sheet.parents:
                at += len(sheet.pages)
                continue
            last = at + len(self._of(sheet)) - 1
            rows.append((", ".join((sheet.number, *sheet.also)), sheet.title,
                         f"{at} to {last}" if last > at else str(at)))
            at = last + 1
        crew, said = self.front.crew, []
        if self.front.scope and " + ".join(self.front.scope) != crew.title:
            said.append(f"Trades: {', '.join(self.front.scope)}")
        heading = (crew.title, *said, *([crew.note] if crew.note else []), _NOTE)
        blocks = [*by_task, index_block(rows, PACKET_TITLE, "Packet page"), items_block(self.front),
                  cited_block(self.front)]
        with set_title_strip(STRIP_IN), set_review_stamp(None):
            x0, y0, x1, y1 = content_box(LEDGER)
            top = y1 - head_lines(None, heading, x0, y1, x1 - x0) - _HEAD_GAP_IN
            pages = paginate(blocks, LEDGER, [Area(x0, y0, x1, top)], level=False)
        return FieldSheet(FRONT, f"Trade packet: {crew.title}", tuple(
            FieldPage(pieces=tuple(pieces), heading=heading if n == 0 else (),
                      goes_on=n < len(pages) - 1) for n, pieces in enumerate(pages)))

    def bind(self, drawn: _Drawn, path: Path, numbers: frozenset[str],
             ) -> tuple[tuple[str, str], ...]:
        """The packet at ``path``; a ``(page label, title)`` row a page."""
        from matplotlib.backends.backend_pdf import PdfPages
        from pypdf import PdfReader, PdfWriter

        opening = self._opening()
        spec = self.cover[1] if self.cover is not None else self.index[0]
        head = _draw(self.model, opening, {FRONT: spec, spec.number: spec}, numbers)
        sheets = [*opening, *self.sheets]
        held = {number for sheet in sheets for number in (sheet.number, *sheet.also)}
        rows = tuple((sheet.label(page), sheet.title) for sheet in sheets
                     for page in self._of(sheet))
        numbered = {label: page for page, (label, _title) in enumerate(rows, start=1)}
        gone = _gone(drawn.links, {label for label, _title in rows}, held)
        over = BytesIO()
        order = [s.number for s in self.index]
        with (on_page(index_of(spec)), collect_links() as links,
              PdfPages(over, metadata=_META) as pdf):
            at = 0
            for sheet in sheets:
                source = head if sheet.number in head.pdf else drawn
                for i in self._of(sheet):
                    at, label = at + 1, sheet.label(i)
                    absent = sorted(source.names[label] - held, key=order.index)
                    absent += sorted({link.words for link in gone if link.sheet == label})
                    sign_page(pdf, self.model, source.rooms[label], sheet.number, label,
                              InPacket(at, len(rows), held, absent),
                              partial(draw_tags, sheet=sheet, index=i, packet=numbered))
        writer = PdfWriter()
        signs = iter(PdfReader(over).pages)
        for sheet in sheets:
            data = (head if sheet.number in head.pdf else drawn).pdf[sheet.number]
            pages = PdfReader(BytesIO(data)).pages
            for i in self._of(sheet):
                bound = writer.add_page(pages[i])
                # The composer's own empty list: merged below it would be one list for every page.
                bound.pop("/Annots", None)
                bound.merge_page(next(signs))
                bound.compress_content_streams()
        writer.compress_identical_objects()
        writer.write(path)
        add_navigation(path, rows, [
            *head.links, *links, *(link for link in drawn.links if link not in gone)], LEDGER,
                       title=f"{self.model.plan.project.name}, trade packet: "
                             f"{self.front.crew.title}, site pages",
                       opens={number: sheet.label(self._of(sheet)[0]) for sheet in sheets
                              for number in (sheet.number, *sheet.also)})
        return rows


def _gone(links: Sequence[Mark], labels: Collection[str], held: Collection[str],
          ) -> list[SheetLink]:
    """References to a drawing of a sheet the packet has, on a page of it that it has not."""
    places = {(mark.number, mark.bubble): mark.sheet for mark in links
              if isinstance(mark, ViewPlace) and mark.number in held}
    return [link for link in links if isinstance(link, SheetLink) and link.sheet in labels
            and (at := places.get((link.target, link.bubble))) is not None and at not in labels]
