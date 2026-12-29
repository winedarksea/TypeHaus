"""The backup-microgrid arithmetic — and the one invariant it rests on.

``takeoff/backup_calc.py`` exists to answer "does this system carry the house", and the
answer is only worth having if it cannot flatter itself. So most tests here are about the
shape of the answer: an unauthored duty cycle is an unknown contributor and never a zero, a
missing rating leaves the verdict UNKNOWN rather than optimistic, and a house with no ESS
gets ``modeled: False``. Those run on ``_ess_house``, whose figures are worked below.

By hand, the small house (10 kWh nameplate, 90% depth, inverter 50 W idle at 90%):
always-on 100 + 60 = 160 W, battery side 160/0.9 + 50 = 227.8 W, so 9.0 kWh lasts 39.5 h.
48 h of it is 10.93 kWh: 5 kW x 3.0 = 15 kWh sustains, x 1.5 = 7.5 kWh (December) does not.
Surplus 15 - 227.8 x 24/1000 = 9.53 kWh over 450/0.9 = 500 W: 19.1 h. Peak 3,100 VA; the pump's
3 x 1,200 start governs at 3,600 + 3,100 - 1,200 = 5,500 VA.

The Catlin numbers, in the ``catlin`` tier, are pinned against the hand-worked oracle in
``houses/catlin/notes/backup_power.md``.
"""

from __future__ import annotations

import pytest
from _ess_house import INVERTER_TYPE, backup_house, edited, retyped
from _helpers import CATLIN

from typehaus.preferences import MepPreferences, Preferences, load_preferences
from typehaus.takeoff.backup_calc import DEPTH_OF_DISCHARGE, backup_runtime_summary


def _yields(summer=3.0, december=1.5):
    return Preferences(mep=MepPreferences(pv_strong_day_kwh_per_kw=summer,
                                          pv_december_day_kwh_per_kw=december))


@pytest.fixture(scope="module")
def house_summary():
    return backup_runtime_summary(backup_house(), _yields())


# --- the shape of the answer ----------------------------------------------------------

def test_a_house_with_no_ess_reports_not_modeled():
    model = backup_house(circuits=(), equipment=False)
    assert backup_runtime_summary(model) == {"modeled": False}


def test_the_summary_says_it_is_an_estimate(house_summary):
    assert house_summary["modeled"] is True and house_summary["estimate"] is True


def test_the_small_house_figures_match_the_hand_arithmetic(house_summary):
    autonomy = house_summary["autonomy"]
    assert autonomy["nameplate_kwh"] == 10.0
    assert autonomy["depth_of_discharge"] == DEPTH_OF_DISCHARGE
    assert autonomy["usable_kwh"] == pytest.approx(10.0 * DEPTH_OF_DISCHARGE)
    assert house_summary["tiers"]["always_on"]["average_w"] == pytest.approx(160.0)
    assert autonomy["battery_w_always_on"] == pytest.approx(227.8, abs=0.1)
    assert autonomy["hours_always_on_only"] == pytest.approx(39.5, abs=0.1)
    summer, winter = house_summary["cycle_48h"], house_summary["cycle_48h_winter"]
    assert summer["two_day_load_kwh_always_on"] == pytest.approx(10.93, abs=0.01)
    assert summer["sustains_always_on"] and not winter["sustains_always_on"]
    assert summer["surplus_kwh"] == pytest.approx(9.53, abs=0.02)
    assert summer["surplus_hours"] == pytest.approx(19.1, abs=0.1)
    peak = house_summary["peak"]
    assert (peak["simultaneous_va"], peak["surge_va"], peak["surge_circuit"]) == (
        3100, 5500, "CKT-PUMP")
    assert peak["within_continuous"] is True and peak["within_surge"] is True
    assert house_summary["verdict"].startswith("a strong December day")


def test_the_darkness_bridge_is_a_day_and_the_longest_night_of_always_on(house_summary):
    """At 44.9 N the solstice night is 15.22 h, so 39.22 h x 227.8 W = 8.93 kWh of 9.0."""
    bridge = house_summary["darkness_bridge"]
    assert bridge["longest_night_h"] == pytest.approx(15.22, abs=0.01)
    assert bridge["bridge_hours"] == pytest.approx(39.22, abs=0.01)
    assert bridge["required_kwh"] == pytest.approx(8.93, abs=0.01)
    assert bridge["bridges"] is True
    short = backup_runtime_summary(
        backup_house(types=retyped("EQ-T-BATT", storage_kwh=9.0)), _yields())
    assert short["darkness_bridge"]["bridges"] is False  # 8.1 kWh usable


