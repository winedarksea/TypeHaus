"""G-005, a state's form (``JurisdictionProfile.forms``): the energy certificate
(``certificate``), whole-house and bath ventilation, block load.

Rates come from ``whole_house_ventilation.whole_house_summary``, the function the check grades.
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from typing import TYPE_CHECKING

from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.open_items import OpenItem, item_ref, open_cell, open_items_table
from typehaus.emit.draw.place import drawn_place
from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleBlock, ScheduleTable
from typehaus.emit.draw.schedules.certificate import certificate
from typehaus.emit.draw.schedules.component_words import equipment_name, join_words
from typehaus.emit.draw.schedules.energy_items import (
    AIR_LEAKAGE,
    BATH_EXHAUST,
    MANUAL_J,
    VENTILATION,
)
from typehaus.emit.draw.schedules.opening_facts import NONE, plain
from typehaus.emit.draw.view_titles import sentence, storey_name
from typehaus.resolve.model import ResolvedModel

if TYPE_CHECKING:  # pragma: no cover — annotations only
    from typehaus.preferences import Preferences


def ventilation_blocks(model: ResolvedModel,
                       preferences: Preferences | None = None) -> list[ScheduleBlock]:
    from typehaus.checks.code.mn_energy import air_leakage_summary
    from typehaus.checks.code.residential.whole_house_ventilation import whole_house_summary
    from typehaus.preferences import Preferences

    place = drawn_place(model)
    prefs = preferences if preferences is not None else Preferences()
    vent = memo(model, "whole-house ventilation",
                lambda: whole_house_summary(model, model.plan))
    posted, gaps = certificate(model, vent, air_leakage_summary(prefs, place.climate))
    blocks: list[ScheduleBlock] = [
        posted,
        ScheduleTable("WHOLE-HOUSE VENTILATION — MN 1322 R403.5", ("ITEM", "VALUE", "BASIS"),
                      _whole_house_rows(model, vent)),
        *air_and_load_tables(model, prefs, vent),
    ]
    if vent is None:
        gaps.append(OpenItem("Whole-house ventilation: no heated floor area is stated, so no "
                             "rate is given.", "Designer", key=VENTILATION))
    elif vent.provided_cfm is None:
        gaps.append(OpenItem("Whole-house ventilation: no rated ventilator is chosen.",
                             "Designer", key=VENTILATION))
    table = open_items_table(model, air_and_load_items(model, prefs, gaps))
    return [*blocks, table] if table is not None else blocks


def air_and_load_tables(model: ResolvedModel, prefs: Preferences,
                        vent=None) -> list[ScheduleBlock]:
    """What any place's set prints: bath exhaust, rooms lit by exception, the block load."""
    return [ScheduleTable("BATHROOM EXHAUST — IRC R303.3, IMC TABLE 403.3.1.1",
                          ("ROOM", "PROVIDED", "RESULT"),
                          _local_exhaust_rows(model, prefs),
                          notes=("Required: 20 cfm running all the time, or 50 cfm on a switch, "
                                 "or a window that opens.",)),
            *_light_table(model, prefs, vent), *_block_load_tables(model, prefs)]


def air_and_load_items(model: ResolvedModel, prefs: Preferences,
                       gaps: Iterable[OpenItem] = ()) -> list[OpenItem]:
    items = [OpenItem("Room-by-room heating and cooling loads, equipment selection and duct design "
              "(ACCA Manuals J, S and D) are not in this set. The block load here does not "
              "replace them. The mechanical permit needs them.",
                      "Mechanical contractor", key=MANUAL_J), *gaps]
    if unknown := [room for room, _rate, result in _local_exhaust_rows(model, prefs)
                   if result == open_cell(BATH_EXHAUST)]:
        items.append(OpenItem(f"Bathroom exhaust, {join_words(r.lower() for r in unknown)}: the "
                              "fan's airflow is not stated.", "Designer", key=BATH_EXHAUST))
    return items


