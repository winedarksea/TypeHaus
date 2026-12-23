"""Heaters drawn in rooms the set counts as unheated.

Minn. R. 1322.0100 subp. 4 (read 2026-12-22 at revisor.mn.gov) leaves a space out of the
envelope's rules where its heating is under 3.4 Btu/h or 1.0 watt a square foot."""

from __future__ import annotations

from typehaus.emit.draw.open_items import OpenItem
from typehaus.emit.draw.plan_labels import room_name
from typehaus.emit.draw.schedules.energy_items import UNHEATED
from typehaus.emit.draw.view_titles import sentence
from typehaus.resolve.conditioned_area import SF_PER_M2
from typehaus.resolve.model import ResolvedModel

_BTUH_PER_SF, _W_PER_BTUH = 3.4, 1.0 / 3.412142
#: What a heater's certificate line adds after its room.
SPOT = "spot heat, not in the heated area"


def unheated_rooms(model: ResolvedModel) -> frozenset[str]:
    return frozenset(room.tag for room in model.rooms if not room.conditioned)


def unheated_heat_items(model: ResolvedModel) -> list[OpenItem]:
    types = {item.tag: item for item in model.plan.library.equipment_types}
    cold, heat = unheated_rooms(model), {}
    for element in model.plan.all_elements():
        spec = types.get(getattr(element, "type_ref", None) or "")
        room = getattr(element, "room", None)
        if element.element_kind == "Equipment" and room in cold and spec is not None:
            put = getattr(spec, "input_btuh", None) or getattr(
                spec, "resistance_heating_btuh", None) or 0.0
            heat[room] = heat.get(room, 0.0) + put
    items = []
    for room in model.rooms:
        area = room.area_m2 * SF_PER_M2
        if area and heat.get(room.tag, 0.0) >= _BTUH_PER_SF * area:
            watts = heat[room.tag] * _W_PER_BTUH
            name = sentence(room_name(model, room.tag).lower())
            items.append(OpenItem(
                f"{name}: a {watts:,.0f} W heater is drawn in a space counted "
                f"as unheated. It is {watts / area:.1f} W/SF; at 1.0 W/SF or more the "
                "energy code (MN 1322.0100) asks for an insulated envelope. Use a smaller heater, "
                "or have the building official accept it as spot heat.",
                "Owner", key=UNHEATED))
    return items
