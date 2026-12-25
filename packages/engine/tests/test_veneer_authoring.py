"""Which walls the veneer checks grade: a masonry wythe of its own, never a cladding layer."""

from __future__ import annotations

import pytest
from _box_plan import (
    STUD_WALL,
    WOOD,
    box_library,
    box_plan,
    box_project,
    box_roof,
    box_shell,
    box_storey,
    resolved,
)
from _helpers import check_context

from typehaus import library as lib
from typehaus import veneer_ties
from typehaus.checks.integrity.transition_binding import condition_coverage
from typehaus.checks.structural.masonry_interference import member_in_masonry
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
    Footing,
    FoundationWall,
    FramingSpec,
    Layer,
    LayerFunction,
    Material,
    Node,
    Occupancy,
    Room,
    RoughOpening,
    Wall,
    face,
    from_node,
    ft,
    inch,
    pt,
)
from typehaus.resolve.conditioned_area import conditioned_floor_area
from typehaus.resolve.floor_shape import storey_points

STONE = Material(tag="split-face-stone", name="Split-face stone", mineral_body="masonry")
BRICK = next(m for m in lib.ALL_MATERIALS if m.tag == "brick")
#: The ZIP-R face of the box's backing wall, centred on its axis: half of 5/8" gypsum, 0.01"
#: retarder, 5 1/2" studs and 1 1/2" ZIP-R.
_FOAM_IN = -(0.625 + 0.01 + 5.5 + 1.5) / 2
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


def _ordinary_front(crawl, *, base=0.0):
    """The box house's south wall with brick in front, its base at ``base`` ft, over ``crawl``."""
    library = box_library(materials=lib.ALL_MATERIALS, transitions=GENERIC_TRANSITIONS,
                          assemblies=(lib.HOUSE_WALL_2X6_ZIPR_VENEER_BACKING, lib.BRICK_VENEER_4,
                                      lib.FOUNDATION_WALL_12_INT, lib.FOUNDATION_WALL_CMU_8,
                                      lib.HOUSE_ROOF))
    wythe = Wall(uid="WV00000001", tag="W-BRICK", start_node="N-V0", end_node="N-V1",
                 assembly="BRICK_VENEER_4", alignment=face("air-gap-int"), top=ft(8),
                 base_elevation=ft(base))
    plan = box_plan(*_line("V", _FOAM_IN, 19, 1), wythe, lib.VENEER_TIE_HB_213_2X,
                    box_roof(assembly="HOUSE_ROOF"), library=library,
                    project=box_project(design_wind_speed_mph=115.0, wind_exposure="B",
                                        risk_category="II"),
                    assembly="HOUSE_WALL_2X6_ZIPR_VENEER_BACKING")
    plan = plan.model_copy(update={"storeys": (box_storey("crawl", ft(-6)), *plan.storeys)})
    return check_context(plan.with_elements("crawl", crawl))


def _line(key, y, *xs):
    return [Node(uid=f"N{key}0000000{i}", tag=f"N-{key}{i}", position=pt(ft(x), inch(y)),
                 open_end=True) for i, x in enumerate(xs)]


def _below(assembly, top, bottom=-6.0):
    return FoundationWall(uid="WL00000001", tag="W-LEDGE", start_node="N-L0", end_node="N-L1",
                          assembly=assembly, top_elevation=ft(top), bottom_elevation=ft(bottom))


