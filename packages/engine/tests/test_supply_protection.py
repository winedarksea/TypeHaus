"""The supply-protection checks, each proved by removing the thing it looks for.

A check that passes on a house which already complies proves almost nothing — it would pass
just as well if it returned ``[]``. So every check here is exercised twice: once against the
Catlin house as authored, and once against the same house with the one accessory spliced
out, which is the state the check exists to catch. That is the pattern
``test_hydrant.py`` uses for the freeze-depth rules.

Also covered here: the two hydrant families. The house now has both — a buried yard hydrant
in the garage and two envelope-protected wall hydrants on the south face — and the thing
most likely to break quietly is the boundary between them, because grading a wall hydrant
against a 72" bury it does not have would fail it forever.
"""

from __future__ import annotations

import pytest

from typehaus.checks.mep.plumbing import (exterior_hydrant_protection, hydrant_freeze_depth,
                                          pipe_material_preference)
from typehaus.checks.mep.supply_protection import (backflow_prevention, main_shutoff,
                                                   water_hammer_arrestor)
from typehaus.checks.registry import CheckContext, Preferences
from typehaus.findings import Result
from typehaus.model.mep import PipeAccessory
from typehaus.preferences import load_preferences
from typehaus.resolve import resolve
from _helpers import CATLIN as CATLIN_DIR, check_context, failed_findings, recommendations


@pytest.fixture(scope="module")
def catlin_prefs():
    return load_preferences(CATLIN_DIR)


def _context(plan, model, preferences: Preferences | None = None) -> CheckContext:
    return check_context(plan, model, preferences=preferences)


def _without(plan, tag: str):
    """The Catlin plan with one accessory removed from whichever storey holds it."""
    found = False
    for storey in plan.storeys:
        elements = plan.storey_elements(storey.tag)
        kept = [e for e in elements
                if not (isinstance(e, PipeAccessory) and e.tag == tag)]
        if len(kept) != len(elements):
            plan = plan.with_elements(storey.tag, kept)
            found = True
    assert found, f"fixture regression: the Catlin house has no accessory {tag}"
    return plan


def _resolved(plan):
    model, findings = resolve(plan)
    assert not [f for f in findings if f.severity.value == "error"], findings
    return model


@pytest.fixture(scope="module")
def stripped(catlin_plan):
    """Catlin resolved once with five unrelated accessories gone, one stray and a bare barrel.

    Each test below reads only its own element's finding, so the breaks do not mask each
    other; every one is still an authored edit carried through a real resolve.
    """
    plan = catlin_plan
    stray = plan.by_tag("PA-G-HYD-BFP").model_copy(update={
        "uid": "", "tag": "PA-TEST-BFP-STRAY", "serves": ("FX-TEST-NOPE",)})
    for tag in ("PA-B-MAIN-SHUTOFF", "PA-G-HYD-VB", "PA-M-WASH-WHA-HW",
                "PA-M-DW-WHA-HW", "PA-M-PORCH-HYD-SEAL"):
        plan = _without(plan, tag)
    plan = plan.with_elements("main", (*plan.storey_elements("main"), stray))
    bare = plan.by_tag("PR-S-CW-BALCONY-HYD-CU").model_copy(update={"insulation": None})
    plan = plan.with_elements("second", (
        *(e for e in plan.storey_elements("second") if e.tag != bare.tag), bare))
    return _context(plan, _resolved(plan))


# --- the house as authored -----------------------------------------------------------

def test_the_house_passes_all_three_supply_protection_checks(catlin_plan, catlin_model):
    ctx = _context(catlin_plan, catlin_model)
    for check in (main_shutoff, backflow_prevention, water_hammer_arrestor):
        findings = check(ctx)
        assert findings, f"{check.__name__} evaluated nothing at all"
        assert not failed_findings(findings), [f.message for f in failed_findings(findings)]


def test_no_finding_claims_a_review_it_did_not_do(catlin_plan, catlin_model):
    """No UNKNOWNs left in this family. The whole point of ``PipeAccessory`` was to retire
    ``mep.hydrant_freeze_depth``'s "the model has no valve or backflow-preventer element"."""
    ctx = _context(catlin_plan, catlin_model)
    for check in (main_shutoff, backflow_prevention, water_hammer_arrestor,
                  hydrant_freeze_depth):
        unknown = [f for f in check(ctx) if f.result is Result.UNKNOWN]
        assert not unknown, [f.message for f in unknown]


