"""A house states the stock and products the engine used to fix; one that states none keeps them."""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from _box_plan import STUD_WALL, WOOD, box_library, box_plan, box_roof, resolved

from typehaus.checks.structural.stair_stringers import _light_landing
from typehaus.model import (
    FormedRoofTrim,
    Layer,
    LayerFunction,
    Material,
    RoofFramingStandard,
    RoofingStandard,
    StairFramingStandard,
    TrimStandard,
    Window,
    WindowCasing,
    WindowType,
    from_node,
    ft,
    inch,
    pt,
)
from typehaus.model.spatial import Stair
from typehaus.resolve.framing.roof import _shallow_closure
from typehaus.resolve.framing.roof_ridge_closure import RIDGE_CLOSURE_CONNECTION
from typehaus.resolve.geometry_openings import opening_parts
from typehaus.resolve.stairs.common import _well_partition_m
from typehaus.resolve.stairs.u_split import _u_split_landing_members


def _rake(plan):
    members = resolved(plan).roofs[0].members
    return ({m.profile for m in members if m.category == "outlooker"},
            {m.profile for m in members if m.category == "barge_rafter"},
            sum(m.category == "outlooker" for m in members))


def test_the_rake_ladder_is_the_houses_stock() -> None:
    lookouts, barges, count = _rake(box_plan(roof=True))
    assert (lookouts, barges) == ({"2x4"}, {"2x6"})
    stock = RoofFramingStandard(uid="RFS0000001", tag="RFS", outlooker_member="2x6",
                                outlooker_spacing=inch(16), barge_member="2x8")
    authored = _rake(box_plan(stock, roof=True))
    assert authored[:2] == ({"2x6"}, {"2x8"}) and authored[2] > count


def test_a_stock_that_is_no_size_is_refused() -> None:
    with pytest.raises(ValueError, match="stock size"):
        RoofFramingStandard(tag="R", barge_member="two by six")


def test_a_ridge_closure_deeper_than_its_stock_names_the_field() -> None:
    block = SimpleNamespace(connection=RIDGE_CLOSURE_CONNECTION,
                            section_ring=((0.0, 0.0), (0.0, inch(15).meters)))
    roof = SimpleNamespace(tag="RF")
    (finding,) = _shallow_closure(roof, (block,), "1.5x14 LSL")
    assert '15.0"' in finding.message and "ridge_closure_member" in finding.message
    assert not _shallow_closure(roof, (block,), "1.5x16 LSL")


def test_a_u_stair_is_framed_from_the_houses_stock() -> None:
    stair = Stair(tag="ST", from_storey="a", to_storey="b", width=inch(36),
                  start=pt(inch(0), inch(0)), layout="u_split_landing")
    stock = StairFramingStandard(tag="S", landing_member="2x10", partition_stud="2x6",
                                 partition_face=inch(5 / 8), spacing=inch(24))

    def framed(*more):
        members = _u_split_landing_members(stair, 0, 0, 0, 14, inch(7.5).meters, inch(10).meters,
                                           inch(11).meters, inch(1).meters, inch(36).meters,
                                           **dict(more))
        return ({m.profile for m in members if m.category == "landing_framing"},
                {m.profile for m in members if m.category == "partition"},
                max(max(m.p0[1], m.p1[1]) for m in members if m.category == "tread"))

    assert framed()[:2] == ({"2x8"}, {"2x4"})
    joists, studs, far = framed(("stock", stock))
    assert (joists, studs) == ({"2x10"}, {"2x6"})
    assert far == pytest.approx(2 * inch(36).meters + _well_partition_m(stock))
    assert _well_partition_m(stock) == pytest.approx(inch(6.75).meters)


