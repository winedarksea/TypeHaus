"""The garage frost-free hydrant — the project's first water-supply run.

This file pins more than one fixture. It pins that a supply run resolves at the elevation
it was authored at, that a fixture needing no DRAIN does not trip the drain-sleeve rule,
and that the freeze-depth rule can actually fail.
"""

from __future__ import annotations

from dataclasses import replace

import pytest
from _helpers import CATLIN, check_context

from typehaus.findings import Result
from typehaus.model.enums import PipeSystem, Service

_M_TO_FT = 3.280839895


def _context(model):
    return check_context(model=model)


def _hydrant(model):
    return model.plan.by_tag("FX-G-HYDRANT")


def _supply(model):
    return next(run for run in model.pipe_runs if run.tag == "PR-G-HYDRANT-CW")


# --- 1. the type -------------------------------------------------------------------------

def test_the_hydrant_type_needs_water_and_nothing_else(catlin_plan):
    """The absence is the design. A hydrant drains through its own weep at the buried
    shutoff, not into the sanitary system — and because `needs` carries no Service.DRAIN,
    `_missing_sleeve_findings` will not fire a false "no sleeve" FAIL against it."""
    fixture_type = next(t for t in catlin_plan.library.fixture_types
                        if t.tag == "FX-HYDRANT-Y34SS")
    assert fixture_type.needs == frozenset({Service.WATER_COLD})
    assert Service.DRAIN not in fixture_type.needs
    assert fixture_type.plan_symbol == "woodford-y34ss"
    # The installation requirements stay on the schedule even with a modeled breaker.
    assert "vacuum breaker" in fixture_type.source
    assert "coating" in fixture_type.source


def test_the_hydrant_draws_its_own_symbol(catlin_plan):
    """An unlisted plan_symbol raises at load; a *missing* one silently falls back to the
    anonymous rectangle every symbol-less type gets. Neither is what this wants."""
    from typehaus.model.placeable_symbols import plan_symbol_strokes, symbol_names

    product = next(t for t in catlin_plan.library.fixture_types if t.tag == "FX-HYDRANT-Y34SS")
    symbol = product.plan_symbol
    width, depth = (v.meters for v in product.footprint)
    assert symbol in symbol_names()
    strokes = plan_symbol_strokes(symbol, width, depth)
    assert len(strokes) >= 3, "riser, handle and outlet at minimum"
    # Every stroke stays inside the type's own footprint, like every other symbol.
    for stroke in strokes:
        for x, y in stroke["points"]:
            assert abs(x) <= width / 2, stroke
            assert abs(y) <= depth / 2, stroke


# --- 2. the instance, and where it lives --------------------------------------------------

def test_the_hydrant_is_authored_in_an_editable_module(catlin_model):
    """Fixtures are UI-movable, so authoring one in a non-editable module is a hard build
    error (loader.uneditable_movable_element). That is exactly why the type and the instance
    are split: fixture_types.py uses frozenset and cannot be editable."""

    from typehaus.source import load_plan

    provenance = load_plan(
        CATLIN).provenance
    location = provenance.location("FX-G-HYDRANT")
    assert location is not None
    assert location.file.endswith("fixtures.py"), location.file
    assert provenance.is_editable("FX-G-HYDRANT")
    # Its *type* is the opposite, and deliberately so: fixture_types.py uses frozenset,
    # which the editable dialect forbids, which is exactly why the two are split.
    assert not provenance.is_editable("FX-HYDRANT-Y34SS")


@pytest.mark.catlin
def test_the_hydrant_is_on_the_garage_storey_at_the_authored_spot(catlin_model):
    hydrant = _hydrant(catlin_model)
    assert hydrant.room == "RM-GARAGE"
    x, y = hydrant.position.xy_m
    # x=11'-0", which is 5'-0" east of the garage's west wall — the station this hydrant has
    # always had RELATIVE TO ITS FOOTINGS. The garage moved 6'-0" east on 2026-09-07 and the
    # hydrant went with it: the clear zone is derived from FT-GF-W's 45° influence line, so
    # holding the absolute x would have put the shutoff inside that footing's own 20" strip.
    assert x * _M_TO_FT == pytest.approx(11.0, abs=1e-6)
    assert y * _M_TO_FT == pytest.approx(48 + 1.3125 / 12, abs=1e-6)
    # It stands free, and that is the design rather than a missing reference: a 6'-0" bury
    # cannot sit against a wall whose footing bears at -4'-2" without putting its shutoff
    # and weep stone inside the 45° influence line. → test_the_hydrant_assembly_clears_...
    assert hydrant.wall_ref is None


