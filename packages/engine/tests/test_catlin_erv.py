"""The Catlin ERV as a system: the terminal set, the risers, the outdoor side.

This pass replaced a *furnace*-shaped ventilator — nine rectangular trunks, a
placeholder machine, no outdoor side at all — with a Broan B210E75RT on a semi-rigid radial
install. These are the facts that pass had to establish and that a later edit must not
quietly undo.
"""

from __future__ import annotations

import math

import pytest
from _helpers import check_context

from typehaus.checks.mep.erv_terminals import erv_outdoor_terminals
from typehaus.findings import Result
from typehaus.model.enums import DuctSystem, Service
from typehaus.quantities import M_PER_IN, ft, inch
from typehaus.resolve.placeables import placed_xy

_FT = 0.3048


# --- the machine -------------------------------------------------------------------------

@pytest.mark.catlin
def test_the_erv_is_the_broan_and_carries_the_cold_recovery_figure(catlin_plan) -> None:
    """SRE 0.65, not 0.75 and not 0.81. This is a -15 F design house, so the -13 F certified
    figure is the honest one for the block load — a *worse* number on purpose, and the
    ventilation term moved with it."""
    types = {t.tag: t for t in catlin_plan.library.equipment_types}
    assert "EQ-T-ERV" not in types, "the placeholder type must not come back"
    broan = types["EQ-T-BROAN-B210E75RT"]
    assert broan.sensible_recovery_effectiveness == pytest.approx(0.65)
    assert broan.ventilation_cfm == pytest.approx(210)
    assert broan.product_ref == "PROD-BROAN-B210E75RT"
    assert "TODO" not in (broan.source or "")


@pytest.mark.catlin
def test_the_erv_has_four_ports_including_the_outdoor_pair(catlin_plan) -> None:
    """An ERV with no intake and no discharge is not modeled, and until ``Service`` learned
    OUTDOOR_AIR/EXHAUST_AIR it could not be — plan/electrical.py said so in a comment."""
    from typehaus.model.enums import Service

    broan = next(t for t in catlin_plan.library.equipment_types
                 if t.tag == "EQ-T-BROAN-B210E75RT")
    services = {p.service for p in broan.ports}
    assert {Service.SUPPLY_AIR, Service.RETURN_AIR,
            Service.OUTDOOR_AIR, Service.EXHAUST_AIR} <= services


@pytest.mark.catlin
def test_the_erv_names_a_condensate_drain(catlin_plan) -> None:
    """A cold-climate core makes water. It had nowhere to put it."""
    erv = next(e for e in catlin_plan.all_elements() if e.tag == "EQ-B-ERV")
    assert erv.pan_drain_ref == "PR-B-ERV-COND"
    assert erv.uid == "CEE016AAAA", "the uid is the IFC GlobalId and must survive a retype"


# --- the terminal set ----------------------------------------------------------------------


@pytest.mark.catlin
def test_outdoor_terminals_use_the_specified_renewaire_hood_geometry(catlin_plan, catlin_model_ro):
    types = {item.tag: item for item in catlin_plan.library.equipment_types}
    for tag in ("EQ-M-ERV-HOOD-OA", "EQ-S-ERV-HOOD-EA"):
        terminal = next(item for item in catlin_plan.all_elements() if item.tag == tag)
        product_type = types[terminal.type_ref]
        assert product_type.plan_symbol == "renewaire-fa8-wall-hood"
        assert product_type.product_ref == "PROD-AIR-HOOD-8"
        assert product_type.port_diameter == inch(8)
        placed = next(item for item in catlin_model_ro.canvas_objects if item.tag == tag)
        angle = math.radians(placed.rotation_degrees)
        # The hood projects along local -y. The intake is on the WEST wall (exterior world -x,
        # 2026-11-27, IMC 401.4 10 ft from the garage); the discharge on the north (+y).
        outward_direction = (math.sin(angle), -math.cos(angle))
        expected = (-1, 0) if tag == "EQ-M-ERV-HOOD-OA" else (0, 1)
        assert outward_direction == pytest.approx(expected, abs=1e-9), tag


@pytest.mark.catlin
def test_the_two_deleted_terminals_stay_deleted(catlin_plan) -> None:
    """REG-S-RET2 (the suite extract) and DU-M-ERV-RET (the last rectangular trunk). The
    suite keeps its System 1 supply — that is a conditioned-air terminal, untouched — and
    RM-S-SUITEBATH's REG-S-EXH3 carries the room through the door undercut."""
    tags = {e.tag for e in catlin_plan.all_elements()}
    assert "REG-S-RET2" not in tags
    assert "REG-S-HP-SUITE" in tags


@pytest.mark.catlin
def test_every_rectangular_erv_trunk_is_gone(catlin_plan) -> None:
    tags = {e.tag for e in catlin_plan.all_elements()}
    retired = {"DU-M-ERV-RET", "DU-M1-ERV-SUP", "DU-M1-ERV-RET", "DU-B-ERV-SUP",
               "DU-B-ERV-RET", "DU-B-ERV-BATH", "DU-B-SAUNA-SUP", "DU-S-BATH1-EXH",
               "DU-A-ERV-RET", "DU-S-PLANT-EXH"}
    assert not (retired & tags), sorted(retired & tags)


