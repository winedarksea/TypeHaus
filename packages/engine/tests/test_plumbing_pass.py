"""Routed 3D runs, wet-wall occupancy, concrete coverage, staggered-stud framing,
fixture-unit tables, and the plumbing takeoff block."""

from __future__ import annotations

import pytest

from typehaus.checks import run_from_model
from typehaus.checks.registry import Tier


@pytest.fixture(scope="module")
def code_report(catlin_model):
    return run_from_model(catlin_model, [], tier=Tier.CODE)


# --- routed 3D runs -------------------------------------------------------------------

def test_legacy_two_invert_runs_still_resolve(catlin_model):
    """A run authored with only start/end inverts (the old schema) interpolates linearly
    and keeps its endpoint elevations — no source edit was needed for existing vents."""
    run = next(r for r in catlin_model.pipe_runs if r.tag == "PR-M-WC-VENT")
    assert run.z_m is not None and len(run.z_m) == len(run.path)
    assert run.z_start_m == pytest.approx(run.z_m[0])
    assert run.z_end_m == pytest.approx(run.z_m[-1])
    # Monotonic between the two authored inverts.
    assert min(run.z_m) >= min(run.z_start_m, run.z_end_m) - 1e-9
    assert max(run.z_m) <= max(run.z_start_m, run.z_end_m) + 1e-9


def test_vertical_drops_count_in_developed_length(catlin_model):
    """The main collector drops a foot at the WC1 sleeve (repeated plan point); its
    resolved length is the 3D developed length, longer than the plan polyline."""
    run = next(r for r in catlin_model.pipe_runs if r.tag == "PR-B-MAIN-DRAIN")
    plan_len = sum(
        ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
        for a, b in zip(run.path[:-1], run.path[1:], strict=False))
    assert run.length_m > plan_len + 0.2  # the ~1' drop at the sleeve


def test_pipe_runs_emit_viewer_solids_by_system(catlin_model):
    categories = {s.category for s in catlin_model.solids
                  if s.category.startswith("pipe_")}
    assert {"pipe_drain", "pipe_water_cold", "pipe_water_hot", "pipe_vent"} <= categories


def test_dry_fire_collector_and_access_fittings_clear_eighty_and_a_half_inches(catlin_model_ro):
    """Raising only the pipe would leave its physical cleanout in the shooting lane."""
    from shapely.geometry import box
    from typehaus.quantities import M_PER_IN
    from typehaus.resolve.mep_envelopes import envelopes as run_envelopes
    from typehaus.resolve.room_floor import room_floor_elevation

    floor = room_floor_elevation(catlin_model_ro, next(r for r in catlin_model_ro.rooms if r.tag == "RM-B-WORKSHOP"))
    lane = box(40.5 * M_PER_IN, 13 * M_PER_IN, 68 * M_PER_IN, 352 * M_PER_IN)
    main = next(run for run in catlin_model_ro.pipe_runs if run.tag == "PR-B-MAIN-DRAIN")
    # The under-slab leg's jog (2026-11-05) passes beneath the lane, buried; only what stands
    # above the floor has to clear it.
    envelopes = [prism for prism in next(e for e in run_envelopes(catlin_model_ro) if e.tag == main.tag).prisms
                 if prism.footprint.intersection(lane).area > 0 and prism.z1_m > floor]
    assert envelopes
    assert min(prism.z0_m for prism in envelopes) >= floor + 80.5 * M_PER_IN
    fittings = [solid for solid in catlin_model_ro.solids
                if solid.tag.startswith("CO-B-COLLECTOR")]
    assert fittings
    assert min(solid.z0_m for solid in fittings) >= floor + 80.5 * M_PER_IN


def test_erv_condensate_stays_outside_the_dry_fire_lane(catlin_model_ro):
    from shapely.geometry import box
    from typehaus.quantities import M_PER_IN
    from typehaus.resolve.mep_envelopes import envelopes as run_envelopes

    lane = box(40.5 * M_PER_IN, 8.0625 * M_PER_IN, 68 * M_PER_IN, 411.625 * M_PER_IN)
    condensate = next(run for run in catlin_model_ro.pipe_runs if run.tag == "PR-B-ERV-COND")
    assert all(prism.footprint.intersection(lane).area == 0
               for prism in next(e for e in run_envelopes(catlin_model_ro) if e.tag == condensate.tag).prisms)


