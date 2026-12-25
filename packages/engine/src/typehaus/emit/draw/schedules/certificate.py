"""The energy certificate posted at the electrical panel: Minn. R. 1322.0401, R401.3.

Read 2026-12-23 at revisor.mn.gov/rules/1322.0401. It lists the date, address and contractor;
the main R-value, place and kind of each insulation; the glass's U-factor and SHGC; the leakage
tests; each heating, cooling and water heating unit's type, input, maker, model and efficiency
(none for electric resistance heat); heat loss, cooling load and heat gain; the ventilation
system and its rates; makeup air; and where the radon fan is or will be. A part with several
values lists the one over the largest area.

A field act, or a fact the model does not carry, is a blank and who fills it in, never a default.
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from typing import NamedTuple

from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.open_items import PROJECT_DATA, OpenItem, house_address, open_cell
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.schedules.certificate_envelope import (
    NOT_MODELLED,
    Line,
    glass_rows,
    insulation_rows,
)
from typehaus.emit.draw.schedules.component_words import (
    equipment_name,
    place_of,
)
from typehaus.emit.draw.schedules.energy_items import (
    AIR_LEAKAGE,
    EQUIPMENT,
    RADON,
    RADON_CLEAR,
    RADON_FAN,
)
from typehaus.emit.draw.schedules.opening_facts import counted
from typehaus.emit.draw.schedules.unheated_heat import (
    spot_words,
    unheated_heat_items,
    unheated_rooms,
)
from typehaus.emit.draw.structural_common import elevation_text
from typehaus.emit.draw.typography import made_ft_in_m
from typehaus.emit.draw.view_index import view_index
from typehaus.emit.draw.view_titles import sentence
from typehaus.model.enums import PipeSystem
from typehaus.resolve.model import ResolvedModel

TITLE = "ENERGY CODE COMPLIANCE CERTIFICATE — TO BE POSTED AT THE PANEL"
RESISTANCE = "Electric resistance"
WITH_OUTDOOR = "Rated with its outdoor unit"

_BLANK = "____________"
_LONG = "________________________________"
_DESIGN = "Design"
_BUILDER = "Contractor"
_TESTER = "Testing contractor"
_MECHANICAL = "Mechanical contractor"
_SUPPLIER = "Equipment supplier"
_W_PER_BTUH = 1.0 / 3.412142


def certificate(model: ResolvedModel, vent, leakage) -> tuple[ScheduleTable, list[OpenItem]]:
    """The certificate whole, and the open items its blanks wait on."""
    gaps: list[OpenItem] = []
    rows = [*_house_rows(model, gaps),
            "INSULATION, WINDOWS AND DOORS", *insulation_rows(model, gaps),
            *glass_rows(model, gaps),
            "HEATING, COOLING AND HOT WATER", *_machine_rows(model, gaps),
            ("CALCULATED HEAT LOSS", f"{_BLANK} Btu/h (Manual J)", _MECHANICAL),
            ("CALCULATED COOLING LOAD", f"{_BLANK} Btu/h (Manual J)", _MECHANICAL),
            ("CALCULATED HEAT GAIN", f"{_BLANK} Btu/h (Manual J)", _MECHANICAL),
            "VENTILATION, MAKEUP AIR AND RADON", *_ventilation_rows(model, vent),
            ("MAKEUP AIR", f"Type, size and place: {_LONG}", _MECHANICAL),
            ("COMBUSTION AIR", f"Type, size and place: {_LONG}", _MECHANICAL),
            _radon_row(model, gaps),
            "AIR LEAKAGE",
            ("DESIGN ENVELOPE LEAKAGE",
             f"{leakage.ach50:g} ACH50 (limit {leakage.max_ach50:g})" if leakage.ach50 is not None
             else f"{open_cell(AIR_LEAKAGE)} (limit {leakage.max_ach50:g} ACH50)", _DESIGN),
            ("TESTED ENVELOPE LEAKAGE", f"{_BLANK} ACH50 at 50 Pa, date {_BLANK}", _TESTER),
            ("TESTED DUCT LEAKAGE", f"{_BLANK} cfm at 25 Pa, date {_BLANK}", _TESTER),
            ("SIGNED", _LONG, _BUILDER)]
    where = view_index(model).where("foundation.plan")
    return ScheduleTable(
        TITLE, ("FIELD", "VALUE", "FILLED IN BY"), tuple(rows), boxed=True,
        notes=("MN 1322 R401.3. Where a part of the house has more than one value, the one over "
               "the largest area is listed.",
               f"RADON CONTROL PER MN 1303.2400{f' — SEE {where.upper()}' if where else ''}.",
               "When the blanks are filled in, cut out this block and post it at the "
               "electrical panel. Leave the panel's own labels in view.")), gaps


# --- the house --------------------------------------------------------------------------


def _house_rows(model: ResolvedModel, gaps: list[OpenItem]) -> list[Line]:
    project = model.plan.project
    address = house_address(model)
    if not address:
        gaps.append(OpenItem("Project data not stated: address.", "Owner", key=PROJECT_DATA,
                             broad=True))
    return [("HOUSE", project.name, _DESIGN),
            ("ADDRESS", address or f"{open_cell(PROJECT_DATA)}: {_LONG}",
             _DESIGN if address else "Owner"),
            ("DATE POSTED", _BLANK, _BUILDER),
            ("CONTRACTOR / INSTALLER", f"{_LONG}  License no. {_BLANK} "
             "(the homeowner's name, if acting as the general contractor)", _BUILDER)]


# --- machines ---------------------------------------------------------------------------

#: The kinds listed; a manifold, a battery or an air box heats and moves nothing.
_LISTED = frozenset({"furnace", "air_handler", "water_heater", "erv", "heat_pump", "indoor_head",
                     "ducted_air_handler", "space_heater"})
_INDOOR = frozenset({"indoor_head", "ducted_air_handler", "air_handler"})
_KINDS = {"air_handler": "Air handler or coil", "heat_pump": "Heat pump, outdoor unit",
          "indoor_head": "Heat pump, indoor unit", "ducted_air_handler": "Heat pump, air handler"}
_FUELS = {"natural_gas": "Gas", "propane": "Propane", "oil": "Oil", "wood": "Wood",
          "electric": "Electric"}
_WORD = re.compile(r"[A-Z0-9][A-Z0-9/\-]{4,}")   #: could be a model number
_REFRIGERANT = re.compile(r"R-?\d{2,3}[A-Z]?$")


class Machine(NamedTuple):
    """One product, its rooms together. ``""`` is a rating its type does not state."""

    name: str
    kind: str
    where: str
    entering: str     #: its input rating
    heating: str      #: outputs, Btu/h
    cooling: str
    efficiency: str


def _equipment_rows(model: ResolvedModel) -> list[Machine]:
    types = {item.tag: item for item in model.plan.library.equipment_types}
    found: dict[tuple, list[str]] = {}
    cold = unheated_rooms(model)
    for storey in model.plan.storeys:
        for element in model.plan.storey_elements(storey.tag):
            kind = str(getattr(getattr(element, "kind", None), "value", ""))
            if element.element_kind != "Equipment" or kind not in _LISTED:
                continue
            spec = types.get(element.type_ref or "")
            key = (_make(model, spec), kind if kind == "erv" else _kind(kind, spec),
                   _input(kind, spec), _heating_rating(spec),
                   _btuh(getattr(spec, "cooling_capacity_btuh", None)), _efficiency(spec, kind))
            place = place_of(model, element)
            if kind == "space_heater" and element.room in cold:
                place = spot_words(model, element.room)
            found.setdefault(key, []).append(place)
    return sorted(Machine(name, kind, _rooms(where), *ratings)
                  for (name, kind, *ratings), where in found.items())


def _rooms(where: Iterable[str]) -> str:
    return sentence(", ".join(f"{room.lower()} ({n})" if n > 1 else room.lower()
                              for n, (room,) in counted((room,) for room in where)))


def _make(model: ResolvedModel, spec) -> str:
    """Maker and model, with a blank where the product names no model number."""
    if spec is None:
        return f"Maker and model {_LONG}"
    name = equipment_name(model, spec)
    product = model.plan.library.product(spec.product_ref or "")
    numbered = (product is not None and product.model) or any(
        re.search(r"\d", word) and re.search(r"[A-Z]", word) and not _REFRIGERANT.match(word)
        for word in _WORD.findall(name))
    return name if numbered else f"{name}, model no. {_BLANK}"


def _kind(kind: str, spec) -> str:
    if kind in _KINDS:
        return _KINDS[kind]
    resistance = getattr(spec, "resistance_heating_btuh", None)
    if resistance and "baseboard" in spec.name.lower():
        return "Baseboard electric heater"   # the code's own words
    fuel = _FUELS.get(getattr(spec, "fuel", None) or ("electric" if resistance else ""), "")
    return sentence(f"{fuel} {kind.replace('_', ' ')}".strip().lower())


def _input(kind: str, spec) -> str:
    if burns := getattr(spec, "input_btuh", None):
        return f"{_btuh(burns)} Btu/h"
    if resistance := getattr(spec, "resistance_heating_btuh", None):
        return f"{resistance * _W_PER_BTUH:,.0f} W"
    return WITH_OUTDOOR if kind in _INDOOR else ""


def _btuh(value: float | None) -> str:
    return f"{value:,.0f}" if value else ""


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
              ("SRE", getattr(spec, "sensible_recovery_effectiveness", None)))
             if value is not None]
    if (afue := getattr(spec, "afue", None)) is not None:
        parts.append(f"AFUE {afue * 100 if afue <= 1 else afue:g}%")
    if getattr(spec, "resistance_heating_btuh", None) or (
            kind == "furnace" and getattr(spec, "fuel", None) == "electric"):
        return RESISTANCE   # R401.3 lists no efficiency for these
    if parts:
        return " / ".join(parts)
    return WITH_OUTDOOR if kind in _INDOOR else NOT_MODELLED


def _machine_rows(model: ResolvedModel, gaps: list[OpenItem]) -> list[Line]:
    machines = [m for m in _equipment_rows(model) if m.kind != "erv"]
    rows = []
    wants: dict[str, list[str]] = {}
    for m in machines:
        named = m.name.split(", model no. ")[0].split(f" {_BLANK}")[0]
        missing = [what for what, gone in (
            ("model number", _BLANK in m.name), ("input rating", not m.entering),
            ("rated efficiency", m.efficiency == NOT_MODELLED)) if gone]
        for what in missing:
            wants.setdefault(what, []).append(f"{named} ({m.kind.lower()})" if named in (
                "Maker and model",) else named)
        ratings = [f"Input {m.entering or _BLANK}" if m.entering != WITH_OUTDOOR else ""]
        output = " and ".join(f"{word} {value}" for word, value in (
            ("heating", m.heating if m.efficiency != RESISTANCE else ""),
            ("cooling", m.cooling)) if value)
        ratings.append(f"{sentence(output)} Btu/h" if output else "")
        ratings.append(f"Efficiency {_BLANK}" if m.efficiency == NOT_MODELLED
                       else m.efficiency)
        rows.append((m.kind.upper(), f"{m.name}. {m.where}. "
                     + ". ".join(text for text in ratings if text),
                     _SUPPLIER if missing else _DESIGN))
    rows += _floor_heat(model, wants)
    gaps += unheated_heat_items(model)
    gaps += [OpenItem(f"{sentence(what)} not stated: {'; '.join(dict.fromkeys(names))}.",
                      f"{_SUPPLIER}, before ordering") for what, names in wants.items()]
    if not rows:
        gaps.append(OpenItem("No heating, cooling or water heating equipment is chosen.",
                             "Mechanical contractor, before ordering", key=EQUIPMENT))
        rows = [("EQUIPMENT", f"None chosen. Type, maker, model, input, efficiency {_LONG}",
                 _MECHANICAL)]
    return rows


def _floor_heat(model: ResolvedModel, wants: dict[str, list[str]]) -> list[Line]:
    from typehaus.emit.draw.plan_labels import room_name

    mats = [heat for heat in model.plan.elements_of_kind("FloorHeat")
            if heat.system.value == "electric"]
    if not mats:
        return []
    wants.setdefault("maker and model", []).append("electric floor heat")
    stated = all(heat.watts for heat in mats)
    if not stated:
        wants.setdefault("input rating", []).append("electric floor heat")
    where = _rooms(room_name(model, heat.room_ref) for heat in mats if heat.room_ref)
    watts = f"{sum(heat.watts for heat in mats):,.0f} W" if stated else _BLANK
    return [("ELECTRIC FLOOR HEAT", f"Maker and model {_LONG}. {where + '. ' if where else ''}"
             f"Input {watts}. {RESISTANCE}", _SUPPLIER)]


# --- ventilation and radon --------------------------------------------------------------


def _ventilation_rows(model: ResolvedModel, vent) -> list[Line]:
    units = [m for m in _equipment_rows(model) if m.kind == "erv"]
    made = "; ".join(f"{m.name}, {m.where}" for m in units)
    capacity = f"{vent.provided_cfm:.0f} cfm" if vent is not None \
        and vent.provided_cfm is not None else _BLANK
    rows = [("MECHANICAL VENTILATION",
             f"Balanced, with heat recovery: {made}. Capacity {capacity}" if units else
             f"No rated ventilator is chosen. Type, place and capacity {_LONG}",
             _DESIGN if units and capacity != _BLANK else _MECHANICAL)]
    if vent is None:
        return [*rows, ("VENTILATION RATES", f"Total {_BLANK} cfm, continuous {_BLANK} cfm",
                        _MECHANICAL)]
    return [*rows, ("VENTILATION RATES", f"Total {vent.total_rate_cfm:.0f} cfm, continuous "
                    f"{vent.continuous_rate_cfm:.0f} cfm", _DESIGN)]


def _radon_row(model: ResolvedModel, gaps: list[OpenItem]) -> Line:
    """Where the radon fan is to go: the space kept on its vent pipe."""
    from typehaus.checks.code.mn_residential.radon_fan import fan_space

    risers = [e for e in model.plan.elements_of_kind("VentRun") if PipeSystem.RADON in e.systems]
    spaces = [(riser, space) for riser in risers
              if (space := memo(model, ("fan space", riser.tag),
                                lambda riser=riser: fan_space(model, riser))) is not None]
    gaps += _radon_distance(model, risers)
    if not spaces:
        gaps.append(OpenItem("Radon fan: its place, now or later, is not stated.", "Designer",
                             key=RADON_FAN) if risers else
                    OpenItem("Radon: no vent is stated, nor a place for its fan.", "Designer",
                             key=RADON))
        return "RADON FAN", f"Place, now or later: {_LONG}", _BUILDER
    riser, (low, high) = spaces[0]
    where = "outside, on the wall" if riser.wall_ref else "in the attic"
    cited = view_index(model).cite("foundation.plan")
    return ("RADON FAN", f"Passive vent, no fan now. Place for a future fan: on the vent pipe "
            f"{where}, EL. {elevation_text(low)} to {elevation_text(high)}"
            + (f" (see {cited})" if cited else ""), _DESIGN)


def _radon_distance(model: ResolvedModel, risers) -> list[OpenItem]:
    """A vent end nearer a window than the rule's own 10 feet, however far it stands above."""
    from typehaus.checks.code.mn_residential.radon import (
        MIN_OPENING_SEPARATION,
        nearest_opening_to_exhaust,
    )
    from typehaus.emit.draw.plan_marks import opening_type_marks
    from typehaus.emit.draw.schedules.opening_facts import room_of

    items = []
    for riser in risers:
        near = nearest_opening_to_exhaust(model, riser)
        if near is None or near[1] >= MIN_OPENING_SEPARATION.meters:
            continue
        opening = next(o for o in model.openings if o.tag == near[0])
        items.append(OpenItem(
            f"Radon vent: it ends {made_ft_in_m(near[1])} from "
            f"{opening_type_marks(model)[near[0]]} "
            f"({room_of(model, opening).lower()}). Minn. R. 1303.2402 subp. 5 asks for 10 feet "
            "from any window or other opening into heated space. Move the vent, or its end, to "
            "stand that far off.", "Designer", key=RADON_CLEAR))
    return items
