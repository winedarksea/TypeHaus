"""The field set: every sheet it is given, on 11x17 pages, as one linked PDF."""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from contextlib import contextmanager, nullcontext
from dataclasses import replace
from io import BytesIO
from pathlib import Path
from typing import TYPE_CHECKING

from typehaus.emit.draw.cover_sheets import route_of
from typehaus.emit.draw.field.content import Content, sheet_content
from typehaus.emit.draw.field.draw import draw_page
from typehaus.emit.draw.field.front import (
    cover_blocks,
    index_block,
    legend_columns,
    task_block,
)
from typehaus.emit.draw.field.overview import with_overviews
from typehaus.emit.draw.field.pages import FieldPage, FieldSheet, plan_sheet
from typehaus.emit.draw.field.signs import SignRoom
from typehaus.emit.draw.field.strip import STRIP_IN
from typehaus.emit.draw.issue_status import COVER
from typehaus.emit.draw.paper import ARCH_D, LEDGER
from typehaus.emit.draw.pdf_navigation import (
    add_navigation,
    collect_links,
    report_dead_references,
)
from typehaus.emit.draw.print_report import on_sheet
from typehaus.emit.draw.sheet_frame import set_paper
from typehaus.emit.draw.sheet_geometry import (
    ReviewStamp,
    review_stamp_for,
    set_review_stamp,
    set_title_strip,
)
from typehaus.emit.draw.sheet_spec import SheetSpec
from typehaus.emit.draw.view_index import ViewIndex, set_view_index

if TYPE_CHECKING:
    from typehaus.resolve.model import ResolvedModel

_LEGEND = "general.symbols"
_COVER_VIEW = "general.cover"


@contextmanager
def _as_parent(index: ViewIndex | None, stamp: ReviewStamp | None) -> Iterator[None]:
    """The paper, space and references the 24x36 sheet is composed under."""
    with set_paper(ARCH_D), set_review_stamp(stamp):
        if index is None:
            yield
        else:
            with set_view_index(index):
                yield


def _redrawn(content: Content, index: ViewIndex | None, stamp: ReviewStamp | None) -> Content:
    """``content`` whose redraws, asked for while its pages are laid out, are the parent's."""
    def under(redraw):
        def call(*args):
            with set_title_strip(None), _as_parent(index, stamp):
                return redraw(*args)
        return call

    return replace(content, smaller=under(content.smaller), refit=under(content.refit))


def folded(sheets: Sequence[SheetSpec]) -> list[tuple[SheetSpec, tuple[str, ...]]]:
    """Each sheet with the continuation sheets (``S-601.1``) its own pages take in."""
    out: list[tuple[SheetSpec, tuple[str, ...]]] = []
    for spec in sheets:
        ids = [view.id for view in spec.views]
        if out and ids and ids == [view.id for view in out[-1][0].views]:
            out[-1] = (out[-1][0], (*out[-1][1], spec.number))
        else:
            out.append((spec, ()))
    return out


def plan_set(sheets: Sequence[SheetSpec], model: ResolvedModel,
             stamp: ReviewStamp | None = None) -> list[FieldSheet]:
    """Every sheet laid out; the cover last, for its index gives their pages."""
    contents: dict[str, Content] = {}
    planned, cover = plan_sheets(sheets, model, stamp, contents)
    planned = [sheet for sheet in planned if sheet.pages]
    if cover is not None:
        at, spec, also = cover
        tasks = plan_task_pages(sheets, model, stamp, contents)
        planned[at:at] = [plan_cover(spec, also, [
            (", ".join((s.number, *s.also)), s.title, len(s.pages)) for s in planned],
            tasks=tasks), *tasks]
    return planned


def plan_task_pages(sheets: Sequence[SheetSpec], model: ResolvedModel, stamp: ReviewStamp | None,
                    contents: dict[str, Content]) -> list[FieldSheet]:
    """The task pages (``tasks``) of the whole set ``sheets``; what they are cut from is taken
    from ``contents``, else built."""
    from typehaus.emit.draw.field.tasks import is_source, plan_tasks

    for spec in sheets:
        if spec.number not in contents and is_source(spec):
            with on_sheet(spec.number), _as_parent(index_of(spec), stamp):
                contents[spec.number] = _redrawn(sheet_content(spec, model), index_of(spec),
                                                 stamp)
    with on_page(index_of(sheets[0])), set_review_stamp(None):
        return plan_tasks(model, sheets, contents)