# --- each check fails when its accessory is gone -------------------------------------

@pytest.mark.slow
def test_a_missing_main_shutoff_fails(stripped):
    findings = main_shutoff(stripped)
    assert len(failed_findings(findings)) == 1
    assert "UPC 606.2" in failed_findings(findings)[0].message


def _with_accessories(plan, model, accessories) -> CheckContext:
    """Catlin's context over a different resolved accessory list, the only thing read."""
    import dataclasses

    return _context(plan, dataclasses.replace(model, pipe_accessories=accessories))


def test_an_inaccessible_main_shutoff_fails_separately(catlin_plan, catlin_model):
    """A missing valve is caught at rough-in; a valve behind the water heater passes
    rough-in and is discovered the night something bursts."""
    import dataclasses

    buried = [dataclasses.replace(a, accessible=False) if a.tag == "PA-B-MAIN-SHUTOFF" else a
              for a in catlin_model.pipe_accessories]
    findings = main_shutoff(_with_accessories(catlin_plan, catlin_model, buried))
    assert len(failed_findings(findings)) == 1
    assert "accessible" in failed_findings(findings)[0].message


def test_two_main_shutoffs_fail_because_the_main_is_singular(catlin_plan, catlin_model):
    import dataclasses

    [main] = [a for a in catlin_model.pipe_accessories if a.tag == "PA-B-MAIN-SHUTOFF"]
    doubled = [*catlin_model.pipe_accessories,
               dataclasses.replace(main, tag="PA-TEST-SECOND-MAIN")]
    findings = main_shutoff(_with_accessories(catlin_plan, catlin_model, doubled))
    assert len(failed_findings(findings)) == 1
    assert "singular" in failed_findings(findings)[0].message


@pytest.mark.slow
def test_a_hydrant_without_its_vacuum_breaker_fails(stripped):
    """Per hydrant, not per house: one breaker protects one hydrant.

    The garage yard hydrant (FX-HYDRANT-Y34SS) is the one family whose thread is bare and
    depends on a real, separately-bought ``PipeAccessory`` — the two wall hydrants carry
    their vacuum breaker integral to the fixture (see the next test) and have no such
    accessory to remove.
    """
    findings = backflow_prevention(stripped)
    failed = [f.element_tags[0] for f in failed_findings(findings)]
    assert [tag for tag in failed if tag.startswith("FX-")] == ["FX-G-HYDRANT"]
    # And the other two hydrants still pass, which is what makes it per-hydrant.
    passed = {f.element_tags[0] for f in findings if f.result is Result.PASS}
    assert {"FX-M-PORCH-HYD", "FX-S-BALCONY-HYD"} <= passed


def test_a_wall_hydrant_needs_no_accessory_for_its_integral_vacuum_breaker(
        catlin_plan, catlin_model):
    """FX-HYDRANT-SD34 (Woodford Model 19) ships its anti-siphon breaker on the faucet body.

    The plan authors no ``PipeAccessory(VACUUM_BREAKER)`` for either wall hydrant — doing so
    would double-bill a part the fixture's own price already includes — so the check has to
    read the fixture *type*'s ``integral_vacuum_breaker`` flag instead of an accessory.
    """
    findings = backflow_prevention(_context(catlin_plan, catlin_model))
    assert not failed_findings(findings), [f.message for f in failed_findings(findings)]
    for tag in ("FX-M-PORCH-HYD", "FX-S-BALCONY-HYD"):
        message = next(f.message for f in findings if f.element_tags[0] == tag)
        assert "integral" in message
        assert "PA-" not in message  # no accessory tag to name — there is none


def test_a_branch_device_is_part_of_the_hydrant_it_protects(catlin_plan, catlin_model):
    """The outlet and the run that feeds it are one connection.

    ``PA-G-HYD-BFP`` sits in the mechanical room rather than at the thread, because what it
    answers is the yard hydrant's *other* opening — the weep at the buried shutoff, which no
    code section names. A check that graded the hose thread alone read the fixture
    identically with and without it, which is the state this test exists to catch.
    """
    def message_for(accessories) -> str:
        findings = backflow_prevention(
            _with_accessories(catlin_plan, catlin_model, accessories))
        return next(f for f in findings if f.element_tags[0] == "FX-G-HYDRANT").message

    protected = message_for(catlin_model.pipe_accessories)
    assert "PA-G-HYD-BFP" in protected
    assert "PR-G-HYDRANT-CW" in protected  # named as the branch, not as a second fixture
    assert "PA-G-HYD-BFP" not in message_for(
        [a for a in catlin_model.pipe_accessories if a.tag != "PA-G-HYD-BFP"])
    # And the wall hydrants, which carry no branch device, say so by omission rather than
    # by reading the same as the one that does.
    porch = next(f for f in backflow_prevention(_context(catlin_plan, catlin_model))
                 if f.element_tags[0] == "FX-M-PORCH-HYD")
    assert "branch" not in porch.message


