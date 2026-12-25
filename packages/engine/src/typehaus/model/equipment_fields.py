"""Which machines each single-purpose ``EquipmentType`` field is about.

The type is one flat record for every kind (``model/types.py``), so this is where an author
sees which facts belong to a heat pump, a battery or a water heater. A field missing here says
something about any machine. ``advisory.equipment_type_fields`` reports one set on another kind.
"""

from __future__ import annotations

from typehaus.model.enums import EquipmentKind as K

_COMPRESSOR = frozenset({K.HEAT_PUMP, K.INDOOR_HEAD, K.DUCTED_AIR_HANDLER, K.AIR_HANDLER})
_BLOWER = frozenset({K.ERV, K.FAN, K.FURNACE, K.AIR_HANDLER, K.DUCTED_AIR_HANDLER})
_AIR_BOX = frozenset({K.DUCT_MANIFOLD, K.PLENUM, K.MIXING_BOX})
_BURNER = frozenset({K.FURNACE, K.WATER_HEATER, K.SPACE_HEATER, K.SAUNA_HEATER})
#: One cabinet may hold both the cells and the inverter.
_STORAGE = frozenset({K.BATTERY, K.INVERTER})

FIELD_KINDS: dict[str, frozenset[K]] = {
    "heating_ratings": _COMPRESSOR,
    "cooling_capacity_btuh": _COMPRESSOR,
    "min_operating_temp_f": _COMPRESSOR,
    "hspf2": _COMPRESSOR,
    "seer2": _COMPRESSOR,
    "refrigerant_limits": frozenset({K.HEAT_PUMP}),
    "air_handler_installation": frozenset({K.AIR_HANDLER, K.DUCTED_AIR_HANDLER}),
    "afue": frozenset({K.FURNACE}),
    "venting": _BURNER,
    "input_btuh": _BURNER,
    "heating_output_btuh": _BURNER,
    "vent_terminal_limits": _BURNER,
    "vent_piping": _BURNER,
    "storage_gallons": frozenset({K.WATER_HEATER}),
    "ventilation_cfm": frozenset({K.ERV}),
    "sensible_recovery_effectiveness": frozenset({K.ERV}),
    "latent_recovery_effectiveness": frozenset({K.ERV}),
    "fan_curve": _BLOWER,
    "fan_curve_max_static_in_wg": _BLOWER,
    "duct_ports": _AIR_BOX,
    "valved_outlets": frozenset({K.WATER_MANIFOLD}),
    "storage_kwh": _STORAGE,
    "ul_9540_listed": _STORAGE,
    "battery_nominal_voltage_v": _STORAGE,
    "battery_disconnect_all_ungrounded": _STORAGE,
    "inverter_kw_continuous": _STORAGE,
    "inverter_kw_surge": _STORAGE,
    "inverter_idle_w": _STORAGE,
    "inverter_efficiency": _STORAGE,
    "pv_input_kw": _STORAGE,
    "pcs_listed": _STORAGE,
    "pcs_functions": _STORAGE,
    "rsd_shutdown_scope": _STORAGE,
    "standby_signals": _STORAGE,
    "spa_self_contained": frozenset({K.SPA}),
}