@pytest.mark.catlin
def test_the_hydrant_stands_clear_of_everything_else_in_the_garage(catlin_model):
    """A working annulus around the handle, graded on the resolved bodies.

    A y-only proxy is wrong here: the workbench can sit close in y while still 24" apart in x.
    What the hydrant actually
    needs is plan clearance in both axes: room to swing a hose onto the spout and to get a
    hand on the handle, from whatever else the corner is asked to hold.

    12" is the number. The bench came back beside ST-G-SERVICE on 2026-10-30 and is now the
    nearest placeable with the old 6-inch marker. The narrower product envelope makes
    ED-G-LT3 the nearest peer; both remain over 24 inches clear.
    """
    from shapely.geometry import Polygon

    garage = [obj for obj in catlin_model.canvas_objects if obj.room == "RM-GARAGE"]
    hydrant = next(obj for obj in garage if obj.tag == "FX-G-HYDRANT")
    body = Polygon(hydrant.footprint)
    tight = {obj.tag: body.distance(Polygon(obj.footprint)) * _M_TO_FT * 12
             for obj in garage if obj.tag != hydrant.tag}
    assert tight, "the garage resolves no other placeable to grade against"
    assert min(tight.values()) >= 12, sorted(tight.items(), key=lambda kv: kv[1])[:3]
    # Named so a future move reads as a decision (ED-G-LT3's tube became a lampholder, 2026-11-24).
    assert min(tight, key=tight.get) == "FURN-G-WORKBENCH"
    assert tight["FURN-G-WORKBENCH"] >= 24.0


# --- 3. the supply run --------------------------------------------------------------------

def test_the_supply_run_carries_the_hydrant(catlin_model):
    """Not the project's *only* cold run — the whole domestic distribution is authored too —
    but the hydrant's own feed must still exist and serve it."""
    runs = [r for r in catlin_model.pipe_runs if r.system == PipeSystem.WATER_COLD.value]
    hydrant = [r for r in runs if r.tag == "PR-G-HYDRANT-CW"]
    assert len(hydrant) == 1
    assert "FX-G-HYDRANT" in hydrant[0].serves


@pytest.mark.catlin
def test_the_supply_run_stays_six_feet_down_for_its_whole_length(catlin_model):
    """The number that matters, and the one that is easy to get wrong. PipeRun elevations
    resolve as `storey datum + authored`, so the same authored -6' on the basement's -9'
    datum would land at -15' absolute. This run is filed on `main` (datum 0' = grade)
    precisely so the authored number means what it says."""
    run = _supply(catlin_model)
    assert run.storey == "main"
    grade = catlin_model.plan.project.site.grade.meters
    # Every buried vertex holds the 6' bury — not the terminal standpipe (the hydrant's own
    # self-draining barrel) and not the warm legs inside the basement, north of which the
    # branch leaves through SP-B-N3-HYD (y > 35'-6").
    assert run.z_m is not None
    buried = [z for (_x, y), z in zip(run.path[:-1], run.z_m[:-1], strict=True)
              if y > 35.5 / _M_TO_FT]
    assert buried
    for z in buried:
        assert (grade - z) * _M_TO_FT == pytest.approx(6.0, abs=1e-6)
    # ...and 72" is well below the 42" footing frost depth, not in conflict with it.
    assert (grade - buried[0]) > 42 / 12 / _M_TO_FT


def test_the_supply_sleeve_is_a_water_penetration_on_the_slabs_own_storey(catlin_model):
    """The sleeve's purpose defaults to DRAIN, which this is not — say it or the takeoff and
    every purpose-scoped check read it as waste.

    The sleeve is filed on `garage`, with SL-G-FLOOR and with the fixture it serves, via
    ``Slab.top_elevation`` — the storey tags of the three must agree with the structure
    they belong to."""
    sleeve = catlin_model.plan.by_tag("SP-G-HYDRANT")
    assert sleeve.purpose is Service.WATER_COLD
    assert sleeve.host_ref == "SL-G-FLOOR"
    resolved = next(s for s in catlin_model.sleeves if s.tag == "SP-G-HYDRANT")
    assert resolved.storey == "garage"
    assert resolved.serves_fixture == "FX-G-HYDRANT"
    assert next(o for o in catlin_model.canvas_objects
                if o.tag == "FX-G-HYDRANT").storey == "garage"
    slab = next(s for s in catlin_model.solids if s.tag == "SL-G-FLOOR")
    assert slab.storey == "garage"


