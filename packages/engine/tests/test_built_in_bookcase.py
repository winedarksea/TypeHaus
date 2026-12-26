"""Fitted bookcase geometry stays board-accurate in every consumer contract."""

from __future__ import annotations

import pytest

from typehaus.model import (
    Building,
    BuiltInBookcaseBay,
    BuiltInBookcaseSpec,
    FurnitureType,
    Project,
    Site,
    ft,
    inch,
    m,
)
from typehaus.model.built_in_bookcase import built_in_bookcase_dimensions, built_in_bookcase_parts
from typehaus.model.canvas import canvas_object_types
from typehaus.model.plan import Library, PlanModel


@pytest.fixture
def stepped_spec() -> BuiltInBookcaseSpec:
    return BuiltInBookcaseSpec(
        bays=(
            BuiltInBookcaseBay(clear_width=inch(31.25), height=ft(5), horizontal_board_count=5),
            BuiltInBookcaseBay(clear_width=inch(31.25), height=ft(3.5), horizontal_board_count=4),
            BuiltInBookcaseBay(clear_width=inch(31.25), height=ft(2.5), horizontal_board_count=3),
        ),
        shelf_depth=inch(9.875), horizontal_board_thickness=inch(1.5),
        divider_thickness=inch(.75), back_thickness=inch(.75),
    )


def test_stepped_bookcase_generates_exact_back_divider_and_board_counts(stepped_spec) -> None:
    parts = built_in_bookcase_parts(stepped_spec)
    backs = [part for part in parts if part.role == "back"]
    dividers = [part for part in parts if part.role == "divider"]
    boards = [part for part in parts if part.role == "horizontal_board"]

    assert len(backs) == 3
    assert len(dividers) == 4
    assert len(boards) == 12
    assert [part.size[2] * 12 / .3048 for part in backs] == pytest.approx([60, 42, 30])
    assert [part.size[2] * 12 / .3048 for part in dividers] == pytest.approx([60, 60, 42, 30])
    assert [part.z0_m * 12 / .3048 for part in boards if part.bay_index == 0][0] == pytest.approx(0)
    top_board = [part for part in boards if part.bay_index == 0][-1]
    assert top_board.z1_m * 12 / .3048 == pytest.approx(60)


def test_bookcase_dimensions_and_browser_parts_share_one_geometry_source(stepped_spec) -> None:
    width, depth, height = built_in_bookcase_dimensions(stepped_spec)
    assert tuple(value * 12 / .3048 for value in (width, depth, height)) == pytest.approx(
        (96.75, 10.625, 60))
    furniture = FurnitureType(tag="F-BUILT-IN", name="Stepped built-in bookcase",
                              footprint=(inch(96.75), inch(10.625)), height=ft(5),
                              built_in_bookcase=stepped_spec)
    plan = PlanModel(
        project=Project(name="test", project_uuid="00000000-0000-0000-0000-000000000001",
                        building=Building(name="test"), site=Site(lat=0, lon=0, elevation=m(0))),
        library=Library(furniture_types=(furniture,)),
    )
    record = canvas_object_types(plan)[0]
    assert len(record["model_parts"]) == 19
    assert len(record["plan_strokes"]) == 7
    assert {part["role"] for part in record["model_parts"]} == {
        "back", "divider", "horizontal_board"}


def test_optional_west_filler_closes_return_without_becoming_a_bay(stepped_spec) -> None:
    filled = stepped_spec.model_copy(update={"west_filler_width": inch(2.625)})
    width, _depth, _height = built_in_bookcase_dimensions(filled)
    fillers = [part for part in built_in_bookcase_parts(filled) if part.role == "filler"]
    assert width * 12 / .3048 == pytest.approx(99.375)
    assert len(fillers) == 1
    assert fillers[0].size[0] * 12 / .3048 == pytest.approx(2.625)


