"""Line loads must weigh all slot regions at their actual heights."""
from types import SimpleNamespace

import pytest

from typehaus.resolve.assembly_weight import KG_PER_M_TO_PLF, dead_load_plf, wall_line_plf
from typehaus.resolve.model import ResolvedLayer


def _layer(name, material, bottom=None, top=None, slot=None):
    return ResolvedLayer(name=name, material_ref=material, function="cladding",
                         thickness_m=0.1, polygon=((0, 0), (1, 0), (1, 1), (0, 1)),
                         z0_m=bottom, z1_m=top, slot=slot)


def _context_and_wall(layers):
    materials = [SimpleNamespace(tag="dense", density=1000, areal_density_kg_m2=None),
                 SimpleNamespace(tag="sheet", density=None, areal_density_kg_m2=10),
                 SimpleNamespace(tag="unknown", density=None, areal_density_kg_m2=None)]
    context = SimpleNamespace(plan=SimpleNamespace(
        library=SimpleNamespace(materials=materials, resolve_assembly=lambda tag: None)))
    wall = SimpleNamespace(z0_m=0, z1_m=3, assembly="A",
                           body_layers=lambda: layers, depth_layers=lambda: layers[:1])
    return context, wall


def test_split_depth_slot_weighs_both_materials_at_their_own_heights():
    context, wall = _context_and_wall([
        _layer("plinth", "dense", 0, 1, "face"),
        _layer("upper", "sheet", 1, 3, "face"),
    ])
    # 1m of 100 kg/m2 plus 2m of 10 kg/m2, not 3m of the first region.
    assert dead_load_plf(context, wall, 3) == pytest.approx(120 * KG_PER_M_TO_PLF)


def test_clipped_empty_band_does_not_require_material_weight():
    context, wall = _context_and_wall([
        _layer("face", "dense", 1, 2), _layer("empty", "unknown", 3, 3),
    ])
    assert dead_load_plf(context, wall, 3) == pytest.approx(100 * KG_PER_M_TO_PLF)


def test_nonempty_unknown_band_keeps_the_whole_line_load_unknown():
    context, wall = _context_and_wall([
        _layer("face", "dense"), _layer("unweighed", "unknown", 1, 2),
    ])
    assert dead_load_plf(context, wall, 3) is None


def test_catlin_board_and_batten_weighs_its_published_two_pounds(catlin_model_ro):
    """notes/board_batten_girt_span.md section 9: 111.2 plf, not 403.9 with 3/4" of solid steel."""
    context = SimpleNamespace(plan=catlin_model_ro.plan, model=catlin_model_ro)
    plf, _basis = wall_line_plf(context, catlin_model_ro.wall("W-A-N1"))
    assert plf == pytest.approx(111.2, abs=0.5)


def test_a_ribbed_steel_panel_weighs_what_its_maker_publishes() -> None:
    """Metal Sales PBR-Panel: 1.09 psf at 24 ga, not 1 1/4" of solid steel (about 51)."""
    from typehaus.library.materials.cladding import MATERIALS

    psf = {m.tag: (m.areal_density_kg_m2 or 0.0) / 4.88243 for m in MATERIALS}
    assert abs(psf["pbr-panel-24"] - 1.09) < 1e-6 and abs(psf["pbr-panel-26"] - 0.84) < 1e-6


def test_every_library_wall_layer_states_a_weight() -> None:
    """One unweighed film or board makes a wall's whole line load UNKNOWN."""
    from typehaus.library import assemblies as shelf
    from typehaus.library.materials import ALL_MATERIALS

    weighed = {m.tag for m in ALL_MATERIALS
               if m.coating or m.density is not None or m.areal_density_kg_m2 is not None}
    used = {ref for a in vars(shelf).values() if type(a).__name__ == "Assembly"
            for layer in a.layers if layer.function.value != "airgap"
            for ref in (layer.material_ref, *(f.material_ref for f in layer.cavity_fills))}
    assert used - weighed == set()


def _studs_weigh(shelf_tag: str, material: str) -> float | None:
    """psf of a library wall's 5 1/2" (or 3 1/2") stud layer alone."""
    from typehaus.library import assemblies as shelf
    from typehaus.library.materials import ALL_MATERIALS
    from typehaus.model.plan import Library

    library = Library(materials=ALL_MATERIALS, assemblies=tuple(
        a for a in vars(shelf).values() if type(a).__name__ == "Assembly"))
    stud = next(la for la in library.resolve_assembly(shelf_tag).layers if la.name.endswith("stud"))
    wall = SimpleNamespace(z0_m=0, z1_m=1, assembly=shelf_tag, depth_layers=lambda: [
        ResolvedLayer(name=stud.name, material_ref=material, function="structure",
                      thickness_m=stud.thickness.meters,
                      polygon=((0, 0), (1, 0), (1, 1), (0, 1)))])
    return dead_load_plf(SimpleNamespace(plan=SimpleNamespace(library=library)), wall, 0.3048)


def test_a_variant_wall_weighs_its_studs_and_not_a_solid_plank() -> None:
    # 5 1/2" SPF at 460 kg/m3 and a 0.23 framing factor is 3.03 psf; solid it is 13.2.
    assert _studs_weigh("INT_2X6_BRG", "spf") == pytest.approx(3.03, abs=0.01)
    # The variant's bay adds a batt: 5 1/2" at 16 kg/m3 over 77% of the face is 0.35.
    assert _studs_weigh("INT_2X6_BRG_RC", "spf") == pytest.approx(3.38, abs=0.01)


def test_a_steel_stud_line_stays_unweighed() -> None:
    """The framing factor is a wood fraction: 23% of 3 1/2" of steel would be 33 psf."""
    assert _studs_weigh("INT_ESS_CLOSET_STEEL", "steel-stud") is None
