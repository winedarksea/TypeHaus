"""Has the plan drawn any air side yet: a register, a duct run or a machine that moves air."""

from __future__ import annotations

from typehaus.model.enums import DuctSystem, EquipmentKind

# Equipment that moves air through ducts: one of these, a register or a run means the air
# side has been drawn. A ductless head is none of them; it recirculates its own room.
_AIR_MOVERS = frozenset({
    EquipmentKind.ERV, EquipmentKind.FAN, EquipmentKind.FURNACE, EquipmentKind.AIR_HANDLER,
    EquipmentKind.DUCTED_AIR_HANDLER, EquipmentKind.DUCT_MANIFOLD, EquipmentKind.MIXING_BOX,
    EquipmentKind.PLENUM,
})


def air_side_drawn(plan) -> bool:
    """Any register, air-moving machine or duct run (a dryer's vent moves no room air)."""
    return any(
        el.element_kind == "Register"
        or (el.element_kind == "DuctRun" and el.system is not DuctSystem.DRYER)
        or (el.element_kind == "Equipment" and el.kind in _AIR_MOVERS)
        for el in plan.all_elements())
