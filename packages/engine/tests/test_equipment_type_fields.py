"""``advisory.equipment_type_fields``: a fact stated on the wrong kind of machine."""

from __future__ import annotations

from types import SimpleNamespace

from _box_plan import box_library, box_plan

from typehaus.checks.advisory.equipment_type_fields import equipment_type_fields
from typehaus.model import EquipmentKind, EquipmentType, HeatPumpRating, inch
from typehaus.model.equipment_fields import FIELD_KINDS


def _findings(**facts):
    size = {"footprint": (inch(24), inch(24)), "height": inch(24)}
    kind = facts.pop("kind", None)
    machine = EquipmentType(tag="EQ-T-X", name="A box", kind=kind, **size, **facts)
    plan = box_plan(library=box_library(equipment_types=(machine,)))
    return equipment_type_fields(SimpleNamespace(plan=plan))


def test_a_tank_volume_on_a_plenum_is_reported_and_on_a_water_heater_is_not() -> None:
    assert set(FIELD_KINDS) <= set(EquipmentType.model_fields)
    finding, = _findings(kind=EquipmentKind.PLENUM, storage_gallons=50, duct_ports=4)
    assert finding.result.value == "advisory"
    assert "storage_gallons" in finding.message and "plenum" in finding.message
    finding, = _findings(kind=EquipmentKind.WATER_HEATER, storage_gallons=50)
    assert finding.result.value == "pass"
    finding, = _findings(storage_gallons=50)  # neither placed nor stated: nothing to grade by
    assert finding.result.value == "not_applicable"


def test_a_rating_that_opens_a_zone_on_any_machine_is_never_reported() -> None:
    """``takeoff/hvac`` sizes a zone against any rated machine but an indoor half."""
    finding, = _findings(
        kind=EquipmentKind.SPACE_HEATER, cooling_capacity_btuh=9000, min_operating_temp_f=-10.0,
        heating_ratings=tuple(HeatPumpRating(outdoor_db_f=f, rated_btuh=b, citation="sheet")
                              for f, b in ((5.0, 9000), (47.0, 12000))))
    assert finding.result.value == "pass"
