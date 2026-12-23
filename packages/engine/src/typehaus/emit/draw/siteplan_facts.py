"""What C-101 states in words: zoning figures, setbacks, elevations, and what is still open."""

from __future__ import annotations

import math
import re

from shapely.geometry import LineString, Point, Polygon

from typehaus.emit.draw.issue_status import SURVEY
from typehaus.emit.draw.open_items import (
    PROJECT_DATA,
    OpenItem,
    house_address,
    open_cell,
    open_items_table,
)
from typehaus.emit.draw.opening_level import COMPASS_WORDS, garage_floor
from typehaus.emit.draw.schedule_block import ScheduleBlock, ScheduleTable
from typehaus.emit.draw.site_metrics import FT_PER_M, buildings, coverage_table, lot_area_ft2
from typehaus.emit.draw.siteplan import _primary_footprint
from typehaus.emit.draw.siteplan_annotate import _nearest_point_to_edge, _project_onto_segment
from typehaus.emit.draw.siteplan_topo import contours_shown
from typehaus.emit.draw.structural_common import elevation_feet, feet_inches
from typehaus.model.project import Site
from typehaus.resolve.compass import facade_name
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.overlay import union_all
from typehaus.resolve.room_floor import room_finished_floor_elevation

EROSION_WORDS = {"silt_fence": "Silt fence", "construction_entrance":
                 "Rock construction entrance", "inlet_protection": "Inlet protection"}
_DASH = "—"
DRIVE = "DRIVEWAY"


def unnamed(name: str | None) -> bool:
    return not name or name.strip().upper().startswith("TBD")


def elevation(metres: float) -> str:
    feet = metres * FT_PER_M
    return f"EL. {0.0 if abs(feet) < 0.05 else feet:+.1f}'".replace("+0.0", "0.0")


def surface_words(label: str) -> str:
    """``walk B, garage east`` -> ``walk``: a plan needs no leg letters."""
    return re.sub(r"\bhp\d*\b", "heat pump", re.sub(r"^(walk) [A-Z]\b.*", r"\1", label,
                                                     flags=re.I), flags=re.I)


def floor_levels(model: ResolvedModel, building) -> list[tuple[str, str]]:
    """The floors a visitor walks onto under this roof: the house's finished one, then a
    garage's as the foundation plan pours it."""
    inside = [r for r in model.rooms if len(r.clear_face) >= 3 and building.footprint.covers(
        Polygon(r.clear_face).representative_point())]
    grade = model.plan.project.site.grade
    lowest = (grade.meters if grade is not None else 0.0) - 0.6
    out = []
    levels = [room_finished_floor_elevation(model, r) for r in inside if r.occupancy != "garage"]
    if first := [z for z in levels if z is not None and z > lowest]:
        out.append(("First floor", _hundredths(min(first))))
    if parked := [garage_floor(model, r) for r in inside if r.occupancy == "garage"]:
        words, z = min(parked, key=lambda level: level[1])
        out.append((words, _hundredths(z)))
    return out


def _hundredths(metres: float) -> str:
    """A built level as the foundation plan prints it; ground is given to a tenth."""
    return "0.00'" if abs(metres) < 0.0015 else elevation_feet(metres)


def _lot_edge(site: Site, edge: int) -> tuple[tuple[float, float], tuple[float, float], str]:
    """A lot line's ends, and the side of the lot it bounds."""
    parcel = [p.xy_m for p in site.parcel]
    a, b = parcel[edge % len(parcel)], parcel[(edge + 1) % len(parcel)]
    # Off the lot is the side its interior is not on, whichever way the corners run.
    out = 1.0 if Polygon(parcel).exterior.is_ccw else -1.0
    return a, b, COMPASS_WORDS[facade_name(((b[1] - a[1]) * out, (a[0] - b[0]) * out), site)]


def yard_corners(model: ResolvedModel) -> list[tuple[float, float]]:
    """The corners of every wall that stands clear of the buildings, at its face."""
    built = union_all([b.footprint for b in buildings(model)]).buffer(0.3)
    return [p for wall in model.walls for layer in wall.layers for p in layer.polygon
            if not built.covers(LineString(wall.axis).centroid) and not built.covers(Point(p))]


