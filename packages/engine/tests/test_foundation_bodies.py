"""A pour or a block wall is read off ``Material.mineral_body``, whatever its tag."""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from _box_plan import STUD_WALL, WOOD, box_library, box_plan, box_shell, box_storey, resolved

from typehaus.checks.code.mn_residential.foundation_protection import foundation_anchorage
from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG as CONFIG
from typehaus.joints.posts import bears_on_concrete
from typehaus.library import GENERIC_CONSTRUCTION_RULES
from typehaus.library.materials import ALL_MATERIALS
from typehaus.model import (
    Assembly,
    FoundationWall,
    Layer,
    LayerFunction,
    Material,
    Pad,
    Post,
    ft,
    inch,
    pt,
)
from typehaus.resolve.construction_assemblies import takes_sill
from typehaus.takeoff.anchors import mudsill_anchor_rows, strap_holdown_rows
from typehaus.veneer_ties import anchored_wythes


def _on_stem(material: Material, *extra, rules=GENERIC_CONSTRUCTION_RULES, stem=None, stock=()):
    """The box standing on four 8" stem walls of ``material``, or of the assembly ``stem``."""
    stem = stem or Assembly(tag="STEM", layers=(
        Layer(name="core", material_ref=material.tag, thickness=inch(8),
              function=LayerFunction.STRUCTURE),))
    library = box_library(materials=(WOOD, material, *stock), assemblies=(STUD_WALL, stem),
                          construction_rules=rules)
    nodes, walls = box_shell(prefix="F", key="f", wall_type=FoundationWall, assembly="STEM",
                             top_elevation=ft(0), bottom_elevation=ft(-4))
    plan = box_plan(library=library)
    plan = plan.model_copy(update={"storeys": (box_storey("crawl", ft(-4)), *plan.storeys)})
    return resolved(plan.with_elements("crawl", (*nodes, *walls, *extra)))


MIX = Material(tag="ready-mix-4000", name="4,000 psi mix", mineral_body="concrete")


def test_a_house_mix_takes_the_sill_and_the_post_base():
    pad = Pad(uid="PAD0000001", tag="PAD-1", assembly="STEM", thickness=inch(12),
              outline=(pt(ft(4), ft(4)), pt(ft(6), ft(4)), pt(ft(6), ft(6)), pt(ft(4), ft(6))))
    post = Post(uid="PST0000001", tag="PT-1", position=pt(ft(5), ft(5)), size="6x6",
                height=ft(3), supported_by="PAD-1")
    model = _on_stem(MIX, pad, post)
    assert len(model.construction_returns) == 4
    assert bears_on_concrete(model, post)


def _stock(tag: str) -> Material:
    return next(m for m in ALL_MATERIALS if m.tag == tag)


def test_a_block_wall_takes_the_sill_on_grouted_bolts_and_no_cast_in_strap():
    model = _on_stem(_stock("cmu"))
    assert len(model.construction_returns) == 4
    rules, sill = CONFIG.sill_plate_anchors, CONFIG.sill_plate_takeoff_category
    (row,) = mudsill_anchor_rows(model, rules, sill)
    assert "cast-in" not in row["basis"] and "grouted into a cell" in row["basis"]
    assert strap_holdown_rows(model, rules, sill) == []


def test_a_veneer_on_its_airspace_takes_no_sill():
    plan = box_plan(library=box_library(materials=(WOOD, _stock("brick"))))
    wythe = Layer(name="brick", material_ref="brick", thickness=inch(3.625),
                  function=LayerFunction.STRUCTURE)
    gap = Layer(name="gap", material_ref="air", thickness=inch(1), function=LayerFunction.AIRGAP)
    assert takes_sill(plan, Assembly(tag="A", layers=(wythe,)))
    assert not takes_sill(plan, Assembly(tag="B", layers=(gap, wythe)))
    wash = Layer(name="wash", material_ref="wash", thickness=inch(0.1),
                 function=LayerFunction.FINISH)
    assert not takes_sill(plan, Assembly(tag="C", layers=(gap, wythe, wash)))
    stud = Layer(name="stud", material_ref="wood", thickness=inch(5.5),
                 function=LayerFunction.STRUCTURE)
    assert not takes_sill(plan, Assembly(tag="D", layers=(stud, gap, wythe)))


@pytest.mark.parametrize(("skin", "function"), [
    ("wood", LayerFunction.CLADDING), ("brick", LayerFunction.CLADDING),
    ("brick", LayerFunction.STRUCTURE), ("stucco", LayerFunction.FINISH)])
def test_block_behind_a_ventilated_skin_is_the_wall_and_takes_the_sill(skin, function):
    """The gap is the skin's: the block still bears, so it gets a plate and no veneer ties."""
    core = Layer(name="core", material_ref="cmu", thickness=inch(8),
                 function=LayerFunction.STRUCTURE)
    gap = Layer(name="gap", material_ref="air", thickness=inch(1), function=LayerFunction.AIRGAP)
    clad = Assembly(tag="STEM", layers=(
        core, gap, Layer(name="skin", material_ref=skin, thickness=inch(1), function=function)))
    model = _on_stem(_stock("cmu"), stock=(_stock("brick"),), stem=clad)
    assert len(model.construction_returns) == 4
    assert anchored_wythes(model) == []


def test_a_house_with_no_sill_rule_is_told_which_one_to_add():
    model = _on_stem(MIX, rules=())
    (finding,) = foundation_anchorage(SimpleNamespace(model=model, plan=model.plan))
    assert "GENERIC_CONSTRUCTION_RULES" in finding.message
