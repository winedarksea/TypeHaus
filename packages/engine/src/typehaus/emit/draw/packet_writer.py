"""``out/packets/<crew>.pdf``: chosen sheets of the full set behind a front page.

Every sheet any packet wants is drawn once, as its own one-page PDF, by the set's composer;
a packet is those pages in the set's order. Drawing is also when a sheet's references are
read, off the lettering itself, so the front page can list what a packet leaves out.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from typing import TYPE_CHECKING, Any

from typehaus.emit.draw.issue_status import open_items
from typehaus.emit.draw.packet import (
    FRONT,
    cited_elsewhere,
    crew_checklist,
    crew_levels,
    packet_sheets,
    sheets_named,
)
from typehaus.emit.draw.packet_front import _INDEXES, FrontPage, write_front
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
from typehaus.emit.trades import TRADE_LABELS
from typehaus.takeoff.trade_sheets import EVERY_PACKET, detail_trades, item_trades

if TYPE_CHECKING:
    from typehaus.checks.permit import PermitChecklist
    from typehaus.resolve.model import ResolvedModel
    from typehaus.takeoff.crews import Crew

#: No clock in the file: two prints of one model on one day are the same bytes.
_META = {"CreationDate": None}

#: Sheets that name others as an index or a sample, not as somewhere to look.
_NOT_CITING = frozenset(EVERY_PACKET) - frozenset(_INDEXES)


@dataclass(frozen=True)
class Drawn:
    """The pages drawn for a run of packets, by sheet number."""

    pages: Mapping[str, bytes]
    cites: Mapping[str, frozenset[str]]
    links: tuple[Mark, ...]
    entries: Mapping[str, IndexEntry]


@dataclass(frozen=True)
class Written:
    crew: Crew
    path: Path
    index: tuple[IndexEntry, ...]


def write_packets(model: ResolvedModel, index: Sequence[SheetSpec], crews: Sequence[Crew],
                  packages: Mapping[str, Any], folder: Path, *, suffix: str, preferences: Any,
                  profile: Any, checklist: PermitChecklist, paper: tuple[float, float],
                  house_dir: Path) -> list[Written]:
    """One PDF per crew. The caller has set the issue status; ``index`` is the full set's."""
    named = detail_trades(model)
    chosen = {crew.key: packet_sheets(index, crew.trades, crew_levels(model, crew, packages),
                                      named)
              for crew in crews}
    wanted = {sheet.number for sheets in chosen.values() for sheet in sheets}
    composed = composed_paper(paper)
    folder.mkdir(parents=True, exist_ok=True)
    out = []
    with (set_paper(composed), set_seal_block(seal_block_for(profile, house_dir)),
          set_review_stamp(review_stamp_for(preferences))):
        drawn = draw_pages(model, [s for s in index if s.number in wanted],
                           frozenset(sheet.number for sheet in index))
        for crew in crews:
            sheets = chosen[crew.key]
            front = FrontPage(
                crew=crew, scope=tuple(TRADE_LABELS.get(t, t) for t in crew.trades),
                sheets=tuple((s.number, s.title) for s in sheets),
                cited=cited_elsewhere(sheets, index, drawn.cites),
                indexes=tuple(s.number for s in sheets
                              if any(view.id in _INDEXES for view in s.views)),
                items=_items(model, checklist, crew))
            path = folder / f"{crew.key}{suffix}.pdf"
            out.append(Written(crew, path, _bind(model, front, sheets, drawn, path, paper)))
    return out


def draw_pages(model: ResolvedModel, sheets: Sequence[SheetSpec],
               numbers: frozenset[str]) -> Drawn:
    """Each of ``sheets`` as its own PDF, with the sheets of ``numbers`` its lettering names."""
    from matplotlib.backends.backend_pdf import PdfPages

    from typehaus.emit.draw.sheets import draw_sheet

    named: set[str] = set()

    def read(_number: str, fig: Any) -> None:
        for text in sheet_texts(fig):
            named.update(sheets_named(text, numbers))

    pages: dict[str, bytes] = {}
    cites: dict[str, frozenset[str]] = {}
    with collect_links() as links, recorded_scales() as scales, read_sheets(read):
        for sheet in sheets:
            named.clear()
            target = BytesIO()
            with PdfPages(target, metadata=_META) as pdf:
                draw_sheet(pdf, sheet, model)
            pages[sheet.number] = target.getvalue()
            citing = not any(view.id in _NOT_CITING for view in sheet.views)
            cites[sheet.number] = frozenset(named) - {sheet.number} if citing else frozenset()
        report_dead_references(numbers)   # of the whole set: the front page lists the rest
    return Drawn(pages, cites, tuple(links),
                 {sheet.number: index_entry(sheet, scales) for sheet in sheets})


def _items(model: ResolvedModel, checklist: PermitChecklist, crew: Crew):
    """The crew's open items; the survey is one only for crews that build off the lot lines."""
    concerned = item_trades(("code.site_parcel_is_surveyed",)) or frozenset(crew.trades)
    surveyed = getattr(model.plan.project.site, "parcel_basis", None) == "survey"
    return open_items(crew_checklist(checklist, crew.trades),
                      surveyed=surveyed or not concerned & set(crew.trades))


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