def test_erv_condensate_falls_to_the_utility_sink(catlin_model_ro):
    """No pump and no sump (owner, 2026-10-17): the line falls the whole way and ends over
    FX-B-UTIL-SINK's basin (2026-10-30), an air gap over its 34" rim of at least twice the
    pipe's diameter (UPC 801.3), below the 43" faucet box since the case dropped (§10.22)."""
    import math

    from shapely.geometry import Point, Polygon

    from typehaus.quantities import M_PER_IN
    from typehaus.resolve.room_floor import room_floor_elevation

    run = next(r for r in catlin_model_ro.pipe_runs if r.tag == "PR-B-ERV-COND")
    sink = next(o for o in catlin_model_ro.canvas_objects if o.tag == "FX-B-UTIL-SINK")
    assert Polygon(sink.footprint).contains(Point(run.path[-1]))
    room = next(r for r in catlin_model_ro.rooms if r.tag == "RM-B-WORKSHOP")
    gap = (run.z_m[-1] - room_floor_elevation(catlin_model_ro, room)) / M_PER_IN - 34
    assert gap >= 2 * run.diameter_m / M_PER_IN
    for a, b, za, zb in zip(run.path, run.path[1:], run.z_m, run.z_m[1:]):
        run_ft = math.dist(a, b) / M_PER_IN / 12
        assert za - zb >= 0
        if run_ft > 0:
            assert (za - zb) / M_PER_IN / run_ft >= 0.125


def test_hydrant_backflow_preventer_is_on_the_hydrant_branch_only(catlin_model_ro):
    """Owner, 2026-10-29: the dual check guards the hydrant branch, not the house trunk."""
    from typehaus.quantities import M_PER_IN
    from typehaus.resolve.mep_queries import pipe_elevations_at
    from typehaus.resolve.room_floor import room_floor_elevation

    valve = next(item for item in catlin_model_ro.pipe_accessories if item.tag == "PA-G-HYD-BFP")
    riser = next(run for run in catlin_model_ro.pipe_runs if run.tag == valve.pipe_ref)
    floor = room_floor_elevation(catlin_model_ro, next(r for r in catlin_model_ro.rooms if r.tag == "RM-B-STAIR"))
    assert valve.pipe_ref == "PR-G-HYDRANT-CW"
    assert set(riser.serves) == {"FX-G-HYDRANT"}
    # On the tee, 6" inboard of W-B-N2's concrete since 2026-10-31.
    assert valve.position == pytest.approx((132 * M_PER_IN, 420 * M_PER_IN))
    assert (valve.z_m - floor) / M_PER_IN == pytest.approx(36)
    heights = pipe_elevations_at(riser, valve.position)
    assert min(heights) <= valve.z_m <= max(heights)


# --- wet-wall occupancy ---------------------------------------------------------------

@pytest.mark.slow
def test_wet_wall_occupancy_passes_for_the_bath1_risers(code_report):
    """Both BATH1 risers stand inside ``D-M-BATH1``'s rough opening; ``mep.wet_wall_
    occupancy`` passes them because a riser inside a wall's footprint is inside the wall
    and a doorway is still footprint — ``mep.run_through_opening`` is what actually checks
    them. ``W-M-BAE``'s two stud bays, one each side of the door, don't take the pair (the
    hot line's 1" fiberglass sleeve doesn't fit the south bay beside PR-B-LAV1-DRAIN, and
    the north bay puts a stop half an inch off a finished corner), so the pair lives in
    ``W-M-HS1`` -- the wall the water closet's carrier stands in and the lavatory backs
    onto. See the BATH1 pair in ``houses/catlin/plan/mep_supply.py``.
    """
    rows = [f for f in code_report.findings if f.check_id == "mep.wet_wall_occupancy"
            and {"PR-B-CW-BATH1", "PR-B-HW-BATH1"}.intersection(f.element_tags)]
    assert rows and all(f.result.value == "pass" for f in rows)
    assert any("W-M-HS1" in f.message for f in rows)