@pytest.mark.catlin
def test_the_play_rooms_fresh_supply_survives_and_moved(catlin_plan) -> None:
    """RM-B-PLAY-N is windowless MEDIA space, legal under R303.1 Exception 2. The code asks
    only for an installed whole-house system, not a terminal in the room — the engine no
    longer FAILs a deletion — but a windowless theatre with no outdoor air is a bad room.
    Re-sited, not dropped: a sidewall valve on W-B-CN2's theater face at y=20'-6"."""
    reg = next(e for e in catlin_plan.all_elements() if e.tag == "REG-B-SUP2")
    attachment = reg.location.attachment
    assert attachment.wall_ref == "W-B-CN2"
    assert attachment.distance_from_start.meters / _FT == pytest.approx(2.5, abs=0.01)
    assert reg.duct_ref == "DU-B-ERV-R-PLAY"


@pytest.mark.catlin
def test_the_workshop_terminal_is_a_stock_valve_low_over_the_bench(catlin_plan) -> None:
    """A stock extract valve 12" over the 34" bench tops; fume capture is the benchtop unit."""
    reg = next(e for e in catlin_plan.all_elements() if e.tag == "REG-B-RET1")
    assert reg.type_ref == "REG-T-ERV-VALVE-EXH"
    assert reg.mount.elevation.meters / _FT == pytest.approx(46 / 12, abs=0.01)
    assert reg.kind is DuctSystem.RETURN


@pytest.mark.catlin
def test_every_ventilation_terminal_states_a_design_cfm(catlin_plan) -> None:
    """``code.R303_3_local_exhaust`` reads this off each bath terminal, and UNKNOWN is not a
    pass there. A transfer louver is the one exception: it moves air on pressure difference
    alone and is balanced to nothing."""
    missing = [e.tag for e in catlin_plan.all_elements()
               if e.element_kind == "Register"
               and e.kind not in (DuctSystem.TRANSFER,)
               and e.duct_ref is not None
               and e.duct_ref.startswith(("DU-B-ERV-", "DU-M-ERV-", "DU-A-ERV-"))
               and e.design_cfm is None]
    assert not missing, missing


@pytest.mark.catlin
def test_every_erv_radial_carries_exactly_its_registers_flow(catlin_plan) -> None:
    """Both read ``plan/erv_balance.py``; eight legs disagreed before it (C4 E4)."""
    ducts = {e.tag: e for e in catlin_plan.all_elements() if e.element_kind == "DuctRun"
             and e.tag.startswith(("DU-B-ERV-R-", "DU-M-ERV-R-", "DU-A-ERV-R-"))}
    served: dict[str, float] = {}
    for e in catlin_plan.all_elements():
        if e.element_kind == "Register" and e.duct_ref in ducts:
            served[e.duct_ref] = served.get(e.duct_ref, 0.0) + e.design_cfm
    # A branch's air also crosses the radial it tees off (REG-M-RET3's, 2026-11-10; the
    # four shared legs, 2026-11-11).
    branches = {"DU-M-ERV-R-RET3": "DU-M-ERV-R-LAUNDRY",
                "DU-B-ERV-R-SAUNA-SUP": "DU-B-ERV-R-GYM",
                "DU-B-ERV-R-BENCH": "DU-B-ERV-R-SAUNA-EXH",
                "DU-M-ERV-R-LIVING": "DU-M-ERV-R-BED"}
    carried = dict(served)
    for branch, parent in branches.items():
        carried[parent] += served[branch]
    assert {t: d.design_cfm for t, d in ducts.items()} == carried
    supply = sum(served[t] for t, d in ducts.items() if d.system is DuctSystem.SUPPLY)
    assert supply + catlin_plan.by_tag("DU-S-ERV-HP-FEED").design_cfm == 210
    assert sum(served.values()) - supply == 210


# --- the risers and the outdoor side -------------------------------------------------------

#: The shaft's CLEAR extent, measured off the resolved wall layers rather than off a room
#: polygon — ``resolve/rooms.py`` insets only by the lining and these walls are
#: ``face("sheathing-ext")``, so a room-polygon reading counts 6" of exterior stud as shaft.
#: x 0'-6 5/8"..2'-6 5/8" by y 33'-3 1/4"..35'-5 3/8": 24" wide by 26 1/8" deep.
_SHAFT_X = (6.625, 30.625)
_SHAFT_Y = (399.25, 425.375)


