"""Per-detail drawing vocabulary dispatched off ``Transition.overlay`` recipe ids.

Companion to ``test_transition_details.py`` (which covers the eave and foundation recipes)
and ``test_catlin_reference_parity.py`` (which covers dimensional parity). This file covers
the dispatch layer itself, the recipes added on top of it (rim band, stepped-wall shelf,
foundation-foam protection), and the invariant that binds them all: **a detail component is
polyline + hatch geometry, never a ``Symbol``** — an unknown ``Symbol`` degrades to a bare
circle in ``DetailCanvas.tsx`` and to a marker glyph in ``pdf_writer.py``.

Assertions are about vocabulary and gating, not pixels: which components appear at which
junction, and — just as important — which junctions correctly draw nothing.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from typehaus.emit.draw.details import build_detail, derive_detail_slices
from typehaus.emit.draw.scene import Hatch, Polyline
from typehaus.model import (
    Assembly,
    Building,
    FoundationWall,
    Layer,
    LayerFunction,
    Library,
    Material,
    Node,
    PlanModel,
    Project,
    Site,
    Storey,
    Transition,
    Wall,
    degF,
    face,
    ft,
    pt,
)
from typehaus.quantities import inch
from typehaus.resolve import resolve
from typehaus.resolve.solid_categories import in_slab_family

FIXTURES = Path(__file__).parent / "fixtures" / "catlin_reference"


def _reference(name: str) -> dict:
    return json.loads((FIXTURES / f"{name}.json").read_text())


def _detail_scene(model, key_prefix: str):
    derived = next((d for d in derive_detail_slices(model)
                    if d.key.startswith(key_prefix)), None)
    assert derived is not None, f"catlin should scaffold a {key_prefix!r} detail"
    scene, _findings = build_detail(model, derived)
    return derived, scene


def _exact_detail_scene(model, key: str):
    """Like ``_detail_scene`` but keyed exactly — a prefix would also match ``key|OTHER``."""
    derived = next((d for d in derive_detail_slices(model) if d.key == key), None)
    assert derived is not None, f"catlin should scaffold the {key!r} detail"
    scene, _findings = build_detail(model, derived)
    return derived, scene


def _component_tags(scene) -> set[str]:
    return {str(node.tag).split(":", 1)[1] for node in scene.nodes
            if str(getattr(node, "tag", "")).startswith("detail-component:")}


def _component_nodes(scene, name: str):
    return [node for node in scene.nodes
            if getattr(node, "tag", None) == f"detail-component:{name}"]


# A minimal two-storey stack that genuinely steps out: 12" of concrete under a 6 1/2"
# framed wall on its sheathing plane, so 5 1/2" of the stem is exposed weather ledge.
# Catlin has no such stack (the garage ICF is aligned flush), and the shelf recipe still
# has to be covered, so this is the model it is covered against.
_STEP_MATERIALS = (
    Material(tag="concrete", name="Concrete", r_per_inch=0.08, permeability_perm_in=3.2),
    Material(tag="spf", name="SPF", r_per_inch=1.25, permeability_perm_in=20.0),
    Material(tag="osb", name="OSB", r_per_inch=1.0, permeability_perm_in=2.0),
    Material(tag="siding", name="Siding", r_per_inch=0.1, permeability_perm_in=50.0),
)
_STEP_STEM = Assembly(tag="STEP_STEM", layers=(
    Layer(name="concrete", material_ref="concrete", thickness=inch(12.0),
          function=LayerFunction.STRUCTURE),
))
_STEP_FRAMED = Assembly(tag="STEP_FRAMED", layers=(
    Layer(name="stud", material_ref="spf", thickness=inch(5.5),
          function=LayerFunction.STRUCTURE),
    Layer(name="sheathing", material_ref="osb", thickness=inch(0.5),
          function=LayerFunction.SHEATHING),
    Layer(name="cladding", material_ref="siding", thickness=inch(0.5),
          function=LayerFunction.CLADDING),
))


@pytest.fixture(scope="module")
def stepped_model():
    """A resolved model whose framed walls step in over a wider foundation."""
    library = Library(materials=_STEP_MATERIALS,
                      assemblies=(_STEP_STEM, _STEP_FRAMED),
                      transitions=(Transition(uid="STEPTR0001", tag="TR-STEP-SHELF",
                                              condition_pattern="stack_width_change:*",
                                              overlay="stack-width-shelf"),))
    project = Project(
        name="STEP", project_uuid="00000000-0000-4000-8000-0000000057e9",
        site=Site(lat=44.9, lon=-93.2, elevation=ft(830), grade=ft(0),
                  design_temp_heating=degF(-15), design_temp_cooling=degF(90)),
        building=Building(name="STEP"))
    storeys = (Storey(uid="ST0000ab01", tag="stem", elevation=ft(-4),
                      default_ceiling_height=ft(4)),
               Storey(uid="ST0000ab02", tag="main", elevation=ft(0),
                      default_ceiling_height=ft(8)))
    plan = PlanModel(project=project, library=library, storeys=storeys)
    corners = ((0, 0), (20, 0), (20, 20), (0, 20))
    names = ("SW", "SE", "NE", "NW")
    ring = (*names, "SW")
    plan = plan.with_elements("stem", (
        *(Node(uid=f"N0000ab1{i}", tag=f"N-F-{t}", position=pt(ft(x), ft(y)))
          for i, (t, (x, y)) in enumerate(zip(names, corners))),
        *(FoundationWall(uid=f"W0000ab1{i}", tag=f"W-F-{i}", start_node=f"N-F-{ring[i]}",
                         end_node=f"N-F-{ring[i + 1]}", assembly="STEP_STEM",
                         top_elevation=ft(0), bottom_elevation=ft(-4))
          for i in range(4)),
    ))
    plan = plan.with_elements("main", (
        *(Node(uid=f"N0000ab2{i}", tag=f"N-M-{t}", position=pt(ft(x), ft(y)))
          for i, (t, (x, y)) in enumerate(zip(names, corners))),
        *(Wall(uid=f"W0000ab2{i}", tag=f"W-M-{i}", start_node=f"N-M-{ring[i]}",
               end_node=f"N-M-{ring[i + 1]}", assembly="STEP_FRAMED",
               alignment=face("sheathing-ext"), top=ft(8))
          for i in range(4)),
    ))
    model, findings = resolve(plan)
    assert not [f for f in findings if f.severity.value == "error"], \
        [f.message for f in findings if f.severity.value == "error"]
    return model


def _authored_scene(model, slice_tag: str):
    from typehaus.emit.draw.details import build_authored_detail_scene

    view = next(s for s in model.plan.elements_of_kind("Slice") if s.tag == slice_tag)
    return build_authored_detail_scene(model, view)


# --- the dispatch layer -------------------------------------------------------

def test_every_authored_overlay_id_is_accounted_for(catlin_model):
    """A recipe id either draws something or records why it does not.

    The point of the registry is that an overlay id is never silently inert. A new id landing
    in the house's transitions with neither a recipe nor a recorded reason is a gap, and this
    is the test that refuses to let it pass unnoticed.
    """
    from typehaus.emit.draw.detail_components import OVERLAY_RECIPES, UNDRAWN_RECIPES

    authored = {t.overlay for t in catlin_model.plan.library.transitions if t.overlay}
    assert authored, "catlin authors overlay recipe ids"
    unaccounted = authored - set(OVERLAY_RECIPES) - set(UNDRAWN_RECIPES)
    assert not unaccounted, (
        f"overlay ids {sorted(unaccounted)} dispatch nothing and record no reason — add a "
        f"recipe to OVERLAY_RECIPES or an explanation to UNDRAWN_RECIPES"
    )


def test_recipes_and_reasons_do_not_overlap():
    """An id that draws must not also claim to be undrawn — the two lists are exclusive."""
    from typehaus.emit.draw.detail_components import OVERLAY_RECIPES, UNDRAWN_RECIPES

    assert not set(OVERLAY_RECIPES) & set(UNDRAWN_RECIPES)
    assert all(reason.strip() for reason in UNDRAWN_RECIPES.values())


def test_suppressed_transitions_scaffold_no_detail_sheets(catlin_model):
    """A ``suppress=True`` binding is coverage without a sheet.

    ``TR-CATLIN-ASSEMBLY-JOG`` binds its condition (so ``integrity.condition_coverage`` stays
    clean) but records that the derived cut cannot show the junction — so nothing derives,
    rather than a sheet that lies by omission. (``TR-CATLIN-VENEER-OPENING`` was suppressed
    until 2026-11-23; its reveals now have lintels and flashing, and draw a sheet.)
    """
    keys = {d.key for d in derive_detail_slices(catlin_model)}
    assert not {k for k in keys if k.startswith("assembly_change:")}
    suppressed = [t for t in catlin_model.plan.library.transitions if t.suppress]
    assert suppressed and all(t.suppress_reason.strip() for t in suppressed)


# --- the polyline/hatch invariant --------------------------------------------

@pytest.mark.slow
def test_no_detail_component_is_ever_a_symbol(catlin_model):
    """Across *every* derived detail: components are polylines and hatches only.

    A ``Symbol`` has no geometry the writers can draw — it renders as a bare circle in the UI
    canvas and as a marker glyph in the PDF — so a component that reaches for one silently
    turns a flashing profile into a dot.
    """
    for derived in derive_detail_slices(catlin_model):
        scene, _findings = build_detail(catlin_model, derived)
        for node in scene.nodes:
            if not str(getattr(node, "tag", "")).startswith("detail-component:"):
                continue
            assert isinstance(node, (Polyline, Hatch)), (
                f"{derived.key}: component {node.tag} is a {type(node).__name__}"
            )


@pytest.mark.parametrize("key_prefix,name", [
    # No eave rows: eave metal (drip edge, gutter, fascia) is real derived geometry the
    # section cuts, and the eave overlays draw no schematic metal of their own.
    # There is no ``insect-screen`` row here, which is a coverage loss worth stating rather
    # than quietly dropping. The screen closes the eave end of an OVER-DECK VENT CHANNEL,
    # and no assembly in this house has one: ROOF has no vent mat, and the garage is
    # vented through its soffits into a truss space, not through a channel over its deck.
    # The vocabulary itself is untouched and still fires for any stack with an AIRGAP or
    # FURRING band above the deck — this parametrization simply has no such stack left to
    # point at. Restore the row the moment one exists again.
    ("wall_foundation:BASEMENT_10", "z-flashing"),
    ("wall_foundation:BASEMENT_10", "l-flashing"),
    ("wall_foundation:BASEMENT_10", "sealant-bead"),
    ("wall_foundation:BASEMENT_10", "sill-gasket"),
    # The rainscreen's base vent/insect strip — the same closure the resolver bills.
    ("wall_foundation:BASEMENT_10", "bug-screen"),
    # The unheated slab-on-grade base: water on the stem's interior face is turned in
    # onto the sloped slab (``garage_wall_detail_side_ifc.png``).
    ("wall_foundation:GARAGE_ICF_6", "interior-drip-flashing"),
])
def test_component_is_drawn_as_a_closed_outline_with_a_fill(catlin_model, key_prefix, name):
    """Each named component draws a closed outline, and a hatch shares its boundary."""
    _derived, scene = _detail_scene(catlin_model, key_prefix)
    outlines = _component_nodes(scene, name)
    assert outlines, f"{key_prefix} should draw {name}"
    for outline in outlines:
        assert isinstance(outline, Polyline) and outline.closed
        assert len(outline.points) >= 4
    boundaries = {tuple(h.boundary) for h in scene.nodes if isinstance(h, Hatch)}
    assert any(tuple(o.points) in boundaries for o in outlines), (
        f"{name} draws an outline with no fill behind it"
    )


# --- rim band -----------------------------------------------------------------

def test_rim_band_air_seal_draws_the_air_control_vocabulary(catlin_model):
    """The floor band interrupts the sheathing, so the drawing has to close it.

    Reference: the basement→framed notes' "prioritize air sealing at sill plate", applied at
    every floor line rather than only the first.
    """
    _derived, scene = _exact_detail_scene(catlin_model, "storey_stack:rim:EXT_2X6")
    assert {"rim-air-barrier", "rim-sealant-bead"} <= _component_tags(scene)


def test_rim_foam_is_drawn_where_the_house_specifies_it_at_its_depth(catlin_model):
    """Only the rule-scoped plant room's band is foamed, 3" deep; an ordinary band is not."""
    plain = _exact_detail_scene(catlin_model, "storey_stack:rim:EXT_2X6")[1]
    assert not _component_nodes(plain, "rim-cavity-foam")
    _derived, scene = _exact_detail_scene(
        catlin_model, "storey_stack:rim:EXT_2X6|PLANT_EXT_2X6_HUMID")
    (foam,) = _component_nodes(scene, "rim-cavity-foam")
    us = [u for u, _z in foam.points]
    assert max(us) - min(us) == pytest.approx(3.0, abs=0.01)


