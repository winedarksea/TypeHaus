"""``structural.point_load_on_plate`` - IRC R602.3.2 / R602.3.3.

Catlin's numbers are the hand-worked ones in ``houses/catlin/notes/point_load_on_plate.md``.
"""

from __future__ import annotations

import pytest

from typehaus.checks.structural.point_load_on_plate import CID, grade, point_load_on_plate
from typehaus.findings import Result
from typehaus.resolve.framing.load_studs import place_load_studs


def test_the_grading_rule_by_gap_and_plate_count():
    assert grade(1.0, 1, True)[0] == "pass"
    assert grade(5.0, 2, True)[0] == "pass"
    assert grade(5.1, 2, True)[0] == "unknown"
    assert grade(2.4, 1, True)[0] == "fail"  # a joist on a single plate
    assert grade(2.4, 1, False)[0] == "unknown"  # a header pack there has no code row


def test_catlin_hand_numbers(catlin_ctx):
    found = [f for f in point_load_on_plate(catlin_ctx) if f.check_id == CID]
    assert not [f for f in found if f.result in (Result.FAIL, Result.UNKNOWN)]
    # Section 4: the three jack packs past a stud's reach each take a derived stud.
    studs = {w.tag: sorted(round(m.p0[1] / 0.0254, 2) for m in w.members
                           if m.child_key.startswith("stud-load-"))
             for w in catlin_ctx.model.walls if w.tag in ("W-M-C1", "W-S-C1")}
    assert studs["W-M-C1"] == [pytest.approx(152.13, abs=0.1)]  # under D-S-SUITE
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


def test_a_beam_landing_takes_its_studs_and_is_graded(catlin_ctx):
    # BM-M-HALL lands 3" on W-M-C5's end, along the wall: its king was past the lap.
    wall = next(w for w in catlin_ctx.model.walls if w.tag == "W-M-C5")
    (stud,) = [m for m in wall.members if m.child_key.startswith("stud-load-")]
    assert stud.p0[1] / 0.0254 == pytest.approx(312.25, abs=0.1)
    from typehaus.checks.structural.point_load_on_plate import _beam_loads, _Plate

    plates = {w.tag: p for w in catlin_ctx.model.walls if (p := _Plate(w)).ok}
    graded = {(load[0], tag) for load in _beam_loads(catlin_ctx, plates) for tag in load[2]}
    assert {("BM-M-HALL", "W-M-C3"), ("BM-M-HALL", "W-M-C5")} <= graded