@pytest.mark.catlin
def test_every_riser_stands_INSIDE_the_chase_with_its_whole_envelope(catlin_model) -> None:
    """Replaced on 2026-09-15, because the test this supersedes never tested the chase.

    It asserted ``min(xs) < 3.0 and max(ys) > 33.0`` — "some vertex of this run is west of
    3 ft and some vertex is north of 33 ft". That is satisfied by anything that touches the
    north-west corner of the house, it says nothing about the 24" shaft, and it passed
    throughout the period when ``DU-ERV-RISER-SUP`` stood **4 5/8" outside the shaft's west
    face, in an exterior stud cavity**, and when ``DU-S-ERV-HP-FEED`` and
    ``DU-ERV-RISER-EXH`` shared 4" of plan on 2" centres.

    What is asserted now is the thing that has to be true to build it: every riser's whole
    ENVELOPE — centreline plus radius, not the centreline — lies inside the measured clear
    extent, and no two of them overlap in plan unless they are the same air path meeting at
    a joint.

    ** THE SET IS THREE, NOT FOUR, SINCE 2026-09-15. ** ``DU-ERV-OA`` left this shaft when
    its hood moved to the north wall. It runs main -> basement only and never needed a
    continuous basement-to-attic route; it was in the shaft solely because its hood was on the
    WEST facade with the shaft in between. Its riser now stands in the open closet at
    x=3'-4", which is what let it go to 8" — an 8" envelope overran the shaft's east face.
    ``test_the_intake_riser_is_out_of_the_chase_and_in_the_closet`` below pins that.
    """
    risers = {d.tag: d for d in catlin_model.ducts
              if d.tag in ("DU-ERV-RISER-SUP", "DU-ERV-RISER-EXH", "DU-ERV-EA")}
    assert len(risers) == 3

    bands: dict[str, tuple[float, float, float, float]] = {}
    for tag, duct in risers.items():
        radius = duct.diameter_m / M_PER_IN / 2.0
        # Only the outdoor leg is wrapped: the supply and extract risers carry house air in
        # conditioned space and went bare on 2026-09-23 (owner; IECC R403.3).
        assert bool(duct.insulation) == (tag == "DU-ERV-EA"), tag
        # The riser is the TALLEST vertical: DU-ERV-RISER-SUP also steps up 1'-0" into a
        # basement joist bay short of the shaft (2026-09-24).
        verticals = sorted(
            (index for index in range(len(duct.path) - 1)
             if abs(duct.path[index][0] - duct.path[index + 1][0]) <= 1e-9
             and abs(duct.path[index][1] - duct.path[index + 1][1]) <= 1e-9),
            key=lambda i: -abs(duct.z_m[i + 1] - duct.z_m[i]))
        for index in verticals[:1]:
            a = duct.path[index]
            x, y = a[0] / M_PER_IN, a[1] / M_PER_IN
            if not (_SHAFT_Y[0] - 8 < y < _SHAFT_Y[1] + 8):
                continue  # a vertical leg somewhere else in the house
            lo, hi = x - radius, x + radius
            assert _SHAFT_X[0] - 1e-6 <= lo and hi <= _SHAFT_X[1] + 1e-6, (
                f"{tag} spans x {lo:.3f}..{hi:.3f}, outside the shaft's "
                f"{_SHAFT_X[0]}..{_SHAFT_X[1]}")
            assert _SHAFT_Y[0] - 1e-6 <= y - radius and y + radius <= _SHAFT_Y[1] + 1e-6, tag
            bands[tag] = (lo, hi, y - radius, y + radius)
            break
    assert set(bands) == set(risers), sorted(set(risers) - set(bands))

    # No two risers share plan, unless they are the same air path meeting at a joint.
    # DU-S-ERV-HP-FEED comes OFF DU-ERV-RISER-SUP's head and is not in this set.
    for one_tag, (x0, x1, y0, y1) in bands.items():
        for other_tag, (u0, u1, v0, v1) in bands.items():
            if one_tag >= other_tag:
                continue
            assert not (x0 < u1 and x1 > u0 and y0 < v1 and y1 > v0), (
                f"{one_tag} and {other_tag} overlap in plan")


#: RM-M-MECH's clear, read off the resolved wall LAYERS the same way ``_SHAFT_X`` is:
#: x 0'-0 5/8"..5'-11 3/8" by y 33'-6 3/8"..35'-5 3/8".
_CLOSET_X = (0.625, 71.375)


@pytest.mark.catlin
def test_the_intake_riser_is_out_of_the_chase_and_in_the_closet(catlin_model) -> None:
    """``DU-ERV-OA`` comes down through its own hole in the mud closet, clear of the shaft.

    Since 2026-11-27 the intake hood is on W-M-W1C (IMC 401.4: 10 ft from the garage). The duct
    runs east in RM-M-MUD-CLOSET at +1'-0" and drops (x=1'-7") through ``FO-M-ERV-OA-DROP`` into the
    joist bay; the basement drop beside it (x=3'-8 3/8") leaves the bay for the old leg. Held:

    * it is 8" (at 6" the static budget is 0.10 in. worse);
    * the main-storey drop is the one vertical above the deck, wholly inside the mud closet's
      clear and clear of the shaft's x range;
    * its envelope stays inside the 342 1/2".."356 1/4" bay between FS-M-MECH's flanges.
    """
    oa = next(d for d in catlin_model.ducts if d.tag == "DU-ERV-OA")
    assert oa.diameter_m == pytest.approx(8 * M_PER_IN)
    radius = oa.diameter_m / M_PER_IN / 2.0

    verticals = [(a, min(za, zb), max(za, zb))
                 for a, b, za, zb in zip(oa.path, oa.path[1:], oa.z_m, oa.z_m[1:], strict=False)
                 if abs(a[0] - b[0]) < 1e-9 and abs(a[1] - b[1]) < 1e-9]
    # Two plumb legs: the closet drop (x=1'-7") and the bay-to-basement drop (x=3'-8 3/8"); the
    # 45 degree leg onto the old basement run and the kit lead are not plumb.
    assert sorted(round(v[0][0] / M_PER_IN, 1) for v in verticals) == [19.0, 44.4]
    risers = [vertex for vertex, _low, top in verticals if top > 0]
    assert len(risers) == 1
    for vertex in risers:
        x, y = vertex[0] / M_PER_IN, vertex[1] / M_PER_IN
        lo, hi = x - radius, x + radius
        assert lo > _SHAFT_X[0] and hi < _SHAFT_X[1] + 12, f"x {lo:.3f}..{hi:.3f}"
        assert _CLOSET_X[0] <= lo and hi <= _CLOSET_X[1]
        assert 342.5 + radius <= y <= 356.2 - radius, f"y {y:.2f} is on a joist flange"


