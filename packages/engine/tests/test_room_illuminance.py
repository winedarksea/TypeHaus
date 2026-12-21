"""``advisory.room_illuminance``: the lumen method over points and tape, ADVISORY when short."""

from __future__ import annotations

from types import SimpleNamespace

from typehaus.checks.mep.lighting_illuminance import room_illuminance
from typehaus.model import (
    DeviceKind,
    ElectricalDevice,
    Library,
    LuminaireForm,
    LuminaireType,
    ft,
    inch,
    pt,
)


def _type(tag, form, lumens, lamp="LED"):
    return LuminaireType(tag=tag, name=tag, footprint=(inch(4), inch(4)), height=inch(4),
                         form=form, lumens=lumens, lamp=lamp)


def _ctx(overrides=None):
    library = Library(electrical_device_types=(
        _type("PANEL", LuminaireForm.PANEL, 5000.0),
        _type("FAN", LuminaireForm.CEILING_FAN_LIGHT, None, lamp=None),
        _type("TAPE", LuminaireForm.STRIP, 200.0)))
    devices = [ElectricalDevice(uid=f"D{i}", tag=f"ED-{i}", kind=DeviceKind.LIGHT,
                                position=pt(ft(i), ft(1)), type_ref=ref, room="RM-SHOP")
               for i, ref in enumerate(("PANEL", "PANEL", "FAN"))]
    plan = SimpleNamespace(library=library, all_elements=lambda: devices)
    rooms = [SimpleNamespace(tag="RM-SHOP", occupancy="utility", area_m2=20.0),
             SimpleNamespace(tag="RM-LIVE", occupancy="living", area_m2=20.0)]
    runs = [SimpleNamespace(tag="LR-1", type_ref="TAPE", room="RM-SHOP",
                            length_m=ft(10).meters)]
    return SimpleNamespace(plan=plan, model=SimpleNamespace(rooms=rooms, light_runs=runs,
                                                             floors=[],
                                                             plan=SimpleNamespace(storeys=[])),
                           preferences=SimpleNamespace(mep=SimpleNamespace(
                               illuminance_lux=overrides or {})))


def test_short_room_is_advisory_with_tape_counted_and_the_lampless_fan_ignored():
    (finding,) = room_illuminance(_ctx())  # the living room has no default target
    assert finding.result.value == "advisory"
    # (2 x 5000 + 10 ft x 200) lm x 0.60 x 0.80 / 20 m2 = 288 lx
    assert "12,000 lm" in finding.message and "288 lx" in finding.message
    passed = room_illuminance(_ctx({"RM-SHOP": 250, "living": 0}))
    assert [f.result.value for f in passed] == ["pass"]


def test_rooms_open_through_one_hole_are_graded_once():
    def box(x0, x1):
        return ((x0, 0), (x1, 0), (x1, 5), (x0, 5))

    def room(tag, storey, x0, x1, field):
        return SimpleNamespace(tag=tag, occupancy="office", storey=storey, clear_face=box(x0, x1),
                               area_m2=5.0 * (x1 - x0), field_area_m2=field)

    def graded(rooms, *floors):
        ctx = _ctx()
        ctx.model.rooms = rooms
        ctx.model.plan = SimpleNamespace(storeys=[
            SimpleNamespace(tag=tag, elevation=ft(z))
            for tag, z in (("one", 0), ("two", 10), ("three", 20))])
        ctx.model.floors = [SimpleNamespace(storey=storey, open_voids=(hole,),
                                            chases=(("FO", hole),) if chase else ())
                            for storey, hole, chase in floors]
        return [f.element_tags for f in room_illuminance(ctx)]

    shop, up = room("RM-SHOP", "one", 0, 4, 19.0), room("RM-UP", "two", 0, 4, 4.0)
    hole = box(1, 4)
    assert graded([shop, up], ("two", hole, False)) == [("RM-SHOP", "RM-UP")]
    assert graded([shop, up], ("two", hole, True)) == [("RM-SHOP",), ("RM-UP",)]  # a chase
    assert graded([shop, up], ("two", box(3, 4), False)) == [("RM-SHOP",), ("RM-UP",)]
    # Two rooms round the hole, and a third a further hole opens on: one volume, none lost.
    pair = [room("RM-W", "two", 0, 2, 1.0), room("RM-E", "two", 2, 4, 1.0)]
    top = room("RM-TOP", "three", 0, 4, 4.0)
    assert graded([shop, *pair, top], ("two", box(.5, 3.5), False), ("three", hole, False)) == [
        ("RM-SHOP", "RM-W", "RM-E", "RM-TOP")]
    # A room above the cut deck, or two storeys down past another room, is not under it.
    assert graded([shop, up, top], ("two", hole, False)) == [("RM-SHOP", "RM-UP"), ("RM-TOP",)]
    assert graded([shop, up, top], ("three", hole, False)) == [("RM-SHOP",), ("RM-UP", "RM-TOP")]
