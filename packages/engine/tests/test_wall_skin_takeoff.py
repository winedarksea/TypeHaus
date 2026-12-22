"""The wall's skin over a truss bills by area and is sheeted from the plate up (#184)."""

from __future__ import annotations

import pytest

from typehaus.quantities import M_PER_IN
from typehaus.takeoff.envelope import wall_layer_areas

_SF = (12 * M_PER_IN) ** 2


def test_a_gables_cladding_bills_as_half_base_times_rise(catlin_model_ro):
    """W-G-N: a 24'-0" base under a 4:12 roof rises 4'-0" to the ridge, so 24 x 4 / 2 = 48 sf.
    The panel stands 7/8" outboard and laps its corners, hence the 2%."""
    areas = [area / _SF for wall, _layer, (_s, function, _m, _t), area
             in wall_layer_areas(catlin_model_ro)
             if wall.tag == "W-G-N" and function == "cladding"]
    below, *gable = areas
    assert sum(gable) == pytest.approx(48.0, rel=0.02)
    assert below > sum(gable)


def test_gable_sheets_start_at_the_plate_and_leave_the_walls_own_alone(catlin_model_ro):
    wall = catlin_model_ro.wall("W-G-N")
    own = next(lay for lay in catlin_model_ro.sheet_layouts if "W-G-N" in lay.wall_tags)
    gable = next(lay for lay in catlin_model_ro.skin_sheet_layouts if "W-G-N" in lay.wall_tags)
    assert not own.skin and gable.skin == "gable"
    assert own.z1 <= wall.z1_m + 1e-6
    assert {round(p.z0, 6) for p in gable.pieces} == {round(wall.z1_m, 6)}
    # Every joint on a gable-truss vertical, 16" on centre.
    assert gable.vertical_breaks and all(b.backed for b in gable.vertical_breaks)
    eaves = [lay for lay in catlin_model_ro.skin_sheet_layouts if lay.skin == "eave"]
    assert eaves and {p.kind for lay in eaves for p in lay.pieces} == {"short"}