@pytest.mark.slow
def test_a_backflow_preventer_that_protects_nothing_in_the_model_fails(stripped):
    """``pipe_ref`` is the resolver's business — an accessory with no host run is an
    integrity error and never reaches a check. ``serves`` was nobody's: a tag naming no
    element schedules, prices and installs a device across a connection that is not there.
    """
    failed = [f for f in failed_findings(backflow_prevention(stripped))
              if not f.element_tags[0].startswith("FX-")]
    assert [f.element_tags[0] for f in failed] == ["PA-TEST-BFP-STRAY"]
    assert "FX-TEST-NOPE" in failed[0].message


@pytest.mark.slow
def test_an_arrestor_is_required_per_supply_not_per_appliance(stripped):
    """The washer slams both solenoids shut; arresting only the cold leaves the hot to
    hammer, and a check that counted devices against appliances would call that done."""
    failed = [f for f in failed_findings(water_hammer_arrestor(stripped))
              if "FX-M-LAUNDRY" in f.element_tags]
    assert len(failed) == 1
    assert "hot supply" in failed[0].message


@pytest.mark.slow
def test_the_dishwasher_is_a_quick_closing_valve_too(stripped):
    failed = [f.element_tags[0] for f in failed_findings(water_hammer_arrestor(stripped))]
    assert sorted(failed) == ["APPL-M-DW", "FX-M-LAUNDRY"]  # each once, and nothing else


@pytest.mark.slow
def test_the_checks_are_unknown_on_a_plan_with_no_supply_runs(catlin_plan, catlin_model):
    """A house whose plumbing has not been drawn yet is not a house missing a shutoff (no
    FAIL), nor one without water (no N/A): its fixtures still need supply, so UNKNOWN."""
    from typehaus.model.enums import PipeSystem
    from typehaus.model.mep import PipeRun

    plan = catlin_plan
    for storey in plan.storeys:
        kept = [e for e in plan.storey_elements(storey.tag)
                if not (isinstance(e, PipeRun)
                        and e.system in (PipeSystem.WATER_COLD, PipeSystem.WATER_HOT))]
        plan = plan.with_elements(storey.tag, kept)
    model, _ = resolve(plan)
    ctx = _context(plan, model)
    for check in (main_shutoff, backflow_prevention, water_hammer_arrestor):
        assert [f.result for f in check(ctx)] == [Result.UNKNOWN]


# --- the two hydrant families ---------------------------------------------------------

def test_a_wall_hydrant_is_exempt_from_bury_depth_and_a_yard_hydrant_is_not(
        catlin_plan, catlin_model):
    findings = hydrant_freeze_depth(_context(catlin_plan, catlin_model))
    assert not failed_findings(findings), [f.message for f in failed_findings(findings)]
    by_hydrant: dict[str, list[str]] = {}
    for finding in findings:
        by_hydrant.setdefault(finding.element_tags[0], []).append(finding.message)
    # The yard hydrant is graded on its 72" bury and on the sleeve it rises through.
    garage = " | ".join(by_hydrant["FX-G-HYDRANT"])
    assert "below grade over its whole length" in garage
    assert "SP-G-HYDRANT" in garage
    # The wall hydrants are graded on neither, and say why.
    for tag in ("FX-M-PORCH-HYD", "FX-S-BALCONY-HYD"):
        message = " | ".join(by_hydrant[tag])
        assert "no bury depth to grade" in message
        assert "below grade" not in message


@pytest.mark.slow
def test_removing_the_seal_drops_a_wall_hydrant_back_onto_the_bury_rule(stripped):
    """The PENETRATION_SEAL is the *declaration* that a hydrant is envelope-protected.
    Without it the check has no way to know, and falls back to asking for the frost depth."""
    failed = failed_findings(hydrant_freeze_depth(stripped))
    porch = [f.message for f in failed if "FX-M-PORCH-HYD" in f.element_tags]
    assert any('under the 42" frost depth' in message for message in porch), porch
    # The yard hydrant fails for its own missing vacuum breaker; the sealed one still passes.
    assert {f.element_tags[0] for f in failed} == {"FX-M-PORCH-HYD", "FX-G-HYDRANT"}


