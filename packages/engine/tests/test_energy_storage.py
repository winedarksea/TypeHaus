"""The ESS rules — R327, NEC 705.12/690.12, and the advisories — each proved twice.

Same pattern as ``test_supply_protection.py``: a check that passes on a house which already
complies proves almost nothing, since it would pass just as well if it returned ``[]``. So
every rule here runs against the Catlin house as authored *and* against the same house with
the one thing it looks for spliced out — an unlisted battery, a missing alarm, a cleared
``rsd`` flag, an oversized backfeed.

The splice is always the smallest edit that makes the model wrong, because that is what
proves the check is reading the field it claims to read rather than something correlated
with it.
"""

from __future__ import annotations

import pytest
from _helpers import check_context, failed_findings

from typehaus.checks.advisory.energy_storage import ess_clearance, ess_enclosure
from typehaus.checks.advisory.energy_storage_anticipated import ess_capacity, ess_detection
from typehaus.checks.code.mn_residential.energy_storage import ess_listing, ess_location
from typehaus.checks.mep.interconnection import interconnection_busbar
from typehaus.checks.mep.power_sources import rapid_shutdown
from typehaus.checks.registry import CheckContext
from typehaus.findings import Result
from typehaus.model.enums import AlarmKind
from typehaus.preferences import HouseStandards, Preferences

#: Catlin asks for the advisory rules; a house that is silent is not graded on them.
_ASKED = Preferences(standards=HouseStandards(energy_storage=True))


def _context(plan, model=None) -> CheckContext:
    return check_context(plan, model, preferences=_ASKED)


def _unmoved(plan, model) -> CheckContext:
    """An edited plan over the unedited model: only for an edit the rule reads off the plan
    (a product type, a circuit, an alarm) and no resolve stage turns into geometry."""
    return check_context(plan, model, preferences=_ASKED)


def _passes(findings) -> list:
    return [f for f in findings if f.result is Result.PASS]


def _retype_battery(plan, **updates):
    """The Catlin plan with EQ-T-ESS-BATT's product type edited in place."""
    types = tuple(
        item.model_copy(update=updates) if item.tag == "EQ-T-ESS-BATT" else item
        for item in plan.library.equipment_types)
    assert any(t.tag == "EQ-T-ESS-BATT" for t in types), "fixture regression: no battery type"
    library = plan.library.model_copy(update={"equipment_types": types})
    return plan.model_copy(update={"library": library})


def _recircuit(plan, tag: str, circuit):
    """The Catlin plan with one placed element's ``circuit`` edited in place."""
    found = False
    for storey in plan.storeys:
        elements = plan.storey_elements(storey.tag)
        edited = [e.model_copy(update={"circuit": circuit}) if e.tag == tag else e
                  for e in elements]
        if any(e.tag == tag for e in elements):
            plan = plan.with_elements(storey.tag, edited)
            found = True
    assert found, f"fixture regression: the Catlin house has no {tag}"
    return plan


def _without_alarm(plan, tag: str):
    found = False
    for storey in plan.storeys:
        elements = plan.storey_elements(storey.tag)
        kept = [e for e in elements
                if not (e.element_kind == "Alarm" and e.tag == tag)]
        if len(kept) != len(elements):
            plan = plan.with_elements(storey.tag, kept)
            found = True
    assert found, f"fixture regression: the Catlin house has no alarm {tag}"
    return plan


# --- R327.2 listing -------------------------------------------------------------------

def test_battery_declares_its_ul_9540_listing(catlin_plan, catlin_model):
    findings = ess_listing(_context(catlin_plan, catlin_model))
    assert findings and not failed_findings(findings)
    assert any("EQ-B-ESS-BATT" in f.message and "UL 9540" in f.message for f in findings)
    assert all(f.code_ref == "R327.2" for f in findings)


def test_an_undeclared_listing_fails(catlin_plan, catlin_model):
    """False means "this model does not state that the unit is listed" — which is exactly
    the finding a plan reviewer needs, not a gap the check papers over."""
    plan = _retype_battery(catlin_plan, ul_9540_listed=False)
    fails = failed_findings(ess_listing(_unmoved(plan, catlin_model)))
    assert len(fails) == 1 and "EQ-B-ESS-BATT" in fails[0].message


# --- R327.3 location ------------------------------------------------------------------

