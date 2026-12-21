"""Transition details — live-cut joints, per-layer roof bands, wedge, anchors (WP2/WP3)."""

from __future__ import annotations

import pytest

from typehaus.emit.draw.details import (
    build_detail,
    derive_detail_slices,
    resolve_anchor,
)
from typehaus.emit.draw.scene import ArchDimension, Hatch, Leader, Polyline, Text


def _eave(model):
    detail = next((d for d in derive_detail_slices(model)
                   if d.key == "wall_roof:EXT_2X6|ROOF"), None)
    assert detail is not None, "catlin should scaffold a wall_roof (eave) detail"
    return detail


def _foundation(model):
    detail = next((d for d in derive_detail_slices(model)
                   if d.key.startswith("wall_foundation")), None)
    assert detail is not None, "catlin should scaffold a wall_foundation detail"
    return detail


def _tags(scene):
    return {n.tag for n in scene.nodes if isinstance(n, Polyline) and n.tag}


def test_eave_overlay_draws_only_the_cut_metal(catlin_model):
    """The house eave's metal is real geometry: the authored box gutter and the catalog
    Extended Eave are cut into the drawing, and the overlay draws no metal of its own —
    no schematic drip, gutter or apron. The gutter's support is drawn off the resolved girt."""
    scene, findings = build_detail(catlin_model, _eave(catlin_model))
    assert not findings
    tags = _tags(scene)
    assert any(t.startswith("TR-RF-GUTTER") for t in tags), \
        "the authored box gutter should be cut into the eave detail"
    assert "eave-hi-image-ii-eave" in tags
    assert not any(t.startswith("TR-RF-DRIP") for t in tags), "no level authored drip"
    for schematic in ("box-gutter", "drip-edge", "apron-flashing"):
        assert f"detail-component:{schematic}" not in tags
    assert {"detail-component:girt-standoff", "detail-component:tlok08",
            "detail-component:gutter-hanger"} <= tags
    # Flashings are polyline+hatch geometry, never a bare Symbol.
    assert not any(getattr(n, "node", None) == "symbol" for n in scene.nodes)


def test_rake_detail_leaders_land_on_cut_geometry(catlin_model_ro):
    """The gable's rake detail names its products, and each leader tip lies on the piece
    it names: derived from the model, so a moved rake cannot leave a leader pointing at air."""
    from shapely.geometry import Point, Polygon

    model = catlin_model_ro
    detail = next((d for d in derive_detail_slices(model)
                   if d.transition is not None and d.transition.tag == "TR-CATLIN-RAKE"), None)
    assert detail is not None, "the N/S gable wall/roof joint binds TR-CATLIN-RAKE"
    scene, findings = build_detail(model, detail)
    assert not findings
    shapes = [(n.tag, Polygon(n.points)) for n in scene.nodes
              if isinstance(n, Polyline) and n.tag and n.closed and len(n.points) > 2]
    leaders = [n for n in scene.nodes if isinstance(n, Leader)]
    expect = {  # leader text -> cut-piece tag prefixes its tip must touch
        "Image II": ("RF-HOUSE/roofing",),
        "52126XX": ("rake-hi", "RF-HOUSE/roofing"),  # thin metal: the tip sits at its edge
        "Universal Closure": ("W-A-N1/cladding", "W-A-N1-closure"),
        "rake nailer": ("plate-raked",),
        "wall foam": ("W-A-N1/spray-foam",),
    }
    for text, prefixes in expect.items():
        found = [n for n in leaders if text in n.text]
        assert found, f"no rake leader names {text!r}"
        tip = Point(found[0].to)
        assert any(tag.startswith(prefixes) and shape.distance(tip) <= 0.75
                   for tag, shape in shapes), f"{text!r} leader tip is off {prefixes}"
    # Every label stays on the card: the two-fill rafter bay's names wrap to the gutter.
    from typehaus.emit.draw.annotate import leader_box

    frame = scene.frame
    left, width = frame.viewport[0], frame.viewport[2]
    for leader in leaders:
        u0, _z0, u1, _z1 = leader_box(leader, scale=frame.scale)
        x0, x1 = (left + width / 2 + (u - frame.center[0]) * frame.scale / 12.0 for u in (u0, u1))
        assert left - 1e-6 <= x0 and x1 <= left + width + 1e-6, f"{leader.text!r} leaves the card"


