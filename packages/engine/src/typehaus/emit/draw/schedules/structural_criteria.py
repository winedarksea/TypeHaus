"""S-001's design criteria and loads: what the site, the code and the calculations state."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from typehaus.checks.soil import (
    cast_well_assumption,
    governing_frost_depth_in,
    retained_soil_words,
    site_soil_basis,
    site_soil_bearing_psf,
    site_soil_class,
    soil_bearing_basis,
)
from typehaus.emit.draw.open_items import OpenItem, open_cell
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.structural_common import (
    drifted_design_snow_psf,
    roof_snow_drift,
    truss_snow,
)
from typehaus.emit.draw.structural_words import member_words
from typehaus.emit.draw.typography import and_list
from typehaus.emit.draw.view_titles import roof_name
from typehaus.resolve.model import ResolvedModel, ResolvedRoof
from typehaus.resolve.roof_snow import flat_roof_snow_psf, roof_snow_thermal_factor
from typehaus.wind import wind_basis

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.jurisdictions import JurisdictionProfile
    from typehaus.preferences import Preferences

#: The items the cells cite.
CRITERIA, SITE_TABLE = "structure.criteria", "structure.r301_2"
SURCHARGES = "structure.snow"
#: IRC Table R301.2(1) columns nothing in the model or the profile carries.
_UNREAD = ("termite risk", "flood hazard", "mean annual temperature")
_GUARD_LB = 200.0


def _site(model: ResolvedModel) -> Any:
    return getattr(getattr(model.plan, "project", None), "site", None)


def _freezing_index(site: Any) -> float | None:
    return getattr(site, "air_freezing_index_f_days", None)


def _value(value: float | None, words: str) -> str:
    return open_cell(CRITERIA) if value is None else words.format(value)


def _temp_f(temperature: Any) -> float | None:
    value = getattr(temperature, "fahrenheit", getattr(temperature, "f", None))
    return None if value is None else round(float(value), 1)


def _names(model: ResolvedModel, roofs: list[ResolvedRoof]) -> str:
    words = [roof_name(model, r.tag).lower() for r in roofs]
    return and_list(words)


def design_criteria_table(model: ResolvedModel, profile: JurisdictionProfile | None,
                          preferences: Preferences | None = None) -> ScheduleTable:
    site = _site(model)
    basis = wind_basis(site) if site is not None else None
    bearing = site_soil_bearing_psf(model.plan, profile)
    enforced = f"{profile.enforced_code}; checked against the " if (
        profile and profile.enforced_code) else ""
    rows = [("Building code", enforced + ", ".join(
        t for t in (getattr(profile, "edition", ""),
                    (getattr(profile, "irc_base", "") or "").replace("+", "with")) if t)
             or open_cell(CRITERIA)),
            *_snow_rows(model, site, preferences),
            ("Wind", open_cell(CRITERIA) if basis is None else
             f"{basis.speed_mph:.0f} mph ultimate, 3-second gust; Exposure {basis.exposure}; Risk "
             f"Category {basis.risk_category}; topographic factor 1.0"),
            ("Seismic design category",
             getattr(profile, "seismic_design_category", None) or open_cell(CRITERIA)),
            ("Frost depth", _value(governing_frost_depth_in(model.plan, profile), '{:.0f}"')),
            ("Air-freezing index", "To be confirmed" if (index := _freezing_index(site)) is None
             else f"{index:,.0f} °F-days"),
            ("Soil bearing", open_cell(CRITERIA) if bearing is None else
             f"{bearing:,.0f} psf, {soil_bearing_basis(model.plan, profile)}"
             + _court_bearing(model, profile)),
            ("Soil class", _soil_class(model, profile)),
            *([("Retained soil", retained_soil_words(model.plan, profile))]
              if getattr(site, "backfill_class", None) else []),
            ("Outdoor design temperature",
             f"Winter {_value(_temp_f(getattr(site, 'design_temp_heating', None)), '{:g} °F')}; "
             f"summer {_value(_temp_f(getattr(site, 'design_temp_cooling', None)), '{:g} °F')}")]
    if weathering := getattr(profile, "weathering", ""):
        rows.append(("Concrete weathering", weathering))
    if barrier := getattr(profile, "ice_barrier", ""):
        rows.append(("Ice barrier under roofing", barrier))
    return ScheduleTable("DESIGN CRITERIA, IRC TABLE R301.2(1)", ("ITEM", "DESIGN VALUE"),
                         tuple(rows))


def _court_bearing(model: ResolvedModel, profile: JurisdictionProfile | None) -> str:
    """The owner's other bearing figure, beside the presumed one, where it is what a cast
    window well's footing rests on."""
    assumed, refused = cast_well_assumption(model.plan, profile)
    if assumed is None or refused or not any(w.cast is not None for w in model.window_wells):
        return ""
    return f"; {assumed:,.0f} psf under the egress court footing, the owner's assumption"


def _soil_class(model: ResolvedModel, profile: JurisdictionProfile | None) -> str:
    name = site_soil_class(model.plan, profile)
    if not name:
        return open_cell(CRITERIA)
    basis = site_soil_basis(model.plan, profile)
    if basis is not None and basis.provenance == "geotechnical":
        return name + {None: "", True: ", expansive", False: ", not expansive"}[basis.expansive]
    return f"{name}, assumed; no soils report"


