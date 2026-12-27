"""One hinge specification for doors and windows (decision #182)."""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from _box_house import box_house

from typehaus.edit import macros
from typehaus.resolve import resolve
from typehaus.resolve.opening_hand import opening_hand
from typehaus.source import load_plan
from typehaus.source.inmemory import apply_ops_to_plan
from typehaus.source.ops import DELETE_FIELD, PatchOp

EAST = ((0.0, 0.0), (4.0, 0.0))
WEST = ((4.0, 0.0), (0.0, 0.0))
SLOPED = ((0.0, 0.0), (4.0, 2.0))


def _hand(kind, operation, axis, outward=(0.0, -1.0), **words):
    return opening_hand(SimpleNamespace(element_kind=kind, **words), operation, axis, outward)


def test_a_word_means_the_same_jamb_whichever_way_the_wall_was_drawn():
    for axis, flips in ((EAST, (True, True)), (WEST, (False, False))):
        got = _hand("Door", "swing", axis, hinge="west", swing="south")
        assert (got.flip_hinge, got.flip_swing) == flips
        assert (got.hand.hinge, got.hand.hinge_opposite, got.hand.hinge_stated) == (
            "west", "east", True)
    sloped = _hand("Door", "swing", SLOPED, hinge="south")
    assert sloped.flip_hinge and not sloped.unusable


def test_an_unstated_side_is_the_end_jamb_and_the_left_normal():
    got = _hand("Door", "swing", EAST)
    assert (got.flip_hinge, got.flip_swing) == (False, False)
    assert (got.hand.hinge, got.hand.swing) == ("east", "north")
    assert not got.hand.hinge_stated and not got.hand.swing_stated


def test_a_side_the_operation_lacks_is_none_and_its_word_inert():
    assert _hand("Window", "fixed", EAST, hinge="west").hand.hinge is None
    bifold = _hand("Door", "bifold", EAST, hinge="west", swing="south")
    assert bifold.hand.hinge is None and not bifold.flip_hinge and bifold.flip_swing
    pocket = _hand("Door", "pocket", EAST, hinge="west", swing="south")
    assert pocket.hand.swing is None and pocket.flip_hinge and not pocket.flip_swing


def test_a_pairs_bolted_side_is_stated_or_not_and_inert_elsewhere():
    unstated = _hand("Door", "double_swing", EAST).hand
    assert (unstated.passive_leaf, unstated.passive_leaf_next) == (None, "east")
    stated = _hand("Door", "double_swing", EAST, passive_leaf="west").hand
    assert (stated.passive_leaf, stated.passive_leaf_next) == ("west", "east")
    square = _hand("Door", "double_swing", EAST, passive_leaf="north")
    assert square.unusable == (("passive_leaf", "north"),) and square.hand.passive_leaf is None
    single = _hand("Door", "swing", EAST, passive_leaf="north")
    assert not single.unusable and single.hand.passive_leaf_next is None


def test_a_word_square_to_the_wall_is_refused_and_the_default_used():
    got = _hand("Door", "swing", EAST, hinge="north")
    assert got.unusable == (("hinge", "north"),)
    assert got.hand.hinge == "east" and not got.hand.hinge_stated


def test_a_sash_opens_the_way_its_operation_does():
    # Outdoors is south; the left normal of an eastward wall is north, so out is flipped.
    for axis, out_flips in ((EAST, True), (WEST, False)):
        assert _hand("Window", "casement", axis).flip_swing is out_flips
        assert _hand("Window", "awning", axis).flip_swing is out_flips
        assert _hand("Window", "tilt_turn", axis).flip_swing is not out_flips


# --- through the wall macros, on the box house (door D-101 on the south wall) ---------------

@pytest.fixture(scope="module")
def plan(tmp_path_factory):
    return load_plan(box_house(tmp_path_factory.mktemp("hand") / "box")).plan


def _apply(plan, ops):
    return apply_ops_to_plan(plan, ops)[0]


def _door(plan):
    return next(e for e in plan.all_elements() if e.element_kind == "Door")


def test_a_wrong_axis_word_is_an_error_finding(plan):
    door = _door(plan)
    bad = _apply(plan, [PatchOp("update", "Door", door.tag, {"hinge": "north"})])
    assert door.tag in {tag for f in resolve(bad)[1] if f.check_id == "integrity.opening_hand"
                        for tag in f.element_tags}


def test_heal_writes_out_a_default_side_when_it_reverses_the_wall(plan):
    door = _door(plan)
    split = macros.split_wall(plan, "main", door.host, ("2'", "0'"))
    seg = next(o for o in split.ops if o.op == "add" and o.type == "Wall")
    mid, far = seg.fields["start_node"], seg.fields["end_node"]
    # The door's segment authored backwards, its sides left on the default.
    before = _apply(_apply(plan, split.ops), [
        PatchOp("update", "Wall", seg.tag, {"start_node": far, "end_node": mid}),
        PatchOp("update", "Door", door.tag, {"hinge": DELETE_FIELD, "swing": DELETE_FIELD})])
    assert _door(before).host == seg.tag

    def sides(p):
        hand = next(o for o in resolve(p)[0].openings if o.tag == door.tag).hand
        return hand.hinge, hand.swing

    after = _apply(before, macros.heal_walls(before, "main", mid).ops)
    assert _door(after).host == door.host
    assert sides(after) == sides(before)


def test_rehost_drops_a_word_the_new_wall_cannot_use(plan):
    door = _door(plan)
    stated = _apply(plan, [PatchOp("update", "Door", door.tag,
                                   {"hinge": "west", "swing": "south"})])
    square = macros.rehost_opening(stated, "main", tag=door.tag, host="W-104", along="2'")
    moved = _door(_apply(stated, square.ops))
    assert (moved.hinge, moved.swing) == (None, None)
