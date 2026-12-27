"""MEP plumbing — sleeves, drain runs, checks (→ Permit-ready plan set Phase 2)."""

from __future__ import annotations

import copy
import dataclasses
import math

import pytest
from _helpers import CATLIN

from typehaus.checks import run_from_model
from typehaus.checks.registry import Tier
from typehaus.emit.draw.schedules.plumbing import rough_in_rows
from typehaus.model.fixture_class import FixtureClass
from typehaus.quantities import M_PER_IN
from typehaus.resolve.mep_tie_ins import drain_tie_ins
from typehaus.resolve.mep_trap_arm import developed_arm, wet_vent_data
from typehaus.resolve.placeables import placed_xy


@pytest.fixture(scope="module")
def kitchen_sleeve_model(catlin_plan):
    """Catlin with a sleeve under the kitchen sink's authored outlet: the deck sleeve
    ``SP-M-KITCH`` went with ``SL-M-DECK`` (decision #112), and the sink is still the one
    fixture whose ``drain_position`` is far from its footprint centre."""
    from typehaus.model.mep import SleevePenetration
    from typehaus.quantities import inch
    from typehaus.resolve import resolve

    fixture = catlin_plan.by_tag("FX-M-KITCH-SINK")
    sleeve = SleevePenetration(
        uid="TSTMP00001", tag="SP-TEST-KITCH", host_ref="SL-B-FLOOR",
        position=fixture.drain_position, pipe_diameter=inch(2), sleeve_diameter=inch(3),
        serves_fixture="FX-M-KITCH-SINK")
    plan = catlin_plan.with_elements(
        "basement", (*catlin_plan.storey_elements("basement"), sleeve))
    model, _ = resolve(plan)
    return model


@pytest.mark.slow
def test_expected_drain_point_is_the_authored_outlet_when_there_is_one(kitchen_sleeve_model):
    """A fixture whose waste does not drop under its own footprint authors
    ``drain_position``, and that override — not the fixture's footprint center — is what the
    sleeve must sit under. The kitchen sink's drain leaves at the wall behind the cabinet."""
    catlin_model = kitchen_sleeve_model
    sleeve = next(s for s in catlin_model.sleeves if s.tag == "SP-TEST-KITCH")
    fixture = catlin_model.plan.by_tag("FX-M-KITCH-SINK")
    assert fixture.drain_position is not None
    assert sleeve.expected_center == fixture.drain_position.xy_m
    assert sleeve.expected_center != placed_xy(catlin_model, fixture)


def test_floor_wc_drains_under_its_own_bowl(catlin_model):
    """A floor-mounted WC puts the closet flange under the bowl, at its type's DRAIN port, so
    the convention needs no override. RM-B-BATH's WC is on a slab."""
    from typehaus.model import Service
    from typehaus.resolve.mep_sleeves import expected_port_point

    sleeve = next(s for s in catlin_model.sleeves if s.tag == "SP-B-BATH-WC")
    fixture = catlin_model.plan.by_tag("FX-B-BATH-WC")
    assert fixture.drain_position is None
    flange = expected_port_point(catlin_model, fixture.tag, Service.DRAIN)[:2]
    assert sleeve.expected_center == pytest.approx(flange)
    assert sleeve.offset_m == pytest.approx(0.0, abs=1e-9)


@pytest.mark.catlin
@pytest.mark.slow
def test_catlin_sleeve_expectation_sources_agree(kitchen_sleeve_model):
    """On this house the three expectation sources are not in conflict, and that is the
    point: SP-TEST-KITCH's authored outlet, the vertex of the run serving it, and the
    sleeve's own position are one point. Precedence only ever decides a disagreement, so if
    this test starts needing it, something drifted."""
    from typehaus.resolve.mep import _pipe_expected_point

    catlin_model = kitchen_sleeve_model
    sleeve = next(el for el in catlin_model.plan.all_elements()
                  if el.element_kind == "SleevePenetration" and el.tag == "SP-TEST-KITCH")
    fixture = catlin_model.plan.by_tag("FX-M-KITCH-SINK")
    assert _pipe_expected_point(catlin_model, sleeve) == fixture.drain_position.xy_m


def test_authored_drain_position_outranks_the_routed_run():
    """The precedence in `_expected_sleeve_point`, pinned on a deliberate disagreement:
    authored `drain_position` beats a routed vertex, which beats the fixture convention.

    Order matters in the direction that surfaces defects. If a routed run could override the
    override, a stale `drain_position` would be silently ignored instead of failing
    `mep.sleeve_alignment` — which is exactly how SP-M-WC2's old position hid. So re-routing
    a run away from an authored flange must move the *expectation* nowhere; the sleeve stays
    where the human put it and the check reports the gap.
    """
    from types import SimpleNamespace

    from typehaus.model.enums import Service
    from typehaus.model.mep import SleevePenetration
    from typehaus.model.spatial import Fixture
    from typehaus.quantities import inch, m, pt
    from typehaus.resolve.mep import _expected_sleeve_point
    from typehaus.resolve.model import ResolvedPipeRun

    flange = pt(m(1.0), m(1.0))          # what the plan says
    routed = (m(4.0).meters, m(4.0).meters)  # where the run actually goes — 3m away
    sleeve = SleevePenetration(
        uid="TESTSLV001", tag="SP-T", host_ref="SL-T", position=flange,
        pipe_diameter=inch(3), sleeve_diameter=inch(4), serves_fixture="FX-T")
    assert sleeve.purpose == Service.DRAIN
    run = ResolvedPipeRun(
        uid="TESTRUN001", tag="PR-T", storey="main", system="drain",
        path=(routed, (routed[0], routed[1] + 1.0)), diameter_m=inch(3).meters,
        z_start_m=0.0, z_end_m=0.0, length_m=1.0, serves=("FX-T",))

    fixture = Fixture(uid="TESTFIX001", tag="FX-T", type_ref="FX-TOILET-STD",
                      position=pt(m(1.2), m(1.2)), drain_position=flange)
    held = {"fixture": fixture}
    model = SimpleNamespace(plan=SimpleNamespace(by_tag=lambda tag: held["fixture"]),
                            pipe_runs=[run])

    # The routed vertex is inside the snap radius of nothing here — it is 3m off — but the
    # authored point answers regardless of how near or far the run is.
    with_override = _expected_sleeve_point(model, sleeve)
    assert with_override == flange.xy_m

    # Drop the override and the run's own vertex becomes the expectation.
    held["fixture"] = fixture.model_copy(update={"drain_position": None})
    near = pt(m(1.05), m(1.0))  # a vertex within the 0.3m snap of the sleeve center
    model.pipe_runs = [ResolvedPipeRun(
        uid="TESTRUN002", tag="PR-T2", storey="main", system="drain",
        path=(near.xy_m, routed), diameter_m=inch(3).meters,
        z_start_m=0.0, z_end_m=0.0, length_m=1.0, serves=("FX-T",))]
    assert _expected_sleeve_point(model, sleeve) == near.xy_m


