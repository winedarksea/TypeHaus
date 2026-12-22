"""Truss-roof gable ends, raised-heel closure, and derived eave/rake trim (→ B2).

One synthetic 20'x14' truss-roofed building exercises the whole roof edge:
* the deck plane is lifted by the raised heel *before* ``ToRoof`` walls rake to it;
* the end truss stations are gable-end drop trusses with outlookers and a barge rafter;
* every exterior wall's weather skin carries up to the roof underside;
* ``Roof.eave_trim`` derives two fascia layers and a soffit on all four edges.
"""

from __future__ import annotations

import itertools
import math
import uuid

import pytest
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

from typehaus.model import (
    Assembly, Building, EaveGutter, EaveSoffit, EaveTrim, Fascia, FasciaBoard, FramingSpec,
    Layer, LayerFunction, Library, Material, Node, PlanModel, Project, Roof, RoofForm, Site,
    Storey, ToRoof, TrimKind, Wall, degF, ft, inch, pt,
)
from typehaus.quantities import Pitch
from typehaus.resolve import resolve
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.framing.tables import DEFAULT_SPACING
from typehaus.resolve.geometry import rect_between
from typehaus.emit.gltf.emitter import is_roof_framing_member
from typehaus.resolve.roof_geometry import roof_height_at, roof_slope_factor

HEEL = inch(9.25)
CHORD = "2x4"
PLATE_TOP_FT = 9.0
# The bearing walls run along x, so the ridge runs along x at mid-y and the gable ends are
# the x=0 / x=20' walls.
RIDGE_DIRECTION = "x"
OVERHANG = inch(16)

_EAVE_TRIM = EaveTrim(
    fascia=(FasciaBoard(material="spf", thickness=inch(1.5), depth=inch(5.5)),
            FasciaBoard(material="pvc-cellular", thickness=inch(1), depth=inch(6))),
    soffit_material="pvc-cellular", soffit_thickness=inch(0.5), soffit_vented=True,
)


def _plan(*, gable_top=None, eave_trim=_EAVE_TRIM, extra_elements=(),
          roof_layers=(), overhang=OVERHANG, pitch=Pitch(4, 12),
          drop_walls=(), east_ft=20.0, gable_ends=None) -> PlanModel:
    """A 20'x14' box with a raised-heel truss roof.

    The east gable is split at the ridge into two ``ToRoof`` segments; the west gable stays
    a flat 9' wall, so one plan covers both the raked-wall path and the closure path.

    ``drop_walls`` takes a gable wall away so the end station over it has nothing under it;
    ``east_ft`` runs the two bearing walls past the 24" module so the layout forces an
    off-module last station; ``gable_ends`` is the ``Roof`` override. The three together are
    what the gable-end derivation is tested on.
    """
    wall_assembly = Assembly(tag="EXT", layers=(
        Layer(name="stud", material_ref="wood", thickness=inch(5.5),
              function=LayerFunction.STRUCTURE, framing=FramingSpec(member="2x6")),
        Layer(name="sheathing", material_ref="wood", thickness=inch(1.5),
              function=LayerFunction.SHEATHING),
        Layer(name="cladding", material_ref="wood", thickness=inch(0.5),
              function=LayerFunction.CLADDING),
    ))
    roof_assembly = Assembly(tag="TRUSS_ROOF", layers=(
        Layer(name="truss", material_ref="wood", thickness=inch(11.875),
              function=LayerFunction.STRUCTURE,
              framing=FramingSpec(member=CHORD, roof_frame="truss", heel_height=HEEL,
                                  chord_member=CHORD, web_member=CHORD)),
        *roof_layers,
    ))
    project = Project(
        name="Gable", project_uuid=uuid.UUID("00000000-0000-4000-8000-0000000000b2"),
        site=Site(lat=44.9, lon=-93.2, elevation=ft(830), design_temp_heating=degF(-15),
                  design_temp_cooling=degF(90)), building=Building(name="Gable"),
    )
    storey = Storey(uid="STMAIN0001", tag="main", elevation=ft(0),
                    default_ceiling_height=ft(PLATE_TOP_FT))
    nodes = (
        Node(uid="N000000001", tag="N-SW", position=pt(ft(0), ft(0))),
        Node(uid="N000000002", tag="N-SE", position=pt(ft(east_ft), ft(0))),
        Node(uid="N000000003", tag="N-NE", position=pt(ft(east_ft), ft(14))),
        Node(uid="N000000004", tag="N-NW", position=pt(ft(0), ft(14))),
        Node(uid="N000000005", tag="N-E-RIDGE", position=pt(ft(east_ft), ft(7))),
    )
    top = ToRoof(roof_ref="RF") if gable_top is None else gable_top
    walls = (
        Wall(uid="W000000001", tag="W-S", start_node="N-SW", end_node="N-SE",
             assembly="EXT", top=ft(PLATE_TOP_FT)),
        Wall(uid="W000000002", tag="W-E1", start_node="N-SE", end_node="N-E-RIDGE",
             assembly="EXT", top=top),
        Wall(uid="W000000003", tag="W-E2", start_node="N-E-RIDGE", end_node="N-NE",
             assembly="EXT", top=top),
        Wall(uid="W000000004", tag="W-N", start_node="N-NE", end_node="N-NW",
             assembly="EXT", top=ft(PLATE_TOP_FT)),
        Wall(uid="W000000005", tag="W-W", start_node="N-NW", end_node="N-SW",
             assembly="EXT", top=ft(PLATE_TOP_FT)),
    )
    walls = tuple(wall for wall in walls if wall.tag not in drop_walls)
    roof = Roof(uid="RF00000001", tag="RF", form=RoofForm.GABLE, pitch=pitch,
                bearing_refs=("W-S", "W-N"), assembly="TRUSS_ROOF", overhang=overhang,
                ridge_direction=RIDGE_DIRECTION, eave_trim=eave_trim,
                gable_ends=gable_ends)
    library = Library(
        materials=(Material(tag="wood", name="Wood", r_per_inch=1.2),),
        assemblies=(wall_assembly, roof_assembly),
    )
    return PlanModel(project=project, library=library, storeys=(storey,)).with_elements(
        "main", [*nodes, *walls, roof, *extra_elements])


@pytest.fixture(scope="module")
def resolved():
    model, _findings = resolve(_plan())
    return model


def _roof(model):
    return model.roofs[0]


def _members(model, category):
    return [member for member in _roof(model).members if member.category == category]


# --- 1. pipeline ordering: the heel lift happens before ToRoof walls rake ------------------

def test_truss_roof_plane_is_lifted_by_the_raised_heel(resolved):
    """The deck stands plate top + heel at the OUTSIDE face of the bearing's plate, and the
    truss's bottom chord ends on that face (SBCA; decision #108)."""
    roof = _roof(resolved)
    bearing = next(wall for wall in resolved.walls if wall.tag == "W-S")
    stud = next(layer for layer in bearing.layers if layer.function == "structure")
    outside_y = min(y for _x, y in stud.polygon)  # W-S is the south (low) bearing
    deck = roof_height_at(roof, (bearing.axis[0][0], outside_y))
    assert deck == pytest.approx(bearing.z1_m + HEEL.meters, abs=1e-9)
    truss = next(m for m in roof.members if m.category == "roof_truss" and not m.truss.gable)
    assert min(truss.p0[1], truss.p1[1]) == pytest.approx(outside_y)