@pytest.mark.parametrize(("centre_in", "x0", "shared"), [
    (-4.0, 0, True),      # 12" of foundation from -10" to +2": under brick and studs both
    (-9.0, 0, False),     # -15" to -3": under the brick alone, so it may move without the wall
    (-4.0, 10, False),    # under both, but for half the wythe's length
])
def test_drag_is_dropped_only_where_one_support_carries_brick_and_backing(
        centre_in: float, x0: int, shared: bool) -> None:
    """Note sunken_garden_veneer_beam.md §6o, a plain brick front: BIA TN 3C Table 7 at k 3,000
    lb/in gives 2.5 p At and nothing else; the drag is a support sliding under the wythe."""
    ctx = _ordinary_front([*_line("L", centre_in, x0, 20), _below("FOUNDATION_WALL_12_INT", 0)])
    force = veneer_cavity_width(ctx)[-1]
    assert ("no drag is owed" in force.message) is shared, force.message
    assert ("friction 1 is a stated UPPER BOUND" in force.message) is not shared
    if shared:
        assert "same W-LEDGE" in force.message and force.result is Result.PASS
        assert "2.5 x 15.68 psf x 2.67 sf = 104.7 lb" in force.message  # §6o


def test_brick_on_a_low_slab_its_wall_does_not_stand_on_keeps_the_drag() -> None:
    """The ledge is under both in plan, but the studs start 3' above it on something else."""
    ctx = _ordinary_front([*_line("L", -4.0, 0, 20), _below("FOUNDATION_WALL_12_INT", -3)],
                          base=-3.0)
    assert veneer_ties.shared_support(ctx.model, ctx.model.wall("W-BRICK"), ("W-1",)) == ()


@pytest.mark.parametrize(("top", "shared"), [
    (-1.0, ("FT-L",)),    # studs, a 12" floor, an 8" block wall, the footing the brick starts on
    (-3.0, ()),           # 3' of nothing between the studs and the block
])
def test_a_stack_of_walls_carries_the_backing_down_to_the_bricks_footing(top, shared) -> None:
    ctx = _ordinary_front([
        *_line("L", 0.0, 0, 20), _below("FOUNDATION_WALL_CMU_8", top, bottom=-4.0),
        Footing(uid="FL00000001", tag="FT-L", under="W-LEDGE", width=inch(30), depth=ft(1))],
        base=-4.0)
    assert veneer_ties.shared_support(ctx.model, ctx.model.wall("W-BRICK"), ("W-1",)) == shared


def test_the_library_brick_front_takes_its_ties_and_its_detail() -> None:
    """The backing wall and the wythe off the shelf, 2 1/2" to the studs: Table R703.8.4(1)'s
    W1.7 row, each tie on a stud. (What one tie carries is a third finding, off the tie.)"""
    library = box_library(materials=lib.ALL_MATERIALS, transitions=GENERIC_TRANSITIONS,
                          assemblies=(lib.HOUSE_WALL_2X6_ZIPR_VENEER_BACKING, lib.BRICK_VENEER_4,
                                      lib.HOUSE_ROOF))
    project = box_project(design_wind_speed_mph=115.0, wind_exposure="B", risk_category="II")
    foam = inch(_FOAM_IN)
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
    foam = inch(_FOAM_IN)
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


def test_brick_past_the_corners_does_not_widen_the_floor() -> None:
    """A floor with no ``outline`` fills the frame; the wythe running 4" past each side does not
    count, in the joist field or in the width a header or footing table is read at."""
    library = box_library(materials=lib.ALL_MATERIALS,
                          assemblies=(lib.HOUSE_WALL_2X6_ZIPR_VENEER_BACKING, lib.BRICK_VENEER_4))
    wythe = Wall(uid="WV00000001", tag="W-BRICK", start_node="N-V0", end_node="N-V1",
                 assembly="BRICK_VENEER_4", alignment=face("air-gap-int"), top=ft(8))
    model = resolved(box_plan(*_line("V", _FOAM_IN, 20 + 1 / 3, -1 / 3), wythe, floor=True,
                              library=library, assembly="HOUSE_WALL_2X6_ZIPR_VENEER_BACKING"))
    lines = {p[0] for m in model.floors[0].members if m.category == "joist" for p in (m.p0, m.p1)}
    assert (min(lines), max(lines)) == pytest.approx((0.0, ft(20).meters))
    assert min(p[1] for p in storey_points(model.plan, model.walls, "main")) == 0.0