def test_a_sleeve_through_a_block_foundation_wall_has_a_host() -> None:
    """Solid is the layer's own ``framed`` flag, not the tag ``concrete``."""
    from types import SimpleNamespace

    from typehaus.resolve.mep_sleeves import _sleeve_host
    from typehaus.resolve.model import ResolvedLayer, ResolvedWall

    ring = ((0.0, 0.0), (3.0, 0.0), (3.0, 0.2), (0.0, 0.2))

    def host(framed: bool):
        layer = ResolvedLayer("core", "cmu", "structure", 0.2, ring, framed=framed)
        wall = ResolvedWall(uid="u", tag="W", storey="s", assembly="A", layers=(layer,),
                            axis=((0.0, 0.1), (3.0, 0.1)), z0_m=0.0, z1_m=2.4,
                            is_foundation=True)
        return _sleeve_host(SimpleNamespace(solids=[], wall=lambda _tag: wall), "W", (1.0, 0.1))

    assert host(framed=False) == (ring, 0.0, 2.4, "wall", "W")
    assert host(framed=True) is None  # a stud wall with no sheathing still has no band


def test_lav_expected_drain_point_projects_onto_wet_wall(catlin_model):
    """A hot-water fixture with no authored override and no drain port drains back to its wet
    wall, so the expectation is its footprint centre *projected onto that wall's axis*.

    Built from the real house's own library rather than read off a sleeve: catlin has no
    unoverridden lavatory left over concrete, and RM-B-BATH's lav authors a
    ``drain_position``, which by decision 4 short-circuits the projection this measures."""
    from typehaus.model.spatial import Fixture
    from typehaus.quantities import ft, pt
    from typehaus.resolve.mep import _expected_drain_point

    lav = catlin_model.plan.by_tag("FX-B-BATH-LAV")
    wall = catlin_model.wall("W-B-BA-N")  # runs in x, so the projection fixes y
    stand_off = Fixture(uid="FXTESTLAV1", tag="FX-T-LAV", type_ref="FX-LAV-24",
                        room=lav.room, position=pt(ft(15), ft(19)),
                        wall_ref="W-B-BA-N")
    lib = catlin_model.plan.library
    class _Plan:
        library = lib.model_copy(update={"fixture_types": tuple(
            t.model_copy(update={"ports": ()}) if t.tag == "FX-LAV-24" else t
            for t in lib.fixture_types)})

        def by_tag(self, tag):
            return stand_off if tag == stand_off.tag else catlin_model.plan.by_tag(tag)

    model = copy.copy(catlin_model)
    model.plan = _Plan()

    point = _expected_drain_point(model, stand_off.tag)
    assert point is not None
    assert point[0] == pytest.approx(ft(15).meters, abs=1e-6)
    assert point[1] == pytest.approx(wall.axis[0][1], abs=1e-6)


def test_drain_position_override_wins():
    from typehaus.model.spatial import Fixture
    from typehaus.quantities import ft, pt
    from typehaus.resolve.mep import _expected_drain_point

    fixture = Fixture(uid="FX1", tag="FX-OVR", type_ref="FX-LAV", room="RM-1",
                      position=pt(ft(3), ft(3)), wall_ref="W-1",
                      drain_position=pt(ft(99), ft(99)))

    class _Library:
        fixture_types = ()

    class _Plan:
        library = _Library()

        def by_tag(self, tag):
            return fixture if tag == fixture.tag else None

    class _Model:
        plan = _Plan()

    point = _expected_drain_point(_Model(), fixture.tag)
    assert point == (ft(99).meters, ft(99).meters)


@pytest.mark.slow
def test_sleeve_alignment_fails_at_one_inch_offset(kitchen_sleeve_model):
    catlin_model = kitchen_sleeve_model
    model = copy.copy(catlin_model)
    model.sleeves = [
        dataclasses.replace(s, center=(s.center[0] + 0.0254, s.center[1]),
                            offset_m=0.0254)
        if s.tag == "SP-TEST-KITCH" else s
        for s in catlin_model.sleeves
    ]
    report = run_from_model(model, [], tier=Tier.CODE, only="mep.sleeve_alignment")
    fails = [f for f in report.findings
             if f.check_id == "mep.sleeve_alignment" and "SP-TEST-KITCH" in f.element_tags
             and f.result.value == "fail"]
    assert fails, [f.message for f in report.findings if f.check_id == "mep.sleeve_alignment"]


