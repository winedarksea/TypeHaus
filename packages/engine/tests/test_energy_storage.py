"""The ESS rules — R327, NEC 705.12/690, and the advisories — each proved twice.

Every rule runs on ``_ess_house.closet()`` as built *and* with the one thing it looks for
spliced out, since a pass alone would pass just as well if the rule returned ``[]``. Catlin
keeps one smoke test.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from _ess_house import BATTERY_TYPE, INVERTER_TYPE, closet, closet_plan, modules
from _helpers import check_context, failed_findings

from typehaus.checks.advisory.energy_storage import ess_clearance, ess_enclosure
from typehaus.checks.advisory.energy_storage_anticipated import ess_capacity, ess_detection
from typehaus.checks.code.residential.energy_storage import ess_listing, ess_location
from typehaus.checks.mep import pv_installation as pv
from typehaus.checks.mep.interconnection import interconnection_busbar
from typehaus.checks.mep.power_sources import rapid_shutdown, source_ocpd
from typehaus.checks.mep.rapid_shutdown_initiation import rsd_initiation_outdoors
from typehaus.findings import Result
from typehaus.model import Location, Occupancy, WallAttachment, ft, pt
from typehaus.preferences import HouseStandards, Preferences
from typehaus.resolve import resolve

#: A house that is silent is not graded on the advisory rules.
_ASKED = Preferences(standards=HouseStandards(energy_storage=True))
_ADVISORY = (ess_capacity, ess_detection, ess_enclosure, ess_clearance)
_CODE = (ess_listing, ess_location)


def _ctx(**edits):
    plan, model = closet(**edits)
    return check_context(plan, model, preferences=_ASKED)


def _results(findings) -> list:
    return [f.result for f in findings]


def _fail(rule, says: str, **edits):
    [found] = failed_findings(rule(_ctx(**edits)))
    assert says in found.message, found.message
    return found


def _battery(**fields) -> dict:
    return {"types": {BATTERY_TYPE: fields}}


def test_the_closet_as_built_passes_every_rule():
    ctx = _ctx()
    for rule in (*_CODE, *_ADVISORY, interconnection_busbar, rapid_shutdown, source_ocpd,
                 rsd_initiation_outdoors):
        found = rule(ctx)
        assert Result.PASS in _results(found) and not failed_findings(found), rule.__name__
        assert Result.UNKNOWN not in _results(found), rule.__name__


# --- R327 and 2021 R328 ---------------------------------------------------------------

def test_an_unlisted_battery_and_one_in_habitable_space_fail():
    assert _fail(ess_listing, "UL 9540", **_battery(ul_9540_listed=False)).code_ref == "R327.2"
    living = {"RM-ESS": {"occupancy": Occupancy.LIVING}}
    assert _fail(ess_location, "RM-ESS", edit=living).code_ref == "R327.3"


def test_capacity_limits_and_an_undeclared_capacity():
    found = failed_findings(ess_capacity(_ctx(**_battery(storage_kwh=45.0))))
    assert ["one unit to 20 kWh" in found[0].message, "aggregate to 40 kWh" in found[1].message
            ] == [True, True]
    assert {f.code_ref for f in found} == {"2021 IRC R328.5"}
    # Unmodeled capacity must not sum as 0 and look like compliance.
    assert _results(ess_capacity(_ctx(**_battery(storage_kwh=None)))) == [Result.UNKNOWN]


@pytest.mark.parametrize("tag,missing", [("AL-SMOKE", "smoke"), ("AL-HEAT", "heat")])
def test_removing_either_alarm_fails(tag, missing):
    """Smoke is 2021 R328.7's line, heat the owner's standard."""
    _fail(ess_detection, f"no {missing} alarm", drop=(tag,))


# --- the owner's advisories -----------------------------------------------------------

def test_a_plain_gypsum_wall_and_an_unlined_lid_fail_the_enclosure_standard():
    """Same thickness, same studs: the rule reads the resolved layers' gypsum grade."""
    found = _fail(ess_enclosure, 'W-P (0.00" Type X)', partition="PLAIN",
                  edit={"RM-ESS": {"ceiling_lining": ()}})
    assert "ceiling" in found.message


