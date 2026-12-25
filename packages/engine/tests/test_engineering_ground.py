"""Which ground a member stands in, and which the wind is measured from (``engineering/ground``)."""

from __future__ import annotations

import pytest
from _cast_deck_plan import cast_deck, column, context

from typehaus.engineering.ground import column_ground_ft
from typehaus.wind import ADJACENT_GROUND_FT


def test_a_low_station_off_the_edge_is_not_hidden_by_a_nearer_high_one() -> None:
    """Pad PD-LONE is x 59'..61': a station inside it at -0.1', one 6" off its edge at -3'."""
    lone = column("LONE", 60.0, 30.0)
    ctx = context(*lone, spots=((60.0, 30.0, -0.1), (61.5, 30.0, -3.0)))
    assert column_ground_ft(ctx, "PT-LONE")[0] == pytest.approx(-3.0)
    apart = context(*lone, spots=((60.0, 30.0, -0.1), (66.0, 30.0, -3.0)))
    assert column_ground_ft(apart, "PT-LONE")[0] == pytest.approx(-0.1)


def test_the_wind_reads_the_building_reach_and_the_embedment_the_frost_one() -> None:
    """The deck ends at x 50'. A -8' station 20' east lowers its wind height, not its piers;
    one past 30' lowers neither. The guard's top is 7' + 1 1/2" + 42" = 10.625'."""
    from typehaus.engineering.deck_tie_basis import deck_wind

    for x, ground in ((70.0, -8.0), (51.0 + ADJACENT_GROUND_FT, -0.1)):
        ctx = context(*cast_deck(), spots=((45.0, 4.0, -0.1), (x, 4.0, -8.0)))
        wind = deck_wind(ctx, ctx.plan.by_tag("FS-DECK"))
        assert wind.ground_ft == pytest.approx(ground)
        assert wind.height_ft == pytest.approx(10.625 - ground)
        assert column_ground_ft(ctx, "PT-SE")[0] == pytest.approx(-0.1)
