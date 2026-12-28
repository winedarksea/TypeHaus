"""Two-sided tests for the code rules added by the coverage expansion.

Every rule here gets three tests, following the convention ``test_stair_code_checks``
established: one geometry that passes, the *same* geometry with exactly one number moved
that fails, and one with a datum missing that reports UNKNOWN.

The one-field-moved discipline is the point. A rule that always fails is as useless as one
that always passes, and both look identical from a single-sided test; changing one number
and watching the verdict flip is what proves the rule is reading that number.

The UNKNOWN half is not optional either. Every rule in this batch has a written "cannot
evaluate" clause, and a rule that quietly passes when its input is missing is worse than no
rule — it makes a claim about a house nobody measured.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from typehaus.checks.code.mn_energy import air_leakage
from typehaus.checks.code.residential.alarms import (
    alarm_on_every_storey,
    co_alarm_outside_sleeping_areas,
)
from typehaus.checks.code.residential.attic import attic_access
from typehaus.checks.code.residential.attic_ventilation import attic_ventilation
from typehaus.checks.code.residential.circulation import hallway_width
from typehaus.checks.code.residential.egress import (
    egress_windows,
    exterior_door_landing,
    landing_step_verdict,
)
from typehaus.checks.code.residential.egress_door import (
    egress_door_designated,
    egress_door_height,
    egress_door_width,
)
from typehaus.checks.code.residential.egress_storey import basement_storey_egress
from typehaus.checks.code.residential.fall_protection import (
    guard_opening_limit,
    raised_surface_guard_height,
    window_fall_protection,
)
from typehaus.checks.code.residential.fire_separation import (
    floor_assembly_protection,
    garage_separation,
)
from typehaus.checks.code.residential.glazing import safety_glazing
from typehaus.checks.code.residential.rules import ceiling_height
from typehaus.checks.code.residential.stairs import stair_handrail
from typehaus.checks.code.residential.ventilation import (
    bathroom_exhaust,
    habitable_light_and_ventilation,
)
from typehaus.checks.code.residential.whole_house_ventilation import whole_house_ventilation
from typehaus.checks.code.residential.window_well import window_well
from typehaus.checks.mep.electrical_code import afci_branch_circuits, gfci_locations
from typehaus.checks.mep.exhaust import dryer_exhaust
from typehaus.checks.mep.water_heater import water_heater_relief
from typehaus.checks.registry import Preferences
from typehaus.findings import Result
from typehaus.jurisdictions import get_profile
from typehaus.model.enums import AlarmKind, Occupancy, WindowOperation
from typehaus.model.refs import FollowRoof
from typehaus.quantities import ft, inch


def _results(findings) -> list[Result]:
    return [f.result for f in findings]


def _window_library(operation: str = "casement"):
    from typehaus.model.types import WindowType

    return SimpleNamespace(window_types=[
        WindowType(tag="WT", width=ft(3), height=ft(2, 6), operation=operation)])


# --- R311.6 hallway width ----------------------------------------------------------------

def _hall(width_m: float, length_m: float = 4.0, occupancy: str = "hallway"):
    ring = ((0.0, 0.0), (length_m, 0.0), (length_m, width_m), (0.0, width_m))
    room = SimpleNamespace(tag="RM-HALL", storey="main", occupancy=occupancy,
                           clear_face=ring, area_m2=width_m * length_m, conditioned=True)
    return SimpleNamespace(model=SimpleNamespace(rooms=[room], roofs=()))


def test_hallway_width_passes_at_thirty_six_inches():
    assert _results(hallway_width(_hall(ft(3).meters + 0.01))) == [Result.PASS]


def test_hallway_width_fails_when_the_corridor_pinches_below_thirty_six():
    """One number moved: 36" to 34". A 34" hall is the classic 2x4-partition-plus-drywall
    mistake, and it is measured on the *clear face*, which is where the tape goes."""
    findings = hallway_width(_hall(ft(2, 10).meters))
    assert _results(findings) == [Result.FAIL]
    assert "34" in findings[0].message and "RM-HALL" in findings[0].message


def test_hallway_width_is_unknown_when_no_hallway_resolves():
    findings = hallway_width(_hall(1.0, occupancy="living"))
    assert _results(findings) == [Result.UNKNOWN]


# --- R310.1 basement escape --------------------------------------------------------------

def _egress_ctx(*, grade_ft: float | None, opening_w: float, opening_h: float,
                sill_m: float = 0.9, is_door: bool = False, base_ft: float = -9.0):
    storeys = [SimpleNamespace(tag="basement", elevation=ft(-9)),
               SimpleNamespace(tag="main", elevation=ft(0))]
    room = SimpleNamespace(element_kind="Room", tag="RM-B-REC",
                           occupancy=Occupancy.LIVING)
    wall = SimpleNamespace(tag="W-B-S", storey="basement", is_foundation=True,
                           thickness_m=0.3, axis=((0.0, 0.0), (6.0, 0.0)),
                           assembly="A-FOUND", base_ref_z_m=ft(base_ft).meters)
    opening = SimpleNamespace(tag="WIN-B-REC", host_wall="W-B-S", is_door=is_door,
                              type_ref=None if is_door else "WT",
                              width_m=opening_w, height_m=opening_h, sill_m=sill_m,
                              center_along_m=3.0)
    site = SimpleNamespace(grade=None if grade_ft is None else ft(grade_ft), spot_elevations=())
    plan = SimpleNamespace(
        storeys=storeys,
        storey_elements=lambda tag: [room] if tag == "basement" else [],
        project=SimpleNamespace(site=site),
        # One structure, so every storey is its own level — which is what `level_of` answers
        # for any house that authors no second building.
        level_of=lambda tag: (tag,),
        instances_of=lambda kind: [], library=_window_library(),
    )
    model = SimpleNamespace(rooms=[], openings=[opening], walls=[wall], solids=[], plan=plan,
                            wall=lambda tag: wall if tag == "W-B-S" else None)
    return SimpleNamespace(plan=plan, model=model)


def test_basement_egress_passes_on_a_compliant_opening():
    # 36" x 30" = 7.5 sf, past R310.2.1's 5 sf grade-floor minimum.
    ctx = _egress_ctx(grade_ft=0.0, opening_w=0.914, opening_h=0.762)
    assert _results(basement_storey_egress(ctx)) == [Result.PASS]


def test_basement_egress_fails_when_the_opening_is_too_small():
    """One number moved: the 30" height drops to 18", taking the net clear area under
    R310.2.1 and the height under its own 24" minimum."""
    ctx = _egress_ctx(grade_ft=0.0, opening_w=0.914, opening_h=0.457)
    findings = basement_storey_egress(ctx)
    assert _results(findings) == [Result.FAIL]
    assert "RM-B-REC" in findings[0].message


def test_escape_area_follows_the_ground_beside_the_opening():
    """R310.2.1 (mn-irc-2018-cape-paraphrase.md): 5.0 sf at a grade-floor or below-grade
    opening, 5.7 above. 24" x 31.8" clear is 5.3 sf; R202's grade floor is a sill within 44"."""
    from typehaus.checks.code.residential.egress import meets_escape_sizes

    def meets(grade_ft, **kw):
        ctx = _egress_ctx(grade_ft=grade_ft, opening_w=0.6096, opening_h=0.8077, **kw)
        return meets_escape_sizes(ctx, ctx.model.openings[0])

    assert meets(0.0)          # the sill, 6' below grade
    assert meets(-9.5)         # 41" over the ground beside it
    assert not meets(-18.0)    # a storey up
    # A wall on its footing, 8" below the floor: 50" off its base is 42" off the floor.
    assert meets(0.0, sill_m=inch(50).meters, base_ft=-9 - 8 / 12)
    assert not meets(0.0, sill_m=inch(50).meters)


def test_basement_egress_is_unknown_without_a_grade_datum():
    """No grade means no way to know the storey is a basement — and a rule that assumed it
    was not would silently exempt every below-grade room in the house."""
    ctx = _egress_ctx(grade_ft=None, opening_w=0.914, opening_h=0.762)
    assert _results(basement_storey_egress(ctx)) == [Result.UNKNOWN]


def test_basement_egress_follows_a_door_to_its_landing():
    """An exterior door no longer passes by itself (decision #156): the check follows it to the
    floor it lands on. With no modelled landing that is UNKNOWN, never a FAIL against a door
    it cannot see, nor the old free PASS (catlin's court route: test_egress_route.py)."""
    door = _egress_ctx(grade_ft=0.0, opening_w=0.9, opening_h=2.0, is_door=True)
    door.model.solids, door.model.floors, door.model.stairs = [], [], []
    door.model.walls[0].base_ref_z_m = ft(-9).meters
    assert _results(basement_storey_egress(door)) == [Result.UNKNOWN]


# --- R314.3 / R315.3 alarms --------------------------------------------------------------