def test_foundation_overlay_emits_flashings_and_gasket(catlin_model):
    scene, _ = build_detail(catlin_model, _foundation(catlin_model))
    tags = _tags(scene)
    assert "detail-component:z-flashing" in tags
    assert "detail-component:l-flashing" in tags
    assert "detail-component:sill-gasket" in tags


def test_detail_has_legend_dims_and_notes(catlin_model):
    scene, _ = build_detail(catlin_model, _foundation(catlin_model))
    texts = [n.content for n in scene.nodes if isinstance(n, Text)]
    assert "MATERIALS" in texts, "a material legend band is expected"
    assert scene.notes and scene.notes[0] == "NOTES:", \
        "notes loaded from Transition.notes ride Scene.notes, outside the drawing space"
    assert not any(t.startswith("NOTES") for t in texts), \
        "notes must not be Text nodes — they would couple the drawing scale to prose length"
    assert catlin_model.plan.project.name in texts, "title block carries the project name"
    # The footing is stated (strings in frame, else the FTG note), and no string restates a
    # layer the ladder already names: the floating CI / stud / XPS tags are gone (C5 #1).
    dims = [n.text or "" for n in scene.nodes if isinstance(n, ArchDimension)]
    assert any("ftg" in t for t in dims) or any(t.startswith("FTG ") for t in texts)
    assert not any(word in t for t in dims for word in ("CI", "stud", "XPS", "insul"))


def test_derive_scaffolds_bound_conditions_only(catlin_model):
    details = derive_detail_slices(catlin_model)
    assert details
    # keys are unique and sorted deterministically
    keys = [d.key for d in details]
    assert keys == sorted(set(keys))


def test_an_opening_detail_draws_a_unit_before_a_bare_passage(catlin_model):
    """O1-104: A-520 drew the leafless D-B-GYM and printed 6'-8" for 6'-9 3/4" doors."""
    from typehaus.emit.draw.detail_components.geometry import condition_opening

    detail = next(d for d in derive_detail_slices(catlin_model)
                  if d.key == "opening_perimeter:INT_2X6_BRG_HALF")
    assert condition_opening(catlin_model, detail.condition).kind == "door"
    scene, _ = build_detail(catlin_model, detail)
    notes = [n.content for n in scene.nodes if isinstance(n, Text)]
    assert any(t.startswith("R.O. HEIGHTS IN THIS ASSEMBLY 6'-9 13/16\" – 6'-10 1/4\"")
               for t in notes), notes


def test_eave_has_per_layer_roof_bands_and_no_wedge(catlin_model):
    scene, findings = build_detail(catlin_model, _eave(catlin_model))
    assert not findings
    # per-layer sloped roof bands: multiple A-ROOF polylines tagged per layer
    roof_bands = [n for n in scene.nodes
                  if isinstance(n, Polyline) and n.layer == "A-ROOF" and "/" in (n.tag or "")]
    assert len(roof_bands) >= 2, "roof should be drawn as per-layer bands in detail mode"
    # wall foam is scribed to the deck, so no void is left to hatch
    assert not [n for n in scene.nodes if isinstance(n, Hatch) and n.pattern == "spray-foam"]


def _leaders(scene):
    from typehaus.emit.draw.scene import Leader

    return [n for n in scene.nodes if isinstance(n, Leader)]


@pytest.mark.parametrize("pick", [_eave, _foundation])
def test_layer_label_ladder_is_deduped_and_non_overlapping(catlin_model, pick):
    """The ladder bug: per-interval labels duplicated ("5.5 stud" twice) and rungs from
    different layers interleaved into a smear. Labels are now deduped per (wall, layer)
    and every label box — ladder rungs and seed callouts alike — is dodged clear."""
    from typehaus.emit.draw.annotate import leader_box

    scene, _ = build_detail(catlin_model, pick(catlin_model))
    leaders = _leaders(scene)
    assert leaders, "detail should carry layer labels"
    # deduplicated: no two leaders repeat the same note at the same target
    keys = [(n.text, n.to) for n in leaders]
    assert len(keys) == len(set(keys)), "duplicate layer labels"
    # Non-overlapping: estimated text boxes are pairwise disjoint. Measured **in the
    # drawing's own frame** — a label carries a printed size, so how much of the model it
    # covers is a fact about the sheet, and asking at the wrong scale reports collisions
    # that do not happen on paper.
    scale = scene.frame.scale if scene.frame is not None else None
    boxes = [leader_box(n, scale) for n in leaders]
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            assert not (a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]), \
                f"label boxes overlap: {leaders[i].text!r} / {b!r}"


