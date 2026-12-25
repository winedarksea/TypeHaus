"""``advisory.equipment_type_fields``: a fact stated on the wrong kind of machine."""

from __future__ import annotations

from types import SimpleNamespace

from _box_plan import box_library, box_plan

from typehaus.checks.advisory.equipment_type_fields import equipment_type_fields
from typehaus.model import EquipmentKind, EquipmentType, inch
from typehaus.model.equipment_fields import FIELD_KINDS


def _findings(**facts):
    size = {"footprint": (inch(24), inch(24)), "height": inch(24)}
    kind = facts.pop("kind", None)
    machine = EquipmentType(tag="EQ-T-X", name="A box", kind=kind, **size, **facts)
    plan = box_plan(library=box_library(equipment_types=(machine,)))
    return equipment_type_fields(SimpleNamespace(plan=plan))


def test_a_battery_fact_on_a_plenum_is_reported_and_on_a_battery_is_not() -> None:
    assert set(FIELD_KINDS) <= set(EquipmentType.model_fields)
    finding, = _findings(kind=EquipmentKind.PLENUM, storage_kwh=14.3, duct_ports=4)
    assert finding.result.value == "advisory"
    assert "storage_kwh" in finding.message and "plenum" in finding.message
    finding, = _findings(kind=EquipmentKind.BATTERY, storage_kwh=14.3)
    assert finding.result.value == "pass"
    finding, = _findings(storage_kwh=14.3)  # neither placed nor stated: nothing to grade by
    assert finding.result.value == "not_applicable"
