"""Circuit model + ``electrical.circuit_refs`` + service-entrance device kinds (WS1)."""

from __future__ import annotations

from pathlib import Path

import pytest

from typehaus.checks import run_from_model
from typehaus.checks.registry import Tier
from typehaus.model import (BackupTier, Building, Circuit, DeviceKind, ElectricalDevice, ElectricalDeviceType,
                            Library, PlanModel, Project, Service, ServicePort, Site, Storey, m, pt)
from typehaus.resolve import resolve
from typehaus.source import load_plan
from _helpers import CATLIN as CATLIN_DIR, findings_of
from _electrical_helpers import room_plan as _room_plan


def _plan(circuits=(), devices=(), types=()):
    return PlanModel(
        project=Project(name="test", project_uuid="00000000-0000-0000-0000-000000000002",
                        building=Building(name="test"), site=Site(lat=0, lon=0, elevation=m(0))),
        storeys=(Storey(tag="main", elevation=m(0), default_ceiling_height=m(3)),),
        library=Library(circuits=tuple(circuits), electrical_device_types=tuple(types)),
        elements={"main": tuple(devices)},
    )


def _findings(plan, check_id):
    model, findings = resolve(plan)
    assert not [f for f in findings if f.severity.value == "error"]
    return findings_of(model, check_id)


_PANEL = ElectricalDevice(tag="ED-M-PANEL", kind=DeviceKind.PANEL, position=pt(m(0), m(0)))
_PORT_120 = ServicePort(tag="power", service=Service.POWER_120, position=(m(0), m(0), m(0)))
_PORT_240 = ServicePort(tag="power240", service=Service.POWER_240, position=(m(0), m(0), m(0)))


def test_circuit_refs_unknown_without_circuits():
    findings = _findings(_plan(devices=(_PANEL,)), "electrical.circuit_refs")
    assert [f.result.value for f in findings] == ["unknown"]


def test_circuit_refs_pass_when_everything_reconciles():
    plan = _plan(
        circuits=(Circuit(tag="CKT-01", panel_ref="ED-M-PANEL", breaker_amps=20),),
        types=(ElectricalDeviceType(tag="ED-T", name="Outlet", footprint=(m(.1), m(.1)),
                                    height=m(.05), ports=(_PORT_120,)),),
        devices=(_PANEL, ElectricalDevice(tag="ED-M-RC1", kind=DeviceKind.RECEPTACLE,
                                          position=pt(m(1), m(0)), type_ref="ED-T",
                                          circuit="CKT-01")),
    )
    findings = _findings(plan, "electrical.circuit_refs")
    assert [f.result.value for f in findings] == ["pass"]


def test_circuit_refs_flags_dangling_reference_and_missing_panel():
    plan = _plan(
        circuits=(Circuit(tag="CKT-01", panel_ref="ED-M-NOPE", breaker_amps=20),),
        devices=(_PANEL, ElectricalDevice(tag="ED-M-RC1", kind=DeviceKind.RECEPTACLE,
                                          position=pt(m(1), m(0)), circuit="CKT-99")),
    )
    findings = _findings(plan, "electrical.circuit_refs")
    messages = " | ".join(f.message for f in findings if f.result.value == "fail")
    assert "missing panel ED-M-NOPE" in messages
    assert "unknown circuit CKT-99" in messages


def test_circuit_refs_flags_pole_port_mismatch():
    plan = _plan(
        circuits=(Circuit(tag="CKT-EV", panel_ref="ED-M-PANEL", breaker_amps=50, poles=2),),
        types=(ElectricalDeviceType(tag="ED-T-120", name="Outlet", footprint=(m(.1), m(.1)),
                                    height=m(.05), ports=(_PORT_120,)),),
        devices=(_PANEL, ElectricalDevice(tag="ED-M-RC1", kind=DeviceKind.RECEPTACLE,
                                          position=pt(m(1), m(0)), type_ref="ED-T-120",
                                          circuit="CKT-EV")),
    )
    findings = _findings(plan, "electrical.circuit_refs")
    fails = [f for f in findings if f.result.value == "fail"]
    assert fails and "no power_240 port" in fails[0].message


def test_dual_port_type_satisfies_either_pole_count():
    """The two-gang 5-20R/6-20R precedent: a type with both ports passes on any circuit."""
    dual = ElectricalDeviceType(tag="ED-T-DUAL", name="Kettle outlet", footprint=(m(.1), m(.1)),
                                height=m(.05), ports=(_PORT_120, _PORT_240))
    plan = _plan(
        circuits=(Circuit(tag="CKT-A", panel_ref="ED-M-PANEL", breaker_amps=20, poles=2),),
        types=(dual,),
        devices=(_PANEL, ElectricalDevice(tag="ED-M-KET", kind=DeviceKind.RECEPTACLE_240,
                                          position=pt(m(1), m(0)), type_ref="ED-T-DUAL",
                                          circuit="CKT-A")),
    )
    findings = _findings(plan, "electrical.circuit_refs")
    assert [f.result.value for f in findings] == ["pass"]


def test_service_entrance_device_kinds_get_dedicated_ifc_classes(tmp_path: Path):
    """junction_box/meter/disconnect must not fall through to IfcBuildingElementProxy —
    and the diff adapter must read the same classes back (clean round-trip)."""
    ifcopenshell = pytest.importorskip("ifcopenshell")
    from typehaus.diff import build_report
    from typehaus.diff.ifc_adapter import baseline_elems, external_elems
    from typehaus.emit.ifc.emitter import emit_ifc

    plan = _plan(devices=(
        ElectricalDevice(uid="TESTJB0001", tag="ED-M-JB", kind=DeviceKind.JUNCTION_BOX,
                         position=pt(m(0), m(0))),
        ElectricalDevice(uid="TESTMT0001", tag="ED-M-METER", kind=DeviceKind.METER,
                         position=pt(m(1), m(0))),
        ElectricalDevice(uid="TESTDS0001", tag="ED-M-DISC", kind=DeviceKind.DISCONNECT,
                         position=pt(m(2), m(0))),
    ))
    model, findings = resolve(plan)
    assert not [f for f in findings if f.severity.value == "error"]
    f = ifcopenshell.open(str(emit_ifc(model, tmp_path / "kinds.ifc")))
    assert {p.Name for p in f.by_type("IfcJunctionBox")} == {"ED-M-JB"}
    assert {p.Name for p in f.by_type("IfcFlowMeter")} == {"ED-M-METER"}
    assert {p.Name for p in f.by_type("IfcSwitchingDevice")} == {"ED-M-DISC"}
    report = build_report(baseline_elems(model), external_elems(tmp_path / "kinds.ifc"))
    assert not report.substantive(), [
        (change.kind, change.tag) for change in report.substantive()]


def _spacing_findings(plan):
    model, findings = resolve(plan)
    assert not [f for f in findings if f.severity.value == "error"]
    report = run_from_model(model, [], tier=Tier.ADVISORY, only="electrical.receptacle_spacing")
    return [f for f in report.findings
            if f.check_id == "electrical.receptacle_spacing" and "RM-1" in f.element_tags]


def test_receptacle_spacing_fails_a_bare_room(project):
    from typehaus.model import ft as _ft

    plan = _room_plan(project, devices=(
        ElectricalDevice(uid="TESTRC0000", tag="ED-S1-SW", kind=DeviceKind.SWITCH,
                         position=pt(_ft(1), _ft(1))),))
    findings = _spacing_findings(plan)
    assert [f.result.value for f in findings] == ["fail"]


def test_receptacle_spacing_passes_with_even_coverage(project):
    from typehaus.model import ft as _ft

    spots = [(5, 0), (15, 0), (20, 4), (20, 10), (15, 14), (5, 14), (0, 10), (0, 4)]
    devices = [
        ElectricalDevice(uid=f"TESTRC{i:04d}", tag=f"ED-S1-RC{i}", kind=DeviceKind.RECEPTACLE,
                         position=pt(_ft(x), _ft(y)))
        for i, (x, y) in enumerate(spots, 1)]
    findings = _spacing_findings(_room_plan(project, devices=devices))
    assert [f.result.value for f in findings] == ["pass"]


def test_receptacle_spacing_flags_a_single_far_receptacle(project):
    """One receptacle in a door-free 68' perimeter leaves arcs far over the 12' limit."""
    from typehaus.model import ft as _ft

    devices = (ElectricalDevice(uid="TESTRC0001", tag="ED-S1-RC1",
                                kind=DeviceKind.RECEPTACLE, position=pt(_ft(5), _ft(0))),)
    findings = _spacing_findings(_room_plan(project, devices=devices))
    assert [f.result.value for f in findings] == ["fail"]