def test_an_unauthored_heel_is_the_standard_heel():
    """Top-chord PLUMB depth (3.5 / cos theta at 4:12 = 3.689") plus the 1/4" butt cut."""
    from typehaus.resolve.framing.truss_heel import standard_truss_heel_m

    spec = FramingSpec(member=CHORD, roof_frame="truss", chord_member=CHORD)
    assert standard_truss_heel_m(spec, Pitch(4, 12)) / 0.0254 == pytest.approx(
        3.5 * math.sqrt(10) / 3 + 0.25)


def test_to_roof_wall_reaches_the_lifted_plane_not_the_pre_lift_one(resolved):
    """Regression: the lift used to run two stages *after* the walls raked to the plane,
    so a gable wall stopped a heel-plus-chord below the roof it was supposed to meet."""
    roof = _roof(resolved)
    for tag in ("W-E1", "W-E2"):
        wall = next(w for w in resolved.walls if w.tag == tag)
        assert wall.top_z0_m == pytest.approx(roof_height_at(roof, wall.axis[0]))
        assert wall.top_z1_m == pytest.approx(roof_height_at(roof, wall.axis[1]))
    # The segment ending at the ridge node reaches the ridge itself.
    at_ridge = next(w for w in resolved.walls if w.tag == "W-E1")
    assert at_ridge.top_z1_m == pytest.approx(roof.ridge_z_m)
    # ... and that is strictly above the unlifted plate-top-derived plane.
    plate_top = next(w for w in resolved.walls if w.tag == "W-S").z1_m
    assert roof.eave_z_m > plate_top + 1e-6


# --- 2. gable-end truss + rake framing -----------------------------------------------------

# ** A GABLE END IS A WALL LINE. ** The four tests below are the whole of that rule. Before
# 2026-09-11 the first and last stations were gable ends unconditionally, so a roof with no
# wall under an end — catlin's north-entry canopy, spanning 24' between two headers over an
# open passage — ordered a frame that SBCA defines as having "continuous vertical support
# provided by the end wall or beam" under its bottom chord. That frame does not span.

def _trusses(model):
    return [m for m in _roof(model).members if m.category == "roof_truss"]


def test_an_end_with_no_wall_under_it_takes_a_field_truss() -> None:
    """Drop the west gable wall and the west end stops being a gable end.

    Nothing else about the roof moves: the bearing walls, the span and the station count are
    the fixture's own. Only the member at x=0 changes, from a frame that cannot span to the
    fink that actually carries that end.
    """
    model, _ = resolve(_plan(drop_walls=("W-W",)))
    trusses = _trusses(model)
    west, east = trusses[0], trusses[-1]
    assert not west.truss.gable and "gable" not in west.profile
    assert east.truss.gable, "the east gable wall is still there and still buys the frame"


def test_the_override_can_take_a_gable_end_away() -> None:
    """``gable_ends=()`` says neither end is mine, even where a plate runs under both.

    This is the case geometry cannot reach. The plate under catlin's canopy at its north end
    is real, and it belongs to the garage; an author has to be able to say so.
    """
    model, _ = resolve(_plan(gable_ends=()))
    assert not any(m.truss.gable for m in _trusses(model))


def test_the_override_can_never_add_a_gable_end() -> None:
    """Naming an end that has no wall under it does not conjure a frame over thin air.

    The field only ever NARROWS the derived answer. If it could widen it, it would be a way
    to order a member the plant cannot build, which is the bug this whole rule replaces.
    """
    model, _ = resolve(_plan(drop_walls=("W-W",), gable_ends=("west", "east")))
    trusses = _trusses(model)
    assert not trusses[0].truss.gable
    assert trusses[-1].truss.gable


def test_an_off_module_end_station_that_is_not_a_gable_line_carries_no_truss() -> None:
    """A bearing that runs on past its truss field does not earn a truss on the tip.

    The layout forces a last station onto the end of the bearing so a gable wall never ends
    up with the field stopping short of it. Run the bearings to 21' with no wall at that end
    and that forced station is just the end of a cantilevered tail — catlin's canopy headers
    carry 8" past their north columns so the deck reaches the garage wall. The deck bridges
    the last bay, which is never longer than an ordinary one because the station count is a
    round.
    """
    on_module, _ = resolve(_plan(drop_walls=("W-E1", "W-E2")))
    past_module, _ = resolve(_plan(drop_walls=("W-E1", "W-E2"), east_ft=21.0))
    spacing = DEFAULT_SPACING.meters
    assert len(_trusses(on_module)) == 16, "20' of bearing is exactly fifteen 16-in bays"
    assert len(_trusses(past_module)) == 16, "the extra foot buys no seventeenth truss"
    stations = [m.p0[0] for m in _trusses(past_module)]
    gaps = [b - a for a, b in itertools.pairwise(stations)]
    assert max(gaps) == pytest.approx(spacing, abs=1e-9), "every bay stays on the module"



def test_gable_ends_are_dropped_gable_trusses(resolved):
    """Every station is one fabricated truss; the two ends are the gable version of it.

    The chords, webs and verticals are all inside the member now, so the tell of a gable end
    is not "webs replaced by studs" — nothing here frames a stud at all. It is that the end
    truss is dropped below the field trusses by the outlooker depth, and that it is a
    different assembly: plated with verticals, and priced on its own row.
    """
    members = _roof(resolved).members
    trusses = [m for m in members if m.category == "roof_truss"]
    ends = ("truss-000", f"truss-{len(trusses) - 1:03d}")
    interior = [m for m in trusses if m.child_key not in ends]
    assert interior
    # A gable end is not stick-infilled beside its own truss: it arrives plated.
    assert not [m for m in members if m.category == "stud"]
    drop = cross_section("2x4").depth_m  # the outlooker the gable truss drops for
    for end in ends:
        end_truss = next(m for m in trusses if m.child_key == end)
        assert end_truss.truss is not None and end_truss.truss.gable
        assert "gable roof truss" in end_truss.profile
        assert end_truss.z1_m == pytest.approx(interior[0].z1_m - drop, abs=1e-9)
    for m in interior:
        assert m.truss is not None and not m.truss.gable
        assert "gable" not in m.profile


def test_a_truss_carries_the_heel_and_the_eave_tails_its_envelope_cannot_state(resolved):
    """The member runs bearing to bearing, so the heel and the overhang ride ``TrussShape``.

    Without them a drawing of the truss springs its top chords off the bottom chord and
    stops them at the bearing, which leaves the eaves with no lumber under them.
    """
    roof = _roof(resolved)
    foot_lo = min(p[1] for p in roof.footprint)
    foot_hi = max(p[1] for p in roof.footprint)
    for truss in (m for m in roof.members if m.category == "roof_truss"):
        assert truss.truss is not None
        assert truss.truss.heel_m == pytest.approx(HEEL.meters)
        # The ends ARE the bearings — the uplift take-off ties them to the wall they land on.
        span_lo, span_hi = sorted((truss.p0[1], truss.p1[1]))
        assert span_lo > foot_lo + 1e-9 and span_hi < foot_hi - 1e-9
        assert truss.truss.tail_lo_m == pytest.approx(span_lo - foot_lo)
        assert truss.truss.tail_hi_m == pytest.approx(foot_hi - span_hi)


def test_rake_overhang_carries_outlookers_and_a_barge_rafter(resolved):
    roof = _roof(resolved)
    outlookers = _members(resolved, "outlooker")
    barges = _members(resolved, "barge_rafter")
    assert outlookers, "a 16in rake overhang must be framed"
    assert len(barges) == 4  # two roof halves at each of the two gable ends
    minx = min(point[0] for point in roof.footprint)
    maxx = max(point[0] for point in roof.footprint)
    reach = {round(min(m.p0[0], m.p1[0]), 6) for m in outlookers} | \
            {round(max(m.p0[0], m.p1[0]), 6) for m in outlookers}
    assert round(minx, 6) in reach and round(maxx, 6) in reach
    for barge in barges:
        assert barge.z1_end_m == pytest.approx(roof.ridge_z_m)


