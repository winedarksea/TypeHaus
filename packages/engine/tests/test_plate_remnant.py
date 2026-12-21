"""``advisory.plate_remnant`` - house practice: 3/4" of top plate left beside a riser."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from typehaus.checks.advisory.plate_remnant import MIN_REMNANT_IN, remnants

_IN = 0.0254


def _left(profile, cut_in, off_in=0.0):
    plate = SimpleNamespace(profile=profile, p0=(0.0, 0.0), p1=(3.0, 0.0))
    return remnants(plate, SimpleNamespace(diameter_in=cut_in, station=(1.0, off_in * _IN),
                                           spans_width=False))


def test_what_a_riser_leaves_either_side():
    assert max(_left("2x4", 3.25)) == pytest.approx(0.125) and MIN_REMNANT_IN > 0.125
    assert max(_left("2x6", 3.25)) == pytest.approx(1.125)
    assert max(_left("2x6", 4.0)) == pytest.approx(MIN_REMNANT_IN)
    # One good side is a plate: an off-centre 1.9" vent in a 2x4.
    assert sorted(_left("2x4", 1.9, 0.5)) == pytest.approx([0.3, 1.3])
    assert _left("2x4", 4.0) is None  # interrupted: mep.run_through_plate
