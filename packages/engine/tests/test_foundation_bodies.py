"""A pour or a block wall is read off ``Material.mineral_body``, whatever its tag."""

from __future__ import annotations

import pytest
from _box_plan import STUD_WALL, WOOD, box_library, box_plan, box_shell, box_storey, resolved
from typehaus.joints.posts import bears_on_concrete
from typehaus.model import (
    Assembly,
    ConstructionRule,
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

SILL = ConstructionRule(tag="CR-SILL", applies_to="wall:framed_on_concrete",
                        kind="bearing_plate", dimension=inch(1.5),
                        takeoff_category="pt-sill-plate")


def _on_stem(material: Material, *extra):
    """The box standing on four 8" stem walls of ``material``."""
    stem = Assembly(tag="STEM", layers=(
        Layer(name="core", material_ref=material.tag, thickness=inch(8),
              function=LayerFunction.STRUCTURE),))
    library = box_library(materials=(WOOD, material), assemblies=(STUD_WALL, stem),
                          construction_rules=(SILL,))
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
