"""What the cover says of the project, the building, its floor area, the code and the loads.

Decision #32 governs it: a field the model does not carry is named once as not stated, never
given a plausible placeholder.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from typing import TYPE_CHECKING, Any

from typehaus.checks.soil import (
    governing_frost_depth_in,
    site_soil_bearing_psf,
    site_soil_class,
)
from typehaus.emit.draw.open_items import (
    PROJECT_DATA,
    house_address,
    item_number,
    item_ref,
    open_cell,
)
from typehaus.emit.draw.site_metrics import building_heights, lot_area_ft2
from typehaus.emit.draw.typography import and_list, feet_inches_8th
from typehaus.emit.draw.view_titles import sentence, storey_name
from typehaus.jurisdictions.plain_words import SURVEY
from typehaus.model.enums import SLEEPING_OCCUPANCIES
from typehaus.quantities import M_PER_IN, SF_PER_M2

if TYPE_CHECKING:  # pragma: no cover — annotations only
    from typehaus.jurisdictions import JurisdictionProfile
    from typehaus.resolve.model import ResolvedModel

NOT_STATED = "not stated"
UNDER_NAME = 3   #: how many of :func:`data_blocks` go under the project's name
_BEDROOMS = frozenset(kind.value for kind in SLEEPING_OCCUPANCIES)


@dataclass(frozen=True)
class Row:
    label: str
    value: str


def project_rows(model: ResolvedModel) -> list[Row]:
    project = model.plan.project
    site = project.site

    def stated(holder: Any, field: str) -> str:
        return " ".join(str(getattr(holder, field, None) or NOT_STATED).split())

    lot = lot_area_ft2(site)
    rows = [Row("Address", house_address(model) or NOT_STATED),
            Row("Owner", stated(project, "owner")),
            Row("Prepared by", stated(project, "preparer")),
            Row("Lot area", f"{lot:,.0f} sq ft" if lot else NOT_STATED),
            Row("Zoning district", stated(site, "zoning_district")),
            Row("Parcel ID", stated(site, "pin")),
            Row("Legal description", stated(site, "legal_description"))]
    missing = [row.label if row.label == "Parcel ID" else row.label.lower()
               for row in rows if row.value == NOT_STATED]
    said = [row for row in rows if row.value != NOT_STATED and row.label != "Address"]
    if missing:
        listed = ", ".join(missing)
        number = open_cell(PROJECT_DATA, "")
        said.append(Row("Not stated", f"{number}: {listed}" if number else sentence(listed)))
    return said


def address(model: ResolvedModel) -> str:
    """As the title block has it, "TBD" and all."""
    project = model.plan.project
    found = getattr(project.site, "address", None) or getattr(project, "address", None)
    return " ".join(str(found or "").split())


def subtitle(model: ResolvedModel) -> str:
    """Under the project's name: the address, and a lot that is no real parcel."""
    placeholder = getattr(model.plan.project.site, "parcel_basis", None) == "placeholder"
    return " · ".join(filter(None, (
        address(model), "Placeholder lot · No survey" if placeholder else "")))


def building_rows(model: ResolvedModel) -> list[Row]:
    """What stands on the lot, in the residential code's terms: it assigns no groups or types."""
    concrete = any(w.is_foundation for w in model.walls)
    framed = any(m.category == "stud" for w in model.walls for m in w.members)
    rows = [Row("Occupancy", "One-family dwelling. The residential code assigns no occupancy "
                             "group"),
            Row("Construction", ("Wood frame" if framed else NOT_STATED)
                + (" on a concrete foundation" if concrete else "")
                + ". The residential code assigns no construction type")]
    if floors := _floors(model):
        rows.append(Row("Floors", floors))
    if (heights := building_heights(model)) is not None:
        rows.append(Row("Height", f"{feet_inches_8th(heights[0] / M_PER_IN)}, finished grade to "
                                  "ridge"))
    beds = sum(str(room.occupancy) in _BEDROOMS for room in model.rooms)
    return [*rows, Row("Bedrooms", str(beds))] if beds else rows


def _floors(model: ResolvedModel) -> str:
    """The house's floors in words, lowest first; one that is all garage is not one."""
    house = {b.tag for b in model.plan.buildings() if b.kind == "dwelling"}
    names = []
    for storey in sorted(model.plan.storeys, key=lambda s: s.elevation.meters):
        rooms = [r for r in model.rooms if r.storey == storey.tag and r.occupancy != "garage"]
        if rooms and model.plan.building_of(storey.tag) in house:
            names.append(storey_name(storey.tag).lower())
    return sentence(and_list(names))