# --- 3. wall → roof closure (raised heel + gable end) --------------------------------------

def _closures(model, wall_tag):
    return [s.member for s in model.wall_skin_extensions if s.wall_tag == wall_tag]


def test_eave_wall_skin_carries_up_through_the_raised_heel(resolved):
    """The TODO's daylight band: the wall stopped at the plate, the roof started a heel up."""
    roof = _roof(resolved)
    # Measured plumb: the chord's depth x the slope factor (decision #109).
    chord_depth = cross_section(CHORD).depth_m * roof_slope_factor(roof)
    wall = next(w for w in resolved.walls if w.tag == "W-S")
    closures = _closures(resolved, "W-S")
    assert {m.category for m in closures} == {"sheathing", "cladding"}
    # The band runs plate top → top-chord underside over the wall's own axis.
    underside = roof_height_at(roof, wall.axis[0]) - chord_depth
    for member in closures:
        assert member.z0_m == pytest.approx(wall.z1_m)
        assert member.z1_m == pytest.approx(underside, abs=1e-6)
        # Shorter than the heel, which is top of chord at the plate's outside face (#108):
        # the band stops a chord lower, at the underside over the wall axis.
        assert 0.0 < member.z1_m - member.z0_m < HEEL.meters


def test_gable_wall_closure_splits_at_the_ridge_and_reaches_the_peak(resolved):
    roof = _roof(resolved)
    # Measured plumb: the chord's depth x the slope factor (decision #109).
    chord_depth = cross_section(CHORD).depth_m * roof_slope_factor(roof)
    closures = _closures(resolved, "W-W")
    # Two segments (one per roof plane) x two skin layers.
    assert {m.child_key.split("-closure-")[1].split("-")[0] for m in closures} == {"0", "1"}
    peak = max(max(m.z1_m, m.z1_end_m or m.z1_m) for m in closures)
    assert peak == pytest.approx(roof.ridge_z_m - chord_depth, abs=1e-6)


def test_a_wall_already_raked_to_the_roof_gets_no_closure(resolved):
    assert _closures(resolved, "W-E1") == []
    assert _closures(resolved, "W-E2") == []


# --- 4. derived eave / rake fascia + soffit ------------------------------------------------

def test_two_fascia_layers_and_a_soffit_on_every_roof_edge(resolved):
    fascia = _members(resolved, "fascia")
    soffit = _members(resolved, "soffit")
    # Two level eaves + two rakes split at the ridge = six runs, and a return per rake corner.
    assert len(fascia) == 6 * 2
    returns = [m for m in soffit if m.connection == "eave-trim:soffit-return"]
    assert len(soffit) == 6 + 4 and len(returns) == 4
    assert {m.connection for m in fascia} == {"eave-trim:spf", "eave-trim:pvc-cellular"}
    # Only the eave panels are attic intake (R806.2); the rakes sit outboard of the gable.
    assert {m.child_key.split("-")[0]: m.connection for m in soffit
            if m not in returns} == {"eave": "eave-trim:vented-soffit",
                                     "rake": "eave-trim:rake-soffit"}
    # The rake owns the corner: it starts at the eave fascia, level with the eave panel.
    eave = next(m for m in soffit if m.child_key == "eave-lo-soffit")
    rake = next(m for m in soffit if m.child_key == "rake-lo-0-soffit")
    assert abs(rake.p0[1] - eave.p0[1]) < cross_section(eave.profile).width_m / 2.0
    assert rake.z0_m == pytest.approx(eave.z0_m, abs=inch(1).meters)


def test_fascia_tops_sit_on_the_roof_plane_and_the_rake_slopes(resolved):
    """Fascia tops are the plane at the *roof edge*, so a heel lift carries them with it."""
    roof = _roof(resolved)
    nailers = [m for m in _members(resolved, "fascia") if m.connection.endswith("spf")]
    level = [m for m in nailers if m.z1_m == pytest.approx(m.z1_end_m)]
    rakes = [m for m in nailers if m.z1_m != pytest.approx(m.z1_end_m)]
    assert len(level) == 2 and len(rakes) == 4
    for member in level:
        assert member.z1_m == pytest.approx(roof.eave_z_m, abs=1e-9)
    assert max(max(m.z1_m, m.z1_end_m) for m in rakes) == pytest.approx(roof.ridge_z_m)
    # The rake nailer starts one board thickness up-slope of the eave, not on it: that is the
    # mitred corner, where the rake dies into the eave nailer's inner face.
    span = max(p[1] for p in roof.footprint) - min(p[1] for p in roof.footprint)
    pitch = (roof.ridge_z_m - roof.eave_z_m) / (span / 2.0)
    foot = min(min(m.z1_m, m.z1_end_m) for m in rakes)
    assert foot == pytest.approx(roof.eave_z_m + inch(1.5).meters * pitch, abs=1e-9)


def test_soffit_spans_the_overhang_from_the_wall_face_to_the_fascia(resolved):
    soffit = _members(resolved, "soffit")[0]
    wall = next(w for w in resolved.walls if w.tag == "W-S")
    # Overhang, less the wall's projection past its (center-aligned) axis, less the
    # fascia nailer the soffit dies into.
    expected = OVERHANG.meters - wall.thickness_m / 2.0 - inch(1.5).meters
    assert cross_section(soffit.profile).width_m == pytest.approx(expected, abs=1e-6)


def test_a_roof_without_eave_trim_emits_none(resolved):
    model, _ = resolve(_plan(eave_trim=None))
    assert not [m for m in model.roofs[0].members if m.category in ("fascia", "soffit")]


# --- 5. the EaveSoffit element -------------------------------------------------------------

def test_authored_eave_soffit_and_fascia_resolve_to_trim_solids():
    """``EaveSoffit`` is a first-class edge run, distinct from the interior ceiling Soffit."""
    runs = (
        Fascia(uid="TR00000001", tag="TR-FASCIA", kind=TrimKind.FASCIA,
               path=(pt(ft(0), ft(0)), pt(ft(20), ft(0))), top_elevation=ft(10),
               depth=inch(6), thickness=inch(1), material="pvc-cellular"),
        EaveSoffit(uid="TR00000002", tag="TR-SOFFIT", path=(pt(ft(0), ft(-1)),
                                                            pt(ft(20), ft(-1))),
                   top_elevation=ft(9.5), depth=inch(0.5), thickness=inch(16),
                   material="pvc-cellular", vented=True),
    )
    model, _ = resolve(_plan(extra_elements=runs))
    by_tag = {solid.tag: solid for solid in model.solids}
    # "eave_soffit", not "soffit": the dropped box resolve/soffits.py mints keeps that
    # name, and the two are different trades (siding vs drywall).
    assert by_tag["TR-SOFFIT-1"].category == "eave_soffit"
    assert by_tag["TR-FASCIA-1"].category == "fascia"
    assert by_tag["TR-SOFFIT-1"].z1_m == pytest.approx(ft(9.5).meters)


# --- 6. the above-deck stack edge, and the framing/skin split ------------------------------

# A roof whose assembly carries real layers above the structure — foam thick enough that its
# exposed edge is a band you can see from the ground, like the catlin house's 8" over-deck
# stack. The base fixture's roof is structure-only, so nothing above the deck to wrap.
_STACK_LAYERS = (
    Layer(name="deck", material_ref="wood", thickness=inch(0.75),
          function=LayerFunction.SHEATHING),
    Layer(name="foam", material_ref="polyiso", thickness=inch(6),
          function=LayerFunction.INSULATION),
    Layer(name="roofing", material_ref="standing-seam", thickness=inch(0.5),
          function=LayerFunction.CLADDING),
)