def test_sleeve_rejected_when_inside_floor_opening():
    from typehaus.model.mep import SleevePenetration
    from typehaus.quantities import ft, inch, pt
    from typehaus.resolve.mep import resolve_mep
    from typehaus.resolve.model import ResolvedModel, ResolvedSolid

    class _FakeOpening:
        outline = (pt(ft(0), ft(0)), pt(ft(2), ft(0)), pt(ft(2), ft(2)), pt(ft(0), ft(2)))

    class _FakeSlab:
        tag = "SL-TEST"
        openings = ("FO-TEST",)

    sleeve = SleevePenetration(uid="X", tag="SP-BAD", host_ref="SL-TEST",
                               position=pt(ft(1), ft(1)), pipe_diameter=inch(3),
                               sleeve_diameter=inch(4))

    class _FakePlan:
        storeys: list = []

        def storey_elements(self, tag):
            return [sleeve]

        def by_tag(self, tag):
            return {"SL-TEST": _FakeSlab(), "FO-TEST": _FakeOpening()}.get(tag)

    class _FakeStorey:
        tag = "main"

    _FakePlan.storeys = [_FakeStorey()]
    model = ResolvedModel(plan=_FakePlan())
    model.solids.append(ResolvedSolid(
        uid="S1", tag="SL-TEST", storey="main", category="slab",
        outline=[(0.0, 0.0), (3.0, 0.0), (3.0, 3.0), (0.0, 3.0)], z0_m=-0.2, z1_m=0.0,
    ))
    findings = resolve_mep(model)
    assert any(f.check_id == "integrity.sleeve_in_opening" for f in findings)


@pytest.mark.catlin
def test_drain_slope_pass_for_catlin_main_run(catlin_model):
    report = run_from_model(catlin_model, [], tier=Tier.CODE, only="mep.drain_slope")
    matched = [f for f in report.findings if f.check_id == "mep.drain_slope"]
    assert matched and all(f.result.value == "pass" for f in matched)


def test_drain_slope_unknown_without_inverts():
    from typehaus.model.enums import PipeSystem
    from typehaus.model.mep import PipeRun
    from typehaus.quantities import ft, inch, pt
    from typehaus.resolve.mep import resolve_mep
    from typehaus.resolve.model import ResolvedModel

    run = PipeRun(uid="X", tag="PR-TEST", system=PipeSystem.DRAIN,
                 path=(pt(ft(0), ft(0)), pt(ft(10), ft(0))), diameter=inch(3))

    class _FakePlan:
        storeys: list = []

        def storey_elements(self, tag):
            return [run]

        def by_tag(self, tag):
            return None

    class _FakeStorey:
        tag = "basement"
        elevation = ft(-9)

    _FakePlan.storeys = [_FakeStorey()]
    model = ResolvedModel(plan=_FakePlan())
    resolve_mep(model)
    assert model.pipe_runs[0].z_start_m is None
    assert model.pipe_runs[0].z_end_m is None


def _vent_termination_context(authored_termination, exit_y=1.0):
    """A one-roof, one-vent context for the termination check.

    Gable, ridge along y, eave 3 m, ridge 5 m over a 10x10 footprint: the riser at x=2 m
    sits 40% of the way up the rake, so the roof plane there is 3.8 m and the derived
    termination 12" above it.
    """
    from typehaus.checks.registry import CheckContext, Preferences
    from typehaus.jurisdictions import JurisdictionProfile
    from typehaus.model.enums import PipeSystem
    from typehaus.model.mep import VentRun
    from typehaus.quantities import inch, m, pt
    from typehaus.resolve.model import ResolvedModel, ResolvedRoof

    vent = VentRun(uid="V1", tag="VR-TEST", systems=(PipeSystem.VENT,), diameter=inch(3),
                   chase_position=pt(m(2), m(2)), start_elevation=m(0), exit_elevation=m(3),
                   exit_offset=pt(m(0), m(exit_y)),
                   roof_termination_elevation=authored_termination)

    class _FakePlan:
        storeys: list = []

        def storey_elements(self, tag):
            return [vent]

        def by_tag(self, tag):
            return vent if tag == vent.tag else None

    class _FakeStorey:
        tag = "attic"

    _FakePlan.storeys = [_FakeStorey()]
    plan = _FakePlan()
    model = ResolvedModel(plan=plan)
    model.roofs.append(ResolvedRoof(
        uid="R1", tag="RF-TEST", storey="attic", form="gable",
        footprint=[(0.0, 0.0), (10.0, 0.0), (10.0, 10.0), (0.0, 10.0)],
        eave_z_m=3.0, ridge_z_m=5.0, ridge_direction="y", assembly="A",
        surface_area_m2=100.0,
    ))
    return CheckContext(plan=plan, model=model, preferences=Preferences(),
                        profile=JurisdictionProfile(name="t", edition="t", effective_date="t",
                                                     irc_base="t", coverage_statement="t"))


def test_vent_termination_height_flags_an_authored_elevation_above_the_roof():
    from typehaus.checks.mep.plumbing import vent_termination_height
    from typehaus.quantities import m

    findings = vent_termination_height(_vent_termination_context(m(5.5)))
    assert [f.result.value for f in findings] == ["fail"]
    assert "1.4" in findings[0].message or "too high" in findings[0].message
    # Advisory findings never block the permit gate (see findings.defect).
    assert findings[0].severity.value == "warn"


def test_vent_termination_height_passes_an_authored_elevation_that_matches():
    from typehaus.checks.mep.plumbing import vent_termination_height
    from typehaus.quantities import inch, m

    matching = m(3.8 + inch(12).meters)
    findings = vent_termination_height(_vent_termination_context(matching))
    assert [f.result.value for f in findings] == ["pass"]


def test_vent_termination_height_passes_when_the_elevation_is_left_derived():
    from typehaus.checks.mep.plumbing import vent_termination_height

    findings = vent_termination_height(_vent_termination_context(None))
    assert [f.result.value for f in findings] == ["pass"]