@pytest.mark.catlin
def test_the_outdoor_pair_is_vapour_sealed_and_the_distribution_pair_is_not(catlin_model) -> None:
    by_tag = {d.tag: d for d in catlin_model.ducts}
    assert "vapour-sealed" in by_tag["DU-ERV-OA"].insulation
    assert "vapour-sealed" in by_tag["DU-ERV-EA"].insulation
    assert not by_tag["DU-ERV-RISER-SUP"].insulation  # bare since 2026-09-23 (owner)
    assert not by_tag["DU-ERV-RISER-EXH"].insulation


@pytest.mark.catlin
def test_the_intake_is_its_own_duct_system(catlin_model) -> None:
    """Filed as SUPPLY it would be counted as conditioned air delivered to a room by every
    ventilation check in the house."""
    oa = [d for d in catlin_model.ducts if d.system == DuctSystem.OUTDOOR_AIR.value]
    assert [d.tag for d in oa] == ["DU-ERV-OA"]


@pytest.mark.catlin
def test_the_hoods_clear_the_code_separations(catlin_plan, catlin_model) -> None:
    """IMC 501.3.1 and 401.4 want 10 ft intake-to-exhaust, 10 ft from a plumbing vent or
    3 ft below it, and enough height to clear drifted snow.

    The pair makes it at the NW chase by VERTICAL separation. ``erv_outdoor_terminals``
    measures a 3-D distance."""
    findings = erv_outdoor_terminals(check_context(catlin_plan, catlin_model))
    assert findings
    assert not [f for f in findings if f.result is not Result.PASS], \
        [f.message for f in findings if f.result is not Result.PASS]


@pytest.mark.catlin
def test_the_hoods_are_stacked_with_the_discharge_on_top(catlin_plan, catlin_model_ro) -> None:
    """The rule that governs the pair, replacing the north-gable mirror.

    This test used to assert ``x(OA) + x(EA) == 36.0`` — the gable's mirror about the ridge.
    The hoods left the gable because ``DU-ERV-EA``'s horizontal leg ran through the rough
    openings of both gable windows; the mirror was a facade rule, not a code rule, and it
    does not apply to a pair that is no longer on a gable.

    What replaces it is the arrangement that makes the pair legal without ten feet of facade:
    stacked at one corner, EXHAUST ABOVE INTAKE. Two independent things want that order. An
    exhaust plume rises, so an intake under it is the safe one. IRC M1506.3 waives the
    10 ft at 3 ft of rise, but Minnesota strikes that chapter and IMC 501.3.1 has no such
    waiver, so the pair must make the 10 ft (12'-0" of rise clears the 10 ft on 3-D distance alone, 12'-2" between the two
    boxes), and the order still matters for the plume.

    ** THEY MOVED OFF THE WEST FACADE TO THE NORTH WALL ON 2026-09-15. ** Off the west wall
    each run had to sweep the NW chase to reach its hood, and the two sweeps carried twelve
    measured interpenetrations between them. Out the north wall each leaves at its own
    station. The intake rose +4'-0" -> +5'-0" at the same time, and that foot is NEC 110.26:
    a disconnect then on this wall had working space to the top of its can at +4'-3 1/2",
    so a 12" hood box centred on +4'-0" sat inside it (the can went with HP3).

    ** THE x IT PINS MOVED ON 2026-09-11, AND THE OLD VALUE WAS THE BUG. ** It used to
    require x = +0'-6" "at the wall". +6" is the middle of the stud cavity: W-M-W1B and
    W-S-W1B resolve their outdoor face at x = -0'-7 1/4" (PBR-26 cladding over an outer
    girt, a vent gap and 4" of foam), so both hoods stood a foot INSIDE the house and this
    test held them there. ``Equipment.footprint`` is a plan rectangle centred on
    ``position``, so a 12" hood box with its back plate flat on the cladding centres at
    -7 1/4" - 6" = **-1'-1 1/4"**. That is the number pinned now, and it is pinned as a
    NEGATIVE — a positive x on either of these is the gable/cavity regression this test
    exists to catch.
    """
    hoods = {e.tag: e for e in catlin_plan.all_elements()
             if e.tag in ("EQ-M-ERV-HOOD-OA", "EQ-S-ERV-HOOD-EA")}
    assert set(hoods) == {"EQ-M-ERV-HOOD-OA", "EQ-S-ERV-HOOD-EA"}

    # Storey-relative mounts on datums 0'-0" and +10'-0". Mount.elevation is the 12" body's
    # BASE (plan/mep_erv_outdoor.py), so each centre is 6" above it: +1'-0" (4'-1" over grade;
    # the intake moved to the mud closet's west wall on 2026-11-27) and +17'-0" absolute.
    intake_base = hoods["EQ-M-ERV-HOOD-OA"].mount.elevation.meters / _FT
    intake_z = intake_base + 0.5
    exhaust_z = 10.0 + hoods["EQ-S-ERV-HOOD-EA"].mount.elevation.meters / _FT + 0.5
    assert intake_z == pytest.approx(1.0, abs=0.01)
    assert exhaust_z == pytest.approx(17.0, abs=0.01)
    assert exhaust_z - intake_z >= 3.0, "the discharge stands over the intake"

    # The intake stands proud of the WEST cladding (x -7 1/4" - 6" = -1'-1 1/4") on W-M-W1C at
    # y=27'-6"; the discharge on the NORTH wall (y 36'-7 1/4" + 6"), inside the house's width.
    x, y = (v / _FT for v in placed_xy(catlin_model_ro, hoods["EQ-M-ERV-HOOD-OA"]))
    assert x == pytest.approx(-13.25 / 12.0, abs=0.01)
    assert y == pytest.approx(27.5, abs=0.01)
    x, y = (v / _FT for v in placed_xy(catlin_model_ro, hoods["EQ-S-ERV-HOOD-EA"]))
    assert y == pytest.approx(444.75 / 12.0, abs=0.01)
    assert 0.0 < x < 6.0, "EQ-S-ERV-HOOD-EA must stand on W-S-N3B, which ends at x=6'-0\""