def _alarm_ctx(rooms, alarms, *, building_kind="dwelling"):
    """A one-storey plan stub. ``building_kind`` is the axis R314.3's scope now reads first:
    a storey of an accessory structure is outside the dwelling unit whatever is filed on it."""
    by_storey = {"main": list(rooms) + list(alarms)}
    building = SimpleNamespace(tag="b1", name="B1", kind=building_kind)
    return SimpleNamespace(
        plan=SimpleNamespace(storeys=[SimpleNamespace(tag="main", elevation=ft(0))],
                             storey_elements=lambda tag: by_storey.get(tag, []),
                             building_of=lambda tag: building.tag,
                             building=lambda tag: building if tag == building.tag else None),
        model=SimpleNamespace(rooms=[], walls=[], floors=[], stairs=[], canvas_objects=[],
                              solids=[]),
        profile=get_profile("mn-2020"),
    )


def _room(tag, occupancy):
    return SimpleNamespace(element_kind="Room", tag=tag, occupancy=Occupancy(occupancy))


def _alarm(tag, kind, room, circuit="CKT-A"):
    return SimpleNamespace(element_kind="Alarm", tag=tag, kind=AlarmKind(kind),
                           room=room, circuit=circuit)


def test_every_storey_alarm_passes_with_a_hardwired_smoke_alarm():
    ctx = _alarm_ctx([_room("RM-REC", "living")], [_alarm("AL-1", "smoke", "RM-REC")])
    assert _results(alarm_on_every_storey(ctx)) == [Result.PASS]


def test_every_storey_alarm_fails_on_a_storey_with_none():
    """The basement case: dwelling space, no bedroom, no alarm. The older rule only visits
    storeys that have a bedroom on them, so this storey was never looked at."""
    ctx = _alarm_ctx([_room("RM-REC", "living")], [])
    findings = alarm_on_every_storey(ctx)
    assert _results(findings) == [Result.FAIL]
    assert "basements" in findings[0].message


def test_every_storey_alarm_fails_on_an_alarm_with_no_circuit():
    """R314.4: primary power from the building wiring. One field moved — the circuit goes
    away — and an alarm that cannot be interconnected stops counting."""
    ctx = _alarm_ctx([_room("RM-REC", "living")],
                     [_alarm("AL-1", "smoke", "RM-REC", circuit=None)])
    findings = alarm_on_every_storey(ctx)
    assert _results(findings) == [Result.FAIL]
    assert "R314.4" in findings[0].message


def test_every_storey_alarm_scope_passes_a_garage_only_storey():
    ctx = _alarm_ctx([_room("RM-GARAGE", "garage")], [])
    findings = alarm_on_every_storey(ctx)
    assert _results(findings) == [Result.PASS]
    assert "does not reach it" in findings[0].message


def test_every_storey_alarm_is_unknown_on_a_storey_with_no_rooms():
    ctx = _alarm_ctx([], [])
    assert _results(alarm_on_every_storey(ctx)) == [Result.UNKNOWN]


def test_every_storey_alarm_scope_passes_an_accessory_buildings_storey():
    """The building axis, which outranks the rooms. A storey of a detached garage or a porch
    needs no alarm however it is occupied — and unlike the occupancy test above, this answers
    for a storey holding NO rooms, which used to be the UNKNOWN directly below. Eight of
    catlin's storeys are exactly that case."""
    ctx = _alarm_ctx([], [], building_kind="accessory")
    findings = alarm_on_every_storey(ctx)
    assert _results(findings) == [Result.PASS]
    assert "does not reach it" in findings[0].message


def test_co_alarm_passes_outside_the_sleeping_area_and_fails_inside_it():
    outside = _alarm_ctx([_room("RM-BED", "bedroom"), _room("RM-HALL", "hallway")],
                         [_alarm("AL-CO", "co", "RM-HALL")])
    assert _results(co_alarm_outside_sleeping_areas(outside)) == [Result.PASS]
    # One field moved: the same alarm, in the bedroom instead of the hall.
    inside = _alarm_ctx([_room("RM-BED", "bedroom"), _room("RM-HALL", "hallway")],
                        [_alarm("AL-CO", "co", "RM-BED")])
    findings = co_alarm_outside_sleeping_areas(inside)
    assert _results(findings) == [Result.FAIL]
    assert "outside each separate sleeping area" in findings[0].message


# --- R303.1 light and ventilation ---------------------------------------------------------

def _light_ctx(glazed_w: float, glazed_h: float, *, operation: str = "casement",
               area_m2: float = 20.0, lumens: float | None = None,
               erv_cfm: float | None = None, window_type_resolves: bool = True,
               occupancy: str = "bedroom"):
    """A room with one window, and optionally what R303.1's exceptions need.

    The exception's inputs default to absent, which is the state that matters most: a room
    short of glazing and with no artificial light stated has no lawful path and must FAIL.
    Pass ``lumens``/``erv_cfm`` to build the room that does.

    The room's glazing totals are computed here with ``resolve.room_openings``, the same
    call ``resolve_rooms`` makes, rather than being hand-set: the check reads the totals off
    the room now, so a fixture that made them up would stop exercising the geometry that
    produces them. ``window_type_resolves=False`` is the unresolvable-type case, and it has
    to be set BEFORE the totals are taken, exactly as it would be in a real model — emptying
    the library afterwards would leave a room that had already been given its numbers.
    """
    from typehaus.model.enums import DeviceKind, EquipmentKind
    from typehaus.resolve.room_openings import room_glazing_areas

    ring = ((0.0, 0.0), (5.0, 0.0), (5.0, area_m2 / 5.0), (0.0, area_m2 / 5.0))
    room = SimpleNamespace(tag="RM-BED", storey="main", occupancy=occupancy,
                           clear_face=ring, area_m2=area_m2, conditioned=True)
    wall = SimpleNamespace(tag="W-S", storey="main", axis=((0.0, 0.0), (5.0, 0.0)),
                           thickness_m=0.3, is_foundation=False, base_ref_z_m=0.0)
    opening = SimpleNamespace(tag="WIN-1", host_wall="W-S", is_door=False, type_ref="WT",
                              width_m=glazed_w, height_m=glazed_h, sill_m=0.9,
                              center_along_m=2.5)
    window_type = SimpleNamespace(tag="WT",
                                  operation=WindowOperation(operation))
    elements = []
    device_types = []
    equipment_types = []
    if lumens is not None:
        device_types.append(SimpleNamespace(tag="LT-T", lumens=lumens))
        elements.append(SimpleNamespace(element_kind="ElectricalDevice", tag="ED-LT",
                                        kind=DeviceKind.LIGHT, room="RM-BED",
                                        type_ref="LT-T"))
    if erv_cfm is not None:
        equipment_types.append(SimpleNamespace(tag="ERV-T", ventilation_cfm=erv_cfm))
        elements.append(SimpleNamespace(element_kind="Equipment", tag="EQ-ERV",
                                        kind=EquipmentKind.ERV, type_ref="ERV-T"))
    plan = SimpleNamespace(
        library=SimpleNamespace(window_types=[window_type] if window_type_resolves else [],
                                # No doors in this fixture, but the library must carry the
                                # field: `room_glazing_areas` totals glazed EXTERIOR doors
                                # alongside the sash (IRC R202 fenestration).
                                door_types=[],
                                electrical_device_types=device_types,
                                equipment_types=equipment_types),
        all_elements=lambda: elements, storey_elements=lambda tag: [],
        project=SimpleNamespace(site=SimpleNamespace(grade=None)),
        instances_of=lambda cls: tuple(e for e in elements if isinstance(e, cls)),
        storeys=[SimpleNamespace(tag="main", elevation=ft(0), default_ceiling_height=ft(9))])
    # No walls: the CFA is the room itself, and no duct means the rating is graded.
    model = SimpleNamespace(rooms=[room], roofs=(), openings=[opening], walls=[], ducts=[],
                            canvas_objects=[], solids=[],
                            wall=lambda tag: wall if tag == "W-S" else None)
    plan.storey_elements = lambda tag: []
    model.plan = plan
    glazing = room_glazing_areas(plan, model, room)
    room.glazed_area_m2 = glazing[0] if glazing else None
    room.operable_glazed_area_m2 = glazing[1] if glazing else None
    return SimpleNamespace(plan=plan, model=model, profile=get_profile("mn-2020"))


def test_habitable_light_passes_with_eight_percent_glazing():
    # 20 m2 = 215 sf; 8% is 17.2 sf. A 1.5 x 1.5 m casement is 24 sf, and half of it
    # (12 sf openable) clears the 4% = 8.6 sf openable requirement.
    assert _results(habitable_light_and_ventilation(_light_ctx(1.5, 1.5))) == [Result.PASS]


def test_habitable_light_fails_when_the_glazing_drops_under_eight_percent():
    findings = habitable_light_and_ventilation(_light_ctx(0.6, 0.6))
    assert _results(findings) == [Result.FAIL]
    assert "8%" in findings[0].message
    # ...and says why the lawful alternative is not open to it, rather than only the shortfall.
    assert "Exception 2 is not available" in findings[0].message