@pytest.mark.parametrize("wall_distance_inches, expected", [(18, "pass"), (19, "fail")])
def test_floor_receptacle_wall_spacing_reach(project, wall_distance_inches, expected):
    from typehaus.model import Mount, MountKind, ft, inch

    plan = _room_plan(project)
    model, _ = resolve(plan)
    south_face = min(point[1] for point in model.rooms[0].clear_face)
    spots = [(5, 0), (15, 0), (20, 4), (20, 10), (15, 14), (5, 14), (0, 10), (0, 4)]
    devices = [ElectricalDevice(uid=f"FRC{index:07d}", tag=f"ED-RC-{index}",
                                kind=DeviceKind.RECEPTACLE,
                                position=pt(ft(x), ft(y)))
               for index, (x, y) in enumerate(spots)]
    devices[0] = devices[0].model_copy(update={
        "position": pt(ft(5), m(south_face + inch(wall_distance_inches).meters)),
        "mount": Mount(kind=MountKind.FLOOR, elevation=inch(0)),
    })
    findings = _spacing_findings(_room_plan(project, devices=devices))
    assert [f.result.value for f in findings] == [expected]


# --- catlin: the authored schedule reconciles and the derived numbers fired -----------

def test_catlin_panel_schedule_is_derived(catlin_solar_model):
    from typehaus.takeoff import backup_component_rows, panel_schedule, service_load_summary

    rows = {row["circuit"]: row for row in panel_schedule(catlin_solar_model)}
    circuits = {c.tag: c for c in catlin_solar_model.plan.library.circuits}
    assert set(rows) == set(circuits)  # each authored circuit once
    assert len(panel_schedule(catlin_solar_model)) == len(circuits)
    # Each radiant floor zone is its own 120V circuit with breaker-level GFCI, controlled
    # by one thermostat (NEC 424.44(G) — heating cable in a bathroom or kitchen floor).
    assert "CKT-FH-DINING" not in rows
    for circuit, stat in (("CKT-FH-BATH2", "ED-M-BATH2-FH-STAT"),
                          ("CKT-FH-BATH1", "ED-S-BATH1-FH-STAT")):
        assert rows[circuit]["gfci"] and rows[circuit]["volts"] == 120
        assert rows[circuit]["breaker_amps"] == 15
        assert rows[circuit]["devices"] == [stat]
    # The two 1.5 kW resistance heaters: 20A because NEC 422.10(A) puts 12.5A x 1.25 at
    # 15.6A, so 15A is non-compliant rather than merely tight; and 210.23(B)(2)'s 50% cap
    # (12.5/20 = 62.5%) is why each may share with nothing.
    #
    # ** CKT-FIREPLACE CARRIES TWO DEVICES AND EXACTLY ONE OF THEM IS EVER USED. ** The
    # firebox pocket got a recessed receptacle beside its hardwire J-box on 2026-09-20
    # (owner's call), so a hardwire appliance and a cord-and-plug one are both installable in
    # that hole for the life of the house. It does not double the load: `connected_va` stays
    # 1500 because ED-M-FIRE-RC is a bare outlet with no load of its own. It needs no GFCI —
    # 210.8(A) does not list living rooms and 210.8(D)'s appliance list does not name room
    # heaters. The garage's DR-238 plugs into its own outlet, so its branch carries GFCI.
    for circuit, devices in (("CKT-FIREPLACE", ["ED-M-FIRE-RC", "EQ-M-FIREPLACE"]),
                             ("CKT-GAR-HEAT", ["ED-G-HEATER-RC", "EQ-G-HEATER"])):
        assert rows[circuit]["connected_va"] == 1500
        assert rows[circuit]["breaker_amps"] == 20
        assert rows[circuit]["gfci"] == (circuit == "CKT-GAR-HEAT")
        assert rows[circuit]["devices"] == devices
    # The EV circuits author load_va so LM-EV can read the managed group off the circuits;
    # the figure is the same 240x40 the receptacle type carries, so the row is unchanged.
    assert rows["CKT-EV-1450"]["connected_va"] == 9600
    assert rows["CKT-EV-1450"]["devices"] == ["ED-G-EV-1450"]
    # 830 W, not the 5,000 VA the 14-30R receptacle type carries: the dryer is a ventless
    # heat-pump machine and CKT-DRYER authors its nameplate. The 30A branch and the 14-30R
    # stay — a provision for a future vented dryer — which is exactly why the
    # receptacle-derived figure was the wrong one to let stand on a service with no room.
    assert rows["CKT-DRYER"]["connected_va"] == 830
    # Backup rows and tiers are the authored ones, and every one is on the backup panel.
    backup = {tag for tag, row in rows.items() if row["backup"]}
    assert backup == {t for t, c in circuits.items() if c.backup_tier is not None} != set()
    for tier in ("always_on", "surplus"):
        assert {t for t, r in rows.items() if r["backup_tier"] == tier} == {
            t for t, c in circuits.items()
            if c.backup_tier is not None and c.backup_tier.value == tier} != set()
    assert all(rows[tag]["panel"] == "ED-B-BACKUP-PANEL" for tag in backup)
    # Only the SURPLUS tier buys switching gear — that is what the tier means. CKT-WH (15 A,
    # 1-pole) takes a Pro 4PM channel; 2-pole CKT-HP2 a contactor that relay drives. The
    # always-on tier contributes none.
    components = {row["component"]: row["count"]
                  for row in backup_component_rows(catlin_solar_model)}
    assert components["Shelly Pro 4PM 4-channel DIN relay"] == 1
    assert components["DIN contactor (relay-driven)"] == 1
    assert components["DIN-rail 24V UPS module"] == 1
    # A house that states no BackupStandard is billed no relay, supply or UPS.
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(type(catlin_solar_model.plan), "standard", lambda self, cls: None)
        unstated = {row["component"] for row in backup_component_rows(catlin_solar_model)}
    assert not unstated & {"Shelly Pro 4PM 4-channel DIN relay", "DIN contactor (relay-driven)",
                           "24V DIN-rail power supply", "DIN-rail 24V UPS module"}
    assert "backup switching gear: not stated" in unstated
    # The source circuit is a source, and the schedule says so rather than leaving a reader
    # to infer it from a zero.
    assert rows["CKT-ESS-GRID"]["source"] and not rows["CKT-ESS-GRID"]["backup"]
    load = service_load_summary(catlin_solar_model)
    assert load["floor_area_ft2"] > 4000
    assert load["demand_amps"] > 100  # a real number, not a stub
    # The Class 320 meter-main (2026-09-12): 320 A of service behind a 225 A largest bus.
    assert load["panel_rating_amps"] == 225 and load["service_amps"] == 320
    # And it fits UNMANAGED — no software anywhere in the calculation.
    assert load["unmanaged_demand_va"] / 240 <= 320
    # 220.82(C) selects, it does not sum: five separately controlled resistance heaters
    # (two mats, the fireplace, the garage and plant-room heaters; the dining mat went
    # 2026-11-02) are taken at 40% and lose to the three
    # heat-pump systems at 100%, so the heating term is the heat pumps' and the resistance
    # heat costs the service nothing. The heat-pump circuits are identified by the typed
    # Equipment on them, not by a word in the description (takeoff/electrical._is_heat_pump).
    #
    # ** SIX BECAME FIVE, AND THE SIXTH DID NOT LEAVE THE HOUSE. ** EQ-S-HP1-STRIP
    # is still a SPACE_HEATER Equipment; what went is its own circuit. As a factory heat kit
    # inside the FLEXX Ultra's cabinet it rides CKT-HP1-AH, and that circuit also carries a
    # DUCTED_AIR_HANDLER — so `_bucket` files the pair as heat_pump, not resistance_heat.
    # This is the right answer and not a lost load: the kit's 4,600 W is counted at 100% in
    # the heat-pump term instead of at 40% in the resistance one.
    assert load["resistance_heat_units"] == 5 and load["resistance_heat_factor"] == 0.40
    assert load["hvac_va"] == load["heat_pump_va"] > load["resistance_heat_va"] * 0.40
    # The kit's 4,600 W is counted at 100% in the heat-pump term and NOTHING credits it
    # back: catlin retired every LoadManagement on 2026-09-12 with the Class 320 service.
    assert load["load_management"] == []
    assert load["hvac_va"] == load["heat_pump_va"]
    assert load["demand_amps"] < 320


#: RM-B-GYM's 210.52(A) gap, accepted by the owner 2026-09-07, is RETIRED 2026-09-09: with
#: `D-B-GYM` retyped from a door to a bare rough opening (`type_ref=None`), the doorway
#: break `electrical.receptacle_spacing` reads no longer breaks the wall run there — a
#: `RoughOpening` still counts as a doorway under NEC 210.52(A)(2), just as a door does —
#: and the room now passes outright. `_ACCEPTED_SPACING_GAPS` is empty rather than deleted
#: so the next gap this house accepts has a slot to land in.
_ACCEPTED_SPACING_GAPS: set[tuple[str, str]] = set()