def test_wet_wall_occupancy_flags_a_pipe_too_fat_for_its_wall(catlin_model):
    from typehaus.resolve.mep import wet_wall_occupancy

    run = next(r for r in catlin_model.pipe_runs if r.tag == "PR-B-CW-BATH1")
    assert not wet_wall_occupancy(run, catlin_model)
    import dataclasses
    fat = dataclasses.replace(run, diameter_m=0.2)  # an 8" pipe in a 5.5" wall
    problems = wet_wall_occupancy(fat, catlin_model)
    assert any(p["kind"] == "too_shallow" for p in problems)


@pytest.mark.parametrize("spacing_in, noted", [(None, True), (16, True), (24, False)])
def test_a_long_in_wall_run_is_one_stud_bay_of_that_wall(spacing_in, noted):
    """20" of pipe crosses a stud laid 16" apart, and may lie in one bay laid 24" apart."""
    from types import SimpleNamespace

    from _box_plan import STUD_WALL, box_library, box_plan, resolved

    from typehaus.model import inch
    from typehaus.quantities import M_PER_IN
    from typehaus.resolve.mep import wet_wall_occupancy

    (stud,) = STUD_WALL.layers
    framing = stud.framing.model_copy(
        update={"spacing": None if spacing_in is None else inch(spacing_in)})
    wall = STUD_WALL.model_copy(
        update={"layers": (stud.model_copy(update={"framing": framing}),)})
    model = resolved(box_plan(library=box_library(assemblies=(wall,))))
    ring = model.wall("W-1").layers[0].polygon
    y = (min(p[1] for p in ring) + max(p[1] for p in ring)) / 2
    run = SimpleNamespace(tag="P", path=((1.0, y), (1.0 + 20 * M_PER_IN, y)), diameter_m=0.02,
                          wall_refs=("W-1",), z_m=None)
    kinds = [p["kind"] for p in wet_wall_occupancy(run, model)]
    assert kinds == (["long_horizontal"] if noted else [])


# --- concrete coverage ----------------------------------------------------------------

def test_every_concrete_crossing_is_sleeved(catlin_model):
    from typehaus.resolve.mep import concrete_crossings

    unsleeved = [c for c in concrete_crossings(catlin_model) if c["sleeve"] is None]
    assert not unsleeved, unsleeved


@pytest.mark.slow
def test_a_duct_through_concrete_is_walked_and_sleeved(catlin_plan):
    """B5: ducts are walked too, and an air sleeve is claimed only by air. Catlin has no duct
    through a pour since the framed x=18' wall (decision #112), so the witness is a 4" supply
    duct spliced through the south foundation wall with its cast sleeve."""
    from typehaus.model.enums import DuctRouting, DuctSystem, Service
    from typehaus.model.mep import DuctRun, SleevePenetration
    from typehaus.quantities import inch, pt
    from typehaus.resolve import resolve
    from typehaus.resolve.mep import concrete_crossings

    duct = DuctRun(uid="TSTDC00001", tag="DU-TEST-AIR", system=DuctSystem.SUPPLY,
                   path=(pt(inch(60), inch(36)), pt(inch(60), inch(-36))),
                   elevations=(inch(84), inch(84)), diameter=inch(4),
                   routing=DuctRouting.CHASE, material="galvanized", design_cfm=10)
    sleeve = SleevePenetration(
        uid="TSTDC00002", tag="SP-TEST-AIR", host_ref="W-B-S1", position=pt(inch(60), inch(4)),
        pipe_diameter=inch(4), sleeve_diameter=inch(6), axis="horizontal",
        purpose=Service.SUPPLY_AIR, center_elevation=inch(84 - 109.4375))
    plan = catlin_plan.with_elements(
        "basement", (*catlin_plan.storey_elements("basement"), duct, sleeve))
    model, _ = resolve(plan)
    rows = [(c["host"], c["system"], c["sleeve"]) for c in concrete_crossings(model)
            if c["run"] == "DU-TEST-AIR"]
    assert rows == [("W-B-S1", "supply_air", "SP-TEST-AIR")]


