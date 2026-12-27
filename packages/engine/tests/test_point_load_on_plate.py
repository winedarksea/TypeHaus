"""``structural.point_load_on_plate`` - IRC R602.3.2 / R602.3.3.

The check runs on two stacked boxes: an upper bearing wall with a door under a roof, whose
header jack packs land on the lower wall's plate. Catlin's numbers, in the ``catlin`` tier,
are the hand-worked ones in ``houses/catlin/notes/point_load_on_plate.md``.
"""

from __future__ import annotations

import dataclasses

import pytest
from _box_plan import (
    box_floor,
    box_library,
    box_plan,
    box_roof,
    box_shell,
    box_storey,
    resolved,
)
from _helpers import check_context

from typehaus.checks.structural.point_load_on_plate import CID, grade, point_load_on_plate
from typehaus.findings import Result
from typehaus.library import ALL_DOOR_TYPES
from typehaus.model import Beam, Door, JoistSpec, Node, Post, from_node, ft, inch, pt
from typehaus.model.enums import StructuralRole
from typehaus.quantities import m
from typehaus.resolve.framing.load_studs import place_load_studs


def _stacked(door_at, added=(), height=None):
    """``check_context`` of two stacked boxes; ``D-U`` sits ``door_at`` along the upper wall and
    each member of ``added`` is an authored stud on ``W-1``'s sole (``height`` tall, else full)."""
    bearing = {"structural_role": StructuralRole.BEARING}
    library = box_library(door_types=ALL_DOOR_TYPES)
    plan = box_plan(library=library, each={"W-1": bearing, "W-3": bearing})
    nodes, walls = box_shell(key="U", prefix="U", each={
        f"W-U{i}": {"stacks_on": f"W-{i}", **(bearing if i in (1, 3) else {})}
        for i in range(1, 5)})
    plan = plan.model_copy(update={"storeys": (*plan.storeys,
                                               box_storey("upper", elevation=ft(10)))})
    door = Door(uid="D000000001", tag="D-U", host="W-U1", type_ref="DT-INT-SWING36",
                position=from_node("N-U1", door_at))
    deck = box_floor(tag="FS-U",
                     joists=JoistSpec(direction="y", bearing_refs=("W-1", "W-3")))
    roof = box_roof(bearing_refs=("W-U1", "W-U3"))
    studs = tuple(Post(uid=f"P00000000{i}", tag=f"P-{i}", position=pt(m(s.p0[0]), m(s.p0[1])),
                       size="1.5x5.5", height=height or m(s.z1_m - s.z0_m), within_wall="W-1",
                       supported_by="W-1") for i, s in enumerate(added))
    storey = plan.storeys[0].tag
    plan = plan.with_elements(storey, (*plan.storey_elements(storey), *studs))
    return check_context(plan.with_elements("upper", (*nodes, *walls, door, deck, roof)))


def _load_studs(ctx):
    return [m for m in ctx.model.wall("W-1").members if m.child_key.startswith("stud-load-")]


def _without_load_studs(ctx):
    index, wall = next((i, w) for i, w in enumerate(ctx.model.walls) if w.tag == "W-1")
    ctx.model.walls[index] = dataclasses.replace(wall, members=tuple(
        m for m in wall.members if not m.child_key.startswith("stud-load-")))
    return ctx


def test_a_jack_pack_past_reach_takes_a_derived_stud_and_passes():
    ctx = _stacked(inch(33))
    assert len(_load_studs(ctx)) == 1
    [finding] = point_load_on_plate(ctx)
    assert finding.result is Result.PASS and "2 point load(s)" in finding.message


def test_without_the_derived_stud_the_same_pack_is_unknown():
    """8.0" off the nearest stud on a double plate: past R602.3.3's 5"."""
    findings = point_load_on_plate(_without_load_studs(_stacked(inch(33))))
    [unknown] = [f for f in findings if f.result is Result.UNKNOWN]
    assert '8.0" from W-1' in unknown.message
    assert unknown.element_tags == ("D-U", "W-U1", "W-1")


def test_a_stud_added_on_the_sole_carries_the_pack():
    (derived,) = _load_studs(_stacked(inch(33)))
    [finding] = point_load_on_plate(_without_load_studs(_stacked(inch(33), (derived,))))
    assert finding.result is Result.PASS and "2 point load(s)" in finding.message


def test_a_short_stud_on_the_sole_carries_nothing():
    (derived,) = _load_studs(_stacked(inch(33)))
    ctx = _without_load_studs(_stacked(inch(33), (derived,), height=inch(12)))
    assert Result.UNKNOWN in {f.result for f in point_load_on_plate(ctx)}