@pytest.mark.catlin
def test_catlin_receptacle_spacing_separates_known_coverage_and_eave_review(catlin_model_ro):
    report = run_from_model(catlin_model_ro, [], tier=Tier.ADVISORY,
                            only="electrical.receptacle_spacing")
    findings = [f for f in report.findings if f.check_id == "electrical.receptacle_spacing"]
    fails = [f for f in findings if f.result.value == "fail"
             and (f.check_id, *f.element_tags) not in _ACCEPTED_SPACING_GAPS]
    assert not fails, [f.message for f in fails]
    passes = [f for f in findings if f.result.value == "pass"
              and f.element_tags[0].startswith("RM-")]  # counter spaces are CT-*
    # RM-B-PLAY-N joined 2026-11-13; the two attic rooms pass on the owner's reading
    # (2026-11-14): a roof plate under 5'-0" of head is not wall space.
    assert len(passes) == 13
    assert not [f for f in findings if f.result.value == "unknown" and f.element_tags]
    attic = {f.element_tags[0]: f for f in passes
             if f.element_tags[0] in {"RM-A-STUDIO", "RM-A-STUDY"}}
    assert set(attic) == {"RM-A-STUDIO", "RM-A-STUDY"}
    for finding in attic.values():
        assert "owner's reading" in finding.message and "AHJ" in finding.message
        assert len(finding.element_tags) > 1
    # 210.52(C) is graded off the countertops now, no longer a standing UNKNOWN.
    assert not any(f.result.value == "unknown" and not f.element_tags for f in findings)
    assert {t for f in findings if f.result.value == "pass" for t in f.element_tags
            if t.startswith("CT-")} >= {"CT-M-KIT-N", "CT-M-KIT-E", "CT-M-LIV-E-N"}


@pytest.mark.catlin
def test_catlin_circuit_refs_reconcile(catlin_model):
    report = run_from_model(catlin_model, [], tier=Tier.ADVISORY, only="electrical.circuit_refs")
    findings = [f for f in report.findings if f.check_id == "electrical.circuit_refs"]
    assert [f.result.value for f in findings] == ["pass"]


def test_panel_schedule_sheet_is_in_the_permit_set(catlin_sheet_index):
    numbers = {sheet.number for sheet in catlin_sheet_index()}
    assert "E-601" in numbers
    # Four levels, not the five storey-keyed sheets this once asserted: the garage is drawn
    # on the main floor's power plan (→ emit/draw/datum, PlanModel.levels).
    assert {"E-101", "E-102", "E-103", "E-104"} <= numbers
    assert "E-105" not in numbers
    # The panel schedule is what a plan checker wants; the power plans are not on the
    # checklist (electrical is permitted by the State Board of Electricity).
    permit = {sheet.number for sheet in catlin_sheet_index(sets="permit")}
    assert "E-601" in permit
    assert not [n for n in permit if n.startswith("E-1")]


@pytest.mark.parametrize("paper", [(17.0, 11.0), (36.0, 24.0)])
def test_e601_tables_stay_inside_the_frame(catlin_model_ro, paper):
    """The backup component table once sat over the title block."""
    import matplotlib.pyplot as plt

    from typehaus.emit.draw.schedules.paged_tables import write_tables
    from typehaus.emit.draw.schedules.panels import panel_tables
    from typehaus.emit.draw.sheet_geometry import content_box
    from typehaus.emit.draw.sheet_writer import set_paper

    x0, y0, x1, _y1 = content_box(paper)
    drawn = []

    class _Pdf:
        def savefig(self, fig):
            from matplotlib.transforms import Bbox

            seal = Bbox.from_extents(x0 - 0.01, y0 - 0.01, x1 + 0.01, paper[1])
            letters = [t for t in fig.texts if t.get_text() in {"Circuit", "Kitchen range"}]
            renderer = fig.canvas.get_renderer()
            for text in letters:
                box = text.get_window_extent(renderer).transformed(
                    fig.dpi_scale_trans.inverted())
                drawn.append(seal.contains(box.x0, box.y0) and seal.contains(box.x1, box.y1))

    with set_paper(paper):
        write_tables(_Pdf(), catlin_model_ro, "E-601", "Panel schedule",
                     panel_tables(catlin_model_ro))
    plt.close("all")
    assert drawn and all(drawn)


def test_conduit_run_developed_length(project):
    """Length = plan polyline + the vertical rise between the absolute end elevations."""
    from typehaus.model import ConduitRun, ft, inch

    plan = _plan(devices=()).with_elements("main", (
        ConduitRun(uid="TESTCD0001", tag="CD-1", trade_size=inch(1),
                   path=(pt(ft(0), ft(0)), pt(ft(10), ft(0))),
                   start_elevation=ft(0), end_elevation=ft(10)),))
    model, findings = resolve(plan)
    assert not [f for f in findings if f.severity.value == "error"]
    run = model.conduits[0]
    assert abs(run.length_m - 20 * 0.3048) < 1e-6
    from typehaus.takeoff import conduit_takeoff
    rows = conduit_takeoff(model)
    assert rows == [{"size": "1.0", "material": "emt", "trade_size_in": 1.0, "runs": 1,
                     "length_ft": 20.0, "tags": ["CD-1"]}]


def test_conduit_emits_cable_carrier_segments(project, tmp_path: Path):
    ifcopenshell = pytest.importorskip("ifcopenshell")
    from typehaus.emit.ifc.emitter import emit_ifc
    from typehaus.model import ConduitRun, ft, inch

    plan = _plan(devices=()).with_elements("main", (
        ConduitRun(uid="TESTCD0002", tag="CD-2", trade_size=inch(1),
                   path=(pt(ft(0), ft(0)), pt(ft(10), ft(0)), pt(ft(10), ft(8))),
                   start_elevation=ft(0), end_elevation=ft(9)),))
    model, findings = resolve(plan)
    assert not [f for f in findings if f.severity.value == "error"]
    f = ifcopenshell.open(str(emit_ifc(model, tmp_path / "conduit.ifc")))
    segments = f.by_type("IfcCableCarrierSegment")
    # Two plan legs + one riser (9' rise), each a CONDUITSEGMENT with a stable guid.
    assert len(segments) == 3
    assert all(s.PredefinedType == "CONDUITSEGMENT" and s.GlobalId for s in segments)


