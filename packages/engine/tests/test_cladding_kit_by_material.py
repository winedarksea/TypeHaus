"""A metal cladding's trim comes from its material's own kit, never from its finish name."""

from __future__ import annotations

from types import SimpleNamespace

from _box_plan import STUD_WALL, WOOD, box_library, box_plan, resolved

from typehaus.checks.integrity.cladding_trim_coverage import _panel_joints
from typehaus.model import Layer, LayerFunction, Material, ft, inch
from typehaus.model.cladding_trim import TrimCondition


def _clad(finish, thickness, kit=None, **layer):
    """The resolved box clad in one metal panel."""
    panel = Material(tag="panel", name="Panel", r_per_inch=0, finish=finish, trim_kit=kit or {})
    skin = Layer(name="skin", material_ref="panel", thickness=thickness,
                 function=LayerFunction.CLADDING, **layer)
    wall = STUD_WALL.model_copy(update={"layers": (*STUD_WALL.layers, skin)})
    return resolved(box_plan(library=box_library(materials=(WOOD, panel), assemblies=(wall,))))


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