@pytest.mark.parametrize("stock, fault", [
    ({}, None), ({"landing_member": "2x10"}, None), ({"spacing": inch(12)}, None),
    ({"landing_member": "2x6"}, "2x6 joists spanning 3.19' are lighter than 2x8"),
    ({"spacing": inch(24)}, "2x8 joists spanning 3.19' are at 24\" o.c."),
])
def test_landing_stock_lighter_than_the_default_is_unverified(stock, fault) -> None:
    stair = Stair(tag="ST", from_storey="a", to_storey="b", width=inch(36),
                  start=pt(inch(0), inch(0)), layout="u_split_landing")
    standard = StairFramingStandard(tag="S", **stock)
    members = _u_split_landing_members(stair, 0, 0, 0, 14, inch(7.5).meters, inch(10).meters,
                                       inch(11).meters, inch(1).meters, inch(36).meters,
                                       stock=standard)
    ctx = SimpleNamespace(plan=SimpleNamespace(standard=lambda kind: standard))
    found = _light_landing(ctx, SimpleNamespace(tag="ST", members=members))
    assert [f.result.name for f in found] == (["UNKNOWN"] if fault else [])
    assert not fault or fault in found[0].message


def test_a_metal_roofs_formed_trim_is_the_houses() -> None:
    skin = Layer(name="skin", material_ref="tin", thickness=inch(0.5),
                 function=LayerFunction.CLADDING)
    roof = STUD_WALL.model_copy(update={"tag": "ROOF", "layers": (*STUD_WALL.layers, skin)})
    library = box_library(materials=(WOOD, Material(tag="tin", name="Tin", r_per_inch=0)),
                          assemblies=(STUD_WALL, roof))

    def cap_width(*more):
        plan = box_plan(box_roof(assembly="ROOF"), *more, library=library)
        (cap,) = (m for m in resolved(plan).roofs[0].members if m.category == "ridge_cap")
        return max(u for u, _z in cap.section_ring) - min(u for u, _z in cap.section_ring)

    trim = RoofingStandard(uid="RST0000001", tag="RS",
                           formed_trim=FormedRoofTrim(ridge_half_width=inch(9)))
    assert cap_width() == pytest.approx(inch(12).meters)
    assert cap_width(trim) == pytest.approx(inch(18).meters)


def test_a_window_casing_is_the_types_then_the_houses() -> None:
    clad = Layer(name="siding", material_ref="wood", thickness=inch(0.75),
                 function=LayerFunction.CLADDING)
    wall = STUD_WALL.model_copy(update={"layers": (*STUD_WALL.layers, clad)})

    def casing(house, own=None):
        kind = WindowType(tag="WT", width=ft(3), height=ft(4), exterior_casing=own)
        trim = TrimStandard(uid="TST0000001", tag="T", material_ref="wood", thickness=inch(0.75),
                            base_height=inch(3), casing_width=inch(3), reveal=inch(0.25),
                            jamb_allowance=inch(1), min_leg_width=inch(1), window_casing=house)
        window = Window(uid="WIN0000001", tag="W", host="W-1", type_ref="WT",
                        position=from_node("N-1", ft(5)), sill_height=ft(3))
        model = resolved(box_plan(window, trim, library=box_library(
            assemblies=(wall,), window_types=(kind,))))
        host = next(w for w in model.walls if w.tag == "W-1")
        parts = opening_parts(host, model.openings[0], None)
        return next((len(p.solids) for p in parts if p.key == "exterior_trim"), 0), \
            model.openings[0].casing_width_m

    wide = WindowCasing(width=inch(3.5), depth=inch(1))
    assert casing(WindowCasing()) == (4, pytest.approx(0.032))
    assert casing(wide) == (4, pytest.approx(inch(3.5).meters))
    assert casing(wide, WindowCasing(applied=False)) == (0, 0.0)


@pytest.mark.parametrize("build, field", [
    (lambda v: RoofFramingStandard(tag="S", outlooker_spacing=v), "outlooker_spacing"),
    (lambda v: RoofFramingStandard(tag="S", stiffener_ply=v), "stiffener_ply"),
    (lambda v: StairFramingStandard(tag="S", spacing=v), "spacing"),
    (lambda v: StairFramingStandard(tag="S", partition_face=v), "partition_face"),
    (lambda v: FormedRoofTrim(edge_leg=v), "edge_leg"),
    (lambda v: WindowCasing(depth=v), "depth"),
])
def test_a_size_of_nothing_is_refused_by_name(build, field) -> None:
    for value in (inch(0), inch(-16)):
        with pytest.raises(ValueError, match=f"{field} must be positive"):
            build(value)
    with pytest.raises(ValueError, match="stock size"):
        StairFramingStandard(tag="S", landing_member="2x0")
