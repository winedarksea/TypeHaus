"""One resolved stool shape across the live payload, GLB, and IFC."""

from __future__ import annotations

import math
from dataclasses import replace

import pytest
from shapely.geometry import Polygon

from typehaus.emit.gltf.emitter import emit_gltf_dict
from typehaus.emit.gltf.palette import _authored_material_color
from typehaus.resolve.geometry import wall_frame
from typehaus.resolve.geometry_millwork import window_stool_prism, window_stool_ring
from typehaus.resolve.geometry_openings import opening_parts
from typehaus.server.model_json import model_to_dict


def test_stools_fit_their_windows_and_reverse_with_the_wall(catlin_model_ro):
    walls = {wall.tag: wall for wall in catlin_model_ro.walls}
    openings = {opening.tag: opening for opening in catlin_model_ro.openings}
    stools = catlin_model_ro.window_stools
    # 33 wood stools, three quartz and five Corian.
    assert len(stools) == 38
    assert len({stool.uid for stool in stools}) == 38
    for stool in stools:
        opening = openings[stool.window_ref]
        wall = walls[stool.wall_tag]
        prism = window_stool_prism(wall, opening, stool)
        assert prism is not None
        assert prism.z1_m - prism.z0_m == pytest.approx(stool.thickness_m)
        frame = next(part for part in opening_parts(wall, opening, None)
                     if part.key == "frame")
        rail = frame.solids[-1]
        expected_top = (rail.z1_m if stool.sill_rail_m is None
                        else rail.z0_m + stool.sill_rail_m) - stool.sash_overlap_m
        if stool.inward_sash_bottom_m is not None:
            expected_top = min(expected_top, rail.z0_m + stool.inward_sash_bottom_m)
        assert prism.z1_m == pytest.approx(expected_top)
        ring = window_stool_ring(wall, opening, stool)
        assert len(ring) in (8, 12), "the horns stop at the interior wall face"
        # A stone stool's notches wrap the finished return, inset from the RO; a stool past
        # a lined buck steps in at its near face (C1 E7).
        step = (math.dist(ring[4], ring[5]) * math.dist(ring[5], ring[6])
                if len(ring) == 12 else 0.0)
        assert Polygon(ring).area == pytest.approx(
            opening.width_m * stool.depth_m + 2 * stool.horn_m * stool.overhang_m
            - 2 * stool.notch_inset_m * (stool.depth_m - stool.overhang_m) - 2 * step)
        if len(ring) == 12:
            assert math.dist(ring[4], ring[5]) == pytest.approx((0.375 + 0.020) * 0.0254)
        # A fabricated stool's corners are rounded; a milled one stays square.
        assert len(prism.ring) == (len(ring) if not stool.corner_radii_m else 8 + 4 * 6)
        # The stool's back meets the seated frame's interior face (WIN-B-SAUNA was 4 mm off).
        origin, _t, normal, _run = wall_frame(wall)
        across = [(x - origin[0]) * normal[0] + (y - origin[1]) * normal[1]
                  for solid in frame.solids for x, y in solid.ring]
        back = [(x - origin[0]) * normal[0] + (y - origin[1]) * normal[1] for x, y in ring]
        assert min(abs(max(back) - min(across)), abs(min(back) - max(across))) \
            == pytest.approx(0.0, abs=1e-9), stool.tag

    stool = stools[0]
    opening = openings[stool.window_ref]
    wall = walls[stool.wall_tag]
    _origin, _tangent, _normal, wall_length = wall_frame(wall)
    reversed_wall = replace(wall, axis=(wall.axis[1], wall.axis[0]))
    reversed_opening = replace(opening, center_along_m=wall_length - opening.center_along_m)
    original = window_stool_prism(wall, opening, stool)
    reversed_prism = window_stool_prism(reversed_wall, reversed_opening, stool)
    assert original is not None and reversed_prism is not None
    assert {tuple(round(value, 8) for value in point) for point in original.ring} == {
        tuple(round(value, 8) for value in point) for point in reversed_prism.ring}
    assert window_stool_prism(wall, opening, replace(stool, depth_m=None)) is None