@pytest.mark.slow
def test_an_uninsulated_barrel_is_an_advisory_failure(stripped):
    """An advisory, not an ERROR: a bare barrel is a bad detail, not an illegal one."""
    from typehaus.findings import Severity

    findings = exterior_hydrant_protection(stripped)
    failed = failed_findings(findings)
    assert [f.element_tags[0] for f in failed] == ["FX-S-BALCONY-HYD"]
    assert failed[0].severity is Severity.WARN
    assert "thermal bridge" in failed[0].message


# --- the finish rule ------------------------------------------------------------------

def _copper_prefs(base):
    """``base`` with the visible-copper rule restated.

    catlin retired it on 2026-08-21 — see ``test_the_house_no_longer_states_the_rule``
    below — so these two tests state it themselves rather than reading the house's file.
    The rule is what is under test; whether this particular house still wants it is a
    different question, and the test below is the one that asks it.
    """
    import dataclasses

    return dataclasses.replace(
        base, plumbing=dataclasses.replace(
            base.plumbing, visible_basement_material="copper",
            visible_basement_finish="lacquered"))


def _deck_runs(*runs):
    """``_mixed_deck_plan`` (wood bay y 0..12', cast deck y 12'..30') with ``runs`` hung in
    its basement room. Catlin has no cast deck over its basement since decision #112."""
    from _mixed_deck_plan import mixed_deck_plan

    from typehaus.quantities import ft

    plan = mixed_deck_plan()
    site = plan.project.site.model_copy(update={"grade": ft(-1)})
    plan = plan.model_copy(update={"project": plan.project.model_copy(update={"site": site})})
    return plan.with_elements("basement", (*plan.storey_elements("basement"), *runs))


def _trunk(uid, tag, y_ft, **update):
    from typehaus.model.enums import PipeSystem
    from typehaus.model.mep import PipeRun
    from typehaus.quantities import ft, inch, pt

    # 7'-6" over the basement slab: clear under the -13 7/16" bearing seat.
    return PipeRun(uid=uid, tag=tag, system=PipeSystem.WATER_COLD,
                   path=(pt(ft(4), ft(y_ft)), pt(ft(14), ft(y_ft))), diameter=inch(0.75),
                   elevations=(ft(7, 6), ft(7, 6)), material="pex").model_copy(update=update)


def test_a_restated_copper_rule_grades_the_trunks_under_concrete(catlin_prefs):
    """A PEX trunk hung under a cast deck breaks the restated rule; lacquered copper keeps
    it. Catlin's supply is PEX and its deck is wood, so the rule needs this witness."""
    plan = _deck_runs(_trunk("TSTPM00001", "PR-B-CW-PEX", 20),
                      _trunk("TSTPM00002", "PR-B-CW-CU", 24, material="copper",
                             finish="lacquered"),
                      _trunk("TSTPM00003", "PR-B-CW-UNSTATED", 28, material=None))
    findings = pipe_material_preference(
        _context(plan, _resolved(plan), _copper_prefs(catlin_prefs)))
    assert findings, "the rule is stated; the check must grade something"
    assert {f.element_tags[0] for f in recommendations(findings)} == {"PR-B-CW-PEX"}
    # No stated material is a hole in the bill, not a taste.
    assert {f.element_tags[0] for f in failed_findings(findings)} == {"PR-B-CW-UNSTATED"}
    assert {f.element_tags[0] for f in findings} == {
        "PR-B-CW-PEX", "PR-B-CW-CU", "PR-B-CW-UNSTATED"}


def test_the_rule_re_derives_from_what_is_overhead_not_from_a_tag_list(catlin_prefs):
    """The claim preferences.toml made: swap the cast deck for wood joists and the rule
    stops applying by itself. Both halves are proved here — a new PEX trunk under the
    concrete band inherits the rule with nothing authored to say so, and the identical
    trunk under the joisted bay is never asked."""
    plan = _deck_runs(_trunk("TSTPM00001", "PR-B-CW-NEW", 6),
                      _trunk("TSTPM00002", "PR-B-CW-NEW2", 24))
    findings = pipe_material_preference(
        _context(plan, _resolved(plan), _copper_prefs(catlin_prefs)))
    assert "PR-B-CW-NEW2" in [f.element_tags[0] for f in recommendations(findings)]
    assert "PR-B-CW-NEW" not in {f.element_tags[0] for f in findings}