def test_the_battery_is_not_in_habitable_space(catlin_plan, catlin_model):
    findings = ess_location(_context(catlin_plan, catlin_model))
    assert [f.result for f in findings] == [Result.PASS]
    assert findings[0].code_ref == "R327.3" and "RM-B-ESS" in findings[0].message


# --- 2021 R328.5 energy ratings (advisory: not in the adopted 2018 book) ---------------

def test_capacity_is_within_both_the_unit_and_the_aggregate_limit(catlin_plan, catlin_model):
    findings = ess_capacity(_context(catlin_plan, catlin_model))
    assert not failed_findings(findings)
    assert any("14.3 kWh indoor aggregate" in f.message for f in findings)
    assert all(f.code_ref == "2021 IRC R328.5" for f in findings)


def test_an_oversized_unit_fails_the_per_unit_limit(catlin_plan, catlin_model):
    plan = _retype_battery(catlin_plan, storage_kwh=25.0)
    fails = failed_findings(ess_capacity(_unmoved(plan, catlin_model)))
    assert any("R328.5 limits one unit to 20 kWh" in f.message for f in fails)


def test_an_undeclared_capacity_is_unknown_not_zero(catlin_plan, catlin_model):
    """A battery with no ``storage_kwh`` must not silently contribute 0 to the aggregate:
    that would make an unmodeled bank look like compliance."""
    plan = _retype_battery(catlin_plan, storage_kwh=None)
    findings = ess_capacity(_unmoved(plan, catlin_model))
    assert [f.result for f in findings] == [Result.UNKNOWN]


# --- 2021 R328.7 fire detection (advisory) ---------------------------------------------

def test_the_ess_room_has_both_smoke_and_heat_coverage(catlin_plan, catlin_model):
    findings = ess_detection(_context(catlin_plan, catlin_model))
    assert not failed_findings(findings)
    assert {"smoke", "heat"} <= {word for f in findings for word in f.message.split()}


@pytest.mark.parametrize("tag,missing", [("AL-B-ESS-SMOKE", "smoke"),
                                         ("AL-B-ESS-HEAT", "heat")])
def test_removing_either_alarm_fails(catlin_plan, catlin_model, tag, missing):
    """Both, not either: smoke is 2021 R328.7's line, heat the owner's closet standard
    (R328.7 asks heat only where a smoke alarm's listing bars one)."""
    plan = _without_alarm(catlin_plan, tag)
    fails = failed_findings(ess_detection(_unmoved(plan, catlin_model)))
    assert len(fails) == 1 and f"no {missing} alarm" in fails[0].message


# --- NEC 705.12 interconnection -------------------------------------------------------

def test_the_backfeed_fits_the_120_percent_allowance(catlin_plan, catlin_model):
    """225A bus x 1.2 = 270A allowed; 200A main + 125% of the 8 kW inverter's 33.3A output
    (33.3A rounds to 33A, 41.25A, 705.28(A)) = 241.25A, 28.75A spare."""
    findings = interconnection_busbar(_context(catlin_plan, catlin_model))
    # 705.12(A) earns N/A: CKT-ESS-GRID lands on a bus at slot 51.
    assert [f.result for f in findings if f.result is Result.NOT_APPLICABLE] == [
        Result.NOT_APPLICABLE] and "705.12(A)" in (findings[0].code_ref or "")
    findings = [f for f in findings if f.result is not Result.NOT_APPLICABLE]
    assert len(findings) == 1 and findings[0].result is Result.PASS
    assert "41.25A source" in findings[0].message and "28.75A spare" in findings[0].message
    assert "met by 705.12(B)(2)(a)" in findings[0].message  # slots 51/53: the last row


def test_an_oversized_source_fails(catlin_plan, catlin_model):
    """The ceiling on this bus is 70A of source. An 18 kW inverter puts 125% of 75A = 93.75A
    on it, and the check says by how much rather than only that it is over."""
    types = tuple(t.model_copy(update={"inverter_kw_continuous": 18.0})
                  if getattr(t, "inverter_kw_continuous", None) else t
                  for t in catlin_plan.library.equipment_types)
    library = catlin_plan.library.model_copy(update={"equipment_types": types})
    plan = catlin_plan.model_copy(update={"library": library})
    fails = failed_findings(interconnection_busbar(_unmoved(plan, catlin_model)))
    assert len(fails) == 1 and "293.75A over 1.2 x 225A" in fails[0].message


