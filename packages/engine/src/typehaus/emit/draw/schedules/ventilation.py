"""G-005: the energy certificate, whole-house and bath ventilation, equipment, block load.

MN 1322 R401.3 wants a permanent record posted at the electrical panel. Rates come from
``whole_house_ventilation.whole_house_summary``, the function the check grades. A field act or a
fact the model does not carry is a blank line with who fills it in, never a default.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from typehaus.emit.draw.open_items import OpenItem, item_ref, open_cell, open_items_table
from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleBlock, ScheduleTable
from typehaus.emit.draw.schedules.component_words import equipment_name, join_words, place_of
from typehaus.emit.draw.schedules.opening_facts import NONE, counted, plain
from typehaus.emit.draw.schedules.paged_tables import write_tables
from typehaus.emit.draw.view_index import view_index
from typehaus.emit.draw.view_titles import sentence, storey_name
from typehaus.model.enums import PipeSystem
from typehaus.resolve.model import ResolvedModel

if TYPE_CHECKING:  # pragma: no cover — annotations only
    from typehaus.checks.registry import Preferences

#: The items the cells cite; all but the first are the permit checklist's own lines.
EFFICIENCY, VENTILATION = "equipment.efficiency", "Whole-house ventilation rate"
MANUAL_J, BATH_EXHAUST = "equipment.manual_j", "ventilation.bath_exhaust"
INSULATION, AIR_LEAKAGE = "Energy prescriptive envelope", "Envelope air-leakage target"
RADON = "Passive radon control system"

_BLANK = "____________"
_LONG = "________________________________"
_DESIGN = "Design"


def ventilation_blocks(model: ResolvedModel,
                       preferences: Preferences | None = None) -> list[ScheduleBlock]:
    from typehaus.checks.code.mn_energy import air_leakage_summary
    from typehaus.checks.code.mn_residential.whole_house_ventilation import whole_house_summary
    from typehaus.checks.registry import Preferences

    prefs = preferences if preferences is not None else Preferences()
    vent = whole_house_summary(model, model.plan)
    blocks: list[ScheduleBlock] = [
        ScheduleTable("ENERGY CODE COMPLIANCE CERTIFICATE — TO BE POSTED AT THE PANEL",
                      ("FIELD", "VALUE", "FILLED IN BY"),
                      [*_certificate_rows(model, vent, air_leakage_summary(prefs)),
                       *_CERTIFICATE_BLANKS],
                      notes=(f"RADON CONTROL PER MN 1303.2400{_radon_sheet(model)}.",)),
        ScheduleTable("WHOLE-HOUSE VENTILATION — MN 1322 R403.5", ("ITEM", "VALUE", "BASIS"),
                      _whole_house_rows(model, vent)),
        ScheduleTable("BATHROOM EXHAUST — IRC R303.3 / M1507.3", ("ROOM", "PROVIDED", "RESULT"),
                      _local_exhaust_rows(model, prefs),
                      notes=("Required: 20 cfm running all the time, or 50 cfm on a switch, or a "
                             "window that opens.",)),
        ScheduleTable("HEATING, COOLING, HOT WATER AND VENTILATION EQUIPMENT",
                      ("EQUIPMENT", "QTY", "WHERE", "HEATING, BTU/H", "COOLING, BTU/H",
                       "RATED EFFICIENCY"), _equipment_rows(model)),
        *_block_load_tables(model, prefs),
    ]
    gaps = open_items_table(model, _open_items(model, vent, prefs))
    return [*blocks, gaps] if gaps is not None else blocks


def _write_ventilation_sheet(pdf, model: ResolvedModel, number: str, name: str,
                             preferences: Preferences | None = None, *, page: int = 0) -> None:
    write_tables(pdf, model, number, name, ventilation_blocks(model, preferences), page)


def _open_items(model: ResolvedModel, vent, prefs: Preferences) -> list[OpenItem]:
    items = [OpenItem("Room-by-room heating and cooling loads, equipment selection and duct design "
              "(ACCA Manuals J, S and D) are not in this set. The block load here does not "
              "replace them.", "Mechanical contractor, before the mechanical permit",
                      key=MANUAL_J)]
    unrated = [row[0] for row in _equipment_rows(model) if row[-1] == open_cell(EFFICIENCY)]
    if unrated:
        items.append(OpenItem(f"{'; '.join(unrated)}: the rated efficiency is not stated.",
                              "Equipment supplier, with the quote", key=EFFICIENCY))
    if vent is None:
        items.append(OpenItem("Whole-house ventilation: no heated floor area is stated, so no "
                              "rate is given.", "Designer", key=VENTILATION))
    elif vent.provided_cfm is None:
        items.append(OpenItem("Whole-house ventilation: no rated ventilator is chosen.",
                              "Designer", key=VENTILATION))
    if not _radon_vented(model):
        items.append(OpenItem("Radon control: no radon vent is specified.", "Designer",
                              key=RADON))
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


def _local_exhaust_rows(model: ResolvedModel, prefs: Preferences) -> list[tuple[str, ...]]:
    """One row per bathroom, from ``code.R303_3_local_exhaust`` itself: the rule is run, so the
    numbers here are the numbers graded."""
    from typehaus.checks.code.mn_residential.ventilation import bathroom_exhaust
    from typehaus.checks.registry import CheckContext
    from typehaus.checks.run import resolve_profile
    from typehaus.emit.draw.plan_labels import room_name

    ctx = CheckContext(plan=model.plan, model=model, preferences=prefs,
                       profile=resolve_profile(prefs))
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
            rows.append((room_name(model, tag), _rate_from(model, finding.message), result))
    return rows or [("None", NONE, "No bathroom in this plan")]


def _rate_from(model: ResolvedModel, message: str) -> str:
    """The cfm figure out of the check's own sentence, or what it said instead."""
    found = re.search(r"([\d.]+)\s*cfm", message)
    if found:
        return f"{found.group(1)} cfm"
    return "Window that opens" if "operable window" in message else sentence(
        plain(model, message))


