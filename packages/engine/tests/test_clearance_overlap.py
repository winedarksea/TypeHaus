"""advisory.clearance_overlap: a type's use zone turns with the object."""

from __future__ import annotations

import pytest
from _box_plan import resolved
from _helpers import recommendations
from _nec_box import room, two_room_plan

from typehaus.checks import run_from_model
from typehaus.checks.registry import Tier
from typehaus.model import Fixture, FixtureType, deg, ft, inch, pt


@pytest.mark.parametrize(("turned", "stands_in_front"), [(0, False), (180, True)])
def test_the_use_zone_turns_with_the_fixture(turned, stands_in_front) -> None:
    basin = FixtureType(tag="FX-BASIN", name="Basin", footprint=(inch(24), inch(20)),
                        height=inch(34), clearance=(inch(24), inch(0), inch(0), inch(0)))
    other = FixtureType(tag="FX-OTHER", name="Other", footprint=(inch(12), inch(12)),
                        height=inch(20))
    model = resolved(two_room_plan(
        room("RM-W", 5, 7), room("RM-E", 15, 7),
        Fixture(uid="FX00000001", tag="BASIN", type_ref="FX-BASIN", position=pt(ft(5), ft(7)),
                rotation=deg(turned)),
        Fixture(uid="FX00000002", tag="OTHER", type_ref="FX-OTHER", position=pt(ft(5), ft(9))),
        fixture_types=(basin, other)))
    report = run_from_model(model, [], tier=Tier.ADVISORY, only="advisory.clearance_overlap")
    assert [f.element_tags for f in report.findings] == (
        [("BASIN", "OTHER")] if stands_in_front else [])
    assert recommendations(report.findings) == report.findings