def test_seed_callouts_wrap_at_leader_wrap_columns(catlin_model):
    from typehaus.emit.draw.annotate import LEADER_WRAP_COLUMNS

    scene, _ = build_detail(catlin_model, _eave(catlin_model))
    continuity = [n for n in _leaders(scene) if "continuity" in n.text]
    assert continuity, "eave detail should seed continuity callouts"
    assert any("\n" in n.text for n in continuity), \
        "the 45+ char air-continuity claim must wrap"
    for n in continuity:
        assert all(len(line) <= LEADER_WRAP_COLUMNS for line in n.text.split("\n"))


def test_detail_scene_is_deterministic(catlin_model):
    detail = _eave(catlin_model)
    a, _ = build_detail(catlin_model, detail)
    b, _ = build_detail(catlin_model, detail)
    assert a.to_json() == b.to_json()


def _garage_foundation(model):
    detail = next((d for d in derive_detail_slices(model)
                   if d.key.startswith("wall_foundation") and "GARAGE" in d.key), None)
    assert detail is not None, "catlin should scaffold a garage wall_foundation detail"
    return detail


def _garage_eave(model):
    return next(d for d in derive_detail_slices(model)
                if d.key.startswith("wall_roof:GARAGE_ROOF"))


def test_garage_cut_holds_fascia_drip_and_gutter(catlin_model):
    """The garage eave draws its real overhang: the crop holds the fascia, the formed drip
    edge and the K-gutter whole, under its own transition, and no schematic metal."""
    derived = _garage_eave(catlin_model)
    assert derived.transition.tag == "TR-CATLIN-GARAGE-EAVE"
    scene, findings = build_detail(catlin_model, derived)
    assert not findings
    tags = _tags(scene)
    assert {"eave-hi-fascia-0", "eave-hi-fascia-1", "eave-hi-soffit", "eave-hi-gutter-back",
            "eave-hi-gutter-front", "eave-hi-drip-edge-face", "eave-hi-drip-edge-kick"} <= tags
    assert not any(t.startswith("detail-component:") for t in tags)
    labels = " ".join(n.text for n in scene.nodes if getattr(n, "text", None))
    assert "drip edge" in labels and "fascia" in labels and "gutter" in labels


def test_the_gutter_support_is_drawn_off_the_resolved_members(catlin_model):
    """Standoff, TLOK08s and hanger come from the resolved girt and blocking, not constants.

    The screws run from the girt's outer face to the block's inner face (girt 1.5 +
    standoff 4.5 + sheathing 0.5 + 1.5 into the block = TLOK08's 8"), and the hanger's screw
    lands inside the girt (notes/eave_gutter_girt.md).
    """
    scene, _ = build_detail(catlin_model, _eave(catlin_model))

    def band(tag):
        node = next(n for n in scene.nodes if isinstance(n, Polyline) and n.tag == tag)
        us = [u for (u, _z) in node.points]
        zs = [z for (_u, z) in node.points]
        return min(us), max(us), min(zs), max(zs)

    girt = band("W-S-E1-eave-girt")
    block = next(band(n.tag) for n in scene.nodes
                 if isinstance(n, Polyline) and (n.tag or "").startswith("eave-block-hi-"))
    screws = [n for n in scene.nodes
              if isinstance(n, Polyline) and n.tag == "detail-component:tlok08"]
    assert len(screws) == 2
    for screw in screws:
        us = sorted(u for (u, _z) in screw.points)
        assert us == pytest.approx([block[0], girt[1]])
        assert us[1] - us[0] == pytest.approx(8.0)
        assert all(block[2] < z < block[3] for (_u, z) in screw.points)
    fix = band("detail-component:hanger-screw")
    assert girt[0] < fix[0] < girt[1], "the hanger screw lands in the girt"
    assert girt[2] < fix[2] < girt[3]


