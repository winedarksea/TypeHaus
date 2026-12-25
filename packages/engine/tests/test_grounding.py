"""Grounding and bonding checks (decision #123) on minimal plans."""

from __future__ import annotations

import pytest
import uuid

from _helpers import check_context

from typehaus.checks.mep.electrical_grounding import (
    concrete_encased_electrode,
    lone_rod_resistance,
    rod_electrodes,
    separate_buildings,
)
from typehaus.checks.mep.electrical_grounding_bonds import (
    intersystem_bonding,
    lightning_bond,
    water_pipe_bond,
)
from typehaus.checks.mep.electrical_grounding_advisory import lightning_ready
from typehaus.checks.mep.electrical_grounding_service import gec_size, neutral_bond
from typehaus.checks.structural.footing_size import footing_size
from typehaus.model import (
    Assembly,
    Building,
    Circuit,
    DeviceKind,
    ElectricalDevice,
    ElectricalDeviceType,
    Footing,
    FoundationWall,
    Layer,
    LayerFunction,
    Library,
    Material,
    Node,
    PipeRun,
    PlanModel,
    Project,
    Site,
    Storey,
    ft,
    inch,
    pt,
)
from typehaus.model.grounding import BondingConductor, GroundingElectrode, ServiceEntrance
from typehaus.model.rebar import BarSpec, ReinforcementSpec

_METER_T = ElectricalDeviceType(tag="ED-T-MTR", name="Meter-main", footprint=(inch(14), inch(6)),
                                height=inch(30), service_amps=320)
_METER = ElectricalDevice(tag="ED-M-METER", kind=DeviceKind.METER, position=pt(ft(0), ft(-1)),
                          type_ref="ED-T-MTR")


def _project(*buildings: Building) -> Project:
    return Project(name="g", project_uuid=uuid.UUID("00000000-0000-4000-8000-000000000123"),
                   site=Site(lat=44.9, lon=-93.2, elevation=ft(830)), building=Building(name="g"),
                   buildings=buildings)


def _plan(*elements, circuits=(), types=(_METER_T,), storeys=None, project=None) -> PlanModel:
    storeys = storeys or (Storey(tag="b", elevation=ft(0), default_ceiling_height=ft(8)),)
    plan = PlanModel(project=project or _project(), storeys=storeys,
                     library=Library(electrical_device_types=types, circuits=circuits,
                                     materials=(Material(tag="concrete", name="Concrete"),),
                                     assemblies=(Assembly(tag="CONC", layers=(Layer(
                                         name="c", material_ref="concrete", thickness=inch(8),
                                         function=LayerFunction.STRUCTURE),)),)))
    return plan.with_elements(storeys[0].tag, list(elements))


def _rod(tag: str, x_ft: float, use: str = "ges") -> GroundingElectrode:
    return GroundingElectrode(tag=tag, kind="rod", use=use, position=pt(ft(x_ft), ft(-3)),
                              top_elevation=ft(0), length=ft(8))


def _gec(tag: str, to: str) -> BondingConductor:
    return BondingConductor(tag=tag, from_ref="ED-M-METER", to_ref=to, role="gec", size="6")


def _results(fn, plan) -> list:
    return [f for f in fn(check_context(plan)) if f.result.value != "not_applicable"]


def _footing_plan(coating: str) -> PlanModel:
    nodes = [Node(tag=f"N-{i}", position=p) for i, p in enumerate(
        (pt(ft(0), ft(0)), pt(ft(30), ft(0)), pt(ft(30), ft(14)), pt(ft(0), ft(14))), 1)]
    walls = [FoundationWall(tag=f"F-{i}", start_node=f"N-{a}", end_node=f"N-{b}",
                            assembly="CONC", top_elevation=ft(0), bottom_elevation=ft(-8))
             for i, (a, b) in enumerate(((1, 2), (2, 3), (3, 4), (4, 1)), 1)]
    bar = BarSpec(role="electrode", bar=4, count=1, coating=coating)
    footing = Footing(tag="FT-1", under="F-1", width=ft(2), depth=ft(1), assembly="CONC",
                      reinforcement=ReinforcementSpec(bars=(bar,), cover=inch(3)))
    ufer = GroundingElectrode(tag="GE-UFER", kind="concrete_encased", position=pt(ft(5), ft(0)),
                              top_elevation=ft(-8), host_ref="FT-1")
    storey = Storey(tag="b", elevation=ft(-8), default_ceiling_height=ft(8))
    return _plan(*nodes, *walls, footing, ufer, storeys=(storey,))


