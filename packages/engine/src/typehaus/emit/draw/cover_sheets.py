"""G-001 and its continuations G-001.1, G-001.2 … as ``SheetSpec``s.

The cover's sheet index is itself part of the set: when it outgrows G-001 it continues on
G-001.n, and those sheets are index entries too. So the page count is a fixed point, found
here while the sheet list is built (``add_cover``): the smallest ``k`` for which the index
*including* ``k - 1`` continuation entries paginates into ``k`` pages. The layout is bound
into each spec, so PDF order, manifest and the printed index come from one finalised list.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from functools import partial
from typing import TYPE_CHECKING

from typehaus.emit.draw.cover_elevation import street_facing
from typehaus.emit.draw.elevation import display_facing
from typehaus.emit.draw.issue_status import (  # noqa: F401 — COVER re-exported
    COVER,
    OpenItems,
    engineering_line,
    open_items,
)
from typehaus.emit.draw.schedules.cover import (
    HEADING_IN,
    CoverLayout,
    Row,
    _write_cover,
    cover_box,
    data_blocks,
    lay_out,
    truss_buildings,
)
from typehaus.emit.draw.schedules.cover_index import IndexPage, paginate
from typehaus.emit.draw.schedules.paged_tables import continuation_number
from typehaus.emit.draw.sheet_spec import SheetSpec
from typehaus.emit.draw.title_block import engineering_status
from typehaus.emit.draw.view_index import ViewIndex, view_index

if TYPE_CHECKING:
    from pathlib import Path

    from typehaus.checks.jurisdiction import JurisdictionProfile
    from typehaus.checks.registry import CheckReport, Preferences
    from typehaus.resolve.model import ResolvedModel

COVER_TITLE = "Cover sheet"
CONT_TITLE = "Sheet index (cont.)"

#: START HERE: views, and what a reader finds there. A series shows its span; one this set
#: does not print is left out.
_START = ((("site.plan",), "Site plan"), (("plan.*", "roof.plan"), "Floor and roof plans"),
          (("elevation.*",), "Elevations"), (("section.*",), "Sections"),
          (("foundation.plan*",), "Foundation"), (("framing.*",), "Floor framing"),
          (("bracing.*",), "Wall bracing"))

#: Safety bound on continuation pages; a real set needs one or two.
_MAX_PAGES = 40


@dataclass(frozen=True)
class CoverPlan:
    """What G-001 and its continuations letter, decided with the sheet list in hand."""

    items: OpenItems
    engineering: str                  #: the title block's engineering line
    register: str                     #: number of the engineering register sheet, or ""
    trusses: str                      #: structures with trussed roofs
    deferral_rule: str
    blocks: tuple[tuple[str, list[Row]], ...]
    facing: str                       #: project-axis key of the face drawn
    caption: str
    elevation_sheet: str              #: where that face is drawn, "2/A-201", or ""
    cards: tuple[tuple[str, str, str], ...]   #: START HERE: (link target, shown, answers)
    pages: tuple[IndexPage, ...] = ()
    layout: CoverLayout | None = None


def cover_inputs(model: ResolvedModel, profile: JurisdictionProfile | None,
                 preferences: Preferences | None, house_dir: Path | None,
                 report: CheckReport | None) -> tuple[JurisdictionProfile, CheckReport]:
    """The jurisdiction and registry run the cover is composed against.

    The profile defaults the way ``write_permit_set`` resolves it. A caller without a
    ``report`` gets one run here, which the engineering-register test shares.
    """
    from typehaus.checks import run_from_model
    from typehaus.checks.registry import Preferences
    from typehaus.checks.run import resolve_profile

    if profile is None:
        profile = resolve_profile(preferences or Preferences())
    if report is None:
        report = run_from_model(model, [], house_dir, profile=profile.name,
                                preferences=preferences)
    return profile, report


def plan_cover(model: ResolvedModel, profile: JurisdictionProfile, report: CheckReport,
               paper: tuple[float, float], rest: list[tuple[str, str]]) -> CoverPlan:
    """Lay the cover out and paginate the index of ``rest`` (every sheet after it)."""
    from typehaus.checks import evaluate_permit_checklist

    checklist = evaluate_permit_checklist(report, profile)
    street = street_facing(model)
    facing = (street or "south") if model.walls else ""
    name = display_facing(model, facing).upper() if facing else ""
    index = view_index(model)
    plan = CoverPlan(
        items=open_items(checklist, surveyed=getattr(
            model.plan.project.site, "parcel_basis", None) == "survey"),
        engineering=engineering_status() or engineering_line(checklist),
        register=index.cite("schedule.engineering"),
        trusses=truss_buildings(model), deferral_rule=profile.deferral_rule,
        blocks=data_blocks(model, profile), facing=facing,
        caption=f"{name} ELEVATION{', FACING THE STREET' if street else ''}",
        elevation_sheet=index.cite(f"elevation.{name.lower()}") if facing else "",
        cards=start_cards(index))
    layout = lay_out(paper, plan.blocks, plan)
    _x0, y0, _x1, y1 = cover_box(paper)
    ix0, iy0, ix1, iy1 = layout.index
    pages = converge(rest, first_height_in=iy1 - iy0 - HEADING_IN,
                     later_height_in=y1 - y0 - HEADING_IN, width_in=ix1 - ix0)
    return replace(plan, layout=layout.risen(pages[0].height_in + HEADING_IN),
                   pages=tuple(pages))


def start_cards(index: ViewIndex) -> tuple[tuple[str, str, str], ...]:
    cards = []
    for selectors, answers in _START:
        found = index.sheets(*selectors)
        if found:
            last = found[-1].partition("-")[2]
            shown = found[0] if len(found) == 1 else f"{found[0]} to {last}"
            cards.append((found[0], shown, answers))
    return tuple(cards)


def converge(rest: list[tuple[str, str]], *, first_height_in: float, later_height_in: float,
             width_in: float) -> list[IndexPage]:
    """The smallest page count ``k`` whose index, with ``k - 1`` continuation entries, fills ``k``.

    More continuation entries never shrink the index, so the search is monotone.
    """
    for pages_n in range(1, _MAX_PAGES + 1):
        index = [(COVER, COVER_TITLE),
                 *((continuation_number(COVER, page), CONT_TITLE)
                   for page in range(1, pages_n)), *rest]
        pages = paginate(index, first_height_in=first_height_in,
                         later_height_in=later_height_in, width_in=width_in)
        if len(pages) == pages_n:
            return pages
        if len(pages) < pages_n:
            raise RuntimeError(f"sheet index shrank to {len(pages)} page(s) at {pages_n}")
    raise RuntimeError("sheet index does not converge: no room for rows on a cover page")


def add_cover(sheets: list[SheetSpec], model: ResolvedModel, profile: JurisdictionProfile,
              report: CheckReport, paper: tuple[float, float]) -> list[SheetSpec]:
    """``sheets`` with G-001 (its first element) replaced by the planned cover pages."""
    if not sheets or sheets[0].number != COVER:
        return sheets
    rest = sheets[1:]
    plan = plan_cover(model, profile, report, paper,
                      [(sheet.number, sheet.title) for sheet in rest])
    cover = [SheetSpec(continuation_number(COVER, page),
                       COVER_TITLE if page == 0 else CONT_TITLE,
                       page=partial(_write_cover, plan=plan, page=page),
                       paper=paper, sets=sheets[0].sets)
             for page in range(len(plan.pages))]
    return [*cover, *rest]
