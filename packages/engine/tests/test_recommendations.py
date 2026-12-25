"""A house that ignores a matter of taste is told so and still exits 0 (``findings.Result``)."""

from __future__ import annotations

from _box_plan import STUD_WALL, WOOD, resolved
from _helpers import failed_findings, recommendations
from _nec_box import room, two_room_plan

from typehaus.checks import run_from_model
from typehaus.checks.registry import Tier
from typehaus.model import (
    Furniture,
    FurnitureType,
    Location,
    Mount,
    MountKind,
    WallAttachment,
    ft,
    inch,
)


def test_a_twin_assembly_and_an_unbacked_shelf_are_advice_not_failures() -> None:
    pine = WOOD.model_copy(update={"tag": "pine"})
    stud = STUD_WALL.layers[0].model_copy(update={"material_ref": "pine"})
    twin = STUD_WALL.model_copy(update={"tag": "EXT-PINE", "layers": (stud,)})
    shelf = FurnitureType(tag="SHELF", name="Shelf", footprint=(inch(36), inch(10)),
                          height=inch(12))
    plan = two_room_plan(
        room("RM-W", 5, 7), room("RM-E", 15, 7),
        Furniture(uid="FR00000001", tag="F-SHELF", type_ref="SHELF",
                  location=Location(attachment=WallAttachment(
                      wall_ref="W-4", face="left", distance_from_start=ft(7))),
                  mount=Mount(kind=MountKind.WALL, elevation=inch(60))),
        materials=(WOOD, pine), assemblies=(STUD_WALL, twin), furniture_types=(shelf,))
    plan = plan.with_elements("main", [
        e.model_copy(update={"assembly": "EXT-PINE"}) if e.tag == "W-P" else e
        for e in plan.storey_elements("main")])
    report = run_from_model(resolved(plan), [], tier=Tier.ADVISORY)
    advised = {f.check_id for f in recommendations(report.findings)}
    assert {"advisory.assembly_variety", "advisory.wall_backing_present"} <= advised
    assert failed_findings(report.findings) == []
