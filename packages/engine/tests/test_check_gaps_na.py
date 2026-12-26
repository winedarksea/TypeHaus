"""Checks that once went silent (or passed) with nothing to grade now earn N/A from positive
absence, or stay UNKNOWN when the governed thing exists but is not drawn yet.

Minimal in-test contexts (``SimpleNamespace``): each rule reads only a few model fields.
"""

from __future__ import annotations

from types import SimpleNamespace as NS

import pytest

from typehaus.findings import Result
from typehaus.jurisdictions.minnesota import MN_2020, MN_ZONE_6
from typehaus.model.enums import Occupancy, Service


def _plan(elements=(), fixture_types=(), buildings=()):
    library = NS(fixture_types=tuple(fixture_types), appliance_types=(), equipment_types=(),
                 resolve_assembly=lambda tag: None)
    return NS(all_elements=lambda: list(elements), storeys=[], storey_elements=lambda tag: [],
              library=library, by_tag=lambda tag: None, standard=lambda _cls: None,
              buildings=lambda: tuple(buildings))


def _model(plan, **fields):
    base = dict(pipe_runs=[], sleeves=[], solids=[], rooms=[], pipe_accessories=[],
                openings=[], floors=[], roofs=[], ceilings=[], walls=[], plan=plan)
    base.update(fields)
    return NS(**base)


def _ctx(plan=None, **model_fields):
    plan = plan or _plan()
    return NS(plan=plan, model=_model(plan, **model_fields), profile=MN_2020,
              preferences=NS(mep=NS(max_drain_offset_slope_in_per_ft=12.0,
                                    max_drain_offset_fall_in=18.0)))


def _results(findings):
    return [f.result for f in findings]


def test_structural_silent_checks_earn_na():
    from typehaus.checks.structural.deck import deck_beam_span
    from typehaus.checks.structural.header_prescriptive import header_within_prescriptive
    from typehaus.checks.structural.lateral_racking import roof_diaphragm

    ctx = _ctx(openings=[NS(tag="D-1", width_m=0.91)], walls=[NS(tag="W-1")])
    assert _results(header_within_prescriptive(ctx)) == [Result.NOT_APPLICABLE]
    assert _results(deck_beam_span(ctx)) == [Result.NOT_APPLICABLE]
    assert _results(deck_beam_span(_ctx())) == [Result.UNKNOWN]  # nothing is drawn yet
    assert _results(roof_diaphragm(ctx)) == [Result.NOT_APPLICABLE]


_PLUMBING = [
    ("typehaus.checks.mep.sleeve_fixtures", "sleeve_alignment"),
    ("typehaus.checks.mep.plumbing_concrete", "under_slab_burial"),
    ("typehaus.checks.mep.plumbing_concrete", "footing_clearance"),
    ("typehaus.checks.mep.plumbing_concrete", "sewer_exit_invert"),
    ("typehaus.checks.mep.plumbing_dwv", "wet_wall_occupancy_check"),
    ("typehaus.checks.mep.plumbing_dwv", "wet_wall_bearing"),
    ("typehaus.checks.mep.supply_protection", "main_shutoff"),
    ("typehaus.checks.mep.supply_protection", "backflow_prevention"),
    ("typehaus.checks.mep.supply_protection", "water_hammer_arrestor"),
    ("typehaus.checks.mep.drain_geometry", "drain_offset_geometry"),
]


@pytest.mark.parametrize(("module", "name"), _PLUMBING)
def test_plumbing_na_only_from_positive_absence(module, name):
    """No fixture and no run: N/A. A drained, supplied fixture with no run: UNKNOWN."""
    import importlib

    check = getattr(importlib.import_module(module), name)
    assert _results(check(_ctx())) == [Result.NOT_APPLICABLE]
    lav = NS(tag="FT-LAV", needs=frozenset({Service.DRAIN, Service.WATER_COLD}))
    fixture = NS(tag="FX-1", element_kind="Fixture", type_ref="FT-LAV")
    assert _results(check(_ctx(_plan([fixture], [lav])))) == [Result.UNKNOWN]


