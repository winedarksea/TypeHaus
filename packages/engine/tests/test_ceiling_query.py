"""``ceilings.finished_ceiling_at``: what is over a point, one row per kind of answer."""

from __future__ import annotations

import pytest
from _winder_house import winder_plan
from test_flat_truss_ceiling import _ranch, _soffit

from typehaus.model import FloorOpening, FloorOpeningPurpose, FollowRoof
from typehaus.quantities import ft, inch, pt
from typehaus.resolve import resolve
from typehaus.resolve.ceilings import CeilingIndex, finished_ceiling_at

_BOARD_M = inch(0.625).meters
_JOIST_M = inch(11.875).meters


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
