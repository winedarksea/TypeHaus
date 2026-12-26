"""``--fixture`` ties in on its floor, and anywhere along the drain that passes there."""

from __future__ import annotations

from dataclasses import replace

import pytest
from _sketched_house import sketched_house

from typehaus.cli.route_support import _target_endpoints
from typehaus.quantities import M_PER_IN


@pytest.fixture(scope="module")
def house():
    model = sketched_house("drain")
    return replace(model, pipe_runs=[replace(r, serves=()) for r in model.pipe_runs])


def test_a_wall_lavatory_reaches_a_collector_in_the_floor(house) -> None:
    """Its port is 20 in up and the collector 11 in down: out of the port's band, in the floor's."""
    problems: list[str] = []
    ends = _target_endpoints(house, "FX-LAV", "fixture", problems)
    assert ends is not None, problems
    assert ends.origin[2] == pytest.approx(20 * M_PER_IN)
    assert ends.root == pytest.approx((120 * M_PER_IN, 20 * M_PER_IN, -11 * M_PER_IN))