# --- the invariant: unknown, never zero -----------------------------------------------

def test_a_circuit_without_a_duty_cycle_is_an_unknown_contributor(house_summary):
    """A silent zero would make the array look like it carries a house it does not carry."""
    result = backup_runtime_summary(backup_house(circuits=edited("CKT-A", duty_cycle=None)))
    tier = result["tiers"]["always_on"]
    assert tier["unknown_duty_cycle"] == ["CKT-A"]
    assert tier["complete"] is False and result["complete"] is False
    # The row is present and its average is None — not 0.0, which would sum silently.
    row = next(r for r in tier["circuits"] if r["circuit"] == "CKT-A")
    assert row["average_w"] is None and row["connected_va"] == 1000
    assert tier["average_w"] < house_summary["tiers"]["always_on"]["average_w"]
    assert result["verdict"].startswith("UNKNOWN")
    assert "floor, not a total" in result["verdict"]


def test_a_battery_with_no_declared_capacity_is_listed_not_assumed():
    result = backup_runtime_summary(backup_house(types=retyped("EQ-T-BATT", storage_kwh=None)))
    assert result["batteries_without_capacity"] == ["EQ-BATT"]
    assert result["autonomy"]["hours_always_on_only"] is None  # not 0.0, and not infinity
    assert result["complete"] is False


def test_an_inverter_without_idle_or_efficiency_is_unknown_not_free():
    result = backup_runtime_summary(backup_house(
        types=retyped(INVERTER_TYPE, inverter_idle_w=None)))
    assert result["inverter_unknown"] == ["EQ-INV.idle_w"]
    assert result["verdict"].startswith("UNKNOWN")


def test_zero_storage_sustains_nothing():
    """However big the array, a PV-only backup port has no dark day to buffer."""
    result = backup_runtime_summary(
        backup_house(types=retyped("EQ-T-BATT", storage_kwh=0.0)), _yields(summer=50.0))
    assert result["cycle_48h"]["sustains_always_on"] is False
    assert result["darkness_bridge"]["bridges"] is False
    assert result["verdict"].startswith("no usable storage")


def test_the_surplus_tier_is_excluded_from_autonomy(house_summary):
    """Doubling the surplus duty moves the surplus figures and nothing the battery is
    graded on."""
    heavier = backup_runtime_summary(backup_house(circuits=edited("CKT-SUR", duty_cycle=1.0)),
                                     _yields())
    for key in ("autonomy", "darkness_bridge"):
        for field in ("hours_always_on_only", "battery_w_always_on", "required_kwh"):
            if field in house_summary[key]:
                assert heavier[key][field] == house_summary[key][field]
    assert heavier["cycle_48h"]["surplus_hours"] < house_summary["cycle_48h"]["surplus_hours"]
    assert "hours_all_tiers" not in house_summary["autonomy"]


def test_shed_poe_ports_come_off_the_backup_average():
    """13.2 W over the 88% supply = 15.0 W off CKT-A's 100 W; an unrated tag saves nothing."""
    result = backup_runtime_summary(backup_house(
        circuits=edited("CKT-A", backup_shed_poe=("ED-CAM",))))
    row = next(r for r in result["tiers"]["always_on"]["circuits"] if r["circuit"] == "CKT-A")
    assert row["shed_w"] == pytest.approx(15.0, abs=0.1) and row["shed_unrated"] == []
    assert row["average_w"] == pytest.approx(100 - 15.0, abs=0.1)
    result = backup_runtime_summary(backup_house(
        circuits=edited("CKT-A", backup_shed_poe=("ED-NONE",))))
    row = next(r for r in result["tiers"]["always_on"]["circuits"] if r["circuit"] == "CKT-A")
    assert row["shed_unrated"] == ["ED-NONE"] and row["average_w"] == 100.0


def test_an_authored_start_governs_the_surge():
    """Surge = the worst single start plus every other circuit running."""
    peak = backup_runtime_summary(
        backup_house(circuits=edited("CKT-A", start_va=12000.0)))["peak"]
    assert peak["surge_circuit"] == "CKT-A"
    assert peak["surge_va"] == pytest.approx(12000 + 3100 - 1000, abs=1)


