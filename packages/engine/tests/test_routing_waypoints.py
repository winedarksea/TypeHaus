"""``--via`` on a made-up house of bare runs: each kind passes its points, in order, once.

One storey 10 ft up and no walls, so every expected route is readable off the coordinates.
"""

from __future__ import annotations

from dataclasses import replace

import pytest

from typehaus.cli.route_propose import _propose
from typehaus.cli.route_support import _avoids, _points
from typehaus.model import (
    ConduitRun,
    DuctRun,
    DuctSystem,
    Library,
    PipeRun,
    PipeSystem,
    PlanModel,
    Storey,
    ft,
    inch,
    pt,
)
from typehaus.resolve import resolve
from typehaus.routing.cost import RouteCost
from typehaus.routing.waypoints import missed

FT = 0.3048
DATUM_FT = 10.0


def _run(kind, tag, path, z, **more):
    return kind(uid=tag.replace("-", "").ljust(10, "0")[:10], tag=tag,
                path=tuple(pt(ft(x), ft(y)) for x, y in path),
                elevations=tuple(ft(v) for v in z), **more)


@pytest.fixture(scope="module")
def house(project_module):
    pvc = {"diameter": inch(2), "material": "pvc"}
    pex = {"diameter": inch(0.75), "material": "pex"}
    main = [
        _run(PipeRun, "PR-MAIN", [(20, -10), (20, 0), (20, 10)], (-2, -2.25, -2.5),
             system=PipeSystem.DRAIN, diameter=inch(3), material="pvc"),
        _run(PipeRun, "PR-DRAIN", [(0, 0), (20, 0)], (-1, -2.25), system=PipeSystem.DRAIN, **pvc),
        _run(PipeRun, "PR-VENT", [(0, 30), (20, 30)], (1, 1), system=PipeSystem.VENT, **pvc),
        _run(PipeRun, "PR-STACK", [(20, 20), (20, 30), (20, 40)], (1, 1, 1),
             system=PipeSystem.VENT, **pvc),
        _run(PipeRun, "PR-TRUNK", [(0, 60), (40, 60)], (-1, -1),
             system=PipeSystem.WATER_COLD, **pex),
        _run(PipeRun, "PR-CW", [(20, 60), (20, 80)], (-1, -1), system=PipeSystem.WATER_COLD,
             **pex),
        _run(DuctRun, "DU-R", [(0, 100), (20, 100)], (-1, -1), system=DuctSystem.SUPPLY,
             diameter=inch(6)),
        _run(ConduitRun, "CD-R", [(0, 120), (20, 120)], (9, 9), trade_size=inch(1)),
        _run(PipeRun, "PR-WALL", [(10, 106), (10, 114)], (-1, -1), system=PipeSystem.GAS,
             diameter=inch(1), material="steel"),
    ]
    plan = PlanModel(project=project_module, library=Library(),
                     storeys=(Storey(tag="main", elevation=ft(DATUM_FT),
                                     default_ceiling_height=ft(9)),))
    model, _findings = resolve(plan.with_elements("main", tuple(main)))
    return model


@pytest.fixture(scope="module")
def project_module():
    import uuid

    from typehaus.model import Building, Project, Site, degF

    return Project(name="t", project_uuid=uuid.UUID("00000000-0000-4000-8000-000000000abc"),
                   site=Site(lat=44.9, lon=-93.2, elevation=ft(830),
                             design_temp_heating=degF(-15)), building=Building(name="T"))


def _go(house, tag, *via, avoid=(), **more):
    options = {"mode": "run", "slope": None, "margin_ft": 8.0, "band": None, "explain": True,
               "cost": RouteCost(), **more}
    return _propose(house, [tag], avoid=_avoids(list(avoid)), via=_points(list(via)), **options)


def _one(result):
    made, problems, notices, refusals = result
    assert made and not refusals, problems
    return made[0][0]


#: Each kind's run: two points off its line, its bends by way of them, and a point on it.
#: Origin end first: a supply is searched from its fixture end (y 80) to its trunk (y 60).
KINDS = {
    "PR-DRAIN": (("5,3", "15,3"), 2, "10,0"),
    "PR-VENT": (("5,33", "15,33"), 1, "10,30"),
    "PR-CW": (("23,75", "23,65,-1"), 1, "20,70"),
    "DU-R": (("6,104", "14,104,-1"), 2, "10,100"),
    "CD-R": (("5,123,9", "15,123"), 2, "10,120"),
}


@pytest.mark.parametrize("tag", KINDS)
def test_each_kind_passes_its_points_in_order(house, tag) -> None:
    typed, bends, _on = KINDS[tag]
    plain, steered = _one(_go(house, tag)), _one(_go(house, tag, *typed))
    ways = [w if w.z is None or tag == "CD-R" else replace(w, z=w.z + DATUM_FT * FT)
            for w in _points(list(typed))]
    points = steered.points[::-1] if tag == "PR-CW" else steered.points
    assert missed(points, ways) is None and missed(points, ways[::-1]) is not None
    assert missed(plain.points, ways) == 0
    assert steered.bends == bends  # none counted again at a point
    assert any(n.startswith(f"--via: passes ({typed[0]}) then ({typed[1]}), from its ")
               for n in steered.notes)