@pytest.mark.slow
def test_sleeve_coverage_and_alignment_are_clean(code_report):
    for check_id in ("mep.sleeve_coverage", "mep.sleeve_alignment",
                     "mep.drain_slope", "mep.footing_clearance",
                     "mep.sewer_exit_invert", "mep.pipe_sizing",
                     "mep.under_slab_burial"):
        rows = [f for f in code_report.findings if f.check_id == check_id]
        assert rows, check_id
    for check_id in ("mep.sleeve_coverage", "mep.sleeve_alignment",
                     "mep.drain_slope", "mep.under_slab_burial",
                     "mep.footing_clearance", "mep.sewer_exit_invert",
                     "mep.pipe_sizing"):
        fails = [f.message for f in code_report.findings
                 if f.check_id == check_id and f.result.value == "fail"]
        assert not fails, (check_id, fails)


@pytest.mark.slow
def test_sewer_exit_matches_its_cast_sleeve(code_report):
    rows = [f for f in code_report.findings
            if f.check_id == "mep.sewer_exit_invert" and "SP-B-SEWER-EXIT" in f.message]
    assert rows and all(f.result.value == "pass" for f in rows)


def test_building_drain_leaves_under_the_footing_not_through_the_wall(catlin_model):
    """The sewer connection is below the slab, and the foundation's geometry then leaves the
    building drain exactly one way out.

    The walls stop at -9'-0", which is the slab *top*, so there is no wall to pass through at
    an under-slab invert; the footings run -9'-8" to -9'-0", so the drain leaves beneath one
    inside a protection sleeve (UPC 314.1). This pins that arrangement — a future edit that
    quietly re-hosts the exit onto a wall would be authoring a hole through concrete that
    does not extend that far down.
    """
    exit_sleeve = next(s for s in catlin_model.sleeves if s.tag == "SP-B-SEWER-EXIT")
    assert exit_sleeve.host_category == "footing"
    assert exit_sleeve.axis == "horizontal"
    # Below the footing's own underside: it passes under the bearing plane, not through it.
    assert exit_sleeve.center_z_m < exit_sleeve.z0_m

    slab = next(s for s in catlin_model.solids if s.tag == "SL-B-FLOOR")
    main = next(r for r in catlin_model.pipe_runs if r.tag == "PR-B-MAIN-DRAIN")
    # The run starts at the basement ceiling and ends under the slab: the collector is still
    # hung where the upper-floor stacks arrive, and only its last leg is buried.
    assert main.z_m[0] > slab.z1_m
    assert main.z_m[-1] < slab.z0_m
    # Monotonic fall the whole way — a building drain that ever rises is a blockage.
    assert all(b <= a + 1e-9 for a, b in zip(main.z_m, main.z_m[1:], strict=False))


def test_the_basement_slab_fixtures_drain_by_gravity(catlin_model):
    """The basement's slab fixtures stand *on* the slab, so they can only drain if the main
    runs below them; before the re-route the main hung 6'-6" overhead and none of these
    runs could be authored at all. Covers the one 3" branch the bath group and the sauna
    floor drain share (2026-11-25).
    """
    slab = next(s for s in catlin_model.solids if s.tag == "SL-B-FLOOR")
    main = next(r for r in catlin_model.pipe_runs if r.tag == "PR-B-MAIN-DRAIN")
    branches = {
        # branch tag: (fixtures it carries, the vent branch that serves each)
        "PR-B-SAUNA-DRAIN": (
            ("FX-B-BATH-WC", "FX-B-BATH-SH", "FX-B-BATH-LAV", "FX-B-SAUNA-FD"),
            ("PR-B-BATH-WC-VENT", "PR-B-SAUNA-VENT", "PR-B-BATH-LAV-VENT",
             "PR-B-SAUNA-FD-VENT")),
    }
    for arm_tag, (fixtures, vent_tags) in branches.items():
        arm = next(r for r in catlin_model.pipe_runs if r.tag == arm_tag)
        assert set(fixtures) <= set(arm.serves), arm_tag
        # Each ties onto the main's under-slab leg (its last segments, past the drop's offset),
        # and arrives no lower than the main's invert where it lands — a branch below the
        # main it joins would not flow.
        assert any(_on_segment(arm.path[-1], a, b)
                   for a, b in zip(main.path[-4:], main.path[-3:], strict=False)), arm_tag
        assert arm.z_m[-1] >= _invert_at(main, arm.path[-1]) - 1e-9, arm_tag
        # Buried, not cast into the slab.
        assert max(arm.z_m[1:]) + arm.diameter_m / 2.0 <= slab.z0_m, arm_tag
        # And each is vented, which needed the drain to exist first.
        for fixture, vent_tag in zip(fixtures, vent_tags, strict=True):
            vent = next(r for r in catlin_model.pipe_runs if r.tag == vent_tag)
            assert fixture in vent.serves, vent_tag


