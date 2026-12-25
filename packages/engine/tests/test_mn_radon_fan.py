"""MN 1303.2402 subp. 6 (the fan's circuit) and 5.D (its 24" x 3 ft space) on catlin."""

from __future__ import annotations

import pytest

from typehaus.checks.code.mn_residential.radon import (
    _separation_findings,
    nearest_opening_to_exhaust,
    radon_control_system,
)
from typehaus.checks.code.mn_residential.radon_fan import (
    fan_power_finding,
    fan_space_findings,
)
from typehaus.findings import Result
from typehaus.quantities import inch, pt
from typehaus.resolve.vent_termination import exterior_riser_point


def _radon(ctx, **update):
    return ctx.plan.by_tag("VR-M-RADON").model_copy(update=update)


def _beside_the_vent(ctx, x_in: float):
    """The radon leg on the north gable at ``x_in``, 12" over the roof, near W5 and the vent."""
    return _radon(ctx, wall_ref="W-A-N2", exit_elevation=inch(284), exit_offset=pt(
        inch(x_in - 11.4), inch(25.6)), roof_termination_elevation=None)


def test_a_box_that_is_merely_near_is_not_a_fan_circuit(catlin_ctx) -> None:
    unnamed = _radon(catlin_ctx, fan_power_ref=None)
    found = fan_power_finding(catlin_ctx, unnamed, exterior_riser_point(unnamed))
    assert found.result is Result.UNKNOWN and "ED-M-IBT" in found.message
    # No circuit, then a PV source feed: neither powers a fan.
    for ref in ("ED-A-PV-SPD", "ED-A-PV-JB"):
        riser = _radon(catlin_ctx, fan_power_ref=ref)
        found = fan_power_finding(catlin_ctx, riser, exterior_riser_point(riser))
        assert found.result is Result.FAIL, (ref, found.message)


def test_a_pipe_inside_the_fan_circle_fails_5d(catlin_ctx) -> None:
    """At 8" c-c the radon leg's 24" circle takes in the vent leg beside it."""
    tight = _beside_the_vent(catlin_ctx, 109)
    found = [f for f in fan_space_findings(catlin_ctx, tight) if f.result is Result.FAIL]
    assert found and "VR-M-STACK-4in-vent" in found[0].message  # the vent's 4" head


@pytest.mark.catlin
def test_catlin_passes_both_fan_subparts(catlin_ctx) -> None:
    found = radon_control_system(catlin_ctx)
    assert {f.result for f in found} == {Result.PASS}, [f.message for f in found]
    messages = " ".join(f.message for f in found)
    assert "ED-A-RADON-RC powers VR-M-RADON's future fan on CKT-RC-ATTIC" in messages
    assert "GFCI-protected" in messages
    assert "clear cylinder from 17'-9.0\"" in messages


def test_the_ten_feet_is_a_straight_tape_with_no_height_allowance(catlin_ctx) -> None:
    """Over WIN-A-N1's head by more than 2 ft (IRC AF103's allowance, not Minnesota's)."""
    [found] = _separation_findings(catlin_ctx, _beside_the_vent(catlin_ctx, 115.5))
    assert found.result is Result.FAIL and "WIN-A-N1" in found.message
    # As drawn: a rough-opening edge, and the duct holes nearer than it are not counted.
    tag, distance = nearest_opening_to_exhaust(catlin_ctx.model, _radon(catlin_ctx))
    assert tag == "WIN-A-N1"
    # 130.25" - 7.5" along; 444.7" - 438.75" off the siding; the top is level with the window.
    assert distance == pytest.approx(inch((122.75**2 + 5.95**2) ** 0.5).meters, abs=1e-4)