def test_a_panel_without_a_bus_rating_is_unknown(catlin_plan, catlin_model):
    """Not a pass. "We do not know the bus" and "the bus is big enough" are different
    answers, and only one of them is safe to print under a code citation."""
    types = tuple(t.model_copy(update={"bus_amps": None}) if t.tag == "ED-T-PANEL" else t
                  for t in catlin_plan.library.electrical_device_types)
    library = catlin_plan.library.model_copy(update={"electrical_device_types": types})
    plan = catlin_plan.model_copy(update={"library": library})
    findings = interconnection_busbar(_unmoved(plan, catlin_model))
    assert [f.result for f in findings if f.result is not Result.NOT_APPLICABLE] == [
        Result.UNKNOWN]


# --- NEC 690.12 rapid shutdown --------------------------------------------------------

def test_every_module_carries_a_shutdown_device(catlin_plan, catlin_model):
    findings = rapid_shutdown(_context(catlin_plan, catlin_model))
    assert len(findings) == 2  # one per string
    assert all(f.result is Result.PASS for f in findings)
    assert all("all 9 modules" in f.message for f in findings)


def test_dropping_rsd_from_alternate_modules_fails_on_cold_voc(catlin_model):
    """The "every other module" option plans/TODO.md hoped for, tested rather than assumed:
    two Aptos modules sum to 85.3V at the -30 degC design low, over the 80V limit."""
    from dataclasses import replace

    panels = [replace(p, rsd=(index % 2 == 0))
              for string in ("STR-E", "STR-W")
              for index, p in enumerate(sorted(
                  (p for p in catlin_model.solar_panels if p.string == string),
                  key=lambda p: p.tag))]
    model = catlin_model
    original = list(model.solar_panels)
    model.solar_panels[:] = panels
    try:
        fails = failed_findings(rapid_shutdown(_context(model.plan, model)))
        assert fails and all("over the 80V limit" in f.message for f in fails)
        assert any("85.3V" in f.message for f in fails)
    finally:
        model.solar_panels[:] = original


def test_a_module_without_cold_voc_is_unknown_not_a_pass(catlin_model):
    """``voc_cold`` is the only voltage this rule may read. Rated Voc would put a pair at
    75.3V and pass it — legal in July, not in January."""
    from dataclasses import replace

    original = list(catlin_model.solar_panels)
    catlin_model.solar_panels[:] = [replace(p, rsd=False, voc_cold=None) for p in original]
    try:
        findings = rapid_shutdown(_context(catlin_model.plan, catlin_model))
        assert findings and all(f.result is Result.UNKNOWN for f in findings)
    finally:
        catlin_model.solar_panels[:] = original


# --- the advisories -------------------------------------------------------------------

def test_the_closet_meets_the_owners_type_x_standard(catlin_plan, catlin_model):
    findings = ess_enclosure(_context(catlin_plan, catlin_model))
    assert len(findings) == 1 and findings[0].result is Result.PASS


@pytest.fixture(scope="module")
def unprotected(catlin_plan):
    """Catlin resolved once with three unrelated breaks: W-B-ESS-S's Type X swap off, the
    closet's Type X lid off, and the battery's clearance zone gone. Each lands in resolved
    geometry, so each needs a real resolve; no rule reads more than its own."""
    edits = {"W-B-ESS-S": {"layer_materials": ()}, "RM-B-ESS": {"ceiling_lining": ()}}
    plan, found = _retype_battery(catlin_plan, clearances=()), set()
    for storey in plan.storeys:
        elements = plan.storey_elements(storey.tag)
        if tags := edits.keys() & {e.tag for e in elements}:
            found |= tags
            plan = plan.with_elements(storey.tag, [
                e.model_copy(update=edits.get(e.tag, {})) for e in elements])
    assert found == set(edits), "fixture regression: the ESS closet lost an element"
    return _context(plan)


@pytest.mark.slow
def test_a_plain_gypsum_wall_and_lid_both_fail_the_enclosure_standard(unprotected):
    """Same assembly, same thickness, same studs: the advisory has to notice, because it
    reads the RESOLVED layers' declared gypsum grade. The owner's box includes the lid."""
    fails = failed_findings(ess_enclosure(unprotected))
    assert len(fails) == 1 and "W-B-ESS-S (0.00\" Type X)" in fails[0].message
    assert "CEIL-RM-B-ESS" in fails[0].message