def test_vent_termination_height_reads_the_roof_a_riser_stands_beside():
    """6" outside the rake no roof is derivable; the authored top is graded over its edge."""
    from typehaus.checks.mep.plumbing import vent_termination_height
    from typehaus.quantities import inch, m

    def graded(top_in, outside_in=6):
        [found] = vent_termination_height(_vent_termination_context(
            m(3.8 + inch(top_in).meters), exit_y=8 + inch(outside_in).meters))
        return found.result.value

    assert [graded(33), graded(6), graded(33, outside_in=20)] == ["pass", "fail", "unknown"]


@pytest.mark.catlin
def test_catlin_vent_termination_height_passes(catlin_model):
    report = run_from_model(catlin_model, [], tier=Tier.ADVISORY,
                            only="mep.vent_termination_height")
    matched = [f for f in report.findings if f.check_id == "mep.vent_termination_height"]
    assert matched and all(f.result.value == "pass" for f in matched)


@pytest.mark.catlin
def test_catlin_sleeve_alignment_is_clean(catlin_model):
    """The whole check, not just the offsets: ``mep.sleeve_alignment`` also fails a drain
    fixture standing over a structural slab with nothing serving it, which is how the
    basement utility sink surfaced."""
    report = run_from_model(catlin_model, [], tier=Tier.CODE, only="mep.sleeve_alignment")
    matched = [f for f in report.findings if f.check_id == "mep.sleeve_alignment"]
    assert matched
    assert all(f.result.value == "pass" for f in matched), \
        [f.message for f in matched if f.result.value != "pass"]


def test_basement_slab_fixtures_drain_through_their_own_slab_stub_ups(catlin_model):
    """A fixture on a slab-on-grade has no wall drain stack — its trap arm runs under the
    slab — so the penetration is authored where the trap actually drops, not projected onto
    a wall centerline the way a wall-drained lavatory is.

    Four slab fixtures in the basement — RM-B-BATH's three and the sauna's floor drain —
    and each of them owns a stub.
    """
    slab_fixtures = ("FX-B-BATH-WC", "FX-B-BATH-LAV", "FX-B-BATH-SH", "FX-B-SAUNA-FD")
    for tag in slab_fixtures:
        sleeve = next(s for s in catlin_model.sleeves if s.serves_fixture == tag)
        fixture = catlin_model.plan.by_tag(tag)
        assert sleeve.host_slab == "SL-B-FLOOR", tag
        # The convention only needs an authored `drain_position` where the trap is not under
        # the fixture: a closet flange, a shower pan's outlet and a floor drain's body all are.
        # The WC's stub is its closet bend, 3" short of the flange; the lav's drop is in
        # W-B-SA-N under its sanitary tee, off the fixture.
        expected = ((131.6 * 0.0254, 96.75 * 0.0254) if tag == "FX-B-BATH-LAV"
                    else (160.5 * 0.0254, 112 * 0.0254) if tag == "FX-B-BATH-WC"
                    else (fixture.drain_position or fixture.position).xy_m)
        assert sleeve.expected_center == pytest.approx(expected), tag
        assert sleeve.offset_m == pytest.approx(0.0, abs=1e-9), tag


@pytest.mark.catlin
def test_catlin_wet_wall_depth_uses_documented_house_exceptions(catlin_model):
    """The plan documents two accepted wet-wall-depth exceptions in its preferences.

    Without the house preferences, the 5 1/2" planning allowance reports both the WC's vent
    target and lavatory wall. Neither is a permit requirement; the WC's carrier/waste is in
    W-M-HS1, while the lavatory branch drops through the deck. The house explicitly keeps
    W-M-BAE as a dry 2x4 partition and suppresses these two reviewed findings.
    """
    report = run_from_model(catlin_model, [], house_dir=CATLIN, tier=Tier.ADVISORY,
                            only="advisory.wet_wall_depth")
    matched = [f for f in report.findings if f.check_id == "advisory.wet_wall_depth"]
    assert not matched, [f.message for f in matched]


def test_bath1_fixtures_sit_inside_the_room_and_clear_of_each_other(catlin_model):
    """RM-M-BATH1 is packed wall-to-wall, so both footprints have to be inside the room's
    clear face and disjoint from each other."""
    from shapely.geometry import Polygon

    # Fixtures only: a wall device's body is let into the wall (Phase 8 grades those). The
    # clear face IS the finish face, so 0.1 mm absorbs the float noise of a flush back.
    room = Polygon(next(r for r in catlin_model.rooms
                        if r.tag == "RM-M-BATH1").clear_face).buffer(1e-4)
    footprints = {obj.tag: Polygon(obj.footprint) for obj in catlin_model.canvas_objects
                  if obj.room == "RM-M-BATH1" and obj.kind == "Fixture"}
    assert {"FX-M-BATH1-WC", "FX-M-BATH1-LAV"} <= set(footprints)
    for tag, footprint in footprints.items():
        assert room.covers(footprint), f"{tag} escapes RM-M-BATH1"
    overlap = footprints["FX-M-BATH1-WC"].intersection(footprints["FX-M-BATH1-LAV"])
    assert overlap.area <= 1e-9, f"{overlap.area * 10.7639:.2f} ft2 of fixture overlap"