# --- the mixing box --------------------------------------------------------------------

@pytest.mark.catlin
def test_the_mixing_box_is_upstream_of_the_coil_and_the_strip_heater(catlin_model) -> None:
    """100 cfm of -15 F design outdoor air, half the house's fresh air, has to enter UPSTREAM
    of both the coil and the heat kit, or it reaches the rooms untempered. That is an airflow
    argument, not a packing outcome, and it is pinned here because no check grades it.

    Since 2026-11-11 the machine lies horizontal on RM-A-EAST-UNFIN's deck (SF-S-HP1 and its
    closet hatch retired): return in at the east end, discharge out the west. So:

    * the mixing box is wholly EAST of the cabinet, on its return face, and the return neck
      joins the two;
    * the heat kit slides into the cabinet's discharge (west) half, where Gree puts it;
    * every System 1 return lands in the box, so the fresh air mixes before the filter-less
      cabinet ever sees it (the filters are at the grilles)."""
    def box(tag):
        o = next(o for o in catlin_model.canvas_objects if o.tag == tag)
        xs = [x for x, _ in o.footprint]
        ys = [y for _, y in o.footprint]
        return min(xs), max(xs), min(ys), max(ys)

    mix, handler, strip = box("EQ-S-ERV-MIX"), box("EQ-S-HP1-AH"), box("EQ-S-HP1-STRIP")
    tol = 1e-9
    assert mix[0] >= handler[1] - tol
    assert handler[0] - tol <= strip[0] and strip[1] <= (handler[0] + handler[1]) / 2
    assert handler[2] - tol <= strip[2] and strip[3] <= handler[3] + tol

    def inside(xy, b):
        return b[0] - tol <= xy[0] <= b[1] + tol and b[2] - tol <= xy[1] <= b[3] + tol

    ducts = {d.tag: d for d in catlin_model.ducts}
    neck = ducts["DU-A-HP1-RET-NECK"]
    assert inside(neck.path[0], mix)
    assert neck.path[-1][0] == pytest.approx(handler[1], abs=1e-6)
    for tag in ("DU-S-HP-SUITE-RET-UP", "DU-S-ERV-HP-FEED"):
        assert inside(ducts[tag].path[-1], mix), tag
    assert inside(ducts["DU-S-HP-RET"].path[0], mix)  # runs from the box to its grille
    plan = {el.tag: el for el in catlin_model.plan.all_elements()}
    assert plan["EQ-S-ERV-MIX"].room == "RM-A-EAST-UNFIN"
    assert getattr(plan["EQ-S-ERV-MIX"], "soffit_ref", None) is None


@pytest.mark.catlin
def test_the_fresh_feed_ends_in_the_mixing_box_on_the_attic_deck(catlin_model) -> None:
    """The feed crosses the FS-ATTIC bays and comes up through FO-A-ERV-HPFEED-E onto the
    deck, ending in EQ-S-ERV-MIX's south face near its floor (2026-11-11: no drop through
    the second-storey ceiling any more)."""
    feed = next(d for d in catlin_model.ducts if d.tag == "DU-S-ERV-HP-FEED")
    assert feed.uid == "CSDV02AAAA"
    deck_top = 240.75
    tail = feed.z_m[-1] / M_PER_IN
    # 6" duct, its invert a quarter inch over the 3/4" sleeper it bears on (collar land, 2026-11-17).
    assert tail - 3.0 == pytest.approx(deck_top + 0.75 + 0.25, abs=0.01)
    # Its low point is the riser head the 30 degree skew leaves (2026-11-12, note §10.28).
    assert min(feed.z_m) / M_PER_IN == pytest.approx(230.25, abs=0.01)


