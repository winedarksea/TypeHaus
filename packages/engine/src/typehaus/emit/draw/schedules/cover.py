"""G-001, the cover: whose house, what it looks like, where to look, what is still open.

The elevation fills the left half under the project name, over the sheets to open first. The
right half is the sheet index, then project data, code and design criteria, then the open
items in three lists by who closes them, then the issue status beside the review-stamp
space. ``cover_sheets`` plans the page while the sheet list is built; this module says what
the blocks contain and letters them.

Decision #32 governs the data: a field the model does not carry prints :data:`NOT_STATED`,
never a plausible placeholder, and lot lines nobody surveyed say so.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, replace
from datetime import date
from typing import TYPE_CHECKING, Any

from typehaus.checks.soil import site_soil_bearing_psf, site_soil_class
from typehaus.emit.draw.cover_elevation import draw_elevation
from typehaus.emit.draw.issue_status import OpenItems
from typehaus.emit.draw.open_item_register import count_line
from typehaus.emit.draw.open_items import PROJECT_DATA, item_number, open_cell, register
from typehaus.emit.draw.pdf_navigation import add_link
from typehaus.emit.draw.schedules.cover_index import draw_index
from typehaus.emit.draw.sheet_furniture import draw_foot_bar
from typehaus.emit.draw.sheet_geometry import Rect, content_box, keep_out
from typehaus.emit.draw.sheet_style import (
    BODY,
    BODY_HEAD,
    HEADING,
    INK,
    MUTED,
    OBJECT_PEN,
    PROJECT_NAME,
    VIEW_TITLE,
    WARNING,
    text_kw,
    text_width,
)
from typehaus.emit.draw.sheet_writer import schedule_sheet
from typehaus.emit.draw.title_block import Stack, issue_lines, print_date

if TYPE_CHECKING:  # pragma: no cover — annotations only
    from typehaus.checks.jurisdiction import JurisdictionProfile
    from typehaus.emit.draw.cover_sheets import CoverPlan
    from typehaus.resolve.model import ResolvedModel

NOT_STATED = "not stated"

NAME_PT = 84.0
INSET_IN = 0.20         #: the cover's own margin inside the content box
HEADER_IN = 2.40        #: project name and address over the elevation
CAPTION_IN = 0.55       #: under the elevation: its caption and graphic scale
LEFT_SHARE = 0.57       #: the elevation's half
GUTTER_IN = 0.60
BLOCK_AIR_IN = 0.40     #: least air between stacked blocks
HEADING_IN = 0.38       #: a block's rule and heading, to its first line
START_IN = 1.00         #: the START HERE row
LABEL_IN = 1.25         #: label column of a data block
MARK_IN = 0.30          #: a numbered item's hanging indent


@dataclass(frozen=True)
class Row:
    label: str
    value: str
    warn: bool = False
    heading: bool = False   #: a second heading inside a column


@dataclass(frozen=True)
class CoverLayout:
    """The cover's blocks, paper inches."""

    elevation: Rect
    start: Rect
    index: Rect               #: all the index may use; the blocks under it rise to meet it
    data: tuple[Rect, ...]
    lists: tuple[Rect, ...]
    status: Rect

    def risen(self, index_in: float) -> CoverLayout:
        """The layout once the index is known to take ``index_in``: slack shared as air."""
        slack = max(0.0, self.index[3] - self.index[1] - index_in) / 3.0

        def up(rects: tuple[Rect, ...], by: float) -> tuple[Rect, ...]:
            return tuple((x0, y0 + by, x1, y1 + by) for x0, y0, x1, y1 in rects)

        return replace(self, data=up(self.data, slack * 2.0), lists=up(self.lists, slack))


def project_rows(model: ResolvedModel) -> list[Row]:
    from typehaus.emit.draw.site_metrics import lot_area_ft2

    project = model.plan.project
    site = project.site

    def stated(holder: Any, field: str) -> str:
        return " ".join(str(getattr(holder, field, None) or missing).split())

    missing = open_cell(PROJECT_DATA, NOT_STATED)
    lot = lot_area_ft2(site)
    address = getattr(site, "address", None) or getattr(project, "address", None)
    return [Row("Address", " ".join(str(address or missing).split())),
            Row("Parcel ID", stated(site, "pin")),
            Row("Legal description", stated(site, "legal_description")),
            Row("Zoning district", stated(site, "zoning_district")),
            Row("Lot area", f"{lot:,.0f} sq ft" if lot else NOT_STATED),
            Row("Owner", stated(project, "owner")),
            Row("Prepared by", stated(project, "preparer")), _survey_row(site)]