def test_laundry_goods_fit_the_alcove_and_clear_each_other(catlin_model):
    """The tower stands in the 36" opening; the tub beside it is reached through it."""
    from shapely.geometry import Polygon

    room = Polygon(next(r for r in catlin_model.rooms if r.tag == "RM-M-LAUNDRY").clear_face)
    objects = {obj.tag: obj for obj in catlin_model.canvas_objects
               if obj.room == "RM-M-LAUNDRY"}
    assert {"FX-M-LAUNDRY", "FX-M-LAUNDRY-SINK", "FURN-M-LAUNDRY-RACK"} <= set(objects)
    for tag, obj in objects.items():
        mount = obj.mount
        if mount is not None and mount.recessed_into_host_surface and mount.kind.value == "wall":
            continue  # ED-M-LAUNDRY-RC1/DR1 are boxes let *into* the partition — their body
            # belongs behind the finish plane, which is the whole point of the recessed flag,
            # and the machine sits flat against the wall because of it.
        # By area, not `covers`: every one of these backs sits *on* the south finish face by
        # design, so boundary-touching is the intended result and float noise at 1e-15 would
        # make a containment predicate report it as an escape.
        assert Polygon(obj.footprint).difference(room).area <= 1e-9, \
            f"{tag} escapes RM-M-LAUNDRY"
    overlap = Polygon(objects["FX-M-LAUNDRY"].footprint).intersection(
        Polygon(objects["FX-M-LAUNDRY-SINK"].footprint))
    assert overlap.area <= 1e-9, f"{overlap.area * 10.7639:.2f} ft2 of laundry overlap"
    rack_overlap = Polygon(objects["FURN-M-LAUNDRY-RACK"].footprint).intersection(
        Polygon(objects["FX-M-LAUNDRY-SINK"].footprint))
    assert rack_overlap.area > 1e-9, "the wall rack still shelves over the utility tub"
    opening = next(o for o in catlin_model.openings if o.tag == "D-M-LAUN")
    host = next(w for w in catlin_model.walls if w.tag == opening.host_wall)
    opening_left = host.axis[0][0] + opening.center_along_m - opening.width_m / 2
    opening_right = opening_left + opening.width_m
    # The tower is used from the hall, so it stands wholly in the opening; the tub is west of
    # it, behind the strike wall, since the door moved east (2026-11-07).
    tower_xs = [x for x, _ in objects["FX-M-LAUNDRY"].footprint]
    assert opening_left <= min(tower_xs) and max(tower_xs) <= opening_right
    sink_front = max(y for _, y in objects["FX-M-LAUNDRY-SINK"].footprint)
    doorway_inside_face = max(y for _, y in room.exterior.coords)
    assert (doorway_inside_face - sink_front) / 0.0254 >= 24
    # The tub is reached through the opening's west end and along the strip in front of the
    # tower: 10 3/4" with LG's 4" behind the machine (owner accepts, 2026-12-26; 12" before).
    tub_xs = [x for x, _ in objects["FX-M-LAUNDRY-SINK"].footprint]
    assert (min(tower_xs) - max(opening_left, min(tub_xs))) / 0.0254 >= 8
    tower_front = max(y for _, y in objects["FX-M-LAUNDRY"].footprint)
    assert (doorway_inside_face - tower_front) / 0.0254 >= 10.74
    tower_back = min(y for _, y in objects["FX-M-LAUNDRY"].footprint)
    assert (tower_back - min(y for _, y in room.exterior.coords)) / 0.0254 >= 4 - 1e-6
    # The rack is the one pair that *does* overlap in plan, and must, since it hangs over the
    # tub. It is a shelf rather than a collision only because it starts above the tub's box.
    tub_height = next(t.height.meters for t in catlin_model.plan.library.fixture_types
                      if t.tag == "FX-LAUNDRY-SINK-24")
    assert objects["FURN-M-LAUNDRY-RACK"].z_m >= objects["FX-M-LAUNDRY-SINK"].z_m + tub_height


def test_washer_has_its_own_vented_standpipe_and_branch(catlin_model):
    """The washer can pump out while the tub's plug is closed."""
    runs = {r.tag: r for r in catlin_model.pipe_runs}
    washer = next(a for a in catlin_model.plan.all_elements()
                  if getattr(a, "tag", None) == "FX-M-LAUNDRY")
    tower = next(o for o in catlin_model.canvas_objects if o.tag == washer.tag)
    tower_west = min(x for x, _ in tower.footprint)
    for tag in ("PR-M-WASH-CW", "PR-M-WASH-HW"):
        run = runs[tag]
        ex, ey = run.path[-1]
        assert "FX-M-LAUNDRY" in run.serves
        # Reached without moving the tower (2026-12-26), on its 5' hoses.
        tower_back = min(y for _, y in tower.footprint)
        assert ex < tower_west and ey < tower_back, tag
        # Plan reach to the middle of the machine's back; the rest of the 5' is for the drop.
        assert math.hypot(ex - washer.position.xy_m[0], ey - tower_back) <= 24 * 0.0254, tag
        # Keep the supply branches east of the tub's terminals in W-M-CLN.
        assert min(x for x, _ in run.path) >= 109 * 0.0254, tag

    standpipe = runs["PR-M-WASH-STANDPIPE"]
    washer_drain = runs["PR-B-WASH-DRAIN"]
    tub_drain = runs["PR-B-LSINK-DRAIN"]
    vent = runs["PR-M-WASH-VENT"]
    assert washer_drain.serves == (washer.tag,)
    assert vent.serves == (washer.tag,)
    assert tub_drain.serves == ("FX-M-LAUNDRY-SINK",)
    parents = drain_tie_ins(catlin_model.pipe_runs)
    assert parents[washer_drain.tag] == parents[tub_drain.tag] == "PR-B-MAIN-DRAIN"

    assert standpipe.diameter_m == washer_drain.diameter_m == pytest.approx(2 * M_PER_IN)
    # Trap, arm and cleanout stand clear of the tower too, hub radius (1.45") included.
    cleanout = next(c for c in catlin_model.drain_cleanouts if c.tag == "CO-M-WASH")
    for x, _y in (*standpipe.path, *washer_drain.path, cleanout.cap_position):
        assert x + 1.45 * M_PER_IN < tower_west
    # The trap arm is authored at its centreline, one inch above the weir.
    weir_z = washer_drain.z_m[0] - washer_drain.diameter_m / 2
    assert (weir_z - tower.z_m) / M_PER_IN == pytest.approx(15, abs=0.01)
    assert (standpipe.z_m[0] - weir_z) / M_PER_IN == pytest.approx(21)
    drain_row = next(row for row in rough_in_rows(catlin_model)
                     if row[0] == washer.tag and row[4] == "DRAIN")
    assert drain_row[3:] == ("receptor rim", "DRAIN", "3'-0\"", "fin. floor", standpipe.tag)
    vent_data = wet_vent_data(catlin_model)
    arm_length, *_ = developed_arm(washer_drain.tag, vent_data.drains, vent_data.radii,
                                   vent_data.vent_ends[washer.tag])
    assert arm_length is not None
    assert 4 <= arm_length / M_PER_IN <= 60