def test_habitable_light_fails_on_fixed_glass_that_passes_the_light_test():
    """The half that fails independently: a wall of fixed glass is all the daylight the code
    asks for and none of the ventilation, which is how a modern elevation gets written up."""
    findings = habitable_light_and_ventilation(_light_ctx(1.5, 1.5, operation="fixed"))
    assert _results(findings) == [Result.FAIL]
    assert "openable" in findings[0].message


def test_r303_exception_1_waives_openable_area_without_a_room_supply_terminal():
    """Exception 1 asks for no R310 opening and an installed whole-house system — not a
    supply register in the room. A sleeping room keeps its R310 opening and gets no waiver."""
    findings = habitable_light_and_ventilation(
        _light_ctx(1.5, 1.5, operation="fixed", erv_cfm=60.0, occupancy="office"))
    assert _results(findings) == [Result.PASS]
    assert "Exception 1 applies" in findings[0].message
    findings = habitable_light_and_ventilation(
        _light_ctx(1.5, 1.5, operation="fixed", erv_cfm=60.0))
    assert _results(findings) == [Result.FAIL]
    assert "R310" in findings[0].message


def test_r303_exception_1_carries_a_windowless_room_that_is_lit_and_ventilated():
    """R303.1 Exception 2 — Exception 1 plus 6 fc of artificial light.

    A 215 sf room at CU 0.60 x LLF 0.80 needs 6 x 215 / 0.48 = 2,688 lm to reach 6 fc, and
    the whole-house rate for one 215 sf conditioned room with one bedroom is 6.5 + 15 = 22
    cfm. This room clears both, so the glazing is not required and the finding is a PASS
    that names the exception.
    """
    findings = habitable_light_and_ventilation(
        _light_ctx(0.6, 0.6, lumens=3000.0, erv_cfm=60.0, occupancy="office"))
    assert _results(findings) == [Result.PASS]
    assert "Exception 2" in findings[0].message


def test_r303_exception_1_fails_a_room_the_lighting_cannot_carry():
    """Lit, ventilated, and still short: the exception is adjudicated, not granted on
    presence. 1,000 lm over 215 sf is 2.2 fc against the 6 fc required."""
    findings = habitable_light_and_ventilation(
        _light_ctx(0.6, 0.6, lumens=1000.0, erv_cfm=60.0, occupancy="office"))
    assert _results(findings) == [Result.FAIL]
    assert "short of the 6 fc" in findings[0].message


def test_r303_exception_1_is_unknown_when_a_fixture_states_no_lumens():
    """A fixture with no photometrics is a gap in the model, not a dark room — UNKNOWN,
    never a PASS and never a FAIL."""
    findings = habitable_light_and_ventilation(
        _light_ctx(0.6, 0.6, lumens=None, erv_cfm=60.0, occupancy="office"))
    assert _results(findings) == [Result.FAIL]  # no luminaire at all: exception unavailable
    ctx = _light_ctx(0.6, 0.6, lumens=900.0, erv_cfm=60.0, occupancy="office")
    ctx.plan.library.electrical_device_types[0].lumens = None
    findings = habitable_light_and_ventilation(ctx)
    assert _results(findings) == [Result.UNKNOWN]
    assert "no lumens" in findings[0].message


def test_r303_exception_1_passes_on_rated_fixtures_alone_beside_an_unrated_one():
    """An unrated fixture only adds light: rated lumens that clear 6 fc carry the room."""
    from typehaus.model.enums import DeviceKind

    ctx = _light_ctx(0.6, 0.6, lumens=3000.0, erv_cfm=60.0, occupancy="office")
    ctx.plan.library.electrical_device_types.append(SimpleNamespace(tag="LT-U", lumens=None))
    ctx.plan.all_elements().append(SimpleNamespace(
        element_kind="ElectricalDevice", tag="ED-LT-U", kind=DeviceKind.LIGHT,
        room="RM-BED", type_ref="LT-U"))
    findings = habitable_light_and_ventilation(ctx)
    assert _results(findings) == [Result.PASS]
    assert "counting only rated fixtures; ED-LT-U" in findings[0].message


def test_habitable_light_is_unknown_when_a_window_type_does_not_resolve():
    """A room whose glazing cannot be totalled is not a room with no glazing.

    The flag is passed to the fixture rather than the library being emptied afterwards,
    because the totals are taken at resolve now: a room built with a resolvable type and
    then robbed of it would carry the numbers it was already given, which is not a state a
    real model can be in."""
    ctx = _light_ctx(1.5, 1.5, window_type_resolves=False)
    assert _results(habitable_light_and_ventilation(ctx)) == [Result.UNKNOWN]


# --- N1102.4.1.2 air leakage --------------------------------------------------------------

def _leakage_ctx(**prefs):
    return SimpleNamespace(preferences=Preferences(**prefs), profile=get_profile("mn-2020"))


def test_air_leakage_passes_at_three_ach50_and_fails_above_it():
    assert _results(air_leakage(_leakage_ctx(ach50=3.0))) == [Result.PASS]
    findings = air_leakage(_leakage_ctx(ach50=3.1))
    assert _results(findings) == [Result.FAIL]
    assert "3" in findings[0].message


def test_air_leakage_is_unknown_with_no_blower_door_result():
    assert _results(air_leakage(_leakage_ctx())) == [Result.UNKNOWN]


def test_air_leakage_is_unknown_when_only_cfm50_is_authored():
    """Converting CFM50 to ACH50 needs a conditioned volume this engine does not resolve.
    Guessing one would turn a measured number into an estimated verdict."""
    findings = air_leakage(_leakage_ctx(cfm50=900.0))
    assert _results(findings) == [Result.UNKNOWN]
    assert "conditioned volume" in findings[0].message


# --- the reference house ------------------------------------------------------------------

NEW_CHECKS = (
    hallway_width, basement_storey_egress, exterior_door_landing,
    raised_surface_guard_height, window_fall_protection, alarm_on_every_storey,
    co_alarm_outside_sleeping_areas, garage_separation, floor_assembly_protection,
    habitable_light_and_ventilation, bathroom_exhaust, whole_house_ventilation,
    air_leakage, gfci_locations, attic_access, attic_ventilation, safety_glazing,
    stair_handrail, guard_opening_limit, afci_branch_circuits, window_well,
    dryer_exhaust, water_heater_relief,
)


@pytest.mark.slow
@pytest.mark.parametrize("check_fn", NEW_CHECKS, ids=lambda fn: fn.__name__)
def test_every_new_rule_actually_evaluates_something_on_the_reference_house(
        check_fn, catlin_ctx):
    """``report.ran`` proves a check was called, not that it looked at anything.

    A rule whose applicability filter is one predicate too narrow runs, emits nothing, and
    reports as covered forever — which is the failure mode the checklist meta-tests cannot
    see. Every rule here must have an opinion about this house.
    """
    findings = check_fn(catlin_ctx)
    assert findings, f"{check_fn.__name__} emitted no finding on the reference house"


@pytest.mark.slow
@pytest.mark.parametrize("check_fn", NEW_CHECKS, ids=lambda fn: fn.__name__)
def test_every_new_rule_cites_its_section(check_fn, catlin_ctx):
    for finding in check_fn(catlin_ctx):
        assert finding.code_ref, f"{check_fn.__name__} emitted an uncited finding"


# --- schema-dependent rules ---------------------------------------------------------------
#
# The rules below could not exist before the model grew a field to answer them. Each one had
# a placeholder that reported UNKNOWN forever, which is the right answer to "is this guard
# safe" when nothing in the model can describe a guard's infill — and the wrong answer to
# keep once something can.

def _railing(tag, **kw):
    from _railing_fixtures import railing

    return railing(tag, height=inch(36), post_spacing=ft(4), **kw)


def _railing_ctx(railings, stairs=()):
    """A ctx whose model carries the railings' *resolved* geometry, not just the elements.

    ``guard_opening_limit`` cross-checks its verdict against the drawn infill, so a ctx with
    no solids in it would exercise only half the rule — and the half that was already there
    when the balcony guard passed on an authored field while drawing nothing.
    """
    from _railing_fixtures import resolve_railings

    model = resolve_railings(railings, stairs=stairs)
    return SimpleNamespace(plan=model.plan, model=model)


def test_guard_opening_limit_passes_at_four_inches_and_fails_above_it():
    tight = _railing_ctx([_railing("RL-A", infill="balusters", baluster_spacing=inch(4))])
    assert _results(guard_opening_limit(tight)) == [Result.PASS]
    # One number moved: 4" to 4.5". This is the cable-rail failure, and it is the reason
    # a height-only guard check is not a guard check.
    loose = _railing_ctx([_railing("RL-A", infill="cable", baluster_spacing=inch(4.5))])
    findings = guard_opening_limit(loose)
    assert _results(findings) == [Result.FAIL]
    assert "4.5" in findings[0].message


def test_guard_opening_limit_is_unknown_when_the_infill_is_unstated():
    findings = guard_opening_limit(_railing_ctx([_railing("RL-A")]))
    assert _results(findings) == [Result.UNKNOWN]


