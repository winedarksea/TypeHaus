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
from _box_plan import box_plan, resolved

from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG as CONFIG
from typehaus.joints.derive import derived_joints
from typehaus.joints.derive import COVERED_ROLES
from typehaus.model.enums import StructuralRole
from typehaus.resolve.model import ResolvedConstructionReturn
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
    # The house's ridge bears since 2026-11-10; these two are the hung seat's.
    "sloped_joist_hanger":
        "test_hardware_takeoff.py::test_the_hung_swap_back_hangs_every_rafter_off_the_ridge_beam",
    # Catlin's gables carry their deck edge, so its ties are ``gable_plate_tie``.
    "gable_end_tie":
        "test_dormant_features.py::test_a_gable_tie_stands_on_the_plate_it_ties",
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


def _plates(*plates, **walls):
    """The box with a 10' sill plate under each ``(wall tag, width in inches)``."""
    model = resolved(box_plan(**walls))
    model.construction_returns = [ResolvedConstructionReturn(
        uid=f"CR-{wall}", tag=f"CR-{wall}", kind="bearing_plate", applies_to="framed_on_concrete", storey="main",
        takeoff_category=CONFIG.sill_plate_takeoff_category, material_ref="pt-syp",
        element_tags=("SL-1", wall), z0_m=0.0, z1_m=0.0381, thickness_m=width * 0.0254,
        length_m=3.048, lap_m=0.0,
        outline=[(0.0, y), (3.048, y), (3.048, y + width * 0.0254), (0.0, y + width * 0.0254)])
        for y, (wall, width) in enumerate(plates)]
    return model


def _sill_parts(model) -> dict:
    """``{role: count}`` of the sill parts, the located joints agreeing with the order."""
    roles = ("mudsill_anchor", "sill_anchor_bolt", "slab_plate_pin")
    joints = Counter(j.role for j in derived_joints(model, CONFIG) if j.role in roles)
    assert joints == {r: n for r, n in _derived_row_counts(model).items() if r in roles}
    return dict(joints)


def test_a_bearing_plate_on_the_slab_is_cast_in_and_a_partition_is_pinned() -> None:
    model = _plates(("W-1", 5.5), ("W-2", 5.5),
                    each={"W-1": {"structural_role": StructuralRole.BEARING}})
    # 10' plates: MASA at 4' o.c. against pins at 24" o.c.
    assert _sill_parts(model) == {"mudsill_anchor": 4, "slab_plate_pin": 6}


def test_a_sill_wider_than_2x6_takes_bolts_not_masa() -> None:
    bearing = {"structural_role": StructuralRole.BEARING}
    model = _plates(("W-1", 5.5), ("W-3", 7.25), each={"W-1": bearing, "W-3": bearing})
    parts = _sill_parts(model)
    assert set(parts) == {"mudsill_anchor", "sill_anchor_bolt"}, parts