@pytest.fixture(scope="module")
def stacked():
    model, _findings = resolve(_plan(roof_layers=_STACK_LAYERS))
    return model


def _edge_cladding(model):
    return [m for m in _roof(model).members if m.child_key.endswith("-edge-cladding")]


def test_no_edge_cladding_without_layers_above_the_deck(resolved):
    """The base fixture's roof is bare structure — a band there would be inventing material."""
    assert _edge_cladding(resolved) == []


def test_edge_cladding_wraps_every_roof_edge_in_the_roofing_material(stacked):
    band = _edge_cladding(stacked)
    # Two level eaves + two rakes split at the ridge = six runs, same as the fascia.
    assert len(band) == 6
    assert {m.category for m in band} == {"cladding"}
    assert {m.material for m in band} == {"standing-seam"}


def test_edge_cladding_bridges_the_wall_cladding_top_to_the_roofing(stacked):
    """It closes exactly what the reference leaves to the drip edge and gutter flashing.

    Its bottom is the wall cladding's mating face (the roof foam underside) and its top is
    the roofing underside, so the wall's run of metal and the roof's are continuous. Both are
    perpendicular offsets, so the vertical band is slope-corrected or it lands short.
    """
    roof = _roof(stacked)
    deck, foam, roofing = _STACK_LAYERS
    span = max(p[1] for p in roof.footprint) - min(p[1] for p in roof.footprint)
    slope = (roof.ridge_z_m - roof.eave_z_m) / (span / 2.0)
    factor = math.hypot(1.0, slope)
    assert factor > 1.0  # the correction is real, not a no-op
    # Wall cladding dies under the foam; the band picks up there and runs to the roofing.
    base = deck.thickness.meters * factor
    expected = foam.thickness.meters * factor
    for member in _edge_cladding(stacked):
        assert member.z1_m - member.z0_m == pytest.approx(expected, abs=1e-9)
        assert member.z1_end_m - member.z0_end_m == pytest.approx(expected, abs=1e-9)
    # Every band starts a deck above the roof plane, and the rakes climb to the ridge with it.
    eaves = [m for m in _edge_cladding(stacked) if m.z0_m == pytest.approx(m.z0_end_m)]
    assert len(eaves) == 2
    assert {round(m.z0_m, 9) for m in eaves} == {round(roof.eave_z_m + base, 9)}
    peak = max(max(m.z0_m, m.z0_end_m) for m in _edge_cladding(stacked))
    assert peak == pytest.approx(roof.ridge_z_m + base, abs=1e-9)


def test_a_deck_and_metal_roof_needs_no_edge_band(resolved):
    """Nothing between the deck and the metal means the wall cladding already reaches it."""
    thin = (Layer(name="deck", material_ref="wood", thickness=inch(0.75),
                  function=LayerFunction.SHEATHING),
            Layer(name="roofing", material_ref="standing-seam", thickness=inch(0.5),
                  function=LayerFunction.CLADDING))
    model, _ = resolve(_plan(roof_layers=thin))
    assert _edge_cladding(model) == []


def test_closure_bands_carry_their_source_layer_material(resolved):
    """Without it both emitters paint a standing-seam band the category-grey of plywood."""
    closures = _closures(resolved, "W-S")
    assert closures
    assert {m.material for m in closures} == {"wood"}


def test_derived_trim_carries_its_board_material(resolved):
    assert {m.material for m in _members(resolved, "fascia")} == {"spf", "pvc-cellular"}
    assert {m.material for m in _members(resolved, "soffit")} == {"pvc-cellular"}


def test_roof_members_split_into_framing_sticks_and_envelope_skin(stacked):
    """Trusses belong under the framing toggle; the skin belongs with the shell it finishes."""
    roof = _roof(stacked)
    framing = {m.category for m in roof.members if is_roof_framing_member(m)}
    skin = {m.category for m in roof.members if not is_roof_framing_member(m)}
    assert {"roof_truss", "fascia"} <= framing
    # The cladding is the roof's own edge band; the walls' skin is on the walls.
    assert skin == {"cladding", "soffit", "ridge_cap"}
    assert not framing & skin


# --- 7. the golden detail's per-layer mating (flush eave) ----------------------------------

# The reference eave (tests/fixtures/catlin_reference/scripts/roof_wall_eave_detail_ifc.py)
# is a *flush* eave closed by a box gutter, not an overhang closed by a soffit: the roof
# layers stop at the wall stack's faces and the wall layers run up into the roof stack. This
# fixture is that condition — the same layered roof, zero overhang.
@pytest.fixture(scope="module")
def flush():
    model, _findings = resolve(_plan(roof_layers=_STACK_LAYERS, overhang=inch(0)))
    return model


def _closure(model, wall_tag, layer_name):
    return next(s.member for s in model.wall_skin_extensions
                if (s.wall_tag, s.layer_name, s.segment) == (wall_tag, layer_name, 0))


def test_flush_eave_runs_each_wall_layer_to_its_own_face_in_the_roof_stack(flush):
    """Not one band to one underside: sheathing to the deck, foam and cladding under the
    roof foam, furring up to the roof furring so the vent channel stays continuous."""
    roof = _roof(flush)
    deck, foam, _roofing = _STACK_LAYERS
    span = max(p[1] for p in roof.footprint) - min(p[1] for p in roof.footprint)
    factor = math.hypot(1.0, (roof.ridge_z_m - roof.eave_z_m) / (span / 2.0))
    for name, perpendicular in (("sheathing", 0.0),
                                ("cladding", deck.thickness.meters)):
        member = _closure(flush, "W-S", name)
        plane = roof_height_at(roof, member.p0)
        assert member.z1_m == pytest.approx(plane + perpendicular * factor, abs=1e-9)
    # Each layer mates a little lower than the one inboard of it, because the roof slopes
    # down as it runs out over the stack.
    assert _closure(flush, "W-S", "cladding").z1_m > _closure(flush, "W-S", "sheathing").z1_m


def test_an_overhung_eave_still_stops_at_the_structure_underside(stacked):
    """With an overhang the soffit closes the gap, so the skin must not climb into the stack —
    the two eave types are genuinely different details."""
    roof = _roof(stacked)
    # Measured plumb: the chord's depth x the slope factor (decision #109).
    chord_depth = cross_section(CHORD).depth_m * roof_slope_factor(roof)
    for name in ("sheathing", "cladding"):
        member = _closure(stacked, "W-S", name)
        underside = roof_height_at(roof, (member.p0[0], 0.0)) - chord_depth
        assert member.z1_m == pytest.approx(underside, abs=1e-6)