# --- block load -----------------------------------------------------------------------

_LOADS = {"walls": "Walls above grade", "foundation_walls": "Foundation walls below grade",
          "foundation_walls_above_grade": "Foundation walls above grade", "roof": "Roof",
          "slab": "Basement slab", "windows": "Windows", "doors": "Doors"}


def _block_load_tables(model: ResolvedModel, prefs: Preferences) -> list[ScheduleBlock]:
    """What the building loses part by part, then the whole house's two totals."""
    from typehaus.energy import estimate_block_load

    load = estimate_block_load(model, prefs)
    hour = "" if load.solar_peak_hour is None else f" at {_clock(load.solar_peak_hour)} sun time"
    parts = [(c, c.ua_btu_per_hour_f * (c.heating_delta_f or 0.0)) for c in load.components]
    lost = load.heating_load_btu_per_hour - load.infiltration_btu_per_hour \
        - load.ventilation_btu_per_hour
    gained = load.cooling_load_btu_per_hour - load.solar_btu_per_hour \
        - load.solar_excursion_btu_per_hour - load.internal_sensible_btu_per_hour
    # A term the load leaves out for want of its input is an open item, not a zero.
    air = [(name, btuh, key) for name, btuh, key in (
        ("Air leakage", load.infiltration_btu_per_hour, AIR_LEAKAGE),
        ("Ventilation air", load.ventilation_btu_per_hour, VENTILATION))]
    left_out = [name.lower() for name, btuh, _key in air if round(btuh) == 0]
    counted_air = [name.lower() for name, btuh, _key in air if round(btuh) != 0]
    total = f", without {join_words(left_out)}" if left_out else ""
    rows: list[tuple[str, ...] | str] = [
        "Heating", ("Building parts", f"{lost:,.0f}"),
        *((name, f"{btuh:,.0f}" if round(btuh) else open_cell(key, "Not counted"))
          for name, btuh, key in air),
        (f"TOTAL HEATING{total}", f"{load.heating_load_btu_per_hour:,.0f}"),
        "Cooling", *((name, f"{btuh:,.0f}") for name, btuh in (
            (join_words(["Building parts", *counted_air]), gained),
            ("Sun through glass, average for the day", load.solar_btu_per_hour),
            ("Added for the sun's peak", load.solar_excursion_btu_per_hour),
            ("People and appliances", load.internal_sensible_btu_per_hour),
            ("Moisture", load.latent_btu_per_hour),
            (f"TOTAL COOLING{total}, {load.cooling_tons:.1f} tons", load.cooling_load_btu_per_hour
             + load.latent_btu_per_hour)))]
    notes = ["A block load: one figure for the whole house, worked out from the areas and "
             "insulation in this set. It shows the equipment is about the right size. "
             "Room-by-room loads: " + item_ref(MANUAL_J) + ".",
             f"The sun through glass peaks at {load.solar_peak_btu_per_hour:,.0f} Btu/h{hour}."]
    if load.unknown_inputs:
        notes.append("Not exact, for want of these values: " + ", ".join(dict.fromkeys(
            _in_words(text, _INPUTS, "a design value") for text in load.unknown_inputs)) + ".")
    notes += dict.fromkeys(_in_words(text, _CAVEATS, text)
                           for text in load.cooling_caveats)
    tables: list[ScheduleBlock] = [ScheduleTable(
        "WHOLE-HOUSE HEATING AND COOLING LOAD, ESTIMATED", ("LOAD", "BTU/H"), rows)]
    if edge := round(lost - sum(btuh for _c, btuh in parts)):
        edge_row = [("Edge of the floor slab", NONE, NONE, f"{edge:,}")]
    else:
        edge_row = []
    if parts:
        tables.append(ScheduleTable(
            "HEAT LOST THROUGH THE BUILDING PARTS",
            ("PART", "AREA, SF", "UA, BTU/H·°F", "HEAT LOSS, BTU/H"),
            [(_LOADS.get(c.kind, sentence(c.kind.replace("_", " "))), f"{c.area_ft2:,.0f}",
              f"{c.ua_btu_per_hour_f:,.1f}", f"{btuh:,.0f}") for c, btuh in parts] + edge_row))
    return [*tables, NoteBlock("HOW THE LOAD IS WORKED OUT", tuple(notes))]


