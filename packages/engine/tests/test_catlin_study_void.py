"""The study void: the pieces that only work together (notes/study_void.md, attic_hook.md)."""

import dataclasses
from types import SimpleNamespace

import pytest

from typehaus.checks.structural.spiral_column import _grade
from typehaus.findings import Result
from typehaus.library import MYLEN_CONDOR_60_RISE, mylen_condor_60
from typehaus.library.placeables.appliances import ELECTRIC_HOIST_PA200
from typehaus.library.symbols.electric_hoist import JOIST_OFFSET_IN
from typehaus.quantities import inch, pt

IN = 0.0254


def _solid(model, tag):
    return next(s for s in model.solids if s.tag == tag)


@pytest.mark.catlin
def test_the_nook_post_stands_whole_on_the_spirals_beam_and_meets_its_own(catlin_model_ro):
    post, under, beam = (_solid(catlin_model_ro, tag)
                         for tag in ("P-S-NOOK", "BM-M-SPIRAL", "BM-S-NOOK-E"))
    assert post.z0_m == pytest.approx(under.z1_m)
    assert post.z1_m == pytest.approx(beam.z0_m)
    (lo, hi), (south, north) = (
        (min(y for _, y in s.outline), max(y for _, y in s.outline)) for s in (post, under))
    assert south - 1e-6 <= lo and hi <= north + 1e-6


@pytest.mark.catlin
@pytest.mark.parametrize(("south_in", "result"), [(0, Result.PASS), (1, Result.FAIL)])
def test_the_spirals_base_plate_stands_whole_on_its_beam(catlin_model_ro, south_in, result):
    """6" of plate on 7" of BM-M-SPIRAL: 1" off its line, half an inch hangs over."""
    stair = next(s for s in catlin_model_ro.stairs if s.tag == "ST-S2A")
    x, y = stair.spiral.center
    moved = dataclasses.replace(stair, spiral=dataclasses.replace(
        stair.spiral, center=(x, y - south_in * IN)))
    model = dataclasses.replace(catlin_model_ro, stairs=[moved])
    finding = _grade(SimpleNamespace(plan=catlin_model_ro.plan, model=model), moved)
    assert finding.result is result and "BM-M-SPIRAL" in finding.message, finding.message


@pytest.mark.catlin
def test_the_hoist_hangs_from_the_added_rafter(catlin_model_ro):
    hoist = catlin_model_ro.plan.by_tag("APPL-A-HOIST")
    assert hoist.type_ref == ELECTRIC_HOIST_PA200.tag
    station = hoist.position.xy_m[1] / IN + JOIST_OFFSET_IN[1]
    roof = next(r for r in catlin_model_ro.roofs if r.tag == "RF-HOUSE")
    lines = {round(m.p0[1] / IN, 2) for m in roof.members if m.category == "rafter"}
    assert min(lines, key=lambda y: abs(y - station)) == pytest.approx(30)
    assert station == pytest.approx(30, abs=0.1)


def test_a_kit_with_no_recorded_rise_range_is_refused():
    assert set(MYLEN_CONDOR_60_RISE) == {10, 12, 13}
    with pytest.raises(ValueError, match="14 treads"):
        mylen_condor_60(center=pt(inch(0), inch(0)), tread_count=14, platform_quadrant="nw",
                        platform_sides=("east",))


@pytest.mark.catlin
def test_the_nook_post_is_on_the_floor_plan(catlin_model_ro):
    from typehaus.emit.draw.floorplan import build_floorplan

    scene = build_floorplan(catlin_model_ro, "second")
    assert [node.tag for node in scene.nodes if getattr(node, "layer", "") == "S-COLS"] == [
        "P-S-NOOK", "P-S-LAND"]
