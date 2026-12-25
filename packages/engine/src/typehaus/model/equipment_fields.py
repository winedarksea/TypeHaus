"""The ``EquipmentType`` fields that only some kinds of machine have read.

The type is one flat record for every kind (``model/types.py``). A row's kinds are the ones its
readers select by ``Equipment.kind``: a check, a calculation or a printed sheet, not a dump of
the record (the takeoff's unit rows, the IFC property set). A field read whatever the kind has
no row: a zone opens on any rated machine, a combustion rule on ``fuel``, an ESS on
``storage_kwh``. ``advisory.equipment_type_fields`` reports a field on a kind outside its row.
"""

from __future__ import annotations

from typehaus.model.enums import EquipmentKind as K

#: The machines the energy certificate prints (``emit/draw/schedules/certificate._LISTED``).
_CERTIFIED = frozenset({K.FURNACE, K.AIR_HANDLER, K.WATER_HEATER, K.ERV, K.HEAT_PUMP,
                        K.INDOOR_HEAD, K.DUCTED_AIR_HANDLER, K.SPACE_HEATER})
_VENTILATOR = frozenset({K.ERV})
_INVERTER = frozenset({K.INVERTER})

FIELD_KINDS: dict[str, frozenset[K]] = {
    "hspf2": _CERTIFIED,
    "seer2": _CERTIFIED,
    "afue": _CERTIFIED,
    "sensible_recovery_effectiveness": _CERTIFIED,
    "storage_gallons": frozenset({K.WATER_HEATER}),
    "ventilation_cfm": _VENTILATOR,
    "latent_recovery_effectiveness": _VENTILATOR,
    "fan_curve": _VENTILATOR,
    "fan_curve_max_static_in_wg": _VENTILATOR,
    "ul_9540_listed": frozenset({K.BATTERY}),
    "inverter_kw_surge": _INVERTER,
    "inverter_idle_w": _INVERTER,
    "inverter_efficiency": _INVERTER,
    "pv_input_kw": _INVERTER,
    "spa_self_contained": frozenset({K.SPA}),
}
