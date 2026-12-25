"""A house that ignores a matter of taste is told so and still exits 0 (``findings.Result``)."""

from __future__ import annotations

from _box_plan import STUD_WALL, WOOD, resolved
from _helpers import failed_findings, recommendations
from _nec_box import room, two_room_plan

from typehaus.checks import run_from_model
from typehaus.checks.registry import Tier
from typehaus.model import (
    Equipment,
    EquipmentKind,
    EquipmentType,
    Furniture,
    FurnitureType,
    Location,
    Mount,
    MountKind,
    WallAttachment,
    ft,
    inch,
)


def _hung(elevation) -> dict:
    """On the west face of W-4, 7' along, where no band is authored."""
    return {"location": Location(attachment=WallAttachment(
                wall_ref="W-4", face="left", distance_from_start=ft(7))),
            "mount": Mount(kind=MountKind.WALL, elevation=elevation)}


def test_a_twin_assembly_and_an_unbacked_shelf_are_advice_not_failures() -> None:
    pine = WOOD.model_copy(update={"tag": "pine"})
    stud = STUD_WALL.layers[0].model_copy(update={"material_ref": "pine"})
    twin = STUD_WALL.model_copy(update={"tag": "EXT-PINE", "layers": (stud,)})
    shelf = FurnitureType(tag="SHELF", name="Shelf", footprint=(inch(36), inch(10)),
                          height=inch(12))
    plan = two_room_plan(
        room("RM-W", 5, 7), room("RM-E", 15, 7),
        Furniture(uid="FR00000001", tag="F-SHELF", type_ref="SHELF",
                  **_hung(inch(60))),
        materials=(WOOD, pine), assemblies=(STUD_WALL, twin), furniture_types=(shelf,))
    plan = plan.with_elements("main", [
        e.model_copy(update={"assembly": "EXT-PINE"}) if e.tag == "W-P" else e
        for e in plan.storey_elements("main")])
    report = run_from_model(resolved(plan), [], tier=Tier.ADVISORY)
    advised = {f.check_id for f in recommendations(report.findings)}
    assert {"advisory.assembly_variety", "advisory.wall_backing_present"} <= advised
    assert failed_findings(report.findings) == []


def test_an_unbacked_machine_is_a_failure() -> None:
    """Its maker requires a solid fixing, so a bare wall behind it is a defect."""
    tank = EquipmentType(tag="WH", name="Heater", footprint=(inch(20), inch(12)),
                         height=inch(30))
    plan = two_room_plan(
        room("RM-W", 5, 7), room("RM-E", 15, 7),
        Equipment(uid="EQ00000001", tag="EQ-WH", kind=EquipmentKind.WATER_HEATER, type_ref="WH",
                  footprint=tank.footprint, **_hung(inch(40))),
        equipment_types=(tank,))
    report = run_from_model(resolved(plan), [], tier=Tier.ADVISORY,
                            only="advisory.wall_backing_present")
    assert [f.element_tags[0] for f in failed_findings(report.findings)] == ["EQ-WH"]