def test_guard_opening_limit_passes_a_solid_panel_with_no_spacing_to_measure():
    """A panel admits nothing by construction, so demanding a baluster_spacing from one
    would be demanding a measurement of something that does not exist."""
    findings = guard_opening_limit(_railing_ctx([_railing("RL-A", infill="panel")]))
    assert _results(findings) == [Result.PASS]


def _stair(tag="ST-1", risers=14):
    # ``members=()`` because the railing resolver now rakes a ``serves_stair`` rail along
    # this stair's nosing line: an empty flight has no walkline, so every post falls back to
    # the authored base elevation — which is exactly the flat geometry these handrail-band
    # assertions were written against.
    return SimpleNamespace(tag=tag, riser_count=risers, members=())


def test_handrail_passes_in_band_and_fails_outside_it():
    rail = _railing("RL-H", role="handrail", serves_stair="ST-1", top_height=inch(36),
                    graspable_profile="type-I")
    assert _results(stair_handrail(_railing_ctx([rail], [_stair()]))) == [Result.PASS]
    # One number moved: 36" to 32", under R311.7.8.1's 34" floor.
    low = _railing("RL-H", role="handrail", serves_stair="ST-1", top_height=inch(32),
                   graspable_profile="type-I")
    findings = stair_handrail(_railing_ctx([low], [_stair()]))
    assert _results(findings) == [Result.FAIL]
    assert "34" in findings[0].message


def test_handrail_distinguishes_a_missing_rail_from_an_unmodeled_one():
    """A house with handrails, one flight without: a deficiency. A house that has never
    authored a handrail role: a modeling gap. Collapsing them would fail every house that
    has not adopted the field."""
    elsewhere = _railing("RL-H", role="handrail", serves_stair="ST-OTHER",
                         top_height=inch(36), graspable_profile="type-I")
    missing = stair_handrail(_railing_ctx([elsewhere], [_stair()]))
    assert _results(missing) == [Result.FAIL]

    unmodeled = stair_handrail(_railing_ctx([_railing("RL-G")], [_stair()]))
    assert _results(unmodeled) == [Result.UNKNOWN]


def test_handrail_scope_passes_a_flight_under_four_risers():
    findings = stair_handrail(_railing_ctx([], [_stair(risers=3)]))
    assert _results(findings) == [Result.PASS]


def test_safety_glazing_fails_an_untempered_glazed_door_and_passes_a_tempered_one():
    from typehaus.model.types import DoorType

    def _ctx(tempered):
        door_type = DoorType(tag="DT-G", width=ft(3), height=ft(7), glazed=True,
                             tempered=tempered)
        opening = SimpleNamespace(tag="D-1", is_door=True, type_ref="DT-G",
                                  host_wall="W-1", width_m=0.9, height_m=2.0, sill_m=0.0,
                                  center_along_m=1.0)
        return SimpleNamespace(
            plan=SimpleNamespace(
                library=SimpleNamespace(window_types=[], door_types=[door_type]),
                storeys=[SimpleNamespace(tag="main", elevation=ft(0))]),
            model=SimpleNamespace(rooms=[], openings=[opening], stairs=[],
                                  wall=lambda tag: None),
        )

    findings = safety_glazing(_ctx(False))
    assert _results(findings) == [Result.FAIL]
    assert findings[0].code_ref == "R308.4.1"
    assert _results(safety_glazing(_ctx(True))) == [Result.PASS]


def test_a_window_s_sill_is_read_from_the_floor_not_the_wall_base():
    """28" up a wall standing 8" below the floor is 20" over it: R312.2's 24" and, at 16 sf
    with the sill under 18", R308.4.3 both read the floor."""
    from typehaus.model.types import WindowType

    def _ctx(sill_in, base_in):
        window = WindowType(tag="WT-1", width=ft(4), height=ft(4), operation="casement",
                            fall_protection="none")
        opening = SimpleNamespace(tag="WIN-1", kind="window", is_door=False, type_ref="WT-1",
                                  host_wall="W-1", width_m=1.22, height_m=1.22,
                                  sill_m=inch(sill_in).meters, center_along_m=1.0)
        wall = SimpleNamespace(tag="W-1", storey="main", thickness_m=0.2,
                               depth_layers=lambda: [],
                               axis=[(0.0, 0.0), (3.0, 0.0)], base_ref_z_m=inch(base_in).meters)
        return SimpleNamespace(
            plan=SimpleNamespace(
                library=SimpleNamespace(window_types=[window], door_types=[]),
                storeys=[SimpleNamespace(tag="main", elevation=ft(0))],
                instances_of=lambda kind: [],
                project=SimpleNamespace(site=SimpleNamespace(grade=ft(-10)))),
            model=SimpleNamespace(rooms=[], openings=[opening], stairs=[],
                                  wall=lambda tag: wall))

    assert _results(window_fall_protection(_ctx(28, 0))) == [Result.PASS]
    assert _results(window_fall_protection(_ctx(28, -8))) == [Result.FAIL]
    assert _results(safety_glazing(_ctx(24, 0))) == [Result.PASS]
    assert _results(safety_glazing(_ctx(24, -8))) == [Result.FAIL]


@pytest.mark.parametrize(("sill_in", "finish_in", "expected"), [
    (24, 0.5, Result.FAIL), (26, 0.5, Result.PASS), (26, None, Result.UNKNOWN)])
def test_window_fall_protection_reads_the_finished_floor_not_the_joists(
        monkeypatch, sill_in, finish_in, expected):
    """3/4" subfloor and a covering stand on the joists the sill is authored from."""
    from typehaus.checks.code.residential import _common
    from typehaus.model.types import WindowType
    from typehaus.resolve.walking_surface import FloorSurface

    surface = FloorSurface("FS-1", inch(0.75).meters, "RM-1", "carpet", finish_in)
    monkeypatch.setattr(_common, "surfaces_at", lambda model, point: [surface])
    window = WindowType(tag="WT-1", width=ft(3), height=ft(4), operation="casement",
                        fall_protection="none")
    opening = SimpleNamespace(tag="WIN-1", is_door=False, type_ref="WT-1", host_wall="W-1",
                              width_m=0.9, sill_m=inch(sill_in).meters, center_along_m=1.0)
    wall = SimpleNamespace(tag="W-1", storey="main", thickness_m=0.2, base_ref_z_m=0.0,
                           depth_layers=lambda: [], axis=[(0.0, 0.0), (3.0, 0.0)])
    ctx = SimpleNamespace(
        plan=SimpleNamespace(
            library=SimpleNamespace(window_types=[window]),
            storeys=[SimpleNamespace(tag="main", elevation=ft(0))],
            instances_of=lambda kind: [],
            project=SimpleNamespace(site=SimpleNamespace(grade=ft(-10)))),
        model=SimpleNamespace(openings=[opening], floors=[surface], wall=lambda tag: wall))

    assert _results(window_fall_protection(ctx)) == [expected]


def test_safety_glazing_near_a_stair_measures_the_bottom_edge_over_the_TREAD():
    """R308.4.6/.7 have two conditions, not one: within 60" of the walking surface AND the
    bottom exposed edge less than 36" above the plane of *that* surface.

    The height half was missing until 2026-09-03, and the horizontal test alone made every
    window on a storey ABOVE an exterior flight hazardous — catlin's WIN-M-LIV-S1 failed on
    a flight to grade whose nearest tread is 2'-1" BELOW the window's own floor. Both sides
    are asserted here so the rule can rot into neither always-fail nor always-pass.
    """
    from typehaus.model.types import WindowType
    from typehaus.resolve.model import FramedMember

    def _ctx(tread_z_m):
        window_type = WindowType(tag="WT-1", width=ft(3), height=ft(4), tempered=False)
        opening = SimpleNamespace(tag="WIN-1", kind="window", is_door=False,
                                  type_ref="WT-1", host_wall="W-1", width_m=0.9, height_m=1.2,
                                  sill_m=ft(2, 6).meters, center_along_m=1.0)
        tread = FramedMember("S", "tread-000", "tread", "deck 11x1.5",
                             (0.0, 0.3), (0.9, 0.3), tread_z_m - 0.04, tread_z_m, 0.9)
        stair = SimpleNamespace(tag="ST-1", members=(tread,))
        wall = SimpleNamespace(tag="W-1", storey="main", thickness_m=0.14, base_ref_z_m=0.0,
                               depth_layers=lambda: [],
                               axis=[(0.0, 0.0), (3.0, 0.0)])
        return SimpleNamespace(
            plan=SimpleNamespace(
                instances_of=lambda kind: [],
                library=SimpleNamespace(window_types=[window_type], door_types=[]),
                storeys=[SimpleNamespace(tag="main", elevation=ft(0))]),
            model=SimpleNamespace(rooms=[], openings=[opening], stairs=[stair],
                                  wall=lambda tag: wall),
        )

    # A tread at this storey's own floor: the 2'-6" sill is 30" over it, under 36". Hazard.
    near = safety_glazing(_ctx(0.0))
    assert _results(near) == [Result.FAIL]
    assert near[0].code_ref == "R308.4.7"
    assert "above its walking surface" in near[0].message
    # The same window over a flight dropping to grade: the sill is 55" over the tread.
    assert _results(safety_glazing(_ctx(ft(-2, -1).meters))) == [Result.PASS]


