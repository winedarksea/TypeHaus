"""A re-route held against the line it has, on a made-up house of bare runs: the drawn lane
is always among the answers, a terminal can leave the run it joins, a duct keeps its takeoffs
and stays out of a room's air."""

from __future__ import annotations

import pytest
from test_routing_waypoints import FT, _go, _one, _run, project_module  # noqa: F401

from typehaus.model import (
    DuctRun,
    DuctSystem,
    Library,
    PipeRun,
    PipeSystem,
    PlanModel,
    Storey,
    ft,
    inch,
)
from typehaus.resolve import resolve


@pytest.fixture(scope="module")
def build(project_module):  # noqa: F811
    def made(*runs):
        plan = PlanModel(project=project_module, library=Library(), storeys=(
            Storey(tag="main", elevation=ft(10), default_ceiling_height=ft(9)),))
        return resolve(plan.with_elements("main", tuple(runs)))[0]

    return made


def _duct(tag, path, z, **more):
    return _run(DuctRun, tag, path, z, system=DuctSystem.SUPPLY, diameter=inch(6), **more)


def _pipe(tag, path, z, system, size=2):
    return _run(PipeRun, tag, path, z, system=system, diameter=inch(size), material="pvc")


def _feet(proposal):
    return [tuple(round(v / FT, 2) for v in p) for p in proposal.points]


def test_the_drawn_lane_is_offered_where_nothing_beats_it(build) -> None:
    """The lane at x 7, y 3 is on no wall, bay or obstacle, so only the drawn line knows it."""
    line = [(0, 0), (7, 0), (7, 3), (20, 3)]
    house = build(_duct("DU-R", line, (-1, -1, -1, -1)))
    made = _one(_go(house, "DU-R"))
    assert made.cost <= 24 + 23 * 12 + 24 + 1e-6
    drawn = build(_duct("DU-R", [(0, 0), (20, 0)], (-1, -1)))
    same = _one(_go(drawn, "DU-R"))
    assert any(n.startswith("the drawn route is already the best") for n in same.notes)


def test_a_vent_leaves_the_drain_it_stands_on_and_not_a_pipe_it_touches(build) -> None:
    stack = _pipe("PR-STACK", [(20, 20), (20, 30), (20, 40)], (3, 3, 3), PipeSystem.VENT)
    vent = _pipe("PR-VENT", [(0, 30), (0, 30), (20, 30)], (-1, 3, 3), PipeSystem.VENT)

    def across(system):
        return _pipe("PR-FOOT", [(-6, 30), (6, 30)], (-1, -1), system)

    assert _go(build(stack, vent, across(PipeSystem.DRAIN)), "PR-VENT")[0]
    made, problems, _n, _r = _go(build(stack, vent, across(PipeSystem.GAS)), "PR-VENT")
    assert any("a terminal stands inside PR-FOOT" in p for p in problems)