def test_the_hydrant_stands_on_the_garage_slab_not_on_the_storey_datum(catlin_model):
    """The bug this test exists for: the hydrant floated 22" in the air.

    RM-GARAGE's floor is SL-G-FLOOR, poured at grade and filed on `main`, while the `garage`
    storey datum is the ICF stem top 1'-10" above it. A mount elevation measured off the
    storey datum therefore lands a floor-standing fixture 22" over its own floor, which is
    exactly where this one stood until `resolve_placeables` was taught to measure off
    `room_floor_elevation` instead. No source file states the offset — the resolver derives
    it — so nothing but this assertion would catch the regression.
    """
    hydrant = next(o for o in catlin_model.canvas_objects if o.tag == "FX-G-HYDRANT")
    slab = next(s for s in catlin_model.solids if s.tag == "SL-G-FLOOR")
    # The slab falls to the door (decision #138): the hydrant stands on it where it is.
    assert hydrant.z_m == pytest.approx(slab.top_at(*hydrant.position), abs=1e-6)
    grade = catlin_model.plan.project.site.grade.meters
    assert slab.z1_m == pytest.approx(grade, abs=1e-6)
    # ...and that is within the fall of a full GARAGE_STEM_REVEAL below its storey.
    storey = next(s for s in catlin_model.plan.storeys if s.tag == "garage")
    assert (storey.elevation.meters - slab.z1_m) * _M_TO_FT == pytest.approx(
        1 + 10 / 12, abs=1e-6)


def test_the_whole_garage_stands_on_its_floor_not_on_the_stem_top(catlin_model):
    """The fix is not hydrant-specific and must not become so. Everything in RM-GARAGE was
    22" high — the workbench off the floor, every device off its authored height — because
    one shared resolver measured them all from the same wrong plane."""
    by_tag = {o.tag: o for o in catlin_model.canvas_objects}
    grade = catlin_model.plan.project.site.grade.meters
    slab = next(s for s in catlin_model.solids if s.tag == "SL-G-FLOOR")

    def floor(tag):  # the falling floor where it stands; a ceiling mount keeps the low edge
        item = by_tag[tag]
        return grade if item.mount and item.mount.kind.value == "ceiling" else slab.top_at(
            *item.position)

    assert by_tag["FURN-G-WORKBENCH"].z_m == pytest.approx(floor("FURN-G-WORKBENCH"), abs=1e-6)
    # ** ED-G-SW IS AUTHORED AT 76", NOT THE HOUSE'S USUAL 46", AND THAT IS THE POINT OF
    # THIS ASSERTION RATHER THAN AN EXCEPTION TO IT. ** It is reached from ST-G-SERVICE's top
    # tread, 27.2" over the slab this datum measures from (80" over the interior landing,
    # 2026-09-11 to 2026-10-13). 76" over the floor is 48.8" over the tread. The contract
    # under test is unchanged: whatever is authored resolves that far above the FLOOR, never
    # the stem top. EQ-G-HEATER is authored at 8' since the DR-238 infrared unit (762d64646).
    for tag, above_floor_ft in (("ED-G-RC-240", 4.0), ("ED-G-EV-1450", 4.0),
                                ("EQ-G-HEATER", 8.0), ("ED-G-SW", 76 / 12),
                                ("ED-G-LT1", 8.0)):
        # 0.006 ft: ED-G-SW's toggle face is centred on its 3-gang plate beside a taller GFCI.
        assert (by_tag[tag].z_m - floor(tag)) * _M_TO_FT == pytest.approx(
            above_floor_ft, abs=6e-3), tag
    # The one deliberate exception: the ED-G-EXT-LT-E/-W pair is authored with no `room` (it
    # stands outside RM-GARAGE, and `electrical.wet_location` decides "exterior" from that),
    # so both keep the storey datum plan/lighting_garage.py already accounts for: 5'-8" over a datum
    # 1'-10" up is 7'-6" over the apron, 6" clear of D-G-OVERHEAD's head.
    for tag in ("ED-G-EXT-LT-E", "ED-G-EXT-LT-W"):
        assert (by_tag[tag].z_m - grade) * _M_TO_FT == pytest.approx(7.5, abs=1e-6), tag