# `drain_tie_ins`/`accumulated_serves` derive the topology with this; import the one
# source of truth rather than cross-checking a fork.
from typehaus.resolve.mep import on_pipe_segment as _on_segment  # noqa: E402


def _invert_at(run, point):
    from typehaus.resolve.mep import pipe_invert_at

    z = pipe_invert_at(run, point)
    assert z is not None, f"{point} is not on {run.tag}"
    return z


# --- drain-load topology ----------------------------------------------------------------

def test_drain_loads_roll_up_through_the_routed_geometry(catlin_model):
    """The building drain grades on the union of every run that discharges into it —
    the FX-1 serves convention (slab branches not re-listed on the main) can no longer
    hide load. 34 authored + 8 slab-branch DFU = 42, which is what forced the 4" main;
    the attic guest studio's water closet, lavatory, shower and wet-bar sink discharge
    into the same stack without moving that number — IPC Table 710.1(2) gives a 4"
    building drain 180 DFU at 1/8"/ft, so there is headroom either way.

    The correct total is 48, not 49: ``_DFU`` is keyed on ``plan_symbol``, where
    ``kitchen-sink`` is 2.0 DFU (it carries the grinder and dishwasher branch) against
    ``vanity``/``lavatory`` at 1.0, and FX-M-BATH2-SINK's stand-in type
    ``FX-KITCHEN-SINK-33`` had been loading the bathroom lavatory as a kitchen sink.
    Retyping it to the real 54" vanity took the house to its correct 48. This number
    going up by one without a fixture being added would mean that stand-in has crept
    back somewhere. FX-B-UTIL-SINK (2026-10-30, a 2 DFU laundry tray) took it to 50."""
    from typehaus.resolve.mep import accumulated_serves, drain_tie_ins
    from typehaus.takeoff.plumbing_calc import branch_load, fixture_units

    drains = [r for r in catlin_model.pipe_runs if r.system == "drain"]
    acc = accumulated_serves(drains)
    units = {row.tag: row for row in fixture_units(catlin_model.plan)}
    main = acc["PR-B-MAIN-DRAIN"]
    # Union by fixture tag — a fixture listed on both its branch and the main counts once.
    assert len(main) == len(set(main))
    for fx in ("FX-B-BATH-WC", "FX-B-BATH-SH", "FX-B-SAUNA-FD", "FX-B-BATH-LAV"):
        assert fx in main, fx
    load, unresolved = branch_load(main, units, "drain")
    assert not unresolved
    assert load == 50.0
    # Every drain run discharges somewhere except the building drain itself and the runs
    # that terminate at an air gap — the condensate lines and the water heater's TPR
    # relief discharge, which Minn. R. 4714.0608 (UPC 608.5) requires to end within 18" of the
    # floor and forbids
    # to be piped into a drain at all. A new run silently missing its tie-in would show up
    # here as an extra terminal, understating every load downstream of it.
    #
    # PR-B-ERV-COND ends over FX-B-UTIL-SINK (since 2026-10-30), not on a drain run, so it
    # stays a terminal. PR-B-COND still air-gaps over FX-B-SAUNA-FD.
    ties = drain_tie_ins(drains)
    terminals = {r.tag for r in drains} - set(ties)
    #
    # The two balcony condensers' defrost lines (PR-S-HP1-COND / PR-S-HP2-COND) used to be
    # the most literal air gaps on this list, discharging over TR-SG-GUTTER's rim. Both
    # units moved to a ground pad on 2026-09-02 and drip onto it, so there is no pipe at all
    # any more — see houses/catlin/notes/heat_pump_ground_pad.md. The garden overflow's beam
    # pipe was the other sleeve termination until 2026-09-23; the leg is all FrenchDrain now.
    # PR-M-COND-HP3 / PR-A-COND-HP1: the north units' air gaps over FX-B-UTIL-SINK (2026-11-11);
    # PR-B-ERV-EA-DRAIN, DU-ERV-EA's tee line, beside them (2026-11-21).
    # The washer barrel ends at the specified P-trap. Its separate branch joins the main.
    assert terminals == {"PR-B-COND", "PR-B-MAIN-DRAIN", "PR-B-WH-TPR", "PR-B-ERV-COND",
                         "PR-B-WH-COND", "PR-M-COND-HP3", "PR-A-COND-HP1",
                         "PR-B-ERV-EA-DRAIN", "PR-M-WASH-STANDPIPE"}