def test_garage_foundation_draws_slab_thermal_break(catlin_model):
    # The 1" thermal break is its own labelled component (xps + sealant cap), drawn where a
    # slab-on-grade edge meets the foundation wall — the garage ICF stem.
    scene, _ = build_detail(catlin_model, _garage_foundation(catlin_model))
    tags = _tags(scene)
    assert "detail-component:thermal-break" in tags
    assert "detail-component:thermal-break-sealant" in tags
    # It stays polyline+hatch, never a bare Symbol.
    assert not any(getattr(n, "node", None) == "symbol" for n in scene.nodes)


@pytest.mark.parametrize("key", [
    "storey_stack:rim:EXT_2X6",
    # Cut down a joist bay at the wall midpoint (F3-112): the station moves onto a joist line.
    "storey_stack:rim:INT_2X6_BRG_MUDROOM_UPPER_GWB|INT_2X6_BRG_PLUMBING_HALF",
    "storey_stack:rim:INT_2X6_BRG_RC_HALF|PLANT_INT_2X6_BRG_HUMID",
])
def test_rim_band_names_a_floor_in_the_cut(catlin_model, key):
    derived = next(d for d in derive_detail_slices(catlin_model) if d.key == key)
    scene, _ = build_detail(catlin_model, derived)
    texts = [str(getattr(n, "content", "")) for n in scene.nodes]
    assert any("FLOOR BAND" in t for t in texts)
    assert ("detail-component:rim-air-barrier" in _tags(scene)) is ("EXT" in key)


@pytest.mark.parametrize("key", [
    # The garage stem bears no floor (F3-105); the stair wells are open; the exposed-ply wall
    # pairs a basement wall with an attic wall; the garden curb sits two metres below its
    # wall. No station cuts a floor in frame, so no rim detail derives (REPORT 1.17).
    "storey_stack:rim:GARAGE_ICF_6|GARAGE_WALL_2X6",
    "storey_stack:rim:STAIRWELL_PARTITION_4H",
    "storey_stack:rim:INT_2X4_PARTITION_HALF|INT_2X6_BRG_EXPOSED_PLY",
    "storey_stack:rim:EXT_2X6_BOARD_BATTEN|GARDEN_CURB_6",
    # W-A-C1 stops at the study void (y 67"): no joist line falls clear of its openings.
    "storey_stack:rim:INT_2X6_BRG_HALF|PLANT_INT_2X6_BRG_HUMID",
])
def test_rim_band_without_a_floor_derives_no_detail(catlin_model, key):
    assert key not in {d.key for d in derive_detail_slices(catlin_model)}


def test_birdsmouth_rafter_reads_as_a_notched_member(catlin_model):
    """The eave rafter is a notched member seated on the plate — six points, not five.

    Six because the notch has a real corner: eave-top, ridge-top, ridge-bottom, the plumb
    heel's head, the heel's foot, and the seat's outboard end. The 2D version was five
    because it dropped the ``(u_heel, plate_top)`` corner and ran a slanted line instead —
    one of the *three* birdsmouths that used to exist (the rafter's own elevation, an
    additive ``seat_cut`` block, and this drawing).
    """
    scene, _ = build_detail(catlin_model, _eave(catlin_model))
    rafters = [n for n in scene.nodes if isinstance(n, Polyline) and n.layer == "S-FRAM"
               and (n.tag or "").startswith("rafter") and "/flange" not in (n.tag or "")]
    assert rafters, "the eave detail should carry a representative rafter"
    notched = [r for r in rafters if len(r.points) == 6]
    assert notched, "rafter should be a notched profile"

    roof = next(r for r in catlin_model.roofs if r.tag == "RF-HOUSE")
    plate_top = roof.bearing_z_m / 0.0254
    for rafter in notched:
        # Its bottom sits *on* the plate over the seat run, rather than a notch-depth clear
        # of it or a notch-depth into it.
        seat = sorted(u for (u, z) in rafter.points if abs(z - plate_top) < 1e-6)
        assert len(seat) == 2, rafter.points
        member = next(m for m in roof.members if m.child_key == rafter.tag)
        assert seat[1] - seat[0] == pytest.approx(member.seat.seat_run_m / 0.0254, abs=1e-3)

    # I-joist rafters carry flange delineation lines.
    flanges = [n for n in scene.nodes if isinstance(n, Polyline)
               and (n.tag or "").endswith("/flange")]
    assert flanges, "I-joist rafter should carry flange lines"