def test_rim_band_seals_at_both_plate_lines(catlin_model):
    """Two beads, not one: the plate below and the plate above are separate joints."""
    _derived, scene = _exact_detail_scene(catlin_model, "storey_stack:rim:EXT_2X6")
    beads = _component_nodes(scene, "rim-sealant-bead")
    elevations = sorted({round(min(z for _u, z in bead.points), 3) for bead in beads})
    assert len(elevations) == 2, f"expected a bead at each plate line, got {elevations}"


def test_interior_partition_rim_gets_no_air_seal(catlin_model):
    """An interior partition has conditioned space on both sides — nothing to seal against."""
    _derived, scene = _exact_detail_scene(catlin_model,
                                          "storey_stack:rim:INT_2X6_BRG_HALF")
    assert not _component_tags(scene) & {
        "rim-air-barrier", "rim-cavity-foam", "rim-sealant-bead"}


# --- stepped-wall shelf -------------------------------------------------------

def test_stepped_wall_leaves_a_flashed_shelf(stepped_model):
    """A framed wall stepping in over a wider concrete stem leaves a weather ledge.

    On a synthetic stack rather than catlin: the garage's ICF is aligned flush with the wood
    wall's sheathing plane precisely so there is no ledge to flash
    (``test_the_garage_stem_no_longer_steps_out`` below). The component is still correct
    and still has to be covered, so it gets a model that actually steps.
    """
    _derived, scene = _detail_scene(stepped_model,
                                    "stack_width_change:STEP_FRAMED|STEP_STEM")
    flashings = _component_nodes(scene, "stack-shelf-flashing")
    assert flashings, "an exposed ledge over a wider wall below has to be flashed"
    for flashing in flashings:
        assert isinstance(flashing, Polyline) and flashing.closed