# --- the 2026-09-12 standard-parts redesign (the buildability study BLD-08) -----------------

@pytest.mark.catlin
def test_every_radial_is_four_inch_galvanized_and_there_are_twenty(catlin_model) -> None:
    """The whole BLD-08 distribution decision, in one assertion.

    The 75 mm semi-rigid tube had three US sellers and no Minnesota dealer, so it is gone;
    the home-run TOPOLOGY is untouched. 4" and not 3" is a CATALOGUE decision — 3" pipe and
    collars are stocked, 3" dampers and grilles are not.
    """
    radials = [d for d in catlin_model.ducts
               if d.tag.startswith(("DU-B-ERV-R-", "DU-M-ERV-R-", "DU-A-ERV-R-"))]
    # 21 home runs plus REG-M-RET3's branch off LAUNDRY (2026-11-10); BED3's left 2026-11-11,
    # the sealed plant room's 2026-11-12; VANITY, BED1 and BED2 left and STAIR came 2026-11-20.
    assert len(radials) == 20, sorted(d.tag for d in radials)
    for duct in radials:
        assert duct.diameter_m == pytest.approx(4 * M_PER_IN), duct.tag
        assert duct.material == "galvanized", duct.tag


@pytest.mark.catlin
def test_every_trunk_riser_and_outdoor_leg_is_galvanized_at_its_stated_size(catlin_model) -> None:
    """Six inches everywhere except BOTH outdoor legs, which are eight as of 2026-09-15.

    Broan's manual asks for an 8" trunk above 200 cfm with long runs, and
    ``notes/erv_static_budget.md`` §7 priced that upsize as a fallback for months rather than
    building it. Both halves were bought in one day and for different reasons:

    * ``DU-ERV-EA`` first, because drawing the attic extract feed honestly — the riser had
      been reading as connected only because its head sat within the 3" joint tolerance of a
      bath radial — put 0.056 in. w.g. back on the extract column and took the delivered
      figure to 202 cfm, BELOW MN 1322 R403.5's 205. The term falls 0.1666 -> 0.0437.
    * ``DU-ERV-OA`` second, and it had been blocked on geometry rather than money: at its old
      chase station an 8" envelope overran the shaft's east face by an inch. Moving its hood
      to the north wall took the riser out of the chase entirely and the block with it. The
      term falls 0.1318 -> 0.0315, which is the single largest saving in the note.

    Area goes as d² while friction goes as V², which is why a 6" -> 8" step takes roughly
    three quarters off a term even against a slightly higher friction factor.
    """
    by_tag = {d.tag: d for d in catlin_model.ducts}
    for tag in ("DU-ERV-RISER-SUP", "DU-ERV-RISER-EXH", "DU-B-ERV-SUP-TRUNK",
                "DU-B-ERV-RET-TRUNK", "DU-S-ERV-HP-FEED"):
        assert by_tag[tag].diameter_m == pytest.approx(6 * M_PER_IN), tag
        assert by_tag[tag].material == "galvanized", tag
    for tag in ("DU-ERV-OA", "DU-ERV-EA"):
        assert by_tag[tag].diameter_m == pytest.approx(8 * M_PER_IN), tag
        assert by_tag[tag].material == "galvanized", tag


@pytest.mark.catlin
def test_no_run_in_the_house_is_semi_rigid_any_more(catlin_model) -> None:
    """``DUCT-T-SEMIRIGID-4`` stays in the catalog for the first run that needs a flexible
    leg through a truss web, and for ``notes/erv_static_budget.md`` §6's comparison — but
    nothing names it today, and a stray one would price and resist differently."""
    assert [d.tag for d in catlin_model.ducts if d.material == "semi_rigid"] == []


@pytest.mark.catlin
def test_every_plenum_states_its_port_count_and_its_port_size(catlin_plan) -> None:
    """``duct_ports`` is what turns ``plan/mep_erv_l2.py``'s "full at 10 of 10" from prose into
    a verdict. ``port_diameter`` is what keeps the 6" trunk collar out of the census."""
    types = {t.tag: t for t in catlin_plan.library.equipment_types}
    for tag, ports in (("EQ-T-ERV-MANIFOLD-6", 6), ("EQ-T-ERV-MANIFOLD-6-EXH", 6),
                       ("EQ-T-ERV-MANIFOLD-10", 10)):
        assert types[tag].duct_ports == ports, tag
        assert types[tag].port_diameter.meters == pytest.approx(4 * M_PER_IN), tag
        assert types[tag].static_loss_pa_at_cfm, tag
    # A hood is a one-port fitting and says so — it carries DUCT_MANIFOLD only because the
    # enum has no HOOD kind, and a second duct landing on one would be a real defect.
    for tag in ("EQ-T-ERV-HOOD-6", "EQ-T-ERV-HOOD-6-EXH"):
        assert types[tag].duct_ports == 1, tag
        assert types[tag].port_diameter.meters == pytest.approx(6 * M_PER_IN), tag