# --- equipment ------------------------------------------------------------------------

#: The kinds a certificate lists; a manifold, a battery or an air box heats and moves nothing.
_LISTED = frozenset({"furnace", "air_handler", "water_heater", "erv", "heat_pump", "indoor_head",
                     "ducted_air_handler", "space_heater"})
_INDOOR = frozenset({"indoor_head", "ducted_air_handler", "air_handler"})


def _equipment_rows(model: ResolvedModel) -> list[tuple[str, ...]]:
    """One row per product, its rooms together. A rating prints only where the type has it."""
    types = {item.tag: item for item in model.plan.library.equipment_types}
    found: dict[tuple, list[str]] = {}
    for storey in model.plan.storeys:
        for element in model.plan.storey_elements(storey.tag):
            kind = str(getattr(getattr(element, "kind", None), "value", ""))
            if element.element_kind != "Equipment" or kind not in _LISTED:
                continue
            spec = types.get(element.type_ref or "")
            name = equipment_name(model, spec) if spec is not None else \
                f"{sentence(kind.replace('_', ' '))}, no product chosen"
            key = (name, _heating_rating(spec),
                   _btuh(getattr(spec, "cooling_capacity_btuh", None)),
                   _efficiency(spec, kind))
            found.setdefault(key, []).append(place_of(model, element))
    rows = [(name, str(len(where)), ", ".join(
        f"{room} ({n})" if n > 1 else room for n, (room,) in counted((r,) for r in where)),
        heating, cooling, efficiency)
        for (name, heating, cooling, efficiency), where in found.items()]
    return sorted(rows) or [("None chosen", NONE, NONE, NONE, NONE, NONE)]


def _btuh(value: float | None) -> str:
    return f"{value:,.0f}" if value else NONE


def _heating_rating(spec) -> str:
    """The AHRI 47 F figure, a modulating unit's published minimum before it; a furnace's output."""
    rows = getattr(spec, "heating_ratings", ()) or ()
    if not rows:
        return _btuh(getattr(spec, "resistance_heating_btuh", None)
                     or getattr(spec, "heating_output_btuh", None))
    at_47 = next((row for row in rows if row.outdoor_db_f == 47.0), rows[-1])
    top = at_47.rated_btuh if at_47.rated_btuh is not None else at_47.maximum_btuh
    if at_47.minimum_btuh is None or at_47.minimum_btuh == top:
        return _btuh(top)
    return f"{at_47.minimum_btuh:,.0f} to {top:,.0f}" if top else _btuh(at_47.minimum_btuh)


def _efficiency(spec, kind: str = "") -> str:
    parts = [f"{label} {value:g}" for label, value in
             (("HSPF2", getattr(spec, "hspf2", None)),
              ("SEER2", getattr(spec, "seer2", None)),
              ("AFUE", getattr(spec, "afue", None)),
              ("SRE", getattr(spec, "sensible_recovery_effectiveness", None)))
             if value is not None]
    if parts:
        return " / ".join(parts)
    if kind in _INDOOR:
        return "Rated with its outdoor unit"
    if getattr(spec, "resistance_heating_btuh", None):
        return "Electric resistance"
    return open_cell(EFFICIENCY)