def test_shelf_flashing_falls_away_from_the_wall(stepped_model):
    """A shelf that does not drain is a water trap — the profile must slope outward."""
    from typehaus.emit.draw.detail_components import STACK_WIDTH_SHELF

    _derived, scene = _detail_scene(stepped_model,
                                    "stack_width_change:STEP_FRAMED|STEP_STEM")
    flashing = _component_nodes(scene, "stack-shelf-flashing")[0]
    z_span = max(z for _u, z in flashing.points) - min(z for _u, z in flashing.points)
    assert z_span > STACK_WIDTH_SHELF.slope_fall_in


def test_the_garage_stem_no_longer_steps_out(catlin_model):
    """The ICF is flush with the zip-R, so the condition derives but draws no shelf.

    The stack still changes width — 11" of ICF under a 7 7/8" wall — so the condition is
    real and stays bound. What changed is *which side* the difference falls on: it is all
    on the interior now, and the only thing proud on the outside is the 7/8" of rainscreen
    + cladding on the wall above, which drips clear. A shelf flashing here would draw a
    ledge that was deliberately designed out.
    """
    _derived, scene = _exact_detail_scene(
        catlin_model, "stack_width_change:GARAGE_ICF_6|GARAGE_WALL_2X6")
    assert "stack-shelf-flashing" not in _component_tags(scene)


def test_interior_partition_step_gets_no_shelf_flashing(catlin_model):
    """An interior wall stepping in leaves no weather ledge — flashing it would be fiction."""
    _derived, scene = _detail_scene(
        catlin_model, "stack_width_change:INT_2X4_PARTITION_HALF_SINGLE_PLATE|INT_2X6_BRG_HALF")
    assert "stack-shelf-flashing" not in _component_tags(scene)


# --- foundation face ----------------------------------------------------------

def test_exposed_foundation_foam_is_protected(catlin_model):
    """The garage ICF stem stands proud of grade, so its EPS needs a protection board.

    Reference: ``garage_wall_detail_side_ifc.png`` — "protective coating over exposed ICF EPS
    (above grade, both sides)".
    """
    _derived, scene = _detail_scene(catlin_model, "wall_foundation:GARAGE_ICF_6")
    boards = _component_nodes(scene, "foam-protection-board")
    assert boards, "foam surfacing above grade must be shown protected"
    board = boards[0]
    assert isinstance(board, Polyline) and board.closed


def test_protection_board_starts_two_inches_below_grade(catlin_model):
    """It protects the *exposed* height, plus 2" of bury to seal its own termination.

    It started exactly AT grade until 2026-09-02, when `GARAGE_ICF_6` gained a real exterior
    protection band (`coil-gap` + `coil-ext`, PVDF aluminium on a vented standoff) and this
    derived board began following that layer's `extent` instead. The 2" is a design decision
    and not a rounding: a skin that stops precisely on the grade line leaves a horizontal lip
    for water to stand on and freeze in, and burying the bottom edge an inch or two is the
    cheapest termination detail there is. Below THAT the backfill still does the job — this
    is a termination, not a damp-proofing course, and the band does not run to the footing.
    """
    from typehaus.quantities import M_PER_IN

    _derived, scene = _detail_scene(catlin_model, "wall_foundation:GARAGE_ICF_6")
    board = _component_nodes(scene, "foam-protection-board")[0]
    grade_in = catlin_model.plan.project.site.grade.meters / M_PER_IN
    assert min(z for _u, z in board.points) == pytest.approx(grade_in - 2.0, abs=0.5)


def test_buried_foundation_foam_gets_no_protection_board(catlin_model):
    """Buried foam gets no board — the backfill protects it.

    The case that documents this rule is the sunken garden's curb, which models no
    protection layer. (The perimeter stands 2'-6" out of the ground — see the test below.)"""
    _derived, scene = _exact_detail_scene(
        catlin_model, "wall_foundation:EXT_2X6_LP_PANEL|GARDEN_CURB_6")
    assert "foam-protection-board" not in _component_tags(scene)


def test_the_exposed_basement_band_draws_the_layer_the_order_bills(catlin_model):
    """The N/E/W basement walls stand 2'-6" above grade, and the protection panel over that
    band is an authored layer with a ``Layer.extent`` rather than something the detail
    component derives beside it — the two derivations of one detail must not diverge."""
    from typehaus.quantities import M_PER_IN

    _derived, scene = _exact_detail_scene(
        catlin_model, "wall_foundation:BASEMENT_10|EXT_2X6")
    board = _component_nodes(scene, "foam-protection-board")[0]
    grade_in = catlin_model.plan.project.site.grade.meters / M_PER_IN
    # Drawn from the resolved layer: its head is the top of the wall, where the Z-flashing
    # and the bug screen above it are, and its foot runs down past grade (the band starts 6"
    # under it; how much of that the sheet shows is the detail crop's business, not the
    # layer's — test_layer_extent.py holds the band itself).
    #
    # "The top of the wall" is not 0'-0": the basement pour stops at the bearing seat,
    # -13 7/16", while the framed wall above it still starts at the storey datum — so this
    # must read the concrete rather than the datum (``detail_components/wall_base.py``).
    wall_top = catlin_model.wall("W-B-E1").z1_m / M_PER_IN
    assert max(z for _u, z in board.points) == pytest.approx(wall_top, abs=0.5)
    assert min(z for _u, z in board.points) <= grade_in + 0.5


# --- interior slab drip (unheated slab-on-grade) ------------------------------

