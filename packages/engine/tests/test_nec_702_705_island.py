"""Articles 702, 705 Parts I-III and 625.46-625.52 as printed 2026: numbering pins, the
standby-capacity advisory and the ESS shutdown (``_ess_house.closet``).
See ``docs/code-notes/nec-2026-paraphrase-702-705-island.md``."""

from __future__ import annotations

import pytest
from _ess_house import BATTERY_TYPE, INVERTER_TYPE, closet
from _helpers import check_context

from typehaus.checks.mep.electrical_evse import evse_circuit
from typehaus.checks.mep.ess_shutdown import ess_emergency_shutdown
from typehaus.checks.mep.standby_capacity import standby_capacity
from typehaus.findings import Result
from typehaus.model.nec import NEC
from typehaus.quantities import inch

_PRINTED = {
    "STANDBY_FULL_LOAD": "702.4(A)(2)(a)", "STANDBY_MULTIMODE": "702.4(A)(3)",
    "STANDBY_TRANSFER": "702.5(A)", "STANDBY_PARALLEL": "702.5(D)", "STANDBY_SIGNALS": "702.6",
    "STANDBY_SIGN": "702.7(A)(1)", "STANDBY_GROUNDING_SIGN": "702.7(B)",
    "INTERACTIVE_LISTING": "705.2", "GFPE_SOURCES": "705.32", "LOSS_OF_PRIMARY": "705.40",
    "UNBALANCED": "705.45", "MICROGRID_CONNECTIONS": "705.60", "MICROGRID_INTERCONNECT": "705.70",
    "MICROGRID_CONTROL": "705.76", "ISLAND_CAPACITY": "705.80", "ISLAND_VOLTAGE": "705.81",
    "EVSE_LOSS_OF_PRIMARY": "625.46", "EVSE_INTERACTIVE": "625.48", "EVSE_ISLAND": "625.49",
    "EVSE_COUPLING_HEIGHT": "625.50", "EVSE_VENTILATION": "625.52",
    "INTERCONNECTION_CENTER_FED": "705.12(B)(4)", "INTERCONNECTION_FEED_THROUGH": "705.12(B)(5)",
    "INTERCONNECTION_ENGINEERED": "705.12(B)(6)",
}


@pytest.mark.parametrize(("name", "section"), sorted(_PRINTED.items()))
def test_section_numbers_match_the_printed_code(name, section):
    assert getattr(NEC, name) == section


def _ctx(inverter: dict | None = None, **types):
    """The ESS closet with its inverter type (and any other, by tag) edited."""
    edited = {tag: f for tag, f in {INVERTER_TYPE: inverter or {}, **types}.items() if f}
    # No edit reuses the closet's one resolve.
    return check_context(*closet(**({"types": edited} if edited else {})))


def _standby(**inverter):
    return standby_capacity(_ctx(inverter))


def test_the_inverter_covers_the_backup_panel_and_pcs_is_export_only():
    found = _standby(pcs_functions=("export_limiting",))
    assert [f.result for f in found] == [Result.PASS, Result.NOT_APPLICABLE, Result.UNKNOWN]
    assert "include no overload control" in found[1].message
    assert "3,100 VA" in found[0].message and "CKT-PUMP" in found[0].message
    assert "702.6" in found[2].message


def test_702_6_passes_with_every_signal_published():
    signals = ("malfunction_visual", "malfunction_audible", "carrying_load_visual",
               "carrying_load_audible")
    assert _standby(standby_signals=signals)[-1].result is Result.PASS


def test_a_small_inverter_is_unknown_then_fails():
    # 2 kW: under the 3,100 VA all circuits draw, over the 1,200 VA largest -> only a PCS can.
    mid = _standby(inverter_kw_continuous=2.0)
    assert mid[0].result is Result.UNKNOWN and "702.4(A)(3)" in mid[0].message
    assert _standby(inverter_kw_continuous=1.0)[0].result is Result.FAIL
    # Declared not PCS-listed: (A)(3) falls away, the capacity finding stands alone.
    assert [f.result for f in _standby(pcs_listed=False)][:2] == [Result.PASS,
                                                                  Result.NOT_APPLICABLE]
    on = _standby(pcs_functions=("overload_control",))
    assert [f.result for f in on][:2] == [Result.PASS, Result.UNKNOWN]  # setting, reconnection


# --- lane F: the ESS shutdown, and 625.50 ----------------------------------------------

def test_ess_shutdown_reads_the_inverters_rsd_scope():
    results = [f.result for f in ess_emergency_shutdown(_ctx())]
    # 706.15(B), 480.7(A)/(B), and 706.15(D): the pack's breaker is not stated to open both
    # conductors and no disconnect is drawn beside it.
    assert results == [Result.PASS, Result.NOT_APPLICABLE, Result.PASS, Result.UNKNOWN]
    stated = _ctx(**{BATTERY_TYPE: {"battery_disconnect_all_ungrounded": True}})
    assert ess_emergency_shutdown(stated)[-1].result is Result.PASS
    pv_only = _ctx({"rsd_shutdown_scope": ("pv_array",)})
    assert ess_emergency_shutdown(pv_only)[0].result is Result.FAIL


def test_evse_connector_under_18_in_indoors_fails():
    ctx = _ctx(**{"APPL-T-EVSE": {"connector_holster_height": inch(12)}})
    [found] = [f for f in evse_circuit(ctx) if "625.50" in f.code_ref]
    assert found.result is Result.FAIL and "12 in." in found.message


@pytest.mark.catlin
def test_catlins_island_rules_have_no_fail(catlin_solar_plan, catlin_solar_model):
    ctx = check_context(catlin_solar_plan, catlin_solar_model)
    for rule in (standby_capacity, ess_emergency_shutdown):
        found = [f.result for f in rule(ctx)]
        assert Result.PASS in found and Result.FAIL not in found, rule.__name__