# --- the certificate --------------------------------------------------------------------

#: The certificate's envelope lines, in the order the state form runs.
_CERTIFICATE_ROLES = (
    ("CEILING / ROOF", "roof"),
    ("ABOVE-GRADE WALL", "above-grade wall"),
    ("FOUNDATION WALL", "foundation wall"),
    ("SLAB / BELOW SLAB", "slab"),
    ("WINDOWS", "window"),
    ("EXTERIOR DOORS", "door"),
)

#: Field acts, ruled for whoever does them.
_CERTIFICATE_BLANKS = (
    ("TESTED ENVELOPE LEAKAGE", f"{_BLANK} ACH50 at 50 Pa, date {_BLANK}", "Testing contractor"),
    ("TESTED DUCT LEAKAGE", f"{_BLANK} cfm at 25 Pa, date {_BLANK}", "Testing contractor"),
    ("CALCULATED HEAT LOSS", f"{_BLANK} Btu/h (Manual J)", "Mechanical contractor"),
    ("CALCULATED COOLING LOAD", f"{_BLANK} Btu/h (Manual J)", "Mechanical contractor"),
    ("MAKEUP AIR", _LONG, "Mechanical contractor"),
    ("COMBUSTION AIR", _LONG, "Mechanical contractor"),
    ("CONTRACTOR / INSTALLER", _LONG, "Contractor"),
    ("SIGNED", _LONG, "Contractor"),
)


def _radon_sheet(model: ResolvedModel) -> str:
    where = view_index(model).where("foundation.plan")
    return f" — SEE {where.upper()}" if where else ""


def _certificate_rows(model: ResolvedModel, vent, leakage) -> list[tuple[str, str, str]]:
    from typehaus.emit.draw.schedules.energy import envelope_rows

    by_role: dict[str, set[str]] = {}
    for row in envelope_rows(model):
        built = (open_cell(INSULATION) if row.verdict == "unknown" else row.provided
                 if row.verdict != "n/a" else _slab_built(model, row.component)
                 if row.role == "slab" else "")
        if built:
            by_role.setdefault(row.role, set()).add(built)
    rows = [(label, _span(sorted(by_role[role])), _DESIGN)
            for label, role in _CERTIFICATE_ROLES if role in by_role]
    rows.append(("DESIGN ENVELOPE LEAKAGE",
                 f"{leakage.ach50:g} ACH50 (limit {leakage.max_ach50:g})"
                 if leakage.ach50 is not None
                 else f"{open_cell(AIR_LEAKAGE)} (limit {leakage.max_ach50:g} ACH50)", _DESIGN))
    if vent is not None:
        unit = (f"{vent.provided_cfm:.0f} cfm by {_unit_names(model, vent.unit_tags)}. "
                if vent.provided_cfm is not None
                else open_cell(VENTILATION, "No rated ventilator is chosen") + ". ")
        rows.append(("MECHANICAL VENTILATION",
                     f"{unit}Required: {vent.total_rate_cfm:.0f} cfm total, "
                     f"{vent.continuous_rate_cfm:.0f} cfm continuous", _DESIGN))
    where = view_index(model).cite("foundation.plan")
    rows.append(("RADON", open_cell(RADON, "No radon vent is specified")
                 if not _radon_vented(model) else
                 "MN 1303.2400 passive system" + (f"; vent shown on {where}" if where else ""),
                 _DESIGN))
    return rows


def _radon_vented(model: ResolvedModel) -> bool:
    return any(PipeSystem.RADON in e.systems for e in model.plan.elements_of_kind("VentRun"))


def _slab_built(model: ResolvedModel, tag: str) -> str:
    """The insulation of a slab the table asks nothing of, as built."""
    from typehaus.emit.draw.schedules.component_words import insulation_words, slab_words

    words = insulation_words(model, slab_words(model, tag)[2])
    return "No insulation under it; none required" if words == "None" else \
        f"{words}; none required"


def _span(values: list[str]) -> str:
    """``U-0.14 to U-0.20`` for a run of U-factors; other values are listed."""
    if len(values) > 2 and all(v.startswith("U-") for v in values):
        return f"{values[0]} to {values[-1]}"
    return " / ".join(values)