def _sauna_slice(model):
    detail = next((s for s in model.plan.elements_of_kind("Slice")
                   if s.tag == "SL-D-SAUNA"), None)
    assert detail is not None, "catlin should author a sauna room-section detail slice"
    return detail


def test_authored_sauna_detail_draws_room_scale_vocabulary(catlin_model):
    # The authored sauna floor-section routes through build_authored_detail_scene, which
    # layers the sauna liner base + room-scale vocabulary over the plain cut.
    from typehaus.emit.draw.details import build_authored_detail_scene

    scene = build_authored_detail_scene(catlin_model, _sauna_slice(catlin_model))
    tags = _tags(scene)
    # Liner base + slab thermal break.
    assert "detail-component:sauna-baseboard" in tags
    assert "detail-component:thermal-break" in tags
    # Room-scale vocabulary.
    assert "detail-component:sauna-bench" in tags, "independent bench platforms expected"
    assert "detail-component:sauna-heater" not in tags, "heater does not cross this cut"
    assert "detail-component:sauna-floor-slope" in tags, "floor slope to drain expected"
    assert "detail-component:sauna-drop-ceiling" in tags, "hung drop ceiling expected"
    # Everything stays polyline/hatch geometry, never a bare Symbol.
    assert not any(getattr(n, "node", None) == "symbol" for n in scene.nodes)


def test_authored_non_sauna_detail_is_unchanged(catlin_model):
    # A non-sauna authored detail is the plain section cut plus its dimension pass — the
    # sauna overlay self-gates on sauna walls being in the cut, so it never touches others.
    from typehaus.emit.draw.details import build_authored_detail_scene
    from typehaus.emit.draw.section import build_section

    fndn = next(s for s in catlin_model.plan.elements_of_kind("Slice")
                if s.tag == "SL-D-FNDN")
    scene = build_authored_detail_scene(catlin_model, fndn)
    dims = [n for n in scene.nodes if n.layer == "A-ANNO-DIMS"]
    assert {d.text for d in dims if d.node == "dimension"} >= {
        "9'-1 7/16\" fl. to fl.", "8'-0\" fdn wall", "2'-1\" ftg"}
    bare = scene.model_copy(update={"nodes": tuple(
        n for n in scene.nodes if n.layer != "A-ANNO-DIMS")})
    assert bare.to_json() == build_section(catlin_model, fndn).to_json()


def test_sauna_bench_geometry_matches_placed_furniture(catlin_model):
    from typehaus.emit.draw.detail_components import sauna_benches
    from typehaus.quantities import M_PER_IN

    floor = next(s for s in catlin_model.solids if s.tag == "SL-B-FLOOR")
    nodes = sauna_benches(catlin_model, "x", 72 * M_PER_IN)
    for tag, height in (("FURN-B-SAUNA-UPPER", 42), ("FURN-B-SAUNA-LOWER", 24),
                        ("FURN-B-SAUNA-STEP", 12)):
        obj = next(o for o in catlin_model.canvas_objects if o.tag == tag)
        seats = [n for n in nodes if getattr(n, "uid", None) == obj.uid
                 and getattr(n, "tag", None) == "detail-component:sauna-bench"]
        assert seats
        assert max(z for n in seats for _, z in n.points) == pytest.approx(
            obj.body_z0_m / M_PER_IN + height)  # the step stands in the sauna's dish (#148)
        assert obj.body_z0_m <= floor.z1_m + 1e-9


def test_unresolvable_anchor_yields_finding_no_crash(catlin_model):
    wall = catlin_model.walls[0]
    frame = lambda x, y, z: (x, z)  # noqa: E731 - trivial test frame
    point, err = resolve_anchor(catlin_model, frame, wall.uid, "layer:does-not-exist:out")
    assert err is not None
    assert err.check_id == "detail.anchor_unresolved"
    # a valid face still resolves cleanly
    _, ok = resolve_anchor(catlin_model, frame, wall.uid, "top")
    assert ok is None
    # a missing uid degrades to a finding rather than raising
    _, missing = resolve_anchor(catlin_model, frame, "NOPEUID0000", "top")
    assert missing is not None