def test_rollup_is_a_union_never_a_sum_and_unknown_never_partial():
    """Synthetic three-run tree: branch B (fixture also re-listed on main M) and orphan O.
    The rollup must count the shared fixture once, leave the orphan alone, and go UNKNOWN
    downstream when any upstream tag has no table row."""
    from types import SimpleNamespace

    from typehaus.resolve.mep import accumulated_serves
    from typehaus.takeoff.plumbing_calc import FixtureUnits, branch_load

    def run(tag, path, z, serves):
        return SimpleNamespace(tag=tag, system="drain", path=path, z_m=z, serves=serves)

    main = run("M", ((0.0, 0.0), (10.0, 0.0)), (-0.5, -0.6), ("FX-A",))
    branch = run("B", ((5.0, 3.0), (5.0, 0.0)), (-0.3, -0.55), ("FX-A", "FX-B"))
    orphan = run("O", ((20.0, 20.0), (25.0, 20.0)), (-0.3, -0.4), ("FX-C",))
    acc = accumulated_serves([main, branch, orphan])
    assert acc["M"] == ("FX-A", "FX-B")
    assert acc["O"] == ("FX-C",)
    units = {"FX-A": FixtureUnits("FX-A", "toilet", None, 3.0, 2.5, 0.0, 2.5),
             "FX-B": FixtureUnits("FX-B", "lavatory", None, 1.0, 1.0, 1.0, 1.5)}
    load, unresolved = branch_load(acc["M"], units, "drain")
    assert load == 4.0 and not unresolved
    # FX-B loses its table row: the main's load is unknowable, never 3.0-and-shrug.
    load, unresolved = branch_load(acc["M"], {"FX-A": units["FX-A"]}, "drain")
    assert load is None and unresolved == ("FX-B",)


def test_a_sibling_terminating_on_the_same_junction_is_not_a_parent():
    """Several branches all ending on one wye point are siblings discharging into
    whatever continues downstream — deriving parent links between them would both
    inflate their loads and put a cycle in the graph (catlin's WC2/BATH1 junction)."""
    from types import SimpleNamespace

    from typehaus.resolve.mep import drain_tie_ins

    def run(tag, path, z, serves=()):
        return SimpleNamespace(tag=tag, system="drain", path=path, z_m=z, serves=serves)

    junction = (3.0, 0.0)
    a = run("A", ((3.0, 5.0), junction), (-0.5, -0.61))
    b = run("B", ((3.0, -5.0), junction), (-0.5, -0.61))
    main = run("M", ((0.0, 0.0), (10.0, 0.0)), (-0.6, -0.7))
    ties = drain_tie_ins([a, b, main])
    assert ties == {"A": "M", "B": "M"}


# --- staggered-stud framing -----------------------------------------------------------

def test_staggered_wet_wall_frames_2x4_on_2x6_plates(catlin_model):
    wall = next(w for w in catlin_model.walls if w.tag == "W-S-BD-N")
    studs = [m for m in wall.members if m.category == "stud"]
    plates = [m for m in wall.members if "plate" in m.category]
    assert {p.profile for p in plates} == {"2x6"}
    module = [s for s in studs if s.profile == "2x4"]
    assert module, "staggered module studs missing"
    # Alternating faces: module studs sit off the centerline on both sides.
    axis_y = wall.axis[0][1]
    offsets = {round(s.p0[1] - axis_y, 3) for s in module}
    assert len(offsets) == 2 and all(abs(abs(o) - 0.0254) < 1e-3 for o in offsets)


