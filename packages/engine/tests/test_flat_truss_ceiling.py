"""The ceiling a room, an alarm and a light read where a roof, not a deck, is overhead."""

from __future__ import annotations

import pytest
from test_roof_eave_blocking import PLATE_TOP_FT, _plan

from typehaus.model import (
    Alarm,
    Assembly,
    ElectricalDevice,
    FollowRoof,
    Layer,
    LayerFunction,
    Mount,
    MountKind,
    Node,
    Roof,
    Room,
    Soffit,
    Wall,
    ft,
    inch,
    pt,
)
from typehaus.model.enums import AlarmKind, DeviceKind, Occupancy
from typehaus.resolve import resolve


def _soffit(underside, *corner):
    """A 2' x 2' box whose underside is ``underside`` over the floor, its near corner in feet."""
    x, y = corner
    return Soffit(uid="SF00000001", tag="SF", underside_elevation=underside, outline=(
        pt(ft(x), ft(y)), pt(ft(x + 2), ft(y)), pt(ft(x + 2), ft(y + 2)), pt(ft(x), ft(y + 2))))


def _ranch(*more, porch: bool = False, frame: str = "truss", **room):
    """The 20'x14' box, its roof lined with 5/8" board, one bedroom in it; ``porch`` lists an
    unlined roof over two posts' walls to the south before it."""
    plan = _plan(eave_blocking=None, frame=frame)
    walls, roof = plan.library.assemblies
    board = Layer(name="gwb", material_ref="wood", thickness=inch(0.625),
                  function=LayerFunction.FINISH)
    lined = roof.model_copy(update={"default_lining": (board,)})
    library = plan.library.model_copy(update={"assemblies": (
        walls, lined, Assembly(tag="PORCH", layers=roof.layers))})
    bedroom = Room(uid="RM00000001", tag="RM-BED", seed=pt(ft(10), ft(7)),
                   occupancy=Occupancy.BEDROOM, floor_finish="wood", **room)
    elements = [*plan.storey_elements("main"), bedroom, *more]
    if porch:
        nodes = [Node(uid=f"N00000001{i}", tag=f"N-P{i}", position=pt(ft(x), ft(y)))
                 for i, (x, y) in enumerate(((0, -8), (20, -8), (0, 1), (20, 1)))]
        beams = [Wall(uid=f"W00000001{i}", tag=f"W-P{i}", start_node=f"N-P{i}",
                      end_node=f"N-P{i + 1}", assembly="EXT", top=ft(PLATE_TOP_FT))
                 for i in (0, 2)]
        main = next(e for e in elements if isinstance(e, Roof))
        over = main.model_copy(update={"uid": "RF00000002", "tag": "RF-PORCH", "assembly": "PORCH",
                                       "bearing_refs": ("W-P0", "W-P2")})
        elements = [*nodes, *beams, over, *elements]
    return plan.model_copy(update={"library": library}).with_elements("main", elements)


def test_the_roof_over_the_room_hangs_its_ceiling_whichever_is_listed_first():
    model, _ = resolve(_ranch(porch=True))
    assert [r.tag for r in model.roofs] == ["RF-PORCH", "RF"]
    (ceiling,) = model.ceilings
    assert ceiling.room_ref == "RM-BED" and [ly.name for ly in ceiling.layers] == ["gwb"]


def test_a_room_under_flat_trusses_has_a_clear_height_with_none_authored():
    model, _ = resolve(_ranch())
    (room,) = model.rooms
    # 9'-0" plate, less the 5/8" board: the slabless box's floor is its storey datum.
    assert room.clear_height_m == pytest.approx(ft(PLATE_TOP_FT).meters - inch(0.625).meters)
    assert room.clear_height_m == pytest.approx(model.ceilings[0].z0_m)


@pytest.mark.parametrize(("underside", "head_ft", "boxed_sf"), [
    (inch(0), None, 0.0),  # floor to ceiling: a chase stands in the room, it is not its ceiling
    (ft(7), 7.0, 4.0),
])
def test_only_a_soffit_with_head_under_it_lowers_the_room(underside, head_ft, boxed_sf):
    (room,) = resolve(_ranch(_soffit(underside, 4, 4)))[0].rooms
    full = ft(PLATE_TOP_FT).meters - inch(0.625).meters
    assert room.clear_height_m == pytest.approx(full if head_ft is None else ft(head_ft).meters)
    assert room.soffit_area_m2 / 0.09290304 == pytest.approx(boxed_sf)


def test_an_alarm_hangs_from_the_face_over_it_not_the_rooms_lowest():
    alarm = Alarm(uid="AL00000001", tag="AL", kind=AlarmKind.SMOKE, room="RM-BED",
                  position=pt(ft(5), ft(5)))
    board = ft(PLATE_TOP_FT).meters - inch(0.625).meters
    for corner, z in (((12, 8), board), ((4, 4), ft(7).meters)):  # beside the box, under it
        model, _ = resolve(_ranch(_soffit(ft(7), *corner), alarm))
        assert model.alarm_heads[0].z == pytest.approx(z)


def _light(**mount):
    return ElectricalDevice(uid="ED00000001", tag="ED-LT", kind=DeviceKind.LIGHT,
                            room="RM-BED", position=pt(ft(10), ft(3)),
                            mount=Mount(kind=MountKind.CEILING, **mount))


@pytest.mark.parametrize("flat_at", [
    None,  # 4' south of the ridge, so 2' under it at 6:12
    ft(9.5),  # the flat caps the slope there
])
def test_a_ceiling_light_with_no_height_hangs_from_the_slope_over_it(flat_at):
    from typehaus.resolve.roof_geometry import roof_underside_depth_m

    follows = FollowRoof(roof_ref="RF", flat_at=flat_at)
    model, _ = resolve(_ranch(_light(), frame="rafter", ceiling=follows))
    light = next(o for o in model.canvas_objects if o.tag == "ED-LT")
    roof = model.roofs[0]
    slope = roof.ridge_z_m - ft(2).meters - roof_underside_depth_m(model, roof, "RM-BED")
    assert light.z_m == pytest.approx(slope if flat_at is None else flat_at.meters)


def test_a_ceiling_light_under_a_roof_with_no_underside_is_an_error():
    plan = _ranch(_light(), frame="rafter", ceiling=FollowRoof(roof_ref="RF-GONE"))
    _, findings = resolve(plan)
    (finding,) = [f for f in findings if f.check_id == "integrity.ceiling_mount"]
    assert finding.element_tags == ("ED-LT",) and "RF-GONE" in finding.message
