"""The trade adapters: radius, occupancy note, legalising a raceway, what falls."""

from __future__ import annotations

import pytest

from typehaus.routing.corridors import Corridor
from typehaus.routing.trades import conduit as conduit_trade
from typehaus.routing.trades import duct as duct_trade
from typehaus.routing.trades import pipe as pipe_trade

# --- duct ------------------------------------------------------------------------------

def test_the_radius_is_half_the_LARGER_plan_dimension() -> None:
    """A rectangular duct turning a corner sweeps its own diagonal and this package has no
    fitting model to say otherwise, so the inflation is the conservative one."""
    assert duct_trade.radius_m(width_m=0.30, depth_m=0.10) == pytest.approx(0.15)
    assert duct_trade.radius_m(diameter_m=0.20) == pytest.approx(0.10)


def test_a_bay_with_section_left_is_silent_and_a_full_one_discloses() -> None:
    corridor = Corridor(tag="FS-X:bay@1", kind="bay", axis="x", station=1.0,
                        z0_m=0.0, z1_m=0.3, clear_width_m=0.3, lo_m=0.0, hi_m=5.0)
    assert duct_trade.bay_occupancy_note(corridor, 0.05) is None
    note = duct_trade.bay_occupancy_note(corridor, 0.2)
    assert note is not None and "one centreline per channel" in note


# --- conduit ---------------------------------------------------------------------------

def test_a_flat_route_is_one_leg_and_discloses_nothing() -> None:
    legs = conduit_trade.legalize([(0.0, 0.0, 1.0), (1.0, 0.0, 1.0), (1.0, 2.0, 1.0)])
    assert len(legs) == 1
    assert legs[0].rise_to_m is None
    assert conduit_trade.disclosure(legs) is None


def test_two_changes_of_elevation_become_three_runs_and_say_so() -> None:
    """A ``ConduitRun`` rises only at its LAST vertex, so emitting the 3-D polyline anyway
    produces geometry nobody authored and no check catches — every individual run
    resolves fine."""
    legs = conduit_trade.legalize([(0.0, 0.0, 1.0), (1.0, 0.0, 1.0), (1.0, 0.0, 2.0),
                                   (2.0, 0.0, 2.0), (2.0, 0.0, 3.0), (3.0, 0.0, 3.0)])
    assert len(legs) == 3
    assert [leg.rise_to_m for leg in legs] == [2.0, 3.0, None]
    disclosed = conduit_trade.disclosure(legs)
    assert disclosed is not None and "3 runs" in disclosed


# --- pipe ------------------------------------------------------------------------------

def test_only_drain_falls() -> None:
    assert pipe_trade.falls("drain") is True
    assert pipe_trade.falls("water_cold") is False
    assert pipe_trade.falls("vent") is False