def test_solar_input_scales_the_verdict(house_summary):
    """At 3.0 kWh/kW in December too, both seasons carry the 48 h; at 2.0 in summer, 10 kWh
    does not (10.93)."""
    model = backup_house()
    sunny = backup_runtime_summary(model, _yields(december=3.0))
    assert sunny["cycle_48h_winter"]["sustains_always_on"] is True
    assert sunny["verdict"].startswith("sufficient")
    dull = backup_runtime_summary(model, _yields(summer=2.0))
    assert dull["cycle_48h"]["sustains_always_on"] is False
    assert "add array, not battery" in dull["verdict"]
    assert backup_runtime_summary(model)["verdict"] == (
        f"{house_summary['verdict']}; on a default solar yield, 3 kWh per kW on a strong summer "
        "day and 1.5 in December, not this site's own")


# --- the Catlin sizing decision -------------------------------------------------------

@pytest.fixture(scope="module")
def summary(request):
    return backup_runtime_summary(request.getfixturevalue("catlin_solar_model_ro"),
                                  load_preferences(CATLIN))


@pytest.mark.catlin
def test_autonomy_is_the_always_on_tier_alone(summary):
    """Battery-only autonomy, battery-side: 216.7 W / 0.94 + 55 W idle = 285.5 W, so 12.87 kWh
    lasts 45.1 h (notes/backup_power.md §6, the hand oracle). The surplus tier is never
    counted against it."""
    autonomy = summary["autonomy"]
    assert autonomy["inverter_idle_w"] == 55.0 and autonomy["inverter_efficiency"] == 0.94
    assert summary["tiers"]["always_on"]["average_w"] == pytest.approx(216.7, abs=0.1)
    assert autonomy["battery_w_always_on"] == pytest.approx(216.7 / 0.94 + 55, abs=0.1)
    assert autonomy["hours_always_on_only"] == pytest.approx(45.1, abs=0.1)
    assert "hours_all_tiers" not in autonomy


@pytest.mark.catlin
def test_summer_and_the_bridge_carry_the_always_on_tier_and_december_does_not(summary):
    """The hand oracle in notes/backup_power.md §6: 285.5 W x 48 h = 13.71 kWh against 22.14
    (summer, 3.0 kWh/kW x 7.38 kW) and 11.07 (December, 1.5 kWh/kW); the dark day plus St Paul's
    15.2 h longest night needs 11.20 kWh of the 12.87 usable."""
    summer, winter = summary["cycle_48h"], summary["cycle_48h_winter"]
    assert summer["array_kw"] == pytest.approx(7.38)
    assert summer["two_day_load_kwh_always_on"] == pytest.approx(13.71, abs=0.02)
    assert summer["net_kwh_always_on"] == pytest.approx(8.43, abs=0.02)
    assert winter["net_kwh_always_on"] == pytest.approx(-2.64, abs=0.02)
    assert summer["sustains_always_on"] and not winter["sustains_always_on"]
    bridge = summary["darkness_bridge"]
    assert bridge["longest_night_h"] == pytest.approx(15.23, abs=0.05)
    assert bridge["required_kwh"] == pytest.approx(11.20, abs=0.05)
    assert bridge["bridges"] is True
    assert summary["verdict"].startswith("a strong December day")


@pytest.mark.catlin
def test_a_strong_day_leaves_hours_for_the_surplus_tier(summary):
    """22.14 - 24 h x 285.5 W = 15.29 kWh over the surplus tier's 1,092 W / 0.94 = 1,161.7 W:
    13.2 h in summer; December leaves 4.22 kWh (3.6 h)."""
    summer, winter = summary["cycle_48h"], summary["cycle_48h_winter"]
    assert summary["tiers"]["surplus"]["average_w"] == pytest.approx(1092.0, abs=0.1)
    assert summer["surplus_kwh"] == pytest.approx(15.29, abs=0.02)
    assert summer["surplus_hours"] == pytest.approx(13.2, abs=0.1)
    assert winter["surplus_kwh"] == pytest.approx(4.22, abs=0.02)


@pytest.mark.catlin
def test_the_backup_load_fits_the_inverter(summary):
    """8 kW continuous, not the 12 kW the product name suggests — the 12k is PV input."""
    peak = summary["peak"]
    assert peak["inverter_kw_continuous"] == 8.0 and peak["inverter_kw_surge"] == 16.0
    assert peak["within_continuous"] is True and peak["within_surge"] is True
    assert peak["simultaneous_va"] > peak["always_on_va"]