def _clock(hour: float) -> str:
    minutes = round(hour * 60)
    return f"{(minutes // 60 - 1) % 12 + 1}:{minutes % 60:02d} {'am' if minutes < 720 else 'pm'}"


#: The load's own gap texts, by a word each holds.
_INPUTS = (("ground_surface_amplitude", "the yearly swing of the ground temperature"),
           ("monthly_normals", "the monthly outdoor temperatures"),
           ("soil_temp_f", "the ground temperature, stated two ways"),
           ("design temperatures", "the outdoor design temperatures"),
           ("infiltration", "the air leakage rate"), ("ach50", "the air leakage rate"),
           ("ventilation_cfm", "the ventilator's rated airflow and heat recovery"),
           ("buffer temperature", "the temperature of an unheated space, taken as outdoors"),
           ("SHGC", "the sun factor of some glass"), ("shgc", "the sun factor of some glass"),
           ("assembly", "the insulating value of an assembly"),
           ("R-value", "the insulating value of an assembly"),
           ("geometry", "the area of the roof or floor"))
_CAVEATS = (("latent_recovery_effectiveness",
             "The ventilator's moisture recovery is not published, so none is credited: the "
             "moisture load is on the high side."),
            ("sol-air", "The sun's heat on the roof is not counted: no value is given for "
             "how much of it the roofing takes in."),
            ("occupant-only", "Moisture is counted from people only: no summer design wet bulb "
             "is stated."))


def _in_words(text: str, words: tuple[tuple[str, str], ...], other: str) -> str:
    return next((said for key, said in words if key in text), other)


# --- ventilation ----------------------------------------------------------------------


def _unit_names(model: ResolvedModel, tags) -> str:
    types = {item.tag: item for item in model.plan.library.equipment_types}
    names = [equipment_name(model, types[e.type_ref]) for tag in tags
             if (e := model.plan.by_tag(tag)) is not None and e.type_ref in types]
    return ", ".join(dict.fromkeys(names)) or "None chosen"


def _whole_house_rows(model: ResolvedModel, vent) -> list[tuple[str, str, str]]:
    """R403.5's two rates against what the chosen equipment provides."""
    if vent is None:
        return [("Heated floor area", open_cell(VENTILATION), "No rate can be given")]
    area = ", ".join(f"{storey_name(s).lower()} {sf:,.0f}" for s, sf in vent.storey_areas_ft2)
    rows = [
        ("Heated floor area", f"{vent.conditioned_area_ft2:,.0f} SF",
         "To the outside of the framing or concrete, stair openings taken off once"
         + (f": {area}" if area else "")),
        ("Bedrooms", f"{vent.bedrooms}", "Rooms used as bedrooms"),
        ("Total rate required", f"{vent.total_rate_cfm:.0f} cfm",
         "0.02 cfm/sf + 15 cfm x (bedrooms + 1)"),
        ("Continuous rate required", f"{vent.continuous_rate_cfm:.0f} cfm",
         "At least half the total rate, never under 40 cfm"),
        ("Provided", f"{vent.provided_cfm:.0f} cfm" if vent.provided_cfm is not None
         else open_cell(VENTILATION), _unit_names(model, vent.unit_tags)),
    ]
    if vent.delivered_cfm is not None:
        rows.append(("Delivered through the ducts", f"{vent.delivered_cfm:.0f} cfm",
                     f"Maker's fan curve at {vent.delivered_static_in_wg:.2f} in. w.g."))
    if vent.reason and vent.provided_cfm is not None:
        rows.append(("Note", NONE, sentence(plain(model, vent.reason))))
    return rows