def _snow_rows(model: ResolvedModel, site: Any,
               preferences: Preferences | None) -> list[tuple[str, str]]:
    ground = getattr(site, "ground_snow_load_psf", None)
    rows = [("Ground snow", _value(ground, "{:g} psf"))]
    if ground is None:
        return rows
    by_ct: dict[float, list[ResolvedRoof]] = {}
    for roof in sorted(model.roofs, key=lambda r: r.tag):
        by_ct.setdefault(roof_snow_thermal_factor(model, roof), []).append(roof)
    for c_t, roofs in sorted(by_ct.items()):
        rows.append((f"Flat-roof snow, {_names(model, roofs)}",
                     f"{flat_roof_snow_psf(float(ground), c_t):.0f} psf (exposure and importance "
                     f"factors 1.0, thermal factor {c_t:.1f})"))
    for roof in sorted(model.roofs, key=lambda r: r.tag):
        if text := _drift_words(model, roof, preferences):
            rows.append((f"Drifting snow, {roof_name(model, roof.tag).lower()}", text))
    return rows


def _drift_words(model: ResolvedModel, roof: ResolvedRoof, preferences: object) -> str | None:
    from typehaus.resolve.step_drift import drifts_on

    drift = roof_snow_drift(model, roof, preferences)
    trusses = " Snow on each truss is in the roof truss table." if truss_snow(
        model, roof, preferences) else ""
    if drift is not None and not drift.whole:
        return f"The drift on the {roof_name(model, drift.source).lower()} runs on.{trusses}"
    if drift is not None:
        refs = getattr(model.plan.by_tag(roof.tag), "bearing_refs", ()) or ()
        beams = [b for t in refs if (b := model.plan.by_tag(t)) is not None
                 and b.element_kind == "Beam"]
        size = f"{member_words(beams[0].size)} beams" if beams else "beams"
        return (f"Against the taller wall beside it, ASCE 7-16 Section 7.7.{trusses} Its {size} "
                f"and their posts: {drifted_design_snow_psf(preferences):.1f} psf, the average "
                "over the roof. That average is not a truss load.")
    if not (steps := drifts_on(model, roof.tag)):
        return None
    return "; ".join(
        f"{step.peak_psf:.1f} psf at the taller wall, falling to zero {step.width_ft:.1f} ft "
        f"out, added to flat-roof snow (ASCE 7-16 Section 7.7.1, {step.case})"
        for step in steps) + f".{trusses}"


def live_load_table(model: ResolvedModel) -> ScheduleTable:
    """The uniform loads the framing tables and calculations were read at."""
    from typehaus.loads import (
        DECK_DEAD_LOAD_PSF,
        DECK_LIVE_LOAD_PSF,
        FLOOR_DEAD_LOAD_PSF,
        FLOOR_LIVE_LOAD_PSF,
    )
    from typehaus.loads import STAIR_DEAD_LOAD_PSF as DEAD_PSF
    from typehaus.loads import STAIR_LIVE_LOAD_PSF as LIVE_PSF

    rows = [("Floors, every room", f"{FLOOR_LIVE_LOAD_PSF:.0f} psf", _floor_dead(
        model, FLOOR_DEAD_LOAD_PSF))]
    if any(s.service == "deck" for s in model.plan.elements_of_kind("FloorSystem")):
        rows.append(("Decks and balconies", f"{DECK_LIVE_LOAD_PSF:.0f} psf",
                     f"{DECK_DEAD_LOAD_PSF:.0f} psf"))
    if model.stairs:
        rows.append(("Stairs", f"{LIVE_PSF:.0f} psf", f"{DEAD_PSF:.0f} psf"))
    if model.plan.elements_of_kind("Railing"):
        rows.append(("Guards and handrails", f"{_GUARD_LB:.0f} lb at any point on top", "—"))
    return ScheduleTable("FLOOR, DECK AND STAIR LOADS, IRC TABLE R301.5",
                         ("USE", "LIVE LOAD", "DEAD LOAD"), tuple(rows))


def _floor_dead(model: ResolvedModel, usual: float) -> str:
    ordered = sorted({o.dead_psf for s in model.plan.elements_of_kind("FloorSystem")
                      if (o := getattr(s, "truss_order", None)) is not None
                      and o.dead_psf != usual})
    return f"{usual:.0f} psf" + (
        f"; floor trusses {', '.join(f'{d:g}' for d in ordered)} psf" if ordered else "")


def criteria_open_items(model: ResolvedModel, profile: JurisdictionProfile | None,
                        ) -> list[OpenItem]:
    site = _site(model)
    items = []
    lacking = [words for words, value in (
        ("ground snow load", getattr(site, "ground_snow_load_psf", None)),
        ("design wind", wind_basis(site) if site is not None else None),
        ("seismic design category", getattr(profile, "seismic_design_category", None)),
        ("frost depth", governing_frost_depth_in(model.plan, profile)),
        ("soil bearing value", site_soil_bearing_psf(model.plan, profile)),
        ("soil class", site_soil_class(model.plan, profile) or None),
        ("winter design temperature", _temp_f(getattr(site, "design_temp_heating", None))),
        ("summer design temperature", _temp_f(getattr(site, "design_temp_cooling", None))))
        if value is None]
    if lacking:
        items.append(OpenItem(f"Design criteria not stated: {', '.join(lacking)}.", "Designer",
                              key=CRITERIA))
    unread = list(_UNREAD)
    if _freezing_index(site) is None:
        unread.insert(2, "air-freezing index")
    items.append(OpenItem(f"IRC Table R301.2(1) also asks for {and_list(unread)}. "
                          f"They are not stated in this set.",
                          "Designer and building department", key=SITE_TABLE))
    if model.roofs:
        items.append(OpenItem(
            "Unbalanced and sliding snow are not worked out in this set (ASCE 7-16 Sections 7.6 "
            "and 7.9).", "Truss supplier for trusses, engineer for the rest", key=SURCHARGES))
    return items
