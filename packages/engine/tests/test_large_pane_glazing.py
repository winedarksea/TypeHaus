"""R308.4.3: all four conditions on one pane and one walking surface, or no hazard."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from typehaus.checks.code.residential.glazing import safety_glazing
from typehaus.findings import Result
from typehaus.model.types import WindowType
from typehaus.quantities import ft, inch


def _rect(x0_ft, y0_ft, x1_ft, y1_ft):
    x0, y0, x1, y1 = (v * 0.3048 for v in (x0_ft, y0_ft, x1_ft, y1_ft))
    return ((x0, y0), (x1, y0), (x1, y1), (x0, y1))


def _floor(tag, ring, top_in=0.0):
    return SimpleNamespace(tag=tag, storey="main", deck_outline=ring, open_voids=(),
                           deck_top_at=lambda x, y: inch(top_in).meters)


INSIDE = _floor("FS-IN", _rect(0, 0, 20, 12))


def _findings(*, width_in=48, height_in=48, sill_in=12, lites=1, floors=(INSIDE,),
              finish=None, tempered=False, **frame):
    """A window centred at x = 10' in a 6" wall on y = 0, the room to its north."""
    window = WindowType(tag="WT", width=inch(width_in), height=inch(height_in), lites=lites,
                        tempered=tempered)
    opening = SimpleNamespace(
        tag="WIN", kind="window", is_door=False, type_ref="WT", host_wall="W", lites=lites,
        width_m=inch(width_in).meters, height_m=inch(height_in).meters,
        sill_m=inch(sill_in).meters, center_along_m=ft(10).meters, doorway=None, **frame)
    wall = SimpleNamespace(tag="W", storey="main", thickness_m=inch(6).meters, base_ref_z_m=0.0,
                           z0_m=0.0, z1_m=ft(9).meters, top_z0_m=None, top_z1_m=None,
                           layers=(), depth_layers=lambda: [],
                           axis=[(0.0, 0.0), (ft(20).meters, 0.0)])
    room = SimpleNamespace(tag="RM", storey="main", occupancy="living", floor_finish=finish,
                           axis_face=_rect(0, 0, 20, 12), clear_face=_rect(0, 0, 20, 12),
                           finish_zones=(), floor_finish_exclusions=())
    plan = SimpleNamespace(
        library=SimpleNamespace(window_types=[window], door_types=[], materials=[]),
        storeys=[SimpleNamespace(tag="main", elevation=ft(0))], instances_of=lambda kind: [],
        project=SimpleNamespace(site=SimpleNamespace(grade=ft(-10))))
    model = SimpleNamespace(rooms=[room], openings=[opening], stairs=[], solids=[], plan=plan,
                            floors=list(floors), wall=lambda tag: wall)
    return safety_glazing(SimpleNamespace(plan=plan, model=model))


def _result(**kwargs):
    return [finding.result for finding in _findings(**kwargs)]


def test_a_large_low_pane_over_a_floor_fails_and_offers_the_rail():
    finding, = _findings()
    assert finding.result == Result.FAIL and finding.code_ref == "R308.4.3"
    assert "FS-IN" in finding.message and "50 lb/ft" in finding.message
    assert _result(tempered=True) == [Result.PASS]


@pytest.mark.parametrize("cleared", [
    {"width_in": 26},                                         # 8.7 sf
    {"sill_in": 18},                                          # bottom edge AT 18", not under
    {"width_in": 96, "height_in": 30, "sill_in": 6},          # top edge AT 36", not over
    {"floors": (_floor("FS-IN", _rect(0, 3.3, 20, 12)),)},    # floor 39.6" from the glass
])
def test_each_condition_alone_clears_it(cleared):
    assert _result(**cleared) == [Result.PASS]


def test_a_floor_just_inside_the_reach_still_counts():
    assert _result(floors=(_floor("FS-IN", _rect(0, 2.9, 20, 12)),)) == [Result.FAIL]


def test_each_lite_of_a_mulled_unit_is_its_own_pane():
    assert _result(width_in=78, lites=3) == [Result.PASS]     # 26 sf unit, 8.7 sf lites
    assert _result(width_in=96, lites=2) == [Result.FAIL]


def test_exposed_glass_is_read_from_a_stated_frame():
    # 30 x 48 is 10 sf of rough opening and 7.6 sf of glass inside a 3" frame.
    assert _result(width_in=30) == [Result.FAIL]
    assert _result(width_in=30, frame_face_width_m=inch(3).meters) == [Result.PASS]


def test_a_raised_deck_outside_is_a_walking_surface():
    deck = _floor("DECK", _rect(0, -8, 20, -0.5), top_in=15)
    assert _result(sill_in=30) == [Result.PASS]
    finding, = _findings(sill_in=30, floors=(INSIDE, deck))
    assert finding.result == Result.FAIL and "DECK" in finding.message


def test_an_unstated_finish_depth_is_unknown_only_where_it_decides():
    assert _result(sill_in=19, finish="mystery") == [Result.UNKNOWN]
    assert _result(sill_in=12, finish="mystery") == [Result.FAIL]
    assert _result(sill_in=24, finish="mystery") == [Result.PASS]