def test_ufer_counts_conductive_bar_only_and_its_footing_stays_plain():
    good = _results(concrete_encased_electrode, _footing_plan("hdg-a767"))
    assert [f.result.value for f in good] == ["pass"], [f.message for f in good]
    assert "29.5 ft" in good[0].message
    bad = _results(concrete_encased_electrode, _footing_plan("epoxy"))
    assert [f.result.value for f in bad] == ["fail"]
    assert "epoxy" in bad[0].message
    # An electrode-only spec leaves the strip plain, so R403.1(1) still grades it.
    sized = footing_size(check_context(_footing_plan("hdg-a767")))
    assert any("FT-1" in f.element_tags for f in sized), [f.message for f in sized]


def test_a_lone_rod_needs_a_reading_and_a_close_pair_fails():
    # 250.53(A)(2) Ex.: a lone rod needs a measured 25 ohm or a supplement.
    def lone(ohms):
        rod = _rod("GE-1", 0)
        rod = rod.model_copy(update={"measured_resistance_ohms": ohms})
        return _results(lone_rod_resistance, _plan(_METER, rod, _gec("BC-1", "GE-1")))

    assert [f.result.value for f in lone(None)] == ["unknown"]
    assert "lone rod" in lone(None)[0].message
    assert [f.result.value for f in lone(24.9)] == ["pass"]
    assert [f.result.value for f in lone(25.0)] == ["pass"]
    assert [f.result.value for f in lone(31.0)] == ["fail"]
    unstated = _rod("GE-1", 0).model_copy(update={"length": None})
    [finding] = _results(rod_electrodes, _plan(_METER, unstated, _gec("BC-1", "GE-1")))
    assert finding.result.value == "unknown" and "states no length" in finding.message
    plain = _results(rod_electrodes, _plan(_METER, _rod("GE-1", 0), _gec("BC-1", "GE-1")))
    assert [f.result.value for f in plain] == ["pass"]  # the supplement is the other check
    from typehaus.jurisdictions import get_profile

    items = {i.label: i for i in get_profile("mn-2020").permit_items}
    assert items["Electrode earth contact and rod resistance"].blocking is False
    assert items["Grounding electrode system"].blocking is True
    pair = _results(rod_electrodes, _plan(_METER, _rod("GE-1", 0), _rod("GE-2", 4),
                                          _gec("BC-1", "GE-1"), _gec("BC-2", "GE-2")))
    assert "fail" in [f.result.value for f in pair]
    assert any("4.0 ft from GE-2" in f.message for f in pair)
    apart = _results(rod_electrodes, _plan(_METER, _rod("GE-1", 0), _rod("GE-2", 7),
                                           _gec("BC-1", "GE-1"), _gec("BC-2", "GE-2")))
    assert [f.result.value for f in apart] == ["pass", "pass"]


def test_an_isolated_lightning_terminal_fails_250_106():
    plan = _plan(_METER, _rod("GE-1", 0), _rod("GE-2", 7), _rod("GE-LPS", 30, "lps_terminal"),
                 _gec("BC-1", "GE-1"), _gec("BC-2", "GE-2"))
    found = {f.element_tags[0]: f.result.value for f in _results(lightning_bond, plan)}
    assert found == {"GE-LPS": "fail"}


def _cp(tag: str, a: str, b: str) -> BondingConductor:
    return BondingConductor(tag=tag, from_ref=a, to_ref=b, role="counterpoise", size="2")


