"""Catalog outlines, independent reveal hosts and installed-height regressions."""

from dataclasses import replace

import pytest
from shapely.geometry import Point, Polygon

from typehaus import ExteriorDoorCatalogInstallation, inch
from typehaus.library.exterior_doors import SILL_PARTS_SURESILL_ENDURA
from typehaus.resolve.doorway import doorway_json
from typehaus.resolve.doorway_heights import installed_threshold_elevation
from typehaus.resolve.exterior_door_boundary import (
    ExteriorDoorBoundaryError,
    exterior_door_boundary,
)
from typehaus.resolve.exterior_door_catalog import unsourced_parts
from typehaus.resolve.exterior_door_support import (
    cantilever_support_report,
    foam_bed_support_report,
)
from typehaus.resolve.geometry import opening_center, wall_frame
from typehaus.resolve.geometry_walls import layer_solids


def _catalog(**changes):
    fields = dict(
        source_url="https://example.test/dimensioned-section",
        source_drawing="test section",
        sill_outline_m=((0, 0), (0.1, 0), (0.1, 0.03), (0, 0.04)),
        support_kind="timber_outriggers",
        support_ref="floor", frame_material_ref="wood",
        head_material_ref="aluminum", transition_material_ref="rubber",
    )
    return ExteriorDoorCatalogInstallation(**(fields | changes))


def test_capacities_need_evidence_and_schematic_cannot_overlay_catalog():
    with pytest.raises(ValueError, match="evidence"):
        _catalog(support_connection_capacity_lb=500)
    with pytest.raises(ValueError, match="positive"):
        _catalog(pan_height=inch(0))
    with pytest.raises(ValueError, match="outline"):
        _catalog(sill_outline_m=())
    with pytest.raises(ValueError, match="reference, source"):
        _catalog(sill_extender_depth=inch(1.1875))


def test_a_door_that_names_no_products_claims_none():
    bare = _catalog(independent_landing_flashing=True)
    assert unsourced_parts(bare) == (
        "sill pan", "approach board", "head flashing", "end transition", "bolt receiver")
    assert unsourced_parts(
        _catalog(independent_landing_flashing=True, **SILL_PARTS_SURESILL_ENDURA)) == ()


def test_member_pass_does_not_verify_missing_connection():
    result = cantilever_support_report(_catalog(), 0.2, 0.25)
    assert result["member_status"] == "PASS"
    assert result["connection_status"] == "UNKNOWN"
    assert result["connection_dcr"] is None
    overloaded = _catalog(concentrated_load_lb=30_000)
    assert cantilever_support_report(overloaded, 0.2, 0.25)["member_status"] == "FAIL"


@pytest.mark.parametrize(("steel", "words"), [
    ({}, "one #4 top bar per strip; 2 inch cover"),
    ({"reinforcement_area_in2": 0.62, "reinforcement_diameter": inch(0.625),
      "concrete_cover": inch(1.5)}, "2 #5 top bars per strip; 1.5 inch cover"),
])
def test_a_concrete_support_reports_the_steel_it_was_graded_with(steel, words):
    result = cantilever_support_report(_catalog(support_kind="concrete_cantilever", **steel), 0.2, 0.25)
    assert result["reinforcement"] == words


def test_a_foam_bed_grades_bearing_and_owes_no_connection():
    """notes/french_door_catalog_installation.md §6, by hand: 300 / 5.5² + 70 / 144 psf
    = 10.403 psi against 40 / 3 = 13.333 psi."""
    result = foam_bed_support_report(_catalog(
        support_kind="foam_bed", foam_rated_psi=40.0, approach_board_width=inch(5.5)))
    assert result["bearing_psi"] == pytest.approx(10.403, abs=1e-3)
    assert result["allowable_psi"] == pytest.approx(13.333, abs=1e-3)
    assert result["bearing_dcr"] == pytest.approx(0.780, abs=1e-3)
    assert (result["member_status"], result["connection_status"]) == ("PASS", "NOT_APPLICABLE")
    profiled = _catalog(support_kind="foam_bed", foam_rated_psi=40.0,
                        approach_profiled_underside=True)
    assert foam_bed_support_report(profiled)["member_status"] == "UNKNOWN"
    soft = _catalog(support_kind="foam_bed", foam_rated_psi=15.0, approach_board_width=inch(5.5))
    assert foam_bed_support_report(soft)["member_status"] == "FAIL"  # 10.4 > 15 / 3
    with pytest.raises(ValueError, match="rated compressive"):
        _catalog(support_kind="foam_bed")