def test_a_pack_within_five_inches_needs_no_stud():
    ctx = _stacked(inch(30))
    assert not _load_studs(ctx)
    [finding] = point_load_on_plate(ctx)
    assert finding.result is Result.PASS and '5.0")' in finding.message


def test_the_grading_rule_by_gap_and_plate_count():
    assert grade(1.0, 1, True)[0] == "pass"
    assert grade(5.0, 2, True)[0] == "pass"
    assert grade(5.1, 2, True)[0] == "unknown"
    assert grade(2.4, 1, True)[0] == "fail"  # a joist on a single plate
    assert grade(2.4, 1, False)[0] == "unknown"  # a header pack there has no code row


@pytest.mark.catlin
def test_catlin_hand_numbers(catlin_ctx):
    found = [f for f in point_load_on_plate(catlin_ctx) if f.check_id == CID]
    assert not [f for f in found if f.result in (Result.FAIL, Result.UNKNOWN)]
    # Section 4: the three jack packs past a stud's reach each take a derived stud.
    studs = {w.tag: sorted(round(m.p0[1] / 0.0254, 2) for m in w.members
                           if m.child_key.startswith("stud-load-"))
             for w in catlin_ctx.model.walls if w.tag in ("W-M-C1", "W-S-C1")}
    # BM-M-SPIRAL's end takes a pack of its own; the last is under D-S-SUITE.
    assert studs["W-M-C1"][:-1] == [66.0, 67.5, 69.0, 70.5, 72.0]
    assert studs["W-M-C1"][-1] == pytest.approx(152.13, abs=0.1)
    # D-A-HALVES: the left pack's bay holds the plant transfer grilles, so its stud is a
    # sister on stud-001 (64"), 4.5" off the pack; the right one stands under its pack.
    assert studs["W-S-C1"] == [65.5, pytest.approx(105.74, abs=0.01)]
    # Section 3: FO-A-STAIR's south pack passes, 4.5" at worst on its north corners.
    (summary,) = [f for f in found if f.result is Result.PASS]
    assert "worst" in summary.message


def test_a_blocked_station_takes_the_nearest_admissible_one():
    t = 1.5
    # Exact station free: taken as is.
    assert place_load_studs([(70.0, 5.0)], [], [64.0, 80.0], t) == [70.0]
    # Exact station in an opening band (72 +/- 6): a sister on the 64" stud, not a sliver.
    assert place_load_studs([(70.0, 5.0)], [(72.0, 6.0)], [64.0, 80.0], t) == [65.5]
    # Nothing inside the reach: no stud, so the check stays UNKNOWN.
    assert place_load_studs([(72.0, 1.0)], [(72.0, 6.0)], [64.0, 80.0], t) == []


@pytest.mark.catlin
def test_a_beam_landing_takes_its_studs_and_is_graded(catlin_ctx):
    # BM-M-HALL lands 3" on W-M-C5's end, along the wall: its king was past the lap.
    wall = next(w for w in catlin_ctx.model.walls if w.tag == "W-M-C5")
    (stud,) = [m for m in wall.members if m.child_key.startswith("stud-load-")]
    assert stud.p0[1] / 0.0254 == pytest.approx(312.25, abs=0.1)
    from typehaus.checks.structural.point_load_on_plate import _beam_loads, _Plate

    plates = {w.tag: p for w in catlin_ctx.model.walls if (p := _Plate(w)).ok}
    graded = {(load[0], tag) for load in _beam_loads(catlin_ctx, plates) for tag in load[2]}
    assert {("BM-M-HALL", "W-M-C3"), ("BM-M-HALL", "W-M-C5")} <= graded


def test_a_beam_end_on_a_stud_wall_takes_a_derived_pack():
    """A 3 1/2" LVL at y=7' on W-4 and W-2 takes three studs centred on it at each end."""
    nodes = [Node(uid=f"NB{i:08d}", tag=f"N-B{i}", position=pt(ft(x), ft(7)))
             for i, x in ((1, 0), (2, 20))]
    beam = Beam(uid="BM00000001", tag="BM-1", start_node="N-B1", end_node="N-B2",
                size="3.5x11.875 LVL", bearing_refs=("W-4", "W-2"),
                top_elevation=ft(9) + inch(11.875))
    model = resolved(box_plan(*nodes, beam))
    for tag in ("W-2", "W-4"):
        pack = sorted(round(m.p0[1] / 0.0254, 2) for m in model.wall(tag).members
                      if m.child_key.startswith("stud-load-"))
        assert pack == [82.5, 84.0, 85.5], tag

