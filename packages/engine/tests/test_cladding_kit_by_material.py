"""A metal cladding's trim comes from its material's own kit, never from its finish name."""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from _box_plan import STUD_WALL, WOOD, box_library, box_plan, box_roof, resolved

from typehaus.checks.integrity.cladding_trim_coverage import (
    _panel_joints,
    cladding_trim_coverage,
)
from typehaus.library.trim.catalog import PROFILES
from typehaus.library.trim.kits import BBD_KIT, CORRUGATED_KIT, PBR_KIT
from typehaus.model import (
    Door,
    DoorType,
    Layer,
    LayerFunction,
    Material,
    Window,
    WindowType,
    from_node,
    ft,
    inch,
)
from typehaus.model.cladding_trim import TrimCondition
from typehaus.resolve import resolve
from typehaus.resolve.cladding_trim import wall_tops
from typehaus.resolve.cladding_trim.openings import is_window_head, opening_trim
from typehaus.resolve.cladding_trim.runs import metal_faces
from typehaus.resolve.metal_skin_profiles import PANEL_PROFILES
from typehaus.takeoff.cladding_trim import cladding_trim_takeoff


def _plan(finish, thickness, kit=None, *, roof=False, elements=(), window_types=(), door_types=(),
          **layer):
    """The box clad (and roofed) in one metal panel."""
    panel = Material(tag="panel", name="Panel", r_per_inch=0, finish=finish, trim_kit=kit or {})
    skin = Layer(name="skin", material_ref="panel", thickness=thickness,
                 function=LayerFunction.CLADDING, **layer)
    wall = STUD_WALL.model_copy(update={"layers": (*STUD_WALL.layers, skin)})
    deck = wall.model_copy(update={"tag": "ROOF"})
    library = box_library(materials=(WOOD, panel), assemblies=(wall, deck),
                          window_types=window_types, door_types=door_types)
    return box_plan(*((box_roof(assembly="ROOF"),) if roof else ()), *elements, library=library)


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


def test_a_roof_panel_drawn_flat_has_no_rib_trim() -> None:
    """Rake turn-ups, ridge closures and eave rib ends all stand on the ribs."""
    def rib_trim(thickness, **kit):
        # Sheathed and flush-edged, so wall and roof read as one skin with a rake turn-up.
        plan = _plan("standing-seam", thickness,
                     elements=(box_roof(assembly="ROOF", overhang=ft(0)),))
        ply = Layer(name="ply", material_ref=WOOD.tag, thickness=inch(0.5),
                    function=LayerFunction.SHEATHING)
        library = plan.library.model_copy(update={
            "materials": (WOOD, plan.library.material("panel").model_copy(update=kit)),
            "assemblies": tuple(a.model_copy(update={"layers": (*a.layers[:-1], ply, a.layers[-1])})
                                for a in plan.library.assemblies)})
        model, _ = resolve(plan.model_copy(update={"library": library}))
        members = model.roofs[0].members
        return ([m for m in members if "-panel-rake-" in m.child_key],
                [m for m in members if m.category == "ridge_closure"], model.eave_sealing_runs,
                [row for row in cladding_trim_takeoff(model) if row["part"] == "58603XX"])

    image_ii = {"roof_edge_trim_kit": "IMAGE_II",
                "roof_ridge_trim_profile": "IMAGE_II_RIDGE_COVER"}
    assert rib_trim(inch(1))[0]
    assert all(rib_trim(inch(1), **image_ii)[1:])
    for kit in ({}, image_ii):
        assert rib_trim(inch(0.5), **kit) == ([], [], [], [])


def test_a_window_takes_the_panels_kit_and_a_silent_kit_is_reported() -> None:
    sides = (TrimCondition.OPENING_HEAD, TrimCondition.OPENING_JAMB, TrimCondition.OPENING_SILL)

    def picked(kit):
        model = _clad("ribbed-panel", inch(1.25), kit)
        return [opening_trim(model, model.walls[0], side) for side in sides]

    assert picked(None) == [None] * 3
    other = dict(zip(sides, ("BBD_HEAD_TRIM", "CORRUGATED_JAMB", "WINDOW_SILL_CUSTOM"),
                     strict=True))
    assert picked(other) == [(key, PROFILES[key]) for key in other.values()]
    assert is_window_head("BBD_HEAD_TRIM") and not is_window_head("CORRUGATED_JAMB")