def test_known_inadequate_connection_fails():
    result = cantilever_support_report(
        _catalog(support_connection_capacity_lb=10, support_connection_source="test capacity"),
        0.2,
        0.25,
    )
    assert result["connection_status"] == "FAIL"
    assert result["connection_dcr"] > 1


@pytest.mark.parametrize("tag", ("D-B-SUNKEN", "D-S-BALCONY"))
def test_catalog_installation_keeps_evidence_separate(catlin_model_ro, tag):
    model = catlin_model_ro
    opening = next(o for o in model.openings if o.tag == tag)
    wall = model.wall(opening.host_wall)
    assembly = opening.doorway
    placement = assembly.exterior_placement
    assert placement.sill_design_status == "CATALOG_DESIGN"
    assert placement.factory_depth_documented
    assert assembly.supplier_status == "PENDING"
    # D-B-SUNKEN's tread nose runs 4.9" past the rim slab onto TB-SG-E1's bare top.
    assert assembly.fit_status == ("FAIL" if tag == "D-B-SUNKEN" else "UNKNOWN")
    if tag == "D-B-SUNKEN":
        assert placement.installation_report["seat_interference_status"] == "PASS"
        # The XMN5 extender is dropped (owner, 2026-11-01): the recess alone clears the seat.
        assert placement.specification.catalog_installation.sill_extender_ref is None
    else:
        assert assembly.fit_status == "UNKNOWN"
        assert not assembly.conflicts
    # The LP court door is trimmed like D-M-PORCH since 2026-11-24: Captivate wrapped in dark metal.
    wrap = "metal-dark-exterior" if tag == "D-B-SUNKEN" else None
    assert placement.specification.exterior_wrap_material_ref == wrap
    assert all(
        b.material_ref == placement.specification.exterior_material_ref
        for b in placement.boards
        if b.name.startswith("exterior") and "door_trim_" not in b.name
    )
    names = {s.name for s in placement.sections}
    assert "catalog-sill-outline" in names
    # The study's XXXXW extender is the approach (2026-11-13); the sunken door has none.
    assert any(n.startswith("catalog-sill-extender") for n in names) == (tag == "D-S-BALCONY")
    if tag == "D-B-SUNKEN":
        from typehaus.takeoff.doors import door_installation_rows

        assert not [row for row in door_installation_rows(model)
                    if row["kind"] == "exterior door sill accessory" and tag in row["tags"]]
        from typehaus.takeoff.openings import opening_takeoff

        schedule_rows = opening_takeoff(model)
        clearance_rows = [row for row in schedule_rows if any(
            tag == "AO-B-SUNKEN-TREAD-BED" for tag in row["tags"]
        )]
        assert len(clearance_rows) == 1
        assert all(not row["framing_required"] for row in clearance_rows)
    assert "approach-walking-plate" not in names
    assert all(Polygon(s.polygon_m).is_valid for s in placement.sections)
    report = placement.installation_report
    # The sunken-garden door's tread lies on its foam (owner, 2026-11-03): no root connection.
    # The study's extender rests on the girt course, whose screws are graded (2026-11-14).
    assert report["support"]["connection_status"] == ("NOT_APPLICABLE" if tag == "D-B-SUNKEN"
                                                      else "PASS")
    # The study's PASS is its end-seated sill beam's (2026-11-17).
    assert report["support"]["member_status"] == "PASS"
    assert report["approach_slope"] == pytest.approx(1 / 48)
    if tag == "D-S-BALCONY":
        assert report["drainage_clearance_in"] > 0
    # Endura's 1-3/8" minimum hole, from the cap top at the hole, stays in the ~1.41" sill body
    # to within the outline's 0.1" digitising accuracy: a pass, no hold.
    assert report["receiver_substrate_left_in"] == pytest.approx(
        0.0437 if tag == "D-B-SUNKEN" else 0.0382, abs=1e-3)
    assert not any("receiver" in m for m in (*assembly.unknown, *assembly.conflicts))
    if tag == "D-S-BALCONY":
        assert report["minimum_movement_gap_in"] > 0
    assert report["minimum_flashing_overlap_in"] > 0
    height, basis = installed_threshold_elevation(opening, wall)
    assert height > assembly.rough_opening_z_m
    assert height == placement.threshold_upper_z_m
    assert "tolerance" in basis
    assert report["crest_above_interior_in"] + 0.25 <= 7.75
    assert report["crest_above_exterior_in"] + 0.25 <= 7.75
    serialized = doorway_json(assembly)
    assert serialized["exterior_placement"]["installation_report"] == report