def test_garage_slab_base_draws_the_interior_drip_flashing(catlin_model):
    """The garage reference's remaining piece: an interior drip at the stem base.

    Reference: ``garage_wall_detail_side_ifc.png`` — "interior drip flashing turning water
    in onto the sloped slab". The profile has to actually turn down (the kick), or it is a
    shelf that ponds instead of a drip that sheds.
    """
    from typehaus.emit.draw.detail_components import INTERIOR_SLAB_DRIP

    _derived, scene = _detail_scene(catlin_model, "wall_foundation:GARAGE_ICF_6")
    drips = _component_nodes(scene, "interior-drip-flashing")
    assert drips, "an unheated slab-on-grade base must draw the interior drip"
    drip = drips[0]
    assert isinstance(drip, Polyline) and drip.closed
    z_span = max(z for _u, z in drip.points) - min(z for _u, z in drip.points)
    assert z_span > INTERIOR_SLAB_DRIP.rise_in, "the drip kick must turn down"


def test_suspended_deck_base_gets_no_interior_drip(catlin_model):
    """The house foundation detail sits over the conditioned basement.

    ``SL-M-DECK`` is 9" of suspended structural concrete with rooms beneath it, not a
    slab-on-grade — it drains to no apron, so drawing the drip there would be fiction.
    """
    _derived, scene = _detail_scene(catlin_model, "wall_foundation:BASEMENT_10")
    assert "interior-drip-flashing" not in _component_tags(scene)


def test_slab_on_grade_is_read_from_rooms_below_not_the_assembly_name(catlin_model):
    """The discriminator is occupied space beneath the slab, never a name string.

    A resolved room on a lower storey whose clear face covers the slab's centroid — with
    that storey's floor below the slab's underside — makes the slab a suspended deck.
    """
    from typehaus.emit.draw.detail_components import slab_is_on_grade

    slabs = {s.tag: s for s in catlin_model.solids if in_slab_family(s.category)}
    assert slab_is_on_grade(catlin_model, slabs["SL-G-FLOOR"]), (
        "the garage slab has nothing but earth beneath it")
    # SL-M-DECK was the subject until decision #112; the tub deck is the house's other slab
    # over a room (the mechanical room below it).
    assert not slab_is_on_grade(catlin_model, slabs["SL-M-TUBDK"]), (
        "the tub deck sits over the conditioned basement")


# --- dimensional parity for the drawn vocabulary ------------------------------

def test_sill_gasket_is_the_compressed_sixteenth(catlin_model):
    """The drawn gasket is the joint as built, not the roll it came off.

    The source detail's ``sill/gasket_in`` is 1/4" — the uncompressed thickness. Both the
    config default and ``FramingSpec.sill_gasket`` state the compressed 1/16": the one
    consumer draws the bolted-down joint, and the bearing seat is derived from the same
    compressed dimension (``params/main_deck.py``).
    """
    uncompressed = float(_reference("basementtoframedwalldetail")["sill"]["gasket_in"])
    assert uncompressed == pytest.approx(0.25)

    _derived, scene = _detail_scene(catlin_model, "wall_foundation:BASEMENT_10")
    gasket = _component_nodes(scene, "sill-gasket")[0]
    height = (max(z for _u, z in gasket.points) - min(z for _u, z in gasket.points))
    # EXT_2X6 authors 1/16" on its own FramingSpec, which the bearing seat derives from.
    assert height == pytest.approx(0.0625, abs=1e-6)


def test_slab_thermal_break_and_sealant_match_the_reference(catlin_model):
    from typehaus.emit.draw.detail_components import SLAB_EDGE

    slab = _reference("basementconstruction")["slab"]
    assert SLAB_EDGE.sealant_cap_in == pytest.approx(float(slab["sealant_in"]))

    _derived, scene = _detail_scene(catlin_model, "wall_foundation:GARAGE_ICF_6")
    breaks = _component_nodes(scene, "thermal-break")
    assert breaks
    width = (max(u for u, _z in breaks[0].points) - min(u for u, _z in breaks[0].points))
    assert width == pytest.approx(float(slab["thermal_break_in"]), abs=1e-6)


def test_perimeter_drain_config_matches_the_reference(catlin_model):
    """The drain's own dimensions have no model field to live on yet — pin them here.

    ``FootingBedding`` models drain tile as a bare ``drain_tile: bool``, so the 4" pipe and
    its 10"x8" rock surround are configuration in the view. This is the test that keeps that
    configuration honest against the reference until the model grows the fields.
    """
    from typehaus.emit.draw.detail_components import PERIMETER_DRAIN

    foundation = _reference("basementconstruction")["foundation"]
    assert PERIMETER_DRAIN.drain_diameter_in == pytest.approx(
        float(foundation["french_drain_diameter_in"]))
    assert PERIMETER_DRAIN.rock_width_in == pytest.approx(
        float(foundation["river_rock_width_in"]))
    assert PERIMETER_DRAIN.rock_depth_in == pytest.approx(
        float(foundation["river_rock_depth_in"]))


def test_french_drain_draws_its_configured_size():
    """The drawn pipe and rock trench are the config, not numbers inlined at the call site."""
    from typehaus.emit.draw.detail_components import PERIMETER_DRAIN, french_drain

    nodes = french_drain(center_u=0.0, invert_z=0.0)
    rock = next(n for n in nodes if getattr(n, "tag", None) == "detail-component:river-rock")
    rock_width = max(u for u, _z in rock.points) - min(u for u, _z in rock.points)
    rock_depth = max(z for _u, z in rock.points) - min(z for _u, z in rock.points)
    assert rock_width == pytest.approx(PERIMETER_DRAIN.rock_width_in)
    assert rock_depth == pytest.approx(PERIMETER_DRAIN.rock_depth_in)

    pipe = next(n for n in nodes
                if getattr(n, "tag", None) == "detail-component:french-drain")
    bore = max(u for u, _z in pipe.points) - min(u for u, _z in pipe.points)
    assert bore == pytest.approx(PERIMETER_DRAIN.drain_diameter_in)


# --- sauna --------------------------------------------------------------------

def test_sauna_room_vocabulary_is_polyline_geometry(catlin_model):
    """Placed benches and finished ceiling draw as real geometry."""
    scene = _authored_scene(catlin_model, "SL-D-SAUNA")
    tags = _component_tags(scene)
    assert {"sauna-bench", "sauna-drop-ceiling", "sauna-baseboard"} <= tags
    for node in scene.nodes:
        if str(getattr(node, "tag", "")).startswith("detail-component:sauna"):
            assert isinstance(node, (Polyline, Hatch))


def test_sauna_heater_body_is_an_open_dashed_outline(catlin_model):
    """The heater is a dashed body reference at cuts that intersect its real position."""
    scene = _authored_scene(catlin_model, "SL-D-SAUNA-READING")
    heater = _component_nodes(scene, "sauna-heater")[0]
    assert heater.linetype == "DASHED" and heater.closed
    boundaries = {tuple(h.boundary) for h in scene.nodes if isinstance(h, Hatch)}
    assert tuple(heater.points) not in boundaries