def test_afci_passes_a_protected_circuit_and_fails_an_unprotected_one():
    from typehaus.model.electrical import Circuit
    from typehaus.quantities import pt

    def _ctx(afci):
        circuit = Circuit(uid="CKTAAAAAAA", tag="CKT-BED", panel_ref="ED-PANEL",
                          breaker_amps=15, afci=afci)
        device = SimpleNamespace(element_kind="ElectricalDevice", tag="ED-BED-RC1",
                                 circuit="CKT-BED", position=pt(ft(2), ft(2)),
                                 room="RM-BED")
        room = SimpleNamespace(tag="RM-BED", storey="main", occupancy="bedroom",
                               clear_face=((0.0, 0.0), (3.0, 0.0), (3.0, 3.0), (0.0, 3.0)))
        return SimpleNamespace(
            plan=SimpleNamespace(
                library=SimpleNamespace(circuits=[circuit], fixture_types=[],
                                        appliance_types=[]),
                storeys=[SimpleNamespace(tag="main", elevation=ft(0))],
                storey_elements=lambda tag: [device] if tag == "main" else []),
            model=SimpleNamespace(rooms=[room], canvas_objects=[], roofs=()),
        )

    assert _results(afci_branch_circuits(_ctx(True))) == [Result.PASS]
    findings = afci_branch_circuits(_ctx(False))
    assert _results(findings) == [Result.FAIL]
    assert "CKT-BED" in findings[0].message


def test_afci_does_not_reach_a_240v_or_oversized_circuit():
    """E3902.16 / NEC 210.12 covers 120V single-phase 15- and 20-ampere branch circuits.

    A range, a dryer, a heat pump and an EV charger all land in rooms on the section's list,
    and none of them is what the section is about — there is no AFCI breaker made for most
    of them. Screening on the room alone wrote up eight of these in the catlin panel.
    """
    from typehaus.model.electrical import Circuit
    from typehaus.quantities import pt

    def _ctx(**circuit_kwargs):
        circuit = Circuit(uid="CKTAAAAAAA", tag="CKT-RANGE", panel_ref="ED-PANEL",
                          afci=False, **circuit_kwargs)
        device = SimpleNamespace(element_kind="ElectricalDevice", tag="ED-RANGE",
                                 circuit="CKT-RANGE", position=pt(ft(2), ft(2)),
                                 room="RM-LIVING")
        room = SimpleNamespace(tag="RM-LIVING", storey="main", occupancy="living",
                               clear_face=((0.0, 0.0), (3.0, 0.0), (3.0, 3.0), (0.0, 3.0)))
        return SimpleNamespace(
            plan=SimpleNamespace(
                library=SimpleNamespace(circuits=[circuit], fixture_types=[],
                                        appliance_types=[]),
                storeys=[SimpleNamespace(tag="main", elevation=ft(0))],
                storey_elements=lambda tag: [device] if tag == "main" else []),
            model=SimpleNamespace(rooms=[room], canvas_objects=[], roofs=()),
        )

    # 240V, and a 120V circuit over 20A: both out of scope, so neither is reported at all.
    assert afci_branch_circuits(_ctx(breaker_amps=50, poles=2))[0].result is Result.PASS
    assert afci_branch_circuits(_ctx(breaker_amps=30, poles=1))[0].result is Result.PASS
    # ...while the 120V 20A circuit beside them still fails.
    assert _results(afci_branch_circuits(_ctx(breaker_amps=20, poles=1))) == [Result.FAIL]


def test_dryer_exhaust_passes_a_short_run_and_fails_a_long_one():
    from typehaus.model.enums import DuctSystem
    from typehaus.quantities import pt

    def _ctx(length_ft, turns=0):
        path = [pt(ft(0), ft(0)), pt(ft(length_ft), ft(0))]
        if turns:
            path.append(pt(ft(length_ft), ft(10)))
        run = SimpleNamespace(element_kind="DuctRun", tag="DR-DRYER",
                              system=DuctSystem.DRYER, path=tuple(path))
        dryer = SimpleNamespace(element_kind="Appliance", tag="AP-DRYER",
                                type_ref="AT-DRYER")
        return SimpleNamespace(
            plan=SimpleNamespace(all_elements=lambda: [run, dryer],
                                 library=SimpleNamespace(fixture_types=[], appliance_types=[
                                     SimpleNamespace(tag="AT-DRYER", plan_symbol="dryer")])),
            model=SimpleNamespace(rooms=[]),
        )

    passing = [f for f in dryer_exhaust(_ctx(20)) if f.code_ref == "IMC 504.8.4.1"]
    assert _results(passing) == [Result.PASS]
    # One number moved: 20' to 40', past the 35' budget.
    failing = [f for f in dryer_exhaust(_ctx(40)) if f.code_ref == "IMC 504.8.4.1"]
    assert _results(failing) == [Result.FAIL]
    assert "35'" in failing[0].message


def test_dryer_exhaust_exempts_a_listed_condensing_dryer():
    """IMC 504.1 — the section does not reach a ventless heat-pump dryer.

    Without ``ApplianceType.ductless`` there is nothing to tell one from a vented dryer:
    both draw the dryer symbol with a 240V connection, so the check demanded a duct, and
    the only way to satisfy it would have been to author a hole in the envelope for an
    appliance whose moisture leaves down a drain.
    """
    vented = SimpleNamespace(element_kind="Appliance", tag="AP-DRYER", type_ref="AT-VENTED")
    ductless = SimpleNamespace(element_kind="Appliance", tag="AP-HP-DRYER",
                               type_ref="AT-DUCTLESS")

    def _ctx(dryer, ductless_flag):
        appliance_type = SimpleNamespace(tag=dryer.type_ref, ductless=ductless_flag,
                                         plan_symbol="dryer")
        return SimpleNamespace(
            plan=SimpleNamespace(all_elements=lambda: [dryer],
                                 library=SimpleNamespace(fixture_types=[],
                                                         appliance_types=[appliance_type])),
            model=SimpleNamespace(rooms=[]))

    assert _results(dryer_exhaust(_ctx(vented, False))) == [Result.FAIL]
    findings = dryer_exhaust(_ctx(ductless, True))
    assert _results(findings) == [Result.PASS]
    assert findings[0].code_ref == "IMC 504.1"


def test_dryer_exhaust_charges_elbows_against_the_length_budget():
    """34' of duct passes; the same 34' with one 90-degree turn does not. That is the whole
    point of a *developed* length, and it is what makes a run measured off a tape lie."""
    from typehaus.model.enums import DuctSystem
    from typehaus.quantities import pt

    def _ctx(path):
        run = SimpleNamespace(element_kind="DuctRun", tag="DR-DRYER",
                              system=DuctSystem.DRYER, path=tuple(path))
        return SimpleNamespace(
            plan=SimpleNamespace(all_elements=lambda: [run],
                                 library=SimpleNamespace(fixture_types=[], appliance_types=[])),
            model=SimpleNamespace(rooms=[]))

    straight = [f for f in dryer_exhaust(_ctx([pt(ft(0), ft(0)), pt(ft(34), ft(0))]))
                if f.code_ref == "IMC 504.8.4.1"]
    assert _results(straight) == [Result.PASS]
    bent = [f for f in dryer_exhaust(_ctx([pt(ft(0), ft(0)), pt(ft(29), ft(0)),
                                           pt(ft(29), ft(5))]))
            if f.code_ref == "IMC 504.8.4.1"]
    assert _results(bent) == [Result.FAIL]


def test_water_heater_relief_fails_a_discharge_that_rises():
    from typehaus.model.enums import EquipmentKind
    from typehaus.quantities import pt

    def _ctx(z_profile):
        heater = SimpleNamespace(element_kind="Equipment", tag="EQ-WH", uid="EQWH",
                                 kind=EquipmentKind.WATER_HEATER,
                                 position=pt(ft(1), ft(1)), storey="basement",
                                 relief_discharge_ref="PR-TPR", drain_pan=False)
        run = SimpleNamespace(tag="PR-TPR", z_m=tuple(z_profile),
                              z_start_m=z_profile[0], z_end_m=z_profile[-1],
                              path=[(0.3, 0.3)] * len(z_profile), diameter_m=0.019)
        slab = SimpleNamespace(category="slab", tag="SL-B", voids=(), top_at=lambda x, y: 0.0,
                               outline=((0.0, 0.0), (5.0, 0.0), (5.0, 5.0), (0.0, 5.0)))
        return SimpleNamespace(
            plan=SimpleNamespace(all_elements=lambda: [heater],
                                 storey_elements=lambda tag: [heater],
                                 library=SimpleNamespace(fixture_types=[], appliance_types=[]),
                                 storeys=[SimpleNamespace(tag="basement", elevation=ft(0))]),
            model=SimpleNamespace(pipe_runs=[run], solids=[slab], rooms=[], canvas_objects=[],
                                  floors=[]),
        )

    # Drains downhill and terminates 12" above the floor.
    good = [f for f in water_heater_relief(_ctx([1.0, 0.6, 0.305]))
            if f.code_ref == "MN Plumbing Code (ch. 4714) 608.5"]
    assert _results(good) == [Result.PASS]
    # One profile point moved: the run now climbs on its way out, so it holds water.
    bad = [f for f in water_heater_relief(_ctx([1.0, 0.3, 0.9]))
           if f.code_ref == "MN Plumbing Code (ch. 4714) 608.5"]
    assert _results(bad) == [Result.FAIL]
    assert "rises" in bad[0].message
    # Minn. R. 4714.0608 (UPC 608.5(3)): within 18" of the floor, no 6" minimum.
    for z, want in ((0.508, Result.FAIL), (0.43, Result.PASS), (0.076, Result.PASS)):
        got = [f for f in water_heater_relief(_ctx([1.0, z]))
               if f.code_ref == "MN Plumbing Code (ch. 4714) 608.5"]
        assert _results(got) == [want], z


