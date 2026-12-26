"""``--grow``: from a few crude runs, a branch to everything they feed."""

from __future__ import annotations

from pathlib import Path

import pytest
from _sketched_house import crude, sketched_house

from typehaus.model import DuctRun, DuctSystem, PipeRun, PipeSystem, inch


def _opts(directory=Path("."), **more):
    from typehaus.cli.route_options import RouteOptions
    from typehaus.routing.cost import RouteCost

    return RouteOptions(**{
        "directory": directory, "cost": RouteCost(), "out_dir": None, "as_json": False,
        "summary": False, "explain": False, "details": False, "evaluate": False,
        "margin_ft": 8.0, "level": None, "band": None, "avoid": frozenset(), "slope": None,
        "alternatives": 1, "timing": None, **more})


@pytest.fixture(scope="module")
def grown():
    from typehaus.cli.cmd_route_grow import grow

    model = sketched_house("drain", "duct", "supply")
    return model, grow(model, (), _opts())


def _on(point, run) -> float:
    from typehaus.planmath import nearest_on_segment

    line = [(*p, z) for p, z in zip(run.path, run.z_m, strict=True)]
    return min(nearest_on_segment(point, a, b)[0]
               for a, b in zip(line, line[1:], strict=False))


def test_everything_grows_onto_what_was_drawn(grown) -> None:
    """Each branch starts at its fixture, register or port and ends on a drawn run."""
    model, out = grown
    assert out.counts() == ["fixture drains: 3 of 3 laid", "registers: 2 of 2 laid",
                            "water points: 2 of 4 laid; 2 still to draw or state"]
    drawn = {r.tag: r for r in (*model.pipe_runs, *model.ducts)}
    starts = {w.tag: w for w in out.wants}
    for made, _storey in out.proposals:
        if made.system == "vent":
            continue
        want = starts[made.tag.removesuffix("-PROPOSED")]
        tie = made.points[-1] if made.system == "drain" else made.points[0]
        assert min(_on(tie, drawn[t]) for t in want.seeds) < 0.02, made.tag
        assert made.replaces == (want.tag,) and made.tag not in drawn
    # A named fixture on a crude trunk is a plan for it, not a pipe to it.
    assert {"FX-WC", "FX-LAV"} <= {w.element for w in out.wants if w.trade == "drain"}
    assert {p.tag for p, _s in out.proposals if p.system == "vent"} == {
        "FX-LAV-VENT-PROPOSED", "FX-SH-VENT-PROPOSED"}
    assert any(n.startswith("FX-WC: no vent reaches its trap arm") and n.endswith("draw one")
               for n in out.notices)


def test_the_edits_and_the_missing_ports_are_said_by_name(grown) -> None:
    _model, out = grown
    assert out.edits == ['REG-1: duct_ref="REG-1-PROPOSED"', 'REG-2: duct_ref="REG-2-PROPOSED"',
                         'PR-CW: serves=("FX-LAV",)', 'PR-HW: serves=("FX-LAV",)']
    assert [p for p in out.problems() if "FX-TOILET-STD" in p and "water_cold" in p
            and "FX-WC" in p and "ServicePort" in p]


def test_a_second_run_grows_the_same(grown) -> None:
    from typehaus.cli.cmd_route_grow import grow

    model, out = grown
    again = grow(model, (), _opts())
    assert [(p.tag, p.points, p.cost) for p, _s in again.proposals] == [
        (p.tag, p.points, p.cost) for p, _s in out.proposals]


def test_a_named_seed_grows_its_own_trade_only() -> None:
    from typehaus.cli.cmd_route_grow import grow

    out = grow(sketched_house("drain", "duct", "supply"), ("DU-SUP",), _opts())
    assert [p.tag for p, _s in out.proposals] == ["REG-1-PROPOSED", "REG-2-PROPOSED"]
    assert not out.missing


@pytest.mark.parametrize(("named", "said"), [
    ("DU-ERV", "names DU-ERV, which is not drawn: draw DU-ERV, or change duct_ref"),
    (None, "set it to the supply duct it is on (DU-SUP)"),
    ("DU-RET", "names DU-RET, which carries return air")])