@pytest.mark.catlin
def test_the_port_census_is_clean_and_is_graded_by_POSITION_on_level_two(
        catlin_model) -> None:
    """``EQ-M-ERV-MAN-EXH`` was "full at 10 of 10", and every "where could a new terminal
    go" argument in ``plan/mep_erv_l2.py`` leaned on it. Level 2 went trunk-and-branch on
    2026-09-19 — thirteen home-run lanes will not leave that closet — so what leaves the box
    is ONE trunk (a flat 6x4 neck since 2026-11-08) and the count is 1 of 1.

    Both level-2 plenums dimension their collars now, so the census is POSITIONAL: each run
    is graded against the collar it lands on, within an inch. Ordering a ten-port plenum
    nobody lands ten pipes on is the BOM error the retype prevents."""
    from typehaus.checks.mep.erv_manifold_ports import erv_manifold_ports

    findings = erv_manifold_ports(check_context(model=catlin_model))
    assert [f.message for f in findings if f.result is Result.FAIL] == []
    exhaust = next(f for f in findings if "EQ-M-ERV-MAN-EXH" in f.message)
    assert '1 of 1 x 6" ports used, full' in exhaust.message
    supply = next(f for f in findings if "EQ-M-ERV-MAN-SUP" in f.message)
    # collar-living capped 2026-11-11: LIVING tees off BED.
    assert '2 of 2 x 4" collars used, each by one run, full' in supply.message


def test_the_duct_product_catalog_is_keyed_like_the_price_rows(catlin_plan) -> None:
    """``DuctProductType`` joins on (material, nominal diameter) — the same pair
    ``prices.toml``'s ``[ducts]`` qualifies on — so a run that prices as 4" galvanized cannot
    resist as something else."""
    rows = {(r.material, round(r.nominal_diameter.meters / M_PER_IN, 1)): r
            for r in catlin_plan.library.duct_product_types if r.section == "round"}
    assert ("galvanized", 4.0) in rows
    assert ("galvanized", 6.0) in rows
    # The physics is the engine's; these coefficients are ASHRAE reads the house owns.
    assert rows[("galvanized", 4.0)].roughness_m == pytest.approx(0.0000914)
    assert rows[("galvanized", 4.0)].bend_equivalent_length.meters == pytest.approx(30 * M_PER_IN)
    # Flex is three times the roughness and is named by no run — kept so the note's
    # rigid-versus-flex comparison reads off typed data.
    assert rows[("flex", 6.0)].roughness_m > 10 * rows[("galvanized", 6.0)].roughness_m


# --------------------------------------------------------------------------------------
# E3 — a plenum may state WHERE its collars are, not only how many (2026-09-19)
# --------------------------------------------------------------------------------------


def _plenum(tag="EQ-T-TEST-PLENUM", collars=((0.0, 0.0), (6.0, 0.0)), ports=None):
    from typehaus.model.placeables import PortCertainty, ServicePort
    from typehaus.model.types import EquipmentType

    return EquipmentType(
        tag=tag, name="test plenum", footprint=(inch(24), inch(8)), height=inch(8),
        plan_symbol="erv", source="test",
        duct_ports=len(collars) if ports is None else ports,
        port_diameter=inch(4),
        ports=(ServicePort(tag="trunk", service=Service.SUPPLY_AIR,
                           position=(ft(0), ft(0), inch(4))),
               *(ServicePort(tag=f"c{i}", service=Service.SUPPLY_AIR,
                             position=(inch(x), inch(y), inch(4)),
                             connection_size=inch(4),
                             certainty=PortCertainty.EXACT)
                 for i, (x, y) in enumerate(collars))))


def test_the_rect_elbow_row_is_the_static_budgets_rectangular_bend(catlin_plan) -> None:
    """The DuctStandard's r/W 1.0 elbow and DUCT-T-GALV-RECT-10's 59" bend are one reading:
    L = Co x De / f on the 8x4 trunk (notes/erv_static_budget.md, De 6.0935", f 0.026)."""
    from typehaus.model.ducts import DuctStandard

    std = next(e for e in catlin_plan.all_elements() if isinstance(e, DuctStandard))
    row = std.rect_elbow
    assert (row.radius_ratio, row.aspect_ratio) == (1.0, 0.5)
    rect = next(t for t in catlin_plan.library.duct_product_types
                if t.tag == "DUCT-T-GALV-RECT-10")
    assert rect.bend_equivalent_length.meters / M_PER_IN == pytest.approx(
        row.loss_c * 6.0935 / 0.026, abs=0.5)


def test_a_collar_is_an_exact_port_at_the_types_own_port_diameter() -> None:
    """No new field. The trunk spigot carries no section at all (``library/hvac.py``), so
    the two are told apart by what the product says rather than by a tag convention."""
    product = _plenum()
    assert [p.tag for p in product.collars()] == ["c0", "c1"]


