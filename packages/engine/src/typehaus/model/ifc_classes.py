"""Which IFC class a placed product is, keyed by its kind.

One table for the writer (``emit/ifc/mep.py``) and the round-trip reader
(``diff/ifc_adapter.py``): a class the reader does not expect reads as a deletion.
"""

from __future__ import annotations

from typing import Any

PROXY = "IfcBuildingElementProxy"

# A split system's condenser, head and ducted air handler are each IfcUnitaryEquipment.
# Water, sauna and space heaters have no better fit than the proxy; re-classing a kind nobody
# authors would churn the round-trip diff. GUIDs key on the element uid, not the class.
EQUIPMENT_CLASSES: dict[str, str] = {
    "heat_pump": "IfcUnitaryEquipment",
    "indoor_head": "IfcUnitaryEquipment",
    "ducted_air_handler": "IfcUnitaryEquipment",
    "erv": "IfcAirToAirHeatRecovery",
    "fan": "IfcFan",
}

DEVICE_CLASSES: dict[str, str] = {
    "receptacle": "IfcOutlet", "gfci": "IfcOutlet", "receptacle_240": "IfcOutlet",
    "switch": "IfcSwitchingDevice", "light": "IfcLightFixture",
    "panel": "IfcElectricDistributionBoard",
    "junction_box": "IfcJunctionBox", "meter": "IfcFlowMeter",
    "disconnect": "IfcSwitchingDevice", "data_outlet": "IfcOutlet",
    "spd": "IfcProtectiveDevice",
    "led_driver": "IfcJunctionBox", "led_controller": "IfcController",
}


def equipment_ifc_class(kind: str) -> str:
    return EQUIPMENT_CLASSES.get(kind, PROXY)


def device_ifc_class(kind: str, product_type: Any | None = None) -> str:
    """The type's ``ifc_entity`` wins: a WiFi AP is a JUNCTION_BOX to the symbol axis but
    exports as IfcCommunicationsAppliance."""
    return getattr(product_type, "ifc_entity", None) or DEVICE_CLASSES.get(kind, PROXY)