@pytest.mark.catlin
def test_catlin_conduit_trunks(catlin_solar_model):
    from typehaus.takeoff import conduit_takeoff

    # 6 power trunks + the 3 ESS microgrid runs + the 8 structured-cabling runs. Two of the
    # power trunks are second legs of one raceway, for the same reason: a ConduitRun travels
    # flat at its `start_elevation` and rises only at its LAST point. CD-A-PV-EAST is
    # "up the chase, then east along the attic deck, then up the gable" — the 6:12 roof puts
    # the old single riser's 25'-6" head 3'-10" outside the building at x=1'-6".
    # CD-B-GAP-EV (2026-09-09) is the EV feeder's BURIED leg: CD-B-GARAGE now holds the
    # basement ceiling out to W-B-N2 and drops to -4'-0" inside the pour, because flat at
    # -4'-0" from the panel it crossed RM-B-STAIR 5 ft off the slab and
    # `mep.run_in_finished_volume` FAILed on it. The last three are the workshop, study and
    # media-room drops — and one of them, CD-B-DATA-SHOP, is the answer to "can it share
    # the spa conduit": it runs 6" east of CD-B-SPA-IN and parallel to it the whole way,
    # because NEC 800.133/725 forbids comms sharing a RACEWAY with power and
    # `ConduitRun.service` is one value, never a set.
    # 2026-10-29: + the workshop trunk and its two drops, the theater spare and its drop.
    # 2026-10-30: + the doorbell run and the two camera extensions (plan/smart_home.py),
    # and CD-M-DATA-KITCH-TRUNK, the 1" first legs split off CD-M-DATA-KITCH.
    # 2026-11-07: + the V2H spare, CD-B-V2H-SPARE and its buried leg CD-B-V2H-GAP.
    # 2026-11-10: + CD-M-DATA-ENTRY, the grounding entry's data run from its own outlet.
    # 2026-11-13: + CD-M-RSD-INIT, the rapid-shutdown initiator's stub into the stud bay.
    authored = [run for run in catlin_solar_model.conduits if run.derived is None]
    # 2026-12-26: + CD-B-SPA-IN, the hot tub feed's EMT leg; CD-B-SPA is the PVC cast in the court.
    # 2026-12-26: + CD-M-DATA-PORCH-SPARE, the porch door's spare Cat 6A.
    assert len(authored) == 32  # the RSD initiator stub (the laundry's Class 2 feed went 2026-11-21)
    # Not all from the panel: the three microgrid runs start at the PV junction box and at
    # the inverter, and every data run starts at the patch enclosure — except the two camera
    # extensions, which continue from the AP whose raceway carries their Cat 6A.
    # CD-A-PV-EAST's from_ref is the RUN it continues rather than a device, which is the
    # honest statement for a second leg of one raceway: there is no junction box at the
    # elbow, the conduit simply turns.
    assert {run.from_ref for run in authored} == {
        "ED-B-PANEL", "ED-A-PV-JB", "EQ-B-ESS-INV", "ED-B-NET-PATCH", "CD-B-ATTIC-RISER",
        "CD-B-PV-INV",
        "ED-B-PANEL-2", "ED-B-WORKSHOP-JB", "ED-B-PLAY-N-JB",
        "ED-M-KITCH-AP", "ED-M-PORCH-AP", "ED-M-DATA-ENTRY", "ED-M-RSD-INIT"}
    rows = conduit_takeoff(catlin_solar_model)
    # Power only — data and the capped spare are billed by takeoff/data.py, because comms
    # and power are separate orders pulled by separate trades and may not share a raceway.
    emt = [row for row in rows if row["material"] == "emt"]
    assert {row["trade_size_in"] for row in emt} == {0.5, 0.75, 1.0, 1.25, 1.5}
    # The floor-heat leads are ENT (resolve/floor_heat_leads.py); the 3/4" one was the dining
    # mat's cast-in sensor sleeve, retired with it.
    assert {row["size"] for row in rows if row["material"] == "ent"} == {"ENT 0.5"}
    # A loose sanity band, not a contract: no trunk group is a stub and none crosses the
    # house twice. 3/4" also carries the derived NM sleeves.
    assert all(20 < row["length_ft"] < 130 for row in emt if row["trade_size_in"] > 0.5)
    feed = next(row for row in emt if row["trade_size_in"] == 0.5)
    # One short Class 2 stub, the RSD initiator's (2026-11-13; the laundry feed went 2026-11-21).
    assert feed["tags"] == ["CD-M-RSD-INIT"] and feed["length_ft"] < 4
    assert not [run.tag for row in rows for run in catlin_solar_model.conduits
                if run.tag in row["tags"] and run.derived is None
                and run.service in ("data", None)]
    # The PV feed reaches the attic junction box in two legs. The riser
    # tops out on the attic DECK (20'-6"), because the 6:12 roof underside at its x=1'-6"
    # chase is 20'-8 1/4" and it cannot rise to the box's 25'-6" there; CD-A-PV-EAST carries
    # it east under the north rake and up the gable. Both are asserted, so a future pass
    # cannot quietly drop the second leg and leave the box unfed.
    riser = next(run for run in catlin_solar_model.conduits if run.tag == "CD-B-ATTIC-RISER")
    assert riser.to_ref == "ED-A-PV-JB" and riser.z_end_m > 6.0
    east = next(run for run in catlin_solar_model.conduits if run.tag == "CD-A-PV-EAST")
    assert east.to_ref == "ED-A-PV-JB" and east.from_ref == riser.tag
    assert east.z_start_m == pytest.approx(riser.z_end_m, abs=1e-6)
    # 2026-11-12: the PV box moved down to 21'-11 3/4" (6.70 m); the leg still climbs past the deck.
    assert east.z_end_m > riser.z_end_m + 0.3


def test_bill_of_materials_carries_the_electrical_sections(catlin_solar_model):
    """The BOM is one payload, nothing dropped — the WS6 sections ride along and every
    number is the same derived value the standalone takeoffs report."""
    from typehaus.takeoff import bill_of_materials, panel_schedule

    bom = bill_of_materials(catlin_solar_model)
    for section in ("electrical_devices", "panel_schedule", "service_load", "conduit",
                    "solar", "backup_power"):
        assert section in bom, section
    assert bom["panel_schedule"] == panel_schedule(catlin_solar_model)
    assert bom["solar"]["total_watts"] == 7380
    assert bom["solar"]["panels"] == 18
    devices = {(row["kind"], row["type"]): row["count"] for row in bom["electrical_devices"]}
    assert devices[("meter", "ED-T-METER")] == 1
    assert devices[("junction_box", "ED-T-EVSE-JB")] == 1
    assert sum(row["count"] for row in bom["electrical_devices"]) == sum(
        1 for storey in catlin_solar_model.plan.storeys
        for element in catlin_solar_model.plan.storey_elements(storey.tag)
        if element.element_kind == "ElectricalDevice")
    # Rows are trade-size groups, not runs: the three 1" microgrid runs join the group the
    # 1" trunk already made.
    # Laundry adds its own 1/2" group; the floor-heat leads add 1/2" ENT; the buried EV
    # leg (Sch 80 PVC since Q9b) adds 1 1/4" PVC; the hot tub's cast leg adds 1" PVC.
    assert len(bom["conduit"]) == 8
    # The microgrid section is derived twice over: the placed ESS hardware, then the
    # surplus-tier switching gear. The first row is the inverter because equipment leads.
    components = bom["backup_power"]["components"]
    assert components[0]["component"].startswith("EG4 12kPV")
    assert any(row["component"].startswith("EG4 WallMount") for row in components)
    relays = next(row for row in components if "Pro 4PM" in row["component"])
    assert relays["count"] == 1  # CKT-WH's channel, and the coil of CKT-HP2's contactor
    contactors = next(row for row in components if "contactor" in row["component"])
    assert contactors["count"] == 1  # CKT-HP2, 2-pole
    assert bom["backup_power"]["runtime"]["modeled"] is True


# --- panel spaces + slot map ----------------------------------------------------------

def _panel_with_spaces(spaces):
    """A synthetic panel whose type declares the enclosure size."""
    panel_type = ElectricalDeviceType(tag="ED-T-PNL", name="Panel", footprint=(m(.5), m(.1)),
                                      height=m(1), spaces=spaces, ports=(_PORT_240,))
    panel = ElectricalDevice(tag="ED-M-PANEL", kind=DeviceKind.PANEL,
                             position=pt(m(0), m(0)), type_ref="ED-T-PNL")
    return panel_type, panel


def _spaces_findings(spaces, circuits):
    panel_type, panel = _panel_with_spaces(spaces)
    plan = _plan(circuits=circuits, devices=(panel,), types=(panel_type,))
    return _findings(plan, "electrical.panel_spaces")


def test_panel_spaces_pass_and_fail_on_capacity():
    circuits = tuple(
        Circuit(tag=f"CKT-{i}", panel_ref="ED-M-PANEL", breaker_amps=20, poles=2,
                slot=1 + 4 * i)
        for i in range(3))  # 6 spaces at slots 1/3, 5/7, 9/11
    results = [f.result.value for f in _spaces_findings(12, circuits)]
    assert results == ["pass"]
    results = [f.result.value for f in _spaces_findings(4, circuits)]
    assert "fail" in results  # 6 required > 4, and slots run past the enclosure


def test_panel_spaces_flags_overlapping_slots():
    circuits = (
        Circuit(tag="CKT-A", panel_ref="ED-M-PANEL", breaker_amps=30, poles=2, slot=1),
        Circuit(tag="CKT-B", panel_ref="ED-M-PANEL", breaker_amps=20, poles=1, slot=3),
    )  # 2-pole at 1 occupies 1 and 3; CKT-B collides at 3
    findings = _spaces_findings(12, circuits)
    fails = [f for f in findings if f.result.value == "fail"]
    assert fails and "slot 3" in fails[0].message


def test_panel_spaces_unknown_without_declared_spaces():
    circuits = (Circuit(tag="CKT-A", panel_ref="ED-M-PANEL", breaker_amps=20),)
    findings = _spaces_findings(None, circuits)
    assert [f.result.value for f in findings] == ["unknown"]


@pytest.mark.catlin
def test_catlin_slot_map_is_complete_and_unique(catlin_model):
    """Every authored circuit holds a slot; positions never collide *within a panel*;
    columns are honest (2-pole pairs share a column because slot and slot+2 have the same
    parity).

    Per panel: the house has THREE enclosures now (the two Class 320 feeder panels and the
    backup subpanel), and slot 2 of one is a different piece of metal from slot 2 of another.
    Collapsing them into one map made the second panel's first circuit look like a
    double-tap.
    """
    circuits = catlin_model.plan.library.circuits
    assert all(circuit.slot is not None for circuit in circuits)
    assert {c.panel_ref for c in circuits} == {
        "ED-B-PANEL", "ED-B-PANEL-2", "ED-B-BACKUP-PANEL", "ED-G-PANEL"}
    occupied: dict = {}
    for circuit in circuits:
        positions = (circuit.slot,) if circuit.poles == 1 else (circuit.slot,
                                                                circuit.slot + 2)
        for position in positions:
            key = (circuit.panel_ref, position)
            assert key not in occupied, (key, circuit.tag, occupied[key])
            occupied[key] = circuit.tag
    assert len(occupied) == sum(circuit.poles for circuit in circuits)