def test_lightning_ready_grades_only_what_is_authored():
    base = (_METER, _rod("GE-1", 0), _rod("GE-2", 7), _gec("BC-1", "GE-1"), _gec("BC-2", "GE-2"))
    # No terminal, no counterpoise, no down-lead: nothing to grade.
    none = lightning_ready(check_context(_plan(*base)))
    assert [f.result.value for f in none] == ["not_applicable"]
    # A down-lead alone: the corners goal is not claimed, the lead is still graded.
    lead = BondingConductor(tag="BC-DL", from_ref="GE-1", to_ref="GE-2", role="down_lead",
                            size="1/0", material="aluminum",
                            path=(pt(ft(0), ft(0)), pt(ft(0), ft(0))),
                            elevations=(ft(-5), ft(20)))
    found = lightning_ready(check_context(_plan(*base, lead)))
    assert [f.result.value for f in found][0] == "not_applicable"
    assert len(found) == 2 and "BC-DL" in found[1].message
    # One terminal on a counterpoise: the two-corner goal fails.
    one = (*base, _rod("GE-LPS1", 30, "lps_terminal"), _cp("BC-CP", "GE-2", "GE-LPS1"))
    got = lightning_ready(check_context(_plan(*one)))
    assert [f.result.value for f in got] == ["fail"]
    assert "1 lightning terminal" in got[0].message
    # Two terminals off the service's system fail; on it, the roomless synthetic building
    # cannot name corners, so UNKNOWN (catlin's rooms are the PASS path).
    two = (*base, _rod("GE-L1", 30, "lps_terminal"), _rod("GE-L2", 40, "lps_terminal"))
    off = lightning_ready(check_context(_plan(*two)))
    assert [f.result.value for f in off] == ["fail"]
    on = lightning_ready(check_context(_plan(*two, _cp("BC-C1", "GE-2", "GE-L1"),
                                             _cp("BC-C2", "GE-L1", "GE-L2"))))
    assert [f.result.value for f in on] == ["unknown"]


def test_a_garage_fed_by_two_circuits_needs_its_own_electrodes():
    project = _project(Building(tag="HOUSE", name="House"), Building(tag="GARAGE", name="Garage"))
    storeys = (Storey(tag="h", elevation=ft(0), default_ceiling_height=ft(8), building="HOUSE"),
               Storey(tag="g", elevation=ft(0), default_ceiling_height=ft(8), building="GARAGE"))
    panel = ElectricalDevice(tag="ED-H-PANEL", kind=DeviceKind.PANEL, position=pt(ft(1), ft(1)))
    loads = [ElectricalDevice(tag=f"ED-G-R{i}", kind=DeviceKind.RECEPTACLE,
                              position=pt(ft(40 + 4 * i), ft(1)), circuit=f"CKT-{i}")
             for i in (1, 2)]
    circuits = tuple(Circuit(tag=f"CKT-{i}", panel_ref="ED-H-PANEL", breaker_amps=20,
                             conductor_awg="12", egc_awg="12") for i in (1, 2))
    plan = _plan(_METER, panel, circuits=circuits, storeys=storeys, project=project)
    plan = plan.with_elements("g", loads)
    found = _results(separate_buildings, plan)
    assert [f.result.value for f in found] == ["pass", "fail"]  # EGCs ride; no electrodes
    assert "GARAGE" in found[1].message


def test_a_feeder_to_an_outbuilding_panel_needs_electrodes_and_an_ibt():
    project = _project(Building(tag="HOUSE", name="House"), Building(tag="SHOP", name="Shop"))
    storeys = (Storey(tag="h", elevation=ft(0), default_ceiling_height=ft(8), building="HOUSE"),
               Storey(tag="s", elevation=ft(0), default_ceiling_height=ft(8), building="SHOP"))
    sub = ElectricalDevice(tag="ED-S-PANEL", kind=DeviceKind.PANEL, position=pt(ft(40), ft(1)))
    plan = _plan(_METER, storeys=storeys, project=project).with_elements("s", [sub])
    found = _results(separate_buildings, plan)
    assert [f.result.value for f in found] == ["unknown", "fail"], [f.message for f in found]
    ibt = _results(intersystem_bonding, plan)  # no data run: still the service's and the shop's
    assert [f.result.value for f in ibt] == ["fail", "fail"]
    assert "SHOP" in ibt[1].message


