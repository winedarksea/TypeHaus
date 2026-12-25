"""``ceilings.finished_ceiling_at``: what is over a point, one row per kind of answer."""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from _winder_house import winder_plan
from test_flat_truss_ceiling import _light, _ranch, _soffit

from typehaus.model import FloorOpening, FloorOpeningPurpose, FollowRoof
from typehaus.quantities import ft, inch, pt
from typehaus.resolve import resolve
from typehaus.resolve.ceilings import CeilingIndex, finished_ceiling_at

_BOARD_M = inch(0.625).meters
_JOIST_M = inch(11.875).meters
_AT = (ft(10).meters, ft(3).meters)  # where test_flat_truss_ceiling._light stands


def _landing(tag: str, z_m: float):
    """A stair's gypsum landing underside over the ranch's x 9'-11', y 2'-4'."""
    ring = tuple((ft(x).meters, ft(y).meters) for x, y in ((9, 2), (11, 2), (11, 4), (9, 4)))
    return SimpleNamespace(tag=tag, members=(), undersides=(SimpleNamespace(
        role="landing", outline=ring, run_axis=(ring[0], ring[1]), z_start_m=z_m, z_end_m=z_m),))


def _stair_house():
    """The winder house: a study under a boarded deck, a 7' box in its south-west corner, the
    flight's well, and a second well (x 11'-13') with nothing over it."""
    plan = winder_plan()
    upper = [e.model_copy(update={"openings": (*e.openings, "FO-OPEN")})
             if e.tag == "FS-UPPER" else e for e in plan.storey_elements("upper")]
    well = FloorOpening(uid="FOOPEN0001", tag="FO-OPEN", purpose=FloorOpeningPurpose.STAIR,
                        cuts_ceiling_below=True, bearing_refs=(),
                        outline=tuple(pt(ft(x), ft(y)) for x, y in
                                      ((11, 2), (13, 2), (13, 4), (11, 4))))
    plan = plan.with_elements("upper", [well, *upper])
    return plan.with_elements("main", [*plan.storey_elements("main"), _soffit(ft(7), 1, 1)])


def test_the_face_over_a_point_and_what_it_is():
    model, _ = resolve(_stair_house())
    index = CeilingIndex(model)
    board = ft(20).meters - _JOIST_M - _BOARD_M
    for xy_ft, kind, z in (((5, 5), "board", board), ((2, 2), "soffit", ft(17).meters),
                           ((12, 3), "none", None)):
        over = finished_ceiling_at(index, "main", "RM-STUDY", tuple(ft(v).meters for v in xy_ft))
        assert (over.kind, over.z_m) == (kind, z if z is None else pytest.approx(z))
    # Under the flight: its board, raked with the climb to the west; the loft over it is open.
    low, high = (finished_ceiling_at(index, "main", "RM-STUDY", (inch(x).meters, inch(88).meters))
                 for x in (200, 150))
    assert {low.kind, high.kind} == {"stair"} and low.host.tag == "ST-W"
    assert low.z_m < high.z_m < board
    assert low.own_z_m is None  # a stair's board is not the room's own ceiling
    # Asked from above that board, the same point has no ceiling.
    assert finished_ceiling_at(index, "main", "RM-STUDY", (inch(200).meters, inch(88).meters),
                               above_m=high.z_m).kind == "none"


@pytest.mark.parametrize(("room", "kind"), [
    ({"ceiling": FollowRoof(roof_ref="RF")}, "sloped"),  # the room says it follows the roof
    (None, "roof"),  # a point in no room, under the same lined roof
])
def test_a_slope_is_read_at_the_point(room, kind):
    from typehaus.resolve.roof_geometry import roof_underside_depth_m

    model, _ = resolve(_ranch(frame="rafter", **(room or {"ceiling": FollowRoof(roof_ref="RF")})))
    if room is None:
        model.ceilings.clear()
        model.rooms.clear()
    over = finished_ceiling_at(CeilingIndex(model), "main", "RM-BED" if room else None,
                               (ft(10).meters, ft(3).meters))
    roof = model.roofs[0]
    bare = roof.ridge_z_m - ft(2).meters - roof_underside_depth_m(model, roof)
    assert (over.kind, over.host.tag) == (kind, "RF")
    assert over.z_m == pytest.approx(bare - _BOARD_M * (1.25 ** 0.5))


def test_corner_bead_stops_at_the_face_over_the_corner():
    from typehaus.resolve.drywall_trims import TrimContext, top_at

    boxed, _ = resolve(_ranch(_soffit(ft(7), 4, 4)))
    (room,) = boxed.rooms
    for corner_ft, z in (((5, 4), ft(7).meters), ((10, 10), ft(9).meters - _BOARD_M)):
        at = top_at(TrimContext(boxed, None), room, tuple(ft(v).meters for v in corner_ft), ())
        assert at == pytest.approx(z)