@pytest.mark.catlin
def test_catlin_panel_spaces_fits_the_54_space_enclosure(catlin_model):
    """A 42-space enclosure carrying a 52-space schedule would FAIL this check by design,
    with the last ten circuits past the bus; the panel is a 54-space unit (plan/mep.py),
    so it PASSES.

    The check reconciles *both* enclosures, and the service panel is far less crowded:
    moving the six backup circuits and retiring CKT-BACKUP-FEED took it from 52 spaces of
    54 down to 44, and CKT-DISPOSAL's addition plus CKT-WH's move to the backup
    subpanel land it at 43, with the subpanel carrying 7 of its 12. All four numbers are
    measured off the model, never pinned."""
    report = run_from_model(catlin_model, [], tier=Tier.ADVISORY, only="electrical.panel_spaces")
    findings = [f for f in report.findings if f.check_id == "electrical.panel_spaces"]
    assert findings
    assert all(f.result.value == "pass" for f in findings), [f.message for f in findings]
    circuits = catlin_model.plan.library.circuits
    types = {t.tag: t for t in catlin_model.plan.library.electrical_device_types}

    def spaces(panel_ref: str, type_ref: str) -> tuple:
        return (sum(c.poles for c in circuits if c.panel_ref == panel_ref),
                types[type_ref].spaces)

    main = spaces("ED-B-PANEL", "ED-T-PANEL")
    backup = spaces("ED-B-BACKUP-PANEL", "ED-T-BACKUP-PANEL")
    assert main[0] <= main[1] and backup[0] <= backup[1]
    # 47 -> 39 on 2026-09-12: CKT-SPA, CKT-SAUNA, CKT-EV-1450 and CKT-GAR-240 (then CKT-EV-620; four 2-pole,
    # eight spaces) moved to ED-B-PANEL-2, feeder 2 of the Class 320 service. Fifteen spare
    # here, twelve there. 41 since CKT-LT-BSMT and CKT-LT-GARAGE took slots 26/24 (2026-10-31); 40 once
    # CKT-FH-DINING (slot 31) went with the dining mat (2026-11-02). 2026-11-07: CKT-BATH-RC
    # took 31 and CKT-BATH-ATTIC left 41, and each panel gained a 2-pole SPD. 41 once
    # CKT-PLANT-HEAT took slot 41 (2026-11-12). 38 once the garage's three 1-pole circuits
    # left for its subpanel (2026-11-14); PANEL-2 traded EV + 6-20R for the feeder. 37 once
    # CKT-ERV went 1-pole 120 V (2026-11-19). 38 with CKT-RANGE-HOOD in slot 37 (2026-12-25).
    # 37 since 2026-12-26: CKT-HP2 (2-pole) went to the backup panel, CKT-MUD-HEAT took slot 4.
    assert main == (37, 54)
    assert spaces("ED-B-PANEL-2", "ED-T-PANEL-2") == (10, 20)
    assert spaces("ED-G-PANEL", "ED-T-PANEL-GARAGE") == (9, 12)
    # 8 until CKT-WH went 1-pole (120 V HPWH, 2026-11-02); 10 with CKT-FREEZER (2026-11-19)
    assert backup == (10, 12)
    required = sum(circuit.poles for circuit in circuits)
    declared = main[1]
    # A 42-space enclosure still would not hold the schedule, which keeps this from
    # passing for the wrong reason.
    retagged = tuple(c.model_copy(update={"panel_ref": "ED-M-PANEL"}) for c in circuits)
    assert any(f.result.value == "fail" for f in _spaces_findings(42, retagged))


def test_workshop_receptacles_and_their_supplies(catlin_model_ro):
    from typehaus.takeoff import electrical_device_takeoff, panel_schedule

    plan = catlin_model_ro.plan
    elements = {item.tag: item for item in plan.all_elements()}
    types = {item.tag: item for item in plan.library.electrical_device_types}
    circuits = {item.tag: item for item in plan.library.circuits}
    combo = elements["ED-B-WORKSHOP-RC1"]
    quad = elements["ED-B-WORKSHOP-RC2"]
    branch = circuits[combo.circuit]
    assert combo.type_ref == "ED-T-LEV-620-DUPLEX"
    assert {port.service for port in types[combo.type_ref].ports} == {
        Service.POWER_120, Service.POWER_240}
    assert (branch.panel_ref, branch.slot, branch.poles, branch.breaker_amps, branch.gfci) == (
        "ED-B-PANEL-2", 17, 2, 20, True)
    assert (branch.load_va, branch.continuous_va) == (2500, 1000)  # owner, 2026-11-14
    assert quad.type_ref == "ED-T-LEV-QUAD-520"
    assert quad.circuit == "CKT-RC-BSMT"
    assert types[quad.type_ref].load_va is None
    device_rows = electrical_device_takeoff(catlin_model_ro)
    quad_row = next(row for row in device_rows if row["type"] == quad.type_ref)
    assert quad_row["count"] == 1 and quad_row["nema"] == "5-20R"
    branch_row = next(row for row in panel_schedule(catlin_model_ro)
                      if row["circuit"] == branch.tag)
    assert branch_row["connected_va"] == 2500
    assert branch_row["devices"] == [combo.tag]
    for device, station in ((combo, 144), (quad, 84)):
        assert device.mount.elevation.inches == pytest.approx(42)
        assert device.location.attachment.wall_ref == "W-B-W2"
        assert device.location.attachment.distance_from_start.inches == pytest.approx(station)
    for check in ("electrical.circuit_refs", "electrical.panel_spaces",
                  "electrical.panel_feeder_load"):
        report = run_from_model(catlin_model_ro, [], tier=Tier.ADVISORY, only=check)
        assert not [f.message for f in report.findings if f.result.value == "fail"]


def test_workshop_receptacles_keep_shared_geometry_in_gltf_and_ifc(
        catlin_model_ro, catlin_ifc_path):
    import ifcopenshell

    from typehaus.emit.gltf.canvas_objects import _add_canvas_parts, _authored_material_color
    from typehaus.emit.gltf.mesh import _MeshBuilder
    from typehaus.model.placeable_symbols import PART_COLORS

    model = catlin_model_ro
    objects = {item.tag: item for item in model.canvas_objects}
    types = {item.tag: item for item in model.plan.library.electrical_device_types}
    document = ifcopenshell.open(str(catlin_ifc_path))
    outlets = {item.Name: item for item in document.by_type("IfcOutlet")}
    materials = {item.tag: item for item in model.plan.library.materials}
    for tag, minimum_parts in (("ED-B-WORKSHOP-RC1", 10),
                               ("ED-B-WORKSHOP-RC2", 18),
                               ("ED-M-LIVING-FLOOR-RC1", 7)):
        obj = objects[tag]
        mesh = _MeshBuilder()
        product = types[obj.type_ref]
        assert _add_canvas_parts(mesh, obj, product, materials)
        refs = getattr(product.model_representation, "material_refs", None) or {}
        face = refs.get("device-face", "device-face")
        authored = materials.get(face)
        assert (_authored_material_color(authored) if authored and authored.color
                else PART_COLORS["device-face"]) in mesh._buckets
        assert PART_COLORS["device-slot"] in mesh._buckets
        outlet = outlets[tag]
        parts = outlet.Representation.Representations[0].Items
        assert len(parts) >= minimum_parts
        assert all(part.is_a("IfcTriangulatedFaceSet") for part in parts)
        assert parts[0].StyledByItem[0].Styles[0].Name == face
        if tag == "ED-M-LIVING-FLOOR-RC1":
            heights = [point[1] for positions, _ in mesh._buckets.values() for point in positions]
            assert min(heights) == pytest.approx(obj.body_z0_m)
            assert max(heights) == pytest.approx(obj.body_z1_m)


# --- service load + load management ---------------------------------------------------

@pytest.mark.catlin
def test_catlin_service_load_finding_reflects_the_service_decision(catlin_model):
    """Catlin settled the open service-load question with a Class 320 service (2026-09-12),
    not with load management: it authors no `LoadManagement` at all, the credit is zero, and
    the unmanaged 220.82 demand fits the service on its own.

    Both branches stay live: if the service is ever slimmed back, the check has to fail."""
    from typehaus.takeoff import service_load_summary

    report = run_from_model(catlin_model, [], tier=Tier.ADVISORY, only="electrical.service_load")
    findings = [f for f in report.findings if f.check_id == "electrical.service_load"]
    summary = service_load_summary(catlin_model)
    assert findings

    assert not catlin_model.plan.library.load_managements, (
        "the Class 320 decision retired load management from this house entirely")
    assert summary["load_management_credit_va"] == 0
    assert summary["demand_va"] == summary["unmanaged_demand_va"]
    amps = float(summary["demand_va"]) / 240.0

    if amps > float(summary["service_amps"]):
        fails = [f for f in findings if f.result.value == "fail"]
        assert fails, [f.message for f in findings]
        assert "PCS" in fails[0].message and "interlock" in fails[0].message
        assert "service upgrade" in fails[0].message
        assert f"{summary['service_amps']:.0f}A" in fails[0].message
    else:
        assert all(f.result.value == "pass" for f in findings), [
            f.message for f in findings]
        assert any("no load-management credit" in f.message for f in findings)