@pytest.mark.slow
def test_bearing_walls_stay_continuous_2x6(code_report):
    rows = [f for f in code_report.findings
            if f.check_id == "structural.wet_wall_bearing"]
    assert rows and all(f.result.value == "pass" for f in rows)


# --- fixture units + takeoff ----------------------------------------------------------

def test_dfu_table_sizing():
    from typehaus.model.fixture_class import FixtureClass
    from typehaus.takeoff.plumbing_calc import (
        required_drain_diameter_in,
        required_supply_size_in,
        trap_arm_limit_in,
    )

    assert required_drain_diameter_in(1) == 1.25
    assert required_drain_diameter_in(3) == 2.0
    assert required_drain_diameter_in(1, (FixtureClass.KITCHEN_SINK,)) == 2.0  # Table 702.1 note 2
    assert required_drain_diameter_in(18) == 3.0
    assert required_drain_diameter_in(500) is None
    assert required_supply_size_in(8) == 0.75
    assert trap_arm_limit_in(0.0508) == 60.0  # 2"
    assert trap_arm_limit_in(1.0) is None


def test_branch_load_reports_unresolved_rather_than_partial_sums():
    from typehaus.takeoff.plumbing_calc import FixtureUnits, branch_load

    units = {"A": FixtureUnits("A", "toilet", None, 3.0, 2.5, 0.0, 2.5)}
    load, unresolved = branch_load(("A", "B"), units, "drain")
    assert load is None and unresolved == ("B",)
    load, unresolved = branch_load(("A",), units, "drain")
    assert load == 3.0 and not unresolved


def test_laundry_pair_keeps_its_fixture_units_under_the_stacked_type(catlin_model):
    """The fixture-unit tables are keyed on ``plan_symbol``, so retyping the washer to the
    stacked pair silently zeroes its 3 DFU unless ``washer-dryer-stacked`` has its own rows.
    A stack is still one washer for code: the heat-pump dryer above it drains condensate to
    an indirect waste, which is not a drainage fixture and takes no water at all."""
    from typehaus.takeoff.plumbing_calc import fixture_units

    units = {u.tag: u for u in fixture_units(catlin_model.plan)}
    washer = units["FX-M-LAUNDRY"]
    assert washer.symbol == "washer-dryer-stacked"
    assert (washer.dfu, washer.wsfu_total) == (3.0, 4.0)
    tub = units["FX-M-LAUNDRY-SINK"]
    assert tub.symbol == "laundry-sink"
    assert (tub.dfu, tub.wsfu_total) == (2.0, 1.5)


def test_plumbing_takeoff_block_shape(catlin_model):
    import json

    from typehaus.takeoff.plumbing import plumbing_takeoff

    block = plumbing_takeoff(catlin_model)
    assert set(block) == {"riser", "fixture_units", "takeoff"}
    assert block["riser"] and all(
        len(v) == 3 for row in block["riser"] for v in row["vertices"])
    assert block["fixture_units"]["total_dfu"] > 0
    assert block["takeoff"]["cast_in"], "the pour-day list must not be empty"
    assert any(r["material"] == "pex" for r in block["takeoff"]["pipe"])
    json.dumps(block)  # the whole block must be JSON-serializable


def test_reader_and_check_share_the_fixture_unit_derivation(monkeypatch):
    """The invariant that keeps the public page and the permit finding in agreement: the
    takeoff block and ``mep.pipe_sizing`` both read ``takeoff.plumbing_calc``."""
    from types import SimpleNamespace

    from typehaus.checks.mep.plumbing_dwv import pipe_sizing
    from typehaus.takeoff import plumbing, plumbing_calc

    assert plumbing.fixture_units is plumbing_calc.fixture_units

    class Read(Exception):
        pass

    def read(_plan):
        raise Read

    monkeypatch.setattr(plumbing_calc, "fixture_units", read)
    with pytest.raises(Read):
        pipe_sizing(SimpleNamespace(plan=None))