def test_nominal_unit_and_rough_opening_are_independent(catlin_plan):
    product = next(t for t in catlin_plan.library.door_types if t.tag == "DT-EXT-FRENCH60-CATALOG")
    dimensions, ro = product.catalog_dimensions, product.rough_opening
    assert product.width.meters < dimensions.unit_width.meters < ro.width.meters
    assert product.height.meters < dimensions.unit_height.meters < ro.height.meters
    main = catlin_plan.by_tag("D-M-PORCH")
    assert main.type_ref == "DT-EXT-FRENCH60"


def test_sunken_door_reveal_reference_and_concrete_seat_are_real(catlin_model_ro):
    model = catlin_model_ro
    door = next(o for o in model.openings if o.tag == "D-B-SUNKEN")
    wall = model.wall(door.host_wall)
    face, sign = exterior_door_boundary(model, wall, door)
    assert sign == door.doorway.exterior_placement.outward_sign
    # The LP panel's face, under its zero-depth coat (brick's was the wythe's, past the wall).
    origin, _, normal, _ = wall_frame(wall)
    panel = next(ly for ly in wall.depth_layers() if ly.name == "cladding")
    outer = max(sign * sum((p[i] - origin[i]) * normal[i] for i in (0, 1)) for p in panel.polygon)
    assert sign * face == pytest.approx(outer, abs=1e-6)
    assert all(f is not None for f in door.doorway.adjacent_floors)
    notch = next(o for o in model.openings if o.tag == "AO-B-SUNKEN-SEAT")
    curb = model.wall(notch.host_wall)
    assert notch.width_m == door.width_m
    assert curb.base_ref_z_m + notch.sill_m == pytest.approx(door.doorway.rough_opening_z_m)
    layer = next(layer for layer in curb.depth_layers() if layer.function == "structure")
    pieces = layer_solids(curb, layer.polygon, [notch], layer_name=layer.name)
    center = opening_center(curb, notch)
    notch_z = curb.base_ref_z_m + notch.sill_m
    assert not any(
        s.z1_m > notch_z + 1e-6 and Polygon(s.ring).contains(Point(center)) for s in pieces
    )
    approach_recess = next(
        o for o in model.openings if o.tag == "AO-B-SUNKEN-TREAD-BED"
    )
    host = model.wall(approach_recess.host_wall)
    assert approach_recess.depth_from == "exterior"
    assert not approach_recess.framing_required
    assert not any(m.opening_tag == approach_recess.tag for m in host.members)
    assert approach_recess.depth_m == pytest.approx(
        host.layer_depth_m("concrete", "exterior")
    )
    assert approach_recess.width_m == door.width_m
    assert approach_recess.center_along_m == pytest.approx(door.center_along_m)


def test_invalid_explicit_reveal_does_not_fall_back_to_host(catlin_model_ro):
    model = catlin_model_ro
    opening = next(o for o in model.openings if o.tag == "D-B-SUNKEN")
    wall = model.wall(opening.host_wall)
    spec = opening.doorway.exterior_placement.specification.model_copy(
        update={"exterior_opening_ref": "DOES-NOT-EXIST"}
    )
    with pytest.raises(ExteriorDoorBoundaryError, match="does not resolve"):
        exterior_door_boundary(model, wall, opening, spec)


