"""``haus route`` — a smoke test, and the one assertion that matters most.

**Nothing under ``houses/<name>/plan/`` may change.** ``haus route`` prints dialect source
for a person to paste and has no ``--write``; the reasons are in
``typehaus/routing/proposal.py``, and they are that the prose in a plan file IS the design
record and that accepting a route is a judgement. (The reason once given here — that
``source/loader._content_hash`` would stale every pinned engineering seal — is FALSE and is
retired: a seal pins ``engineering/fingerprint.fingerprint(record)``, which hashes a
record's inputs and ratio and never the model's bytes. See CLAUDE.md.) A test that only
checked the output would pass on a version that wrote the file as well.
"""

from __future__ import annotations

import hashlib
import re

import pytest
from _helpers import CATLIN
from typer.testing import CliRunner

from typehaus.cli.app import app

pytestmark = pytest.mark.slow


def _plan_digest() -> dict[str, str]:
    return {str(p.relative_to(CATLIN)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted((CATLIN / "plan").rglob("*.py"))}


@pytest.fixture(scope="module")
def runner() -> CliRunner:
    return CliRunner()


def test_a_fixture_proposal_prints_source_and_writes_nothing(runner) -> None:
    before = _plan_digest()
    result = runner.invoke(app, ["route", str(CATLIN),
                                 "--fixture", "FX-A-STUBATH-WC"])
    assert result.exit_code == 0, result.output
    # A vented fixture says so and still gets its drain proposed (no vent search).
    assert "FX-A-STUBATH-WC: already vented (" in result.output
    assert "PROPOSED, NOT WRITTEN" in result.output
    assert "PipeRun(tag=" in result.output
    assert "uid=" not in result.output, "haus fmt mints uids; a proposal never hands one out"
    assert _plan_digest() == before


def test_explain_prints_the_terms_the_route_was_chosen_on(runner) -> None:
    """A router that cannot say why it chose a line is one nobody will take a line from."""
    # Not PR-M-S-SUITE-TUB-DRAIN since 2026-09-16 (the KITCH/BED2 returns cover its
    # terminal), nor PR-B-KITCH-DRAIN since 2026-11-18 (9291b7894: FS-M-NE's north edge
    # truss became a flush LSL rim, and the search lost the under-slab lane it used to find;
    # it now refuses at W-B-N4). Any drain that routes will do; this one is cheap.
    result = runner.invoke(app, ["route", str(CATLIN), "--fixture",
                                 "FX-A-STUBATH-WC", "--explain"])
    assert result.exit_code == 0, result.output
    assert "travel_in" in result.output
    assert "gravity:" in result.output


def test_exactly_one_selector_is_required(runner) -> None:
    both = runner.invoke(app, ["route", str(CATLIN), "--fixture", "FX-A-STUBATH-WC",
                               "--unconnected"])
    assert both.exit_code == 2
    neither = runner.invoke(app, ["route", str(CATLIN)])
    assert neither.exit_code == 2


def test_unconnected_reads_the_check_rather_than_re_deriving_it(runner) -> None:
    """The architecture in one command. What is wrong with the house is a FINDING, and the
    router is aimed at findings — catlin's are all fixed, so this reports nothing to do
    rather than proposing branches for fixtures that already have them."""
    result = runner.invoke(app, ["route", str(CATLIN), "--unconnected"])
    assert result.exit_code == 0, result.output
    assert "mep.fixture_drain_reach" in result.output


def test_a_bad_via_is_refused_rather_than_guessed(runner) -> None:
    result = runner.invoke(app, ["route", str(CATLIN), "--fixture",
                                 "FX-A-STUBATH-WC", "--via", "nonsense"])
    assert result.exit_code != 0


def test_an_unknown_run_is_refused_rather_than_crashing(runner) -> None:
    """A selector naming nothing must come back as a line, not a traceback.

    `_endpoints` returns a fixed-arity tuple of Nones on every refusal and the caller
    unpacks it; a refusal path that returned one element short crashed on the unpack
    instead of printing the reason, which is the one failure mode this whole CLI is
    written against — "reported, never approximated".
    """
    result = runner.invoke(app, ["route", str(CATLIN), "--run", "PR-NOT-A-RUN"])
    assert result.exit_code == 1, result.output
    assert "not a run in this model" in result.output
    assert "Traceback" not in result.output


def test_the_tree_mode_routes_each_branch_at_its_own_derived_size(runner) -> None:
    """`--tree` builds the branch→main topology, not a re-route of the main.

    **One lattice per branch SIZE.** Every branch used to be 2" because the CLI held one
    literal; each is now sized from its own fixture's drainage load, so the suite bath is
    3" / 2" / 1 1/4" and each size gets its own world — inflating one shared world at
    the widest walls the narrow branches out of lanes they fit perfectly well.

    **A tie down the stack** (`mep_tree_ripup_basis.md` §6): the head alone sits inside
    STUBATH's prism, so a branch may wye in lower on the stack; the lavatory does (rung
    107.875). The WC finds no lane to the stack at any rung, and says what stopped it; the
    tub (right drain on W-S-SN3 since 2026-11-28) is refused in plan on the first 2" pass and
    laid on the second, a 28.7 ft detour east the authored route does not take. Which refusal is "tightest" flips with unrelated framing (D14 held by
    PR-B-CW-SUITE, then a member window, then D14 again after the 2026-11-18 LSL rims),
    so the test pins only that one is named.
    """
    before = _plan_digest()
    result = runner.invoke(app, ["route", str(CATLIN),
                                 "--tree", "PR-M-S-SUITE-DRAIN", "--explain"])
    assert result.exit_code == 0, result.output  # the lavatory is proposed
    assert '3 branch sizes (3", 2", 1.25")' in result.output
    output = " ".join(result.output.split())
    assert re.search(r"FX-S-SUITEBATH-WC: no route to [^#]*?the tightest refusal was",
                     output)
    for said in ("FX-S-SUITEBATH-TUBSH: no route in plan",
                 "FX-S-SUITEBATH-WC: no route", "stack ties tried: 115.50, 107.88, 96.00",
                 "FX-S-SUITEBATH-TUBSH-PROPOSED", "FX-S-SUITEBATH-LAV-PROPOSED"):
        assert said in output
    assert "FX-S-SUITEBATH-LAV: no route to" not in output
    assert "deepest first" in result.output
    assert _plan_digest() == before


def test_a_tree_branch_ties_at_the_stack_and_not_at_its_basement_leg(runner) -> None:
    """The tie band is `mep.fixture_drain_reach`'s, and it has to be.

    `PR-M-S-BATH1-DRAIN` is a stack: its plan polyline passes the second-floor bath and
    then again, a storey lower, as the basement horizontal that leaves it. In plan those
    are the same lines. Without the band a branch ties into the basement leg and reports
    feet of head to spare, which is a true statement about a pipe nobody can build. With
    it, every one of the bath's five fixtures is inches SHORT at the second floor.
    """
    # The stack also serves FX-M-BATH1-LAV on main (mep_drainage.py), so the second-floor
    # group is routed on its own with --level, as the refusal asks.
    result = runner.invoke(app, ["route", str(CATLIN), "--tree", "PR-M-S-BATH1-DRAIN",
                                 "--level", "second", "--explain"])
    slacks = [float(line.split('"')[0].split()[-1])
              for line in result.output.splitlines() if "of head to spare" in line]
    shorts = [float(line.split("short ")[1].split('"')[0])
              for line in result.output.splitlines() if "UNSERVED" in line and "short " in line]
    assert shorts, result.output
    # A second-floor bath has inches of head, not feet: nothing may claim the basement leg.
    assert not slacks or max(slacks) < 10.0, slacks
    assert max(shorts) < 10.0, shorts


def test_a_tree_terminal_short_of_head_is_reported_with_the_number(runner) -> None:
    """An infeasible branch names its shortfall in inches, and blocks the proposal.

    A tree onto `PR-B-WC1-DRAIN` is ~3.3" short of head at the code minimum grade. Its closet
    stands on the stack's own column, so a lower rung (`mep_tree_ripup_basis.md` §6) would
    only duplicate the stack and is not offered.
    """
    result = runner.invoke(app, ["route", str(CATLIN), "--tree", "PR-B-WC1-DRAIN"])
    assert result.exit_code == 1, result.output
    assert "of head" in result.output
    assert "PROPOSED" not in result.output
    assert "stack ties tried" not in result.output


def test_a_branch_is_sized_from_its_own_drainage_load(runner) -> None:
    """3", not 2", for a water closet — and the table alone does not say so.

    Table 703.2 puts a 3 DFU closet comfortably inside the 2" row's 8 DFU, which is why
    sizing from capacity alone is the classic error. 710.1 sets the floor and
    `plumbing_calc.MINIMUM_DRAIN_IN_BY_CLASS` carries it, so the proposal comes out at the
    size the house itself authors.
    """
    result = runner.invoke(app, ["route", str(CATLIN),
                                 "--fixture", "FX-A-STUBATH-WC"])
    assert result.exit_code == 0, result.output
    assert "diameter=inch(3)" in result.output


def test_a_duct_run_is_routed_rather_than_called_not_a_run(runner) -> None:
    """`_endpoints` indexed `model.pipe_runs` alone, so every duct came back "not a run in
    this model" — a true sentence about the wrong index.

    A duct keeps its own two ends (it is not a tree onto a main), searches the full
    multi-level lattice, and prints `routing=`/`floor_ref=` read back out of the corridors
    the winning legs actually rode rather than asserted.
    """
    result = runner.invoke(app, ["route", str(CATLIN), "--run", "DU-S-HP-SOUTH",
                                 "--margin", "2"])
    assert result.exit_code == 0, result.output
    assert "DuctRun(tag=" in result.output
    assert "system=DuctSystem.SUPPLY" in result.output
    assert "routing=DuctRouting." in result.output
    assert "width=" in result.output and "depth=" in result.output


def test_a_congested_terminal_is_refused_with_the_tags_that_block_it(runner) -> None:
    """"Every lane is blocked" is true and useless.

    `FX-S-BATH1-WC`'s drain leaves its flange into `PR-S-BATH1-SH-VENT`'s riser. The refusal
    names it and says how much of the lattice was reachable at all, which is the difference
    between "move something" and "give up". (`CD-B-PV-INV` was the example until 2026-09-23,
    `CD-M-DATA-PORCH` until 2026-11-03, `FX-S-SUITEBATH-LAV` until 2026-11-05.)
    """
    result = runner.invoke(app, ["route", str(CATLIN), "--fixture", "FX-S-BATH1-WC",
                                 "--margin", "2"])
    assert result.exit_code == 1, result.output
    assert "lattice nodes are reachable" in result.output
    assert "PR-S-BATH1-SH-VENT" in result.output
    assert "Traceback" not in result.output


def test_timing_reports_where_the_time_went_even_on_a_refusal(runner) -> None:
    """The measurement Phase 7 is gated on, and a refusal is exactly the case whose
    build-space and lattice counts say why."""
    result = runner.invoke(app, ["route", str(CATLIN), "--run", "CD-B-PV-INV",
                                 "--margin", "2", "--timing"])
    assert "build-space" in result.output
    assert "build-graph" in result.output
    assert "nodes" in result.output


def test_explain_prints_the_weights_the_route_was_actually_priced_at(runner) -> None:
    """`cost_from_preferences` existed and nothing called it, so every route was priced at
    the module defaults while `--explain` printed a breakdown from a table the house had
    never been asked about."""
    result = runner.invoke(app, ["route", str(CATLIN), "--fixture",
                                 "FX-A-STUBATH-WC", "--explain"])
    assert result.exit_code == 0, result.output
    assert "weights:" in result.output
    assert "cheapest possible inch of travel" in result.output


def test_a_misspelled_weight_is_named_by_explain_rather_than_dropped() -> None:
    from typehaus.routing.cost import cost_from_preferences

    cost = cost_from_preferences({"bend_inn": 12.0, "duct_bore_factor": 2.0,
                                  "duct_friction_in_wg_per_100ft": 0.1})
    assert cost.unknown == ("bend_inn",)
    assert cost.duct_bore_factor == 2.0
    assert any("bend_inn is not a weight" in line for line in cost.table())


def test_alternatives_reports_distinct_lanes_found(runner) -> None:
    result = runner.invoke(app, ["route", str(CATLIN), "--fixture",
                                 "FX-A-STUBATH-WC", "--alternatives", "3"])
    assert result.exit_code == 0, result.output
    assert ("1 distinct route(s) found" in result.output
            or "paste exactly ONE" in result.output or "-PROPOSED-A" in result.output)


def test_alternatives_is_refused_with_tree_rather_than_multiplying_trees(runner) -> None:
    result = runner.invoke(app, ["route", str(CATLIN), "--tree",
                                 "PR-M-S-SUITE-DRAIN", "--alternatives", "3"])
    assert result.exit_code == 2, result.output


def test_an_unknown_level_is_refused_rather_than_silently_ignored(runner) -> None:
    """`--level` was implemented as a validation and nothing else: it checked the storey
    name and then changed no part of the lattice."""
    result = runner.invoke(app, ["route", str(CATLIN), "--fixture",
                                 "FX-A-STUBATH-WC", "--level", "not-a-storey"])
    assert result.exit_code == 2, result.output


def test_json_emits_the_proposal_and_its_evaluation_together(runner) -> None:
    """Contracts 2 and 3 of the roadmap, in one shape.

    A proposal and what it does to the house are one answer: shipping the first without the
    second is what "the engine proposes" would mean with nobody judging it. Both the
    structured geometry and the source a person pastes are carried, because the two readers
    are different and a re-derivation is a place for them to drift.

    ``refusals`` is contract 3's other half, added in Phase 4: a terminal that was NOT
    served, with the blockers standing on it, each one's conflict location and mobility
    class, the shortage and whether impossibility is established. ``problems`` carries the
    same facts as prose for a person; this is the half an agent reads, and the key set is
    pinned here so adding one is a deliberate act.
    """
    import json

    result = runner.invoke(app, ["route", str(CATLIN), "--fixture",
                                 "FX-A-STUBATH-WC", "--json"])
    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    assert set(payload) == {"house", "storey", "proposals", "evaluations",
                            "problems", "notices", "refusals"}
    # This fixture routes, so there is nothing refused — the key is present regardless,
    # because a consumer that has to branch on whether a field exists is a contract with a
    # hole in it.
    assert payload["refusals"] == []
    proposal = payload["proposals"][0]
    assert proposal["diameter_m"] == pytest.approx(3 * 0.0254)
    assert proposal["points_m"] and len(proposal["points_m"][0]) == 3
    assert "PipeRun(tag=" in proposal["source"]
    assert payload["evaluations"][0]["tag"] == proposal["tag"]


# --- Phase 6: the whole-house campaign ---------------------------------------------------

def test_a_campaign_lays_many_runs_against_one_occupancy_and_writes_no_plan(runner) -> None:
    """The deliverable: a coordinated set, and the plan still untouched.

    Scoped to one storey and one trade so the test is minutes rather than an hour; the
    property being asserted is the same at any scope. Catlin's basement drainage does NOT
    come back fully served, and it is not meant to — the roadmap's decision is that the
    reference house need not be forced green while its fixed design holds unresolved
    conflicts, and what a campaign owes is an accurate account of which ones.
    """
    before = _plan_digest()
    result = runner.invoke(app, ["route", str(CATLIN), "--house",
                                 "--trades", "drain", "--storey", "basement"])
    # Exit 1 is the honest code here: something was refused, and a script should find out.
    assert result.exit_code in (0, 1), result.output
    assert "target(s)" in result.output
    assert "targets laid" in result.output
    assert _plan_digest() == before


def test_a_campaign_writes_its_report_and_its_source_only_where_it_is_told(
        runner, tmp_path) -> None:
    """``--out`` is two files for two readers, and neither of them is under ``plan/``."""
    import json

    before = _plan_digest()
    out = tmp_path / "route"
    result = runner.invoke(app, ["route", str(CATLIN), "--house",
                                 "--trades", "drain", "--storey", "basement",
                                 "--out", str(out)])
    assert result.exit_code in (0, 1), result.output
    report = json.loads((out / "report.json").read_text())
    assert report["settings"]["trade_order"] == [
        "drain", "vent", "duct", "supply", "conduit"]
    assert report["termination"]
    assert "PROPOSED, NOT WRITTEN" in (out / "proposed.py").read_text()
    assert _plan_digest() == before


def test_a_campaign_refuses_a_trade_it_does_not_lay_with_the_list(runner) -> None:
    """A typo empties a campaign silently; a refusal that names the five does not."""
    result = runner.invoke(app, ["route", str(CATLIN), "--house", "--trades", "plumbing"])
    assert result.exit_code == 2
    assert "is not a trade this campaign lays" in result.output


def test_house_is_exclusive_with_the_single_target_selectors(runner) -> None:
    result = runner.invoke(app, ["route", str(CATLIN), "--house",
                                 "--run", "PR-B-KITCH-DRAIN"])
    assert result.exit_code == 2
    assert "exactly one of" in result.output


# --- Phase 8: the space view -------------------------------------------------------------

def test_the_space_view_classifies_instead_of_routing_and_writes_no_plan(runner) -> None:
    before = _plan_digest()
    result = runner.invoke(app, ["route", str(CATLIN), "--space", "PR-B-KITCH-DRAIN"])
    assert result.exit_code == 0, result.output
    assert "classified region(s)" in result.output
    assert "PROPOSED" not in result.output, "--space reports a space, it does not propose"
    assert _plan_digest() == before


def test_the_space_view_json_carries_the_classes_and_the_levels(runner) -> None:
    import json

    result = runner.invoke(app, ["route", str(CATLIN), "--space", "PR-B-KITCH-DRAIN",
                                 "--json"])
    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    assert payload["target"] == "PR-B-KITCH-DRAIN"
    assert payload["levels_m"]
    assert set(payload["summary"]["by_class"]) <= {"green", "orange", "red", "gray"}
    assert all(region["action"] for region in payload["regions"])


def test_the_space_view_writes_one_overlay_per_level(runner, tmp_path) -> None:
    """A plan is one elevation; stacking eleven into one picture is a picture of nothing."""
    out = tmp_path / "space"
    result = runner.invoke(app, ["route", str(CATLIN), "--space", "PR-B-KITCH-DRAIN",
                                 "--out", str(out)])
    assert result.exit_code == 0, result.output
    svgs = sorted(out.glob("*.svg"))
    assert svgs, "no overlay was written"
    assert '<g id="routing">' in svgs[0].read_text()


def test_a_vent_may_be_proposed_into_a_SIBLING_and_not_only_its_own_chase(runner) -> None:
    """A vent's downstream is a chase, not another run, so ``drain_tie_ins`` derives nothing
    for it and ``--run`` used to refuse outright: "nothing downstream of it is derivable".
    Two branch vents on a common vent is ordinary IRC P3104 work, and the router could not
    propose it. The goal set is now every sibling vent landing on the same station."""
    before = _plan_digest()
    result = runner.invoke(app, ["route", str(CATLIN), "--run", "PR-S-BATH1-VENT"])
    # Exit 1: this particular vent turns out to be AT its goal already, so there is nothing
    # to paste (see the test below). What must not appear is the old structural refusal.
    assert "nothing downstream of it is derivable" not in result.output
    assert _plan_digest() == before


def test_a_route_that_is_already_AT_its_goal_is_a_finding_and_not_a_paste(
        runner, tmp_path) -> None:
    """Start PR-S-BATH1-VENT ON the vent riser it ties to and the shortest route is no route
    at all. (Catlin's own origin sat 0.9" off a sibling until vents tied to the riser, not
    a sibling, on 2026-09-24.) A one-point polyline printed as dialect is a 1-tuple that
    will not even parse — so it is reported, never proposed. Since ESR-1153 re-laid the run
    onto PR-A-STUBATH-VENT (2026-11-06) the copy puts back its old stack-bound path."""
    from _helpers import copy_house

    house = copy_house(CATLIN, tmp_path / "catlin")
    venting = house / "plan" / "mep_venting.py"
    text = venting.read_text()
    now = ("path=(pt(ft(5), ft(26, 8)), pt(ft(3, 4), ft(26, 8)),\n"
           "                  pt(ft(3, 4), inch(372)), pt(inch(116.4), inch(372))),")
    old = ("path=(pt(ft(8, 5.1875), ft(34, 3.3125)), pt(ft(5), ft(26, 8)), "
           "pt(ft(3, 4), ft(26, 8)), pt(ft(3, 4), inch(412.9))),")
    assert text.count(now) == 1
    venting.write_text(text.replace(now, old))
    result = runner.invoke(app, ["route", str(house), "--run", "PR-S-BATH1-VENT"])
    assert "already stands on what it is being routed to" in result.output
    assert "PR-S-BATH1-VENT-PROPOSED" not in result.output


def test_a_vent_is_still_refused_as_a_TREE_main_with_a_reason(runner) -> None:
    """``--tree`` builds a directed Steiner tree under a gravity search — head budgets,
    inverts, a fall profile — and none of that describes a vent. The refusal is the honest
    answer until that path exists; what it must NOT do is return the wrong tuple shape,
    which every early return in ``_propose_tree`` did while the success path returned four."""
    result = runner.invoke(app, ["route", str(CATLIN), "--tree", "PR-S-SUITEBATH-VENT"])
    assert result.exit_code == 1, result.output
    assert "not a drain run in this model" in result.output


def _endpoints(tag: str, mode: str, model):
    """The endpoint record one target hands the search, with its refusals."""
    from typehaus.cli.route_support import _endpoints as build

    problems: list[str] = []
    return build(model, tag, mode, problems), problems, model


def test_a_supply_branch_ties_onto_its_trunk_rather_than_a_vent_chase(catlin_model_ro) -> None:
    """Until 2026-09-19 a supply run fell through to `_vent_siblings`, which takes
    `path[-1]` as the root and matches on ENDPOINTS. Supply is the mirror: the tee is
    `path[0]` and it sits on a SEGMENT, which no endpoint tolerance can find."""
    ends, problems, model = _endpoints("PR-B-CW-BATH1", "run", catlin_model_ro)
    assert ends is not None, problems
    assert ends.falls is False
    assert ends.tie_is_the_goal is True
    run = next(r for r in model.pipe_runs if r.tag == "PR-B-CW-BATH1")
    # The ORIGIN is the fixture riser — the fixed end — and the tie is the goal.
    assert ends.origin[:2] == (run.path[-1][0], run.path[-1][1])
    assert ends.root_paths and all(len(v) == 3 for v in ends.root_paths[0])
    assert {"PR-B-CW-BATH1", "PR-B-CW-TRUNK"} <= ends.touch
    # A DFU drain table says nothing about a water branch; the run's own size stands.
    assert ends.diameter_m == run.diameter_m


def test_a_supply_proposal_lands_on_the_trunks_LINE_not_its_endpoint(runner) -> None:
    before = _plan_digest()
    # PR-B-CW-SAUNA tees mid-leg on PR-B-CW-TRUNK (the hot branches leave a header's ports
    # since 2026-11-04, so none of them tees on a line any more).
    result = runner.invoke(app, ["route", str(CATLIN), "--run", "PR-B-CW-SAUNA"])
    assert result.exit_code == 0, result.output
    assert "PR-B-CW-SAUNA-PROPOSED" in result.output
    assert _plan_digest() == before


def test_a_trunk_leaving_an_equipment_port_roots_on_the_port(catlin_model_ro) -> None:
    """`PR-B-HW-TRUNK` leaves EQ-B-WH's hot tap: its root is that port, and the branches
    teeing off it may be touched (their tees ride on its line) and are named after."""
    from typehaus.resolve.mep_ports import placed_ports

    ends, problems, model = _endpoints("PR-B-HW-TRUNK", "run", catlin_model_ro)
    assert ends is not None, problems
    port = next(p for p in placed_ports(model)
                if (p.equipment_tag, p.port_tag) == ("EQ-B-WH", "hot"))
    # An exact, directed port moves the search terminal to its stub tip (route_ports).
    assert (ends.root_lead.port if ends.root_lead else ends.root) == port.point
    assert ends.root_paths == ()
    assert {"PR-B-HW-TRUNK", "PR-B-HW-SBATH", "PR-B-HW-SUITE"} <= ends.touch
    assert ends.after_paste and "PR-B-HW-SUITE" in ends.after_paste[0]


def test_an_unplaceable_equipment_port_still_refuses(monkeypatch, catlin_model_ro) -> None:
    """A record naming a port `placed_ports` cannot find has no point to root on."""
    from typehaus.resolve import mep_tie_ins
    from typehaus.resolve.mep_tie_ins import SupplyTieIn
    from typehaus.routing.drive.route_roots import _supply_trunk

    _ends, _problems, model = _endpoints("PR-B-HW-TRUNK", "run", catlin_model_ro)
    run = next(r for r in model.pipe_runs if r.tag == "PR-B-HW-TRUNK")
    fake = SupplyTieIn(run.tag, None, True, "equipment_port", run.path[0], 0.0,
                       port="EQ-NOWHERE.hot")
    monkeypatch.setattr(mep_tie_ins, "supply_tie_in_records", lambda *_a: [fake])
    problems: list[str] = []
    assert _supply_trunk(model, run, problems) is None
    assert "EQ-NOWHERE.hot, an equipment port that could not be placed" in problems[0]


def test_a_port_rooted_trunk_proposal_starts_on_the_port(runner, catlin_model_ro) -> None:
    import json

    from typehaus.resolve.mep_ports import placed_ports

    before = _plan_digest()
    result = runner.invoke(app, ["route", str(CATLIN), "--run", "PR-B-HW-TRUNK", "--json"])
    assert result.exit_code == 0, result.output
    # Diagnostics, when present, precede the JSON; with none, JSON starts at byte zero.
    output = result.output.lstrip()
    if not output.startswith("{"):
        json_start = output.find("\n{")
        assert json_start >= 0, result.output
        output = output[json_start + 1:]
    proposal = json.JSONDecoder().raw_decode(output)[0]["proposals"][0]
    assert proposal["tag"] == "PR-B-HW-TRUNK-PROPOSED"
    model = catlin_model_ro
    port = next(p for p in placed_ports(model)
                if (p.equipment_tag, p.port_tag) == ("EQ-B-WH", "hot"))
    # `points_m` is project-frame; the source is what carries the storey datum.
    first = proposal["points_m"][0]
    assert max(abs(a - b) for a, b in zip(first, port.point, strict=True)) <= 0.0254 / 16
    assert "PR-B-HW-SUITE" in " ".join(proposal["after_paste"])
    assert _plan_digest() == before


@pytest.mark.parametrize("tag,fragment", [
    # Each real cause, asserted AS TEXT: a refusal's wording is its contract, and one
    # sentence about a vent chase was false about all of them.
    # The service lateral: the street main is not a run (PR-M-CW-PORCH-HYD was the case
    # until a8bd0f6e ran PR-M-CW-HYD-DIST on to its tee).
    ("PR-G-SERVICE-CW", "no run of any system passes under its first vertex"),
    ("PR-M-CW-PLANT-STUB", "passes under its first vertex but 10.0\" above it"),
])
def test_a_parentless_supply_run_refuses_naming_which_cause(runner, tag, fragment) -> None:
    result = runner.invoke(app, ["route", str(CATLIN), "--run", tag])
    printed = " ".join(result.output.split())
    assert fragment in printed, result.output
    assert "chase" not in printed
    assert "PROPOSED" not in printed


def test_the_root_line_z_gate_keeps_a_branch_off_the_trunks_plan_shadow() -> None:
    """**The one place this change can produce a confidently wrong route.** `_line_nodes`
    was plan-only with no z filter, and `falls=False` means the search is 3-D — so a branch
    could "arrive" on the trunk's plan line five feet below the trunk and be reported found.
    `_root_nodes(..., with_z=True)` would never catch it, because `_line_nodes` returned a
    non-empty set first."""
    from typehaus.routing.drive.lattice_nodes import _line_nodes
    from typehaus.routing.graph import Graph, Node

    line = ((0.0, 0.0, 2.0), (4.0, 0.0, 2.0))
    graph = Graph(nodes=[Node(index=0, x=2.0, y=0.0, z=2.0),
                         Node(index=1, x=2.0, y=0.0, z=0.5)])
    assert _line_nodes(graph, line) == {0, 1}                     # plan-only, as before
    assert _line_nodes(graph, line, z_tolerance=0.05) == {0}      # the gate


def test_manifold_selects_exactly_the_branches_on_its_outlets(runner) -> None:
    """``--manifold`` targets the runs whose tie-in is one of the header's outlet ports."""
    from typehaus.cli.cmd_route_house import manifold_branches
    from typehaus.cli.route_support import _load

    _directory, model = _load(CATLIN)
    assert manifold_branches(model, "EQ-B-HW-HEADER") == {
        "PR-B-HW-BATH1", "PR-B-HW-WASH", "PR-B-HW-BATH", "PR-B-BATH2-SH-HW",
        "PR-B-FILLER-HW", "PR-B-HW-KITCH", "PR-B-HW-SAUNA", "PR-B-HW-BATH2"}
    refused = runner.invoke(app, ["route", str(CATLIN), "--manifold", "EQ-B-WH-NOPE"])
    assert refused.exit_code == 2


@pytest.mark.autorouter
def test_manifold_proposes_one_route_per_outlet(runner, tmp_path) -> None:
    import json

    result = runner.invoke(app, ["route", str(CATLIN), "--manifold", "EQ-B-HW-HEADER",
                                 "--json", "--summary", "--out", str(tmp_path)])
    assert result.exit_code == 0, result.output
    report = json.loads((tmp_path / "report.json").read_text())
    assert len(report["accepted"]) == 8 and not report["refused"]