def test_load_management_credits_the_managed_excess():
    """A synthetic EMS over a big managed group flips service_load from fail to pass."""
    from typehaus.model import LoadManagement

    big = Circuit(tag="CKT-KILN", panel_ref="ED-M-PANEL", breaker_amps=100, poles=2,
                  load_va=150000, description="Kiln bank")
    base = _plan(circuits=(big,), devices=(_PANEL,))

    def _run(library):
        model, findings = resolve(base.model_copy(update={"library": library}))
        assert not [f for f in findings if f.severity.value == "error"]
        report = run_from_model(model, [], tier=Tier.ADVISORY, only="electrical.service_load")
        return [f for f in report.findings if f.check_id == "electrical.service_load"]

    unmanaged = _run(Library(circuits=(big,)))
    assert any(f.result.value == "fail" for f in unmanaged)

    ems = LoadManagement(tag="LM-KILN", managed_circuits=("CKT-KILN",),
                         max_simultaneous_va=10000, strategy="pcs",
                         listing="UL 3141 (synthetic)",
                         source="synthetic test PCS")
    managed = _run(Library(circuits=(big,), load_managements=(ems,)))
    assert managed and all(f.result.value == "pass" for f in managed), [
        f.message for f in managed]


def _lm_findings(lm, circuit):
    plan = _plan(circuits=(circuit,), devices=(_PANEL,)).model_copy(
        update={"library": Library(circuits=(circuit,), load_managements=(lm,))})
    return _findings(plan, "electrical.service_load")


def test_a_pcs_without_a_listing_earns_nothing_and_fails():
    """2026 NEC 130.2: a power control system in a load calculation has to be listed.

    This is exactly catlin's retired LM-EV — Emporia PowerSmart throttling, no UL 3141 —
    and the old free-text `strategy` let it take 4,000 VA off the service on its own say-so.
    """
    from typehaus.model import LoadManagement

    big = Circuit(tag="CKT-KILN", panel_ref="ED-M-PANEL", breaker_amps=100, poles=2,
                  load_va=150000, description="Kiln bank")
    lm = LoadManagement(tag="LM-KILN", managed_circuits=("CKT-KILN",),
                        max_simultaneous_va=10000, strategy="pcs", source="a vendor claim")
    findings = _lm_findings(lm, big)
    refused = [f for f in findings if f.result.value == "fail" and "LM-KILN" in f.message]
    assert refused and "130.2" in refused[0].message and "UL 3141" in refused[0].message
    # And the excess stays in the demand: the service line fails too.
    assert any(f.result.value == "fail" and "exceeds" in f.message for f in findings)


def test_a_listed_pcs_earns_its_credit():
    from typehaus.model import LoadManagement

    big = Circuit(tag="CKT-KILN", panel_ref="ED-M-PANEL", breaker_amps=100, poles=2,
                  load_va=150000, description="Kiln bank")
    lm = LoadManagement(tag="LM-KILN", managed_circuits=("CKT-KILN",),
                        max_simultaneous_va=10000, strategy="pcs",
                        listing="UL 3141 (synthetic)", source="synthetic test PCS")
    findings = _lm_findings(lm, big)
    assert findings and all(f.result.value == "pass" for f in findings), [
        f.message for f in findings]
    assert any("PCS, UL 3141 (synthetic)" in f.message for f in findings)


# --- per-panel feeder load ------------------------------------------------------------

def _feeder_plan(main_amps, circuits):
    panel_type = ElectricalDeviceType(tag="ED-T-PNL", name="Panel", footprint=(m(.5), m(.1)),
                                      height=m(1), spaces=42, bus_amps=225,
                                      service_amps=main_amps, ports=(_PORT_240,))
    panel = ElectricalDevice(tag="ED-M-PANEL", kind=DeviceKind.PANEL,
                             position=pt(m(0), m(0)), type_ref="ED-T-PNL")
    return _plan(circuits=circuits, devices=(panel,), types=(panel_type,))


def test_panel_feeder_load_fails_a_panel_over_its_own_main():
    """The constraint the service total cannot see once load is split across two mains."""
    circuits = (Circuit(tag="CKT-BIG", panel_ref="ED-M-PANEL", breaker_amps=100, poles=2,
                        load_va=110000, description="A very large appliance"),)
    findings = _findings(_feeder_plan(200, circuits), "electrical.panel_feeder_load")
    assert findings and findings[0].result.value == "fail", [f.message for f in findings]
    assert "200A main" in findings[0].message and "estimate" in findings[0].message


def test_panel_feeder_load_is_not_applicable_without_a_stated_main():
    """Earned N/A, not silence: the schedule was read and no panel states a main OCPD."""
    circuit = Circuit(tag="CKT-01", panel_ref="ED-M-PANEL", breaker_amps=20)
    findings = _findings(_plan(circuits=(circuit,), devices=(_PANEL,)),
                         "electrical.panel_feeder_load")
    assert [f.result.value for f in findings] == ["not_applicable"]


def test_705_12_reads_the_panels_own_main_not_a_320a_service():
    """A Class 320 meter-main over a 200 A panel: borrowing the METER's service_amps would
    grade 320 + 50 against a 225 A bus. The panel's own main is the 705.12 term."""
    meter_type = ElectricalDeviceType(tag="ED-T-MTR", name="Meter", footprint=(m(.5), m(.2)),
                                      height=m(1), service_amps=320, ports=(_PORT_240,))
    meter = ElectricalDevice(tag="ED-M-METER", kind=DeviceKind.METER,
                             position=pt(m(1), m(0)), type_ref="ED-T-MTR")
    circuits = (Circuit(tag="CKT-LOAD", panel_ref="ED-M-PANEL", breaker_amps=20, load_va=1000,
                        description="A load"),
                Circuit(tag="CKT-PV", panel_ref="ED-M-PANEL", breaker_amps=50, poles=2,
                        source=True, description="PV/ESS grid port"))
    panel_type = ElectricalDeviceType(tag="ED-T-PNL", name="Panel", footprint=(m(.5), m(.1)),
                                      height=m(1), spaces=42, bus_amps=225, service_amps=200,
                                      ports=(_PORT_240,))
    panel = ElectricalDevice(tag="ED-M-PANEL", kind=DeviceKind.PANEL,
                             position=pt(m(0), m(0)), type_ref="ED-T-PNL")
    plan = _plan(circuits=circuits, devices=(panel, meter),
                 types=(panel_type, meter_type))
    model, errors = resolve(plan)
    assert not [f for f in errors if f.severity.value == "error"]
    report = run_from_model(model, [], tier=Tier.CODE, only="code.NEC_705_12_interconnection")
    findings = [f for f in report.findings
                if f.check_id == "code.NEC_705_12_interconnection"]
    assert findings and findings[0].result.value == "pass", [f.message for f in findings]
    assert "200A main + 50A source" in findings[0].message
    assert "met by 705.12(B)(3)" in findings[0].message  # 70 A of OCPDs on a 225 A bus
    assert "states no main_feed_end" in findings[0].message  # (B)(2)'s placement unknown


def test_load_management_flags_unknown_circuits():
    from typehaus.model import LoadManagement

    lm = LoadManagement(tag="LM-X", managed_circuits=("CKT-NOPE",),
                        max_simultaneous_va=1000, strategy="noncoincident",
                        source="a synthetic interlock")
    circuit = Circuit(tag="CKT-01", panel_ref="ED-M-PANEL", breaker_amps=20)
    plan = _plan(circuits=(circuit,), devices=(_PANEL,)).model_copy(
        update={"library": Library(circuits=(circuit,), load_managements=(lm,))})
    findings = _findings(plan, "electrical.service_load")
    assert any(f.result.value == "fail" and "CKT-NOPE" in f.message for f in findings)


def test_circuit_is_schedule_data_not_geometry():
    """A Circuit never enters storey element lists; it lives in Library.circuits."""
    circuit = Circuit(tag="CKT-01", panel_ref="ED-B-PANEL", breaker_amps=20,
                      backup_tier=BackupTier.ALWAYS_ON)
    assert circuit.poles == 1 and not circuit.gfci
    # Never inferred, never defaulted: no tier, no source, no duty cycle unless authored.
    assert circuit.backup_tier is BackupTier.ALWAYS_ON
    assert circuit.source is False and circuit.duty_cycle is None
    library = Library(circuits=(circuit,))
    assert library.circuits[0].tag == "CKT-01"


# --- model.json: the circuits reader's contract ---------------------------------------

