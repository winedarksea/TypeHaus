"""Every open item of a house, view by view: what ``open_item_register`` numbers.

A table lists its own items while it is built (``open_items.found_items``). A drawing would have
to be drawn for that, so the few that carry items have a reader here. The permit checklist's
open lines come first, on the cover and on the engineering register.
"""

from __future__ import annotations

from collections.abc import Callable, Container, Iterable, Iterator, Sequence
from dataclasses import replace
from typing import TYPE_CHECKING, Any

from typehaus.emit.draw.issue_status import SURVEY, TRUSS_DESIGN, open_items, truss_design_item
from typehaus.emit.draw.open_item_register import VIEW, Register, numbered, register_blocks
from typehaus.emit.draw.open_items import Found, OpenItem, found_items

if TYPE_CHECKING:
    from typehaus.checks.jurisdiction import JurisdictionProfile
    from typehaus.checks.registry import CheckReport
    from typehaus.emit.draw.schedule_block import ScheduleBlock
    from typehaus.emit.draw.sheet_spec import SheetSpec, SheetView
    from typehaus.resolve.model import ResolvedModel

COVER, ENGINEERING = "general.cover", "schedule.engineering"

UPLIFT = "Truss uplift reactions and hold-down connections"

#: The checklist lines another trade closes, by the cover's name for each: who, and when. The
#: rest are the designer's, before permit.
_CLOSED_BY = {
    SURVEY: "Land surveyor",
    UPLIFT: "Truss supplier and engineer",
    "Grounding electrode: inspector to accept its contact with earth":
        "Electrician and inspector, before the pour",
    "Heat pump lines: confirm lengths and ports on the units delivered":
        "Mechanical contractor, before rough-in",
    "Concrete mix: supplier's aggregate and chloride records":
        "Ready-mix supplier, before the pour",
    "Wall sheathing: backing at some panel joints": "Framer, before framing",
    "Handrail: bracket spacing from the maker": "Rail supplier, before ordering",
    "Slab fill deeper than 24 in: building official's approval":
        "Building official, before the pour",
}


def open_item_register(model: ResolvedModel, sheets: Iterable[SheetSpec], report: CheckReport,
                       profile: JurisdictionProfile, permit: Container[str] | None, *,
                       full: bool = True) -> Register:
    """The numbered items of the whole house. ``sheets`` are all it has, printed or not, and
    ``permit`` the views of its permit set, ``None`` for all; the set's index and paper are
    already set."""
    views = [view for sheet in sheets for view in sheet.views]
    known = {view.id for view in views}
    found = [(view, item) for view, item in _checklist(model, report, profile) if view in known]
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


def _checklist(model: ResolvedModel, report: CheckReport,
               profile: JurisdictionProfile) -> Iterator[tuple[str, OpenItem]]:
    """The cover's three lists. An item's key is the name the cover prints."""
    from typehaus.checks import evaluate_permit_checklist

    surveyed = getattr(model.plan.project.site, "parcel_basis", None) == "survey"
    lists = open_items(evaluate_permit_checklist(report, profile), surveyed=surveyed)
    for name in lists.to_seal:
        item = OpenItem(f"{name}. Needs an engineer's review and seal.", "Engineer of record",
                        key=name)
        yield COVER, item
        yield ENGINEERING, item
    for name in lists.maker:
        yield COVER, truss_design_item() if name == TRUSS_DESIGN else OpenItem(
            f"{name}. Needs the maker's design and seal.", "Truss supplier", key=name)
    for name in lists.unresolved:
        yield COVER, OpenItem(f"{name}: no passing answer to this code item yet.",
                              _CLOSED_BY.get(name, "Designer"), key=name, broad=True)
    for name in lists.other:
        yield COVER, OpenItem(f"{name}." if ":" in name else f"{name}: to be confirmed.",
                              _CLOSED_BY.get(name, "Designer"), key=name, broad=True)


def view_items(model: ResolvedModel, view: SheetView) -> Found:
    """What one view leaves open."""
    if view.blocks is not None:
        with found_items() as found:
            view.blocks(model)
        return found
    family = view.id.partition(".")[0]
    read = _DRAWN.get(view.id) or _DRAWN.get(family) or (
        _foundation if family == "foundation" else None)
    return Found(list(read(model, view.scene)) if read is not None and view.scene is not None
                 else [])


def _said(scene: Any) -> dict[str, Any]:
    return getattr(scene, "keywords", {})


def _foundation(model: ResolvedModel, scene: Any) -> list[OpenItem]:
    from typehaus.emit.draw.foundation_open_items import foundation_open_items

    return foundation_open_items(model, _said(scene).get("profile")) \
        if getattr(scene, "after", None) is None else []


def _framing(model: ResolvedModel, scene: Any) -> list[OpenItem]:
    from typehaus.emit.draw.datum import model_at_level
    from typehaus.emit.draw.framing_levels import framed_levels
    from typehaus.emit.draw.framing_schedule import framing_open_items
    from typehaus.emit.draw.model_memo import memo

    storey = _said(scene)["storey"]
    level = model_at_level(model, storey)
    levels = memo(level, ("framed_levels", storey), lambda: framed_levels(level, storey))
    return memo(level, ("open_items", storey), lambda: framing_open_items(level, levels)) \
        if levels else []


def _roof(model: ResolvedModel, scene: Any) -> list[OpenItem]:
    from typehaus.emit.draw.roof_framing_level import roof_frame
    from typehaus.emit.draw.roof_framing_notes import roof_open_items

    said = _said(scene)
    tags = said["roof_tag"]
    frame = roof_frame(model, (tags,) if isinstance(tags, str) else tuple(tags),
                       said.get("preferences"))
    return roof_open_items(model, frame) if frame is not None else []


def _bracing(model: ResolvedModel, scene: Any) -> list[OpenItem]:
    from typehaus.emit.draw.braced_wall_marks import sheet_lines
    from typehaus.emit.draw.braced_wall_open_items import braced_wall_open_items

    storey = _said(scene)["storey"]
    return braced_wall_open_items(model, storey, sheet_lines(model, storey))


def _roof_plan(model: ResolvedModel, _scene: Any) -> list[OpenItem]:
    from typehaus.emit.draw.roof_tables import roof_plan_open_items

    return roof_plan_open_items(model)


def _site(model: ResolvedModel, _scene: Any) -> list[OpenItem]:
    from typehaus.emit.draw.siteplan_facts import site_open_items

    return site_open_items(model)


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


#: A view, or a family of views, whose drawing carries items.
_DRAWN: dict[str, Callable[[Any, Any], Iterable[OpenItem]]] = {
    "site.plan": _site, "roof.plan": _roof_plan, "framing": _framing, "roof_framing": _roof,
    "bracing": _bracing, "enlarged": _enlarged, "detail.guards": _guards, "detail": _detail}
