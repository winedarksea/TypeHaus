"""Heaters drawn in rooms the set counts as unheated.

Minn. R. 1322.0100 subp. 4 (read 2026-12-22 at revisor.mn.gov) leaves a space out of the
envelope's rules where its heating is under 3.4 Btu/h or 1.0 watt a square foot."""

from __future__ import annotations

from typehaus.emit.draw.open_items import OpenItem
from typehaus.emit.draw.plan_labels import room_name
from typehaus.emit.draw.schedules.energy_items import UNHEATED
from typehaus.emit.draw.view_titles import sentence
from typehaus.model.enums import LayerFunction
from typehaus.resolve.conditioned_area import SF_PER_M2
from typehaus.resolve.model import ResolvedModel

_BTUH_PER_SF, _W_PER_BTUH = 3.4, 1.0 / 3.412142
_WALL_REACH_M = 0.4     #: a room's clear face to the axis of a wall around it


def spot_words(model: ResolvedModel, room: str) -> str:
    """The one wording for a heater's place in such a room: the certificate line and the item."""
    kind = "insulated " if _insulated(model, room) else ""
    return f"{kind}{room_name(model, room).lower()}, occasional spot heat, not a heated room"


def _insulated(model: ResolvedModel, tag: str) -> bool:
    """Whether every outside wall around the room holds insulation, cavity fill included."""
    from shapely.geometry import LineString, Polygon

    from typehaus.resolve.envelope_geometry import carries_a_weather_skin

    room = next(r for r in model.rooms if r.tag == tag)
    if len(room.clear_face) < 3:
        return False
    face = Polygon(room.clear_face)
    walls = [w for w in model.walls if w.storey == room.storey and carries_a_weather_skin(w)
             and LineString(w.axis).distance(face) < _WALL_REACH_M]
    return bool(walls) and all(
        any(layer.function == LayerFunction.INSULATION.value for layer in wall.layers)
        for wall in walls)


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
            items.append(OpenItem(
                f"{sentence(spot_words(model, room.tag))}: its heat is {watts:,.0f} W, "
                f"{watts / area:.1f} W/SF. At 1.0 W/SF or more the energy code (MN 1322.0100) "
                "applies its insulation rules to a room. Have the building official accept this "
                "as spot heat, or use a smaller heater.",
                "Owner", key=UNHEATED))
    return items