def test_water_heater_relief_may_drop_into_a_sink_through_an_air_gap():
    """4714.0608(3)'s other half: a safe place of disposal, UPC 801.3's gap over its rim."""
    from typehaus.model.enums import EquipmentKind
    from typehaus.model.fixture_class import FixtureClass

    def result(end_in, *, x_in=12, last_x_in=None, storey="basement"):
        heater = SimpleNamespace(element_kind="Equipment", tag="EQ-WH", uid="EQWH",
                                 kind=EquipmentKind.WATER_HEATER, relief_discharge_ref="PR-TPR")
        sink = SimpleNamespace(element_kind="Fixture", tag="FX-SINK", uid="FXSINK",
                               type_ref="FX-T-SINK")
        ftype = SimpleNamespace(tag="FX-T-SINK", fixture_class=FixtureClass.LAUNDRY_SINK,
                                flood_rim_height=inch(34))
        points = [(inch(v).meters, inch(12).meters)
                  for v in (60, x_in, x_in if last_x_in is None else last_x_in)]
        z = tuple(inch(v).meters for v in (46, 45, end_in))
        run = SimpleNamespace(tag="PR-TPR", z_m=z, z_start_m=z[0], z_end_m=z[-1],
                              path=points, diameter_m=inch(0.75).meters)
        side = inch(24).meters
        body = SimpleNamespace(uid="FXSINK", tag="FX-SINK", storey=storey, body_z0_m=0.0,
                               body_z1_m=inch(43).meters,
                               footprint=((0.0, 0.0), (side, 0.0), (side, side), (0.0, side)))
        plan = SimpleNamespace(
            all_elements=lambda: [heater, sink], storey_elements=lambda tag: [heater, sink],
            storeys=[SimpleNamespace(tag="basement", elevation=ft(0))],
            library=SimpleNamespace(fixture_types=[ftype], appliance_types=[]),
            by_tag=lambda tag: sink)
        ctx = SimpleNamespace(plan=plan, model=SimpleNamespace(
            plan=plan, pipe_runs=[run], canvas_objects=[body]))
        return _results(water_heater_relief(ctx))

    assert result(36.5) == [Result.PASS]
    assert result(35.25) == [Result.FAIL]                 # 1 1/4": under two diameters
    assert result(36.5, x_in=30) == [Result.FAIL]         # beside the sink
    assert result(36.5, x_in=20, last_x_in=12) == [Result.FAIL]  # the last leg is not plumb
    assert result(36.5, storey="main") == [Result.FAIL]   # a sink on another storey


def test_a_heater_over_a_framed_floor_is_not_on_the_slab_below():
    from typehaus.checks.mep.water_heater import _stands_on_slab
    from typehaus.quantities import pt

    ring = ((0.0, 0.0), (5.0, 0.0), (5.0, 5.0), (0.0, 5.0))

    def on_slab(base, deck=None):
        heater = SimpleNamespace(tag="EQ-WH", uid="EQWH", position=pt(ft(1), ft(1)))
        slab = SimpleNamespace(category="slab", tag="SL-B", voids=(), outline=ring,
                               top_at=lambda x, y: 0.0)
        floors = [] if deck is None else [SimpleNamespace(deck_outline=ring,
                                                          deck_top_at=lambda x, y: deck)]
        placed = SimpleNamespace(tag="EQ-WH", uid="EQWH", body_z0_m=base, position=(0.3, 0.3))
        return _stands_on_slab(SimpleNamespace(
            plan=SimpleNamespace(storeys=[]),
            model=SimpleNamespace(canvas_objects=[placed], solids=[slab], rooms=[],
                                  floors=floors)), heater)

    assert on_slab(0.0, deck=2.7)       # the floor overhead is not under it
    assert on_slab(0.46)                # an 18" stand on the slab
    assert not on_slab(2.7, deck=2.7)   # a storey up


def test_water_heater_relief_is_unknown_when_no_discharge_is_named():
    from typehaus.model.enums import EquipmentKind
    from typehaus.quantities import pt

    heater = SimpleNamespace(element_kind="Equipment", tag="EQ-WH", uid="EQWH",
                             kind=EquipmentKind.WATER_HEATER, position=pt(ft(1), ft(1)),
                             storey="basement", relief_discharge_ref=None, drain_pan=False)
    ctx = SimpleNamespace(
        plan=SimpleNamespace(all_elements=lambda: [heater],
                             storeys=[SimpleNamespace(tag="basement", elevation=ft(0))]),
        model=SimpleNamespace(pipe_runs=[], solids=[], rooms=[]),
    )
    assert _results(water_heater_relief(ctx)) == [Result.UNKNOWN]


# --- the new schema survives a round trip -------------------------------------------------

def test_every_new_library_field_survives_json():
    """The library types added for these rules are only useful if they reach the check that
    reads them, and the library crosses JSON on the way to the viewer. A field that
    serializes to nothing turns a real verdict into a silent UNKNOWN."""
    from typehaus.model.electrical import Circuit
    from typehaus.model.materials import Material
    from typehaus.model.types import DoorType, WindowType

    cases = [
        Material(tag="gwb-x", name="Type X", gypsum_type="type-x"),
        DoorType(tag="DT", width=ft(3), height=ft(7), core="solid",
                 fire_rating_minutes=20, self_closing=True, tempered=True),
        WindowType(tag="WT", width=ft(3), height=ft(4), tempered=True,
                   fall_protection="limiter"),
        Circuit(uid="CKTAAAAAAA", tag="CKT-1", panel_ref="P", breaker_amps=15, afci=True),
    ]
    for original in cases:
        restored = type(original).model_validate_json(original.model_dump_json())
        assert restored == original, f"{type(original).__name__} lost data on round trip"


def test_the_new_geometric_elements_round_trip_through_a_model_dump():
    """``Railing`` and ``WindowWell`` carry ``Point2D``, whose JSON form is the authoring
    repr rather than a number pair — the plan's real persistence is Python source, not
    JSON. What has to hold is that the new fields survive a structural copy, which is the
    path writeback and every model_copy in the resolver take."""
    from typehaus.model.structure import Railing
    from typehaus.model.window_well import WindowWell
    from typehaus.quantities import pt

    railing = Railing(
        uid="RLAAAAAAAA", tag="RL-1", path=(pt(ft(0), ft(0)), pt(ft(4), ft(0))),
        height=inch(36), base_elevation=ft(0), post_spacing=ft(4),
        role="guard_and_handrail", serves_stair="ST-1", top_height=inch(36),
        graspable_profile="type-II", infill="balusters", baluster_spacing=inch(3.5))
    assert Railing.model_validate(railing.model_dump()) == railing

    well = WindowWell(
        uid="WWAAAAAAAA", tag="WW-1", serves_opening="WIN-1", construction="corrugated_steel",
        width=inch(42), drain="standpipe", cover=False)
    assert WindowWell.model_validate(well.model_dump()) == well


def test_the_new_railing_fields_default_so_existing_houses_load_unchanged():
    """Every field added to ``Railing`` is optional on purpose. A house authored before the
    handrail role existed must keep loading, and must report UNKNOWN rather than a verdict
    invented from a default."""
    from typehaus.model.structure import Railing
    from typehaus.quantities import pt

    plain = Railing(uid="RLBBBBBBBB", tag="RL-2",
                    path=(pt(ft(0), ft(0)), pt(ft(4), ft(0))), height=inch(36),
                    base_elevation=ft(0), post_spacing=ft(4))
    assert plain.role == "guard"
    assert plain.infill is None and plain.baluster_spacing is None
    assert plain.top_height is None and plain.graspable_profile is None


def test_window_well_is_registered_as_a_constructible_element():
    """A new element kind that skips ``register_constructor`` loads in Python and fails in
    every house file that names it."""
    from typehaus.model.registry import constructor_names, element_kinds

    assert "WindowWell" in constructor_names()
    assert "WindowWell" in element_kinds()
    assert "WindowWellStandard" in constructor_names()


# --- R311.1/R311.2 the designated egress door, and R311.3 its landing ---------------------