@pytest.mark.catlin
def test_the_pedestal_and_its_block_out_are_gone(catlin_model):
    """The hydrant uses the garage's own slab, not a separate pedestal (notes/garage_hydrant.md).
    Both pieces went together — a block-out sleeve whose host no longer exists is an orphan
    reference, not a leftover detail."""
    assert catlin_model.plan.by_tag("SL-G-HYDRANT-PED") is None
    assert catlin_model.plan.by_tag("SP-G-HYDRANT-PED") is None
    assert not [s for s in catlin_model.solids if s.tag == "SL-G-HYDRANT-PED"]
    # What stayed is what actually does the work: the slab penetration and the drywell.
    assert catlin_model.plan.by_tag("SP-G-HYDRANT") is not None
    assert catlin_model.plan.by_tag("DRW-G-HYDRANT") is not None


@pytest.mark.catlin
def test_the_gravel_pit_is_the_only_drainage_path(catlin_model):
    """There is deliberately no floor drain — see notes/garage_hydrant.md. The Y34's head
    self-drains through a weep at its buried shutoff, into stone packed around the valve —
    not into a separate exterior catch basin, so the pit sits on the hydrant's own stack."""
    pit = catlin_model.plan.by_tag("DRW-G-HYDRANT")
    assert pit.depth.meters * _M_TO_FT == pytest.approx(1.5, abs=1e-6)
    assert pit.geotextile
    assert "FX-G-HYDRANT" in pit.inlet_refs
    # Collocated with the hydrant's own supply stack (SP-G-HYDRANT), not offset to some
    # exterior spot — the weep has to reach stone at the valve, not stone a pipe carries it to.
    x_ft, y_ft = pit.position.xy_m[0] * _M_TO_FT, pit.position.xy_m[1] * _M_TO_FT
    # x=11'-0" since 2026-09-07: the pit rides HYDRANT_X_FT, and the hydrant moved 6'-0"
    # east with the garage that sets its footing clearances.
    assert x_ft == pytest.approx(11.0, abs=1e-6)
    assert y_ft == pytest.approx(48 + 1.3125 / 12, abs=1e-6)
    position = _hydrant(catlin_model).position.xy_m
    assert pit.position.xy_m == pytest.approx(position)
    for tag in ("SP-G-HYDRANT", "PA-G-HYD-SEAT"):
        assert catlin_model.plan.by_tag(tag).position.xy_m == pytest.approx(position), tag
    run = _supply(catlin_model)
    assert run.path[-2] == run.path[-1] == pytest.approx(position)
    # The buried leg: from W-B-N2's outer face (y=36'-0") to the hydrant. The tee is 6"
    # inboard of the wall's inner face since 2026-10-31 and is not trench.
    assert (run.path[-1][1] - 36 * 12 * 0.0254) * _M_TO_FT == pytest.approx(
        12 + 1.3125 / 12, abs=1e-6)
    # Stone from 5'-6" to 7'-0" *below grade*: the 6' shutoff sits 6" below the top of it
    # with a foot of stone under the weep. → test_the_hydrant_assembly_clears_the_footings.
    # Depths are read from grade, not from the house datum: grade is at -2'-6", so the
    # absolute elevations are -8'-0" / -9'-6" and the bury above is unchanged.
    grade_ft = catlin_model.plan.project.site.grade.meters * _M_TO_FT
    solid = next(s for s in catlin_model.solids if s.tag == "DRW-G-HYDRANT")
    assert solid.category == "drywell"
    assert (solid.z1_m * _M_TO_FT - grade_ft) == pytest.approx(-5.5, abs=1e-6)
    assert (solid.z0_m * _M_TO_FT - grade_ft) == pytest.approx(-7.0, abs=1e-6)
    # No drain fixture, and no DRAIN run, anywhere in the garage.
    garage_fixtures = [e for e in catlin_model.plan.storey_elements("garage")
                       if e.element_kind == "Fixture"]
    types = {t.tag: t for t in catlin_model.plan.library.fixture_types}
    assert not [f for f in garage_fixtures
                if Service.DRAIN in types[f.type_ref].needs]