def building_rows(model: ResolvedModel) -> list[Row]:
    """Use and construction, in the residential code's terms: it assigns no groups or types."""
    concrete = any(w.is_foundation for w in model.walls)
    framed = any(m.category == "stud" for w in model.walls for m in w.members)
    return [Row("Occupancy", "One-family dwelling. The residential code assigns no occupancy "
                             "group"),
            Row("Construction", ("Wood frame" if framed else NOT_STATED)
                + (" on a concrete foundation" if concrete else "")
                + ". The residential code assigns no construction type")]


def area_rows(model: ResolvedModel) -> list[Row]:
    """Heated floor by storey, to the outside of the framing; garage floors on their own."""
    from typehaus.emit.draw.plan_labels import room_name
    from typehaus.emit.draw.view_titles import sentence, storey_name
    from typehaus.resolve.conditioned_area import conditioned_floor_area

    found = conditioned_floor_area(model)
    if not found.area_ft2:
        return []
    levels = {s.tag: s.elevation.meters for s in model.plan.storeys}
    rows = [Row("FLOOR AREA", "", heading=True)]
    rows += [Row(storey_name(s.storey), f"{s.area_ft2:,.0f} sq ft")
             for s in sorted(found.storeys, key=lambda s: levels.get(s.storey, 0.0)) if s.area_ft2]
    rows.append(Row("Heated, total", f"{found.area_ft2:,.0f} sq ft, to outside of framing"))
    return rows + [Row(f"{sentence(room_name(model, r.tag).lower())}",
                       f"{r.area_m2 * 10.7639:,.0f} sq ft inside, not in the total")
                   for r in model.rooms if r.occupancy == "garage"]


def _survey_row(site: Any) -> Row:
    """What the lot lines on C-101, and the lot area above, rest on."""
    basis = getattr(site, "parcel_basis", None)
    if basis == "survey":
        when = getattr(site, "survey_date", None)
        return Row("Survey", f"{site.survey_by or NOT_STATED}"
                             + (f", {us_date(when)}" if when else ""))
    return Row("Survey", {"placeholder": "None. Lot lines are a placeholder",
                          "plat": "None. Lot lines are from records"}.get(
                              str(basis), "None. Source of lot lines not stated"), warn=True)


def us_date(iso: str) -> str:
    """``March 31, 2020`` from an ISO date; anything else as it came."""
    try:
        day = date.fromisoformat(iso)
    except ValueError:
        return iso
    return f"{day:%B} {day.day}, {day.year}"


def code_rows(profile: JurisdictionProfile) -> list[Row]:
    rows = [Row("Building code", profile.edition),
            Row("In effect", us_date(profile.effective_date)),
            Row("Based on", profile.irc_base)]
    if profile.nec_base:  # its own cycle, and it can be ahead of the residential one
        rows.append(Row("Electrical", re.sub(r"\d{4}-\d\d-\d\d", lambda m: us_date(m[0]),
                                             profile.nec_base)))
    if profile.asce_edition:
        rows.append(Row("Loads", profile.asce_edition))
    return rows


def design_rows(model: ResolvedModel, profile: JurisdictionProfile) -> list[Row]:
    """The loads and soil the set is designed to; a value nobody states has no row."""
    site = model.plan.project.site
    rows: list[Row] = []

    def add(label: str, *parts: str | None) -> None:
        if said := [part for part in parts if part]:
            rows.append(Row(label, ", ".join(said)))

    snow, wind = site.ground_snow_load_psf, site.design_wind_speed_mph
    add("Ground snow", f"{snow:g} psf" if snow is not None else None)
    add("Wind", f"{wind:g} mph ultimate" if wind is not None else None,
        f"Exposure {site.wind_exposure}" if site.wind_exposure else None)
    add("Risk category", site.risk_category)
    add("Seismic category", profile.seismic_design_category)
    if profile.frost_depth_in is not None:
        add("Frost depth", f"{profile.frost_depth_in:g} in below finished grade")
    bearing = site_soil_bearing_psf(model.plan, profile)
    source = "stated for this site" if site.soil_bearing_psf is not None else (
        "presumed from IRC Table R401.4.1")
    add("Soil bearing", f"{bearing:,.0f} psf, {source}" if bearing is not None else None)
    soil = site_soil_class(model.plan, profile)
    reported = site.soil_basis is not None and site.soil_basis.provenance == "geotechnical"
    add("Soil class", f"{soil}, {'soils report' if reported else 'no soils report'}"
        if soil else None)
    cold, hot = site.design_temp_heating, site.design_temp_cooling
    add("Outdoor design", f"{cold.fahrenheit:.0f}°F winter" if cold is not None else None,
        f"{hot.fahrenheit:.0f}°F summer" if hot is not None else None)
    return rows


