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


def _branch(house, tag):
    from typehaus.cli.route_propose import _propose
    from typehaus.routing.cost import RouteCost

    made, problems, notices, _refused = _propose(
        house, [tag], mode="fixture", slope=None, margin_ft=8.0, band=None, avoid=frozenset(),
        via=[], explain=False, cost=RouteCost())
    assert made, problems
    return made, notices


def test_a_branch_ties_part_way_along_at_the_drains_own_invert(house) -> None:
    made, notices = _branch(house, "FX-LAV")
    x, y, z = (c / M_PER_IN for c in made[0][0].points[-1])
    assert (x, y) == pytest.approx((120, 40))  # abreast of it; the collector's ends are 20 and 150
    assert z == pytest.approx(-11 - 3 * 20 / 130, abs=0.07)
    assert any("ties in part way along the drain" in n and "cheaper" in n for n in notices)


def test_the_vertex_answer_stays_where_it_is_no_dearer(house) -> None:
    from typehaus.cli.route_tie_choice import cheaper_tie, price

    dear, cheap = _branch(house, "FX-LAV")[0], _branch(house, "FX-SH")[0]
    kept = cheaper_tie(lambda _t, given: ((dear if given else dear), [], [], []), house, ["FX-LAV"])
    assert kept[0] == dear and not kept[2]  # equal: the vertex tie, no notice
    low, high = sorted((dear, cheap), key=price)
    assert cheaper_tie(lambda _t, given: ((high if given else low), [], [], []),
                       house, ["FX-LAV"])[0] == low