def test_model_json_carries_the_electrical_takeoff(catlin_model):
    """The browser reads the *same* derivation the E-601 sheet prints, never its own.

    A UI that re-summed the schedule could disagree with the drawing stamped for permit,
    so model.json carries takeoff/electrical.py's output verbatim.
    """
    from typehaus.server.model_json import model_to_dict
    from typehaus.takeoff import (conduit_takeoff, electrical_device_takeoff, panel_schedule,
                                  service_load_summary, solar_takeoff)
    from typehaus.takeoff.runs import conduit_schedule

    payload = model_to_dict(catlin_model)["electrical"]
    # ``conduit_schedule`` is the per-RUN view beside the by-trade-size bill, from
    # takeoff/runs.py. It covers power and comms together — neither ``conduit`` here nor
    # ``data.raceways`` can answer "where does this raceway go" alone, because each skips the
    # other's runs so no foot of pipe is ordered twice.
    assert set(payload) == {"panel_schedule", "service_load", "conduit", "conduit_schedule",
                            "devices", "solar", "data",
                            "backup_components", "backup_runtime", "lighting"}
    assert set(payload["lighting"]) == {
        "schedule", "controls", "runs", "connected_va", "track_materials"}
    assert payload["panel_schedule"] == panel_schedule(catlin_model)
    assert payload["service_load"] == service_load_summary(catlin_model)
    assert payload["conduit"] == conduit_takeoff(catlin_model)
    assert payload["conduit_schedule"] == conduit_schedule(catlin_model)
    assert payload["devices"] == electrical_device_takeoff(catlin_model)
    assert payload["solar"] == solar_takeoff(catlin_model)
    # Same count as test_catlin_panel_schedule_is_derived's history above.
    assert len(payload["panel_schedule"]) == 49  # includes the workshop branch


def test_model_json_canvas_objects_carry_their_circuit(catlin_model):
    """The device end of the circuit edge — what the inspector reads off a selection."""
    from typehaus.server.model_json import model_to_dict

    objects = {item["tag"]: item for item in model_to_dict(catlin_model)["canvas_objects"]}
    assert objects["ED-G-EV-1450"]["circuit"] == "CKT-EV-1450"
    # Equipment consumes power too; a placeable that doesn't reports None rather than
    # omitting the key, so the UI can tell "no circuit" from "old model.json".
    assert objects["EQ-B-WH"]["circuit"] == "CKT-WH"
    assert all("circuit" in item for item in objects.values() if item["domain"] != "opening")
    # Every tag the schedule names has to be addressable — this is the edge the reader's
    # device tags zoom through, and a row naming something the UI cannot reach is a dead end.
    #
    # Most consumers are canvas objects, which carry their own position. Alarms are the
    # exception and deliberately so: they are life-safety symbols keyed to a room, not
    # movable placeables (an Alarm has no position at all — it draws at the room seed), so
    # they are never canvas objects. They are still consumers — R314.4 puts them on a branch
    # circuit and the schedule has to say which — so they zoom through their room instead.
    #
    # A LINE-VOLTAGE ``LightRun`` is the second exception, for the same shape of reason. A
    # run has a path rather than a position and is deliberately out of the placeable
    # pipeline (``model/mep.py``: no ``_TYPE_COLLECTIONS`` entry, no canvas allowlist entry,
    # exactly as ``ConduitRun`` is), so it is never a canvas object either. A 120V run does
    # carry a branch circuit — only a 24V run feeds from a PSU instead — so the schedule
    # names it, and it zooms through the lighting reader's own run list.
    payload = model_to_dict(catlin_model)
    alarms = {item["tag"]: item for item in payload["alarms"]}
    rooms = {item["tag"] for item in payload["rooms"]}
    light_runs = {item["tag"] for item in payload["electrical"]["lighting"]["runs"]["runs"]}
    for row in payload["electrical"]["panel_schedule"]:
        for tag in row["devices"]:
            if tag in alarms:
                assert alarms[tag]["room"] in rooms, tag
                continue
            if tag in light_runs:
                continue
            assert tag in objects, tag


def test_service_load_is_null_without_circuits():
    """A house that authors no circuits gets no estimate — the summary would be over nothing."""
    from typehaus.server.model_json import model_to_dict

    model, _findings = resolve(_plan())
    payload = model_to_dict(model)["electrical"]
    assert payload["service_load"] is None
    assert payload["panel_schedule"] == [] and payload["conduit"] == []


def _room_result(model, room_tag: str) -> str:
    report = run_from_model(model, [], tier=Tier.ADVISORY, only="electrical.receptacle_spacing")
    finding = next(f for f in report.findings
                   if f.check_id == "electrical.receptacle_spacing"
                   and f.element_tags == (room_tag,))
    return finding.result.value


def test_a_combination_receptacle_counts_by_its_125v_half():
    """ED-M-LIVING-KET1 is a ``RECEPTACLE_240`` kind, but its type is a 5-20R/6-20R duplex:
    one box holding a 240V outlet for the kettle and an ordinary 125V outlet beside it. The
    125V half is a 210.52 receptacle like any other, so the kind alone cannot decide this —
    the type's ports do (the DeviceKind precedent: the kind stays flat, the type
    differentiates). Drop the 120V port and it stops counting.

    Pinned on the predicate: since 2026 210.52(A)(2)(1) the counter run it serves is no
    longer wall space, so no room verdict hangs on it.
    """
    from typehaus.checks.mep.electrical import counts_as_a_125v_receptacle
    from typehaus.checks.registry import CheckContext, Preferences
    from typehaus.jurisdictions.minnesota import MN_2020

    plan = load_plan(CATLIN_DIR).plan
    kettle = next(e for e in plan.storey_elements("main") if e.tag == "ED-M-LIVING-KET1")
    plain = next(e for e in plan.storey_elements("main")
                 if e.element_kind == "ElectricalDevice" and e.kind.value == "receptacle")

    def counts(p, device) -> bool:
        ctx = CheckContext(plan=p, model=None, preferences=Preferences(), profile=MN_2020)
        return counts_as_a_125v_receptacle(ctx, device)

    assert counts(plan, kettle) and counts(plan, plain)
    library = plan.library
    demoted = tuple(
        device_type.model_copy(update={
            "ports": tuple(p for p in device_type.ports if p.service is not Service.POWER_120)})
        for device_type in library.electrical_device_types)
    plan = plan.model_copy(update={"library": library.model_copy(
        update={"electrical_device_types": demoted})})
    # The combination kind consults ports; a plain RECEPTACLE counts on the kind alone.
    assert not counts(plan, kettle) and counts(plan, plain)


def test_wall_space_stops_at_a_run_of_counterless_fixed_cabinet():
    """2026 210.52(A)(2)(1) lists fixed cabinets — countertop or not since 2026 — alongside
    doorways as things wall space is unbroken by.

    RM-M-LIVING's counterless fixed cabinets are the east tall bank
    (FURN-M-KIT-PANTRY-S1/S2) and the hung upper FURN-M-KIT-E-HUNG. The room has enough receptacles that it
    passes 210.52(A) WITH OR WITHOUT their break, so a room-verdict mutation would be vacuous
    here (and no other room in the house depends on the break: RM-S-BATH1's closet is in a
    bathroom, which is not habitable and is not graded).

    So the mutation is pointed at the RULE instead: the break intervals themselves have to
    appear for a counterless cabinet, stay when it is given a work surface, and vanish when
    the type stops being fixed cabinetry. That is the behaviour 210.52(A)(2)(1) describes, and unlike a room
    verdict it cannot be made vacuous by adding a receptacle somewhere else.
    """
    from typehaus.jurisdictions.minnesota import MN_2020
    from shapely.geometry import LineString

    from typehaus.checks.mep.electrical_spacing import _fixed_cabinet_intervals, _merged_intervals
    from typehaus.checks.registry import CheckContext, Preferences

    plan = load_plan(CATLIN_DIR).plan
    model, _ = resolve(plan)
    assert _room_result(model, "RM-M-LIVING") == "pass"

    living = next(room for room in model.rooms if room.tag == "RM-M-LIVING")
    ring = [tuple(point) for point in living.clear_face]
    ctx = CheckContext(plan=plan, model=model, preferences=Preferences(), profile=MN_2020)
    breaks = _fixed_cabinet_intervals(ctx, ring, "main")
    # The east tall bank is 4'-0" of floor-to-ceiling carcass on the living room's boundary
    # (two 2'-0" carcasses side by side), so it has to produce a break, and one long enough
    # to be that bank once the two abutting intervals merge.
    assert breaks, "counterless fixed cabinets should break the wall line"
    perimeter = LineString(ring + [ring[0]]).length
    assert max(hi - lo for lo, hi in _merged_intervals(breaks, perimeter)) >= 3.5 * 0.3048

    library = plan.library
    countertopped = tuple(
        furniture_type.model_copy(update={"work_surface": True})
        if furniture_type.work_surface is False else furniture_type
        for furniture_type in library.furniture_types)
    plan = plan.model_copy(update={"library": library.model_copy(
        update={"furniture_types": countertopped})})
    model, _ = resolve(plan)
    living = next(room for room in model.rooms if room.tag == "RM-M-LIVING")
    ring = [tuple(point) for point in living.clear_face]
    ctx = CheckContext(plan=plan, model=model, preferences=Preferences(), profile=MN_2020)

    # Give every one of them a countertop and the break stays: 2026 exempts every fixed
    # cabinet. Make them loose furniture (``work_surface=None``) and it goes.
    assert _fixed_cabinet_intervals(ctx, ring, "main") == breaks
    loose = tuple(t.model_copy(update={"work_surface": None}) for t in countertopped)
    plan = plan.model_copy(update={"library": library.model_copy(
        update={"furniture_types": loose})})
    model, _ = resolve(plan)
    living = next(room for room in model.rooms if room.tag == "RM-M-LIVING")
    ring = [tuple(point) for point in living.clear_face]
    ctx = CheckContext(plan=plan, model=model, preferences=Preferences(), profile=MN_2020)
    assert _fixed_cabinet_intervals(ctx, ring, "main") == []