def test_mirrored_reveal_uses_host_coordinates(catlin_model_ro):
    model = catlin_model_ro
    opening = next(o for o in model.openings if o.tag == "D-B-SUNKEN")
    wall = model.wall(opening.host_wall)
    face, sign = exterior_door_boundary(model, wall, opening)
    _, _, _, run = wall_frame(wall)
    mirrored_wall = replace(wall, axis=wall.axis[::-1])
    mirrored_door = replace(opening, center_along_m=run - opening.center_along_m)
    other_face, other_sign = exterior_door_boundary(
        model, mirrored_wall, mirrored_door, opening.doorway.exterior_placement.specification
    )
    assert other_sign == -sign
    # The reversed origin lies on the same wall axis, so normal offsets simply reverse.
    assert other_face == pytest.approx(-face)


def test_selected_undocumented_sill_cannot_get_rough_sill_height(catlin_model_ro):
    opening = next(o for o in catlin_model_ro.openings if o.tag == "D-B-SUNKEN")
    without_geometry = replace(opening, doorway=replace(opening.doorway, exterior_placement=None))
    height, _ = installed_threshold_elevation(
        without_geometry, catlin_model_ro.wall(opening.host_wall)
    )
    assert height is None


def test_full_width_cross_bearer_cannot_block_apron(catlin_model_ro):
    from typehaus.resolve.exterior_door_catalog_fit import catalog_drainage_conflicts

    opening = next(o for o in catlin_model_ro.openings if o.tag == "D-S-BALCONY")
    placement = opening.doorway.exterior_placement
    assert catalog_drainage_conflicts(placement) == ()
    apron = next(s for s in placement.sections if s.name == "impermeable-pan-apron")
    blocker = replace(apron, name="approach-cross-bearer-obstruction", material_ref="kdat")
    changed = replace(placement, sections=(*placement.sections, blocker))
    assert "blocks" in catalog_drainage_conflicts(changed)[0]


def test_receiver_and_movement_conflicts_are_measured(catlin_model_ro):
    from typehaus.resolve.exterior_door_catalog import add_catalog_installation

    model = catlin_model_ro
    opening = next(o for o in model.openings if o.tag == "D-S-BALCONY")
    wall = model.wall(opening.host_wall)
    original = opening.doorway.exterior_placement
    catalog = original.specification.catalog_installation.model_copy(
        update={"receiver_depth": inch(2), "movement_horizontal": inch(1.25)}
    )
    specification = original.specification.model_copy(update={"catalog_installation": catalog})
    assembly = replace(
        opening.doorway, exterior_placement=replace(original, specification=specification)
    )
    clad, _ = exterior_door_boundary(model, wall, opening, specification)
    changed = add_catalog_installation(model, wall, opening, assembly, clad)
    assert any("receiver drilling" in message for message in changed.conflicts)
    assert any("movement closes" in message for message in changed.conflicts)


# The tread's bed recesses are what clear it. The check reads every solid near the door, not
# only the walls the installation names — how the old AridDek approach was found inside the
# beam. A neighbour's STRUCTURE (or a named wall) is a conflict; a neighbour's foam skin is a
# field cut, reported as coordination.
# The veneer beam's two cases read variant `court-face-brick`; the LP default has no beam.
@pytest.mark.parametrize(("variant", "recess", "board_in", "clash", "hard"), [
    ("catlin_model_ro", "AO-B-SUNKEN-TREAD-BED", 5.5, "W-B-S3/xps-a", True),
    ("catlin_brick_model_ro", "AO-SG-BRKBM-TREAD-BED", 5.5, "W-SG-BRKBM/xps-break", False),
    ("catlin_brick_model_ro", None, 8.0, "W-SG-BRKBM/concrete", True),
])
def test_sunken_door_clearance_requires_the_recess(request, variant, recess, board_in, clash, hard):
    from typehaus.resolve.exterior_door_catalog_fit import catalog_section_clashes
    from typehaus.resolve.exterior_door_catalog_layout import catalog_installation_layout
    from typehaus.resolve.exterior_door_catalog_parts import catalog_sill_sections

    model = request.getfixturevalue(variant)
    opening = next(o for o in model.openings if o.tag == "D-B-SUNKEN")
    wall = model.wall(opening.host_wall)
    placement = opening.doorway.exterior_placement
    assert catalog_section_clashes(model, wall, opening, placement) == ((), ())
    spec = placement.specification.catalog_installation.model_copy(
        update={"approach_board_width": inch(board_in)})
    installation = placement.specification.model_copy(update={"catalog_installation": spec})
    placement = replace(placement, specification=installation)
    model = replace(model, openings=[o for o in model.openings if o.tag != recess])
    assembly = replace(opening.doorway, exterior_placement=placement)
    clad, _ = exterior_door_boundary(model, wall, opening, installation)
    layout = catalog_installation_layout(model, wall, opening, assembly, clad)
    placement = replace(placement, sections=catalog_sill_sections(
        spec, installation, placement, opening, layout))
    conflicts, coordination = catalog_section_clashes(model, wall, opening, placement)
    found = conflicts if hard else coordination
    assert f"approach-tread intersects remaining {clash}" in found


