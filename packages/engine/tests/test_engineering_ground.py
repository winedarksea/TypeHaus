"""Which ground a member stands in, and which the wind is measured from (``engineering/ground``)."""

from __future__ import annotations

import pytest
from _cast_deck_plan import column, context

from typehaus.engineering.ground import column_ground_ft


def test_a_low_station_off_the_edge_is_not_hidden_by_a_nearer_high_one() -> None:
    """Pad PD-LONE is x 59'..61': a station inside it at -0.1', one 6" off its edge at -3'."""
    lone = column("LONE", 60.0, 30.0)
    ctx = context(*lone, spots=((60.0, 30.0, -0.1), (61.5, 30.0, -3.0)))
    assert column_ground_ft(ctx, "PT-LONE")[0] == pytest.approx(-3.0)
    apart = context(*lone, spots=((60.0, 30.0, -0.1), (66.0, 30.0, -3.0)))
    assert column_ground_ft(apart, "PT-LONE")[0] == pytest.approx(-0.1)