def plan_sheets(sheets: Sequence[SheetSpec], model: ResolvedModel, stamp: ReviewStamp | None,
                contents: dict[str, Content] | None = None,
                ) -> tuple[list[FieldSheet], tuple[int, SheetSpec, tuple[str, ...]] | None]:
    """Every sheet but the cover laid out, and the cover's place among them. ``contents`` is
    given what each says."""
    planned: list[FieldSheet] = []
    cover: tuple[int, SheetSpec, tuple[str, ...]] | None = None
    for spec, also in folded(sheets):
        first = spec.views[0].id if spec.views else ""
        if first == _COVER_VIEW:
            cover = (len(planned), spec, also)
            continue
        with on_sheet(spec.number), _as_parent(index_of(spec), stamp):
            content = _redrawn(sheet_content(spec, model), index_of(spec), stamp)
            if first == _LEGEND:
                from typehaus.emit.draw.mark_key import mark_tables
                from typehaus.emit.draw.schedules.legend import symbols_legend_tables

                content = Content(blocks=(*symbols_legend_tables(model), *mark_tables(model)))
        with on_sheet(spec.number), set_title_strip(STRIP_IN), set_review_stamp(None):
            sheet = plan_sheet(spec.number, spec.title, content, also)
            if contents is not None:
                contents[spec.number] = content
            if first == _LEGEND:
                with _as_parent(index_of(spec), None):
                    sheet = _with_legend(sheet, model)
            with _as_parent(index_of(spec), None):
                planned.append(with_overviews(sheet, spec, model))
    return planned, cover


def _with_legend(sheet: FieldSheet, model: ResolvedModel) -> FieldSheet:
    columns = legend_columns(model)
    drawn = tuple(FieldPage(legend=tuple(columns[i:i + 2])) for i in range(0, len(columns), 2))
    return replace(sheet, pages=(*drawn, *sheet.pages))


def plan_cover(spec: SheetSpec, also: tuple[str, ...], rest: Sequence[tuple[str, str, int]],
               *, first: int = 1, column: str = "PDF page", absent: str = "",
               tasks: Sequence[FieldSheet] = (), listed: bool = True) -> FieldSheet:
    """The cover, on page ``first``, with an index of ``tasks``, which follow it, where they are
    ``listed``, and ``rest``: the sheets after them as ``(numbers, title, how many pages)``,
    ``absent`` said of one with none here."""
    plan = spec.page.keywords["plan"]   # type: ignore[union-attr]
    index = index_of(spec)   # its register numbers the items
    with set_view_index(index) if index is not None else nullcontext():
        data = cover_blocks(plan)

    def laid(before: int) -> FieldSheet:
        by_task = task_block(tasks, first + before, column) if listed else ()
        rows, at = [(COVER, spec.title, str(first))], first + before + sum(
            len(task.pages) for task in tasks)
        for number, title, pages in rest:
            rows.append((number, title, str(at) if pages else absent))
            at += pages
        with set_title_strip(STRIP_IN), set_review_stamp(None):
            return plan_sheet(spec.number, spec.title, Content(
                blocks=(*by_task, index_block(rows, pages=column), *data)))

    return laid(len(laid(9).pages))   # the index's page numbers move no line of it


def index_of(spec: SheetSpec) -> ViewIndex | None:
    from typehaus.emit.draw.sheet_bind import index_bound

    return index_bound(spec)


@contextmanager
def on_page(index: ViewIndex | None) -> Iterator[None]:
    """A field page's paper and strip, and the references its sheet is composed under."""
    with _as_parent(index, None), set_paper(LEDGER), set_title_strip(STRIP_IN):
        yield


def draw_sheet_pages(pdf, model: ResolvedModel, sheet: FieldSheet, index: ViewIndex | None,
                     home: str, *, signs: bool = True) -> list[SignRoom]:
    """Every page of ``sheet``; the room each page's signs have."""
    with on_page(index):
        return [draw_page(pdf, model, sheet, page, home, signs=signs)
                for page in range(len(sheet.pages))]


def write_field_set(model: ResolvedModel, output: Path, sheets: Sequence[SheetSpec],
                    preferences=None, title: str = "") -> tuple[Path, list[tuple[str, str]]]:
    """``sheets`` (``build_sheet_index``'s, or some of them) on 11x17 pages at ``output``;
    returns the path and a ``(page label, title)`` row a page."""
    from matplotlib.backends.backend_pdf import PdfPages

    planned = plan_set(sheets, model, review_stamp_for(preferences))
    bound = {spec.number: index_of(spec) for spec in sheets}
    rows = [(sheet.label(page), sheet.title) for sheet in planned
            for page in range(len(sheet.pages))]
    opens = {number: sheet.label(0) for sheet in planned for number in (sheet.number, *sheet.also)}
    target = BytesIO()
    with collect_links() as links, PdfPages(target) as pdf:
        for sheet in planned:
            draw_sheet_pages(pdf, model, sheet, bound.get(
                sheet.number, index_of(sheets[0])), COVER)
        report_dead_references({*opens, *(label for label, _title in rows)})
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(target.getvalue())
    add_navigation(output, rows, links, LEDGER, title=title, opens=opens, route=route_of(sheets))
    return output, rows