@pytest.mark.catlin
def test_the_hydrant_assembly_clears_the_footings(catlin_model):
    """The thing that put this fixture where it is, checked as geometry rather than as a
    position it happens to have.

    Everything at the shutoff is 22" below the garage footings' -4'-2" bearing plane, and
    the weep stone reaches 34" below it. UPC 314.1's 45° influence line asks for that much
    lateral clearance from the footing edge before an excavation stops loading the footing.
    At the old (1'-6", 62') the riser had 8" and the stone pocket overlapped FT-GF-W's
    footprint outright; `mep.footing_clearance` walks pipe runs only, so nothing graded the
    pocket at all and the riser was passing on a sleeve that protected nothing.

    Being *under* a footing is not clearance from it — the cone opens downward — so the one
    crossing that stays, PR-G-HYDRANT-CW passing beneath FT-GF-S-DR, is sleeved rather than
    spaced.

    ** ONE STRAIGHT LEG SINCE 2026-09-16. ** The hydrant is now at (11', 48'-1 5/16"),
    beside ST-G-SERVICE, and the service enters the basement at x=11'-0" under ST-B2M's
    landing: no buried turn, and the one footing crossing is perpendicular.
    """
    from shapely.affinity import translate
    from shapely.geometry import Point, Polygon
    from shapely.ops import unary_union

    footings = [s for s in catlin_model.solids
                if s.category == "footing" and s.tag.startswith("FT-GF-")]
    pour = unary_union([Polygon(s.outline) for s in footings])
    bearing = min(s.z0_m for s in footings)

    pit = next(s for s in catlin_model.solids if s.tag == "DRW-G-HYDRANT")
    stone = Polygon(pit.outline)
    assert not stone.intersects(pour), "the weep excavation is under the footing"
    assert stone.distance(pour.boundary) + 1e-9 >= bearing - pit.z0_m, \
        "the weep excavation is inside the footings' 45° influence line"
    # The owner requested the southern limit; the next 1/16" station must fail clearance.
    farther_south = translate(stone, yoff=-0.0254 / 16)
    assert farther_south.distance(pour.boundary) < bearing - pit.z0_m

    # The riser, at the deep end where the shutoff is.
    run = _supply(catlin_model)
    riser = Point(run.path[-1])
    assert riser.distance(pour.boundary) + 1e-9 >= bearing - min(run.z_m), \
        "the hydrant riser is inside the footings' 45° influence line"

    # Wall, hydrant, rise: no buried turn, so nothing travels along a footing's cone. The
    # lateral beside it is one straight leg too.
    xs = {round(p[0], 9) for p in run.path[2:]}
    assert len(xs) == 1, "the buried branch is one straight north-south leg"
    lateral = next(r for r in catlin_model.pipe_runs if r.tag == "PR-G-SERVICE-CW")
    assert len({round(p[0], 9) for p in lateral.path}) == 1


# --- 4. the check -------------------------------------------------------------------------

def test_the_freeze_depth_rule_passes_on_the_house_as_built(catlin_model):
    """Three findings for this hydrant, and none of them UNKNOWN.

    ``PipeAccessory`` is the element that lets the shutoff and vacuum breaker be graded
    instead of merely UNKNOWN: `PA-G-HYD-SEAT`/`PA-G-HYD-VB` are what the third finding
    grades.
    """
    from typehaus.checks.mep.plumbing import hydrant_freeze_depth

    findings = [f for f in hydrant_freeze_depth(_context(catlin_model))
                if "FX-G-HYDRANT" in f.element_tags]
    assert not [f for f in findings if f.result is not Result.PASS], \
        [f.message for f in findings if f.result is not Result.PASS]
    messages = " | ".join(f.message for f in findings)
    assert "below grade over its whole length" in messages   # bury depth
    assert "PR-B-CW-TRUNK stays inside the conditioned envelope" in messages  # warm tee
    assert "SP-G-HYDRANT" in messages                        # the sleeve
    assert "PA-G-HYD-SEAT" in messages and "PA-G-HYD-VB" in messages


