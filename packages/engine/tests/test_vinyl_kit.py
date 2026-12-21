"""The spec 2x6 vinyl wall (decisions #162-#163): kit readers, casing, and its three reads."""

from __future__ import annotations

from collections import Counter
from types import SimpleNamespace

import pytest

from typehaus.checks.code.mn_residential.vapor_retarder import retarder_verdict
from typehaus.checks.structural.siding import siding_penetration_in
from typehaus.library.assemblies.exterior_vinyl import (
    HOUSE_WALL_2X4_CI_VINYL,
    HOUSE_WALL_2X6_ZIP_VINYL,
)
from typehaus.model.assembly import Layer
from typehaus.model.enums import LayerFunction
from typehaus.quantities import M_PER_IN, inch


@pytest.fixture(scope="module")
def starter_model(starter_dir):
    from typehaus.resolve.pipeline import resolve
    from typehaus.source import load_plan

    plan = load_plan(starter_dir).plan
    return plan, resolve(plan)[0]


def test_openings_take_the_kit_lineals_and_no_casing(starter_model):
    _, model = starter_model
    trims = Counter(s.product for s in model.solids if s.category == "cladding_trim")
    windows = [o for o in model.openings if o.kind == "window"]
    doors = [o for o in model.openings if o.kind == "door" and o.kit_trimmed]
    # A basement egress window (W4-A) sills in the concrete below the siding.
    below = [o for o in windows if model.wall(o.host_wall).storey == "basement"]
    # VINYL_LINEAL_KIT: head, jambs and sill on every sided window, head and jambs on a door;
    # J is left only at the roof lines and where siding stops at the garage (decision 174).
    assert trims["VINYL_LINEAL"] == 4 * (len(windows) - len(below)) + 3 * len(doors)
    assert trims["VINYL_J_CHANNEL"] == sum(
        1 for s in model.solids if s.category == "cladding_trim"
        and s.product == "VINYL_J_CHANNEL" and ("-ROOF-LINE-" in s.tag or "-ABUT-END-" in s.tag))
    assert trims["VINYL_SUPERCORNER"] > 0 and trims["VINYL_STARTER_STRIP"] > 0
    assert all(o.kit_trimmed for o in windows if o not in below)
    # The sill lineal hangs below the sill, mirrored from the head's.
    sill = next(s for s in model.solids if s.product == "VINYL_LINEAL" and "-TRIM-SILL" in s.tag)
    opening = next(o for o in model.openings if o.tag == sill.host_ref)
    assert sill.z1_m <= model.wall(opening.host_wall).base_ref_z_m + opening.sill_m + 1e-6


