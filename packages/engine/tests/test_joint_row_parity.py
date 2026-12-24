"""The test the ``typehaus.joints`` refactor exists to make possible.

Before the locators were promoted out of ``takeoff/``, the count in the order and the count
on the drawing came from two derivations that merely happened to agree. Now there is one:
the row builders group the joints, so a joint that moves moves the row, and a joint that
disappears takes its row with it.

**Every derived joint is billed, and every derived part is located.** Two populations are
deliberately outside that equality, and each is named here with its reason rather than
excluded by a loose filter:

* a row whose scope is ``"modeled connector"`` is an *authored* ``Connector`` — the plan
  made the joint by hand, ``resolve/accessories.py`` already draws it, and
  ``typehaus.joints`` stands down at exactly those joints so it is never bought twice;
* the resolver-emitted hanger members are real framed members with real geometry, billed
  from what the resolver already built rather than located again.
"""

from __future__ import annotations

from collections import Counter

import pytest

from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG as CONFIG
from typehaus.joints import derived_joints
from typehaus.joints.derive import COVERED_ROLES
from typehaus.takeoff.hardware import hardware_takeoff

#: An authored ``Connector``'s row. See the module docstring.
_AUTHORED_SCOPE = "modeled connector"
#: Hangers the resolver emitted as members in their own right.
_RESOLVER_EMITTED = "resolver-emitted"


def _derived_row_counts(model) -> Counter:
    counts: Counter = Counter()
    for row in hardware_takeoff(model, CONFIG):
        role = row.get("role")
        if not role or row["scope"] == _AUTHORED_SCOPE:
            continue
        if str(row.get("basis", "")).startswith(_RESOLVER_EMITTED):
            continue
        counts[role] += row["count"]
    return counts


@pytest.mark.parametrize("role", sorted(COVERED_ROLES))
def test_every_derived_joint_is_billed_exactly_once(catlin_model_ro, role: str) -> None:
    joints = Counter(joint.role for joint in derived_joints(catlin_model_ro, CONFIG))
    assert joints[role] == _derived_row_counts(catlin_model_ro)[role], (
        f"{role}: {joints[role]} located joints but "
        f"{_derived_row_counts(catlin_model_ro)[role]} on the order — the locator and the "
        f"row builder have stopped agreeing, which is the drift typehaus.joints prevents")


#: Roles catlin stopped locating when the garage's interior landing went (2026-10-13), each
#: with the test that still locates one and checks its row. Not a waiver: a witness.
_WITNESSED_ELSEWHERE = {
    "stair_stringer_connector":
        "test_hung_detection.py::test_a_deck_joist_carries_a_stringer_head_and_nothing_else",
    # The house's ridge bears since 2026-11-10; these two are the hung seat's.
    "sloped_joist_hanger":
        "test_hardware_takeoff.py::test_the_hung_swap_back_hangs_every_rafter_off_the_ridge_beam",
    "ridge_tie_strap":
        "test_hardware_takeoff.py::test_the_hung_swap_back_hangs_every_rafter_off_the_ridge_beam",
}


def test_the_covered_roles_are_the_ones_actually_located(catlin_model_ro) -> None:
    """``COVERED_ROLES`` is a claim, and an unbacked one would make the test above vacuous.

    A role in the set with no joints in this house would pass ``0 == 0`` forever while the
    derivation quietly broke.
    """
    joints = Counter(joint.role for joint in derived_joints(catlin_model_ro, CONFIG))
    assert set(joints) <= COVERED_ROLES, (
        f"derived_joints returned roles COVERED_ROLES does not claim: "
        f"{sorted(set(joints) - COVERED_ROLES)}")
    assert set(joints) | set(_WITNESSED_ELSEWHERE) == COVERED_ROLES, (
        f"COVERED_ROLES claims roles this house locates none of, so the parity test above "
        f"is vacuous for them: {sorted(COVERED_ROLES - set(joints) - set(_WITNESSED_ELSEWHERE))}")
    assert not set(joints) & set(_WITNESSED_ELSEWHERE), \
        "a role catlin locates again belongs back in the catlin parity, not the witness list"