def test_a_count_and_a_layout_of_one_part_must_agree() -> None:
    """Refused at load time, not graded: a box that says ten ports and draws eight is a
    fact about the typing, and every census taken from it would mean nothing."""
    with pytest.raises(ValueError, match="a count and a layout"):
        _plenum(collars=((0.0, 0.0), (6.0, 0.0)), ports=10)


def test_two_collars_closer_than_their_own_diameter_are_one_hole() -> None:
    """Thirteen 4" radials leaving two plenums on 2" centres is what this refuses."""
    with pytest.raises(ValueError, match="closer than their own diameter"):
        _plenum(collars=((0.0, 0.0), (2.0, 0.0)))


def test_an_undimensioned_plenum_still_counts(catlin_model) -> None:
    """The shared catalog part states how many collars it has and nothing about where —
    there is no shop drawing behind a commodity box. The count verdict is unchanged, and
    the basement and attic plenums are where it is still exercised: those three name
    ``library/hvac.py`` types and are counted, not placed."""
    from typehaus.checks.mep.erv_manifold_ports import erv_manifold_ports

    findings = erv_manifold_ports(check_context(model=catlin_model))
    counted = next(f for f in findings if "EQ-A-ERV-MAN-EXH" in f.message)
    assert '4 of 6 x 4" ports used, 2 spare' in counted.message  # STAIR, 2026-11-20
    assert "by POSITION" not in counted.message


def test_port_at_declines_a_half_inch_tie() -> None:
    """Two collars equally near a run's end is a coin toss the model has no business
    making: a radial re-aimed at its neighbour's collar looks precise and is wrong."""
    from typehaus.resolve.mep_ports import PORT_AMBIGUITY_M, PlacedPort, port_at

    assert PORT_AMBIGUITY_M == pytest.approx(0.5 * M_PER_IN)

    def _port(tag, x):
        return PlacedPort(equipment_tag="EQ-X", port_tag=tag, service="supply_air",
                          duct_system="supply", x_m=x, y_m=0.0, z_m=0.0, exact=True,
                          section_m=(0.1016, 0.1016), collar=True)

    ports = [_port("c0", -0.05), _port("c1", 0.05)]

    class _Model:
        plan = None

    import typehaus.resolve.mep_ports as module
    original = module.placed_ports
    module.placed_ports = lambda _model: ports
    try:
        # Dead centre between two collars 4" apart: a tie, and a tie is not an answer.
        assert port_at(_Model(), (0.0, 0.0), 0.0, duct_system="supply",
                       tolerance_m=0.2) is None
        # Moved onto one of them, it is no longer a tie.
        landed = port_at(_Model(), (-0.05, 0.0), 0.0, duct_system="supply",
                         tolerance_m=0.2)
        assert landed is not None and landed.port_tag == "c0"
    finally:
        module.placed_ports = original


def test_a_collar_claimed_twice_FAILs() -> None:
    """A collar is one hole and takes one pipe. Thirteen radials off two plenums on 2"
    centres is the layout this refuses, and it refuses it by name."""
    from types import SimpleNamespace

    from typehaus.checks.mep.erv_manifold_ports import _graded_by_collar
    from typehaus.findings import Result
    from typehaus.resolve.mep_ports import PlacedPort

    def _collar(tag, x):
        return PlacedPort(equipment_tag="EQ-X", port_tag=tag, service="supply_air",
                          duct_system="supply", x_m=x, y_m=0.0, z_m=0.0, exact=True,
                          section_m=(0.1016, 0.1016), collar=True)

    def _duct(tag, x):
        return SimpleNamespace(tag=tag, path=((x, 0.0), (x, 3.0)), z_m=(0.0, 0.0))

    obj = SimpleNamespace(tag="EQ-X", type_ref="EQ-T-X")
    collars = [_collar("c0", 0.0), _collar("c1", 0.2)]

    # Both radials drawn at the same collar: the far one has nowhere left to land.
    ctx = SimpleNamespace(model=SimpleNamespace(ducts=[_duct("DU-A", 0.0),
                                                       _duct("DU-B", 0.0)]))
    (finding,) = _graded_by_collar("mep.erv_manifold_ports", obj, collars,
                                   ["DU-A", "DU-B"], ctx, '4"')
    assert finding.result is Result.FAIL
    assert "claimed by 2 runs" in finding.message
    assert "DU-A, DU-B" in finding.message

    # One on each: graded by POSITION and passing.
    ctx = SimpleNamespace(model=SimpleNamespace(ducts=[_duct("DU-A", 0.0),
                                                       _duct("DU-B", 0.2)]))
    (finding,) = _graded_by_collar("mep.erv_manifold_ports", obj, collars,
                                   ["DU-A", "DU-B"], ctx, '4"')
    assert finding.result is Result.PASS
    assert "graded by POSITION" in finding.message

    # One of them drawn at the plenum's centre instead of on a collar: stranded by name.
    ctx = SimpleNamespace(model=SimpleNamespace(ducts=[_duct("DU-A", 0.0),
                                                       _duct("DU-B", 0.1)]))
    (finding,) = _graded_by_collar("mep.erv_manifold_ports", obj, collars,
                                   ["DU-A", "DU-B"], ctx, '4"')
    assert finding.result is Result.FAIL
    assert "DU-B" in finding.message and "free: c1" in finding.message
