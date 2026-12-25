"""``structural.hanger_seat_fit``'s bound, on the catalog rows it was written for (C3-E11)."""

from __future__ import annotations

import math

import pytest

from typehaus.checks.structural.hanger_seat_fit import seat_fits
from typehaus.resolve.connector_geometry.hangers import hanger_dimensions


@pytest.mark.parametrize("part,width_in,fits", [
    ("HU28-2Z", 1.5, False),    # catlin's BM-BW-SCSILL before 2026-10-31: 1 5/8" of slop
    ("LUS28Z", 1.5, True),      # its fix
    ("HU28-2Z", 3.0, True),     # these three sit exactly on +1/8"
    ("LUS26-2Z", 3.0, True),
    ("LUS210-3Z", 4.5, True),
    ("LUS28Z", 3.0, False),     # a double member in a single seat
])
def test_the_seat_width_bound(part, width_in, fits) -> None:
    row = hanger_dimensions(part, member_width_in=width_in, member_depth_in=7.25)
    assert seat_fits(row.clear_width_in - width_in) is fits


@pytest.mark.parametrize(("profile", "slope_deg", "carrier_in", "part"), [
    ("2x12", -49.0, 3.5, "LRU212Z"),   # a rafter falling from its ridge, at 14:12
    ("2x6", 45.0, 3.0, "LRU26Z"),      # and one rising from a 2-ply header
    ("2x12", -50.0, 3.5, "LSSR"),
    ("2x12", 46.0, 3.5, "LSSR"),
    ("2x6", -15.0, 1.5, "LSSR"),       # a 3" nail runs through a single 2x ledger
    ("11.875 TJI 230", 30.0, 3.5, "LSSR2.37Z"),
])
def test_a_sloped_end_takes_the_row_made_for_its_member(
        profile, slope_deg, carrier_in, part) -> None:
    """C-C-2026 p. 126: LRUZ, W 1-9/16", down 0 to 49 degrees or up 0 to 45, carrier 3" min."""
    from typehaus.joints.authored import hanger_part
    from typehaus.joints.hung import HungConnection

    picked = hanger_part(HungConnection(
        member_key="R:x", member_profile=profile, carrier_tag="BM-1", sloped=True,
        member_category="rafter", slope_radians=math.radians(slope_deg),
        carrier_width_m=carrier_in * 0.0254), {})[2]
    assert picked == part
    if part.startswith("LRU"):
        assert seat_fits(hanger_dimensions(part).clear_width_in - 1.5)