def _egress_door_ctx(clear_w_in: float, clear_h_in: float, *, egress: bool = True):
    sizing = SimpleNamespace(clear_w_m=clear_w_in * 0.0254, clear_h_m=clear_h_in * 0.0254,
                             basis_of=lambda name: "published")
    door = SimpleNamespace(element_kind="Door", tag="D-TEST", type_ref="DT-TEST", egress=egress)
    plan = SimpleNamespace(all_elements=lambda: [door],
                           library=SimpleNamespace(door_types=[]))
    model = SimpleNamespace(openings=[SimpleNamespace(tag="D-TEST", sizing=sizing)])
    return SimpleNamespace(plan=plan, model=model)


@pytest.mark.parametrize(("check_fn", "width", "height", "expected"), [
    (egress_door_width, 33.3125, 79.25, Result.PASS),
    (egress_door_width, 31.97, 79.25, Result.FAIL),  # strictly: below 32" fails
    (egress_door_height, 33.3125, 79.25, Result.PASS),
    (egress_door_height, 33.3125, 77.9, Result.FAIL),
])
def test_r311_2_grades_the_designated_door_s_clear_opening(check_fn, width, height, expected):
    findings = check_fn(_egress_door_ctx(width, height))
    assert _results(findings) == [expected]
    assert findings[0].code_ref == "R311.2"


def test_no_designated_egress_door_fails_r311_1_and_grades_no_r311_2():
    ctx = _egress_door_ctx(36, 80, egress=False)
    assert _results(egress_door_designated(ctx)) == [Result.FAIL]
    assert _results(egress_door_width(ctx)) == [Result.UNKNOWN]


@pytest.mark.parametrize(("step_in", "egress", "swings", "ok"), [
    (7.75, False, True, True),  # MN R311.3.2: a non-egress outswing door gets one riser
    (7.75, True, False, True),  # R311.3.1: the egress door, clear of its landing
    (7.75, True, True, False),  # ...but not swinging over it
    (1.5, True, True, True),
])
def test_landing_step_reads_the_egress_designation(step_in, egress, swings, ok):
    assert landing_step_verdict(step_in * 0.0254, egress, swings)[0] is ok


def test_catlin_designates_its_entry_and_it_clears_r311_2(catlin_ctx):
    """D-M-ENTRY on Therma-Tru's published 33-5/16" x 79-1/4" (notes/egress_door_clear_width.md)."""
    for check_fn in (egress_door_designated, egress_door_width, egress_door_height):
        findings = check_fn(catlin_ctx)
        assert [f.result for f in findings] == [Result.PASS]
        assert "D-M-ENTRY" in findings[0].message


# --- R305.1 sloped ceilings, graded against the REQUIRED floor area -----------------------
#
# Minn. R. 1309.0305 Exception 1 measures BOTH clauses against "the required floor area" —
# R304.1's 70 sf — and R304.3 says floor under 5'-0" "shall not be considered as contributing
# to the minimum required habitable area for that room". Both clauses must read against the
# required floor area, not the whole room — a room whose ceiling reaches the floor at the
# eave (a story-and-a-half) is legal, and misreading this is what put 5'-0" knee walls in
# catlin. These pin the corrected predicate so it cannot quietly regress.

def _sloped_ctx(*, room_wide_ft: float, room_deep_ft: float, eave_ft: float, ridge_ft: float,
                span_ft: float = 36.0, occupancy=Occupancy.BEDROOM):
    """A gable ridged in y, so headroom varies with x. Storey datum is 0."""
    half, deep = span_ft / 2.0, room_deep_ft
    ring = tuple((ft(x).meters, ft(y).meters)
                 for x, y in ((0.0, 0.0), (room_wide_ft, 0.0),
                              (room_wide_ft, deep), (0.0, deep)))
    footprint = tuple((ft(x).meters, ft(y).meters)
                      for x, y in ((0.0, 0.0), (span_ft, 0.0), (span_ft, deep), (0.0, deep)))
    roof = SimpleNamespace(tag="RF", form="gable", footprint=footprint,
                           eave_z_m=ft(eave_ft).meters, ridge_z_m=ft(ridge_ft).meters,
                           ridge_direction="y")
    resolved = SimpleNamespace(tag="RM-A", storey="attic", clear_face=ring,
                               area_m2=ft(room_wide_ft).meters * ft(deep).meters)
    authored = SimpleNamespace(element_kind="Room", tag="RM-A", occupancy=occupancy,
                               ceiling=FollowRoof(roof_ref="RF"))
    storey = SimpleNamespace(tag="attic", elevation=ft(0))
    plan = SimpleNamespace(storeys=[storey], storey_elements=lambda _t: [authored],
                           all_elements=lambda: [authored],
                           project=SimpleNamespace(site=SimpleNamespace(grade=ft(-9))))
    ctx = SimpleNamespace(plan=plan, model=SimpleNamespace(rooms=[resolved], roofs=[roof]))
    assert half > 0
    return ctx, authored


@pytest.fixture
def _ceiling_on_deck(monkeypatch):
    """These pin the area predicate: read the ceiling on the deck plane (zero depth)."""
    from typehaus.checks.code.residential import rules

    monkeypatch.setattr(rules, "roof_underside_depth_m", lambda *_a, **_k: 0.0)
    monkeypatch.setattr(rules, "_finished_floor", lambda *_a: 0.0)


def test_r305_sloped_ceiling_passes_when_the_room_reaches_the_floor_at_the_eave(
        _ceiling_on_deck):
    """The story-and-a-half case. Eave at the deck, 6:12 to a 9'-0" ridge over an 18' half
    span: the west 10' of this room is under 5'-0" and contributes nothing, and the room is
    still compliant because the 70 sf it owes sits in the tall half."""
    ctx, room = _sloped_ctx(room_wide_ft=18.0, room_deep_ft=20.0, eave_ft=0.0, ridge_ft=9.0)
    finding = ceiling_height(ctx)[0]
    assert finding.result is Result.PASS
    assert "required floor area" in finding.message


def test_r305_sloped_ceiling_fails_when_seventy_good_feet_cannot_be_assembled(_ceiling_on_deck):
    """A shallow room in the same roof: only 3'-6" of depth, so even the whole tall half is
    under 70 sf at 5'-0". This is the clause that should fail, and the only one."""
    ctx, room = _sloped_ctx(room_wide_ft=18.0, room_deep_ft=3.5, eave_ft=0.0, ridge_ft=9.0)
    finding = ceiling_height(ctx)[0]
    assert finding.result is Result.FAIL
    assert "cannot assemble" in finding.message


def test_r305_sloped_ceiling_fails_when_half_the_required_area_misses_seven_feet(
        _ceiling_on_deck):
    """A roof that clears 5'-0" everywhere but 7'-0" almost nowhere: 70 sf assembles, but
    less than 35 sf of it is tall enough."""
    ctx, room = _sloped_ctx(room_wide_ft=18.0, room_deep_ft=20.0, eave_ft=5.0, ridge_ft=7.1)
    finding = ceiling_height(ctx)[0]
    assert finding.result is Result.FAIL
    assert "50%" in finding.message


def test_r305_bathroom_passes_on_exception_2_and_fails_on_a_low_clearance_centre(
        _ceiling_on_deck):
    """A 6' x 6' bath at the low eave fails Exception 1's 70 sf; Exception 2 grades the WC's
    front-clearance centre instead. The bowl faces east (local -y), its zone 24" in front."""
    ctx, room = _sloped_ctx(room_wide_ft=6.0, room_deep_ft=6.0, eave_ft=4.0, ridge_ft=13.0,
                            occupancy=Occupancy.BATHROOM)
    ctx.plan.library = SimpleNamespace(fixture_types=[], appliance_types=[])

    def wc(x_ft):
        x, d = ft(x_ft).meters, inch(28).meters
        y0, y1 = ft(2).meters, ft(4).meters
        return SimpleNamespace(
            kind="Fixture", room="RM-A", tag="FX-WC", type_ref=None, position=(x, ft(3).meters),
            rotation_degrees=90.0, footprint=((x - d / 2, y0), (x + d / 2, y0),
                                              (x + d / 2, y1), (x - d / 2, y1)),
            required_clearances=(((x - d / 2, y0), (x + d / 2 + inch(24).meters, y0),
                                  (x + d / 2 + inch(24).meters, y1), (x - d / 2, y1)),),
            recommended_clearances=())

    # Head = 4' + x/2 (6:12 from the eave at x=0): the clearance centre sits 26" east of the
    # bowl's centre, so a bowl at 4'-2" clears 6'-8" and one at 2'-0" does not.
    ctx.model.canvas_objects = [wc(4.2)]
    finding = ceiling_height(ctx)[0]
    assert finding.result is Result.PASS
    assert "Exception 2" in finding.message
    ctx.model.canvas_objects = [wc(2.0)]
    finding = ceiling_height(ctx)[0]
    assert finding.result is Result.FAIL
    assert "FX-WC" in finding.message