def test_type_x_on_the_far_face_does_not_cover_the_batterys_side():
    """The studs are still bare toward the battery."""
    _fail(ess_enclosure, 'W-P (0.00" Type X)', board_room="RM-MECH")


def test_the_enclosure_reaches_as_far_as_the_separation_zone():
    """The other three walls stand outside the zone; without one the whole room is graded."""
    [found] = ess_enclosure(_ctx())
    assert set(found.element_tags) == {"RM-ESS", "W-P", "CEIL-RM-ESS"}
    [whole] = ess_enclosure(_ctx(**_battery(clearances=())))
    assert {"W-1a", "W-3b", "W-4"} <= set(whole.element_tags)


def test_the_batterys_own_inverter_is_not_an_other_device():
    """36" off, through the partition, and on the battery's circuit: named in the PASS."""
    [found] = ess_clearance(_ctx())
    assert found.result is Result.PASS
    assert "EQ-INV is its own power-conversion equipment" in found.message
    assert "EQ-INV" in found.element_tags


@pytest.mark.parametrize("tag,circuit", [("EQ-INV", "CKT-A"), ("EQ-BATT", None)])
def test_without_a_shared_circuit_the_inverter_is_an_other_device(tag, circuit):
    _fail(ess_clearance, "EQ-INV", edit={tag: {"circuit": circuit}})


@pytest.mark.parametrize("circuit,stands", [("CKT-GRID", False), ("CKT-A", True)])
def test_the_resolver_lets_only_its_own_inverter_into_the_zone(circuit, stands):
    """In the battery's room, 36" off: the same pairing as ``ess_clearance``."""
    plan = closet_plan(edit={"EQ-INV": {"position": pt(ft(5.5), ft(7)), "room": "RM-ESS",
                                        "circuit": circuit}})
    said = [f for f in resolve(plan)[1]
            if f.check_id == "integrity.placeable_required_clearance_conflict"]
    assert bool(said) is stands


def test_a_battery_with_no_required_zone_is_reported():
    _fail(ess_clearance, "declares no REQUIRED clearance zone", **_battery(clearances=()))


# --- the guards -----------------------------------------------------------------------

def test_a_house_that_does_not_ask_owes_only_the_code_rules():
    ctx = check_context(*closet())
    for rule in _ADVISORY:
        [found] = rule(ctx)
        assert found.result is Result.NOT_APPLICABLE and "[standards]" in found.message
    for rule in _CODE:
        assert _results(rule(ctx)) == [Result.PASS]


def test_every_ess_rule_answers_not_applicable_on_a_house_with_no_battery():
    """An empty list would gate the permit item as UNKNOWN, "nobody looked"."""
    ctx = _ctx(drop=("EQ-BATT",))
    for rule in (*_CODE, *_ADVISORY):
        [found] = rule(ctx)
        assert found.result is Result.NOT_APPLICABLE, rule.__name__
        assert "no energy storage system" in found.message, rule.__name__


# --- NEC 705.12, 705.30 ---------------------------------------------------------------

def test_the_backfeed_fits_the_120_percent_allowance():
    """225A x 1.2 = 270A; 200A main + 125% of 33A (8 kW / 240 V, 705.28(A)) = 241.25A."""
    feeder, panel = interconnection_busbar(_ctx())
    assert feeder.result is Result.NOT_APPLICABLE and "705.12(A)" in feeder.code_ref
    assert panel.result is Result.PASS
    assert "41.25A source" in panel.message and "28.75A spare" in panel.message
    assert "met by 705.12(B)(2)(a)" in panel.message


def test_an_oversized_source_fails_and_an_unrated_bus_is_unknown():
    big = {INVERTER_TYPE: {"inverter_kw_continuous": 18.0}}
    _fail(interconnection_busbar, "293.75A over 1.2 x 225A", types=big)
    unrated = {"ED-T-PANEL": {"bus_amps": None}}
    assert _results(interconnection_busbar(_ctx(types=unrated)))[-1] is Result.UNKNOWN


