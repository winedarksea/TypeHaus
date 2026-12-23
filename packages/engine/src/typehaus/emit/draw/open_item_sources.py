"""Every open item of a house, view by view: what ``open_item_register`` numbers.

A table lists its own items, and the ones its cells cite, while it is built
(``open_items.found_items``). A drawing would have to be drawn for that, so the few that carry
items have a reader here. The permit checklist's open lines come first (``open_item_checks``).
"""

from __future__ import annotations

from collections.abc import Callable, Container, Iterable, Sequence
from dataclasses import replace
from typing import TYPE_CHECKING, Any

from typehaus.emit.draw.open_item_checks import COVER, checklist_items
from typehaus.emit.draw.open_item_register import VIEW, Register, numbered, register_blocks
from typehaus.emit.draw.open_items import Found, OpenItem, found_items
from typehaus.emit.draw.schedule_plan_sheet import SchedulePlan

if TYPE_CHECKING:
    from typehaus.checks.jurisdiction import JurisdictionProfile
    from typehaus.checks.registry import CheckReport
    from typehaus.emit.draw.schedule_block import ScheduleBlock
    from typehaus.emit.draw.sheet_spec import SheetSpec, SheetView
    from typehaus.resolve.model import ResolvedModel

def open_item_register(model: ResolvedModel, sheets: Iterable[SheetSpec], report: CheckReport,
                       profile: JurisdictionProfile, permit: Container[str] | None, *,
                       full: bool = True) -> Register:
    """The numbered items of the whole house. ``sheets`` are all it has, printed or not, and
    ``permit`` the views of its permit set, ``None`` for all; the set's index and paper are
    already set."""
    views = [view for sheet in sheets for view in sheet.views]
    known = {view.id for view in views}
    found = [(view, item) for view, item in checklist_items(model, report, profile)
             if view in known]
    cited: dict[str, list[str]] = {}
    for view in views:
        if view.id != VIEW:
            here = view_items(model, view)
            found += [(view.id, item) for item in here.items]
            for key in here.cited:
                cited.setdefault(key, []).append(view.id)
    return numbered(found, permit, cited, full=full)


def register_sized(sheets: Sequence[SheetSpec], report: CheckReport, profile: JurisdictionProfile,
                   ) -> list[SheetSpec]:
    """``sheets``, the register's view knowing its size before the items are numbered: the full
    set's, so that every set gives it the same sheet."""
    from typehaus.emit.draw.model_memo import memo

    views = tuple(view.id for sheet in sheets for view in sheet.views)

    def blocks(model: ResolvedModel) -> list[ScheduleBlock]:
        return memo(model, ("register size", views), lambda: register_blocks(
            model, open_item_register(model, sheets, report, profile, None)))

    return [replace(sheet, views=tuple(replace(view, sized=blocks) if view.id == VIEW else view
                                       for view in sheet.views)) for sheet in sheets]


def view_items(model: ResolvedModel, view: SheetView) -> Found:
    """What one view leaves open, and the items it cites."""
    with found_items() as found:
        if view.blocks is not None:
            view.blocks(model)
        elif isinstance(view.scene, SchedulePlan):
            view.scene.blocks(model)
        elif (read := _DRAWN.get(view.id) or _DRAWN.get(view.id.partition(".")[0])) is not None:
            found.items += read(model, view.scene)
    return found


def _said(scene: Any) -> dict[str, Any]:
    return getattr(scene, "keywords", {})


def _cover(model: ResolvedModel, _scene: Any) -> list[OpenItem]:
    from typehaus.emit.draw.schedules.cover_data import project_rows

    project_rows(model)
    return []


def _roof_plan(model: ResolvedModel, _scene: Any) -> list[OpenItem]:
    from typehaus.emit.draw.roof_tables import roof_blocks

    roof_blocks(model)
    return []


def _site(model: ResolvedModel, _scene: Any) -> list[OpenItem]:
    from typehaus.emit.draw.siteplan_facts import site_tables

    site_tables(model, model.plan.project.site)
    return []


def _enlarged(model: ResolvedModel, scene: Any) -> list[OpenItem]:
    from typehaus.emit.draw.plan_enlarged_sheet import setout_open_items

    said = _said(scene)
    return setout_open_items(model, said["group"].rooms) if said.get("setout") else []


def _guards(model: ResolvedModel, _scene: Any) -> list[OpenItem]:
    from typehaus.emit.draw.guard_detail import guard_open_items

    return guard_open_items(model)


def _detail(model: ResolvedModel, scene: Any) -> list[OpenItem]:
    from typehaus.emit.draw.detail_holds import detail_open_items

    return detail_open_items(model, scene)


def _elevation(model: ResolvedModel, _scene: Any) -> list[OpenItem]:
    from typehaus.emit.draw.elevation_finish_key import bare_finish_items

    return bare_finish_items(model)


#: A view, or a family of views, that carries items and is neither tables nor a plan with them:
#: its tables are built here, or its reader lists them.
_DRAWN: dict[str, Callable[[Any, Any], Iterable[OpenItem]]] = {
    COVER: _cover, "site.plan": _site, "roof.plan": _roof_plan, "enlarged": _enlarged,
    "elevation": _elevation, "detail.guards": _guards, "detail": _detail}
