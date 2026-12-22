"""From a laid-out sheet list to pages that can be written: page functions, continuation
sheets, and the set's reference index bound round each one."""

from __future__ import annotations

from dataclasses import replace
from functools import partial
from typing import Any

from typehaus.emit.draw.detail_sheet import write_detail_sheet
from typehaus.emit.draw.schedule_plan_sheet import (
    SchedulePlan,
    companion_pages,
    joined,
    shared_blocks,
    write_companion,
)
from typehaus.emit.draw.schedules.paged_tables import continuation_number
from typehaus.emit.draw.sheet_spec import SheetSpec
from typehaus.emit.draw.view_index import ViewIndex, set_view_index
from typehaus.emit.draw.view_sheet import schedules_fit, write_view_sheet
from typehaus.resolve.model import ResolvedModel


def paged(spec: SheetSpec, model: ResolvedModel, paper: tuple[float, float]) -> list[SheetSpec]:
    """``spec`` with the function that writes it, one ``SheetSpec`` per page."""
    if spec.page is write_detail_sheet:
        return [replace(spec, page=partial(write_detail_sheet, views=spec.views))]
    if spec.page is None:
        return _drawn(spec, model, paper)
    if spec.pages is None:
        return [spec]
    return [replace(spec, number=continuation_number(spec.number, page), pages=None,
                    title=spec.title if page == 0 else f"{spec.title} (cont.)",
                    page=partial(spec.page, page=page)) for page in range(spec.pages())]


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
        return [replace(spec, scene=None, north_arrow=False, page=partial(
            write_view_sheet, views=spec.views, blocks=tuple(blocks)))]
    pages = len(companion_pages(plans, model, paper, alone)) if plans else 0
    if lone is not None and alone:
        first = replace(spec, scene=lone.scene, north_arrow=lone.north_arrow)
    else:
        more = continuation_number(spec.number, 1) if pages else ""
        first = replace(spec, scene=None, north_arrow=False,
                        page=partial(write_view_sheet, views=spec.views, continues=more))
    return [first, *(replace(spec, number=continuation_number(spec.number, page), scene=None,
                             north_arrow=False, title=f"{spec.title} schedules",
                             page=partial(write_companion, plans=plans, alone=alone, page=page))
                     for page in range(1, pages + 1))]


def bound(spec: SheetSpec, index: ViewIndex) -> SheetSpec:
    """``spec`` drawing under ``index``, so its references are this set's."""
    if spec.page is not None:
        return replace(spec, page=_Bound(spec.page, index))
    if spec.scene is not None:
        return replace(spec, scene=_Bound(spec.scene, index))
    return spec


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