@pytest.mark.parametrize("tag", KINDS)
def test_a_point_on_the_way_costs_nothing_and_is_no_fitting(house, tag) -> None:
    plain, through = _one(_go(house, tag)), _one(_go(house, tag, KINDS[tag][2]))
    assert through.cost == pytest.approx(plain.cost, abs=1e-6)
    assert (through.points, through.bends) == (plain.points, plain.bends)


def test_a_point_on_the_trunk_chooses_the_tee_and_only_the_last_may(house) -> None:
    assert _one(_go(house, "PR-CW", "30,60")).points[0][:2] == pytest.approx((30 * FT, 60 * FT))
    made, _problems, _notices, (refused,) = _go(house, "PR-CW", "30,60", "23,70")
    assert not made and "point 1 (30,60) stands on what feeds it" in refused.render()
    assert "it can only be the last point" in refused.render()


def test_a_height_is_the_run_s_own_frame_and_never_a_drain_s(house) -> None:
    dipped = _one(_go(house, "PR-CW", "20,70,-3"))
    assert min(p[2] for p in dipped.points) == pytest.approx((DATUM_FT - 3) * FT)
    made, _problems, _notices, (refused,) = _go(house, "PR-DRAIN", "5,3,-1")
    assert not made and "a drain's height follows from its fall" in refused.render()


def test_a_blocked_point_is_refused_by_name_and_lifting_its_blocker_opens_it(house) -> None:
    made, problems, notices, (refused,) = _go(house, "DU-R", "3,102", "10,110,-1",
                                              counterfactual=True)
    assert not made and problems == [refused.render()]
    assert "point 2 (10,110,-1) is inside PR-WALL (an existing run)" in problems[0]
    assert "from its first authored end at (0.00, 100.00)" in problems[0]
    assert [b.tag for b in refused.movable()] == ["PR-WALL"]
    assert any("a route exists if PR-WALL were re-routed" in line for line in notices)
    # At another height the same plan point is clear.
    assert _one(_go(house, "DU-R", "10,110,2")).cost > 0


def test_a_point_down_a_dead_end_is_refused_not_doubled_back_from(house) -> None:
    """The slot is one raceway wide: the only way out of it is over the way in."""
    slot = ["5,122,9.9,130", "10.1,122,15,130", "5,127,15,130"]
    made, _problems, _notices, (refused,) = _go(house, "CD-R", "10,126", avoid=slot)
    assert not made and "from point 1 (10,126) to its last authored end" in refused.render()
    assert "stays off the lane it has already laid" in refused.render()
    walled = [*slot, "9,121,11,122"]
    made, _problems, _notices, (refused,) = _go(house, "CD-R", "10,126", avoid=walled)
    assert not made and "no lane leads from its first authored end to point 1" in refused.render()
    assert "--avoid 5,122,9.9,130 (your own --avoid)" in refused.render()


def test_a_drain_s_head_is_spent_across_its_points(house) -> None:
    """18" of head is 72 ft at 1/4"/ft: 26 ft of detour is within it, 50 ft is not."""
    assert _one(_go(house, "PR-DRAIN", "-10,3", "15,3"))
    made, _problems, _notices, (refused,) = _go(house, "PR-DRAIN", "-25,0")
    assert not made and "short" in refused.render() and "(-25,0)" in refused.render()


def test_a_box_is_kept_out_of_at_the_heights_it_states(house) -> None:
    plain = _one(_go(house, "DU-R"))
    assert _one(_go(house, "DU-R", avoid=["9,99,11,101"])).cost > plain.cost
    assert _one(_go(house, "DU-R", avoid=["9,99,11,101,3,5"])).points == plain.points
    assert _one(_go(house, "DU-R", avoid=["9,99,11,101,-2,0"])).points != plain.points
    *_rest, notices, _refusals = _go(house, "DU-R", avoid=["90,90,95,95"])
    assert any("--avoid 90,90,95,95 lies outside" in line for line in notices)


def test_an_option_a_mode_does_not_read_is_refused_there(monkeypatch) -> None:
    from typer.testing import CliRunner

    from typehaus.cli import cmd_route
    from typehaus.cli.app import app

    def loaded(_house):
        raise AssertionError("refused before the house is loaded")

    monkeypatch.setattr(cmd_route, "_load", loaded)
    for mode, option in ((["--tree", "T"], ["--via", "1,2"]), (["--house"], ["--via", "1,2"]),
                         (["--group", "G"], ["--via", "1,2"]),
                         (["--unconnected"], ["--via", "1,2"]),
                         (["--run", "R", "--run", "S"], ["--via", "1,2"]),
                         (["--scorecard"], ["--avoid", "W-1"]),
                         (["--group", "G"], ["--alternatives", "2"]),
                         (["--run", "R"], ["--storey", "main"]),
                         (["--tree", "T"], ["--avoid", "0,0,1,1,0,1"])):
        result = CliRunner().invoke(app, ["route", ".", *mode, *option])
        assert result.exit_code == 2, (mode, option, result.output)
        assert option[0] in result.output
    for bad in (["--via", "1"], ["--via", "1,nan"], ["--avoid", "1,2,3"]):
        assert CliRunner().invoke(app, ["route", ".", "--run", "R", *bad]).exit_code == 2