def test_sauna_floor_is_the_dish_the_model_pours(catlin_model):
    """The floor falls to its modelled drain; no stock wedge is drawn over it."""
    scene = _authored_scene(catlin_model, "SL-D-SAUNA")
    dish = next(s for s in catlin_model.solids if s.dish is not None
                and s.dish.slab_tag == "SL-B-FLOOR" and s.tag.endswith("dish-0"))
    assert any(getattr(n, "uid", None) == dish.uid for n in scene.nodes)
    assert not _component_nodes(scene, "sauna-floor-slope")
    assert not _component_nodes(scene, "sauna-floor-drain")


# --- opening-perimeter details ------------------------------------------------

def test_opening_and_ridge_conditions_scaffold_detail_slices(catlin_model):
    """opening_perimeter and roof_ridge conditions now derive details of their own.

    The opening's tag is not a wall tag, so the host wall is reached through
    ``ResolvedOpening.host_wall``; the ridge has no wall at all and frames its cut off
    the resolved ridge-beam member.
    """
    keys = {d.key for d in derive_detail_slices(catlin_model)}
    assert "opening_perimeter:EXT_2X6" in keys
    # The south wall's openings (D-B-SUNKEN, WIN-B-SAUNA) are in the sunken-garden face, a
    # FRAMED assembly, so the key follows it: LP panel since 2026-11-24 (GARDEN_FRAMED_2X6 and
    # TR-CATLIN-GARDEN-FRAMED-OPENING are brick's, params/court_face.py).
    assert "opening_perimeter:EXT_2X6_LP_PANEL" in keys
    assert "roof_ridge:RF-HOUSE" in keys


def test_opening_crop_holds_sill_and_head(catlin_model):
    """The z-window measures below from the sill and above from the head — the crop has
    to hold the whole opening or the head/sill vocabulary lands outside the drawing."""
    from typehaus.emit.draw.detail_components import condition_opening
    from typehaus.quantities import M_PER_IN

    derived = next(d for d in derive_detail_slices(catlin_model)
                   if d.key == "opening_perimeter:EXT_2X6")
    opening = condition_opening(catlin_model, derived.condition)
    host = catlin_model.wall(opening.host_wall)
    (_u0, cz0), (_u1, cz1) = derived.view.crop[0].xy_m, derived.view.crop[1].xy_m
    sill_z = host.z0_m + opening.sill_m
    head_z = sill_z + opening.height_m
    assert min(cz0, cz1) < sill_z and head_z < max(cz0, cz1)


def test_opening_cut_station_crosses_the_opening(catlin_model):
    """The cut runs through the opening's center along the wall, not the wall midpoint."""
    from typehaus.emit.draw.detail_components import condition_opening

    derived = next(d for d in derive_detail_slices(catlin_model)
                   if d.key == "opening_perimeter:EXT_2X6")
    opening = condition_opening(catlin_model, derived.condition)
    host = catlin_model.wall(opening.host_wall)
    (x0, y0), (x1, y1) = host.axis
    # The station is on the axis perpendicular to u; recover the along-axis position.
    along = derived.station
    import math
    length = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    expected = (x0 + ux * opening.center_along_m if derived.direction == "y"
                else y0 + uy * opening.center_along_m)
    assert along == pytest.approx(expected, abs=1e-6)


def test_framed_weather_opening_draws_resolved_head_trim_and_sill_pan(catlin_model):
    """An opening that owns resolved trim draws that trim for its head, not the FLASHING drip;
    the sill pan and the sealant stay."""
    _derived, scene = _exact_detail_scene(catlin_model, "opening_perimeter:EXT_2X6")
    tags = _component_tags(scene)
    assert {"opening-trim", "opening-sill-pan", "opening-sealant"} <= tags
    assert "opening-head-flashing" not in tags


def test_interior_opening_gets_no_applied_vocabulary(catlin_model):
    """An interior door sheds no weather — flashing it would be fiction (id stays in
    UNDRAWN_RECIPES with its reason on the record)."""
    _derived, scene = _exact_detail_scene(catlin_model,
                                          "opening_perimeter:INT_2X4_PARTITION_HALF")
    assert not _component_tags(scene) & {
        "opening-head-flashing", "opening-sill-pan", "opening-buck"}


def test_catlin_has_no_opening_cast_into_concrete_left(catlin_model):
    """The buck recipe has no instance in this house since 2026-09-05, and that is the fact
    worth pinning rather than a scene that no longer derives.

    Catlin's only two openings through a pour were `D-B-GYM` (W-B-CS2) and `D-B-NE`
    (W-B-CN), both formed through 12" interior concrete. The basement's west-side replan
    retired one outright and moved the other onto framed `W-B-CS3`, so
    `opening_perimeter:FOUNDATION_WALL_*_INT` no longer derives at all — which is also why
    `prices.toml`'s `concrete-window-bucks-and-blockouts` row now bills nothing.

    `TR-CATLIN-CONCRETE-OPENING` and the `concrete-opening` overlay stay registered and
    unexercised, the same convention `glazed-green-brick` is kept under: the day a door or
    window is formed through a pour again it draws itself with no edit. The recipe's own
    geometry is covered by `test_concrete_opening_bucks_seal_both_faces` below, which calls
    it directly rather than through a house.
    """
    keys = {c.key for c in catlin_model.conditions}
    assert not [k for k in keys if k.startswith("opening_perimeter:FOUNDATION_WALL")]


def test_concrete_opening_bucks_seal_both_faces(catlin_model):
    """The recipe itself, called on a pour that still exists (W-B-CS2) with a synthetic
    opening — coverage that does not depend on catlin still hosting a door in concrete."""
    from typehaus.emit.draw.detail_components import concrete_opening_bucks

    wall = next(w for w in catlin_model.walls if w.tag == "W-B-CS2")
    opening = next(o for o in catlin_model.openings if o.tag == "D-B-GYM")
    crop = ((-1e4, -1e4), (1e4, 1e4))
    nodes = concrete_opening_bucks(catlin_model, wall, opening, crop, "y",
                                   wall.axis[0][0])
    tags = {str(getattr(n, "tag", "")).split(":", 1)[-1] for n in nodes}
    assert {"opening-buck", "opening-sealant"} <= tags


def test_sauna_opening_returns_the_foil_face(catlin_model):
    """The door punches the hot side's vapour plane; the foil is returned, not butted.

    `D-B-SAUNA` moved from `W-B-SA-W` (SAUNA_2X4) onto `W-B-CS`
    (SAUNA_LINER_INT_2X6_BRG) when the room rotated onto the garden wall; both are matched
    by `TR-CATLIN-SAUNA-OPENING`'s `opening_perimeter:SAUNA_*` pattern, which is why the
    detail followed the door with no transition edit.
    """
    _derived, scene = _exact_detail_scene(catlin_model,
                                          "opening_perimeter:SAUNA_LINER_INT_2X6_BRG")
    assert "sauna-foil-return" in _component_tags(scene)