def _light_table(model: ResolvedModel, prefs: Preferences, vent) -> list[ScheduleBlock]:
    """The rooms R303.1 passes by an exception, with the figures the check graded."""
    from typehaus.checks.code.residential.ventilation import excepted_rooms
    from typehaus.checks.registry import CheckContext, run_scope
    from typehaus.emit.draw.plan_labels import room_name

    def excepted() -> tuple:
        with run_scope():
            return prefs, excepted_rooms(CheckContext(
                plan=model.plan, model=model, preferences=prefs, profile=drawn_place(model)))

    # ``prefs`` is kept beside the rooms so its id stays its own.
    rooms = memo(model, ("excepted rooms", id(prefs)), excepted)[1]
    if not rooms:
        return []
    rows = []
    for row in rooms:
        glazed, openable = row.needs_sf
        rows.append((room_name(model, row.tag), f"{row.area_sf:,.0f}",
                     f"{row.glazed_sf:.1f} of {glazed:.1f}",
                     f"{row.openable_sf:.1f} of {openable:.1f}",
                     "1" if row.footcandles is None else
                     f"2: {row.footcandles:.1f} footcandles of electric light"))
    air = f", {vent.graded_cfm:.0f} cfm where {vent.total_rate_cfm:.0f} is required" \
        if vent is not None and vent.graded_cfm is not None else ""
    return [ScheduleTable(
        "ROOMS LIT AND AIRED BY EXCEPTION — IRC R303.1",
        ("ROOM", "FLOOR, SF", "GLASS, SF", "OPENS, SF", "EXCEPTION"), rows,
        notes=(f"Exception 1: the whole-house ventilation above{air}. Exception 2 adds electric "
               "light of 6 footcandles or more. Required: glass for 8% of the floor, "
               "half of it to open.",))]


_WINDOW = "Window that opens"


def _local_exhaust_rows(model: ResolvedModel, prefs: Preferences) -> list[tuple[str, ...]]:
    """One row per bathroom, from ``code.R303_3_local_exhaust`` itself: the rule is run, so the
    numbers here are the numbers graded."""
    from typehaus.checks.code.residential.ventilation import (
        bathroom_exhaust,
        room_exhaust_cfm,
    )
    from typehaus.checks.registry import CheckContext
    from typehaus.emit.draw.plan_labels import room_name

    ctx = CheckContext(plan=model.plan, model=model, preferences=prefs,
                       profile=drawn_place(model))
    results = {"pass": "Meets", "fail": "DOES NOT MEET", "unknown": open_cell(BATH_EXHAUST)}
    rows: list[tuple[str, ...]] = []
    for finding in bathroom_exhaust(ctx):
        tag = finding.element_tags[0] if finding.element_tags else finding.message.split()[0]
        tag = tag.rstrip(":")
        result = results.get(finding.result.value)
        if result is None:
            why = finding.message.split(f"{tag}: ")[-1]
            rows.append((room_name(model, tag), NONE,
                         "Not required: " + re.split(r"[:(]", why)[0].strip()))
        else:
            said = _rate_from(model, finding.message)
            if said == _WINDOW and (cfm := room_exhaust_cfm(model.plan, tag)):
                said = f"{cfm:.0f} cfm, and a window that opens"
            rows.append((room_name(model, tag), said, result))
    return rows or [("None", NONE, "No bathroom in this plan")]


def _rate_from(model: ResolvedModel, message: str) -> str:
    """The cfm figure out of the check's own sentence, or what it said instead."""
    found = re.search(r"([\d.]+)\s*cfm", message)
    if found:
        return f"{found.group(1)} cfm"
    return _WINDOW if "operable window" in message else sentence(
        plain(model, message))
