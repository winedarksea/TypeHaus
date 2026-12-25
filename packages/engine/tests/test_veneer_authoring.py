"""Which walls the veneer checks grade: a masonry wythe of its own, never a cladding layer."""

from __future__ import annotations

import pytest
from _box_plan import STUD_WALL, WOOD, box_library, box_plan, box_project, box_roof, box_storey
from _helpers import check_context

from typehaus import library as lib
from typehaus.checks.integrity.transition_binding import condition_coverage
from typehaus.checks.structural.masonry_joint import masonry_movement_joint
from typehaus.checks.structural.siding import siding_attachment
from typehaus.checks.structural.veneer_bed import veneer_bed_bearing
from typehaus.checks.structural.veneer_cavity import veneer_cavity_width
from typehaus.checks.structural.veneer_lintel import veneer_lintel
from typehaus.emit.draw.details import build_detail, derive_detail_slices
from typehaus.findings import Result
from typehaus.library.transitions import GENERIC_TRANSITIONS
from typehaus.model import (
    Assembly,
    FoundationWall,
    FramingSpec,
    Layer,
    LayerFunction,
    Material,
    Node,
    RoughOpening,
    Wall,
    face,
    from_node,
    ft,
    inch,
    pt,
)

STONE = Material(tag="split-face-stone", name="Split-face stone", mineral_body="masonry")
BRICK = next(m for m in lib.ALL_MATERIALS if m.tag == "brick")
AIR = Layer(name="air", material_ref="air", thickness=inch(1), function=LayerFunction.AIRGAP)


def _library(*assemblies):
    return box_library(materials=(WOOD, STONE, BRICK, Material(tag="air", name="Air")),
                       assemblies=assemblies)


def test_brick_as_a_cladding_layer_is_unknown_and_never_nailed() -> None:
    clad = Assembly(tag="EXT", layers=(
        Layer(name="stud", material_ref="wood", thickness=inch(5.5),
              function=LayerFunction.STRUCTURE, framing=FramingSpec(member="2x6")),
        AIR,
        Layer(name="brick", material_ref="brick", thickness=inch(3.625),
              function=LayerFunction.CLADDING)))
    ctx = check_context(box_plan(library=_library(clad)))
    for check in (veneer_cavity_width, veneer_lintel, veneer_bed_bearing,
                  masonry_movement_joint):
        found, = check(ctx)
        assert found.result is Result.UNKNOWN and "wall of its own" in found.fix_hint
        assert found.element_tags == ("W-1", "W-2", "W-3", "W-4")
    assert all(f.result is Result.NOT_APPLICABLE for f in siding_attachment(ctx))


@pytest.mark.parametrize(("ref", "result"),
                         [("split-face-stone", Result.UNKNOWN), ("brick", Result.FAIL)])
def test_only_clay_brick_has_a_joint_coefficient(ref: str, result: Result) -> None:
    """Both wythes are the check's subject; one with no published movement is not graded."""
    wythe = Assembly(tag="WYTHE", layers=(
        AIR, Layer(name="wythe", material_ref=ref, thickness=inch(3.5),
                   function=LayerFunction.STRUCTURE)))
    y = ft(-1)
    nodes = [Node(uid=f"NV0000000{i}", tag=f"N-V{i}", position=at, open_end=True)
             for i, at in enumerate((pt(ft(2), y), pt(ft(12), y), pt(ft(12, 5), ft(-3)),
                                     pt(ft(12, 5), ft(-0.5))))]
    walls = [Wall(uid="WV00000001", tag="W-V", start_node="N-V0", end_node="N-V1",
                  assembly="WYTHE", top=ft(8)),
             Wall(uid="WV00000002", tag="W-RET", start_node="N-V2", end_node="N-V3",
                  assembly="EXT", top=ft(8))]
    findings = masonry_movement_joint(
        check_context(box_plan(*nodes, *walls, library=_library(STUD_WALL, wythe))))
    assert [f.result for f in findings] == [result]
    assert findings[0].element_tags == ("W-V", "W-RET")