@pytest.mark.slow
def test_a_sleeve_the_run_misses_does_not_protect_it(catlin_model):
    """The defect this fixture's move came out of, pinned as a rule rather than as geometry.

    SP-GF-W-HYD was authored at (0'-9.6", 61'-6") on FT-GF-W, boring the footing's full 20"
    width east-west at the 6' bury while the pipe it claimed to protect ran *parallel* to
    that footing 8" away and never crossed it. `mep.footing_clearance` graded three PASSes
    on it, because the test was only "some sleeve on this pour within 0.3 m" and 8.4" is
    0.213 m. A sleeve is the hole a pipe goes through; proximity is not the question.

    Re-author that sleeve here — offset from the run by more than its own bore, exactly as
    the deleted one was — and the crossing it sits on must go back to FAIL, naming the
    sleeve as present-but-useless so the reader knows to move it rather than add one.
    """
    from typehaus.checks.mep.plumbing_concrete import footing_clearance
    from typehaus.model import ft, pt
    from typehaus.resolve import resolve

    ctx = _context(catlin_model)
    sleeve = catlin_model.plan.by_tag("SP-GF-S-HYD")
    # Slide it 8" off the run's x=5' line, still inside its host footing so it resolves.
    strayed = sleeve.model_copy(update={"position": pt(ft(5, 8), ft(41))})
    # Patch the storey that actually HOLDS the sleeve, found rather than named: this read
    # "main" until 2026-09-13, when the garage's MEP moved to its own `g-deck`. A
    # `with_elements` call naming the wrong storey is a silent no-op — the sleeve never
    # strayed, the crossing kept its by-name PASS, and the test asserted FAIL against a
    # model identical to the control.
    host = next(storey.tag for storey in catlin_model.plan.storeys
                if any(e.tag == sleeve.tag
                       for e in catlin_model.plan.storey_elements(storey.tag)))
    patched = catlin_model.plan.with_elements(
        host, [strayed if e.tag == sleeve.tag else e
               for e in catlin_model.plan.storey_elements(host)])
    model, _ = resolve(patched)
    findings = [f for f in footing_clearance(
        type(ctx)(plan=patched, model=model, preferences=ctx.preferences,
                  profile=ctx.profile))
        if "PR-G-HYDRANT-CW" in f.element_tags]
    assert [f.result for f in findings] == [Result.FAIL], \
        [f.message for f in findings]
    message = findings[0].message
    # It names the nearest sleeve on the pour; since 2026-10-29 that is the lateral's own.
    assert "SP-GF-S-" in message and "protects nothing" in message

    # And the unmoved house is the control: same crossing, same sleeve, PASS by name.
    passing = [f for f in footing_clearance(ctx) if "PR-G-HYDRANT-CW" in f.element_tags]
    assert [f.result for f in passing] == [Result.PASS]
    assert "SP-GF-S-HYD" in passing[0].message


def test_the_yard_hydrant_and_the_wall_hydrants_are_graded_differently(catlin_model):
    """The house has both families now, and the boundary between them is the thing most
    likely to break quietly: a wall hydrant has no bury depth, so holding it to 72" would
    fail it forever. See ``notes/balcony_irrigation.md``."""
    from typehaus.checks.mep.plumbing import hydrant_freeze_depth

    findings = hydrant_freeze_depth(_context(catlin_model))
    assert not [f for f in findings if f.result is Result.FAIL]
    graded = {tag for f in findings for tag in f.element_tags if tag.startswith("FX-")}
    assert {"FX-G-HYDRANT", "FX-M-PORCH-HYD", "FX-S-BALCONY-HYD"} <= graded
    for tag in ("FX-M-PORCH-HYD", "FX-S-BALCONY-HYD"):
        message = " | ".join(f.message for f in findings if tag in f.element_tags)
        assert "no bury depth to grade" in message
        assert "below grade" not in message


