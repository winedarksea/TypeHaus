"""The garage heat detector: ``AlarmKind.HEAT``, its label, its circuit, and its rule.

Half the original TODO item was already satisfied — every bedroom carries a COMBO alarm and
``code.R314_R315_alarms`` enforces it. What was missing is the garage, and it was missing on
three axes at once: ``AlarmKind`` had no rate-of-rise member, ``storeys/garage.py`` authored
no ``Alarm`` at all, and no rule looked at a garage storey (R314's filter is (SMOKE, COMBO)
and it only walks storeys with bedrooms on them, so the garage was invisible to it).

A heat detector is a kind of ``Alarm``, not a ``DeviceKind``: ``DeviceKind``'s own docstring
argues for keeping that enum flat and differentiating by ``type_ref``, and a detector is
life-safety equipment keyed to a room.
"""

from __future__ import annotations

from _helpers import check_context

from typehaus.findings import Result
from typehaus.model.enums import AlarmKind, Occupancy
from typehaus.preferences import HouseStandards, Preferences


def _alarms(model):
    return [element for element in model.plan.all_elements()
            if element.element_kind == "Alarm"]


def _context(model):
    return check_context(model=model, preferences=Preferences(
        standards=HouseStandards(garage_heat_alarm=True)))


# --- 1. the enum member and its one hard crash site ---------------------------------------

def test_every_alarm_kind_has_a_plan_label(monkeypatch):
    """A kind with no label KeyErrors the whole plan sheet, so draw one of each."""
    from types import SimpleNamespace

    from typehaus.emit.draw import plan_alarms
    from typehaus.emit.draw.scene import Text

    placed = [(SimpleNamespace(kind=kind), (2.0 * i, 0.0)) for i, kind in enumerate(AlarmKind)]
    monkeypatch.setattr(plan_alarms, "_placed_alarms", lambda *_: placed)
    drawn: list = []
    plan_alarms._emit_alarms(SimpleNamespace(add=drawn.append), None, "main")
    labels = [node.content for node in drawn if isinstance(node, Text)]
    assert len(set(labels)) == len(AlarmKind)


def test_heat_is_its_own_kind():
    assert AlarmKind.HEAT.value == "heat"
    assert AlarmKind.HEAT not in (AlarmKind.SMOKE, AlarmKind.COMBO)


# --- 2. the authored detector -------------------------------------------------------------

def test_the_garage_carries_a_heat_detector(catlin_model):
    detector = next(item for item in _alarms(catlin_model) if item.tag == "AL-G-HEAT")
    assert detector.kind is AlarmKind.HEAT
    assert detector.room == "RM-GARAGE"
    garage = next(room for room in catlin_model.rooms if room.tag == "RM-GARAGE")
    assert garage.occupancy == Occupancy.GARAGE.value


def test_every_alarm_names_an_unswitched_circuit(catlin_solar_model):
    """R314.4 wants alarms on an unswitched circuit. The house's ride CKT-LT-BACKUP, which
    survives an outage; the detached garage's is on its own subpanel's lighting circuit (a
    backup circuit there would be a second supply, 225.30), never the GFCI CKT-RC-GARAGE."""
    circuits = {circuit.tag: circuit for circuit in catlin_solar_model.plan.library.circuits}
    # Leak, freeze and temperature sensors are battery probes (notes/leak_detectors.md): no circuit.
    for alarm in _alarms(catlin_solar_model):
        if alarm.kind not in (AlarmKind.LEAK, AlarmKind.FREEZE, AlarmKind.TEMPERATURE):
            want = "CKT-LT-GARAGE" if alarm.tag == "AL-G-HEAT" else "CKT-LT-BACKUP"
            assert alarm.circuit == want, alarm.tag
    backup = circuits["CKT-LT-BACKUP"]
    assert backup.backup_tier is not None and backup.poles == 1


def test_the_alarms_reconcile_against_the_panel_schedule(catlin_model):
    """``electrical.circuit_refs`` walks alarms too: an alarm naming a nonexistent circuit
    is a finding."""
    from typehaus.checks.mep.electrical_circuit_refs import circuit_refs

    findings = circuit_refs(_context(catlin_model))
    assert not [f for f in findings if f.result is Result.FAIL]

    broken = catlin_model.plan.by_tag("AL-G-HEAT").model_copy(
        update={"circuit": "CKT-NOT-A-CIRCUIT"})
    patched = catlin_model.plan.with_elements(
        "garage", [broken if element.tag == "AL-G-HEAT" else element
                   for element in catlin_model.plan.storey_elements("garage")])
    ctx = _context(catlin_model)
    failures = [f for f in circuit_refs(
        type(ctx)(plan=patched, model=catlin_model, preferences=ctx.preferences,
                  profile=ctx.profile)) if f.result is Result.FAIL]
    assert [f.element_tags for f in failures] == [("AL-G-HEAT",)]


