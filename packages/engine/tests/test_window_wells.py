"""Escape wells derived off the WindowWellStandard (decision #172): a covered block well on the
starter's north wall, and the R310.2.3 family graded off the record. The starter's own cast
court is ``test_cast_well.py``."""

from __future__ import annotations

import math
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
    """The starter with the library's block well under a 30x36 casement in ``W-B-N``."""
    from typehaus.library import BLOCK_WELL_STANDARD
    from typehaus.model import Window, WindowWell, WindowWellStandard, from_node
    from typehaus.quantities import inch
    from typehaus.resolve import resolve
    from typehaus.source import load_plan

    plan = load_plan(starter_dir).plan
    old = {e.tag: e for e in plan.elements["basement"]
           if isinstance(e, (WindowWell, WindowWellStandard)) or e.tag == "WIN-B-EGRESS"}
    kept = tuple(e for e in plan.elements["basement"] if e.tag not in old)
    block = (Window(uid=old["WIN-B-EGRESS"].uid, tag="WIN-B-EGRESS", host="W-B-N",
                    type_ref="WT-3036", position=from_node("N-B-3", inch(72)),
                    sill_height=inch(44)),
             WindowWell(uid="7FKA7GA80D", tag="WW-B-EGRESS", serves_opening="WIN-B-EGRESS",
                        drain="stone_to_footing_drain"),
             BLOCK_WELL_STANDARD.model_copy(update={"uid": old["WINDOW-WELL-STANDARD"].uid}))
    plan = plan.model_copy(update={"elements": {**plan.elements, "basement": kept + block}})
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


def _depths(model, well, solid):
    """``(depth off the house wall, z)`` of every vertex of the drawn ladder, inches."""
    from typehaus.resolve.window_wells import WellFrame

    frame = WellFrame(model.wall(well.wall_tag))
    face, out = frame.xy(0.0, frame.face), frame.outward
    return [(((x - face[0]) * out[0] + (y - face[1]) * out[1]) / IN, z / IN)
            for x, y, z in solid.body_mesh.positions]


def test_the_ladder_stands_on_the_front_wall_clear_of_the_sash(starter, well):
    """Hand count: 36 + 2 x 1/2 - 3 1/2 - 3/4 = 32 3/4" clear at the floor."""
    from shapely.geometry import Polygon

    _plan, model = starter
    ladder = next(s for s in model.solids if s.category == "window_well_ladder")
    points = _depths(model, well, ladder)
    assert min(d for d, _z in points) == pytest.approx(32.75)
    assert well.ladder_clear_m / IN == pytest.approx(32.75)
    assert well.ladder_encroachment_m / IN == pytest.approx(3.25)
    assert not Polygon(well.ladder_ring).intersects(Polygon(well.swing_ring))
    assert Polygon(well.outer_ring).contains(Polygon(well.ladder_ring))
    bottom = well.bottom_z_m / IN
    for d, z in points:  # course k's face is 36 + k/2, and it is 4" tall
        assert d <= 36 + 0.5 * min(int((z - bottom) / 4 + 1e-6), well.courses - 1) + 1e-6
    assert ladder.z0_m == pytest.approx(well.floor_z_m)
    assert ladder.z1_m < well.rim_z_m


def test_a_sash_that_reaches_the_ladder_fails_and_names_it(starter, monkeypatch):
    import copy

    from typehaus.resolve import window_wells

    model = copy.copy(starter[1])
    model.solids, model.window_wells = [], []
    monkeypatch.setattr(window_wells, "_sash", lambda *_a: (40 * IN, 34 * IN))
    window_wells.resolve_window_wells(model)
    record = model.window_wells[0]
    assert record.ladder_clear_m < record.sash_m < record.projection_m
    assert record.swing_clear is False
    finding = _grade(record, "R310.2.3")
    assert finding.result is Result.FAIL and "ladder" in finding.message


