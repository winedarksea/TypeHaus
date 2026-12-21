"""Escape wells derived off the WindowWellStandard (decision #172): the starter's well, and
the R310.2.3 family graded off the record."""

from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace

import pytest

from typehaus.checks.code.mn_residential.window_well import (
    _grade,
    well_cover,
    well_drainage,
    well_ladder,
)
from typehaus.findings import Result

IN = 0.0254


@pytest.fixture(scope="module")
def starter(starter_dir):
    from typehaus.resolve import resolve
    from typehaus.source import load_plan

    plan = load_plan(starter_dir).plan
    model, _ = resolve(plan)
    return plan, model


@pytest.fixture(scope="module")
def well(starter):
    return starter[1].window_wells[0]


def _ctx(plan, *records):
    return SimpleNamespace(plan=plan, profile=None, model=SimpleNamespace(window_wells=records))


def test_the_starter_well_is_derived_off_the_opening_and_the_coursing(starter, well):
    """RO 30" + 2 x 6" rounds to 8 half-blocks (47"); 15 courses on the bed bottom plus the
    2" cap put the rim 4.6" over the -24" grade at the wall, 50" over the floor: a ladder."""
    _plan, model = starter
    assert well.opening_tag == "WIN-B-EGRESS" and well.construction == "segmental_block"
    assert well.width_m / IN == pytest.approx(47.0)
    assert well.projection_m / IN == pytest.approx(36.0)
    assert well.floor_z_m / IN == pytest.approx(-69.375)  # sill (-65.375) less 4"
    assert well.bottom_z_m / IN == pytest.approx(-81.375)
    assert well.courses == 15 and well.rim_z_m / IN == pytest.approx(-19.375)
    assert well.depth_m / IN == pytest.approx(50.0)
    assert well.swing_clear is True and well.ladder_rungs == 4
    # Hand count: each course's centreline run / 11.75", rounded up, summed.
    runs = [(47 + 2 * k * 0.5 + 6.75) + 2 * (36 + k * 0.5 + 6.75 / 2) for k in range(15)]
    assert well.units == sum(-(-r // 11.75) for r in runs)
    categories = {s.category for s in model.solids if s.host_ref == well.tag}
    assert {"window_well_wall", "window_well_cap", "window_well_stone",
            "window_well_drain_column", "window_well_cover", "window_well_ladder"} <= categories
    # The cover's high edge lands on the foundation wall, under the siding.
    cover = next(s for s in model.solids if s.host_ref == well.tag
                 and s.category == "window_well_cover")
    assert cover.z1_m <= model.wall("W-103E").z0_m


def test_a_window_in_bare_concrete_takes_a_buck_and_wrap(starter):
    """The flashing advisory closes: the buck is cast in, the membrane wraps it."""
    _plan, model = starter
    ours = {s.category for s in model.solids if s.host_ref == "WIN-B-EGRESS"}
    assert {"opening_buck", "opening_termination_bar", "opening_flashing_membrane",
            "opening_sill_pan"} <= ours
    assert next(o for o in model.openings if o.tag == "WIN-B-EGRESS").window_seat is not None


def test_a_sash_that_cannot_open_fully_fails(well):
    finding = _grade(replace(well, swing_clear=False), "R310.2.3")
    assert finding.result is Result.FAIL and "casement" in finding.message


def test_a_deep_well_derives_a_ladder_and_grades_its_rungs(starter, well):
    from typehaus.resolve.window_well_solids import well_solids
    from typehaus.resolve.window_wells import WellFrame, window_well_standard

    plan, model = starter
    standard = window_well_standard(plan)
    element = plan.by_tag(well.tag)
    built = well_solids(SimpleNamespace(solids=[]), WellFrame(model.wall(well.wall_tag)),
                        well.storey, element, standard, standard.row(None),
                        centre=1.0, width=well.width_m, projection=well.projection_m,
                        courses=16, rim_z=well.floor_z_m + 52 * IN, floor_z=well.floor_z_m,
                        bottom_z=well.bottom_z_m, liner_z0=well.bottom_z_m, bed=None,
                        head_z=well.sill_z_m + 0.9, depth=52 * IN, grade=well.grade_m)
    assert built.ladder_rungs == 4
    assert any(s.category == "window_well_ladder" for s in built.solids)
    deep = replace(well, rim_z_m=well.floor_z_m + 52 * IN, ladder_rungs=0)
    assert [f.result for f in well_ladder(_ctx(plan, deep))] == [Result.FAIL]
    laddered = replace(deep, ladder_rungs=4, ladder_rung_width_m=12 * IN,
                       ladder_spacing_m=12 * IN, ladder_projection_m=3.5 * IN,
                       ladder_encroachment_m=5 * IN)
    assert [f.result for f in well_ladder(_ctx(plan, laddered))] == [Result.PASS]
    narrow = replace(laddered, ladder_rung_width_m=10 * IN)
    assert [f.result for f in well_ladder(_ctx(plan, narrow))] == [Result.FAIL]


@pytest.mark.parametrize("drain, tile, expected", [
    ("stone_to_footing_drain", True, Result.PASS),
    ("standpipe", True, Result.PASS),
    ("standpipe", False, Result.FAIL),
    ("stone_bed", True, Result.UNKNOWN),  # ML soil is not Group I: an approved alternative
])
def test_the_drain_matrix(starter, well, drain, tile, expected):
    plan, _model = starter
    record = replace(well, drain=drain, drain_tile=tile)
    assert [f.result for f in well_drainage(_ctx(plan, record))] == [expected]


def test_a_cover_that_does_not_release_from_inside_fails(starter, well):
    plan, _model = starter
    assert [f.result for f in well_cover(_ctx(plan, well))] == [Result.PASS]
    locked = replace(well, cover_releasable=False)
    assert [f.result for f in well_cover(_ctx(plan, locked))] == [Result.FAIL]