def test_flush_gable_rake_carries_the_skin_above_the_deck_plane(flush):
    """A ToRoof gable rakes to the deck plane, so its foam, furring and cladding are the
    layers with somewhere left to go — and the sheathing, already there, emits nothing."""
    keys = {m.child_key for m in _closures(flush, "W-E1")}
    # W-E1/W-E2 are the ToRoof gable segments; W-W is a flat 9' wall.
    assert "W-E1-closure-0-sheathing" not in keys
    member = _closure(flush, "W-E1", "cladding")
    wall = next(w for w in flush.walls if w.tag == "W-E1")
    # It springs from the raked wall top (the deck plane) and climbs above it. Not from the
    # top at the *start node*: the band runs the layer polygon's span, which is mitred past
    # the node into the outside corner, so on a rake it springs from the deck plane
    # extrapolated back over that mitre — a touch lower, by (mitre run x slope).
    (ax, ay), (bx, by) = wall.axis
    axis_len = math.hypot(bx - ax, by - ay)
    mitre = min(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / axis_len**2
                for layer in wall.depth_layers() if layer.name == "cladding"
                for x, y in layer.polygon)
    assert mitre < 0.0  # the corner really is outboard of the start node
    raked = wall.top_z0_m + (wall.top_z1_m - wall.top_z0_m) * mitre
    assert member.z0_m == pytest.approx(raked, abs=1e-9)
    assert member.z0_m < wall.top_z0_m
    assert member.z1_m > member.z0_m
    # A wall that already reaches its face produces nothing at all — this one still does,
    # because the deck plane is not where its cladding dies.
    assert _closures(flush, "W-E1")


def test_closure_bands_tile_the_buildings_outside_corners(flush):
    """The mitre square at every outside corner is covered exactly once — no gap, no double.

    Running the wall's raw axis under an already-mitred prism leaves a (skin depth)² column
    of stack height claimed by neither wall — visible as exterior foam's end grain, a gold
    square at each lower gable corner. Reading the span off the polygon instead closes that
    gap but opens the other side of it: a band is a box and the layer under it is a
    trapezoid, so BOTH walls then claim the square and their faces land coplanar, 7/8" wide
    and the height of the band, z-fighting on the garage's corrugated gables.
    ``_laps_the_corner`` laps one over the other instead, which is how the boards go on.

    Checked as plan area, so it survives whichever wall is the one that laps.
    """
    walls = {w.tag: w for w in flush.walls}
    bands = flush.wall_skin_extensions
    assert bands

    def box(member):
        half = cross_section(member.profile).width_m / 2.0
        return LineString([member.p0, member.p1]).buffer(half, cap_style=2, join_style=2)

    by_layer: dict[str, list] = {}
    for skin in bands:
        by_layer.setdefault(skin.layer_name, []).append(skin.member)

    for layer_name, members in by_layer.items():
        boxes = [box(m) for m in members]
        # No double occupancy: two bands may share an edge (a gable splits at the ridge) but
        # never an area.
        for i, first in enumerate(boxes):
            for second in boxes[i + 1:]:
                assert first.intersection(second).area < 1e-12, (layer_name, "overlap")
        covered = unary_union(boxes)
        # And no gap: every layer prism a band was emitted for is covered corner to corner,
        # including the mitre the neighbouring wall laps over.
        for tag, wall in walls.items():
            if not any(m.child_key.startswith(f"{tag}-closure-") for m in members):
                continue
            layer = next((ly for ly in wall.depth_layers() if ly.name == layer_name), None)
            if layer is None:
                continue
            missed = Polygon(layer.polygon).difference(covered).area
            assert missed < 1e-9, (tag, layer_name, missed)


def _plan_polygon(member):
    """A trim member's plan footprint, the way every emitter builds it."""
    half = cross_section(member.profile).width_m / 2.0
    return Polygon(rect_between(member.p0, member.p1, -half, half))


def _overlapping_pairs(members):
    polygons = [(m.child_key, _plan_polygon(m)) for m in members]
    return [(a[0], b[0]) for index, a in enumerate(polygons) for b in polygons[index + 1:]
            if a[1].intersection(b[1]).area > 1e-9]


@pytest.mark.parametrize("band", ["below", "above"])
def test_eave_and_rake_trim_tile_the_rake_corners_instead_of_overlapping(stacked, band):
    """The eave run and the rake run of the same piece used to both claim the corner square.

    A box member cannot carry a 45° end cut, so the corner is lapped rather than truly
    mitred — but the material must be there exactly once, which is what a miter guarantees
    and what doubling did not. Checked per elevation band: the fascia and soffit hang under
    the roof plane, the edge cladding stands on top of it, so the two never share space.
    """
    # A soffit return stands under the rake panel in plan by design: it closes the riser.
    hanging = [m for m in _roof(stacked).members if m.category in ("fascia", "soffit")
               and m.connection != "eave-trim:soffit-return"]
    standing = [m for m in _roof(stacked).members if m.child_key.endswith("-edge-cladding")]
    members = hanging if band == "below" else standing
    assert len(members) >= 6  # at least one piece on each of the six runs
    assert _overlapping_pairs(members) == []


def test_the_eave_run_owns_the_corner_square_so_nothing_is_left_open(stacked):
    """The lap must not open a notch where the doubled material used to be: the eave piece is
    cut back to its own outer face, which is exactly where the rake piece stops."""
    roof = _roof(stacked)
    minx = min(point[0] for point in roof.footprint)
    miny = min(point[1] for point in roof.footprint)
    nailer = inch(1.5).meters  # the innermost fascia board's thickness
    corner = Point(minx + nailer / 2.0, miny + nailer / 2.0)
    covering = [m for m in _members(stacked, "fascia")
                if m.child_key.endswith("-fascia-0") and _plan_polygon(m).covers(corner)]
    assert [m.child_key for m in covering] == ["eave-lo-fascia-0"]


def test_fascia_carries_the_framing_trade_so_a_framing_toggle_shows_it(stacked):
    """A fascia board is trim by category but a nailer on the rafter tails by trade."""
    assert {m.trade for m in _members(stacked, "fascia")} == {"framing"}
    # The panels it trims are not framing, and neither is ordinary lumber (its category
    # already files it there).
    assert {m.trade for m in _members(stacked, "soffit")} == {None}
    assert {m.trade for m in _members(stacked, "roof_truss")} == {None}


# --- 9. the derived gutter -----------------------------------------------------------------

_GUTTER = EaveGutter(material="aluminum", depth=inch(5), thickness=inch(6),
                     top_drop=inch(1.2), edges=("south",), slope="1/16 in/ft")


@pytest.fixture(scope="module")
def guttered():
    trim = _EAVE_TRIM.model_copy(update={"gutter": _GUTTER})
    model, _findings = resolve(_plan(roof_layers=_STACK_LAYERS, eave_trim=trim))
    return model


def test_the_gutter_hangs_on_the_authored_eave_only(guttered):
    """The ridge runs along x, so the eaves are the south and north edges; a rake sheds into
    the eave below it and gets no channel at all."""
    gutters = _members(guttered, "gutter")
    assert [m.child_key for m in gutters] == [
        "eave-lo-gutter-back", "eave-lo-gutter-bottom", "eave-lo-gutter-front"]
    assert {m.material for m in gutters} == {"aluminum"}
    assert {m.connection for m in gutters} == {"eave-trim:gutter:1/16 in/ft"}


def test_the_gutter_rides_the_roof_plane_through_the_raised_heel(guttered):
    """Authored at an absolute elevation it would sit a heel below the eave it drains."""
    roof = _roof(guttered)
    top = roof.eave_z_m - inch(1.2).meters
    by_key = {m.child_key.rsplit("-", 1)[1]: m for m in _members(guttered, "gutter")}
    for side in ("back", "front"):
        assert by_key[side].z1_m == pytest.approx(top, abs=1e-9)
        assert by_key[side].z1_m - by_key[side].z0_m == pytest.approx(inch(5).meters,
                                                                      abs=1e-9)
    # Hung outboard of the fascia stack's outer face (the pvc board laps 1" past the roof
    # edge; the spf nailer sits inboard of it), not overlapping it: the back sheet's centre
    # is half a shell out from that face, the front face's is half a shell in from the
    # channel's outer face.
    face = inch(1).meters
    edge = min(p[1] for p in roof.footprint)
    shell = inch(0.5).meters

    def outward(member):
        return min(abs(point[1] - edge) for point in (member.p0, member.p1))

    assert outward(by_key["back"]) == pytest.approx(face + shell / 2.0, abs=1e-9)
    assert outward(by_key["front"]) == pytest.approx(face + inch(6).meters - shell / 2.0,
                                                     abs=1e-9)