def data_blocks(model: ResolvedModel,
                profile: JurisdictionProfile) -> tuple[tuple[str, list[Row]], ...]:
    return (("PROJECT DATA", [*project_rows(model), *building_rows(model)]),
            ("CODE", [*code_rows(profile), *area_rows(model)]),
            ("DESIGN CRITERIA", design_rows(model, profile)))


def _letter_rows(ax, box: Rect, rows: list[Row]) -> float:
    column = Stack(ax, box[0], box[3], box[2] - box[0])
    for row in rows:
        if row.heading:
            column.y -= 0.12
            column.put(HEADING, row.label, gap=0.5)
            continue
        if ax is not None:
            ax.text(box[0], column.y, row.label, va="top", **text_kw(BODY, color=MUTED))
        column.put(BODY_HEAD if row.warn else BODY, row.value,
                   ink=WARNING if row.warn else INK, hanging=LABEL_IN)
    return column.y


def _letter_items(ax, column: Stack, names: tuple[str, ...], first: int | None) -> None:
    names = tuple(sorted(names, key=lambda name: item_number(name) or 0))
    for offset, name in enumerate(names):
        if ax is not None:
            number = item_number(name) or (first and first + offset)
            mark = f"{number}." if number else "–"
            ax.text(column.x, column.y, mark, va="top", **text_kw(BODY))
        column.put(BODY, name, hanging=MARK_IN if first or register() else 0.16, gap=0.2)


def truss_buildings(model: ResolvedModel) -> str:
    """``"Garage (2 roofs)"``: the structures with trussed roofs, or ``""``."""
    from collections import Counter

    from typehaus.resolve.roof_geometry import roof_is_trussed

    names = {b.tag: b.name for b in model.plan.project.buildings}
    storeys = {s.tag: s.building for s in model.plan.storeys}
    found = Counter(names.get(storeys.get(roof.storey, ""), model.plan.project.building.name)
                    for roof in model.roofs if roof_is_trussed(model, roof))
    return ", ".join(name if n == 1 else f"{name} ({n} roofs)"
                     for name, n in sorted(found.items()))


def _seal_lines(plan: CoverPlan) -> list[str]:
    """The title block's engineering line, said in full where there is room for it."""
    waiting = len(plan.items.to_seal) + len(plan.items.maker)
    held = register()
    others = (len(held.holds) - waiting if held is not None
              else len(plan.items.unresolved) + len(plan.items.other))
    if not plan.engineering.startswith("ENGINEERING NOT SEALED"):
        return [plan.engineering.removesuffix("SEE G-001").rstrip(" ,-")]
    count = f"{waiting} ENGINEERING ITEM{'' if waiting == 1 else 'S'} OPEN"
    if others:
        count += f", {others} OTHER ITEM{'' if others == 1 else 'S'} OPEN"
    return ["NOT SEALED - ENGINEERING REVIEW PENDING", count]


def _status_block(ax, box: Rect, _items: OpenItems, plan: CoverPlan) -> float:
    column = Stack(ax, box[0], box[3], box[2] - box[0])
    purpose, notes = issue_lines()
    column.put(VIEW_TITLE, purpose, gap=0.2)
    for line in (*_seal_lines(plan), *(n for n in notes if n != plan.engineering)):
        column.put(HEADING, line, gap=0.2)
    column.y -= 0.06
    column.put(BODY, print_date(), gap=0.6)
    if plan.items.to_seal:
        column.put(BODY, seal_note(plan))
    return column.y