def test_led_and_soffit_checks_earn_na():
    """No driver-fed light, no soffit run: N/A. A 24 V run with no gear or LedStandard, or a
    soffit-routed duct naming no soffit: UNKNOWN."""
    from typehaus.checks.mep.hvac import duct_soffit_occupancy
    from typehaus.checks.mep.led_fit import light_run_fit
    from typehaus.checks.mep.led_gear_access import led_gear_access, led_wiring
    from typehaus.checks.mep.led_voltage_drop import led_voltage_drop
    from typehaus.checks.mep.lighting import light_run_psu
    from typehaus.checks.mep.lighting_supplies import point_luminaire_psu

    def ctx(elements=(), types=(), **fields):
        plan = _plan(elements)
        plan.library.electrical_device_types = tuple(types)
        return _ctx(plan, **{"ducts": [], "soffits": [], "light_runs": [], **fields})

    for check in (duct_soffit_occupancy, light_run_fit, light_run_psu, led_gear_access,
                  led_wiring, led_voltage_drop, point_luminaire_psu):
        assert _results(check(ctx())) == [Result.NOT_APPLICABLE], check.__name__
    tape = NS(tag="TAPE", form="strip", voltage=24)
    run = NS(tag="LR-1", element_kind="LightRun", type_ref="TAPE", psu_ref=None,
             controller_ref=None)
    for check in (led_gear_access, led_voltage_drop):
        assert _results(check(ctx([run], [tape], light_runs=[run]))) == [Result.UNKNOWN]
    duct = NS(tag="DU-1", routing="soffit", soffit_ref=None)
    assert _results(duct_soffit_occupancy(ctx(ducts=[duct]))) == [Result.UNKNOWN]


def test_runs_that_name_no_wall_say_so_instead_of_leaving_the_permit_line_blank():
    from typehaus.checks.mep.plumbing_dwv import wet_wall_occupancy_check

    run = NS(tag="PR-1", system="drain", wall_refs=None)
    (finding,) = wet_wall_occupancy_check(_ctx(pipe_runs=[run]))
    assert finding.result is Result.UNKNOWN and "wall_refs" in finding.fix_hint


def test_no_plumbing_is_silent_once_a_run_exists():
    from typehaus.checks.mep.plumbing_common import no_plumbing

    assert no_plumbing(_ctx(pipe_runs=[NS(system="drain")]), "x") == []


def test_drain_offset_all_vertical_is_na_not_pass():
    from typehaus.checks.mep.drain_geometry import drain_offset_geometry

    stack = NS(tag="PR-1", system="drain", path=[(0, 0), (0, 0)], z_m=[3.0, 0.0])
    assert _results(drain_offset_geometry(_ctx(pipe_runs=[stack]))) == [Result.NOT_APPLICABLE]


def test_garage_co_na_without_a_garage():
    from typehaus.checks.code.residential.alarms import garage_heat_and_co_alarms

    bedroom = NS(tag="RM-B", occupancy=Occupancy.BEDROOM.value, clear_face=())
    ctx = _ctx(_plan(buildings=[NS(tag="B", kind="dwelling")]), rooms=[bedroom])
    assert _results(garage_heat_and_co_alarms(ctx)) == [Result.NOT_APPLICABLE]
    ctx = _ctx(_plan(buildings=[NS(tag="SHED", kind="accessory")]), rooms=[bedroom])
    assert _results(garage_heat_and_co_alarms(ctx)) == [Result.UNKNOWN]


def test_co_alarm_graded_in_an_all_electric_house():
    """Minn. Stat. 299F.51 subd. 1 has no fuel condition: no N/A for all-electric."""
    from typehaus.checks.code.residential.alarms import co_alarm_outside_sleeping_areas

    bedroom = NS(tag="RM-B", element_kind="Room", occupancy=Occupancy.BEDROOM)
    plan = _plan()
    plan.storeys = [NS(tag="main")]
    plan.storey_elements = lambda tag: [bedroom]
    assert _results(co_alarm_outside_sleeping_areas(_ctx(plan))) == [Result.FAIL]


def test_sawn_rafter_span_is_horizontal_projection():
    from typehaus.checks.structural.snow import rafter_span

    run, rise = 3.2, 3.2  # 10.5' run at 12:12; sloped 14.8' would fail 2x8 @ 16" (11.5')
    rafters = [NS(category="rafter", profile="2x8", p0=(0.0, y), p1=(run, y),
                  length_m=(run ** 2 + rise ** 2) ** 0.5, connection=None)
               for y in (0.0, 0.4064, 0.8128)]
    roof = NS(tag="RF-1", members=rafters, ridge_direction="y")
    plan = _plan()
    plan.project = NS(site=NS(ground_snow_load_psf=50.0))
    findings = rafter_span(_ctx(plan, roofs=[roof]))
    assert _results(findings) == [Result.PASS], findings[0].message


def test_deep_slab_is_not_slab_on_grade(monkeypatch):
    from typehaus.checks.code import mn_energy
    from typehaus.resolve import site_earth, slab_clip

    ring = [(0, 0), (1, 0), (1, 1)]
    monkeypatch.setattr(slab_clip, "floor_outline", lambda model, slab: ring)
    monkeypatch.setattr(site_earth, "local_grade_elevation_m", lambda model, outline: (0.0, None))
    deep, shallow = (NS(top_at=lambda x, y, z=z: z) for z in (-2.4, -0.2))
    assert mn_energy._depth_below_grade_in(None, deep) == pytest.approx(94.5, abs=0.1)
    assert mn_energy._depth_below_grade_in(None, shallow) is None
    row = mn_energy.PrescriptiveRow("SL-B", "slab", "R-10", "not slab-on-grade", "n/a")
    assert mn_energy._to_finding(row).result is Result.NOT_APPLICABLE


