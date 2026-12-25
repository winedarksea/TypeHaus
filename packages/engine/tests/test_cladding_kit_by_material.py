"""A metal cladding's trim comes from its material's own kit, never from its finish name."""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from _box_plan import STUD_WALL, WOOD, box_library, box_plan, box_roof, resolved

from typehaus.checks.integrity.cladding_trim_coverage import _panel_joints
from typehaus.library.trim.catalog import PROFILES
from typehaus.model import Layer, LayerFunction, Material, ft, inch
from typehaus.model.cladding_trim import BBD_KIT, CORRUGATED_KIT, PBR_KIT, TrimCondition
from typehaus.resolve import resolve
from typehaus.resolve.cladding_trim import wall_tops
from typehaus.resolve.cladding_trim.openings import is_window_head, opening_trim
from typehaus.resolve.cladding_trim.runs import metal_faces


def _plan(finish, thickness, kit=None, *, roof=False, **layer):
    """The box clad (and roofed) in one metal panel."""
    panel = Material(tag="panel", name="Panel", r_per_inch=0, finish=finish, trim_kit=kit or {})
    skin = Layer(name="skin", material_ref="panel", thickness=thickness,
                 function=LayerFunction.CLADDING, **layer)
    wall = STUD_WALL.model_copy(update={"layers": (*STUD_WALL.layers, skin)})
    deck = wall.model_copy(update={"tag": "ROOF"})
    library = box_library(materials=(WOOD, panel), assemblies=(wall, deck))
    return box_plan(*((box_roof(assembly="ROOF"),) if roof else ()), library=library)


def _clad(*args, **fields):
    return resolved(_plan(*args, **fields))


def test_a_panel_joint_takes_the_kits_profile_or_is_reported() -> None:
    joint = {"panel_joint_elevations": (ft(5),)}
    model = _clad("board-and-batten", inch(0.75), **joint)
    (finding,) = _panel_joints(SimpleNamespace(model=model))
    assert "undetailed" in finding.message and len(finding.element_tags) == 4
    assert not [s for s in model.solids if "-BAND-" in s.tag]

    model = _clad("board-and-batten", inch(0.75),
                  {TrimCondition.HORIZONTAL_JOINT: "BBD_TRANSITION"}, **joint)
    assert not _panel_joints(SimpleNamespace(model=model))
    assert {s.product for s in model.solids if "-BAND-" in s.tag} == {"BBD_TRANSITION"}


@pytest.mark.parametrize("finish, kit, depth", [
    ("standing-seam", None, "1 inch"), ("ribbed-panel", PBR_KIT, "1-1/4 inch"),
    ("board-and-batten", BBD_KIT, "3/4 inch"), ("corrugated", CORRUGATED_KIT, "7/8 inch"),
])
def test_a_layer_that_is_not_the_panels_depth_is_drawn_flat_and_reported(
        finish, kit, depth) -> None:
    model, findings = resolve(_plan(finish, inch(0.5), kit, roof=True))
    wrong = [f for f in findings if f.check_id == "integrity.panel_profile_depth"]
    assert {t for f in wrong for t in f.element_tags} == {"W-1", "W-2", "W-3", "W-4", "RF"}
    assert all("layer skin is 0.5 inch" in f.message and depth in f.message for f in wrong)
    assert all(ly.surface_mesh is None for w in model.walls for ly in w.layers)
    assert not model.roofs[0].layer_surface_meshes


@pytest.mark.parametrize("finish, thickness, default", [
    ("ribbed-panel", inch(1.25), PBR_KIT), ("board-and-batten", inch(0.75), BBD_KIT),
    ("corrugated", inch(0.875), CORRUGATED_KIT),
])
def test_a_window_takes_the_panels_kit_and_a_silent_panel_its_finishs_default(
        finish, thickness, default) -> None:
    sides = (TrimCondition.OPENING_HEAD, TrimCondition.OPENING_JAMB, TrimCondition.OPENING_SILL)

    def picked(kit):
        model = _clad(finish, thickness, kit)
        return [opening_trim(model, model.walls[0], side) for side in sides]

    assert [key for key, _ in picked(None)] == [default[side] for side in sides]
    other = dict(zip(sides, ("BBD_HEAD_TRIM", "CORRUGATED_JAMB", "WINDOW_SILL_CUSTOM"),
                     strict=True))
    assert picked(other) == [(key, PROFILES[key]) for key in other.values()]
    assert is_window_head("BBD_HEAD_TRIM") and not is_window_head("CORRUGATED_JAMB")


def test_a_cut_panel_top_is_filled_where_its_own_closure_goes(monkeypatch) -> None:
    """Behind the sheet or between the ribs is the closure's fact, not the panel's."""
    model = _clad("board-and-batten", inch(0.75))
    face = next(iter(metal_faces(model, {"board-and-batten"})))
    edges = [wall_tops.WallTopEdge(face.wall, None, face, product, TrimCondition.RAKE_TOP,
                                   face.lo, face.hi, face.z1, face.z1)
             for product in ("6460800", "6411499")]
    monkeypatch.setattr(wall_tops, "exposed_wall_top_edges", lambda model: edges)
    wall_tops.resolve_wall_top_closures(model)
    behind, between = (
        min(x * face.n[0] + y * face.n[1] - face.back
            for s in model.solids if s.product == edge.product
            for x, y, _z in s.body_mesh.positions) for edge in edges)
    assert behind == pytest.approx(0.0, abs=1e-6) and between > 1e-4
