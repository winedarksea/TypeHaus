"""The dimensions Catlin still shares with the catlin-house reference drawings.

The reference params are extracted into ``fixtures/catlin_reference/*.json`` by
``scripts/extract_catlin_reference_params.py``. Where Catlin has since designed something
else, no pin is kept. The last three detail tests hold engine drawing rules on Catlin.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures" / "catlin_reference"


def _params(name: str) -> dict:
    return json.loads((FIXTURES / f"{name}.json").read_text())


def _layer(library, assembly_tag: str, layer_name: str):
    asm = library.resolve_assembly(assembly_tag)
    assert asm is not None, f"no assembly {assembly_tag}"
    layer = next((ly for ly in list(asm.default_lining) + list(asm.layers)
                  if ly.name == layer_name), None)
    assert layer is not None, f"{assembly_tag} has no layer {layer_name!r}"
    return layer


# (fixture, dotted param path, (assembly, layer))
WALL_PARITY = [
    ("basementtoframedwalldetail", "wall/stud_depth_in", ("EXT_2X6", "stud")),
    ("basementconstruction", "slab/slab_thickness_in", ("SLAB_FLOOR", "concrete")),
    ("basementconstruction", "slab/xps_under_in", ("SLAB_FLOOR", "xps-below")),
    # Sauna liner, per notes/sauna_basement_wall_detail.md and the shower detail's params.
    ("saunashowerdetail", "finish/furring_in", ("SAUNA_2X4", "liner-furring")),
    ("saunashowerdetail", "finish/polyiso_in", ("SAUNA_2X4", "foil-polyiso")),
    ("saunashowerdetail", "adjacent_wall/stud_depth_in", ("SAUNA_2X4", "stud")),
]


def _dig(data: dict, path: str):
    for part in path.split("/"):
        data = data[part]
    return data


@pytest.mark.catlin
@pytest.mark.parametrize("fixture,path,target", WALL_PARITY,
                         ids=[f"{f}:{p}" for f, p, _ in WALL_PARITY])
def test_layer_thickness_matches_the_reference(catlin_model, fixture, path, target):
    expected = float(_dig(_params(fixture), path))
    assembly_tag, layer_name = target
    actual = _layer(catlin_model.plan.library, assembly_tag, layer_name).thickness.inches

    assert actual == pytest.approx(expected, abs=1e-6), (
        f"{assembly_tag}/{layer_name} is {actual}\" but the reference fixes {expected}\""
    )


@pytest.mark.catlin
def test_basement_exterior_insulation_matches_the_reference(catlin_model):
    """Two staggered layers of XPS on the foundation, not one thick one — seams matter."""
    params = _params("basementtoframedwalldetail")["basement_exterior"]
    asm = catlin_model.plan.library.resolve_assembly("BASEMENT_10")
    xps = [ly for ly in asm.layers if ly.material_ref == "xps"]
    assert len(xps) == int(params["xps_layers"])
    for layer in xps:
        assert layer.thickness.inches == pytest.approx(float(params["xps_layer_in"]))


@pytest.mark.catlin
def test_house_joist_depth_matches_the_reference(catlin_model):
    params = _params("houseframing")
    joist_depth = float(params["floor_joists"]["depth_in"])
    # The freestanding structures frame with their own PT 2x8 deck joists, not the house's
    # I-joists: the court's porch/balcony floors and the breezeway between the house and
    # the garage. ST-S2A's landing is a 2x6 platform on a ledger. Check only the house
    # floors against the reference.
    freestanding = ("FS-SG-", "FS-BW-", "FS-A-LAND")
    floors = [f for f in catlin_model.floors
              if f.members and not f.tag.startswith(freestanding)]
    assert floors, "catlin should resolve framed floors"
    for floor in floors:
        joists = [m for m in floor.members if m.category == "joist"]
        assert joists
        for member in joists:
            assert (member.z1_m - member.z0_m) * 39.37007874015748 == pytest.approx(
                joist_depth, abs=0.01)


def _detail(catlin_model, key_prefix: str):
    from typehaus.emit.draw.details import build_detail, derive_detail_slices

    derived = next(d for d in derive_detail_slices(catlin_model)
                   if d.key.startswith(key_prefix))
    scene, _ = build_detail(catlin_model, derived)
    return derived, scene


def _component_tags(scene) -> set[str]:
    return {str(n.tag).split(":", 1)[1] for n in scene.nodes
            if str(getattr(n, "tag", "")).startswith("detail-component:")}


def test_below_grade_detail_draws_the_reference_context(catlin_model):
    """Vocabulary, not coordinates: a below-grade detail needs grade and soil drawn.

    The reference's basement detail sits in earth; without the grade line and the soil
    body the drawing gives no clue which side is outdoors.
    """
    _, scene = _detail(catlin_model, "wall_foundation:BASEMENT_10")
    assert {"grade-line", "soil"} <= _component_tags(scene)


def test_interior_foundation_walls_get_no_soil(catlin_model):
    """An interior basement bearing wall has slab on both sides — drawing earth would lie.

    Catlin's last interior pours were reframed (decision #112), so the predicate is held on
    W-B-E1 with its outboard layers stripped: the same pour, nothing against the earth."""
    from types import SimpleNamespace

    from typehaus.emit.draw.detail_components import faces_soil

    wall = catlin_model.wall("W-B-E1")
    assert faces_soil(wall)
    structure = next(i for i, ly in enumerate(wall.layers) if ly.function == "structure")
    assert not faces_soil(SimpleNamespace(is_foundation=True,
                                          layers=wall.layers[:structure + 1]))


def test_detail_components_stay_inside_their_crop(catlin_model):
    """A component that escapes the crop drags the sheet bounds and strands the drawing."""
    for prefix in ("wall_foundation:BASEMENT_10", "wall_roof:EXT_2X6"):
        derived, scene = _detail(catlin_model, prefix)
        (cu0, cz0), (cu1, cz1) = derived.view.crop[0].xy_m, derived.view.crop[1].xy_m
        to_in = 39.37007874015748
        for node in scene.nodes:
            if not str(getattr(node, "tag", "")).startswith("detail-component:"):
                continue
            for (u, z) in node.points:
                assert cu0 * to_in - 1 <= u <= cu1 * to_in + 1, (prefix, node.tag)
                assert cz0 * to_in - 1 <= z <= cz1 * to_in + 1, (prefix, node.tag)


def test_every_reference_fixture_is_reachable():
    """The fixtures are the dimensional source of truth — they must stay committed."""
    expected = {"basementconstruction", "basementplan", "basementtoframedwalldetail",
                "houseframing", "saunashowerdetail"}
    assert {p.stem for p in FIXTURES.glob("*.json")} >= expected


@pytest.mark.catlin
def test_the_wall_still_carries_four_inches_of_exterior_insulation(catlin_model):
    """The reference fixes 4" of CI outboard of the sheathing. The truss wall keeps it.

    The truss wall's 1-1/2" of closed-cell spray foam plus a 2-1/2" band of the same foam
    packed into the outrigger layer replace the reference's 2" polyiso + 2" EPS. Two of
    those numbers are declared divergences above, and this is what stops the pair of them
    from quietly adding up to something else: the depth is the fact, the layer names are not.
    """
    assembly = catlin_model.plan.library.resolve_assembly("EXT_2X6")
    sheathing = next(index for index, layer in enumerate(assembly.layers)
                     if layer.name == "sheathing")
    insulation = 0.0
    for layer in assembly.layers[sheathing + 1:]:
        fill = layer.cavity
        if fill is not None:
            insulation += (fill.thickness or layer.thickness).inches
        elif layer.function.value == "insulation":
            insulation += layer.thickness.inches
    assert insulation == pytest.approx(4.0, abs=1e-6)