@pytest.mark.parametrize(("box_ft", "kind", "z_ft"), [
    (None, "stair", 7), (8, "stair", 7), (6, "soffit", 6)])
def test_the_lower_of_a_stair_and_what_hangs_under_a_slope(box_ft, kind, z_ft):
    box = () if box_ft is None else (_soffit(ft(box_ft), 9, 2),)
    model, _ = resolve(_ranch(*box, frame="rafter", ceiling=FollowRoof(roof_ref="RF")))
    model.stairs.append(_landing("ST", ft(7).meters))
    over = finished_ceiling_at(CeilingIndex(model), "main", "RM-BED", _AT)
    assert (over.kind, over.z_m) == (kind, pytest.approx(ft(z_ft).meters))


@pytest.mark.parametrize("serves", [None, "ST"])
def test_a_light_hangs_from_the_stair_over_it_unless_it_serves_that_stair(serves):
    """The lid of the stair it lights is not its ceiling; with no tread over that lid the light
    still finds the slope, and no mount finding is raised."""
    from typehaus.resolve.placeables import resolve_placeables
    from typehaus.resolve.sloped_ceiling import follow_roof_face_at

    light = _light().model_copy(update={"serves_stair": serves})
    model, _ = resolve(_ranch(light, frame="rafter", ceiling=FollowRoof(roof_ref="RF")))
    model.stairs.append(_landing("ST", ft(7).meters))
    model.canvas_objects.clear()
    findings = resolve_placeables(model.plan, model)
    (lamp,) = [o for o in model.canvas_objects if o.tag == "ED-LT"]
    z = follow_roof_face_at(model, "RM-BED", _AT)[0] if serves else ft(7).meters
    assert lamp.z_m == pytest.approx(z)
    assert not [f for f in findings if f.check_id == "integrity.ceiling_mount"]


@pytest.mark.parametrize(("kind", "xy_in"), [("stair", (150, 88)), ("none", (144, 36))])
def test_what_each_caller_does_where_the_room_has_no_ceiling_of_its_own(kind, xy_in):
    from typehaus.checks.mep.led_gear_access import concealment
    from typehaus.resolve.ceiling_boxes import _Stage
    from typehaus.resolve.device_drops import _ceiling_plane

    model, _ = resolve(_stair_house())
    index, xy = CeilingIndex(model), tuple(inch(v).meters for v in xy_in)
    assert finished_ceiling_at(index, "main", "RM-STUDY", xy).kind == kind
    # A drop is measured to the storey's ceiling plane, not to the stair or the floor above.
    box = SimpleNamespace(room="RM-STUDY", storey="main", z1_m=ft(11).meters)
    assert _ceiling_plane(model, box, xy, index) == pytest.approx(ft(19).meters)
    # Gear up the well wall is exposed, and a stair's underside takes no box.
    gear = SimpleNamespace(attachment_wall=None, mount=None, storey="main", position=xy,
                           body_z0_m=ft(19.9).meters)
    assert concealment(index, gear) is None
    assert _Stage(model, None)._face(xy, ft(11).meters, "main", "RM-STUDY") is None


def test_a_box_goes_on_the_board_it_can_reach():
    from typehaus.resolve.ceiling_boxes import _Stage

    model, _ = resolve(_ranch())
    board = ft(9).meters - _BOARD_M
    # The board of whatever room hangs it, as over an open well; never one past a bare deck.
    for room in ("RM-BED", "RM-ELSEWHERE"):
        face = _Stage(model, None)._face(_AT, ft(8).meters, "main", room)
        assert (face.z, face.room) == (pytest.approx(board), "RM-BED")
    ring = _landing("", 0.0).undersides[0].outline
    model.floors.append(SimpleNamespace(tag="FS-LOFT", deck_outline=ring, deck_voids=(),
                                        members=(), deck_z0_m=ft(8.5).meters))
    assert _Stage(model, None)._face(_AT, ft(8).meters, "main", "RM-BED") is None


def test_a_light_in_an_unlined_trussed_room_hangs_on_the_chord(starter_model):
    """The starter's garage has no ceiling: its lights hang on the trusses' bottom chords."""
    roof = next(r for r in starter_model.roofs if r.tag == "RF-GARAGE")
    lights = [o for o in starter_model.canvas_objects if o.tag.startswith("ED-Garage-LT")]
    assert lights and all(o.z_m == pytest.approx(roof.bearing_z_m) for o in lights)