# --- ridge --------------------------------------------------------------------

def test_ridge_detail_draws_the_r14w_seat(catlin_model):
    """The ridge-beveled-plate overlay: strap, an H8 and a screw each side, the closure."""
    _derived, scene = _exact_detail_scene(catlin_model, "roof_ridge:RF-HOUSE")
    for tag, count in (("ridge-strap", 1), ("ridge-h8", 2), ("ridge-plate-screw", 2),
                       ("ridge-closure", 1)):
        nodes = _component_nodes(scene, tag)
        assert len(nodes) == count, tag
        assert all(isinstance(node, Polyline) and node.closed for node in nodes)


def test_ridge_beam_width_parses_multi_ply_lvl():
    from typehaus.emit.draw.detail_components.ridge import beam_width_in

    assert beam_width_in("3-1.75x11.875 LVL") == pytest.approx(5.25)
    assert beam_width_in("2x12") == pytest.approx(2.0)
    assert beam_width_in("mystery") == pytest.approx(1.5)


# --- shower -------------------------------------------------------------------

def _shower_slice():
    """A documentation slice through the ensuite shower (FX-S-BATH1-SH at x~1.5 m)."""
    from typehaus.model.enums import SliceKind
    from typehaus.model.views import Slice
    from typehaus.quantities import m
    from typehaus.quantities import pt as qpt

    return Slice(uid="", tag="TEST-D-SHOWER", kind=SliceKind.DETAIL,
                 title="Shower section", cut_origin=qpt(m(1.524), m(10.0)),
                 cut_direction="y",
                 crop=(qpt(m(8.4), m(2.7)), qpt(m(11.3), m(5.8))))


def _tiled_shower_slice():
    """The same x=5' cut, cropped to RM-M-BATH2's tiled 36" shower (FX-M-BATH2-SH)."""
    from typehaus.model.enums import SliceKind
    from typehaus.model.views import Slice
    from typehaus.quantities import m
    from typehaus.quantities import pt as qpt

    return Slice(uid="", tag="TEST-D-SHOWER-TILED", kind=SliceKind.DETAIL,
                 title="Shower section", cut_origin=qpt(m(1.524), m(10.0)),
                 cut_direction="y",
                 crop=(qpt(m(3.5), m(-0.6)), qpt(m(5.5), m(2.6))))


def test_shower_vocabulary_is_gated_on_the_fixture(catlin_model):
    """No shower assembly exists — the recognition gate is the resolved fixture whose
    type publishes ``plan_symbol="shower"`` or ``"tub-shower"``, cut by the section
    plane. A tub-shower is an integral insert: no recess, tile, backer or glass."""
    from typehaus.emit.draw.details import build_authored_detail_scene

    tags = _component_tags(build_authored_detail_scene(catlin_model, _tiled_shower_slice()))
    assert {"shower-recess", "shower-tile", "shower-backer", "shower-drain"} <= tags
    scene = build_authored_detail_scene(catlin_model, _shower_slice())
    tags = _component_tags(scene)
    # shower-hrv-duct: the ERV runs in the floor under it.
    assert {"tub-shower-insert", "tub-shower-flange", "tub-shower-valve",
            "shower-hrv-duct"} <= tags
    assert not tags & {"shower-recess", "shower-tile", "shower-backer", "shower-glass"}
    for node in scene.nodes:
        if str(getattr(node, "tag", "")).startswith("detail-component:shower"):
            assert isinstance(node, (Polyline, Hatch))


def test_shower_dimensions_match_the_reference(catlin_model):
    from typehaus.emit.draw.detail_components import (
        SHOWER_BACKER_IN,
        SHOWER_GLASS_GAP_IN,
        SHOWER_GLASS_IN,
        SHOWER_HRV_DUCT_IN,
        SHOWER_RECESS_IN,
        SHOWER_TILE_IN,
    )
    from typehaus.emit.draw.details import build_authored_detail_scene

    ref = _reference("saunashowerdetail")["shower"]
    assert SHOWER_TILE_IN == pytest.approx(float(ref["tile_in"]))
    assert SHOWER_BACKER_IN == pytest.approx(float(ref["wall_backer_in"]))
    assert SHOWER_GLASS_IN == pytest.approx(float(ref["glass_in"]))
    assert SHOWER_GLASS_GAP_IN == pytest.approx(float(ref["glass_gap_in"]))
    assert SHOWER_RECESS_IN == pytest.approx(float(ref["recess_in"]))
    assert SHOWER_HRV_DUCT_IN == pytest.approx(float(ref["hrv_duct_in"]))

    from typehaus.emit.draw.detail_components.shower import shower_glass

    glass = next(n for n in shower_glass(0.0, 36.0, 0.0, 84.0, {"high"})
                 if isinstance(n, Polyline))
    thickness = (max(u for u, _z in glass.points) - min(u for u, _z in glass.points))
    assert thickness == pytest.approx(SHOWER_GLASS_IN, abs=1e-6)
    scene = build_authored_detail_scene(catlin_model, _tiled_shower_slice())
    recess = _component_nodes(scene, "shower-recess")[0]
    depth = (max(z for _u, z in recess.points) - min(z for _u, z in recess.points))
    assert depth == pytest.approx(SHOWER_RECESS_IN, abs=1e-6)


def test_shower_tile_rides_on_backer_on_the_walled_side(catlin_model):
    """Backer against the wall face, tile inboard of it — read from the resolved walls."""
    from typehaus.emit.draw.detail_components import SHOWER_BACKER_IN, SHOWER_TILE_IN
    from typehaus.emit.draw.details import build_authored_detail_scene

    scene = build_authored_detail_scene(catlin_model, _tiled_shower_slice())
    backers = _component_nodes(scene, "shower-backer")
    assert backers
    backer = backers[0]
    width = (max(u for u, _z in backer.points) - min(u for u, _z in backer.points))
    assert width == pytest.approx(SHOWER_BACKER_IN, abs=1e-6)
    walls = [n for n in _component_nodes(scene, "shower-tile")
             if (max(z for _u, z in n.points) - min(z for _u, z in n.points)) > 12.0]
    assert walls, "a wall tile band should stand on the walled side"
    assert (max(u for u, _z in walls[0].points)
            - min(u for u, _z in walls[0].points)) == pytest.approx(SHOWER_TILE_IN,
                                                                    abs=1e-6)


