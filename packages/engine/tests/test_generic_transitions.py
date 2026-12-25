"""``GENERIC_TRANSITIONS`` binds every joint between library assemblies, and faults no other."""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from _box_plan import box_library, box_plan, box_roof, box_shell, box_storey, resolved

from typehaus import library as lib
from typehaus.checks.integrity.transition_binding import condition_coverage, transition_shadowed
from typehaus.emit.draw.details import build_detail, derive_detail_slices
from typehaus.findings import Result
from typehaus.library.transitions import GENERIC_TRANSITIONS
from typehaus.model import FoundationWall, Transition, Window, WindowType, from_node, ft
from typehaus.model.patterns import first_match


def _context(wall, stem, *transitions):
    """A roofed box of ``wall`` with a window, on a crawl storey of ``stem``."""
    library = box_library(
        materials=lib.ALL_MATERIALS, assemblies=(wall, stem, lib.HOUSE_ROOF),
        construction_rules=lib.GENERIC_CONSTRUCTION_RULES,
        window_types=(WindowType(tag="WT", width=ft(3), height=ft(4)),),
        transitions=(*transitions, *GENERIC_TRANSITIONS))
    nodes, walls = box_shell(prefix="F", key="f", wall_type=FoundationWall, assembly=stem.tag,
                             top_elevation=ft(0), bottom_elevation=ft(-4))
    window = Window(uid="WN00000001", tag="WN-1", host="W-1", type_ref="WT",
                    position=from_node("N-1", ft(8)), sill_height=ft(3))
    plan = box_plan(window, box_roof(assembly="HOUSE_ROOF"), library=library, assembly=wall.tag)
    plan = plan.model_copy(update={"storeys": (box_storey("crawl", ft(-4)), *plan.storeys)})
    plan = plan.with_elements("crawl", (*nodes, *walls))
    return SimpleNamespace(model=resolved(plan), plan=plan)


def _findings(ctx):
    assert ctx.model.conditions
    return condition_coverage(ctx) + transition_shadowed(ctx)


@pytest.mark.parametrize("wall, stem", (
    (lib.HOUSE_WALL_2X6_WITH_ZIPR, lib.FOUNDATION_WALL_CMU_8),
    (lib.DORMER_WALL_2X4_ZIP_VINYL, lib.GARAGE_ICF),
    (lib.GARAGE_ICF, lib.FOUNDATION_WALL_8_INT),
    (lib.GLAZED_WALL_MULTIWALL_16MM, lib.FOUNDATION_WALL_8_INT),
    (lib.BRICK_VENEER_4, lib.FOUNDATION_WALL_8_INT),
    (lib.GARAGE_SEPARATION_GWB_HALF, lib.FOUNDATION_WALL_8_INT),
), ids=("house on block", "garage on ICF", "ICF garage", "glazed", "veneer", "separation"))
def test_library_walls_need_no_transition_of_the_house(wall, stem):
    ctx = _context(wall, stem)
    assert [(f.result, f.message) for f in _findings(ctx) if f.result is not Result.PASS] == []
    details = derive_detail_slices(ctx.model)
    assert details or wall.role == "lining"  # a separation's joints are drawn on the wall behind
    assert all(build_detail(ctx.model, detail)[0].nodes for detail in details)


def test_a_glazed_wall_meeting_a_framed_one_is_left_to_the_house():
    """Its sill row once took every joint, so this one read as bound."""
    library = box_library(transitions=GENERIC_TRANSITIONS, assemblies=(
        lib.GLAZED_WALL_MULTIWALL_16MM, lib.HOUSE_WALL_2X6_WITH_ZIPR))
    key = "assembly_change:GLAZED_WALL_MULTIWALL_16MM|HOUSE_WALL_2X6_WITH_ZIPR"
    assert first_match(library, key) is None


def test_an_unbound_joint_says_how_a_house_assembly_gets_its_rows():
    """A house's own wall is bound by its role, whatever its tag; the finding says so."""
    own = lib.HOUSE_WALL_2X6_WITH_ZIPR.model_copy(update={"tag": "WALL_OF_MY_OWN"})
    assert condition_coverage(_context(own, lib.FOUNDATION_WALL_CMU_8)) == []
    unstated = own.model_copy(update={"tag": "HOUSE_WALL_OF_MY_OWN", "role": "enclosure"})
    (found, *_rest) = condition_coverage(_context(unstated, lib.FOUNDATION_WALL_CMU_8))
    assert "Assembly.role" in found.fix_hint and "condition_pattern" in found.fix_hint


def test_a_house_row_ahead_of_the_catalog_is_no_mistake():
    own = Transition(uid="TESTTR00001", tag="TR-OWN", star=True, overlay="window-head-jamb-sill",
                     condition_pattern="opening_perimeter:HOUSE_WALL_2X6_WITH_ZIPR")
    found = _findings(_context(lib.HOUSE_WALL_2X6_WITH_ZIPR, lib.FOUNDATION_WALL_CMU_8, own))
    assert [f.result for f in found] == [Result.PASS]