@pytest.mark.catlin
def test_catlin_door_swings_are_clear_of_fixtures(catlin_plan, catlin_resolve_findings):
    """A RESOLVE-time finding (``resolve/placeables.py``), not a registered check: this
    once ran the registry with ``[]`` for resolve findings and so could never fail.

    One stop is accepted (owner, 2026-12-23): D-B-SUNKEN's secondary leaf on the gym head, at
    84 degrees or better."""

    findings = catlin_resolve_findings
    matched = [f for f in findings if f.check_id == "integrity.door_swing_conflict"]
    assert [f.element_tags for f in matched] == [("D-B-SUNKEN", "EQ-B-HP2-GYM")], [
        f.message for f in matched]
    assert int(matched[0].message.split()[-2]) >= 84, matched[0].message


# Every fixture in the house vents, and this test exists to keep it that way. A fixture
# that drains is vented (Service.VENT alongside Service.DRAIN in `needs`), so a fixture
# type that omits it silently passes an unvented design.
@pytest.mark.catlin
def test_catlin_fixtures_all_reach_a_vent_chase(catlin_model):
    report = run_from_model(catlin_model, [], tier=Tier.ADVISORY, only="mep.vent_reachability")
    matched = [f for f in report.findings if f.check_id == "mep.vent_reachability"]
    assert matched
    unvented = [(f.message) for f in matched if f.result.value != "pass"]
    assert not unvented, unvented
    # The one whose wet wall stops at its own ceiling must say so, not silently pass.
    #
    # FX-M-BATH1-WC needs the chase; FX-S-BATH1-WC backs onto exterior W-S-W1 (continues
    # up) and FX-M-BATH2-WC backs onto W-M-HS1, which W-S-SN1 stacks directly over, so it
    # vents in-wall through two storeys and needs no chase.
    offset_vented = [f for f in matched if "chase" in f.message]
    chase_tags = {tag for f in offset_vented for tag in f.element_tags}
    assert "FX-M-BATH1-WC" in chase_tags
    assert "FX-M-BATH2-WC" not in chase_tags, (
        "FX-M-BATH2-WC vents in-wall since it backs W-M-HS1; it should not need a chase"
    )


def test_authored_vent_branches_carry_their_fixtures_into_the_ir(catlin_model):
    """``PipeRun.serves`` is what links a vent branch to the fixture it vents; dropping it
    in the resolver would make every offset vent invisible to the check."""
    runs = {run.tag: run for run in catlin_model.pipe_runs if run.system == "vent"}
    assert "FX-M-BATH1-WC" in runs["PR-M-WC-VENT"].serves
    # FX-M-BATH2-WC is deliberately not here — it backs W-M-HS1 and vents in-wall. See
    # test_catlin_fixtures_all_reach_a_vent_chase.
    assert "FX-M-BATH2-WC" not in runs["PR-M-WC-VENT"].serves
    # The hall-bath branch vents the whole group, not just the water closet: the plumbing
    # pass added the lavatories and the tub-shower whose trap arms tie into the same leg.
    assert runs["PR-S-BATH1-VENT"].serves == (
        "FX-S-BATH1-WC", "FX-S-BATH1-LAV", "FX-S-BATH1-SH",
        "FX-S-VANITY-LAV1", "FX-S-VANITY-LAV2")


def _vent_path_model(run_path, wall_axis, chase_xy, systems=None):
    """One fixture, one wet wall, one riser chase, one authored vent run."""
    from typehaus.model.enums import PipeSystem
    from typehaus.model.mep import VentRun
    from typehaus.quantities import inch, m, pt
    from typehaus.resolve.model import ResolvedModel, ResolvedPipeRun, ResolvedWall

    vent = VentRun(uid="V1", tag="VR-TEST",
                   systems=systems if systems is not None else (PipeSystem.VENT,),
                   diameter=inch(3), chase_position=pt(m(chase_xy[0]), m(chase_xy[1])),
                   start_elevation=m(0), exit_elevation=m(3), exit_offset=pt(m(0), m(1)))

    class _FakePlan:
        def all_elements(self):
            return [vent]

    model = ResolvedModel(plan=_FakePlan())
    model.pipe_runs.append(ResolvedPipeRun(
        uid="P1", tag="PR-TEST", storey="main", system="vent", path=list(run_path),
        diameter_m=inch(2).meters, z_start_m=None, z_end_m=None, length_m=1.0,
        serves=("FX-TEST-WC",),
    ))
    wall = ResolvedWall(uid="W1", tag="W-TEST", storey="main", assembly="A", axis=wall_axis,
                        layers=(), z0_m=0.0, z1_m=2.7)
    return model, wall


def test_vent_path_accepts_a_run_from_the_wet_wall_to_the_chase():
    from typehaus.checks.mep.vent_path import evaluate_vent_path

    model, wall = _vent_path_model(
        run_path=[(0.0, 0.0), (0.0, 4.0), (2.0, 4.0)],
        wall_axis=((0.0, -1.0), (0.0, 1.0)), chase_xy=(2.0, 4.0),
    )
    path = evaluate_vent_path(model, "FX-TEST-WC", wall)
    assert path.is_connected and path.chase_tag == "VR-TEST"