def seal_note(plan: CoverPlan) -> str:
    where = f" Calculation results are on {plan.register}." if plan.register else ""
    return ("The engineering items listed above wait on a licensed engineer's seal. "
            f"{plan.items.seal_note}".rstrip() + where)


def _seal_list(ax, box: Rect, items: OpenItems, _plan: CoverPlan) -> float:
    column = Stack(ax, box[0], box[3], box[2] - box[0])
    if items.to_seal:
        _letter_items(ax, column, items.to_seal, 1)
    else:
        column.put(BODY, "None.")
    return column.y


def _maker_list(ax, box: Rect, items: OpenItems, plan: CoverPlan) -> float:
    column = Stack(ax, box[0], box[3], box[2] - box[0])
    if not (items.maker or plan.trusses):
        column.put(BODY, "None.")
        return column.y
    column.put(BODY_HEAD, f"Roof trusses: {plan.trusses}" if plan.trusses else "Roof trusses")
    _letter_items(ax, column, items.maker, len(items.to_seal) + 1)
    column.y -= 0.04
    column.put(BODY, maker_note(plan))
    return column.y


def maker_note(plan: CoverPlan) -> str:
    rule = f" ({plan.deferral_rule})" if plan.deferral_rule else ""
    return ("The truss maker's engineer is to design and seal these, with permanent bracing. "
            "They are not in this set. Submitting them after the permit needs the building "
            f"official's prior approval{rule}.")


def _other_list(ax, box: Rect, items: OpenItems, _plan: CoverPlan) -> float:
    column = Stack(ax, box[0], box[3], box[2] - box[0])
    if items.unresolved:
        column.put(BODY_HEAD, "Code items with no passing answer", ink=WARNING)
        _letter_items(ax, column, items.unresolved, None)
    _letter_items(ax, column, items.other, None)
    if not (items.unresolved or items.other):
        column.put(BODY, "None.")
    if line := count_line():
        column.y -= 0.04
        column.put(BODY_HEAD, line)
    return column.y


#: (heading, lettering)
OPEN_LISTS = (("ENGINEERING NOT YET SEALED", _seal_list),
              ("TRUSS MAKER'S DESIGN, NOT YET SUBMITTED", _maker_list),
              ("OTHER OPEN ITEMS", _other_list))


def cover_box(size: tuple[float, float]) -> Rect:
    x0, y0, x1, y1 = content_box(size)
    return x0 + INSET_IN, y0 + INSET_IN, x1 - INSET_IN, y1 - INSET_IN


def lay_out(size: tuple[float, float], blocks, plan: CoverPlan) -> CoverLayout:
    """Every block's box: the status and lists take their content, the index the rest."""
    x0, y0, x1, y1 = cover_box(size)
    split = x0 + (x1 - x0) * LEFT_SHARE
    right = split + GUTTER_IN
    third = (x1 - right - 2 * GUTTER_IN) / 3
    columns = [(right + i * (third + GUTTER_IN), right + i * (third + GUTTER_IN) + third)
               for i in range(3)]

    stamp = keep_out(size)
    status_x1 = stamp[0] - GUTTER_IN / 2 if stamp and stamp[0] - right > third else x1
    depth = -_status_block(None, (right, 0.0, status_x1, 0.0), plan.items, plan)
    status = (right, y0, status_x1, max(y0 + depth + HEADING_IN, stamp[3] if stamp else 0.0))

    def row(floor: float, depths: list[float]) -> tuple[Rect, ...]:
        return tuple((a, floor, b, floor + max(depths) + HEADING_IN) for a, b in columns)

    lists = row(status[3] + BLOCK_AIR_IN, [
        -letter(None, (a, 0.0, b, 0.0), plan.items, plan)
        for (a, b), (_heading, letter) in zip(columns, OPEN_LISTS, strict=True)])
    data = row(lists[0][3] + BLOCK_AIR_IN, [
        -_letter_rows(None, (a, 0.0, b, 0.0), rows)
        for (a, b), (_heading, rows) in zip(columns, blocks, strict=True)])
    start = (x0, y0, split, y0 + START_IN)
    return CoverLayout(
        elevation=(x0, start[3] + BLOCK_AIR_IN + CAPTION_IN, split, y1 - HEADER_IN),
        start=start, index=(right, data[0][3] + BLOCK_AIR_IN, x1, y1), data=data,
        lists=lists, status=status)


