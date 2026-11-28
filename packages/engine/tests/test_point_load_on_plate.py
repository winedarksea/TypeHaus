"""``structural.point_load_on_plate`` - IRC R602.3.2 / R602.3.3.

Catlin's numbers are the hand-worked ones in ``houses/catlin/notes/point_load_on_plate.md``.
"""

from __future__ import annotations

from typehaus.checks.structural.point_load_on_plate import CID, grade, point_load_on_plate
from typehaus.findings import Result


def test_the_grading_rule_by_gap_and_plate_count():
    assert grade(1.0, 1, True)[0] == "pass"
    assert grade(5.0, 2, True)[0] == "pass"
    assert grade(5.1, 2, True)[0] == "unknown"
    assert grade(2.4, 1, True)[0] == "fail"  # a joist on a single plate
    assert grade(2.4, 1, False)[0] == "unknown"  # a header pack there has no code row


def test_catlin_hand_numbers(catlin_ctx):
    found = [f for f in point_load_on_plate(catlin_ctx) if f.check_id == CID]
    assert not [f for f in found if f.result is Result.FAIL]
    unknown = [(f.element_tags[0], f.message) for f in found if f.result is Result.UNKNOWN]
    # Note section 4: the three jack packs that land past a stud's reach.
    assert sorted(tag for tag, _ in unknown) == ["D-A-HALVES", "D-A-HALVES", "D-S-SUITE"]
    assert any("8.1\" from W-M-C1 stud-006" in m for _, m in unknown)
    assert any("9.7\" from W-S-C1 stud-003" in m for _, m in unknown)
    # Section 3: FO-A-STAIR's south pack passes, 4.5" at worst on its north corners.
    (summary,) = [f for f in found if f.result is Result.PASS]
    assert "worst" in summary.message