def test_vent_path_rejects_a_run_that_never_reaches_a_chase():
    from typehaus.checks.mep.vent_path import evaluate_vent_path

    model, wall = _vent_path_model(
        run_path=[(0.0, 0.0), (0.0, 4.0)],
        wall_axis=((0.0, -1.0), (0.0, 1.0)), chase_xy=(9.0, 9.0),
    )
    path = evaluate_vent_path(model, "FX-TEST-WC", wall)
    assert not path.is_connected and path.chase_tag is None


def test_vent_path_rejects_a_run_that_never_touches_the_wet_wall():
    from typehaus.checks.mep.vent_path import evaluate_vent_path

    model, wall = _vent_path_model(
        run_path=[(5.0, 0.0), (5.0, 4.0), (2.0, 4.0)],
        wall_axis=((0.0, -1.0), (0.0, 1.0)), chase_xy=(2.0, 4.0),
    )
    path = evaluate_vent_path(model, "FX-TEST-WC", wall)
    assert not path.is_connected and not path.touches_wet_wall


def test_vent_path_rejects_a_radon_only_riser():
    """A passive soil-gas stack is not a plumbing vent; tying a trap arm into one would
    push sewer gas at the radon fan, so only a riser carrying VENT counts."""
    from typehaus.checks.mep.vent_path import evaluate_vent_path
    from typehaus.model.enums import PipeSystem

    model, wall = _vent_path_model(
        run_path=[(0.0, 0.0), (0.0, 4.0), (2.0, 4.0)],
        wall_axis=((0.0, -1.0), (0.0, 1.0)), chase_xy=(2.0, 4.0),
        systems=(PipeSystem.RADON,),
    )
    assert evaluate_vent_path(model, "FX-TEST-WC", wall).chase_tag is None


def test_vent_reachability_fails_a_water_closet_with_no_vent_path(catlin_model):
    """Deleting the authored branch has to bring the failure back — the check must not be
    passing these fixtures on the wet wall alone."""
    import copy

    model = copy.copy(catlin_model)
    model.pipe_runs = [run for run in catlin_model.pipe_runs if run.tag != "PR-M-WC-VENT"]
    report = run_from_model(model, [], tier=Tier.ADVISORY, only="mep.vent_reachability")
    failed = {tag for f in report.findings if f.check_id == "mep.vent_reachability"
              and f.result.value == "fail" for tag in f.element_tags}
    # FX-M-BATH1-WC alone: FX-M-BATH2-WC backs W-M-HS1 and vents in-wall, so deleting this
    # branch cannot fail it — the wet wall really does carry it, which is the one case this
    # test is NOT trying to catch.
    assert "FX-M-BATH1-WC" in failed


def test_missing_sleeve_over_slab_fails():
    from typehaus.checks.mep.plumbing import _missing_sleeve_findings
    from typehaus.checks.registry import CheckContext, Preferences
    from typehaus.jurisdictions import JurisdictionProfile
    from typehaus.model.enums import Service
    from typehaus.model.types import FixtureType
    from typehaus.quantities import ft, pt
    from typehaus.resolve.model import ResolvedModel, ResolvedSolid

    class _FakeFixture:
        element_kind = "Fixture"
        tag = "FX-TEST-WC"
        type_ref = "FX-TOILET"
        position = pt(ft(1), ft(1))

    class _Library:
        fixture_types = (FixtureType(tag="FX-TOILET", name="WC", footprint=(ft(2), ft(2)),
                                      height=ft(2), needs=frozenset({Service.DRAIN})),)

    class _FakePlan:
        library = _Library()
        storeys: list = []

        def storey_elements(self, tag):
            return [_FakeFixture()]

    class _FakeStorey:
        tag = "main"

    _FakePlan.storeys = [_FakeStorey()]
    model = ResolvedModel(plan=_FakePlan())
    model.solids.append(ResolvedSolid(
        uid="S1", tag="SL-TEST", storey="main", category="slab",
        outline=[(0.0, 0.0), (3.0, 0.0), (3.0, 3.0), (0.0, 3.0)], z0_m=-0.2, z1_m=0.0,
    ))
    ctx = CheckContext(plan=_FakePlan(), model=model, preferences=Preferences(),
                       profile=JurisdictionProfile(name="t", edition="t", effective_date="t",
                                                    irc_base="t", coverage_statement="t"))
    findings = _missing_sleeve_findings(ctx)
    assert findings and findings[0].result.value == "fail"


# --- VentRun.chase_offset: the in-attic jog ---------------------------------
def _jog_model(**vent_kwargs):
    """One vent in a one-roof model, resolved through the accessories pass.

    Gable over a 10x10 footprint, eave 3 m / ridge 5 m, ridge along y — the same
    shape ``_vent_termination_context`` uses, so the derived termination is real
    geometry rather than an authored elevation.
    """
    from typehaus.model.enums import PipeSystem
    from typehaus.model.mep import VentRun
    from typehaus.quantities import inch, m, pt
    from typehaus.resolve.accessories import _resolve_vent
    from typehaus.resolve.model import ResolvedModel, ResolvedRoof

    kwargs = dict(chase_position=pt(m(2), m(2)), start_elevation=m(0),
                  exit_elevation=m(3), exit_offset=pt(m(0), m(1)))
    kwargs.update(vent_kwargs)
    vent = VentRun(uid="V1", tag="VR-TEST", systems=(PipeSystem.VENT,),
                   diameter=inch(3), **kwargs)

    class _FakePlan:
        storeys: list = []

        def by_tag(self, tag):
            return vent if tag == vent.tag else None

    model = ResolvedModel(plan=_FakePlan())
    model.roofs.append(ResolvedRoof(
        uid="R1", tag="RF-TEST", storey="attic", form="gable",
        footprint=[(0.0, 0.0), (10.0, 0.0), (10.0, 10.0), (0.0, 10.0)],
        eave_z_m=3.0, ridge_z_m=5.0, ridge_direction="y", assembly="A",
        surface_area_m2=100.0,
    ))
    assert _resolve_vent(model, vent, "attic") == []
    return {s.tag: s for s in model.solids}


