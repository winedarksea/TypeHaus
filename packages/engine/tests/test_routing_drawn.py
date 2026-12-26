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


def _pipe(tag, path, z, system, size=2, **more):
    return _run(PipeRun, tag, path, z, system=system, diameter=inch(size), material="pvc", **more)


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


def test_an_oblique_offset_is_not_called_the_drawn_lane(build) -> None:
    square = build(_duct("DU-R", [(0, 0), (10, 0), (10, 0), (20, 0)], (-2, -2, -1.5, -1.5)))
    made = _one(_go(square, "DU-R"))
    points = made.points
    slanted = any(sum(abs(p - q) > 0.02 for p, q in zip(a, b, strict=True)) > 1
                  for a, b in zip(points, points[1:], strict=False))
    assert slanted and not any("this is its lane" in n for n in made.notes), made.notes


def test_a_vent_leaves_the_drain_it_stands_on_and_not_a_pipe_it_touches(build) -> None:
    stack = _pipe("PR-STACK", [(20, 20), (20, 30), (20, 40)], (3, 3, 3), PipeSystem.VENT)
    vent = _pipe("PR-VENT", [(0, 30), (0, 30), (20, 30)], (-1, 3, 3), PipeSystem.VENT)

    def across(system):
        return _pipe("PR-FOOT", [(-6, 30), (6, 30)], (-1, -1), system)

    assert _go(build(stack, vent, across(PipeSystem.DRAIN)), "PR-VENT")[0]
    made, problems, _n, _r = _go(build(stack, vent, across(PipeSystem.GAS)), "PR-VENT")
    assert any("a terminal stands inside PR-FOOT" in p for p in problems)


def test_a_trunk_still_passes_where_its_branch_joins(build) -> None:
    trunk = _duct("DU-T", [(0, 0), (0, 6), (20, 6), (20, 0)], (-1, -1, -1, -1))
    branch = _duct("DU-B", [(10, 6), (10, 12)], (-1, -1))
    assert (0.0, 6.0) not in {p[:2] for p in _feet(_one(_go(build(trunk), "DU-T")))}
    points = _feet(_one(_go(build(trunk, branch), "DU-T")))
    assert any(a[1] == b[1] == 6.0 and min(a[0], b[0]) <= 10 <= max(a[0], b[0])
               for a, b in zip(points, points[1:], strict=False)), points


def test_a_pipe_still_passes_where_its_branch_joins_or_names_it(build) -> None:
    main = _pipe("PR-MAIN", [(0, 0), (0, 6), (20, 6), (20, 0)], (-1, -1, -1, -1),
                 PipeSystem.VENT)
    stack = _pipe("PR-STACK", [(20, 0), (20, 0), (20, -9)], (-1, 3, 3), PipeSystem.VENT)
    branch = _pipe("PR-BRANCH", [(10, 12), (10, 6)], (-1, -1), PipeSystem.VENT)
    alone = _one(_go(build(main, stack), "PR-MAIN"))
    assert not any(p[1] == 6.0 for p in _feet(alone)) and not alone.after
    kept = _one(_go(build(main, stack, branch), "PR-MAIN"))
    assert any(a[1] == b[1] == 6.0 and min(a[0], b[0]) <= 10 <= max(a[0], b[0])
               for a, b in zip(_feet(kept), _feet(kept)[1:], strict=False)), _feet(kept)
    assert not kept.after
    # A gas line across the drawn lane at the join: laid without it, and said.
    gas = _pipe("PR-GAS", [(9, 5), (9, 6), (11, 6)], (-1, -1, -1), PipeSystem.GAS, 4)
    left = _one(_go(build(main, stack, branch, gas), "PR-MAIN"))
    assert "PR-BRANCH tee on PR-MAIN" in " ".join(left.after)


def test_a_drain_drops_below_the_vent_on_it_and_not_before(build) -> None:
    arm = _pipe("PR-ARM", [(0, 0), (8, 0), (8, 0)], (-1, -1.2, -2.5), PipeSystem.DRAIN,
                serves=("FX-1",))
    main = _pipe("PR-MAIN", [(8, 0), (8, -20)], (-2.5, -3), PipeSystem.DRAIN, 3)
    vent = _pipe("PR-VENT", [(4, 0), (4, 0)], (-1.1, 6), PipeSystem.VENT)

    def height_at_vent(*runs):
        points = _one(_go(build(arm, main, *runs), "PR-ARM")).points
        a, b = next((a, b) for a, b in zip(points, points[1:], strict=False)
                    if a[0] <= 4 * FT - 0.01 and b[0] >= 4 * FT - 0.01)
        return (a[2] + (4 * FT - a[0]) / (b[0] - a[0]) * (b[2] - a[2])) / FT - 10

    assert height_at_vent() < -1.0 - 2 / 12  # nothing asks for less
    assert height_at_vent(vent) > -1.0 - 2 / 12


def test_a_duct_with_no_lane_in_cover_is_refused_for_that(build, monkeypatch) -> None:
    from shapely.geometry import box

    from typehaus.resolve import riser_cover

    def rooms(_model, _bbox=None, *_a, **_k):
        cover = riser_cover.RiserCover()
        cover.zones.append(riser_cover._Zone(
            box(5 * FT, -99, 15 * FT, 99), 0.0, 99.0, "RM-DEN"))
        return cover

    house = build(_duct("DU-R", [(0, 0), (20, 0)], (-1, -1)))
    assert _go(house, "DU-R")[0]
    monkeypatch.setattr(riser_cover, "riser_cover", rooms)
    made, _problems, _notices, (refused,) = _go(house, "DU-R")
    assert not made
    assert "no lane in cover" in refused.render() and "itself stands in the open in RM-DEN" in (
        refused.render())
