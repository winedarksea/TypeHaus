"""``out/packets/<crew>.pdf``: chosen sheets of the full set behind a front page. The same
sheets as site pages are ``field.packet``'s.

Every sheet any packet wants is drawn once, as its own one-page PDF, by the set's composer;
a packet is those pages in the set's order. Drawing is also when a sheet's references are
read, off the lettering itself, so the front page can list what a packet leaves out.
"""

from __future__ import annotations

from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from typing import TYPE_CHECKING, Any

from typehaus.emit.draw.issue_status import open_items
from typehaus.emit.draw.packet import (
    FRONT,
    INDEXES,
    Bound,
    cited_elsewhere,
    crew_checklist,
    crew_levels,
    left_out,
    lists_open_items,
    not_citing,
    packet_sheets,
    packet_views,
    sheets_named,
)
from typehaus.emit.draw.packet_front import FrontPage, write_front
from typehaus.emit.draw.paper import composed_paper
from typehaus.emit.draw.pdf_navigation import (
    Mark,
    add_navigation,
    collect_links,
    report_dead_references,
)
from typehaus.emit.draw.pdf_reduce import reduce_pdf
from typehaus.emit.draw.save_sheet import read_sheets, sheet_texts
from typehaus.emit.draw.schedules.paged_tables import continuation_number
from typehaus.emit.draw.sheet_geometry import review_stamp_for, set_review_stamp
from typehaus.emit.draw.sheet_manifest import IndexEntry, index_entry
from typehaus.emit.draw.sheet_spec import SheetSpec
from typehaus.emit.draw.sheet_writer import recorded_scales, set_paper, set_seal_block
from typehaus.emit.draw.title_block import seal_block_for
from typehaus.takeoff.framing_views import framing_left_out
from typehaus.takeoff.trade_sheets import detail_trades, item_trades
from typehaus.vocabulary.trades import TRADE_LABELS

if TYPE_CHECKING:
    from typehaus.checks.permit import PermitChecklist
    from typehaus.resolve.model import ResolvedModel
    from typehaus.takeoff.crews import Crew

#: No clock in the file: two prints of one model on one day are the same bytes.
_META = {"CreationDate": None}


@dataclass(frozen=True)
class Drawn:
    """The pages drawn for a run of packets, by sheet number."""

    pages: Mapping[str, bytes]
    cites: Mapping[str, frozenset[str]]
    links: tuple[Mark, ...]
    entries: Mapping[str, IndexEntry]
    open_on: frozenset[str] = frozenset()   #: those that list open items of their own


def write_packets(model: ResolvedModel, index: Sequence[SheetSpec], crews: Sequence[Crew],
                  packages: Mapping[str, Any], folder: Path, *, suffix: str, preferences: Any,
                  profile: Any, checklist: PermitChecklist, paper: tuple[float, float],
                  house_dir: Path, field: bool = False) -> list[Bound]:
    """One PDF per crew, or its site pages (``field``). The caller has set the issue status;
    ``index`` is the full set's."""
    named = detail_trades(model)
    unframed = framing_left_out(model, [view.id for sheet in index for view in sheet.views], named)
    views = {crew.key: packet_views(index, crew.trades, crew_levels(model, crew, packages), named,
                                    unframed) for crew in crews}
    chosen = [(crew, packet_sheets(index, views[crew.key])) for crew in crews]
    folder.mkdir(parents=True, exist_ok=True)

    def front(crew: Crew, cites: Mapping[str, Collection[str]],
              open_on: Collection[str]) -> FrontPage:
        sheets = dict((c.key, s) for c, s in chosen)[crew.key]
        return FrontPage(
            crew=crew, scope=tuple(TRADE_LABELS.get(t, t) for t in crew.trades),
            sheets=tuple((s.number, s.title) for s in sheets),
            cited=cited_elsewhere(sheets, index, cites),
            indexes=tuple(s.number for s in sheets
                          if any(view.id in INDEXES for view in s.views)),
            items=_items(model, checklist, crew),
            open_on=tuple(s.number for s in sheets if s.number in open_on),
            left_out=left_out(index, views[crew.key], unframed, whole=not field)
            if "framing" in crew.trades else ())

    if field:
        from typehaus.emit.draw.field.packet import write_field_packets

        return write_field_packets(model, index, chosen, views, front, folder, preferences)
    wanted = {sheet.number for _crew, sheets in chosen for sheet in sheets}
    composed = composed_paper(paper)
    out = []
    with (set_paper(composed), set_seal_block(seal_block_for(profile, house_dir)),
          set_review_stamp(review_stamp_for(preferences))):
        drawn = draw_pages(model, [s for s in index if s.number in wanted],
                           frozenset(sheet.number for sheet in index))
        for crew, sheets in chosen:
            path = folder / f"{crew.key}{suffix}.pdf"
            out.append(Bound(crew, path, _bind(
                model, front(crew, drawn.cites, drawn.open_on), sheets, drawn, path, paper)))
    return out


