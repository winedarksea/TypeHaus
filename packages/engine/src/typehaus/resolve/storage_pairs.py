"""A battery and the inverter it is wired to: one listed storage system, not two devices."""

from __future__ import annotations

from typehaus.model.enums import EquipmentKind


def paired_inverters(plan, battery) -> set[str]:
    """Tags of ``battery``'s own inverters, which its separation zone does not keep out.

    They are sold as a pair, the maker's instructions govern the gap between them, and the DC
    run between them is the highest-amperage one in the house. The link is the circuit both
    declare, an authored fact and not a tag spelling: catlin's ``CKT-ESS-GRID`` is the
    inverter's grid port, and the battery names it too. No shared circuit exempts nothing.
    """
    circuit = getattr(battery, "circuit", None)
    if not circuit or getattr(battery, "kind", None) is not EquipmentKind.BATTERY:
        return set()
    return {element.tag for element in plan.all_elements()
            if element.element_kind == "Equipment"
            and element.kind is EquipmentKind.INVERTER and element.circuit == circuit}
