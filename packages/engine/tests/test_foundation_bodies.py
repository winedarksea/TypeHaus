"""A pour or a block wall is read off ``Material.mineral_body``, whatever its tag."""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from _box_plan import STUD_WALL, WOOD, box_library, box_plan, box_shell, box_storey, resolved

from typehaus.checks.code.residential.foundation_protection import foundation_anchorage
from typehaus.emit.draw.schedules.material_key import _piece, material_samples
from typehaus.emit.draw.section_poche import _material
from typehaus.emit.draw.view_index import view_index
from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG as CONFIG
from typehaus.joints.posts import bears_on_concrete
from typehaus.library import GENERIC_CONSTRUCTION_RULES
from typehaus.library.materials import ALL_MATERIALS
from typehaus.model import (
    Assembly,
    Footing,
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
from typehaus.resolve.geometry_build import _solid_geometry
from typehaus.takeoff import bill_of_materials
from typehaus.takeoff.anchors import mudsill_anchor_rows, strap_holdown_rows
from typehaus.takeoff.bid_package import build_bid_packages
from typehaus.takeoff.bom_walk import walk_bom
from typehaus.takeoff.cost_codes import cost_code
from typehaus.takeoff.solid_sections import exported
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


def test_a_footing_and_a_column_of_a_house_mix_are_bid_as_concrete_by_the_yard():
    footing = Footing(uid="FTG0000001", tag="FT-1", under="W-F1", assembly="STEM",
                      width=inch(16), depth=inch(8))
    column = Post(uid="PST0000001", tag="PT-1", position=pt(ft(5), ft(5)), size="12 round",
                  height=ft(3), assembly="STEM")
    model = _on_stem(MIX, footing, column)
    for solid in model.solids:
        if solid.tag in ("FT-1", "PT-1"):
            assert _solid_geometry(solid, model.plan).trades[0] == "concrete"
    bom = bill_of_materials(model)
    rows = {item.key: item for item in walk_bom(bom) if item.key in ("footing", "column")}
    assert set(rows) == {"footing", "column"}
    package = build_bid_packages(model, bom, views=view_index(model))["concrete"]
    lines = {line.key.split(":")[0]: line for line in package.lines}
    for key, item in rows.items():
        assert item.section == "concrete" and item.row["structure_material"] == MIX.tag
        assert cost_code(item.section, key, material=item.material).trade == "concrete"
        assert lines[key].unit == "cy" and lines[key].quantity > 0
    assert all("is_pour" not in row for row in exported(bom)["structural_solids"])


def _stock(tag: str) -> Material:
    return next(m for m in ALL_MATERIALS if m.tag == tag)


def test_a_block_wall_takes_the_sill_on_grouted_bolts_and_no_cast_in_strap():
    model = _on_stem(_stock("cmu"))
    assert len(model.construction_returns) == 4
    rules, sill = CONFIG.sill_plate_anchors, CONFIG.sill_plate_takeoff_category
    (row,) = mudsill_anchor_rows(model, rules, sill)
    assert "cast-in" not in row["basis"] and "grouted into a cell" in row["basis"]
    assert row["scope"] == "sill plate on block" and "grouted into a cell" in row["source"]
    assert "ESR" not in row["source"]
    (passed,) = foundation_anchorage(SimpleNamespace(model=model, plan=model.plan))
    assert "approved" not in passed.message and "grouted into its cell" in passed.message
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
    # Stated, the role decides: bare block on an air gap is the wall, brick with no gap a facing.
    assert takes_sill(plan, Assembly(tag="E", layers=(gap, wythe), role="exterior_wall"))
    assert not takes_sill(plan, Assembly(tag="F", layers=(wythe,), role="veneer"))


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


def test_a_section_and_its_key_tell_a_pour_from_laid_units_by_the_body():
    mix = MIX.model_copy(update={"tag": "mix-4000", "hatch": "concrete"})
    drawn = {}
    for material in (mix, _stock("cmu"), _stock("concrete"),
                     Material(tag="split-face", name="Split-face", hatch="concrete",
                              mineral_body="masonry"),
                     Material(tag="stucco-x", name="Hatch only", hatch="concrete")):
        node, = _material(_piece(material.tag, 36.0, 7.0), box_library(materials=(material,)))
        drawn[material.tag] = (node.pattern, node.fill)
    assert drawn["mix-4000"] == drawn["concrete"] and drawn["concrete"][0] == "concrete"
    assert drawn["cmu"][0] == drawn["split-face"][0] == "masonry"
    assert drawn["stucco-x"][0] == "concrete" and drawn["stucco-x"] != drawn["concrete"]
    words = {word for word, _draw in material_samples(_on_stem(mix))}
    assert "Concrete" in words and "Brick, block or stone" not in words