def test_shower_ducts_draw_where_the_plane_cuts_them(catlin_model):
    """At their own elevation and size, and only inside the crop."""
    from typehaus.emit.draw.details import build_authored_detail_scene
    from typehaus.quantities import M_PER_IN
    from typehaus.resolve.model import ResolvedDuct

    def boxes():
        scene = build_authored_detail_scene(catlin_model, _shower_slice())
        return [(min(u for u, _z in n.points), min(z for _u, z in n.points),
                 max(u for u, _z in n.points), max(z for _u, z in n.points))
                for n in _component_nodes(scene, "shower-hrv-duct")]

    def duct(z_m):
        return ResolvedDuct(uid="TESTDUCT01", tag="DU-S-HRV-SH", storey="second",
                            system="hrv", path=((1.0, 10.2), (2.0, 10.2)), z_m=(z_m, z_m),
                            width_m=3.0 * M_PER_IN, depth_m=3.0 * M_PER_IN,
                            routing="ceiling", floor_ref=None, crossings=(), conflicts=(),
                            depth_ok=True)

    real = boxes()
    assert real and all(z0 >= 2.7 / M_PER_IN - 1e-6 and z1 <= 5.8 / M_PER_IN + 1e-6
                        for _u0, z0, _u1, z1 in real)
    for z_m, drawn in ((5.2, True), (0.5, False)):
        added = duct(z_m)
        catlin_model.ducts.append(added)
        try:
            new = [box for box in boxes() if box not in real]
        finally:
            catlin_model.ducts.remove(added)
        u, z = 10.2 / M_PER_IN, z_m / M_PER_IN
        assert new == ([pytest.approx((u - 1.5, z - 1.5, u + 1.5, z + 1.5))] if drawn else [])


def test_a_curtain_shower_draws_no_glass():
    from types import SimpleNamespace

    from typehaus.emit.draw.detail_components.shower import shower_components
    from typehaus.model.shower_enclosure import ShowerEnclosure
    from typehaus.quantities import inch

    def tags(kind):
        shower = SimpleNamespace(
            tag="SH", plan_symbol="shower", height=None,
            shower_enclosure=kind and ShowerEnclosure(kind=kind, entry_edge="-y",
                                                      clear_opening=inch(30)))
        stand = SimpleNamespace(type_ref="SH", z_m=0.0,
                                footprint=((0.0, 0.0), (0.9, 0.0), (0.9, 0.9), (0.0, 0.9)))
        model = SimpleNamespace(
            canvas_objects=[stand], walls=[], ducts=[],
            plan=SimpleNamespace(library=SimpleNamespace(fixture_types=[shower])))
        nodes = shower_components(model, ((-1.0, -1.0), (2.0, 3.0)), "x", 0.45)
        return {getattr(node, "tag", None) for node in nodes}

    glass = "detail-component:shower-glass"
    assert glass in tags(None) and glass not in tags("curtain")


def test_sauna_slice_draws_no_shower_vocabulary(catlin_model):
    """The basement sauna section has no shower fixture in its cut — nothing to draw."""
    scene = _authored_scene(catlin_model, "SL-D-SAUNA")
    assert not {t for t in _component_tags(scene) if t.startswith("shower")}


# --- model-driven dimensions (DrainTile / sill_gasket / thermal break) ---------

def test_french_drain_draws_the_authored_diameter():
    """``DrainTile.diameter`` overrides the pinned 4"; None keeps the reference."""
    from typehaus.emit.draw.detail_components import PERIMETER_DRAIN, french_drain

    nodes = french_drain(center_u=0.0, invert_z=0.0, diameter_in=6.0)
    pipe = next(n for n in nodes
                if getattr(n, "tag", None) == "detail-component:french-drain")
    bore = max(u for u, _z in pipe.points) - min(u for u, _z in pipe.points)
    assert bore == pytest.approx(6.0)

    nodes = french_drain(center_u=0.0, invert_z=0.0)
    pipe = next(n for n in nodes
                if getattr(n, "tag", None) == "detail-component:french-drain")
    bore = max(u for u, _z in pipe.points) - min(u for u, _z in pipe.points)
    assert bore == pytest.approx(PERIMETER_DRAIN.drain_diameter_in)


def test_drain_tile_spec_reads_the_footing_bedding(catlin_model):
    """Every house footing's bedding authors the 4" socked tile, falling to SM-B-RADON."""
    from typehaus.emit.draw.detail_components.below_grade import drain_tile_spec_for

    # House strip footings — the ones with a tiled bedding. FT-B-BRICK shared the prefix and
    # was excluded here (the veneer plinth sat a foot above the house footing's own tile with
    # nothing to collect); it was retired 2026-09-05 with the re-founding of W-B-BRICK onto
    # W-SG-BRKBM. The exclusion is kept: it costs nothing and it is the guard that would
    # catch an untiled pour joining this prefix again.
    footings = [s for s in catlin_model.solids if s.category == "footing"
                and s.tag.startswith("FT-B-") and s.tag != "FT-B-BRICK"]
    assert footings
    assert drain_tile_spec_for(catlin_model, None) is None
    for footing in footings:
        spec = drain_tile_spec_for(catlin_model, footing)
        assert spec is not None, footing.tag
        # `discharge` was "daylight" until 2026-09-05 and it was never true: this tile's
        # invert is 7'-6 1/2" BELOW site grade. It falls to the sealed radon pit, which
        # pumps it up to grade.
        # The four court-face beds drain by gravity into the court soakaway (2026-11-02).
        pit = {"FT-B-S1": "FB-SG-W2", "FT-B-S2": "FB-SG-W2", "FT-B-S3": "FB-SG-E2",
               "FT-B-S4": "FB-SG-E2"}.get(footing.tag, "SM-B-RADON")
        assert spec.diameter == inch(4) and spec.sock and spec.discharge == pit, footing.tag


def test_sill_gasket_prefers_the_authored_framing_spec():
    """``FramingSpec.sill_gasket`` on the assembly's structure layer wins; absent, a resolved
    sill plate gives the compressed 1/16", and with neither no gasket is drawn."""
    from types import SimpleNamespace

    from typehaus.emit.draw.detail_components.wall_base import sill_gasket_in
    from typehaus.quantities import inch

    def _model(assembly, returns=()):
        library = SimpleNamespace(resolve_assembly=lambda _tag: assembly)
        return SimpleNamespace(plan=SimpleNamespace(library=library),
                               construction_returns=returns)

    ring = ((0.0, 0.0), (1.0, 0.0), (1.0, 0.1), (0.0, 0.1))
    wall = SimpleNamespace(assembly="STUB", z0_m=0.0,
                           layers=(SimpleNamespace(function="structure", polygon=ring),))
    authored = SimpleNamespace(layers=(
        SimpleNamespace(framing=None),
        SimpleNamespace(framing=SimpleNamespace(sill_gasket=inch(0.5))),
    ))
    assert sill_gasket_in(_model(authored), wall) == pytest.approx(0.5)

    bare = SimpleNamespace(layers=(SimpleNamespace(framing=None),))
    # Nothing stated and no sill plate resolved under the wall: nothing is drawn.
    assert sill_gasket_in(_model(bare), wall) is None
    assert sill_gasket_in(_model(None), wall) is None
    sill = SimpleNamespace(kind="bearing_plate", z0_m=0.0, outline=ring)
    assert sill_gasket_in(_model(bare, (sill,)), wall) == pytest.approx(0.0625)