def test_energy_table_grades_only_placed_openings(monkeypatch):
    """A catalog window nobody placed is no part of the envelope, whatever its U-factor."""
    from typehaus.checks.code import mn_energy

    monkeypatch.setattr(mn_energy, "envelope_geometry", lambda model: None)
    plan = _plan()
    plan.library.window_types = tuple(NS(tag=tag, u_factor=NS(u_us=u))
                                      for tag, u in (("WT-GOOD", 0.25), ("WT-LEAKY", 0.90)))
    plan.library.door_types = (NS(tag="DT-EXT", exterior=True, u_factor=NS(u_us=0.20)),)

    def verdicts(*type_refs):
        ctx = _ctx(plan, wall=lambda tag: None,
                   openings=[NS(type_ref=ref, host_wall="W") for ref in type_refs])
        ctx.profile = NS(climate=MN_ZONE_6)
        return {f.element_tags: f.result for f in mn_energy.energy_prescriptive(ctx)}

    assert verdicts("WT-GOOD") == {("WT-GOOD",): Result.PASS}
    assert verdicts("WT-LEAKY", "DT-EXT") == {("WT-LEAKY",): Result.FAIL,
                                              ("DT-EXT",): Result.PASS}
    assert verdicts() == {(): Result.UNKNOWN}


def test_equipment_fuel_and_library_rows():
    from pydantic import ValidationError

    from typehaus.library.electrical import ALL_ELECTRICAL_DEVICE_TYPES
    from typehaus.model.types import EquipmentType

    with pytest.raises(ValidationError):
        EquipmentType(tag="EQ", name="x", footprint=(1, 1), height=1, fuel="coal")
    rows = {t.tag: t for t in ALL_ELECTRICAL_DEVICE_TYPES}
    wr = rows["ED-T-RECEPTACLE-WR-GFCI"]
    assert wr.weather_resistant and wr.in_use_cover
    assert rows["ED-T-SPD-T2"].spd_class == "2"
    assert rows["ED-T-SPD-T2"].spd_nominal_discharge_ka >= 10
    assert rows["ED-T-METER-200"].service_amps == 200


def test_an_undrawn_house_passes_no_code_rule():
    """``houses/empty`` draws nothing, so the CODE tier may PASS only what the house states
    outright (its blower-door target)."""
    from _helpers import HOUSES

    from typehaus.checks.registry import Tier
    from typehaus.checks.run import run
    from typehaus.source import load_plan

    house = HOUSES / "empty"
    report = run(load_plan(house).plan, house, tier=Tier.CODE)
    passed = {f.check_id for f in report.findings if f.result is Result.PASS}
    assert passed == {"code.N1102_4_air_leakage"}
    stairs = {f.result for f in report.findings if f.check_id in (
        "code.R303_7_stairway_illumination", "code.R302_7_under_stair_protection",
        "code.site_setback")}
    assert stairs == {Result.UNKNOWN}
    # Nothing drawn drains, and that is N/A, not a pass.
    report = run(load_plan(house).plan, house)
    drains = {f.check_id: f.result for f in report.findings if f.check_id in (
        "drainage.downspout_ref", "drainage.discharge_consistency",
        "drainage.inlet_reciprocity", "mep.drain_inlet_spacing")}
    assert set(drains.values()) == {Result.NOT_APPLICABLE} and len(drains) == 4


def test_a_line_voltage_bar_has_no_tape_to_fit():
    from typehaus.checks.mep.led_fit import light_run_fit

    bar = NS(tag="BAR", voltage=120, model_fields_set={"voltage"})
    run = NS(tag="LR-1", type_ref="BAR")
    plan = _plan()
    plan.library.electrical_device_types = (bar,)
    plan.instances_of = lambda cls: ()
    assert _results(light_run_fit(_ctx(plan, light_runs=[run]))) == [Result.NOT_APPLICABLE]
    bar.model_fields_set = set()  # the 120 V default states nothing
    assert _results(light_run_fit(_ctx(plan, light_runs=[run]))) == [Result.UNKNOWN]


def test_a_garage_opening_is_not_on_the_thermal_envelope():
    from typehaus.checks.code.mn_energy import _in_an_unheated_space

    def graded_out(heated, unheated):
        geometry = NS(bounds_conditioned_space=lambda wall: heated,
                      buffer_adjacent=lambda wall: unheated)
        return _in_an_unheated_space(NS(wall=lambda tag: NS()), geometry, NS(host_wall="W"))

    assert graded_out(False, "GARAGE")
    assert not graded_out(True, "GARAGE")  # the door from the house into the garage
    assert not graded_out(False, None)     # no room drawn: nothing says it is unheated