def test_the_joint_counts_are_the_ones_the_house_is_known_to_have(catlin_model_ro) -> None:
    """A regression pin on the joint families drawn in 3D.

    Not a golden of the whole derivation — a number here moving is not automatically wrong,
    a house changes — but the first of them were counted by hand when the markers were specified,
    and a silent move in one of them is what this would catch.
    """
    joints = Counter(joint.role for joint in derived_joints(catlin_model_ro, CONFIG))
    # ** 332 -> 334 ON 2026-09-14, AND IT IS THE CHASES, NOT THE PILLARS. ** The two centre
    # balcony pillars came down onto the cast column tops that day and pass through
    # ``FS-SG-PORCH`` on the way, through a framed 9" opening each (FO-SG-BF2 / FO-SG-BR2).
    # A tie is derived per seated member END, and cutting the joist line at x = 18'-0" makes
    # more ends: ``FO-SG-BR2`` sits over the back beam and splits that line in two, giving
    # BM-SG-BKW two ends where it had one (+2), and ``FO-SG-BF2`` moves the same line's south
    # end from one station to the next on BM-SG-FRW (+1/-1). Net +2, all on one joist line.
    #
    # The PILLARS themselves add nothing here, which is worth saying because it looks as
    # though they should: the four porch beams now stop at the pillar faces and hang there on
    # authored HU212-3 hangers (CN-SG-HGR-C*), and an authored connector stands the
    # derivation down rather than adding to it.
    # 334 -> 369 ON 2026-09-16: a joist that CROSSES its bearing and cantilevers past it is
    # tied there too (``joints/bearing._crossing``). The balcony's edge beams BLW/BLE (+16),
    # the porch back beams BKW/BKE (+15) and the breezeway house seat (+4) had none. Then
    # -8 the same day: BM-SG-BLC went flush, and its joists hang rather than bear.
    # 361 -> 131, also 2026-09-16: floor joists on WALL plates take no tie (owner) — the
    # I-joists and floor trusses on W-B/W-M/W-S (-230). Joists on deck beams still do.
    #
    # 131 -> 82 in 2026-09 (the 17'-0" court): the sunken garden derives NO tie any more
    # (-49). The balcony's joist-to-beam ties are authored stainless (CN-SG-TIE-W/E01..12,
    # naming FS-SG-BALCONY), which stands the derivation down, and the porch hangs ledger to
    # ledger on LUS210Z with no beam to bear on. What is left: 64 rafter-to-plate ties on
    # RF-HOUSE / RF-GARAGE, 10 along the ridge, and FS-BW-FLOOR's 4 + 4 on its two seats.
    # 82 -> 130 on 2026-11-01 (decision #112): FS-M-NE sets ``JoistSpec.seat_ties``, so its
    # 24 floor trusses take a tie at both wall seats (+48: 24 x=18' plates, 24 on W-B-E1/E2).
    # 130 -> 82 on 2026-11-02: ``JoistSpec.sill_tie`` ties only the concrete-wall ends, with
    # an A35Z each (Minn. R. 1309.0404), which is its own part and role: the 48 leave.
    # 82 -> 34 on 2026-11-10: the bearing ridge. RF-HOUSE's 38 eave ties became H8s (below)
    # and the 10 along the ridge went to plate screws, which are a run and not a joint.
    assert joints["hurricane_tie"] == 34
    # 76 -> 80 on 2026-12-21: the hoist's added rafter line, both slopes.
    assert joints["ijoist_roof_tie"] == 80
    # 137 -> 136 in 2026-09: the main-storey sill run over the sunken garden (y = -11 3/4")
    # spans axis to axis of the court's side walls, 20'-0" -> 18'-0" with the 17'-0" court.
    # At a 4' pitch, fencepost: floor(20/4)+1 = 6 became floor(18/4)+1 = 5.
    # 136 -> 131 (9e0827b1): the overhead door's grade beam retired, and the five MASA on its
    # phantom 16 LF of sill (x = 10'..26' on 4' centres) went with it.
    # 131 -> 91 on 2026-10-09: the brick veneer's grade beam W-SG-BRKBM carries no framed
    # wall and lost its phantom 18 LF run (-5); the curbs now pair with W-B-S2-FR/S3-FR;
    # and fifteen non-bearing slab partitions are pinned, not anchored (slab_plate_pin).
    # Split door-interrupted plates independently; short pieces each need two anchors.
    # 95 -> 67 + 28: the garage's 2x8 sill is wider than ESR-2555's 2x4/2x6 MASAZ, so its
    # 28 anchors are cast-in 1/2" bolts (sill_anchor_bolt). +2: D-B-GYM is a passage and
    # splits W-B-CS3's PT sill.
    # 69 -> 77 on 2026-11-02: an anchor at each Minn. R. 1309.0404 wall-top block station
    # with none within 8" (two each on W-B-S1 and W-B-S4, four on the north wall line).
    # 77 -> 82 and 28 -> 29 on 2026-12-23: anchors are laid along the board, not the wall axis,
    # and no gap passes the stated 4'-0"; three pieces too short for two take one.
    # 82 -> 79 on 2026-12-24: those three pieces are one board with the plate in line.
    assert joints["mudsill_anchor"] == 79
    assert joints["sill_anchor_bolt"] == 29
    # Door-cut slab plates shorten one pinned run. 49 -> 43 (decision #112): the six pins under
    # the pantry partitions on SL-M-DECK's cap went with it. The eight x=18' mudsill anchors
    # moved from the pour tops to the reframed walls' slab plates, count unchanged.
    # 43 -> 52 (2026-11-25, basement replan): the bath band's W-B-BT-N/-N2/-W, the alcove's
    # W-B-CL-E and the re-laid sauna/hall partitions put more non-bearing slab plate on SL-B-FLOOR.
    # 52 -> 40 (2026-12-21): W-B-CW and W-B-CW3 are gone (-6), then W-B-CW2 (-6).
    assert joints["slab_plate_pin"] == 40
    # The rafters bear on the ridge plate since 2026-11-10. ST-G-SERVICE's two stringer heads were two more until
    # 2026-09-24, then hung on BM-BW-LAND-HDR on LSCZ, their own role, until 2026-10-13: they
    # seat on the stem now, on authored standoffs, and hang on nothing.
    assert joints["sloped_joist_hanger"] == 0
    assert joints["stair_stringer_connector"] == 0
    assert joints["ridge_tie_strap"] == 0
    assert joints["ridge_plate_strap"] == 20  # the hoist's added line, 2026-12-21
    # 40 -> 6 on 2026-10-09: derived STHDs only at exterior foundation corners. The house's
    # NE corner stands down for its authored braced-panel STHDs. 6 -> 3 on 2026-11-20: the
    # garage's three corners have no plumb Figure 1 entry, so the house rule places none.
    assert joints["embedded_strap_holdown"] == 3
    # The leg that had nothing until 2026-09-14: six attic gable-end walls, 22 ties, plus one
    # LTP4 (was HGA10) under each of the garage's two gable-end trusses (2026-09-16). Worth
    # pinning hard, because the rule that finds them is four predicates and dropping any one
    # of them silently changes the set (the interior partitions run the same way and rise to
    # the same height; the breezeway canopy shares the garage's storey).
    assert joints["gable_end_tie"] == 22
    assert joints["gable_truss_anchor"] == 2