def test_nothing_stands_in_the_batterys_separation_zone(catlin_plan, catlin_model):
    findings = ess_clearance(_context(catlin_plan, catlin_model))
    assert len(findings) == 1 and findings[0].result is Result.PASS


def test_the_batterys_own_inverter_is_not_an_other_device(catlin_plan, catlin_model):
    """EQ-B-ESS-INV stands 18 1/4" from EQ-B-ESS-BATT — half the separation the owner's rule
    asks of an *other* device, and deliberately so: a 12kPV and the pack it charges are one
    listed ESS, and the DC run between them is the highest-amperage circuit in the house.
    The exemption is named in the PASS message rather than applied silently."""
    findings = ess_clearance(_context(catlin_plan, catlin_model))
    assert len(findings) == 1 and findings[0].result is Result.PASS
    assert "EQ-B-ESS-INV is its own power-conversion equipment" in findings[0].message
    assert "EQ-B-ESS-INV" in findings[0].element_tags


def test_an_inverter_on_a_foreign_circuit_is_an_other_device(catlin_plan, catlin_model):
    """The smallest edit that makes the model wrong: move EQ-B-ESS-INV onto some other
    circuit and it stops being the battery's own power-conversion equipment. Nothing about
    the geometry changes, so this proves the exemption reads the authored link and not the
    inverter's kind, its tag or its distance."""
    plan = _recircuit(catlin_plan, "EQ-B-ESS-INV", "CKT-RC-BASEMENT")
    fails = failed_findings(ess_clearance(_unmoved(plan, catlin_model)))
    assert len(fails) == 1 and "EQ-B-ESS-INV" in fails[0].message


def test_a_battery_with_no_circuit_exempts_nothing(catlin_plan, catlin_model):
    """A battery that names no circuit has no declared pairing, so the exemption cannot
    fire — an unauthored link must never be inferred from the inverter alone."""
    plan = _recircuit(catlin_plan, "EQ-B-ESS-BATT", None)
    fails = failed_findings(ess_clearance(_unmoved(plan, catlin_model)))
    assert len(fails) == 1 and "EQ-B-ESS-INV" in fails[0].message


@pytest.mark.slow
def test_a_battery_with_no_required_zone_is_reported(unprotected):
    fails = failed_findings(ess_clearance(unprotected))
    assert len(fails) == 1 and "declares no REQUIRED clearance zone" in fails[0].message


# --- the guard ------------------------------------------------------------------------

def test_a_house_that_does_not_ask_owes_only_the_code_rules(catlin_plan, catlin_model):
    ctx = check_context(catlin_plan, catlin_model)
    for rule in (ess_capacity, ess_detection, ess_enclosure, ess_clearance):
        [found] = rule(ctx)
        assert found.result is Result.NOT_APPLICABLE and "[standards]" in found.message
    for rule in (ess_listing, ess_location):
        assert {f.result for f in rule(ctx)} == {Result.PASS}


@pytest.mark.slow
def test_every_ess_rule_answers_not_applicable_on_a_house_with_no_battery(catlin_plan):
    """A house with no ESS is not a house failing the ESS rules — and it is not a house
    that *could not be evaluated* for them either.

    A permit item with no matched findings resolves to UNKNOWN, so "there is no battery
    here" and "nobody looked" would be the same answer if these five rules returned
    nothing. Each rule says the absence out loud instead, and the item gates.
    """
    plan = catlin_plan
    for storey in plan.storeys:
        kept = [e for e in plan.storey_elements(storey.tag)
                if not (e.element_kind == "Equipment"
                        and getattr(getattr(e, "kind", None), "value", None) == "battery")]
        plan = plan.with_elements(storey.tag, kept)
    ctx = _context(plan)
    for rule in (ess_listing, ess_location, ess_capacity, ess_detection, ess_enclosure,
                 ess_clearance):
        findings = rule(ctx)
        assert len(findings) == 1, rule.__name__
        assert findings[0].result is Result.NOT_APPLICABLE, rule.__name__
        assert "no energy storage system" in findings[0].message, rule.__name__


def test_the_alarm_kinds_the_detection_rule_looks_for_exist():
    """A guard on the enum this rule reads: renaming either member would turn the R328.7
    check into one that can never pass, silently."""
    assert AlarmKind.SMOKE and AlarmKind.HEAT and AlarmKind.COMBO


# --- NEC 690.12(C)(1)(b): a dwelling's initiation device is outdoors -------------------

