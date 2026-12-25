"""What switches a detail's parts on is a fact the model states, never what a house named things."""

from __future__ import annotations

from _box_plan import box_library, box_plan, resolved

from typehaus.emit.draw.detail_components.glazed_roof import glazed_roof_overlay_for_slice
from typehaus.emit.draw.detail_components.opening import _humid_liner
from typehaus.emit.draw.detail_components.sauna import sauna_overlay_for_slice
from typehaus.model import (
    Assembly,
    ControlLayer,
    Equipment,
    EquipmentKind,
    FramingSpec,
    GlazingPanel,
    GlazingTrim,
    Layer,
    LayerFunction,
    Material,
    Occupancy,
    Room,
    Slab,
    Slice,
    SliceKind,
    ft,
    inch,
    pt,
)

_CUT = Slice(uid="SL00000001", tag="CUT", kind=SliceKind.DETAIL, cut_origin=pt(ft(10), ft(7)),
             cut_direction="x", crop=(pt(ft(-1), ft(-1)), pt(ft(21), ft(10))))


def _wall(*layers) -> Assembly:
    return Assembly(tag="EXT", layers=tuple(
        Layer(name=name, material_ref="stuff", thickness=inch(depth),
              function=function, control=control,
              framing=FramingSpec(member="2x6") if name == "sticks" else None)
        for name, depth, function, control in layers))


def _library(wall: Assembly):
    return box_library(materials=(Material(tag="stuff", name="Stuff", r_per_inch=1.0),),
                       assemblies=(wall,))


def _tags(nodes) -> set[str]:
    return {(getattr(node, "tag", None) or "").removeprefix("detail-component:") for node in nodes}


def test_a_heater_makes_the_room_a_sauna_whatever_the_house_calls_it() -> None:
    library = _library(_wall(
        ("boards", 0.75, LayerFunction.FINISH, frozenset()),
        ("strips", 0.5, LayerFunction.FURRING, frozenset()),
        ("sticks", 5.5, LayerFunction.STRUCTURE, frozenset())))
    room = Room(uid="RM00000001", tag="RM-9", seed=pt(ft(10), ft(7)),
                occupancy=Occupancy.BATHROOM)
    slab = Slab(uid="SB00000001", tag="FLOOR", thickness=inch(4), top_elevation=ft(0),
                outline=(pt(ft(0), ft(0)), pt(ft(20), ft(0)), pt(ft(20), ft(14)), pt(ft(0), ft(14))))
    heater = Equipment(uid="EQ00000001", tag="EQ-9", kind=EquipmentKind.SAUNA_HEATER,
                       position=pt(ft(4), ft(7)), footprint=(inch(18), inch(16)))

    hot = resolved(box_plan(room, slab, heater, library=library))
    assert {"sauna-baseboard", "sauna-floor-slope"} <= _tags(sauna_overlay_for_slice(hot, _CUT))
    cold = resolved(box_plan(room, slab, library=library))
    assert sauna_overlay_for_slice(cold, _CUT) == []


def test_a_humid_liner_is_the_vapour_membrane_and_its_room_side() -> None:
    layers = (
        ("skin", 0.5, LayerFunction.FINISH, frozenset()),
        ("strips", 0.75, LayerFunction.FURRING, frozenset()),
        ("tank", 0.03, LayerFunction.MEMBRANE, frozenset({ControlLayer.VAPOR})),
        ("sticks", 5.5, LayerFunction.STRUCTURE, frozenset()),
        ("wrap", 0.03, LayerFunction.MEMBRANE, frozenset({ControlLayer.VAPOR})),
        ("panel", 0.75, LayerFunction.CLADDING, frozenset()),
        ("coat", 0.1, LayerFunction.FINISH, frozenset()))
    lined = resolved(box_plan(library=_library(_wall(*layers))))
    assert _humid_liner(lined.walls[0]) == {"skin", "strips", "tank"}
    plain = resolved(box_plan(library=_library(_wall(*layers[3:]))))
    assert _humid_liner(plain.walls[0]) == set()


def test_a_glazed_roof_is_the_sheet_laid_flat_and_its_weeping_channel() -> None:
    def sheets(plane, **fields):
        for i, (x0, x1) in enumerate(((ft(0), ft(9)), (ft(9), ft(18)))):
            flat = plane == "horizontal"
            yield GlazingPanel(
                uid=f"GP0000000{i}", tag=f"SHEET-{i}", plane=plane, thickness=inch(0.625),
                top_elevation=ft(8), base_elevation=None if flat else ft(1),
                outline=(pt(x0, ft(2)), pt(x1, ft(2)), pt(x1, ft(12)), pt(x0, ft(12)))
                if flat else (pt(x0, ft(7)), pt(x1, ft(7))))

    channel = GlazingTrim(uid="GT00000001", tag="EAVE", path=(pt(ft(4), ft(2)), pt(ft(4), ft(12))),
                          top_elevation=ft(8), depth=inch(2), thickness=inch(1),
                          material="aluminum-extrusion", weep_holes=True)
    roof = resolved(box_plan(*sheets("horizontal"), channel))
    tags = _tags(glazed_roof_overlay_for_slice(roof, _CUT))
    assert {"glazed-roof-u-channel", "glazed-roof-weep-hole"} <= tags, tags
    dry = channel.model_copy(update={"weep_holes": False})
    shut = resolved(box_plan(*sheets("horizontal"), dry))
    assert "glazed-roof-weep-hole" not in _tags(glazed_roof_overlay_for_slice(shut, _CUT))
    walls = resolved(box_plan(*sheets("vertical"), channel))
    assert glazed_roof_overlay_for_slice(walls, _CUT) == []