def test_a_panel_with_no_kit_is_drawn_bare_and_reported_once() -> None:
    """No maker's part stands in for one the house has not named (decision #214)."""
    window = Window(uid="WN00000001", tag="WIN-1", host="W-1", type_ref="WT",
                    position=from_node("N-1", ft(5)), sill_height=ft(3))
    types = (WindowType(tag="WT", width=ft(3), height=ft(4)),)

    def graded(kit):
        model = resolved(_plan("ribbed-panel", inch(1.25), kit, elements=(window,),
                               window_types=types))
        report = cladding_trim_coverage(SimpleNamespace(model=model))
        return model, [f for f in report if "trim_kit names no part" in f.message]

    model, (finding,) = graded(None)
    assert finding.result.name == "UNKNOWN" and "PBR_KIT" in finding.message
    for condition in ("base", "outside_corner", "opening_head", "opening_jamb", "opening_sill",
                      "panel_end"):
        assert condition in finding.message
    assert not [s for s in model.solids if s.category == "cladding_trim"]
    assert not cladding_trim_takeoff(model)

    def drawn(model):
        return {s.product for s in model.solids if s.host_ref == "WIN-1" and s.product}

    model, gaps = graded(PBR_KIT)
    assert not gaps
    assert drawn(model) == {"OPENING_HEAD", "PBR_WINDOW_JAMB", "WINDOW_SILL_CUSTOM"}
    model, gaps = graded({**PBR_KIT, TrimCondition.OPENING_HEAD: "BBD_HEAD_TRIM",
                          TrimCondition.OPENING_JAMB: "WINDOW_JAMB_CUSTOM"})
    assert not gaps
    assert drawn(model) == {"BBD_HEAD_TRIM", "WINDOW_JAMB_CUSTOM", "WINDOW_SILL_CUSTOM"}


def test_a_kit_silent_at_doors_is_advice_that_names_the_kit() -> None:
    door = Door(uid="DR00000001", tag="D-1", host="W-1", type_ref="DT",
                position=from_node("N-1", ft(5)))

    def advice(kit):
        model = resolved(_plan("ribbed-panel", inch(1.25), kit, elements=(door,),
                               door_types=(DoorType(tag="DT", width=ft(3), height=ft(7)),)))
        return [f for f in cladding_trim_coverage(SimpleNamespace(model=model))
                if "at a door" in f.message]

    silent = {k: v for k, v in PBR_KIT.items()
              if k not in (TrimCondition.DOOR_HEAD, TrimCondition.DOOR_JAMB)}
    (finding,) = advice(silent)
    assert finding.result.name == "ADVISORY" and finding.element_tags == ("D-1",)
    assert "panel's trim_kit names no part for door_head, door_jamb" in finding.message
    assert not advice(PBR_KIT)


@pytest.mark.parametrize("kit", [PBR_KIT, BBD_KIT, CORRUGATED_KIT])
def test_every_metal_kit_names_a_part_for_rakes_and_doors(kit) -> None:
    assert {TrimCondition.RAKE_TOP, TrimCondition.DOOR_HEAD, TrimCondition.DOOR_JAMB} <= set(kit)


@pytest.mark.parametrize("finish, thickness", [("corrugated", inch(0.875)), (None, inch(0.5))])
def test_a_kit_of_parts_the_catalog_lacks_builds_and_is_reported(finish, thickness) -> None:
    window = Window(uid="WN00000001", tag="WIN-1", host="W-1", type_ref="WT",
                    position=from_node("N-1", ft(5)), sill_height=ft(3))
    kit = {condition: "ELSEWHERE-1" for condition in TrimCondition}
    model = resolved(_plan(finish, thickness, kit, roof=True, elements=(window,),
                           window_types=(WindowType(tag="WT", width=ft(3), height=ft(4)),)))
    report = cladding_trim_coverage(SimpleNamespace(model=model))
    (finding,) = [f for f in report if "ELSEWHERE-1" in f.message]
    assert finding.result.name == "UNKNOWN" and "panel's trim_kit" in finding.message
    assert all(f"for {condition.value}" in finding.message for condition in TrimCondition)
    assert not [s for s in model.solids if s.category == "cladding_trim"]
    assert not [row for row in cladding_trim_takeoff(model) if row["part"] == "ELSEWHERE-1"]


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


def test_the_outside_closure_fills_a_sloped_rib_flank() -> None:
    """PBR's flanks slope: the void beside a rib is a wedge, open only at the 1 in crown."""
    skin = PANEL_PROFILES["ribbed-panel"]
    pitch = skin.pitch_m
    mesh = wall_tops._closure_mesh(0.0, 0.0, pitch, 3.0, 3.0, (1.0, 0.0), (0.0, 1.0), 0.0,
                                   skin.section_points_m, pitch, outer=skin.depth_m)
    stations = [p[0] for p in mesh.positions]
    crown = 0.5 * 0.0254
    assert min(stations) == pytest.approx(crown) and max(stations) == pytest.approx(pitch - crown)