def test_the_gutter_is_an_open_channel_not_a_solid_bar(guttered):
    """Three thin bands — back, bottom, front — leave an open trough rain can land in."""
    by_key = {m.child_key.rsplit("-", 1)[1]: m for m in _members(guttered, "gutter")}
    assert set(by_key) == {"back", "bottom", "front"}
    shell = inch(0.5).meters
    from typehaus.resolve.framing.profiles import cross_section as cs
    # The two walls are shell-thin; the bottom spans the width left between them.
    assert cs(by_key["back"].profile).width_m == pytest.approx(shell, abs=1e-9)
    assert cs(by_key["front"].profile).width_m == pytest.approx(shell, abs=1e-9)
    assert cs(by_key["bottom"].profile).width_m == pytest.approx(
        inch(6).meters - 2 * shell, abs=1e-9)
    # The bottom band closes only the underside; everything above it is open trough.
    assert by_key["bottom"].z0_m == pytest.approx(by_key["back"].z0_m, abs=1e-9)
    assert by_key["bottom"].z1_m == pytest.approx(by_key["back"].z0_m + shell, abs=1e-9)
    assert by_key["back"].z1_m - by_key["bottom"].z1_m > inch(3).meters


def test_no_gutter_without_one_on_the_declaration(stacked):
    assert _members(stacked, "gutter") == []


# --- 10. the vented ridge cap --------------------------------------------------------------

def test_a_vented_attic_gets_a_ridge_cap_on_the_plane_itself(resolved):
    """The base fixture's soffits are vented, so the truss space must exhaust at the ridge.
    A truss roof has no ridge beam — the cap keys off ``ridge_z_m``, the plane's own peak."""
    caps = _members(resolved, "ridge_cap")
    # One piece straddling the peak, not a stack of stepped bands.
    assert [m.child_key for m in caps] == ["ridge-vent-cap"]
    cap = caps[0]
    roof = _roof(resolved)
    # Bare structure above the plane: the cap tops out 2" over the ridge elevation and runs
    # the footprint's whole ridge-axis extent, rake overhangs included.
    assert cap.z1_m == pytest.approx(roof.ridge_z_m + inch(2).meters, abs=1e-9)
    mid_y = (min(p[1] for p in roof.footprint) + max(p[1] for p in roof.footprint)) / 2.0
    assert cap.p0[1] == pytest.approx(mid_y) and cap.p1[1] == pytest.approx(mid_y)
    assert {cap.p0[0], cap.p1[0]} == {min(p[0] for p in roof.footprint),
                                      max(p[0] for p in roof.footprint)}


def test_the_ridge_cap_is_one_raised_piece_centred_on_the_ridge(resolved):
    """12" edge to edge, centred on the ridge, standing proud of the peak and seated where
    the plane has fallen away under its outer edges — a wedge, not a floating bar."""
    roof = _roof(resolved)
    caps = _members(resolved, "ridge_cap")
    cap, = caps
    span = max(p[1] for p in roof.footprint) - min(p[1] for p in roof.footprint)
    slope = (roof.ridge_z_m - roof.eave_z_m) / (span / 2.0)
    assert cross_section(cap.profile).width_m == pytest.approx(inch(12).meters, abs=1e-9)
    assert cap.z1_m == pytest.approx(roof.ridge_z_m + inch(2).meters, abs=1e-9)
    assert cap.z0_m == pytest.approx(roof.ridge_z_m - inch(6).meters * slope, abs=1e-9)
    assert cap.category == "ridge_cap" and cap.connection == "ridge:vented-cap"


@pytest.mark.parametrize("pitch", [Pitch(2, 12), Pitch(4, 12), Pitch(9, 12), Pitch(16, 12)])
def test_the_cap_stays_seated_on_the_plane_at_any_pitch(pitch):
    """However steep the plane, the cap's underside follows it down to the outer edges and
    its top stays above the ridge, so there is no crack under it and no bar floating over."""
    model, _ = resolve(_plan(roof_layers=_STACK_LAYERS, pitch=pitch))
    roof = _roof(model)
    cap, = _members(model, "ridge_cap")
    span = max(p[1] for p in roof.footprint) - min(p[1] for p in roof.footprint)
    slope = (roof.ridge_z_m - roof.eave_z_m) / (span / 2.0)
    seat = roof.ridge_z_m + sum(layer.thickness.meters for layer in _STACK_LAYERS) * math.hypot(
        1.0, slope)
    assert cap.z0_m == pytest.approx(seat - inch(6).meters * slope, abs=1e-9)
    assert cap.z1_m == pytest.approx(seat + inch(2).meters, abs=1e-9)


def test_the_ridge_cap_rides_on_top_of_the_layer_stack(stacked):
    """With deck + foam + roofing over the structure the cap sits on the roofing surface,
    slope-corrected, and reads in the roofing's own material."""
    roof = _roof(stacked)
    caps = _members(stacked, "ridge_cap")
    cap, = caps
    span = max(p[1] for p in roof.footprint) - min(p[1] for p in roof.footprint)
    factor = math.hypot(1.0, (roof.ridge_z_m - roof.eave_z_m) / (span / 2.0))
    stack = sum(layer.thickness.meters for layer in _STACK_LAYERS)
    # The roofing surface at the peak is what the cap stands its 2" over.
    assert cap.z1_m == pytest.approx(
        roof.ridge_z_m + stack * factor + inch(2).meters, abs=1e-9)
    assert {m.material for m in caps} == {"standing-seam"}


def test_an_unvented_but_clad_roof_gets_a_closed_ridge_cap():
    """No vented soffit and no over-deck vent channel means no slot to VENT — and the two
    slopes still meet in an open joint that a covering has to be closed over.

    The cap is the same piece either way; what changes is ``connection``. Deleting
    ROOF's vent mat once silently took 37 LF of ridge cap off a standing-seam roof
    with nothing reporting it — the mistake this pins.
    """
    unvented = EaveTrim(
        fascia=(FasciaBoard(material="spf", thickness=inch(1.5), depth=inch(5.5)),))
    model, _ = resolve(_plan(eave_trim=unvented, roof_layers=_STACK_LAYERS))
    cap, = _members(model, "ridge_cap")
    assert cap.category == "ridge_cap" and cap.connection == "ridge:closed-cap"
    assert cap.material == "standing-seam"


def test_an_unvented_uncovered_roof_gets_no_ridge_cap():
    """The one case that still gets nothing, and it is earned: no slot to vent AND no
    covering to close over. A cap on a bare deck is trim on a roof nobody has finished."""
    unvented = EaveTrim(
        fascia=(FasciaBoard(material="spf", thickness=inch(1.5), depth=inch(5.5)),))
    bare = tuple(layer for layer in _STACK_LAYERS
                 if layer.function is not LayerFunction.CLADDING)
    model, _ = resolve(_plan(eave_trim=unvented, roof_layers=bare))
    assert _members(model, "ridge_cap") == []


