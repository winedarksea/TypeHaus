"""The storage units a house places, for the R327 code checks and the advisory ESS rules."""

from __future__ import annotations

from typehaus.checks.registry import CheckContext
from typehaus.model.enums import EquipmentKind


def batteries(ctx: CheckContext) -> list:
    return [element for element in ctx.plan.all_elements()
            if element.element_kind == "Equipment"
            and getattr(element, "kind", None) is EquipmentKind.BATTERY]


def equipment_type(ctx: CheckContext, element):
    return next((t for t in ctx.plan.library.equipment_types
                 if t.tag == element.type_ref), None)