def test_thermal_break_spec_reads_the_slab_source(catlin_model):
    """``Slab.perimeter_thermal_break`` is read off the cut slab's plan source. The two
    slabs-on-grade (basement + garage) author an XPS edge break; a slab that authors
    none keeps the pinned fallback.

    The negative case, "a slab with no authored edge break", is the garden slab — cast
    against the retaining walls at the bottom of an open well, with nothing conditioned on
    the other side of its edge to insulate from."""
    from typehaus.emit.draw.detail_components.wall_base import thermal_break_spec

    slabs = {s.tag: s for s in catlin_model.solids if in_slab_family(s.category)}
    assert slabs
    # FOAMULAR 1000 starts at 1.5"; the garage edge carries no court thrust and keeps 1".
    for tag, thickness in (("SL-B-FLOOR", 1.5), ("SL-G-FLOOR", 1.0)):
        spec = thermal_break_spec(catlin_model, slabs[tag])
        assert spec is not None and spec.material_ref == "xps"
        assert spec.thickness == inch(thickness)
    assert thermal_break_spec(catlin_model, slabs["SL-SG-FLOOR"]) is None


def test_thermal_break_prefers_the_authored_slab_spec():
    from types import SimpleNamespace

    from typehaus.emit.draw.detail_components.wall_base import thermal_break_spec
    from typehaus.model.floors import SlabThermalBreak
    from typehaus.quantities import inch

    spec = SlabThermalBreak(material_ref="xps", thickness=inch(1.5), depth=inch(24))
    source = SimpleNamespace(perimeter_thermal_break=spec)
    model = SimpleNamespace(plan=SimpleNamespace(by_tag=lambda _tag: source))
    found = thermal_break_spec(model, SimpleNamespace(tag="SL-STUB"))
    assert found is spec
    assert found.thickness.meters == pytest.approx(inch(1.5).meters)


# --- opening voids at detail scale (task 7) -----------------------------------

@pytest.mark.slow
def test_no_glazing_line_spans_a_whole_detail_crop(catlin_model):
    """A void line running the full crop height reads as an error, not as a window.

    Where the cut passes through an opening with neither head nor sill in frame, the detail
    shows the neighbouring solid bands' edges instead — a centreline through the entire
    drawing tells the reader nothing about the junction the detail is about.
    """
    for derived in derive_detail_slices(catlin_model):
        crop = derived.view.crop
        if crop is None:
            continue
        from typehaus.quantities import M_PER_IN

        (_cu0, cz0), (_cu1, cz1) = crop[0].xy_m, crop[1].xy_m
        span = abs(cz1 - cz0) / M_PER_IN
        scene, _findings = build_detail(catlin_model, derived)
        for node in scene.nodes:
            if not isinstance(node, Polyline) or node.layer != "A-GLAZ":
                continue
            height = max(z for _u, z in node.points) - min(z for _u, z in node.points)
            assert height < span - 1e-6, (
                f"{derived.key}: glazing line spans the whole crop"
            )


def test_a_stated_hanger_and_strip_width_leave_no_open_item(catlin_model, monkeypatch):
    """The eave's provisional words come from what the house has not stated."""
    from typehaus.emit.draw.detail_holds import _items, _lettering
    from typehaus.emit.draw.details import _overlay_components
    from typehaus.model.roofing import RoofingStandard
    from typehaus.quantities import inch

    def said() -> set:
        derived, _scene = _exact_detail_scene(catlin_model, "wall_roof:EXT_2X6|ROOF")
        words = _lettering(_overlay_components(catlin_model, derived))
        return {item.key for text in words for _match, item, _words in _items(text)}

    hanger, strip = "detail.gutter_hanger", "detail.eave_strip"
    said_of = {"gutter_hanger": "", "eave_strip_width": None}
    plan_cls = type(catlin_model.plan)
    original = plan_cls.standard

    def stated(plan, kind):
        found = original(plan, kind)
        if kind is not RoofingStandard:
            return found
        return found.model_copy(update=said_of)

    monkeypatch.setattr(plan_cls, "standard", stated)
    assert {hanger, strip} <= said()
    said_of.update(gutter_hanger="hidden-hanger", eave_strip_width=inch(9))
    assert not {hanger, strip} & said()


def test_an_unmodelled_thermal_break_drain_and_board_are_not_drawn(catlin_model_ro):
    """The same junctions with the three facts taken off the model draw none of the three.
    No house crop reaches a footing, so the drain is asked of a crop that does."""
    from dataclasses import replace

    from typehaus.emit.draw.detail_components.below_grade import (
        bedding_for,
        build_below_grade_components,
        footing_under,
    )

    class Unstated:
        """The plan, stating no edge break and no drain tile."""

        def __init__(self, plan):
            self._plan = plan

        def __getattr__(self, name):
            return getattr(self._plan, name)

        def by_tag(self, tag):
            found = self._plan.by_tag(tag)
            if getattr(found, "perimeter_thermal_break", None) is None:
                return found
            return found.model_copy(update={"perimeter_thermal_break": None})

        def elements_of_kind(self, kind):
            found = self._plan.elements_of_kind(kind)
            if kind != "FootingBedding":
                return found
            return [e.model_copy(update={"drain_tile": False}) for e in found]

    model = catlin_model_ro
    bare = replace(model, _tag_index={}, plan=Unstated(model.plan), walls=[
        replace(w, layers=tuple(la for la in w.layers if not la.is_banded))
        for w in model.walls])

    def junctions(of):
        keys = [d.key for d in derive_detail_slices(model)
                if d.key.startswith("wall_foundation:GARAGE_ICF_6")]
        return set().union(*(_component_tags(_exact_detail_scene(of, k)[1]) for k in keys))

    def drain(of, wall, axis, station):
        nodes = build_below_grade_components(of, wall, crop, axis, station)
        return any(str(getattr(n, "tag", "")).endswith("french-drain") for n in nodes)

    crop = ((-100.0, -100.0), (100.0, 100.0))
    tiled = [w for w in model.walls
             if (bed := bedding_for(model, footing_under(model, w))) and bed.drain_tile]
    cut = next((w, axis, station) for w in tiled for axis, station in
               (("x", (w.axis[0][0] + w.axis[1][0]) / 2), ("y", (w.axis[0][1] + w.axis[1][1]) / 2))
               if drain(model, w, axis, station))

    stated = {"thermal-break", "foam-protection-board"}
    assert stated <= junctions(model)
    assert not stated & junctions(bare)
    assert not drain(bare, *cut)