def test_a_liner_takes_a_plumb_ladder(starter, well):
    from typehaus.resolve.window_well_solids import well_solids
    from typehaus.resolve.window_wells import WellFrame, window_well_standard

    plan, model = starter
    standard = window_well_standard(plan)
    built = well_solids(SimpleNamespace(solids=[]), WellFrame(model.wall(well.wall_tag)),
                        well.storey, plan.by_tag(well.tag), standard,
                        standard.row("corrugated_steel"), centre=1.0, width=50 * IN,
                        projection=36 * IN, courses=0, rim_z=well.rim_z_m, floor_z=well.floor_z_m,
                        bottom_z=well.bottom_z_m, liner_z0=well.rim_z_m - 48 * IN, bed=None,
                        head_z=well.sill_z_m + 0.9, depth=well.depth_m, grade=well.grade_m)
    ladder = next(s for s in built.solids if s.category == "window_well_ladder")
    points = _depths(model, well, ladder)
    floor = well.floor_z_m / IN
    for level in (floor, floor + 49):  # the rail's foot and top
        assert min(d for d, z in points if abs(z - level) < 1e-6) == pytest.approx(31.75)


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


def test_a_cut_names_the_well_it_is_through():
    from shapely.geometry import box

    from typehaus.emit.draw.detail_ground import dug
    from typehaus.emit.draw.section_poche import Cut
    from typehaus.resolve.geometry_slice import CutPlane

    def well(x, cast):
        ring = ((x, 0.0), (x + 1.0, 0.0), (x + 1.0, 1.0), (x, 1.0))
        return SimpleNamespace(inner_ring=ring, floor_z_m=-1.0, rim_z_m=0.0, cast=cast,
                               name="Window well" if cast is None else "Sunken patio")

    model = SimpleNamespace(window_wells=[well(0.0, None), well(5.0, object())],
                            walls=[], solids=[])
    for x, words in ((0.5, "Window well"), (5.5, "Sunken patio")):
        plane = CutPlane("y", x, perp_index=0, u_index=1)
        _nodes, [said] = dug(model, plane, None, Cut(solid=box(200.0, 0.0, 201.0, 1.0)), [])
        assert said.text.startswith(words)
        # beside a window's head the words run into the wall's own; the sill says them
        cut = Cut(solid=box(200.0, 0.0, 201.0, 1.0))
        assert dug(model, plane, None, cut, [], "head")[1] == []
        assert len(dug(model, plane, None, cut, [], "sill")[1]) == 1


@pytest.mark.parametrize("side", ["east", "west", "south"])
def test_a_court_notch_is_cut_the_same_on_a_skew_wall(side) -> None:
    """World bounds overshot a rotated court: the notch missed its wall or cut a wedge."""
    from typehaus.model.window_well import WellNotch
    from typehaus.quantities import m
    from typehaus.resolve.window_well_cast import _Box, _notch

    def court(degrees):  # a south-facing house wall, turned
        c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
        frame = SimpleNamespace(origin=(0.0, 0.0), along=(c, s), outward=(s, -c), face=0.0)
        frame.xy = lambda a, d: (a * c + d * s, a * s - d * c)
        return _Box(frame, 0.0, 2.0, 1.5, 0.2)

    def cut(degrees):
        box = court(degrees)
        inside = {"east": [(1.0, 0.4), (1.0, 1.2)], "west": [(-1.0, 0.4), (-1.0, 1.2)],
                  "south": [(-0.5, 1.5), (0.5, 1.5)]}[side]
        read = 0 if side == "south" else 1
        start, end = (m(box.frame.xy(*p)[read]) for p in inside)
        return _notch(box, WellNotch(side=side, start=start, end=end, sill_elevation=m(0)))

    assert cut(0).area == pytest.approx((1.0 if side == "south" else 0.8) * 0.2)
    assert cut(30).symmetric_difference(cut(0)).area < 1e-9
    north = WellNotch(side="north", start=m(0), end=m(1), sill_elevation=m(0))
    assert _notch(court(30), north) is None  # the house's own side