def test_the_initiator_is_outdoors(catlin_plan, catlin_model):
    from typehaus.checks.mep.rapid_shutdown_initiation import rsd_initiation_outdoors

    [f] = rsd_initiation_outdoors(_context(catlin_plan, catlin_model))
    assert f.result is Result.PASS and f.element_tags == ("ED-M-RSD-INIT",)


def test_an_indoor_initiator_fails_and_an_untyped_one_is_unknown(
        catlin_plan, catlin_model, monkeypatch):
    from typehaus.checks.mep import rapid_shutdown_initiation as mod

    monkeypatch.setattr(mod, "room_owning", lambda *args: object())
    assert [f.result for f in mod.rsd_initiation_outdoors(
        _context(catlin_plan, catlin_model))] == [Result.FAIL]
    types = tuple(t.model_copy(update={"rsd_initiator": False}) for t in
                  catlin_plan.library.electrical_device_types)
    plan = catlin_plan.model_copy(update={
        "library": catlin_plan.library.model_copy(update={"electrical_device_types": types})})
    assert [f.result for f in mod.rsd_initiation_outdoors(
        _context(plan, catlin_model))] == [Result.UNKNOWN]


# --- NEC 705.30(B), 690.7, 690.4(D), 690.31(D)(1), 690.45 ------------------------------

def test_the_source_breaker_meets_the_705_30_floor(catlin_plan, catlin_model):
    from typehaus.checks.mep.power_sources import source_ocpd

    results = [f.result for f in source_ocpd(_context(catlin_plan, catlin_model))]
    assert results == [Result.PASS, Result.PASS]  # floor; #6 Cu at 60 C and EG4's 63 A max
    circuits = tuple(c.model_copy(update={"breaker_amps": 40}) if c.source else c
                     for c in catlin_plan.library.circuits)
    plan = catlin_plan.model_copy(update={
        "library": catlin_plan.library.model_copy(update={"circuits": circuits})})
    assert source_ocpd(_context(plan, catlin_model))[0].result is Result.FAIL  # 40 < 41.25


def test_pv_installation_rules_pass_on_catlin_and_fail_when_spliced(catlin_plan, catlin_model):
    from dataclasses import replace

    from typehaus.checks.mep import pv_installation as mod

    ctx = _context(catlin_plan, catlin_model)
    for rule in (mod.pv_not_in_bathroom, mod.pv_max_voltage, mod.pv_dc_in_metal,
                 mod.pv_egc_size):
        assert _passes(rule(ctx)) and not failed_findings(rule(ctx)), rule.__name__
    panels, conduits = list(catlin_model.solar_panels), list(catlin_model.conduits)
    try:
        catlin_model.solar_panels[:] = [replace(p, voc_cold=70.0) for p in panels]
        assert failed_findings(mod.pv_max_voltage(ctx))  # 9 x 70 = 630 V over 600
        catlin_model.solar_panels[:] = [replace(p, isc=None) for p in panels]
        assert [f.result for f in mod.pv_egc_size(ctx)] == [Result.UNKNOWN]
        catlin_model.conduits[:] = [replace(c, material="pvc") if c.service == "power_dc" else c
                                    for c in conduits]
        assert failed_findings(mod.pv_dc_in_metal(ctx))
    finally:
        catlin_model.solar_panels[:] = panels
        catlin_model.conduits[:] = conduits


def test_a_small_pv_egc_fails_and_a_bathroom_inverter_fails(catlin_plan, catlin_model,
                                                             monkeypatch):
    from dataclasses import replace

    from typehaus.checks.mep import pv_installation as mod

    g = catlin_model.grounding
    bonds = list(g.bonds)
    try:
        g.bonds[:] = [replace(b, size="12", material="copper") if b.tag == "BC-B-PV-TAIL" else b
                      for b in bonds]
        assert [f.element_tags for f in failed_findings(mod.pv_egc_size(_context(catlin_plan,
                catlin_model)))] == [("BC-B-PV-TAIL",)]  # #12 Cu under #10 for 25 A
    finally:
        g.bonds[:] = bonds
    room = type("R", (), {"tag": "RM-X", "occupancy": "bathroom"})()
    monkeypatch.setattr(mod, "room_owning", lambda *args: room)
    assert failed_findings(mod.pv_not_in_bathroom(_context(catlin_plan, catlin_model)))