def test_the_house_no_longer_states_the_rule(catlin_plan, catlin_model, catlin_prefs):
    """catlin retired visible_basement_material/-_finish on 2026-08-21 and the check went
    quiet on its own, which is the behaviour ``test_no_rule_no_findings`` pins in the
    abstract. Here it is pinned against the real file: the basement ceiling is drywalled
    end to end now (I-joists over two thirds of it, gypsum over the EPS for IRC R316.4 on
    the rest), so there is no visible supply pipe left to have a rule about."""
    assert catlin_prefs.plumbing.visible_basement_material is None
    assert catlin_prefs.plumbing.visible_basement_finish is None
    assert pipe_material_preference(
        _context(catlin_plan, catlin_model, catlin_prefs)) == []


def test_no_rule_no_findings(catlin_plan, catlin_model):
    """A house that states no preference is not a house getting it wrong."""
    assert pipe_material_preference(_context(catlin_plan, catlin_model)) == []


# --- UPC 606.5 control valves (houses/catlin/notes/supply_isolation_basis.md §3) ---------

def test_a_lavatory_supply_needs_its_own_valve(catlin_plan, catlin_model):
    """Rule 1: a slip-joint supply needs a valve before any tee. Drop the basement lav's cold
    angle stop and the walk meets the bath group's tee first; the WC's stop is not required."""
    from typehaus.checks.mep.fixture_control_valve import fixture_control_valve

    ctx = _context(catlin_plan, catlin_model)
    passing = fixture_control_valve(ctx)
    assert not failed_findings(passing), [f.message for f in failed_findings(passing)]
    assert not any("FX-B-BATH-WC" in f.element_tags for f in passing)  # rule 4: exempt
    # A capped stub teed past the kitchen stop does not hide the trunk's end at the sink.
    assert ("FX-M-KITCH-SINK", "PA-M-KITCH-STOP-CW") in {f.element_tags for f in passing}
    saved = list(catlin_model.pipe_accessories)
    try:
        catlin_model.pipe_accessories[:] = [a for a in saved if a.tag != "PA-B-LAV-TERMINAL-CW"]
        failing = failed_findings(fixture_control_valve(ctx))
    finally:
        catlin_model.pipe_accessories[:] = saved
    assert [f.element_tags[0] for f in failing] == ["FX-B-BATH-LAV"]


def test_a_second_stop_with_no_tee_between_is_redundant(catlin_plan, catlin_model):
    """A copy of a lav stop an inch up its own run isolates the same one fixture."""
    import dataclasses

    from typehaus.checks.advisory.redundant_isolation import redundant_isolation

    ctx = _context(catlin_plan, catlin_model)
    saved = list(catlin_model.pipe_accessories)
    stop = next(a for a in saved if a.tag == "PA-B-LAV-TERMINAL-CW")
    run = next(r for r in catlin_model.pipe_runs if r.tag == stop.pipe_ref)
    twin = dataclasses.replace(stop, tag="PA-TWIN", position=run.path[-2], z_m=run.z_m[-2])
    try:
        catlin_model.pipe_accessories.append(twin)
        flagged = [f for f in redundant_isolation(ctx) if f.result is Result.ADVISORY]
    finally:
        catlin_model.pipe_accessories[:] = saved
    assert any(set(f.element_tags) == {"PA-B-LAV-TERMINAL-CW", "PA-TWIN"} for f in flagged)


def test_the_rule_finds_the_basement_by_its_depth_not_its_tag(catlin_prefs):
    from dataclasses import replace

    plan = _deck_runs(_trunk("TSTPM00001", "PR-B-CW-PEX", 20))
    model = _resolved(plan)
    object.__setattr__(next(s for s in plan.storeys if s.tag == "basement"), "tag", "cellar")
    model.pipe_runs[:] = [replace(r, storey="cellar") for r in model.pipe_runs]
    findings = pipe_material_preference(_context(plan, model, _copper_prefs(catlin_prefs)))
    assert [f.element_tags[0] for f in recommendations(findings)] == ["PR-B-CW-PEX"]
