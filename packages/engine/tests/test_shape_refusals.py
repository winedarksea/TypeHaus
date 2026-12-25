"""Shapes the engine would frame wrongly are refused: a notched floor, two roofs crossing,
and a garage's fire board drawn off the face it lines."""

from __future__ import annotations

import pytest
from _box_plan import STUD_WALL, box_floor, box_library, box_plan, box_roof, box_shell, box_storey

from typehaus.model import (
    Arch,
    Assembly,
    Dormer,
    Layer,
    LayerFunction,
    Node,
    RoofForm,
    RoughOpening,
    Wall,
    from_node,
    ft,
    inch,
    pt,
)
from typehaus.resolve import resolve

#: 20' x 14' with its 10' x 6' north-east corner missing.
_NOTCHED = ((0, 0), (20, 0), (20, 8), (10, 8), (10, 14), (0, 14))


def _found(plan, check_id):
    return [f for f in resolve(plan)[1] if f.check_id == check_id]


def test_a_floor_outline_that_is_not_a_rectangle_is_refused():
    notched = tuple(pt(ft(x), ft(y)) for x, y in _NOTCHED)
    whole = tuple(pt(ft(x), ft(y)) for x, y in ((0, 0), (20, 0), (20, 14), (0, 14)))
    (finding,) = _found(box_plan(box_floor(outline=notched)), "integrity.floor_outline")
    assert finding.severity.value == "error" and "60 sf" in finding.message
    for outline in (whole, ()):
        assert not _found(box_plan(box_floor(outline=outline)), "integrity.floor_outline")


def test_a_floor_with_no_outline_in_an_l_of_walls_is_refused():
    plan = box_plan()
    nodes = [Node(uid=f"N10000000{i}", tag=f"N-{i}", position=pt(ft(x), ft(y)))
             for i, (x, y) in enumerate(_NOTCHED, 1)]
    walls = [Wall(uid=f"W10000000{i}", tag=f"W-{i}", start_node=f"N-{i}",
                  end_node=f"N-{i % 6 + 1}", assembly="EXT", top=ft(9)) for i in range(1, 7)]
    floor = box_floor()
    floor = floor.model_copy(update={"joists": floor.joists.model_copy(
        update={"bearing_refs": ("W-1", "W-5")})})
    (finding,) = _found(plan.with_elements("main", (*nodes, *walls, floor)),
                        "integrity.floor_outline")
    # Measured to the walls' faces, so a little under the 60 sf between their lines.
    assert "one FloorSystem per rectangle" in finding.message


@pytest.mark.parametrize("bears_on", [("W-1", "W-3"), ("W-2", "W-4")])
def test_a_shed_dormer_is_refused_once_whatever_it_bears_on(bears_on):
    """Bearing it on its front asked for the cheeks; bearing it on the cheeks asked again."""
    from _helpers import check_context

    from typehaus.checks.registry import run_checks

    shed = box_roof(uid="RF00000002", tag="RF-DM", form=RoofForm.SHED, bearing_refs=bears_on)
    dormer = Dormer(uid="DM00000001", tag="DM", host_roof="RF", roof="RF-DM",
                    front_wall=("W-1",), cheek_walls=("W-2", "W-4"))
    plan = box_plan(box_roof(), shed, dormer)
    model, findings = resolve(plan)
    (finding,) = [f for f in findings if "RF-DM" in f.message]
    assert finding.check_id == "integrity.dormer" and "gable only" in finding.message
    assert not run_checks(check_context(model=model), only=("integrity.dormer",)).findings


@pytest.mark.parametrize("ridge, crosses", [
    ("y", True),   # the same walls' gable turned a quarter: valleys nobody frames
    ("x", False),  # the same roof again: nothing passes through anything
])
def test_two_roofs_that_run_through_each_other_are_refused(ridge, crosses):
    other = box_roof(uid="RF00000002", tag="RF-2", ridge_direction=ridge,
                     bearing_refs=("W-2", "W-4") if ridge == "y" else ("W-1", "W-3"))
    found = _found(box_plan(box_roof(), other), "integrity.roof_crossing")
    assert [f.element_tags for f in found] == ([("RF", "RF-2")] if crosses else [])


@pytest.mark.parametrize("x, move", [
    (240, "+3.0000 in along x"),  # on the house wall's own line, the natural first try
    (243, None),                  # 2 3/4" to the stud face, half the 1/2" board
    (244, "-1.0000 in along x"),
])
def test_a_garage_board_off_the_wall_it_lines_is_told_where_to_go(x, move):
    board = Assembly(tag="BOARD", role="lining", layers=(Layer(
        name="gwb", material_ref="wood", thickness=inch(0.5), function=LayerFunction.FINISH),))
    nodes, walls = box_shell(x=inch(x), key="1", prefix="G", each={"W-G4": {"assembly": "BOARD"}})
    upper_nodes, upper = box_shell(key="2", prefix="U")
    plan = box_plan(library=box_library(assemblies=(STUD_WALL, board)))
    plan = plan.model_copy(update={"storeys": (
        *plan.storeys, box_storey("garage"), box_storey("upper", ft(10)))})
    plan = plan.with_elements("garage", (*nodes, *walls)).with_elements(
        "upper", (*upper_nodes, *upper))
    found = _found(plan, "integrity.lining_line")
    assert [f.element_tags for f in found] == ([("W-G4", "W-2")] if move else [])
    assert all(move in f.fix_hint for f in found)
    assert not _found(plan, "integrity.stack_ambiguous")


@pytest.mark.parametrize("framed", [True, False])
def test_an_arched_head_is_flagged_only_in_a_framed_wall(framed):
    (stud,) = STUD_WALL.layers
    wall = STUD_WALL if framed else STUD_WALL.model_copy(update={"layers": (
        stud.model_copy(update={"framing": None}),)})
    hole = RoughOpening(uid="R000000001", tag="RO-1", host="W-1", width=ft(3), height=ft(7),
                        position=from_node("N-1", ft(4)), arch=Arch(rise=inch(8)))
    found = _found(box_plan(hole, library=box_library(assemblies=(wall,))), "integrity.arch_host")
    assert [f.element_tags for f in found] == ([("RO-1", "W-1")] if framed else [])