def test_the_library_brick_front_takes_its_ties_and_its_detail() -> None:
    """The backing wall and the wythe off the shelf, 2 1/2" to the studs: Table R703.8.4(1)'s
    W1.7 row, each tie on a stud. (What one tie carries is a third finding, off the tie.)"""
    library = box_library(materials=lib.ALL_MATERIALS, transitions=GENERIC_TRANSITIONS,
                          assemblies=(lib.HOUSE_WALL_2X6_ZIPR_VENEER_BACKING, lib.BRICK_VENEER_4,
                                      lib.HOUSE_ROOF))
    project = box_project(design_wind_speed_mph=115.0, wind_exposure="B", risk_category="II")
    foam = inch(-3.8125)     # the ZIP-R face of the box wall, centred on its axis
    nodes = [Node(uid=f"NV0000000{i}", tag=f"N-V{i}", position=pt(x, foam), open_end=True)
             for i, x in enumerate((ft(19), ft(1)))]
    wythe = Wall(uid="WV00000001", tag="W-BRICK", start_node="N-V0", end_node="N-V1",
                 assembly="BRICK_VENEER_4", alignment=face("air-gap-int"), top=ft(8))
    reveal = RoughOpening(uid="RO00000001", tag="RO-1", host="W-BRICK", width=inch(14),
                          height=inch(14), position=from_node("N-V1", ft(8)), sill_height=ft(3))
    ctx = check_context(box_plan(*nodes, wythe, reveal, lib.VENEER_TIE_HB_213_2X,
                                 box_roof(assembly="HOUSE_ROOF"), library=library, project=project,
                                 assembly="HOUSE_WALL_2X6_ZIPR_VENEER_BACKING"))
    reach, layout, _force = veneer_cavity_width(ctx)
    assert reach.result is layout.result is Result.PASS
    assert "structure 2.500\", airspace 1.000\"" in reach.message
    assert "opening_perimeter:BRICK_VENEER_4" in {c.key for c in ctx.model.conditions}
    assert condition_coverage(ctx) == []


def test_a_brick_corner_on_its_foundation_is_bound_to_the_library_details() -> None:
    """A wythe turning a corner, on a foundation wall of its own and stacked at a floor line."""
    library = box_library(materials=lib.ALL_MATERIALS, transitions=GENERIC_TRANSITIONS,
                          assemblies=(lib.HOUSE_WALL_2X6_ZIPR_VENEER_BACKING, lib.BRICK_VENEER_4,
                                      lib.FOUNDATION_WALL_12_INT))
    foam = inch(-3.8125)
    corner = (pt(ft(19), foam), pt(foam, foam), pt(foam, ft(13)))

    def run(key, kind, assembly, **fields):
        nodes = [Node(uid=f"N{key}0000000{i}", tag=f"N-{key}{i}", position=at, open_end=i != 1)
                 for i, at in enumerate(corner)]
        return [*nodes, *(kind(uid=f"W{key}0000000{i}", tag=f"W-{key}{i}", assembly=assembly,
                               start_node=f"N-{key}{i}", end_node=f"N-{key}{i + 1}", **fields)
                          for i in (0, 1))]

    wythe = {"assembly": "BRICK_VENEER_4", "alignment": face("air-gap-int"), "top": ft(8)}
    plan = box_plan(*run("V", Wall, **wythe), library=library,
                    assembly="HOUSE_WALL_2X6_ZIPR_VENEER_BACKING")
    plan = plan.model_copy(update={"storeys": (
        box_storey("crawl", ft(-4)), *plan.storeys, box_storey("upper", ft(9)))})
    plan = plan.with_elements("crawl", run("L", FoundationWall, "FOUNDATION_WALL_12_INT",
                                           top_elevation=ft(0), bottom_elevation=ft(-4)))
    ctx = check_context(plan.with_elements("upper", run("U", Wall, **wythe)))
    assert {c.key for c in ctx.model.conditions if "BRICK" in c.key} == {
        "storey_stack:rim:BRICK_VENEER_4",
        *(f"{kind}:BRICK_VENEER_4|FOUNDATION_WALL_12_INT"
          for kind in ("storey_stack:rim", "wall_foundation", "stack_width_change"))}
    assert condition_coverage(ctx) == []
    for detail in derive_detail_slices(ctx.model):
        assert build_detail(ctx.model, detail)[0].nodes