def test_a_vent_without_a_jog_resolves_the_original_four_point_route():
    """``chase_offset=None`` — every riser authored before the field existed."""
    solids = _jog_model()
    assert not [tag for tag in solids if "JOG" in tag or "CHASE2" in tag]
    chase = solids["VR-TEST-vent-CHASE"]
    assert chase.z0_m == pytest.approx(0.0) and chase.z1_m == pytest.approx(3.0)


def test_an_elevation_without_an_offset_is_not_half_a_jog():
    """Both halves of the pair, or none: one alone must not move the riser."""
    from typehaus.quantities import m

    assert set(_jog_model(chase_offset_elevation=m(2))) == set(_jog_model())


def test_a_jog_steps_the_riser_over_inside_before_it_exits_the_wall():
    from typehaus.quantities import m, pt

    solids = _jog_model(chase_offset=pt(m(3), m(0)), chase_offset_elevation=m(2))
    # The chase now stops at the jog, and a second riser carries on above it.
    assert solids["VR-TEST-vent-CHASE"].z1_m == pytest.approx(2.0)
    assert solids["VR-TEST-vent-CHASE2"].z0_m == pytest.approx(2.0)
    assert solids["VR-TEST-vent-CHASE2"].z1_m == pytest.approx(3.0)
    assert "VR-TEST-vent-JOG1" in solids
    # ...at the jogged station, x = 2 + 3, not the chase's own x = 2.
    xs = [x for x, _ in solids["VR-TEST-vent-CHASE2"].outline]
    assert sum(xs) / len(xs) == pytest.approx(5.0, abs=1e-6)


def test_the_wall_exit_leaves_from_the_jogged_station_not_the_chase():
    """The exit offset is measured from wherever the riser actually stands."""
    from typehaus.model.enums import PipeSystem
    from typehaus.model.mep import VentRun
    from typehaus.quantities import inch, m, pt
    from typehaus.resolve.vent_termination import exterior_riser_point

    vent = VentRun(uid="V1", tag="VR-TEST", systems=(PipeSystem.VENT,), diameter=inch(3),
                   chase_position=pt(m(2), m(2)), start_elevation=m(0), exit_elevation=m(3),
                   exit_offset=pt(m(0), m(1)),
                   chase_offset=pt(m(3), m(0)), chase_offset_elevation=m(2))
    assert exterior_riser_point(vent) == pytest.approx((5.0, 3.0))


def test_trap_arms_are_walked_in_3d_to_a_vent_that_meets_the_drain(catlin_model):
    """C6-E7: `mep.trap_arm_length` walks the drain from the trap to the first vent tee
    (or a wet vent that grades legal under 908). The basement WC was the reviewer's case; since
    2026-11-25 it has its own tee 2 1/4" past its arm's join, 26" from the flange, against
    72" (houses/catlin/notes/wet_vent_basis.md)."""
    report = run_from_model(catlin_model, [], tier=Tier.CODE, only="mep.trap_arm_length")
    by = {f.element_tags[0]: f for f in report.findings}
    assert by["FX-A-STUBATH-WC"].result.value == "pass"  # its riser, plan/mep_vent_tees.py
    assert by["FX-B-BATH-WC"].result.value == "pass"
    assert 'develops 26"' in by["FX-B-BATH-WC"].message
    # Its vent tee since 2026-11-05: the arm crosses joist 13's web to W-M-BA2E2.
    assert by["FX-M-BATH2-TUB"].result.value == "pass"

def _wet_layout(child_in: float):
    """Lav arm -> main; a tub drain C (vent tee at its top) and a WC arm join the main."""
    from typehaus.checks.mep.trap_arm import developed_arm

    drains = {"ARM": [(0, 1.5, 0), (1, 1.5, 0)], "P": [(1, 2, 0), (1, 0, 0), (4, 0, 0)],
              "C": [(2, 1, 0), (2, 0, 0)], "WCARM": [(3, 1, 0), (3, 0, 0)]}
    radii = {"ARM": 0.019, "P": 0.0381, "C": child_in * 0.0254 / 2, "WCARM": 0.0381}
    fx = {"FX-LAV": ("ARM", 1.0, FixtureClass.LAVATORY, "S1"),
          "FX-TUB": ("C", 2.0, FixtureClass.BATHTUB, "S1"),
          "FX-WC": ("WCARM", 3.0, FixtureClass.WATER_CLOSET, "S1")}
    return lambda ends: developed_arm("ARM", drains, radii, ends, (fx, "FX-LAV"))


def test_a_legal_wet_vent_ends_the_arm_and_an_undersized_one_is_walked_past():
    # 6 DFU into the wet vent: 908.2.2 wants 3" for its whole length. Ø3 passes.
    arm, what, _, notes = _wet_layout(3.0)([(2, 1, 0)])
    assert arm == pytest.approx(3.5) and "C, wet-vented (908.2" in what and not notes
    # Ø1.5 fails: the walk skips it, says why, and ends at the next true tee.
    arm, what, _, notes = _wet_layout(1.5)([(2, 1, 0), (3.5, 0, 0)])
    assert arm == pytest.approx(5.0) and what == "a vent tee"
    assert len(notes) == 1 and notes[0].startswith("C rejected as a wet vent")
    assert "3\" it needs for 6 DFU" in notes[0]
    # Minnesota's Plumbing Board reads the size over the whole length; elsewhere it is open.
    from typehaus.checks.mep.trap_arm import _without_the_reading
    (said,), open_reading = _without_the_reading(notes)
    assert open_reading and "PB0225" in notes[0] and "PB0225" not in said
    # Nothing else to end on: no arm at all.
    assert _wet_layout(1.5)([(2, 1, 0)])[0] is None