@pytest.mark.slow
def test_stool_shape_reaches_the_viewer_and_glb(catlin_model_ro):
    payload = model_to_dict(catlin_model_ro)
    rows = payload["window_stools"]
    assert len(rows) == 38
    # Every stool is eased; the five Corian ones build their eased edge up (2026-10-22).
    built_up = {row["tag"] for row in rows if row["material_ref"] == "solid-surface-fabricated"}
    assert built_up == {"STOOL-WIN-M-BATH2", *(f"STOOL-WIN-S-PLANT{n}" for n in range(1, 5))}
    assert {row["profile"] for row in rows if row["tag"] in built_up} == {"built-up eased"}
    assert {row["profile"] for row in rows if row["tag"] not in built_up} == {"eased"}
    assert {row["material_ref"] for row in rows} == {
        "oak-stool", "quartz-counter", "ash-stool-6q", "locust-stool-5q",
        "cherry-stool-5q", "cedar-sauna-stool", "walnut-stool-5q", "solid-surface-fabricated"}
    material_of = {row["opening_uid"]: row["material_ref"] for row in rows}
    openings = {opening.uid for opening in catlin_model_ro.openings}
    assert all(row["opening_uid"] in openings for row in rows)

    gltf, _blob = emit_gltf_dict(catlin_model_ro)
    # A door's casing is millwork selecting as its opening too; a stool is a window's.
    windows = {o.uid for o in catlin_model_ro.openings if o.kind == "window"}
    nodes = [node for node in gltf["nodes"]
             if node["extras"].get("trade") == "millwork"
             and node["extras"].get("kind") == "opening"
             and node["extras"].get("uid") in windows]
    assert len(nodes) == 38
    assert {node["extras"]["uid"] for node in nodes} == {
        row["opening_uid"] for row in rows}
    oak_material = next(m for m in catlin_model_ro.plan.library.materials if m.tag == "oak-stool")
    oak = _authored_material_color(oak_material)
    for node in nodes:
        mesh = gltf["meshes"][node["mesh"]]
        material = gltf["materials"][mesh["primitives"][0]["material"]]
        color = material["pbrMetallicRoughness"]["baseColorFactor"]
        if material_of[node["extras"]["uid"]] == "oak-stool":
            assert color == pytest.approx(oak)
        else:
            authored = next(m for m in catlin_model_ro.plan.library.materials
                            if m.tag == material_of[node["extras"]["uid"]])
            assert color == pytest.approx(_authored_material_color(authored))


@pytest.mark.slow
def test_stools_export_as_ifc_moldings(catlin_model_ro, catlin_ifc_path):
    import ifcopenshell
    import ifcopenshell.util.element

    from typehaus._meta import PSET_SOURCE
    from typehaus.model.ids import derive_guid

    file = ifcopenshell.open(str(catlin_ifc_path))
    payload = {row["tag"]: row for row in model_to_dict(catlin_model_ro)["window_stools"]}
    stools = {item.Name: item for item in file.by_type("IfcCovering")
              if item.Name.startswith("STOOL-")}
    assert len(stools) == 38
    assert set(stools) == {stool.tag for stool in catlin_model_ro.window_stools}
    for stool in catlin_model_ro.window_stools:
        product = stools[stool.tag]
        assert product.PredefinedType == "MOLDING"
        assert product.GlobalId == derive_guid(catlin_model_ro.plan.project.project_uuid,
                                               stool.uid)
        assert ifcopenshell.util.element.get_psets(product)[PSET_SOURCE]["window_ref"] == (
            stool.window_ref)
        representation = product.Representation.Representations[0].Items[0]
        assert representation.Depth == pytest.approx(stool.thickness_m)
        assert representation.Position.Location.Coordinates[2] == pytest.approx(
            payload[stool.tag]["z0_m"])
        assert len(representation.SweptArea.OuterCurve.Points) == (
            len(payload[stool.tag]["outline"]) + 1)
        assert {tuple(round(value, 8) for value in point.Coordinates)
                for point in representation.SweptArea.OuterCurve.Points[:-1]} == {
                    tuple(round(value, 8) for value in point)
                    for point in payload[stool.tag]["outline"]}
        materials = [relation.RelatingMaterial.Name
                     for relation in file.by_type("IfcRelAssociatesMaterial")
                     if product in relation.RelatedObjects]
        assert materials == [stool.material_ref]


def test_a_stone_stool_notch_seats_on_the_bullnose_return(catlin_model_ro):
    # WIN-M-KITCH's quartz notches wrap the 1/2" return at the bead's 3/4" (not quartz's
    # 3/8"), and the jamb board runs past the stool to its underside. The plant room's
    # Corian stools wrap their own 12 mm frame on the buck, glued square: the material's 1/2".
    inch = 0.0254
    stools = {stool.tag: stool for stool in catlin_model_ro.window_stools}
    kitchen = stools["STOOL-WIN-M-KITCH"]
    # The return rides the buck's membrane face: 3/8" buck + 20 mil inside the framed RO.
    assert kitchen.notch_inset_m == pytest.approx((0.5 + 0.375 + 0.020) * inch)
    assert kitchen.corner_radii_m[3] == kitchen.corner_radii_m[10] == pytest.approx(0.75 * inch)
    plant = stools["STOOL-WIN-S-PLANT1"]
    assert plant.notch_inset_m == pytest.approx((0.472 + 0.375 + 0.020) * inch)
    assert plant.corner_radii_m[3] == pytest.approx(0.5 * inch)
    walls = {wall.tag: wall for wall in catlin_model_ro.walls}
    opening = next(o for o in catlin_model_ro.openings if o.tag == "WIN-M-KITCH")
    prism = window_stool_prism(walls[kitchen.wall_tag], opening, kitchen)
    jambs = [solid for solid in catlin_model_ro.solids
             if solid.host_ref == "WIN-M-KITCH" and solid.category == "window_return"
             and solid.tag.endswith("jamb-left")]
    assert jambs and all(solid.z0_m == pytest.approx(prism.z0_m) for solid in jambs)