def test_water_bond_sizes_off_the_service_and_its_gec():
    service = ServiceEntrance(tag="SE", service_ref="ED-M-METER",
                              main_bonding_jumper_ref="ED-M-METER")
    pipe = PipeRun(tag="PR-CW", system="water_cold", material="copper", diameter=inch(0.75),
                   path=(pt(ft(2), ft(2)), pt(ft(6), ft(2))))
    rods = (_rod("GE-1", 0), _rod("GE-2", 7), _gec("BC-1", "GE-1"), _gec("BC-2", "GE-2"))

    def water(size: str) -> list:
        bond = BondingConductor(tag="BC-W", from_ref="GE-1", to_ref="PR-CW", role="water_bond",
                                size=size)
        plan = _plan(_METER, service, pipe, bond, *rods)
        return [f for f in _results(water_pipe_bond, plan) if f.element_tags == ("BC-W",)]

    # 320 A -> 310.12(A) 300 Cu / 400 Al -> Table 250.102(C)(1) #2 Cu.
    assert [f.result.value for f in water("4")] == ["fail"]
    two = water("2")
    assert [f.result.value for f in two] == ["fail"]  # lands on a rod whose GEC is #6
    assert "BC-1 (#6)" in two[0].message
    gec = _results(gec_size, _plan(_METER, service, *rods))
    assert [f.result.value for f in gec] == ["pass", "pass"]
    assert "Table 250.66 gives #2 Cu" in gec[0].message


def test_a_feeder_panel_must_state_its_neutral_isolated():
    panel = ElectricalDevice(tag="ED-PANEL", kind=DeviceKind.PANEL, position=pt(ft(1), ft(1)))
    circuits = (Circuit(tag="CKT-1", panel_ref="ED-PANEL", breaker_amps=20),)
    plain = ServiceEntrance(tag="SE", service_ref="ED-M-METER",
                            main_bonding_jumper_ref="ED-M-METER")
    found = _results(neutral_bond, _plan(_METER, panel, plain, circuits=circuits))
    assert [f.result.value for f in found] == ["pass", "unknown"]
    isolated = plain.model_copy(update={"neutral_isolated_refs": ("ED-PANEL",)})
    found = _results(neutral_bond, _plan(_METER, panel, isolated, circuits=circuits))
    assert [f.result.value for f in found] == ["pass", "pass"]


@pytest.mark.catlin
def test_catlin_garage_is_one_feeder_to_a_traced_subpanel(catlin_model_ro):
    """One feeder (225.30): 250.32 traces its EGC through the panel's ``circuit=``, 225.10
    sees one drawn route, and the feeder estimate rolls the subpanel into ED-B-PANEL-2."""
    from typehaus.checks.mep.electrical_outdoor_wiring import outdoor_branch_wiring
    from typehaus.checks.mep.electrical_service import panel_feeder_load

    ctx = check_context(model=catlin_model_ro)
    graded = separate_buildings(ctx) + outdoor_branch_wiring(ctx)
    assert all(f.result.value == "pass" for f in graded), [f.message for f in graded]
    assert [f.element_tags[0] for f in outdoor_branch_wiring(ctx)] == ["CKT-GAR-FEEDER"]
    load = {f.element_tags: f.message for f in panel_feeder_load(ctx)}
    assert "over 11 circuits" in load[("ED-B-PANEL-2",)]
    assert "90A feeder breaker (CKT-GAR-FEEDER)" in load[("ED-G-PANEL",)]