def nearest_yard_wall(model: ResolvedModel, a, b) -> tuple[tuple[float, float], float] | None:
    """The yard wall's corner nearer the lot line ``a`` to ``b`` than any building is, and how far
    off it stands."""
    near = _nearest_point_to_edge(yard_corners(model), a, b)
    if near is None:
        return None
    away, kept = math.dist(near, _project_onto_segment(near, a, b)), kept_m(model, a, b)
    return (near, away) if kept is None or away < kept - 0.01 else None


def kept_m(model: ResolvedModel, a, b) -> float | None:
    """The lot line ``a`` to ``b`` to the nearest building."""
    line = LineString([a, b])
    return min((b.footprint.distance(line) for b in buildings(model)), default=None)


def setback_rows(model: ResolvedModel, site: Site) -> list[tuple[str, ...]]:
    rows = []
    for spec in site.setbacks if len(site.parcel) >= 3 else ():
        a, b, side = _lot_edge(site, spec.edge)
        kept = kept_m(model, a, b)
        rows.append((f"{(spec.label or 'Yard').capitalize()}, {side}",
                     feet_inches(spec.distance.meters),
                     feet_inches(kept) if kept is not None else _DASH))
    return rows


def _kept_note(model: ResolvedModel, site: Site) -> str:
    """What the setbacks provided are measured to, and any yard wall that stands nearer."""
    out = "Provided: lot line to the nearest building."
    for spec in site.setbacks:
        a, b, side = _lot_edge(site, spec.edge)
        if (found := nearest_yard_wall(model, a, b)) is not None:
            line = f"{spec.label.lower()} line" if spec.label else f"{side} lot line"
            out += f" Yard walls stand {feet_inches(found[1])} from the {line}."
    return out


def _elevations(model: ResolvedModel, site: Site) -> ScheduleTable | None:
    rows = []
    for building in buildings(model):
        whose = "" if building.label.startswith("HOUSE") else f"{building.label.capitalize()}, "
        rows += [((whose + words.lower()) if whose and not words.startswith("Garage") else
                  words, value) for words, value in floor_levels(model, building)]
    around = _primary_footprint(model)
    house = [w for w in model.walls if w.is_foundation and around is not None
             and around.buffer(0.3).covers(LineString(w.axis))]
    if house:
        top = max(w.z1_m for w in house)
        rows.append(("Top of foundation wall", _hundredths(top)))
    low = [z for r in model.rooms if len(r.clear_face) >= 3
           and (z := room_finished_floor_elevation(model, r)) is not None]
    if low and site.grade is not None and min(low) < site.grade.meters - 0.6:
        rows.append(("Lowest floor", _hundredths(min(low))))
    if site.grade is not None:
        rows.append(("Finished grade at the house", elevation(site.grade.meters)[4:]))
    return ScheduleTable("ELEVATIONS", ("Item", "Feet"), rows, notes=(
        "Measured from the top of the first floor framing, 0.0'." + (
            "" if site.parcel_basis == "survey" else
            " No survey yet: it "
            "must give this point's elevation in the city datum."),)) if rows else None


def site_tables(model: ResolvedModel, site: Site) -> list[ScheduleBlock]:
    keys = {"Not stated": PROJECT_DATA, "Not surveyed": SURVEY}

    def cell(value: str) -> str:
        return open_cell(keys[value]) if value in keys else value

    rows = [(_words(row[0]), cell(_words(row[1])), _words(row[2]))
            for row in coverage_table(model, site)]
    limited = any(row[2] for row in rows)
    tables: list[ScheduleBlock] = [ScheduleTable(
        "LOT AND ZONING", ("Item", "This plan", *(["Allowed"] if limited else [])),
        rows if limited else [row[:2] for row in rows],
        notes=("Total impervious counts overlaps once.",) if any(
            row[0].startswith("Total impervious") for row in rows) else ())]
    setbacks = setback_rows(model, site)
    if setbacks:
        tables.append(ScheduleTable("SETBACKS", ("Lot line", "Required", "Provided"), setbacks,
                                    notes=(_kept_note(model, site),)))
    levels = _elevations(model, site)
    if levels is not None:
        tables.append(levels)
    if site.erosion_controls:
        tables.append(ScheduleTable("EROSION CONTROL", ("Measure", "Requirement"), [
            (EROSION_WORDS.get(e.kind, e.kind), _requirement(e)) for e in site.erosion_controls]))
    if (gaps := open_items_table(model, site_open_items(model))) is not None:
        tables.append(gaps)
    return tables


