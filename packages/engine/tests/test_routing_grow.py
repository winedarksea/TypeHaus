"""``--grow``: from a few crude runs, a branch to everything they feed."""

from __future__ import annotations

from pathlib import Path

import pytest
from _sketched_house import crude, sketched_house

from typehaus.model import DuctRun, DuctSystem, inch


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
                            "water points: 2 of 4 laid; 2 have nothing to start from"]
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


def test_two_ducts_of_one_system_ask_which() -> None:
    from typehaus.routing.grow import seeds, unducted

    other = crude(DuctRun, "DU-ERV", [(20, 150), (220, 150)], (-30, -30),
                 system=DuctSystem.SUPPLY, diameter=inch(6), material="galvanized")
    model = sketched_house("duct", extra=(other,))
    found, missing = unducted(model, seeds(model)["duct"])
    assert not found and all("DU-ERV; DU-SUP" in m.why for m in missing) and len(missing) == 2


def test_a_stack_drawn_in_a_wall_gets_its_branch_and_is_no_second_trunk() -> None:
    from typehaus.cli.cmd_route_grow import grow

    stack = crude(DuctRun, "DU-STACK", [(120, 110), (120, 110)], (80, -30),
                  system=DuctSystem.SUPPLY, width=inch(3.25), depth=inch(10),
                  material="galvanized")
    model = sketched_house("duct", extra=(stack,))
    made = {p.tag: p for p, _s in grow(model, (), _opts(), trades=("duct",)).proposals}
    assert {"REG-1-PROPOSED", "REG-2-PROPOSED", "DU-STACK-BRANCH-PROPOSED"} == set(made)
    branch = made["DU-STACK-BRANCH-PROPOSED"]
    assert {round(p[2] / 0.0254) for p in branch.points} == {-30}
    assert sorted((round(branch.width_m / 0.0254, 2), round(branch.depth_m / 0.0254, 2))
                  ) == [3.25, 10.0]