def test_r304_1_fails_a_sixty_square_foot_office():
    from typehaus.checks.code.residential.room_area import habitable_floor_area

    ctx, room = _sloped_ctx(room_wide_ft=6.0, room_deep_ft=10.0, eave_ft=9.0, ridge_ft=9.0,
                            occupancy=Occupancy.OFFICE)
    ctx.model.rooms[0].head_limited_area_m2 = ctx.model.rooms[0].area_m2
    findings = habitable_floor_area(ctx)
    assert _results(findings) == [Result.FAIL]
    assert "60 sf" in findings[0].message


@pytest.mark.parametrize(("ring_ft", "result"), [
    # 90 sf passes R304.1, but a ribbon holds no 7' square
    (((0, 0), (3, 0), (3, 30), (0, 30)), Result.FAIL),
    (((0, 0), (7, 0), (7, 10), (0, 10)), Result.PASS),
    # the oblique edge is the longest; the 8' x 9' body is still graded square to its walls
    (((0, 0), (8, 0), (8, 9), (0, 9), (-2, -4), (0, -4)), Result.PASS),
])
def test_r304_2_grades_the_seven_foot_dimension(ring_ft, result):
    from shapely.geometry import Polygon

    from typehaus.checks.code.residential.room_dimension import habitable_min_dimension

    ctx, _room = _sloped_ctx(room_wide_ft=7.0, room_deep_ft=10.0, eave_ft=9.0,
                             ridge_ft=9.0, occupancy=Occupancy.OFFICE)
    ring = tuple((ft(x).meters, ft(y).meters) for x, y in ring_ft)
    ctx.model.rooms[0].clear_face, ctx.model.rooms[0].area_m2 = ring, Polygon(ring).area
    assert _results(habitable_min_dimension(ctx)) == [result]


def test_r305_does_not_reach_a_storage_room():
    """R305.1's subject is habitable space, hallways, bathrooms, toilet rooms and laundry
    rooms. An eave storage pocket is none of them, and grading one is a category error — the
    same argument that already excused the garage."""
    ctx, room = _sloped_ctx(room_wide_ft=18.0, room_deep_ft=20.0, eave_ft=0.0, ridge_ft=9.0,
                            occupancy=Occupancy.STORAGE)
    assert _results(ceiling_height(ctx)) == [Result.NOT_APPLICABLE]


def test_r305_is_unknown_for_a_non_subject_room_when_the_site_states_no_grade():
    """R305.1.1's 6'-8" tier is a *basement* rule, so a storage room's applicable minimum
    depends on where grade is. With no grade datum that is undecidable, and undecidable is
    UNKNOWN — not a silent pass out of scope."""
    ctx, _room = _sloped_ctx(room_wide_ft=18.0, room_deep_ft=20.0, eave_ft=0.0, ridge_ft=9.0,
                             occupancy=Occupancy.STORAGE)
    ctx.plan.project.site.grade = None
    findings = ceiling_height(ctx)
    assert _results(findings) == [Result.UNKNOWN]
    assert "no grade datum" in findings[0].message


# --- R310.1: an escape opening has to be on an EXTERIOR wall -------------------------------
#
# `_room_windows` must not select windows by proximity to the room's clear-face boundary
# alone, or a borrowed-light sash of adequate size in a bedroom's *interior* partition gets
# credited as that bedroom's emergency escape opening. R310.1's subject is an opening
# "opening directly into a public way, yard or court"; a window into the hallway reaches
# none of them. One field moves between these two tests — whether the second room sits on
# the far side of the window's host wall — and the
# verdict flips, which is what proves the rule reads it.

def _sleeping_room_egress_ctx(*, room_on_the_far_side: bool):
    """A 4m x 3m bedroom with one 36" x 30" casement in its north wall.

    7.5 sf net clear, 36" wide, 30" tall, sill 0.9 m — comfortably past R310.2.1 on every
    dimension, so the ONLY thing that can decide this rule is whether that wall is the
    envelope or a partition.
    """
    bedroom_ring = [(0.0, 0.0), (4.0, 0.0), (4.0, 3.0), (0.0, 3.0)]
    # Directly north of the bedroom, sharing the y = 3.0 wall. Present only in the
    # partition case; in the exterior case the far side of that wall is outdoors.
    neighbour_ring = [(0.0, 3.0), (4.0, 3.0), (4.0, 6.0), (0.0, 6.0)]

    plan_room = SimpleNamespace(element_kind="Room", tag="RM-BED",
                                occupancy=Occupancy.BEDROOM)
    bedroom = SimpleNamespace(tag="RM-BED", storey="main", occupancy="bedroom",
                              clear_face=bedroom_ring)
    rooms = [bedroom]
    if room_on_the_far_side:
        rooms.append(SimpleNamespace(tag="RM-HALL", storey="main", occupancy="hallway",
                                     clear_face=neighbour_ring))
    wall = SimpleNamespace(tag="W-N", storey="main", is_foundation=False,
                           thickness_m=0.14, axis=((0.0, 3.0), (4.0, 3.0)),
                           assembly="A-WALL")
    opening = SimpleNamespace(tag="WIN-BED", host_wall="W-N", is_door=False, type_ref="WT",
                              width_m=0.914, height_m=0.762, sill_m=0.9,
                              center_along_m=2.0)
    plan = SimpleNamespace(all_elements=lambda: [plan_room], storeys=(),
                           library=_window_library(),
                           project=SimpleNamespace(site=SimpleNamespace(grade=None)))
    model = SimpleNamespace(rooms=rooms, openings=[opening], walls=[wall],
                            wall=lambda tag: wall if tag == "W-N" else None)
    return SimpleNamespace(plan=plan, model=model)


def test_sleeping_room_egress_passes_on_a_window_in_an_exterior_wall():
    findings = egress_windows(_sleeping_room_egress_ctx(room_on_the_far_side=False))
    assert _results(findings) == [Result.PASS]
    assert "WIN-BED" in findings[0].message


def test_an_escape_window_has_to_open():
    """R310.1 asks for an operable opening, in a bedroom and in a basement. A type the library
    lacks says neither way."""
    for ctx, check in ((_sleeping_room_egress_ctx(room_on_the_far_side=False), egress_windows),
                       (_egress_ctx(grade_ft=0.0, opening_w=0.914, opening_h=0.762),
                        basement_storey_egress)):
        ctx.plan.library = _window_library("fixed")
        assert _results(check(ctx)) == [Result.FAIL]
        ctx.plan.library.window_types.clear()
        (finding,) = check(ctx)
        assert finding.result is Result.UNKNOWN and "not in the library" in finding.message


def test_sleeping_room_egress_does_not_credit_a_window_in_an_interior_partition():
    """The same 7.5 sf opening, with a room put on the far side of its host wall."""
    findings = egress_windows(_sleeping_room_egress_ctx(room_on_the_far_side=True))
    assert _results(findings) == [Result.FAIL]
    assert "exterior wall" in findings[0].message


def _attic_ctx(monkeypatch, window_height_m: float, *, door: bool = False):
    """An attic with one casement whose size nobody publishes, beside a sister window whose
    maker's figure takes 0.1 m x 0.2 m off the frame; or with a door alone."""
    from typehaus.checks.code.residential import egress_openings
    from typehaus.model.enums import WindowOperation
    from typehaus.quantities import m

    monkeypatch.setattr(egress_openings, "habitable_attics", lambda _ctx: ["main"])
    ctx = _sleeping_room_egress_ctx(room_on_the_far_side=False)
    seat = SimpleNamespace(jamb_inset_m=0.0, sill_rise_m=0.0, head_drop_m=0.0)
    opening, = ctx.model.openings
    vars(opening).update(height_m=window_height_m, window_seat=seat, is_door=door,
                         kind="door" if door else "window",
                         type_ref="DT" if door else "WT")
    sister = SimpleNamespace(**{**vars(opening), "tag": "WIN-LOW", "type_ref": "WT-LOW",
                                "host_wall": "W-GONE", "is_door": False, "kind": "window",
                                "width_m": 1.0, "height_m": 1.0})
    ctx.model.openings.append(sister)
    casement = {"operation": WindowOperation.CASEMENT, "product_ref": None}
    ctx.plan.library = SimpleNamespace(window_types=[
        SimpleNamespace(tag="WT", net_clear_width=None, net_clear_height=None, **casement),
        SimpleNamespace(tag="WT-LOW", net_clear_width=m(0.9), net_clear_height=m(0.8),
                        **casement)])
    ctx.plan.storeys = []
    return ctx


def test_attic_escape_reads_the_schedules_own_verdict(monkeypatch):
    from typehaus.checks.code.residential.egress_openings import attic_egress, escape_openings

    large, small = _attic_ctx(monkeypatch, 1.2), _attic_ctx(monkeypatch, 0.762)
    assert _results(attic_egress(large)) == [Result.PASS]
    assert escape_openings(small)["WIN-BED"].short   # A-602 calls it too small
    assert _results(attic_egress(small)) == [Result.UNKNOWN]


def test_an_outside_door_is_an_attics_way_out(monkeypatch):
    from typehaus.checks.code.residential.egress_openings import attic_egress

    assert _results(attic_egress(_attic_ctx(monkeypatch, 2.0, door=True))) == [Result.PASS]
