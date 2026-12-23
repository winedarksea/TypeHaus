"""From a laid-out sheet list to pages that can be written: page functions, continuation
sheets, and the set's reference index bound round each one."""

from __future__ import annotations

import logging
from collections.abc import Sequence
from dataclasses import replace
from functools import partial
from typing import Any

from typehaus.emit.draw.detail_sheet import write_detail_sheet
from typehaus.emit.draw.open_items import one_list
from typehaus.emit.draw.print_report import report
from typehaus.emit.draw.schedule_block import ScheduleBlock
from typehaus.emit.draw.schedule_plan_sheet import (
    SchedulePlan,
    companion_pages,
    joined,
    shared_blocks,
    write_companion,
)
from typehaus.emit.draw.schedules.paged_tables import (
    Piece,
    continuation_number,
    draw_continues,
    draw_pieces,
    page_count,
    paginate,
    write_tables,
)
from typehaus.emit.draw.sheet_spec import SheetSpec, SheetView
from typehaus.emit.draw.table_page import schedule_sheet
from typehaus.emit.draw.view_index import ViewIndex, set_view_index
from typehaus.emit.draw.view_sheet import (
    flowed_tables,
    schedules_fit,
    smaller,
    views_fit,
    write_view_sheet,
)
from typehaus.resolve.model import ResolvedModel

_LOG = logging.getLogger(__name__)


def paged(spec: SheetSpec, model: ResolvedModel, paper: tuple[float, float]) -> list[SheetSpec]:
    """``spec`` with the function that writes it, one ``SheetSpec`` per page."""
    if spec.page is write_detail_sheet:
        return [replace(spec, page=partial(write_detail_sheet, views=spec.views))]
    drawings = tuple(view for view in spec.views if view.scene is not None)
    if spec.page is None and drawings:
        if spec.steps_down and (len(drawings) < len(spec.views) or any(
                isinstance(view.scene, SchedulePlan) for view in drawings)):
            spec = stepped(spec, model, paper)
            drawings = tuple(view for view in spec.views if view.scene is not None)
        return (_drawn(spec, model, paper) if len(drawings) == len(spec.views)
                else _with_tables(spec, drawings, model, paper))
    if any(view.blocks is None for view in spec.views):
        return [spec] if spec.pages is None else _pages(spec, spec.page, spec.pages())
    level = all(view.level for view in spec.views)
    pages = paginate(_tables(spec.views, model), paper, level=level)
    if len(spec.views) > 1:
        _runs_on(spec, len(pages))
    return _pages(spec, spec.page or partial(_write_tables, views=spec.views, level=level),
                  max(1, len(pages)), pages)


def holds(spec: SheetSpec, tables: Sequence[ScheduleBlock], model: ResolvedModel,
          paper: tuple[float, float]) -> bool:
    """Whether a sheet several views share has room for them and ``tables``, all they list."""
    drawings = tuple(view for view in spec.views if view.scene is not None)
    if not drawings:
        return page_count(tables, paper, level=all(view.level for view in spec.views)) == 1
    plans = tuple((v.title, v.scene) for v in drawings if isinstance(v.scene, SchedulePlan))
    blocks = [*(shared_blocks(plans, model) if plans else []), *tables]
    if tables:
        return len(flowed_tables(drawings, model, spec.number, blocks, paper)[1]) == 1
    if blocks:
        return schedules_fit(drawings, model, spec.number, blocks, paper)
    return views_fit(drawings, model, spec.number, paper)


def stepped(spec: SheetSpec, model: ResolvedModel, paper: tuple[float, float]) -> SheetSpec:
    """A sheet the engine grouped, at the first scale from its own down to its least that holds
    its tables; as it is where none does."""
    here, tables = spec, _tables(spec.views, model)
    while not holds(here, tables, model, paper):
        views = smaller(here.views, spec.steps_down)
        if views is None:
            return spec
        here = replace(here, views=views)
    return here


def _pages(spec: SheetSpec, page: Any, count: int,
           pieces: Sequence[Sequence[Piece]] = ()) -> list[SheetSpec]:
    return [replace(spec, number=continuation_number(spec.number, at), pages=None,
                    title=spec.title if at == 0 else f"{spec.title} (cont.)",
                    prints=tuple(pieces[at]) if at < len(pieces) else (),
                    page=partial(page, page=at)) for at in range(count)]


def _tables(views: Sequence[SheetView], model: ResolvedModel) -> list[ScheduleBlock]:
    return one_list([view.blocks(model) for view in views if view.blocks is not None])


def _runs_on(spec: SheetSpec, count: int) -> None:
    if count > 1:
        last = continuation_number(spec.number, count - 1)
        report(_LOG, "note", spec.title, f"runs on to {last}",
               "%s %s: its views take %d sheets; it runs on to %s", spec.number, spec.title,
               count, last, sheet=spec.number)


def _write_tables(pdf, model: ResolvedModel, number: str, name: str, *,
                  views: tuple[SheetView, ...], level: bool, page: int = 0) -> None:
    """The tables of several views, one flow."""
    write_tables(pdf, model, number, name, _tables(views, model), page, level=level)