def draw_pages(model: ResolvedModel, sheets: Sequence[SheetSpec],
               numbers: frozenset[str]) -> Drawn:
    """Each of ``sheets`` as its own PDF, with the sheets of ``numbers`` its lettering names."""
    from matplotlib.backends.backend_pdf import PdfPages

    from typehaus.emit.draw.sheets import draw_sheet

    named: set[str] = set()
    open_on: set[str] = set()

    def read(number: str, fig: Any) -> None:
        texts = sheet_texts(fig)
        for text in texts:
            named.update(sheets_named(text, numbers))
        if lists_open_items(texts):
            open_on.add(number)

    pages: dict[str, bytes] = {}
    cites: dict[str, frozenset[str]] = {}
    with collect_links() as links, recorded_scales() as scales, read_sheets(read):
        for sheet in sheets:
            named.clear()
            target = BytesIO()
            with PdfPages(target, metadata=_META) as pdf:
                draw_sheet(pdf, sheet, model)
            pages[sheet.number] = target.getvalue()
            cites[sheet.number] = (frozenset() if not_citing(sheet)
                                   else frozenset(named) - {sheet.number})
        report_dead_references(numbers)   # of the whole set: the front page lists the rest
    return Drawn(pages, cites, tuple(links),
                 {sheet.number: index_entry(sheet, scales) for sheet in sheets},
                 frozenset(open_on))


def _items(model: ResolvedModel, checklist: PermitChecklist, crew: Crew):
    """The crew's open items; the survey is one only for crews that build off the lot lines."""
    concerned = item_trades(("code.site_parcel_is_surveyed",)) or frozenset(crew.trades)
    surveyed = getattr(model.plan.project.site, "parcel_basis", None) == "survey"
    return open_items(crew_checklist(checklist, crew.trades),
                      surveyed=surveyed or not concerned & set(crew.trades), model=model)


def _bind(model: ResolvedModel, front: FrontPage, sheets: Sequence[SheetSpec], drawn: Drawn,
          path: Path, paper: tuple[float, float]) -> tuple[IndexEntry, ...]:
    from matplotlib.backends.backend_pdf import PdfPages
    from pypdf import PdfReader, PdfWriter

    composed = composed_paper(paper)
    head = BytesIO()
    with collect_links() as links, PdfPages(head, metadata=_META) as pdf:
        count = write_front(pdf, model, front, composed)
    writer = PdfWriter()
    for data in (head.getvalue(), *(drawn.pages[sheet.number] for sheet in sheets)):
        for page in PdfReader(BytesIO(data)).pages:
            # The composer's own empty list: merged below it would be one list for every page.
            writer.add_page(page).pop("/Annots", None)
    writer.compress_identical_objects()
    whole = BytesIO()
    writer.write(whole)
    if composed != paper:
        reduce_pdf(whole.getvalue(), paper, path)
    else:
        path.write_bytes(whole.getvalue())
    title = f"Trade packet: {front.crew.title}"
    index = (*(IndexEntry(continuation_number(FRONT, page), title) for page in range(count)),
             *(drawn.entries[sheet.number] for sheet in sheets))
    add_navigation(path, index, [*links, *drawn.links], composed,
                   title=f"{model.plan.project.name}, {title[0].lower()}{title[1:]}")
    return index