def _open_block(ax, box: Rect, heading: str) -> Rect:
    """Rule and heading; what is left of ``box``."""
    x0, y0, x1, y1 = box
    ax.plot([x0, x1], [y1, y1], color=INK, linewidth=OBJECT_PEN)
    ax.text(x0, y1 - 0.09, heading, va="top", **text_kw(HEADING))
    return x0, y0, x1, y1 - HEADING_IN


def _start_here(ax, sheet: str, box: Rect, cards: tuple[tuple[str, str, str], ...]) -> None:
    """The sheets to open first: number over what it answers, each one a link."""
    x0, y0, x1, y1 = _open_block(ax, box, "START HERE")
    step = (x1 - x0) / max(len(cards), 1)
    for index, (number, shown, answers) in enumerate(cards):
        x = x0 + index * step
        ax.text(x, y1, shown, va="top", **text_kw(VIEW_TITLE))
        ax.text(x, y1 - 0.27, answers, va="top", **text_kw(BODY))
        add_link(sheet, (x, y0, x + step - 0.1, y1), number)


def _write_cover(pdf, model: ResolvedModel, number: str, title: str, *,
                 plan: CoverPlan, page: int) -> None:
    """G-001 (``page`` 0) or a continuation G-001.n, which carries index alone.

    ``cover_sheets.plan_cover`` made every layout decision, so the index this letters is the
    one the page count was computed from.
    """
    with schedule_sheet(pdf, model, number, title, heading="") as fig:
        size = tuple(fig.get_size_inches())
        ax = fig.add_axes([0.0, 0.0, 1.0, 1.0], zorder=3)
        ax.set_xlim(0.0, size[0])
        ax.set_ylim(0.0, size[1])
        ax.axis("off")
        ax.patch.set_visible(False)
        box = cover_box(size)
        if page:
            inner = _open_block(ax, box, "SHEET INDEX, CONTINUED")
            draw_index(ax, number, plan.pages[page], x0=inner[0],
                       x1=inner[0] + plan.layout.index[2] - plan.layout.index[0], top=inner[3])
            return
        at = plan.layout
        _header(ax, model, box, at)
        if plan.facing:
            _elevation(fig, ax, model, number, at.elevation, plan)
        _start_here(ax, number, at.start, plan.cards)
        inner = _open_block(ax, at.index, "SHEET INDEX")
        draw_index(ax, number, plan.pages[0], x0=inner[0], x1=inner[2], top=inner[3])
        for rect, (heading, rows) in zip(at.data, plan.blocks, strict=True):
            _letter_rows(ax, _open_block(ax, rect, heading), rows)
        for rect, (heading, letter) in zip(at.lists, OPEN_LISTS, strict=True):
            letter(ax, _open_block(ax, rect, heading), plan.items, plan)
        _status_block(ax, _open_block(ax, at.status, "ISSUE STATUS"), plan.items, plan)


def _header(ax, model: ResolvedModel, box: Rect, at: CoverLayout) -> None:
    project = model.plan.project
    x0, top, measure = box[0], box[3], at.elevation[2] - box[0]
    pt = min(NAME_PT, measure / (text_width(project.name, PROJECT_NAME, 1.0) or measure))
    ax.text(x0, top, project.name, va="top", **text_kw(PROJECT_NAME, fontsize=pt))
    address = getattr(project.site, "address", None) or getattr(project, "address", None)
    if address:
        ax.text(x0, top - pt * 1.45 / 72.0, " ".join(str(address).split()), va="top",
                **text_kw(VIEW_TITLE))


def _elevation(fig, ax, model: ResolvedModel, sheet: str, box: Rect, plan: CoverPlan) -> None:
    drawn = draw_elevation(fig, model, plan.facing, box)
    if drawn is None:
        return
    scale, ground = drawn
    y = ground - 0.22
    ax.text(box[0], y, plan.caption, va="top", **text_kw(BODY_HEAD))
    if plan.elevation_sheet:
        x = box[0] + text_width(plan.caption, BODY_HEAD) + 0.15
        see = f"See {plan.elevation_sheet}"
        ax.text(x, y, see, va="top", **text_kw(BODY))
        add_link(sheet, (x, y - 0.16, x + text_width(see, BODY), y),
                 plan.elevation_sheet.rpartition("/")[2])
    draw_foot_bar(ax, scale, right=box[2], y=y - 0.05)