def test_vapor_retarder_wants_a_specified_class_ii(starter_model):
    plan, _ = starter_model
    library = plan.library
    assert retarder_verdict(HOUSE_WALL_2X6_ZIP_VINYL, library)[0] == "pass"
    bare = HOUSE_WALL_2X6_ZIP_VINYL.model_copy(
        update={"layers": HOUSE_WALL_2X6_ZIP_VINYL.layers[1:]})
    assert retarder_verdict(bare, library)[0] == "fail"  # paint-only is Class III
    unnamed = HOUSE_WALL_2X6_ZIP_VINYL.model_copy(update={"layers": (
        HOUSE_WALL_2X6_ZIP_VINYL.layers[0].model_copy(update={"control": set()}),
        *HOUSE_WALL_2X6_ZIP_VINYL.layers[1:])})
    assert retarder_verdict(unnamed, library)[0] == "fail"  # Class II not on the drawings
    # R702.7.1: paint over a 2x6 with 4" ccSPF outboard (R-26 >= R-11.25 in zone 6).
    foam = Layer(name="ci", material_ref="closed-cell-spray-foam", thickness=inch(4.0),
                 function=LayerFunction.INSULATION)
    zip_at = next(i for i, layer in enumerate(bare.layers) if layer.name == "zip")
    ci = bare.model_copy(update={"layers": (
        *bare.layers[:zip_at + 1], foam, *bare.layers[zip_at + 1:])})
    verdict, said = retarder_verdict(ci, library)
    assert verdict == "pass" and "R702.7.1" in said and "R-11.25" in said
    thin = ci.model_copy(update={"layers": tuple(
        layer.model_copy(update={"thickness": inch(1.5)}) if layer.name == "ci" else layer
        for layer in ci.layers)})
    assert retarder_verdict(thin, library)[0] == "fail"  # R-9.75 < R-11.25
    deep = ci.model_copy(update={"layers": tuple(
        layer.model_copy(update={"thickness": inch(7.25)}) if layer.framing else layer
        for layer in ci.layers)})
    assert retarder_verdict(deep, library)[0] == "unknown"  # no 2x8 row in the Table
    # An unrated liner does not hide a Class I membrane behind it.
    liner = (Layer(name="pvc", material_ref="pvc-panel", thickness=inch(0.5),
                   function=LayerFunction.FINISH),
             Layer(name="membrane", material_ref="humid-room-membrane", thickness=inch(0.04),
                   function=LayerFunction.MEMBRANE))
    lined = bare.model_copy(update={"default_lining": (), "layers": (*liner, *bare.layers)})
    assert retarder_verdict(lined, library)[0] == "pass"
    unlined = lined.model_copy(update={"layers": (liner[0], *bare.layers)})
    assert retarder_verdict(unlined, library)[0] == "unknown"


def test_siding_nail_reach(starter_model):
    plan, _ = starter_model
    library = plan.library
    reach, crossed = siding_penetration_in(HOUSE_WALL_2X6_ZIP_VINYL,
                                           library.material("vinyl-lap-siding"))
    assert reach == pytest.approx(2.0 - 1 / 16 - 0.092 - 0.4375)
    assert [layer.name for layer in crossed] == ["zip"]
    reach, _ = siding_penetration_in(HOUSE_WALL_2X4_CI_VINYL,
                                     library.material("vinyl-lap-siding-over-foam"))
    assert reach >= 1.25
    short = library.material("vinyl-lap-siding-over-foam").model_copy(
        update={"panel_fastener_length_in": 2.0})
    assert siding_penetration_in(HOUSE_WALL_2X4_CI_VINYL, short)[0] < 1.25


def test_roof_line_spans_a_shed_against_the_wall():
    from typehaus.resolve.cladding_trim.roof_line import roof_line_spans
    from typehaus.resolve.cladding_trim.runs import CladdingFace
    from typehaus.resolve.model import ResolvedRoof

    # A wall along y = 0 facing -y, a shed roof south of it rising toward the wall.
    # A wall of one cladding layer: no hollow behind it, so no hem offset (W3's hem_depth).
    clad = SimpleNamespace(thickness_m=0.001, function="cladding", bottom_plane=None,
                           source_layer_name=None, name="clad")
    face = CladdingFace(wall=SimpleNamespace(layers=(clad,)), layer=clad, d=(1.0, 0.0),
                        n=(0.0, -1.0), back=0.0, lo=0.0, hi=3.0, z0=0.0, z1=5.0)
    roof = ResolvedRoof(uid="r", tag="R-PORCH", storey="main", form="shed",
                        footprint=((0.5, -2.0), (2.5, -2.0), (2.5, 0.0), (0.5, 0.0)),
                        eave_z_m=2.5, ridge_z_m=3.0, ridge_direction="x", assembly="",
                        surface_area_m2=4.0)
    model = SimpleNamespace(plan=SimpleNamespace(library=None))
    (s0, z0, s1, z1), = roof_line_spans(model, face, roof)
    assert s0 == pytest.approx(0.5, abs=3 * M_PER_IN)
    assert s1 == pytest.approx(2.5, abs=3 * M_PER_IN)
    # The roofing top is read up to the wall face, where the shed is highest.
    assert z0 == pytest.approx(z1) and 2.9 < z0 <= 3.0 + 1e-9