def test_brick_on_a_ledge_adds_no_floor_area() -> None:
    """The wythe stands on the basement wall's own width, which is floor area; the brick is not."""
    library = box_library(materials=lib.ALL_MATERIALS,
                          assemblies=(lib.HOUSE_WALL_2X6_ZIPR_VENEER_BACKING, lib.BRICK_VENEER_4,
                                      lib.FOUNDATION_WALL_12_INT))
    wythe = Wall(uid="WV00000001", tag="W-BRICK", start_node="N-V0", end_node="N-V1",
                 assembly="BRICK_VENEER_4", alignment=face("air-gap-int"), top=ft(8))

    def area(*brick):
        def room(key, storey):
            return Room(uid=f"RM0000000{key}", tag=f"RM-{storey}", seed=pt(ft(10), ft(7)),
                        occupancy=Occupancy.LIVING)
        plan = box_plan(*brick, room(1, "main"), library=library, alignment=face("stud-ext"),
                        assembly="HOUSE_WALL_2X6_ZIPR_VENEER_BACKING")
        plan = plan.model_copy(update={"storeys": (box_storey("cellar", ft(-8)), *plan.storeys)})
        nodes, walls = box_shell(wall_type=FoundationWall, key="F", prefix="F",
                                 assembly="FOUNDATION_WALL_12_INT", top_elevation=ft(0),
                                 bottom_elevation=ft(-8))
        plan = plan.with_elements("cellar", (*nodes, *walls, room(2, "cellar")))
        return [s.area_ft2 for s in conditioned_floor_area(resolved(plan)).storeys]
    bare = area()
    assert bare[1] == pytest.approx((240 + 3) * (168 + 3) / 144)  # to the ZIP-R, 1 1/2" out
    assert area(*_line("V", -1.5, 19, 1), wythe) == pytest.approx(bare)


def test_a_wythe_drawn_end_for_end_is_told_to_turn_round() -> None:
    """Drawn the other way the brick stands in the studs; one finding, not one per stud."""
    library = box_library(materials=lib.ALL_MATERIALS, transitions=GENERIC_TRANSITIONS,
                          assemblies=(lib.HOUSE_WALL_2X6_ZIPR_VENEER_BACKING, lib.BRICK_VENEER_4))

    def graded(*xs):
        wythe = Wall(uid="WV00000001", tag="W-BRICK", start_node="N-V0", end_node="N-V1",
                     assembly="BRICK_VENEER_4", alignment=face("air-gap-int"), top=ft(8))
        ctx = check_context(box_plan(*_line("V", _FOAM_IN, *xs), wythe, library=library,
                                     assembly="HOUSE_WALL_2X6_ZIPR_VENEER_BACKING"))
        return member_in_masonry(ctx), veneer_cavity_width(ctx)[0]
    ((buried,), cavity), ((clear,), measured) = graded(1, 19), graded(19, 1)
    assert buried.result is cavity.result is Result.FAIL
    assert "faces the wrong way" in buried.message and "start_node" in cavity.fix_hint
    assert clear.result is Result.PASS and "backing W-1" in measured.message


def test_the_wall_behind_the_brick_is_an_exterior_wall() -> None:
    """Its cladding is another wall. Sheathing alone, as on a lined partition, is not enough."""
    from typehaus.resolve.partition import faces_weather
    from typehaus.takeoff.sheet_goods import sheet_goods_takeoff

    backing = lib.HOUSE_WALL_2X6_ZIPR_VENEER_BACKING
    lined = Assembly(tag="LINED", layers=tuple(
        layer.model_copy(update={"control": frozenset()}) for layer in backing.layers))
    assert faces_weather(backing)
    assert not faces_weather(lined) and not faces_weather(lib.BRICK_VENEER_4)
    library = box_library(materials=lib.ALL_MATERIALS, assemblies=(backing,))
    model = resolved(box_plan(library=library, assembly=backing.tag))
    assert {row["scope"] for row in sheet_goods_takeoff(model)
            if row["material"] == "zip-r"} == {"exterior wall"}