def test_a_cabinet_behind_the_wall_does_not_break_this_rooms_wall_space(catlin_plan,
                                                                        catlin_model_ro):
    """A floor-standing cabinet behind the bedroom partition cannot break its wall space.

    Reuse the west wire run's location for a cabinet variant: the current shelves float
    above the floor, so using them directly would stop exercising room ownership.
    """
    from dataclasses import replace

    from shapely.geometry import LineString, Point

    from typehaus.checks.mep.electrical_spacing import _fixed_cabinet_intervals
    from typehaus.checks.registry import CheckContext, Preferences
    from typehaus.jurisdictions.minnesota import MN_2020

    plan, model = catlin_plan, catlin_model_ro
    assert _room_result(model, "RM-M-BED") == "pass"
    bed = next(room for room in model.rooms if room.tag == "RM-M-BED")
    closet = next(room for room in model.rooms if room.tag == "RM-M-CLOSET")
    west = next(item for item in model.canvas_objects
                if item.tag == "FURN-M-CLOSET-WEST-HI")
    xs, ys = zip(*west.footprint, strict=True)
    pax = replace(west, tag="TEST-CLOSET-CABINET", type_ref="FURN-M-PAX-DOUBLE-30",
                  z_m=0.04445,
                  footprint=[(min(xs), min(ys)), (min(xs) + 22.875 * 0.0254, min(ys)),
                             (min(xs) + 22.875 * 0.0254, max(ys)), (min(xs), max(ys))])
    model = replace(model, canvas_objects=[*model.canvas_objects, pax])
    ctx = CheckContext(plan=plan, model=model, preferences=Preferences(), profile=MN_2020)
    ring = [tuple(p) for p in bed.clear_face]
    boundary = LineString(ring + [ring[0]])
    behind = sorted(boundary.project(Point(c)) for c in pax.footprint)
    lo, hi = behind[0], behind[-1]
    assert hi - lo > 0.3  # it does project onto the bedroom's wall line...
    for a, b in _fixed_cabinet_intervals(ctx, ring, "main"):  # ...and breaks none of it
        assert b <= lo + 1e-6 or a >= hi - 1e-6
    closet_ring = [tuple(p) for p in closet.clear_face]
    cabinet_only = replace(model, canvas_objects=[pax])
    closet_ctx = CheckContext(plan=plan, model=cabinet_only, preferences=Preferences(),
                              profile=MN_2020)
    assert _fixed_cabinet_intervals(closet_ctx, closet_ring, "main")

pytestmark = pytest.mark.slow


def test_an_unstated_load_says_so_beside_every_total():
    """A dedicated outlet with no product is a gap; general outlets are counted by area."""
    from typehaus.emit.draw.schedules.panels import panel_tables

    def outlet(tag, at, circuit):
        return ElectricalDevice(tag=tag, kind=DeviceKind.RECEPTACLE, position=pt(m(at), m(0)),
                                circuit=circuit)

    def circuit(tag, slot, words, load_va=None):
        return Circuit(tag=tag, panel_ref="ED-M-PANEL", breaker_amps=20, slot=slot,
                       description=words, load_va=load_va)

    model, _ = resolve(_plan(
        circuits=(circuit("C1", 1, "Dishwasher"), circuit("C3", 3, "Bedroom receptacles"),
                  circuit("C5", 5, "Disposer", 900)),
        devices=(_PANEL, outlet("R1", 1, "C1"), outlet("R2", 2, "C3"), outlet("R3", 3, "C3"))))
    panel, load, gaps = panel_tables(model)
    assert [row[-1] for row in panel.rows] == ["Not stated", "General", "900", "900"]
    assert "MAIN BREAKER NOT STATED" in panel.title and "Dishwasher" in panel.notes[0]
    said = dict(load.rows)
    assert said["Fixed appliances"] == "900 VA + 1 not stated"
    assert said["SERVICE DEMAND"].endswith("stated loads only")
    assert not any(value.startswith("0 VA") for value in said.values())
    items = [row[1] for row in gaps.rows]
    assert items[0] == "Load not stated: A-1 Dishwasher. The service demand leaves it out."
    assert items[1] == "Panel A: the main breaker and the feeder size are not stated."

    model, _ = resolve(_plan(circuits=(circuit("C1", 1, "Range", 900),)))
    items = [row[1] for row in panel_tables(model)[-1].rows]
    assert items[0].startswith("Panel A: circuits are scheduled, but no panel is shown")
    assert not any("the main breaker and the feeder size are not stated" in i for i in items)


def test_one_unstated_load_leaves_its_circuit_unstated():
    """A stated fan must not stand for the light beside it; an alarm head is exempt."""
    from typehaus.model import Alarm, AlarmKind
    from typehaus.takeoff.unstated_loads import unstated_circuits

    fan = ElectricalDeviceType(tag="ED-T-FAN", name="Fan", footprint=(m(.1), m(.1)),
                               height=m(.05), load_va=60)

    def light(tag, circuit, type_ref=None):
        return ElectricalDevice(tag=tag, kind=DeviceKind.LIGHT, position=pt(m(1), m(0)),
                                circuit=circuit, type_ref=type_ref)

    def circuit(tag):
        return Circuit(tag=tag, panel_ref="ED-M-PANEL", breaker_amps=20, description="Fans")

    plan = _plan(circuits=(circuit("C1"), circuit("C2")), types=(fan,), devices=(
        _PANEL, light("L1", "C1", "ED-T-FAN"), light("L2", "C1"), light("L3", "C2", "ED-T-FAN"),
        Alarm(tag="AL-1", kind=AlarmKind.SMOKE, position=pt(m(2), m(0)), circuit="C2")))
    model, _ = resolve(plan)
    assert unstated_circuits(model) == ["C1"]
    graded = {f.result.value: f.element_tags for f in
              findings_of(model, "electrical.continuous_load_circuit")}
    assert graded["unknown"] == ("C1",) and graded["pass"] == ("C2",)


def test_a_short_sum_on_an_allowance_circuit_never_passes_210_23():
    """A kitchen circuit bills by allowance, so its unstated disposer must still be read."""
    from typehaus.model import Equipment, EquipmentKind, EquipmentType

    disposer = EquipmentType(tag="EQ-T-DISP", name="Disposer", kind=EquipmentKind.FAN,
                             footprint=(m(.2), m(.2)), height=m(.3),
                             utilization_connection="cord_and_plug")
    plan = _plan(
        circuits=(Circuit(tag="C1", panel_ref="ED-M-PANEL", breaker_amps=20,
                          load_class="small_appliance"),),
        devices=(_PANEL, Equipment(uid="EQDISPXXXX", tag="EQ-1", type_ref="EQ-T-DISP",
                                   kind=EquipmentKind.FAN, position=pt(m(1), m(0)),
                                   footprint=(m(.2), m(.2)), circuit="C1")))
    library = plan.library.model_copy(update={"equipment_types": (disposer,)})
    model, _ = resolve(plan.model_copy(update={"library": library}))
    graded = [f.result.value for f in findings_of(model, "electrical.permissible_loads")]
    assert graded == ["unknown"]


def test_an_authored_load_class_wins_over_the_description():
    """A dryer described with its laundry room would drop into the laundry allowance."""
    from typehaus.model import Circuit
    from typehaus.takeoff.service_load import _classed_by_words, circuit_bucket

    dryer = Circuit(uid="CKTDRYERXX", tag="CKT-DRYER", panel_ref="ED-PANEL", breaker_amps=30,
                    poles=2, load_va=5000, description="Electric dryer, laundry room")
    assert circuit_bucket(None, dryer, []) == "laundry" and _classed_by_words(dryer, [])
    stated = dryer.model_copy(update={"load_class": "appliance"})
    assert circuit_bucket(None, stated, []) == "appliance" and not _classed_by_words(stated, [])