def test_closed_base_emits_a_front_panel_and_lifts_every_board_above_it() -> None:
    """The bath 1 case: carcass front panel to 35-1/4", boards topping 36..84" on a 12" pitch."""
    spec = BuiltInBookcaseSpec(
        bays=(BuiltInBookcaseBay(clear_width=inch(18.5), height=inch(84),
                                 horizontal_board_count=5, closed_base_height=inch(35.25)),),
        shelf_depth=inch(29.25), horizontal_board_thickness=inch(.75),
        divider_thickness=inch(.75), back_thickness=inch(.75),
    )
    parts = built_in_bookcase_parts(spec)
    to_in = 12 / .3048
    (panel,) = [part for part in parts if part.role == "front_panel"]
    assert panel.z0_m == pytest.approx(0) and panel.z1_m * to_in == pytest.approx(35.25)
    assert panel.size[0] * to_in == pytest.approx(18.5)
    assert panel.size[1] * to_in == pytest.approx(.75)
    # Flush with the shelf fronts, which are the carcass front.
    _width, depth, _height = built_in_bookcase_dimensions(spec)
    assert panel.center[1] - panel.size[1] / 2 == pytest.approx(-depth / 2)
    tops = [part.z1_m * to_in for part in parts if part.role == "horizontal_board"]
    assert tops == pytest.approx([36, 48, 60, 72, 84])


def test_an_end_on_the_wall_drops_its_divider_and_opens_the_base_to_that_wall() -> None:
    spec = BuiltInBookcaseSpec(
        bays=(BuiltInBookcaseBay(clear_width=inch(6), height=inch(84),
                                 horizontal_board_count=5, closed_base_height=inch(35.25)),),
        shelf_depth=inch(29.25), horizontal_board_thickness=inch(.75),
        divider_thickness=inch(.75), back_thickness=inch(.75),
        shelf_nosing_depth=inch(.75), shelf_nosing_height=inch(1.5),
        face_strip_width=inch(.75), first_end_on_wall=True,
    )
    parts = built_in_bookcase_parts(spec)
    to_in = 12 / .3048
    assert built_in_bookcase_dimensions(spec)[0] * to_in == pytest.approx(6.75)
    (divider,) = [part for part in parts if part.role == "divider"]
    assert divider.center[0] * to_in == pytest.approx(3)
    for part in parts:
        if part.role in {"front_panel", "shelf_nosing", "horizontal_board", "back"}:
            assert (part.center[0] - part.size[0] / 2) * to_in == pytest.approx(-3.375)
            assert part.size[0] * to_in == pytest.approx(6)


def test_a_closed_base_must_sit_inside_its_bay() -> None:
    with pytest.raises(ValueError):
        BuiltInBookcaseBay(clear_width=inch(18), height=inch(30), horizontal_board_count=2,
                           closed_base_height=inch(30))


def test_board_tops_place_each_board_and_a_zero_back_emits_no_back() -> None:
    """The catlin pantry case: backless ply ladder, graduated tops with no floor board."""
    tops = (21.25, 36.5, 50.75, 64, 74, 84)
    spec = BuiltInBookcaseSpec(
        bays=(BuiltInBookcaseBay(clear_width=inch(35.375), height=inch(84),
                                 horizontal_board_count=6,
                                 board_tops=tuple(inch(top) for top in tops)),),
        shelf_depth=inch(18), horizontal_board_thickness=inch(1.25),
        divider_thickness=inch(.75), back_thickness=inch(0),
        panel_material_ref="ply", board_material_ref="oak",
    )
    parts = built_in_bookcase_parts(spec)
    to_in = 12 / .3048
    assert not [part for part in parts if part.role == "back"]
    boards = [part for part in parts if part.role == "horizontal_board"]
    assert [part.z1_m * to_in for part in boards] == pytest.approx(tops)
    assert {part.material_ref for part in boards} == {"oak"}
    assert {part.material_ref for part in parts if part.role == "divider"} == {"ply"}
    assert built_in_bookcase_dimensions(spec)[1] * to_in == pytest.approx(18)
    with pytest.raises(ValueError):
        BuiltInBookcaseBay(clear_width=inch(35), height=inch(84), horizontal_board_count=2,
                           board_tops=(inch(40), inch(80)))
