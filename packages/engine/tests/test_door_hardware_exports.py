"""The IFC accessories and live viewer consume the same resolved opening parts."""
import ifcopenshell
import ifcopenshell.geom
import ifcopenshell.util.element
import pytest

from typehaus.server.model_json_opening_parts import opening_parts_json
from typehaus.server.model_json_mesh import decode_mesh

# Measured: shared house + IFC setup 16.2 s (pytest --durations=10).
pytestmark = pytest.mark.slow


def test_authored_parts_include_two_finishes_and_viewer(catlin_model_ro):
    model = catlin_model_ro
    entry = next(opening for opening in model.openings if opening.tag == "D-M-ENTRY")
    parts = opening_parts_json(model, entry)
    assert {part.get("material_ref") for part in parts if part["key"].startswith("leaf:")} == {
        "door-paint-exterior", "paint-enamel"}
    spec = next(spec for spec in model.plan.library.door_types if spec.tag == entry.type_ref)
    viewer_index = next(index for index, item in enumerate(spec.hardware) if item.role == "viewer")
    viewer = next(part for part in parts if part["key"] == f"hardware:{viewer_index}")
    leaf_bottom = entry.doorway.leaf_bottom_z_m
    assert viewer["meshes"] and not viewer["solids"]
    heights = [point[2] for mesh in viewer["meshes"]
               for point in decode_mesh(mesh)["positions"]]
    assert (min(heights) + max(heights))/2 == pytest.approx(leaf_bottom + 1.524, abs=1e-5)
    assert max(heights) - min(heights) == pytest.approx(.070, abs=1e-5)
    assert any(part["key"] == viewer["key"] + ":optics" for part in parts)
    # Every opening is served, windows too; doorway sections and installation boards are not.
    keys = {part["key"].split(":")[0] for opening in model.openings
            for part in opening_parts_json(model, opening) or ()}
    assert {"frame", "glass", "leaf", "jamb_liner", "stop", "hardware"} <= keys
    assert not keys & {"doorway", "installation"}
    window = next(opening for opening in model.openings if opening.kind == "window")
    assert any(part["key"] == "glass" for part in opening_parts_json(model, window))


def test_ifc_hardware_accessories_have_product_quantity_installation_and_geometry(catlin_ifc_path):
    model = ifcopenshell.open(str(catlin_ifc_path))
    hardware = []
    for accessory in model.by_type("IfcDiscreteAccessory"):
        spec = ifcopenshell.util.element.get_pset(accessory, "TypeHaus_DoorHardware")
        if spec:
            hardware.append((accessory, spec))
    # Nine entry items, eight for each French pair, four each for shop and plant doors,
    # three for the garage service door.
    assert len(hardware) == 44
    for accessory, spec in hardware:
        if spec["Role"] == "closer":
            assert accessory.Representation is None
        else:
            assert accessory.Representation
            assert all(rep.Items for rep in accessory.Representation.Representations)
    viewer = [(accessory, spec) for accessory, spec in hardware if spec["Role"] == "viewer"]
    assert len(viewer) == 1
    accessory, spec = viewer[0]
    assert spec["ProductRef"] == "PROD-DOORSCOPE-DS2000"
    assert spec["HeightAboveLeafBottom"] == pytest.approx(1.524)
    assert "caulk" in spec["Installation"]
    assert spec["Quantity"] == 1
    assert accessory.Representation
    assert accessory.Nests[0].RelatingObject.is_a("IfcDoor")
    shape = ifcopenshell.geom.create_shape(ifcopenshell.geom.settings(), accessory)
    heights = shape.geometry.verts[2::3]
    assert max(heights) - min(heights) == pytest.approx(.070)
    assert len(shape.geometry.faces) > 128 * 3