def test_an_over_deck_vent_channel_calls_for_a_ridge_cap_without_any_eave_trim():
    """The hot-roof path (the catlin house): the batten gap between the foam and the
    standing seam runs eave to ridge, so the ridge must exhaust it even with no authored
    eave trim at all."""
    vented_layers = (
        Layer(name="deck", material_ref="wood", thickness=inch(0.75),
              function=LayerFunction.SHEATHING),
        Layer(name="foam", material_ref="polyiso", thickness=inch(6),
              function=LayerFunction.INSULATION),
        Layer(name="batten-gap", material_ref="wood", thickness=inch(0.75),
              function=LayerFunction.AIRGAP),
        Layer(name="roofing", material_ref="standing-seam", thickness=inch(0.5),
              function=LayerFunction.CLADDING),
    )
    model, _ = resolve(_plan(eave_trim=None, roof_layers=vented_layers))
    caps = _members(model, "ridge_cap")
    assert [m.child_key for m in caps] == ["ridge-vent-cap"]
    assert {m.material for m in caps} == {"standing-seam"}


# --- 11. soffit and gutter no longer require a fascia stack --------------------------------

def test_soffit_and_gutter_derive_without_any_fascia_boards():
    """An eave trim with an empty fascia stack is soffit/gutter-only: the reference detail
    for a wrapped standing-seam roof keeps the vented soffit but hangs no fascia boards."""
    trim = EaveTrim(fascia=(), soffit_material="pvc-cellular",
                    soffit_thickness=inch(0.5), soffit_vented=True, gutter=_GUTTER)
    model, _ = resolve(_plan(eave_trim=trim))
    assert _members(model, "fascia") == []
    soffits = _members(model, "soffit")
    assert len(soffits) == 6
    roof = _roof(model)
    # With no fascia to hang from, the panel tucks its own thickness under the roof edge.
    level = [m for m in soffits if m.z1_m == pytest.approx(m.z1_end_m)]
    assert len(level) == 2
    for member in level:
        assert member.z1_m == pytest.approx(roof.eave_z_m, abs=1e-9)
    for member in soffits:
        assert member.z1_m - member.z0_m == pytest.approx(inch(0.5).meters, abs=1e-9)
    gutters = _members(model, "gutter")
    assert {m.child_key for m in gutters} == {
        "eave-lo-gutter-back", "eave-lo-gutter-bottom", "eave-lo-gutter-front"}
    # The channel registers against the roof edge itself (fascia outer face = 0).
    edge = min(p[1] for p in roof.footprint)
    back = next(m for m in gutters if m.child_key.endswith("back"))
    assert min(abs(p[1] - edge) for p in (back.p0, back.p1)) == pytest.approx(
        inch(0.25).meters, abs=1e-9)


# --- 12. the fascia rides up over the deck edge --------------------------------------------

def test_outboard_fascia_rides_up_over_the_deck_edge(stacked):
    """The board hung clear of the roof edge climbs to the foam underside so the deck's
    exposed edge (the visible-sheathing defect) is covered; the nailer directly under the
    deck keeps topping out at the plane."""
    roof = _roof(stacked)
    deck = _STACK_LAYERS[0]
    span = max(p[1] for p in roof.footprint) - min(p[1] for p in roof.footprint)
    factor = math.hypot(1.0, (roof.ridge_z_m - roof.eave_z_m) / (span / 2.0))
    rise = deck.thickness.meters * factor
    nailers = [m for m in _members(stacked, "fascia") if m.connection.endswith("spf")]
    faces = [m for m in _members(stacked, "fascia")
             if m.connection.endswith("pvc-cellular")]
    level_nailer = next(m for m in nailers if m.z1_m == pytest.approx(m.z1_end_m))
    level_face = next(m for m in faces if m.z1_m == pytest.approx(m.z1_end_m))
    assert level_nailer.z1_m == pytest.approx(roof.eave_z_m, abs=1e-9)
    assert level_face.z1_m == pytest.approx(roof.eave_z_m + rise, abs=1e-9)
    # The bottom is still set by the authored depth, so the gutter/soffit registration the
    # declaration was sized around does not move.
    assert level_face.z0_m == pytest.approx(roof.eave_z_m - inch(6).meters, abs=1e-9)


# --- 13. the wrapped (continuous standing-seam) edge ---------------------------------------

# Wall cladding and roofing in the same material over a flush edge: the catlin house's
# standing-seam wrap. The wall fixture's cladding is "wood", so the roofing here is too.
_WRAPPED_LAYERS = (
    Layer(name="deck", material_ref="wood", thickness=inch(0.75),
          function=LayerFunction.SHEATHING),
    Layer(name="foam", material_ref="polyiso", thickness=inch(6),
          function=LayerFunction.INSULATION),
    Layer(name="roofing", material_ref="wood", thickness=inch(0.5),
          function=LayerFunction.CLADDING),
)


@pytest.fixture(scope="module")
def wrapped():
    model, _findings = resolve(
        _plan(roof_layers=_WRAPPED_LAYERS, overhang=inch(0), eave_trim=None))
    return model


def test_a_wrapped_edge_swaps_the_band_for_a_corner_trim_piece(wrapped):
    """Same-material skin over a flush edge: no drip-edge band, a corner trim on each run."""
    assert _edge_cladding(wrapped) == []
    trims = [m for m in _roof(wrapped).members if m.category == "corner_trim"]
    # Each of the six runs is a formed section, not one extruded band: cleat, face, hem.
    assert len(trims) == 18
    assert {m.child_key.rsplit("-", 1)[1] for m in trims} == {"cleat", "face", "hem"}
    assert {m.material for m in trims} == {"wood"}
    assert {m.connection for m in trims} == {"roof:corner-trim"}


def test_the_corner_trim_is_formed_metal_not_a_billet(wrapped):
    """Cleat on the roof plane, face turned down at the outboard edge, hem folded back.

    The failure this guards is the one it replaced: a single extruded band as thick in plan
    as the joint is deep, which reads as a bar of solid metal rather than as sheet. What
    makes it read as sheet is the negative — below the cleat, nothing spans the full
    thickness, because the piece is a folded surface with air behind it.
    """
    roof = _roof(wrapped)
    bands = {m.child_key.rsplit("-", 1)[1]: m
             for m in roof.members
             if m.category == "corner_trim" and m.child_key.startswith("eave-hi")}
    assert set(bands) == {"cleat", "face", "hem"}
    # An eave is perpendicular to the ridge, and "hi" is its far end on that axis — so the
    # outward normal is +1 along it. Reading the axis off the roof keeps this independent of
    # which way the fixture happens to run its ridge.
    axis = 1 if roof.ridge_direction == "x" else 0

    def span(member):
        """Outboard ``(lo, hi)`` of a band, in the roof edge's own direction."""
        half = cross_section(member.profile).width_m / 2.0
        centre = member.p0[axis]
        return centre - half, centre + half

    cleat, face, hem = (span(bands[k]) for k in ("cleat", "face", "hem"))
    thickness = cleat[1] - cleat[0]
    # The cleat is the only band that reaches across the joint; it sits at the top.
    assert bands["cleat"].z1_m == max(m.z1_m for m in bands.values())
    assert face[1] - face[0] < thickness / 2.0
    assert hem[1] - hem[0] < thickness / 2.0
    # The face hangs off the cleat's *outboard* end — inboard of it would put the leg
    # against the wall and the roofing edge outside the trim meant to cover it.
    # (Micron tolerance: a band's width round-trips through its %g profile string.)
    assert face[1] == pytest.approx(cleat[1], abs=1e-6)
    # The hem folds back inboard along the bottom, stopping at the face's inner surface.
    assert hem[1] == pytest.approx(face[0], abs=1e-6)
    assert bands["hem"].z0_m == pytest.approx(bands["face"].z0_m, abs=1e-9)
    assert bands["hem"].z1_m < bands["face"].z1_m