@pytest.mark.slow
def test_a_shallow_supply_run_fails_the_freeze_depth_rule(catlin_model):
    """At 4' below grade it fails the 6' bury its type states, and passes the 42" frost depth
    a type stating none is held to."""
    from typehaus.checks.mep.plumbing import hydrant_freeze_depth
    from typehaus.model import ft

    ctx = _context(catlin_model)
    run = catlin_model.plan.by_tag("PR-G-HYDRANT-CW")
    shallow_z = catlin_model.plan.project.site.grade + ft(-4)
    shallow = run.model_copy(update={"elevations": tuple(
        shallow_z if e.feet < 0 else e for e in run.elevations)})
    patched = catlin_model.plan.with_elements(
        "main", [shallow if e.tag == run.tag else e
                 for e in catlin_model.plan.storey_elements("main")])
    from typehaus.resolve import resolve
    model, _ = resolve(patched)

    def not_passed(plan, profile=ctx.profile):
        return [f for f in hydrant_freeze_depth(replace(
            ctx, plan=plan, model=model, profile=profile)) if f.result is not Result.PASS]

    (failure,) = not_passed(patched)
    assert "48\"" in failure.message and "72\"" in failure.message

    def stating(bury):
        library = patched.library
        return patched.model_copy(update={"library": library.model_copy(update={
            "fixture_types": tuple(t.model_copy(update={"bury_depth": bury})
                                   for t in library.fixture_types)})})

    # A product made for less than the frost depth is still held to the frost depth.
    (above_frost,) = not_passed(stating(ft(4)), replace(ctx.profile, frost_depth_in=60.0))
    assert above_frost.result is Result.FAIL and '60" frost depth' in above_frost.message

    unstated = stating(None)
    assert not not_passed(unstated)
    (gap,) = not_passed(unstated, replace(ctx.profile, frost_depth_in=None))
    assert gap.result is Result.UNKNOWN and "states no bury depth" in gap.message


@pytest.mark.slow
def test_a_run_that_surfaces_mid_way_fails_even_with_deep_ends(catlin_model):
    """The failure people actually get: a supply routed up into the building and back down
    freezes at the high point, not at its ends."""
    from typehaus.checks.mep.plumbing import hydrant_freeze_depth
    from typehaus.model import ft, m, pt
    from typehaus.resolve import resolve

    ctx = _context(catlin_model)
    run = catlin_model.plan.by_tag("PR-G-HYDRANT-CW")
    # Put a vertex at -1'-0" midway along the buried leg while both of its ends stay deep:
    # the run now surfaces between the wall and the hydrant, which is where it freezes. The
    # standpipe exemption pops only the one terminal barrel, so the tail stays graded.
    wall, hydrant = run.path[-3], run.path[-2]
    mid = pt(wall.x, m((wall.y.meters + hydrant.y.meters) / 2))
    rising = run.model_copy(update={
        "path": (*run.path[:-2], mid, *run.path[-2:]),
        "elevations": (*run.elevations[:-2], ft(-1), *run.elevations[-2:])})
    patched = catlin_model.plan.with_elements(
        "main", [rising if e.tag == run.tag else e
                 for e in catlin_model.plan.storey_elements("main")])
    model, _ = resolve(patched)
    failures = [f for f in hydrant_freeze_depth(
        type(ctx)(plan=patched, model=model, preferences=ctx.preferences,
                  profile=ctx.profile)) if f.result is Result.FAIL]
    assert len(failures) == 1
    assert "high point" in failures[0].message


def test_the_hydrant_does_not_trip_the_drain_sleeve_rule(catlin_model):
    """The reason FX-HYDRANT-Y34SS declares no Service.DRAIN. If it did, the hydrant would
    be read as a drain fixture over a structural slab with no drain sleeve serving it."""
    from typehaus.checks.mep.plumbing import sleeve_alignment

    findings = sleeve_alignment(_context(catlin_model))
    assert not [f for f in findings
                if f.result is Result.FAIL and "FX-G-HYDRANT" in f.element_tags]


# --- 5. the export ------------------------------------------------------------------------

def test_the_hydrant_reaches_ifc_as_a_flow_terminal(catlin_ifc_path):
    """A fixture with no IFC class falls to IfcBuildingElementProxy, which no downstream
    plumbing schedule reads as a fixture."""
    ifcopenshell = pytest.importorskip("ifcopenshell")

    model = ifcopenshell.open(str(catlin_ifc_path))
    hydrant = next(e for e in model.by_type("IfcProduct") if e.Name == "FX-G-HYDRANT")
    # IfcSanitaryTerminal is an IfcFlowTerminal subtype — the family a plumbing schedule
    # collects, and specifically not IfcBuildingElementProxy.
    assert hydrant.is_a("IfcFlowTerminal"), hydrant.is_a()
