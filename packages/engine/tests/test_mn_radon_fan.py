"""MN 1303.2402 subp. 6 (the fan's circuit) and 5.D (its 24" x 3 ft space): passes on a box
house, refusals on catlin."""

from __future__ import annotations

import pytest
from _box_plan import box_library, box_plan
from _helpers import check_context

from typehaus.checks.code.residential.radon import (
    _separation_findings,
    nearest_opening_to_exhaust,
)
from typehaus.checks.code.residential.radon_fan import (
    fan_power_finding,
    fan_space_findings,
)
from typehaus.findings import Result
from typehaus.model import Circuit, ElectricalDevice, VentRun
from typehaus.model.enums import DeviceKind, PipeSystem
from typehaus.quantities import ft, inch, pt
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


def test_the_ten_feet_is_a_straight_tape_with_no_height_allowance(catlin_ctx) -> None:
    """Over WIN-A-N1's head by more than 2 ft (IRC AF103's allowance, not Minnesota's)."""
    [found] = _separation_findings(catlin_ctx, _beside_the_vent(catlin_ctx, 115.5))
    assert found.result is Result.FAIL and "WIN-A-N1" in found.message
    # As drawn: a rough-opening edge, and the duct holes nearer than it are not counted.
    tag, distance = nearest_opening_to_exhaust(catlin_ctx.model, _radon(catlin_ctx))
    assert tag == "WIN-S-BATH-W"  # WIN-A-N1 until it moved 4'-0" east (2026-12-27)
    # 444.7" - 383" along; 295" - 186" up from its head; 7.5" - 6.5" off the wall's inner face.
    assert distance == pytest.approx(inch((61.7**2 + 109**2 + 1.0**2) ** 0.5).meters, abs=1e-3)


def _box_riser():
    """A radon riser out of the box's north wall, its fan box outside on a GFCI branch."""
    riser = VentRun(uid="VR00000001", tag="VR-1", systems=(PipeSystem.RADON,), diameter=inch(3),
                    chase_position=pt(ft(10), ft(13)), start_elevation=ft(0),
                    exit_elevation=ft(8), exit_offset=pt(ft(0), ft(2)),
                    roof_termination_elevation=ft(14), wall_ref="W-3", fan_power_ref="ED-FAN")
    panel = ElectricalDevice(uid="EDPNL00001", tag="ED-PNL", kind=DeviceKind.PANEL,
                             position=pt(ft(1), ft(1)))
    fan = ElectricalDevice(uid="EDFAN00001", tag="ED-FAN", kind=DeviceKind.JUNCTION_BOX,
                           position=pt(ft(11), ft(16)), circuit="CKT-FAN")
    circuit = Circuit(uid="CKT0000001", tag="CKT-FAN", panel_ref="ED-PNL", breaker_amps=20,
                      gfci=True)
    plan = box_plan(panel, fan, riser, library=box_library(circuits=(circuit,)))
    return check_context(plan), riser


def test_a_named_box_on_a_gfci_branch_outdoors_passes_subpart_6() -> None:
    ctx, riser = _box_riser()
    found = fan_power_finding(ctx, riser, exterior_riser_point(riser))
    assert found.result is Result.PASS and "CKT-FAN" in found.message, found.message


def test_a_clear_three_feet_on_the_leg_passes_subpart_5d() -> None:
    ctx, riser = _box_riser()
    [found] = fan_space_findings(ctx, riser)
    assert found.result is Result.PASS and "8'-0.0\" to 11'-0.0\"" in found.message

