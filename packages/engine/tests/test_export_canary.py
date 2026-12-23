"""The default tier's one whole-house export: catlin's permit index, one IFC, one GLB.

Everything finer about these outputs is ``slow`` and runs before a release, so a break in
composing or emitting the house at all has to be caught here.
"""

from __future__ import annotations

from collections import Counter


def test_the_permit_set_composes(catlin_sheet_index):
    numbers = [sheet.number for sheet in catlin_sheet_index("permit")]
    assert len(numbers) == len(set(numbers))
    assert numbers[0] == "G-001"
    # The disciplines every permit set opens with, not a count that moves with the house.
    assert {number[0] for number in numbers} >= set("GCSA")


def test_the_ifc_carries_every_wall_and_opening(catlin_model_ro, catlin_ifc_path):
    import ifcopenshell

    ifc = ifcopenshell.open(str(catlin_ifc_path))
    names = Counter(wall.Name for wall in ifc.by_type("IfcWall"))
    assert not {wall.tag for wall in catlin_model_ro.walls} - set(names)
    assert len(ifc.by_type("IfcDoor")) + len(ifc.by_type("IfcWindow")) >= len(
        [o for o in catlin_model_ro.openings if o.type_ref])
    assert len(ifc.by_type("IfcBuildingStorey")) >= len(catlin_model_ro.plan.storeys)


def test_the_glb_carries_the_house(catlin_model_ro, tmp_path):
    import json
    import struct

    from typehaus.emit.gltf import emit_glb

    data = emit_glb(catlin_model_ro, tmp_path / "catlin.glb").read_bytes()
    assert data[:4] == b"glTF" and struct.unpack_from("<I", data, 8)[0] == len(data)
    doc = json.loads(data[20:20 + struct.unpack_from("<I", data, 12)[0]])
    assert len(doc["meshes"]) >= len(catlin_model_ro.walls)