def _with_tables(spec: SheetSpec, drawings: tuple[SheetView, ...], model: ResolvedModel,
                 paper: tuple[float, float]) -> list[SheetSpec]:
    """Drawings and tables on one sheet; tables past its foot run on to ``S-602.1``."""
    plans = tuple((v.title, v.scene) for v in drawings if isinstance(v.scene, SchedulePlan))
    blocks = [*(shared_blocks(plans, model) if plans else []), *_tables(spec.views, model)]
    tables, pages = flowed_tables(drawings, model, spec.number, blocks, paper)
    _runs_on(spec, len(pages))
    more = continuation_number(spec.number, 1) if len(pages) > 1 else ""
    first = replace(spec, north_arrow=False, prints=tuple(pages[0]) if pages else (), page=partial(
        write_view_sheet, views=drawings, tables=tuple(tables), continues=more))
    rest = _pages(spec, partial(_write_rest, pages=pages), len(pages), pages)[1:]
    return [first, *rest]


def _write_rest(pdf, model: ResolvedModel, number: str, name: str, *,
                pages: list[list[Piece]], page: int) -> None:
    with schedule_sheet(pdf, model, number, name) as fig:
        draw_pieces(fig, pages[page])
        if page < len(pages) - 1:
            draw_continues(fig, tuple(fig.get_size_inches()),
                           continuation_number(number.rsplit(".", 1)[0], page + 1))


def run_on(sheets: list[SheetSpec]) -> list[SheetSpec]:
    """``sheets`` with the schedules of a plan cut at a match line run on beside its other
    part, where each part has a sheet to itself and the second's number follows the first's."""
    plans = {spec.views[0].id: spec for spec in sheets if len(spec.views) == 1
             and isinstance(spec.views[0].scene, SchedulePlan) and spec.views[0].scale is None}
    out = {spec.number: spec for spec in sheets}
    for spec in plans.values():
        first = plans.get(spec.views[0].scene.after or "")
        if first is None or spec.number != continuation_number(first.number, 1):
            continue
        scenes = joined(first.views[0].scene, [spec.views[0].scene])
        for part, scene in zip((first, spec), scenes, strict=True):
            out[part.number] = replace(part, views=(replace(part.views[0], scene=scene),))
    return list(out.values())


def _drawn(spec: SheetSpec, model: ResolvedModel, paper: tuple[float, float]) -> list[SheetSpec]:
    """A sheet of drawings, then the companions its plans' schedules go on to where the sheet
    has no room for all of them."""
    lone = spec.views[0] if len(spec.views) == 1 else None
    alone = lone is not None and lone.scale is None and lone.detail is None
    plans = tuple((v.title, v.scene) for v in spec.views if isinstance(v.scene, SchedulePlan))
    blocks = shared_blocks(plans, model) if plans and not alone else []
    if blocks and schedules_fit(spec.views, model, spec.number, blocks, paper):
        return [replace(spec, scene=None, north_arrow=False, prints=tuple(blocks), page=partial(
            write_view_sheet, views=spec.views, blocks=tuple(blocks)))]
    more_pages = companion_pages(plans, model, paper, alone) if plans else []
    pages = len(more_pages)
    if lone is not None and alone:
        first = replace(spec, scene=lone.scene, north_arrow=lone.north_arrow, prints=(
            plans[0][1](model).paper_schedules if plans else ()))
    else:
        more = continuation_number(spec.number, 1) if pages else ""
        first = replace(spec, scene=None, north_arrow=False,
                        page=partial(write_view_sheet, views=spec.views, continues=more,
                                     steps_down="" if plans else spec.steps_down))
    return [first, *(replace(spec, number=continuation_number(spec.number, page), scene=None,
                             north_arrow=False, title=f"{spec.title} schedules",
                             prints=tuple(more_pages[page - 1]),
                             page=partial(write_companion, plans=plans, alone=alone, page=page))
                     for page in range(1, pages + 1))]


def bound(spec: SheetSpec, index: ViewIndex) -> SheetSpec:
    """``spec`` drawing under ``index``, so its references are this set's."""
    if spec.page is not None:
        return replace(spec, page=_Bound(spec.page, index))
    if spec.scene is not None:
        return replace(spec, scene=_Bound(spec.scene, index))
    return spec


def index_bound(spec: SheetSpec) -> ViewIndex | None:
    """The index :func:`bound` drew ``spec`` under."""
    return getattr(spec.page or spec.scene, "_index", None)


class _Bound:
    """A page or scene function run inside its set's index. ``func`` and ``keywords`` are the
    wrapped builder's own: which builder a sheet uses stays an answerable question."""

    def __init__(self, inner: Any, index: ViewIndex) -> None:
        self._inner, self._index = inner, index
        self.func = getattr(inner, "func", inner)
        self.keywords = getattr(inner, "keywords", {})

    def __call__(self, *args: Any, **kwargs: Any) -> Any:
        with set_view_index(self._index):
            return self._inner(*args, **kwargs)
