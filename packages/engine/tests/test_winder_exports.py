"""The winder flight as every export carries it: IFC, glTF and model.json."""

import ifcopenshell
import pytest
from _winder_house import winder_plan
from shapely.geometry import Polygon

from typehaus.emit.gltf.emitter import emit_gltf_dict
from typehaus.emit.ifc.emitter import emit_ifc
from typehaus.quantities import inch
from typehaus.resolve import resolve
from typehaus.server.model_json_document import model_to_dict


@pytest.fixture(scope="module")
def model():
    return resolve(winder_plan())[0]


def _panels(model):
    return [m for m in model.stairs[0].members if m.category in {"winder", "stair_subdeck"}]


def test_ifc_contains_the_same_oak_and_plywood_prisms(model, tmp_path):
    file = ifcopenshell.open(str(emit_ifc(model, tmp_path / "winder.ifc")))
    products = {product.Name: product for product in file.by_type("IfcProduct") if product.Name}
    assert len([m for m in _panels(model) if m.category == "winder"]) == 3
    for member in _panels(model):
        product = products[f"ST-W/{member.child_key}"]
        body = next(rep for rep in product.Representation.Representations
                    if rep.RepresentationIdentifier == "Body")
        [extrusion] = body.Items
        ring = [tuple(point.Coordinates) for point in extrusion.SweptArea.OuterCurve.Points[:-1]]
        assert Polygon(ring).equals(Polygon(member.plan_outline))
        assert extrusion.Position.Location.Coordinates[2] == pytest.approx(member.z0_m)
        assert extrusion.Depth == pytest.approx(member.z1_m - member.z0_m)
        if member.category == "stair_subdeck":
            assert product.is_a("IfcPlate")


def test_gltf_stair_node_stands_from_the_subfloor_to_the_loft_floor(model):
    """The first box bears on structural subfloor (120 3/4"); the head nosing tops out at the
    loft's finished floor (241 1/2")."""
    gltf, _ = emit_gltf_dict(model, "framed")
    [node] = [n for n in gltf["nodes"] if n.get("name") == "stairs|stair|STWINDER01"]
    bounds = [gltf["accessors"][p["attributes"]["POSITION"]]
              for p in gltf["meshes"][node["mesh"]]["primitives"]]
    assert min(b["min"][1] for b in bounds) == pytest.approx(inch(120.75).meters, abs=1e-5)
    assert max(b["max"][1] for b in bounds) == pytest.approx(inch(241.5).meters, abs=1e-5)


def test_model_json_carries_the_layout_and_the_physical_panels(model):
    [stair] = model_to_dict(model)["stairs"]
    assert (stair["layout"], stair["turn_direction"], stair["winder_count"]) == (
        "right_angle_winder", "left", 3)
    assert stair["run_reversed"] is True and stair["riser_count"] == 16
    assert stair["landing_depth_m"] is None  # a winder turn has no landing to size
    served = {m["key"]: m for m in stair["members"]}
    for member in _panels(model):
        assert served[member.child_key]["plan_outline"] == [list(p) for p in member.plan_outline]
