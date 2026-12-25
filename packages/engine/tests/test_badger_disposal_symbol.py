"""Disposal fittings must export as valid solids, including the curved elbow."""

import numpy as np
import pytest
import trimesh

from typehaus.model import ApplianceType, DrainTrapSetout, Library, ModelRepresentation, inch
from typehaus.model.placeable_symbols import model_parts


@pytest.mark.parametrize("size", [(0.1603375, 0.1603375, 0.2921), (0.3, 0.1, 0.04)])
@pytest.mark.parametrize("symbol", ["insinkerator-badger-5", "badger-5-with-dearborn-p9703wbg"])
def test_disposal_curved_parts_are_closed_outward_solids(size, symbol):
    parts = model_parts(symbol, *size)
    triangle_count = 0
    for part in parts:
        if "mesh" not in part:
            continue
        mesh = part["mesh"]
        solid = trimesh.Trimesh(vertices=mesh["positions"], faces=mesh["triangles"])
        assert solid.is_watertight
        assert solid.is_winding_consistent
        assert solid.volume > 0
        normals = np.asarray(mesh["normals"])
        assert np.linalg.norm(normals, axis=1) == pytest.approx(1)
        corners = np.asarray(mesh["positions"])[np.asarray(mesh["triangles"])]
        face_normals = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
        assert np.all(np.sum(face_normals * normals[np.asarray(mesh["triangles"])[:, 0]],
                             axis=1) > 0)
        triangle_count += len(mesh["triangles"])
    assert triangle_count < 7000


def test_the_trap_outlet_follows_the_houses_set_out():
    size = (0.1603375, 0.1603375, 0.2921)

    def outlet_top(setout):
        parts = model_parts("badger-5-with-dearborn-p9703wbg", *size, drain_trap=setout)
        nut = [p for p in parts if p.get("role") == "trap:dearborn-p9703wbg"][-1]
        return nut["center"][2]

    def setout(floor):
        return DrainTrapSetout(arm_start_above_storey=inch(17), floor_buildup=floor,
                               body_base_above_floor=inch(13))

    assert outlet_top(setout(inch(1))) == pytest.approx(inch(3).meters)
    assert outlet_top(setout(inch(0.5))) == pytest.approx(inch(3.5).meters)
    assert 0 < outlet_top(None) < inch(3).meters


def test_a_trap_outlet_lower_than_the_trap_makes_up_is_refused_on_load():
    def library(base):
        return Library(appliance_types=(ApplianceType(
            tag="DISPOSER", name="Disposer", footprint=(inch(6), inch(6)), height=inch(11.5),
            model_representation=ModelRepresentation(symbol="badger-5-with-dearborn-p9703wbg"),
            drain_trap=DrainTrapSetout(arm_start_above_storey=inch(17), floor_buildup=inch(1),
                                       body_base_above_floor=base)),))

    assert library(inch(13)).appliance_types
    with pytest.raises(ValueError, match="DISPOSER.drain_trap puts the trap outlet"):
        library(inch(15.9))