def area_rows(model: ResolvedModel) -> list[Row]:
    """Heated floor by storey, to the outside of the framing; garage floors on their own."""
    from typehaus.emit.draw.plan_labels import room_name
    from typehaus.resolve.conditioned_area import conditioned_floor_area

    found = conditioned_floor_area(model)
    if not found.area_ft2:
        return []
    levels = {s.tag: s.elevation.meters for s in model.plan.storeys}
    rows = [Row(storey_name(s.storey), f"{s.area_ft2:,.0f} sq ft")
            for s in sorted(found.storeys, key=lambda s: levels.get(s.storey, 0.0)) if s.area_ft2]
    rows.append(Row("Heated, total", f"{found.area_ft2:,.0f} sq ft, to outside of framing"))
    return rows + [Row(f"{sentence(room_name(model, r.tag).lower())}",
                       f"{r.area_m2 * SF_PER_M2:,.0f} sq ft inside, not in the total")
                   for r in model.rooms if r.occupancy == "garage"]


def survey_status(model: ResolvedModel) -> tuple[str, str]:
    """What the lot lines rest on: a headline, and the line under it."""
    site = model.plan.project.site
    basis = getattr(site, "parcel_basis", None)
    if basis == "survey":
        when = getattr(site, "survey_date", None)
        by = ", ".join(p for p in (site.survey_by, us_date(when) if when else None) if p)
        return "LOT SURVEYED", f"Survey: {by}." if by else "Surveyor and date not stated."
    waits = "Setbacks and lot coverage are to be checked against a survey" + (
        f", {item_ref(SURVEY)}." if item_number(SURVEY) else ".")
    return {"placeholder": ("PLACEHOLDER LOT, NO SURVEY",
                            f"The lot drawn is an example, not a real parcel. {waits}"),
            "plat": ("SURVEY PENDING", f"Lot lines are from records. {waits}")}.get(
                str(basis), ("SURVEY PENDING", f"Source of the lot lines not stated. {waits}"))


def us_date(iso: str) -> str:
    """``March 31, 2020`` from an ISO date; anything else as it came."""
    try:
        day = date.fromisoformat(iso)
    except ValueError:
        return iso
    return f"{day:%B} {day.day}, {day.year}"


def code_rows(profile: JurisdictionProfile) -> list[Row]:
    rows = [Row("Place", profile.name)] if profile.extends else []
    rows.append(Row("Building code", profile.code_name))
    if profile.code_caveat:
        rows.append(Row("Checked", profile.code_caveat))
    if profile.effective_date:
        rows.append(Row("In effect", us_date(profile.effective_date)))
    rows.append(Row("Based on", profile.irc_base))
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
    if (frost_in := governing_frost_depth_in(model.plan, profile)) is not None:
        add("Frost depth", f"{frost_in:g} in below finished grade")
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
    """The :data:`UNDER_NAME` blocks that go under the project's name, then code and criteria."""
    return (("PROJECT", project_rows(model)), ("BUILDING", building_rows(model)),
            ("FLOOR AREA", area_rows(model)), ("CODE", code_rows(profile)),
            ("DESIGN CRITERIA", design_rows(model, profile)))


def truss_scope(model: ResolvedModel) -> tuple[str, ...]:
    """``Roof trusses: Garage (2 roofs)`` and ``Floor trusses: main floor``: what the truss
    maker designs, as S-001 orders it."""
    from collections import Counter

    from typehaus.emit.draw.schedules.truss_criteria import ordered_floor_trusses
    from typehaus.resolve.roof_geometry import roof_is_trussed

    names = {b.tag: b.name for b in model.plan.project.buildings}
    storeys = {s.tag: s.building for s in model.plan.storeys}
    found = Counter(names.get(storeys.get(roof.storey, ""), model.plan.project.building.name)
                    for roof in model.roofs if roof_is_trussed(model, roof))
    roofs = ", ".join(name if n == 1 else f"{name} ({n} roofs)"
                      for name, n in sorted(found.items()))
    ordered = {floor.tag for floor in ordered_floor_trusses(model)}
    floors = dict.fromkeys(storey_name(f.storey).lower() for f in model.floors
                           if f.tag in ordered)
    return tuple(line for line in (roofs and f"Roof trusses: {roofs}",
                                   floors and f"Floor trusses: {', '.join(floors)}") if line)