def test_flashing_selection_and_dimensions_are_independent_of_support(catlin_model_ro):
    from typehaus.resolve.exterior_door_catalog_flashing import catalog_flashing_sections

    model = catlin_model_ro
    opening = next(o for o in model.openings if o.tag == "D-S-BALCONY")
    original = opening.doorway.exterior_placement
    clad, _ = exterior_door_boundary(model, model.wall(opening.host_wall), opening)

    def sections(**changes):
        catalog = original.specification.catalog_installation.model_copy(update=changes)
        placement = replace(original, specification=original.specification.model_copy(
            update={"catalog_installation": catalog}))
        return catalog_flashing_sections(placement, opening, opening.doorway, clad)

    assert any(s.name == "flashing-end-house-adapter--1"
               for s in sections(support_kind="concrete_cantilever"))
    # D-S-BALCONY takes no stock head flashing since 2026-11-18 (the kit's head drip only).
    assert len(sections(stock_head_flashing=True, independent_landing_flashing=False)) == 4
    without_head = sections()
    assert not any(s.name.startswith("stock-head-flashing-") for s in without_head)
    assert any(s.name.startswith("flashing-end-") for s in without_head)

    modified = sections(stock_head_flashing=True, head_cap_depth=inch(2),
                        transition_strip_width=inch(8),
                        head_source_url="https://example.test/head", transition_sheet_thickness=inch(.04))
    cap = next(s for s in modified if s.name == "stock-head-flashing-cap-envelope")
    assert Polygon(cap.polygon_m).bounds[2] - Polygon(cap.polygon_m).bounds[0] == pytest.approx(.0508)
    assert cap.source_url == "https://example.test/head"
    corner = next(s for s in modified if s.name == "flashing-end-silicone-corner-envelope--1")
    assert corner.span_m == pytest.approx(.2032)
    assert abs(corner.polygon_m[-1][1] - corner.polygon_m[0][1]) == pytest.approx(.001016)
    # The module returns its own sections; the resolved session fixture stays untouched.
    assert original.sections == opening.doorway.exterior_placement.sections


def test_schematic_and_catalog_must_be_selected_exclusively():
    from typehaus import ExteriorDoorInstallation, ExteriorDoorSillDesign

    schematic = ExteriorDoorSillDesign(
        source_url="https://example.test/envelope", source_drawing="test",
        threshold_depth=inch(4.5625), threshold_height=inch(1.5), cap_depth=inch(2))
    with pytest.raises(ValueError, match="catalog installation replaces"):
        ExteriorDoorInstallation(interior_material_ref="wood", sill_design=schematic,
                                 catalog_installation=_catalog())