def _words(text: str) -> str:
    """A table's capitals as a sentence, units and zoning codes kept."""
    if not re.search(r"[A-Z]{4}", text):
        return re.sub(r"\bSF\b", "sf", text).replace("MAX", "max.")
    text = text.capitalize()
    return re.sub(r"\bh(\d)\b", r"H\1", text)


def _requirement(control) -> str:
    """The author's words less the measure's own name, already in the first column."""
    text = control.description.strip()
    name = EROSION_WORDS.get(control.kind, "").lower()
    if name and text.lower().startswith(name):
        text = text[len(name):].strip(" ,;:")
    for short, word in (("W", "west"), ("E", "east"), ("S", "south"), ("N", "north")):
        text = re.sub(rf"\b{short}\b", word, text)
    text = re.sub(r"(\d) ft\b", r"\1'", text)
    text = re.sub(r"(\d) in\b\.?", r'\1"', text)
    return text[:1].upper() + text[1:] or _DASH


def site_open_items(model: ResolvedModel) -> list[OpenItem]:
    project, items = model.plan.project, []
    site = project.site
    if site.parcel_basis != "survey":
        items.append(OpenItem("Certified survey of the lot: lot lines, existing grades, trees and "
                              "top of block elevation.", "Land surveyor", key=SURVEY))
    if lacking := [words for words, value in (
            ("address", house_address(model)),
            ("parcel number", site.pin), ("legal description", site.legal_description),
            ("lot area", lot_area_ft2(site)), ("zoning district", site.zoning_district),
            ("owner", getattr(project, "owner", None)),
            ("who prepared the drawings", getattr(project, "preparer", None))) if not value]:
        items.append(OpenItem(f"Project data not stated: {', '.join(lacking)}.", "Owner",
                              key=PROJECT_DATA))
    if not site.streets or any(unnamed(s.name) for s in site.streets):
        items.append(OpenItem("Street: its name is not stated.", "Owner"))
    if any(s.kind == "driveway" for s in site.impervious_surfaces):
        items.append(OpenItem("Curb cut: width and location.", "City public works"))
    return items


def site_notes(model: ResolvedModel, site: Site) -> list[str]:
    from typehaus.emit.draw.view_index import view_index

    index = view_index(model)
    storm = index.series("drainage")
    survey = site.parcel_basis == "survey"
    basis = {
        "survey": f"Lot lines are from the certified survey by {site.survey_by or 'the surveyor'}"
                  f"{', dated ' + site.survey_date if site.survey_date else ''}. It governs over "
                  "this sheet.",
        "plat": "SURVEY PENDING. (R) marks a record dimension, not measured on the ground. "
                "Setbacks and coverage are computed from the record lot. The certified survey "
                "governs over this sheet.",
        "placeholder": "SURVEY PENDING. The lot shown is a placeholder: no lot line, setback or "
                       "coverage figure is measured. The certified survey governs over this "
                       "sheet.",
    }.get(site.parcel_basis or "", "SURVEY PENDING. The source of the lot shown is not stated. "
                                   "The certified survey governs over this sheet.")
    return [
        basis,
        "Grades shown are proposed finished grades" + ("." if survey else
                                                       ", not survey shots."),
        "TOP and FLOOR elevations are of finished structure, not grade." if any(
            s.kind != "grade" for s in site.spot_elevations) else "",
        "Contours are design contours, not surveyed." if contours_shown(site) and not survey
        else "",
        "Erosion control stands before any soil is disturbed and stays until the site is "
        "stabilized." if site.erosion_controls else "",
        "Call 811 before digging.",
        f"Foundation and roof drainage: {storm}." if storm else "",
    ]

