"""The plan-overlap rules read each leaf of a French pair, up to the leaf's own top."""

from types import SimpleNamespace

import pytest
from shapely.geometry import box

from typehaus.checks.mep.shower_door import shower_door_swing
from typehaus.findings import Result
from typehaus.resolve.placeable_clear_floor_obstruction import PlaceableBodyProfile
from typehaus.resolve.placeables import _door_swing_conflicts


@pytest.mark.parametrize(("operation", "hit"), [("swing", False), ("double_swing", True)])
def test_a_body_in_the_second_leaf_is_seen(operation, hit):
    # Hinge leaf over x 1..2 of a wall on y=0; its twin mirrors about x=2 to x 2..3.
    twin = ((2.4, 0.2), (2.8, 0.2), (2.8, 0.6), (2.4, 0.6))
    wall = SimpleNamespace(tag="W", storey="s", axis=((0, 0), (4, 0)), base_ref_z_m=0.0)
    door = SimpleNamespace(tag="D", type_ref="DT", host_wall="W", sill_m=0.0, height_m=2.0,
                           center_along_m=2.0, swing_clearance=((1, 0), (2, 0), (1, 1)))
    shower = SimpleNamespace(tag="SH", storey="s", entry=((0, 0), (1, 0)), sector=twin,
                             free_angle_degrees=90.0, max_opening_degrees=90.0,
                             front_blockers=())
    plan = SimpleNamespace(library=SimpleNamespace(
        door_types=(SimpleNamespace(tag="DT", operation=operation),)))
    model = SimpleNamespace(
        plan=plan, walls=[wall], openings=[door], shower_enclosures=[shower],
        canvas_objects=[SimpleNamespace(uid="u", tag="CHAIR", storey="s", z_m=0.0)])

    conflicts = _door_swing_conflicts(model, {"u": PlaceableBodyProfile(0.0, 1.0)},
                                      {"u": box(2.4, 0.2, 2.8, 0.6)})
    assert [f.element_tags for f in conflicts] == ([("D", "CHAIR")] if hit else [])
    # The twin hinges at x=3: the corner it meets first is (2.4, 0.2), atan(0.2 / 0.6).
    assert all("opens to about 18 degrees" in f.message for f in conflicts)
    (finding,) = shower_door_swing(SimpleNamespace(model=model, plan=plan))
    assert finding.result is (Result.ADVISORY if hit else Result.PASS), finding.message


@pytest.mark.parametrize(("base_in", "hit"), [(82, True), (89, False)])
def test_the_leaf_top_decides_not_the_80_inch_headroom(base_in, hit):
    # An 80" door on an 8" step: the leaf tops out 88" over the floor.
    base = base_in * 0.0254
    wall = SimpleNamespace(tag="W", storey="s", axis=((0, 0), (4, 0)), base_ref_z_m=8 * 0.0254)
    door = SimpleNamespace(tag="D", type_ref=None, host_wall="W", sill_m=0.0,
                           height_m=80 * 0.0254, swing_clearance=((1, 0), (2, 0), (1, 1)))
    model = SimpleNamespace(
        plan=SimpleNamespace(library=SimpleNamespace(door_types=())), walls=[wall],
        openings=[door], canvas_objects=[SimpleNamespace(uid="u", tag="HEAD", storey="s",
                                                         z_m=base)])
    found = _door_swing_conflicts(model, {"u": PlaceableBodyProfile(base, 0.25, 0.2)},
                                  {"u": box(1.1, 0.1, 1.4, 0.4)})
    assert bool(found) is hit