def test_catalog_trim_layout_is_derived_across_doors(catlin_model_ro, catlin_brick_model_ro):
    from typehaus.takeoff.door_trim_layout import TrimSheetStock, door_trim_sheet_layouts

    sheet = TrimSheetStock("selected sheet", "finish", .75, 48, 96, .125)
    fascia = TrimSheetStock("Trex fascia", "finish", .56, 7.25, 144, .125)
    stock = {"captivate-sheet": sheet, "trex-tide-pool-fascia": fascia}
    # The LP court door is cased in Captivate like the balcony's (2026-11-24).
    layouts = door_trim_sheet_layouts(catlin_model_ro, stock)
    doors = {s["material"]: {p["door"] for p in s["pieces"]} for s in layouts}
    assert doors == {"captivate-sheet": {"D-B-SUNKEN", "D-S-BALCONY"}}
    # Under brick its two 81.9" jambs and 63.3" head share no 12' fascia board: three boards.
    brick = door_trim_sheet_layouts(catlin_brick_model_ro, stock)
    assert {s["material"]: {p["door"] for p in s["pieces"]} for s in brick} == {
        "captivate-sheet": {"D-S-BALCONY"}, "trex-tide-pool-fascia": {"D-B-SUNKEN"}}
    assert sum(1 for s in brick if s["material"] == "trex-tide-pool-fascia") == 3
    assert all(s["used_width_in"] <= s["sheet_width_in"]
               and s["maximum_length_in"] <= s["sheet_length_in"] for s in (*layouts, *brick))


def test_sunken_door_lp_trim_is_captivate_cased_and_metal_wrapped(catlin_model_ro):
    door = next(o for o in catlin_model_ro.openings if o.tag == "D-B-SUNKEN")
    boards = {b.name: b.material_ref for b in door.doorway.exterior_placement.boards}
    for part in ("exterior-casing-jamb--1", "exterior-casing-jamb-1", "exterior-casing-head",
                 "exterior-return-head"):
        assert boards[part] == "captivate-sheet", part
        assert boards[f"{part}-door_trim_wrap"] == "metal-dark-exterior", part


def test_sunken_door_brick_trim_and_crown_clearance(catlin_brick_model_ro):
    from typehaus.resolve.geometry_door_products import finish_faces

    model = catlin_brick_model_ro
    door = next(o for o in model.openings if o.tag == "D-B-SUNKEN")
    reveal = next(o for o in model.openings if o.tag == "AO-B-BRICK-DOOR")
    wall = model.wall(door.host_wall)
    placement = door.doorway.exterior_placement
    assert not any("exterior-casing" in b.name for b in placement.boards)
    # The box sides cross the cavity to the brick's back (exterior_return_to_reveal_back).
    assert finish_faces(wall) is not None
    brick = next(ly for ly in model.wall(reveal.host_wall).depth_layers()
                 if ly.function == "structure")
    origin, _, normal, _ = wall_frame(wall)
    back = min(placement.outward_sign * sum((p[i] - origin[i]) * normal[i] for i in (0, 1))
               for p in brick.polygon)
    returns = [b for b in placement.boards if b.name.startswith("exterior-return")]
    assert len(returns) == 3
    for board in returns:
        assert placement.outward_sign * board.normal_m + board.depth_m / 2 == pytest.approx(back)
    crown = model.wall(reveal.host_wall).base_ref_z_m + reveal.sill_m + reveal.height_m
    head = wall.base_ref_z_m + door.sill_m + door.height_m
    assert crown < head
    assert placement.installation_report["centreline_reveal_clear_height_in"] >= 78
    assert all(b.z_m - b.height_m / 2 == pytest.approx(door.doorway.jamb_bottom_z_m)
               for b in returns if "jamb" in b.name)


def test_sheltered_sunken_arch_has_no_stock_head_flashing(catlin_model_ro):
    opening = next(o for o in catlin_model_ro.openings if o.tag == "D-B-SUNKEN")
    placement = opening.doorway.exterior_placement
    assert not placement.specification.catalog_installation.stock_head_flashing
    assert not any(s.name.startswith("stock-head-flashing-") for s in placement.sections)
    assert not any("head flashing" in message for message in opening.doorway.unknown)


def test_a_bed_face_coating_states_its_thickness():
    stated = dict(support_kind="foam_bed", foam_rated_psi=40.0,
                  bed_face_coating_material_ref="coat")
    with pytest.raises(ValueError, match="positive thickness"):
        _catalog(**stated)
    assert _catalog(**stated, bed_face_coating_thickness=inch(0.125))