def test_the_corner_trim_caps_the_roofing_edge(wrapped):
    """Top flush with the roofing's top surface, leg lapping down over the wall panels.

    Measured on the piece's *envelope* — the cleat carries its top and the face carries its
    bottom, and it is the assembled section that has to land on those two planes.
    """
    roof = _roof(wrapped)
    deck, foam, roofing = _WRAPPED_LAYERS
    span = max(p[1] for p in roof.footprint) - min(p[1] for p in roof.footprint)
    factor = math.hypot(1.0, (roof.ridge_z_m - roof.eave_z_m) / (span / 2.0))
    under = (deck.thickness.meters + foam.thickness.meters) * factor
    top = under + roofing.thickness.meters * factor
    eaves = [m for m in _roof(wrapped).members
             if m.category == "corner_trim" and m.z0_m == pytest.approx(m.z0_end_m)]
    assert len(eaves) == 6, "two level eaves, three bands each"
    for key in ("eave-lo", "eave-hi"):
        bands = [m for m in eaves if m.child_key.startswith(key)]
        assert len(bands) == 3
        assert max(m.z1_m for m in bands) == pytest.approx(roof.eave_z_m + top, abs=1e-9)
        # 4" of leg, not the 2" this piece started with. On a zero-overhang roof this trim is
        # the only thing standing at the rake, so the leg is what a barge board would be —
        # deepened so the edge reads as a band rather than a pinstripe. Pinned to the
        # authored number rather than to _CORNER_TRIM_LEG_M: the depth is a design
        # decision, and a test that reads the constant back cannot notice it changing.
        assert min(m.z0_m for m in bands) == pytest.approx(
            roof.eave_z_m + under - inch(4).meters, abs=1e-9)


def test_a_wrapped_edge_runs_the_wall_cladding_to_the_roofing_underside(wrapped):
    """The wall's metal keeps climbing past the foam underside — there is no band left for
    it to die under, which is what makes the skin read as one continuous surface."""
    roof = _roof(wrapped)
    deck, foam, _roofing = _WRAPPED_LAYERS
    span = max(p[1] for p in roof.footprint) - min(p[1] for p in roof.footprint)
    factor = math.hypot(1.0, (roof.ridge_z_m - roof.eave_z_m) / (span / 2.0))
    member = _closure(wrapped, "W-S", "cladding")
    plane = roof_height_at(roof, member.p0)
    under = (deck.thickness.meters + foam.thickness.meters) * factor
    assert member.z1_m == pytest.approx(plane + under, abs=1e-9)
    # The sheathing still stops at the deck plane — only the cladding wraps.
    sheathing = _closure(wrapped, "W-S", "sheathing")
    assert sheathing.z1_m == pytest.approx(roof_height_at(roof, sheathing.p0), abs=1e-9)


def test_a_mixed_material_flush_edge_keeps_the_band(flush):
    """The flush fixture's wall cladding is wood and its roofing standing-seam: not one
    skin, so the conventional edge-cladding band remains."""
    assert len(_edge_cladding(flush)) == 6
    assert not [m for m in _roof(flush).members if m.category == "corner_trim"]


# --- 13b. a declared formed drip edge (EaveTrim.drip_edge) ---------------------------------

def _drip_section(roof, run, leg):
    """A drip leg's true section as ``(u outboard, z over the plane at the edge)``."""
    from typehaus.resolve.geometry_members import member_solid

    member = next(m for m in roof.members if m.child_key == f"{run.key}-drip-edge-{leg}")
    sweep = member_solid(member)
    nx, ny = run.normal
    dx, dy = run.p1[0] - run.p0[0], run.p1[1] - run.p0[1]
    length_sq = dx * dx + dy * dy

    def plane(x, y):  # the edge's own height at this station (a rake climbs)
        t = ((x - run.p0[0]) * dx + (y - run.p0[1]) * dy) / length_sq
        return run.z0_m + (run.z1_m - run.z0_m) * t

    return [((x - run.p0[0]) * nx + (y - run.p0[1]) * ny, z - plane(x, y))
            for x, y, z in sweep.profile]


def test_a_wrapped_edge_with_a_drip_spec_replaces_the_corner_trim():
    """The formed drip edge takes the corner trim's place, on its face plane, every edge."""
    from typehaus.model import EaveDripEdge
    from typehaus.resolve.roof_edge_geometry import roof_edge_runs

    model, _ = resolve(_plan(roof_layers=_WRAPPED_LAYERS, overhang=inch(0),
                             eave_trim=EaveTrim(drip_edge=EaveDripEdge())))
    roof = _roof(model)
    assert not [m for m in roof.members if m.category == "corner_trim"]
    drip = [m for m in roof.members if m.category == "drip_edge"]
    assert len(drip) == 24 and all(m.section_ring for m in drip)
    for run in roof_edge_runs(roof):
        face = _drip_section(roof, run, "face")
        assert max(u for u, _ in face) == pytest.approx(inch(1.25).meters, abs=1e-9)
        flange = _drip_section(roof, run, "flange")
        us = [u for u, _ in flange]
        assert max(us) - min(us) == pytest.approx(inch(2).meters, abs=1e-9)


def test_an_overhung_edge_with_a_drip_spec_laps_the_fascia_into_the_gutter():
    """Over a fascia the face stops at the gutter rim on the guttered eave, the kick starts
    past the back sheet, and on every other edge the face drops 1-1/2" over the fascia."""
    from typehaus.model import EaveDripEdge
    from typehaus.resolve.roof_edge_geometry import roof_edge_runs

    trim = _EAVE_TRIM.model_copy(update={"gutter": _GUTTER,
                                         "drip_edge": EaveDripEdge(kick=inch(0.75))})
    model, _ = resolve(_plan(roof_layers=_STACK_LAYERS, eave_trim=trim))
    roof = _roof(model)
    fascia_outer = inch(1.0).meters     # 1.5" nailer under the deck edge, then 1" cover
    shell = min(inch(0.5).meters, _GUTTER.depth.meters / 3.0, _GUTTER.thickness.meters / 3.0)
    for run in roof_edge_runs(roof):
        face = _drip_section(roof, run, "face")
        kick = _drip_section(roof, run, "kick")
        nose = _drip_section(roof, run, "nose")
        assert min(u for u, _ in face) == pytest.approx(fascia_outer, abs=1e-9)
        if run.is_eave and run.edge_name == "south":
            assert min(z for _, z in face) == pytest.approx(-_GUTTER.top_drop.meters)
            assert min(u for u, _ in kick) == pytest.approx(fascia_outer + shell, abs=1e-9)
        else:
            floor = min(z for _, z in nose)
            assert min(z for _, z in face) == pytest.approx(floor - inch(1.5).meters)
        assert max(u for u, _ in kick) > max(u for u, _ in face), "the kick throws outboard"


# --- 14. the gable end is one purchased assembly ------------------------------------------

def test_a_gable_end_bills_as_one_assembly_not_a_truss_plus_loose_studs(resolved):
    """A plant ships the gable end with its verticals plated in, at the same span.

    Emitting a drop truss AND a bundle of infill studs billed the same wood twice: once
    inside the truss's own price, once as stick lumber.
    """
    members = _roof(resolved).members
    end = next(m for m in members if m.child_key == "truss-000")
    field = next(m for m in members if m.child_key == "truss-001")
    assert end.profile.split(" ", 1)[0] == field.profile.split(" ", 1)[0]  # the same span
    assert end.profile != field.profile                                    # a different row
    assert not [m for m in members if m.child_key.startswith("truss-000-gable-stud-")]