def test_the_source_breaker_floor_and_the_inverters_maximum():
    plan, _ = closet()
    small = [c.model_copy(update={"breaker_amps": 40}) if c.source else c
             for c in plan.library.circuits]
    assert _results(source_ocpd(_ctx(circuits=small)))[0] is Result.FAIL  # 40 < 41.25
    _fail(source_ocpd, "45A maximum OCPD", types={INVERTER_TYPE: {"max_overcurrent_a": 45}})


# --- NEC 690 --------------------------------------------------------------------------

def test_dropping_rsd_from_alternate_modules_fails_on_cold_voc():
    """Two 45 V modules in series are 90 V at the design low, over the 80 V limit."""
    panels = [SimpleNamespace(**{**vars(m), "rsd": i % 2 == 0}) for i, m in enumerate(modules())]
    _fail(rapid_shutdown, "90.0V", panels=panels)


def test_a_module_without_cold_voc_is_unknown_not_a_pass():
    """Rated Voc would pass a pair that is over the limit in January."""
    found = rapid_shutdown(_ctx(panels=modules(rsd=False, voc_cold=None)))
    assert _results(found) == [Result.UNKNOWN]


def test_the_initiator_goes_outdoors():
    [found] = rsd_initiation_outdoors(_ctx())
    assert found.element_tags == ("ED-RSD",)
    indoors = Location(attachment=WallAttachment(wall_ref="W-1b", face="left",
                                                 distance_from_start=ft(5)))
    _fail(rsd_initiation_outdoors, "inside a room", edit={"ED-RSD": {"location": indoors}})
    untyped = {"ED-T-RSD": {"rsd_initiator": False}}
    assert _results(rsd_initiation_outdoors(_ctx(types=untyped))) == [Result.UNKNOWN]
    assert _results(rsd_initiation_outdoors(_ctx(panels=[]))) == [Result.NOT_APPLICABLE]


def _dc_run(material: str):
    return SimpleNamespace(tag="CD-DC", service="power_dc", material=material, storey="main",
                           path=((1.0, 1.0),), from_ref="EQ-INV", to_ref=None)


def _bond(size: str):
    return SimpleNamespace(tag="BC-PV", size=size, material="copper", from_ref="PV-1",
                           to_ref="ED-PANEL")


def test_pv_installation_rules_pass_and_fail_when_spliced():
    """4 x 45 V is under 600 V; 14 A Isc takes #10 copper (25 A OCPD)."""
    built = _ctx(conduits=[_dc_run("emt")], bonds=[_bond("10")])
    for rule in (pv.pv_not_in_bathroom, pv.pv_max_voltage, pv.pv_dc_in_metal, pv.pv_egc_size):
        found = rule(built)
        assert Result.PASS in _results(found) and not failed_findings(found), rule.__name__
    _fail(pv.pv_max_voltage, "600V", panels=modules(voc_cold=160.0))  # 640 V
    _fail(pv.pv_dc_in_metal, "PVC", conduits=[_dc_run("pvc")])
    _fail(pv.pv_egc_size, "#10", bonds=[_bond("12")])
    bath = {"RM-MECH": {"occupancy": Occupancy.BATHROOM}}
    _fail(pv.pv_not_in_bathroom, "EQ-INV", edit=bath)
    unrated = _ctx(panels=modules(isc=None), bonds=[_bond("10")])
    assert _results(pv.pv_egc_size(unrated)) == [Result.UNKNOWN]


@pytest.mark.catlin
def test_catlins_storage_and_pv_rules_have_no_fail(catlin_solar_plan, catlin_solar_model):
    ctx = check_context(catlin_solar_plan, catlin_solar_model, preferences=_ASKED)
    for rule in (*_CODE, *_ADVISORY, interconnection_busbar, rapid_shutdown, source_ocpd,
                 rsd_initiation_outdoors, pv.pv_not_in_bathroom, pv.pv_max_voltage,
                 pv.pv_dc_in_metal, pv.pv_egc_size):
        found = rule(ctx)
        assert Result.PASS in _results(found) and not failed_findings(found), rule.__name__