def test_a_register_goes_on_the_duct_it_names_or_none(named, said) -> None:
    """The one supply trunk drawn is not assumed to be its air, nor a return offered to it."""
    from typehaus.routing.grow import seeds, unducted

    other = crude(DuctRun, "DU-RET", [(20, 150), (220, 150)], (-30, -30),
                  system=DuctSystem.RETURN, diameter=inch(6), material="galvanized")
    model = sketched_house("duct", extra=(other,), register_on=named)
    found, missing = unducted(model, seeds(model)["duct"])
    assert not found and len(missing) == 2 and all(said in m.why for m in missing)


def test_a_run_that_only_names_a_fixture_does_not_serve_it() -> None:
    """A trunk ending under a fixture on the floor below, and a collector starting under one."""
    from typehaus.routing.grow import seeds, wants

    cold = crude(PipeRun, "PR-CW-WC", [(200, 84), (108, 84)], (-20, -20), diameter=inch(0.75),
                 system=PipeSystem.WATER_COLD, material="pex", serves=("FX-WC",))
    low = crude(PipeRun, "PR-LOW", [(112, 40), (112, 160)], (-14, -17), diameter=inch(2),
                system=PipeSystem.DRAIN, material="pvc", serves=("FX-LAV",))
    model = sketched_house("drain", "supply", extra=(cold, low))
    found, missing = wants(model, seeds(model), ("drain", "supply"))
    assert "FX-LAV" in {w.tag for w in found}
    assert "FX-WC" in {m.element for m in missing if m.trade == "supply"}


def test_no_vent_is_offered_that_ends_on_nothing() -> None:
    from typehaus.cli.cmd_route_grow import grow
    from typehaus.model import VentRun

    loose = crude(PipeRun, "PR-VENT", [(120, 162), (120, 162)], (40, 100), diameter=inch(2),
                  system=PipeSystem.VENT, material="pvc")
    model = sketched_house("drain", extra=(loose,), without=(VentRun,))
    out = grow(model, (), _opts(), trades=("drain",))
    assert out.proposals and not [p for p, _s in out.proposals if p.system == "vent"]


def test_a_pipe_along_the_floor_does_not_stand() -> None:
    from dataclasses import replace

    from typehaus.cli.route_faults import in_the_floor

    model = sketched_house("supply")
    run = next(r for r in model.pipe_runs if r.tag == "PR-CW")
    assert in_the_floor(model, run) is None
    assert "main floor" in in_the_floor(model, replace(run, z_m=(0.02, 0.02)))
    away = tuple((x + 100.0, y) for x, y in run.path)  # over no floor at all
    assert in_the_floor(model, replace(run, path=away, z_m=(0.02, 0.02))) is None


@pytest.mark.parametrize("foot", [-30, -33, -20])
def test_a_stack_drawn_in_a_wall_gets_its_branch_and_is_no_second_trunk(foot) -> None:
    """Ending level with the trunk, running past it, or stopping short of it."""
    from typehaus.cli.cmd_route_grow import grow

    stack = crude(DuctRun, "DU-STACK", [(120, 110), (120, 110)], (80, foot),
                  system=DuctSystem.SUPPLY, width=inch(3.25), depth=inch(10),
                  material="galvanized")
    model = sketched_house("duct", extra=(stack,))
    alone = grow(model, (), _opts(), trades=("duct",))
    assert ["--grow DU-STACK --grow DU-SUP" in m.why for m in alone.missing] == [True]
    made = {p.tag: p for p, _s in grow(model, ("DU-SUP", "DU-STACK"), _opts()).proposals}
    assert {"REG-1-PROPOSED", "REG-2-PROPOSED", "DU-STACK-BRANCH-PROPOSED"} == set(made)
    branch = made["DU-STACK-BRANCH-PROPOSED"]
    assert {round(p[2] / 0.0254) for p in branch.points} <= {-30, foot}
    assert sorted((round(branch.width_m / 0.0254, 2), round(branch.depth_m / 0.0254, 2))
                  ) == [3.25, 10.0]