# --- 3. the rule --------------------------------------------------------------------------

def test_the_garage_rules_pass_on_the_house_as_built(catlin_model):
    """The code rule is R315.2.1's CO coverage; the heat detector is the owner's standard
    (Minn. R. 1309 R314/R315 ask for none; the old "R315.2.2" is alterations and repairs)."""
    from typehaus.checks.advisory.garage_heat import garage_heat_alarm
    from typehaus.checks.code.residential.alarms import garage_heat_and_co_alarms

    code = garage_heat_and_co_alarms(_context(catlin_model))
    assert code and all(f.result is Result.PASS for f in code)
    assert all("CO alarm" in f.message and f.code_ref == "R315.2.1" for f in code)
    [heat] = garage_heat_alarm(_context(catlin_model))
    assert heat.result is Result.PASS and "owner standard" in heat.message


def test_the_heat_advisory_fails_when_the_detector_is_missing(catlin_model):
    """A rule that only ever passes proves nothing — remove the detector and it must fail."""
    from typehaus.checks.advisory.garage_heat import garage_heat_alarm

    ctx = _context(catlin_model)
    stripped = catlin_model.plan.with_elements(
        "garage", [element for element in catlin_model.plan.storey_elements("garage")
                   if element.tag != "AL-G-HEAT"])
    findings = garage_heat_alarm(
        type(ctx)(plan=stripped, model=catlin_model, preferences=ctx.preferences,
                  profile=ctx.profile))
    failures = [f for f in findings if f.result is Result.FAIL]
    assert [f.element_tags for f in failures] == [("RM-GARAGE",)]
    assert "no heat detector" in failures[0].message
    # A house that asks for none is not graded on one.
    assert [f.result for f in garage_heat_alarm(check_context(
        stripped, catlin_model))] == [Result.NOT_APPLICABLE]


def test_a_heat_detector_does_not_satisfy_the_bedroom_smoke_rule(catlin_model):
    """R314's filter is (SMOKE, COMBO), so a HEAT alarm is correctly invisible to it — a
    garage detector must never be mistaken for a bedroom's smoke alarm."""
    from typehaus.checks.code.residential.alarms import smoke_and_co_alarm_placement

    ctx = _context(catlin_model)
    # Re-kind every bedroom alarm on the second storey to HEAT: the rule must go red.
    retyped = [element.model_copy(update={"kind": AlarmKind.HEAT})
               if element.element_kind == "Alarm" else element
               for element in catlin_model.plan.storey_elements("second")]
    patched = catlin_model.plan.with_elements("second", retyped)
    findings = smoke_and_co_alarm_placement(
        type(ctx)(plan=patched, model=catlin_model, preferences=ctx.preferences,
                  profile=ctx.profile))
    failed = {tag for f in findings if f.result is Result.FAIL for tag in f.element_tags}
    assert {"RM-S-BED1", "RM-S-BED2", "RM-S-BED3", "RM-S-SUITE"} <= failed


# --- 4. the drawing -----------------------------------------------------------------------

def test_the_detector_draws_as_HD_at_the_room_seed(catlin_floorplan, catlin_model):
    from typehaus.emit.draw.floorplan import _in

    scene = catlin_floorplan("garage")
    labels = [node for node in scene.nodes if getattr(node, "content", None) == "HD"]
    assert len(labels) == 1
    garage = catlin_model.plan.by_tag("RM-GARAGE")
    seed_x, seed_y = garage.seed.xy_m
    # Drawn beside the glyph, which is at the seed. The label takes the first side of the
    # glyph that clears every block, so WHICH side is a layout outcome and only the
    # distance is the contract: the caption stays attached to its symbol.
    seed = _in((seed_x, seed_y))
    assert abs(labels[0].anchor[0] - seed[0]) < 12.0, "HD label drifted off its glyph"
    assert abs(labels[0].anchor[1] - seed[1]) < 12.0, "HD label drifted off its glyph"
    # ...and no smoke label snuck into the garage alongside it.
    assert not [node for node in scene.nodes
                if getattr(node, "content", None) in ("SD", "SD/CO")]
