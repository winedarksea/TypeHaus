"""The plan-overlap rules read each side of a French pair or bifold, up to the leaf's own top."""

import math
from dataclasses import replace
from types import SimpleNamespace

import pytest
from shapely.geometry import box

from typehaus.checks.advisory.door_pair_swing import door_pair_swing
from typehaus.checks.mep.shower_door import shower_door_swing
from typehaus.findings import Result
from typehaus.model.enums import DoorOperation
from typehaus.resolve.geometry_openings import _opening_parts
from typehaus.resolve.mep_door_swing import door_leaves
from typehaus.resolve.opening_motion import opening_motion
from typehaus.resolve.pipeline import _door_swing_clearance
from typehaus.resolve.placeable_clear_floor_obstruction import PlaceableBodyProfile
from typehaus.resolve.placeables import _door_swing_conflicts


@pytest.mark.parametrize(("operation", "hit"), [("swing", False), ("double_swing", True),
                                                 ("bifold", True)])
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


def test_a_two_panel_bifold_is_one_pair_at_the_hinge_jamb(catlin_model_ro):
    # O-S-CLOSET rebuilt as a two-panel set: drawn leaves, sweep and motion together.
    model = catlin_model_ro
    four = next(o for o in model.openings if o.tag == "O-S-CLOSET")
    wall, types = model.wall(four.host_wall), model.plan.library.door_types
    two = replace(four, bifold_panels=2)
    (leaf,) = [p for p in _opening_parts(wall, two, DoorOperation.BIFOLD)
               if p.key == "bifold_leaf"]
    assert len(leaf.solids) == 2
    assert len(door_leaves(two, wall, types)) == 1 and len(door_leaves(four, wall, types)) == 2
    parts = SimpleNamespace(by_uid=lambda uid: SimpleNamespace(parts=(leaf,)))
    stub = SimpleNamespace(plan=model.plan, wall=model.wall, geometry=parts)
    outer, inner = opening_motion(stub, two).leaves
    assert outer.name == "end_outer" and inner.parent == outer.name
    assert 2 * outer.box.half[0] == pytest.approx(two.width_m / 2, rel=0.1)


def test_a_bifold_sweeps_one_panel_width():
    wall = SimpleNamespace(axis=((0, 0), (4, 0)))
    handed = SimpleNamespace(flip_hinge=False, flip_swing=False)
    for panels in (4, 2):
        ring = _door_swing_clearance(wall, 2.0, 1.6, None, "bifold", None, handed, panels)
        assert math.dist(ring[0], ring[1]) == pytest.approx(1.6 / panels)


@pytest.mark.parametrize(("second_sill", "passive", "result"), [
    (0.0, None, Result.ADVISORY), (0.0, "east", Result.PASS), (3.0, None, Result.PASS)])
def test_two_doors_over_one_floor(second_sill, passive, result):
    # A 2 m pair on y=0 (leaf rings hinged at x=2 and, mirrored, x=0); B swings over x=2's side.
    walls = [SimpleNamespace(tag="W", storey="s", base_ref_z_m=0.0, axis=((0, 0), (4, 0)))]
    quarter = [(math.cos(math.radians(a)), math.sin(math.radians(a))) for a in range(0, 91, 15)]
    pair = [(2.0, 0.0), *((2.0 - x, y) for x, y in quarter)]
    other = [(2.2, 0.0), *((2.2 - x, y) for x, y in quarter)]
    doors = [SimpleNamespace(tag=tag, type_ref=kind, host_wall="W", is_door=True, sill_m=sill,
                             height_m=2.0, center_along_m=1.0, swing_clearance=ring,
                             hand=SimpleNamespace(passive_leaf=passive if tag == "A" else None))
             for tag, kind, sill, ring in (("A", "PAIR", 0.0, pair),
                                           ("B", None, second_sill, other))]
    plan = SimpleNamespace(library=SimpleNamespace(
        door_types=(SimpleNamespace(tag="PAIR", operation="double_swing"),)))
    ctx = SimpleNamespace(model=SimpleNamespace(walls=walls, openings=doors), plan=plan)
    (finding,) = door_pair_swing(ctx)
    assert finding.result is result, finding.message
    if result is Result.ADVISORY:
        assert finding.element_tags == ("A", "B")
        assert "opens only to about" in finding.message
    assert ("bolted leaf" in finding.message) is (passive is not None)


def test_doors_that_catch_only_part_open_are_reported():
    # Facing 0.8 m leaves across a 1.2 m hall, latch against latch: each passes the other's
    # open leaf, and they still meet mid-swing.
    arc = [(math.cos(math.radians(a)) * 0.8, math.sin(math.radians(a)) * 0.8)
           for a in range(0, 91, 10)]
    rings = {"A": [(0.0, 0.0), *arc], "B": [(1.0, 1.2), *((1.0 - x, 1.2 - y) for x, y in arc)]}
    walls = [SimpleNamespace(tag="W", storey="s", base_ref_z_m=0.0)]
    doors = [SimpleNamespace(tag=tag, type_ref=None, host_wall="W", is_door=True, sill_m=0.0,
                             height_m=2.0, swing_clearance=ring,
                             hand=SimpleNamespace(passive_leaf=None))
             for tag, ring in rings.items()]
    ctx = SimpleNamespace(model=SimpleNamespace(walls=walls, openings=doors),
                          plan=SimpleNamespace(library=SimpleNamespace(door_types=())))
    (finding,) = door_pair_swing(ctx)
    assert finding.result is Result.ADVISORY and "both are part open" in finding.message
