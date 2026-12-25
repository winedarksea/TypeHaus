"""The study void: the pieces that only work together (notes/study_void.md, attic_hook.md)."""

import pytest
from shapely.geometry import Polygon, box

from typehaus.library import MYLEN_CONDOR_60_RISE, mylen_condor_60
from typehaus.library.placeables.appliances import ELECTRIC_HOIST_PA200
from typehaus.library.symbols.electric_hoist import JOIST_OFFSET_IN
from typehaus.quantities import inch, pt

IN = 0.0254


def _solid(model, tag):
    return next(s for s in model.solids if s.tag == tag)


@pytest.mark.catlin
def test_the_nook_post_stands_on_its_block_and_meets_the_beam(catlin_model_ro):
    post, block, beam = (_solid(catlin_model_ro, tag)
                         for tag in ("P-S-NOOK", "BM-M-NOOK-BLK", "BM-S-NOOK-E"))
    assert post.z0_m == pytest.approx(block.z1_m)
    assert post.z1_m == pytest.approx(beam.z0_m)


@pytest.mark.catlin
def test_the_spirals_base_plate_stands_inside_the_three_ply_pack(catlin_model_ro):
    stair = next(s for s in catlin_model_ro.stairs if s.tag == "ST-S2A")
    authored = catlin_model_ro.plan.by_tag("ST-S2A").spiral
    x, y = (v / IN for v in authored.center.xy_m)
    floor = next(f for f in catlin_model_ro.floors if f.tag == "FS-S-EAST")
    pack = [m.p0[1] / IN for m in floor.members
            if m.category in ("joist", "sister_joist") and abs(m.p0[1] / IN - y) < 3]
    assert len(pack) == 3
    half = authored.base_plate_diameter.meters / IN / 2
    assert min(pack) - 2.3125 / 2 <= y - half and y + half <= max(pack) + 2.3125 / 2
    # The box closes the platform's strip where the ceiling is under 78".
    curb = next(o for o in catlin_model_ro.canvas_objects if o.tag == "FURN-A-STUDY-CURB")
    ys = [p[1] / IN for p in stair.spiral.platform]
    strip = box((x - 2) * IN, (y + 1.75) * IN, x * IN, max(ys) * IN)  # column face to north edge
    assert Polygon(curb.footprint).buffer(0.01 * IN).covers(strip)


@pytest.mark.catlin
def test_the_hoist_hangs_from_the_added_rafter(catlin_model_ro):
    hoist = catlin_model_ro.plan.by_tag("APPL-A-HOIST")
    assert hoist.type_ref == ELECTRIC_HOIST_PA200.tag
    station = hoist.position.xy_m[1] / IN + JOIST_OFFSET_IN[1]
    roof = next(r for r in catlin_model_ro.roofs if r.tag == "RF-HOUSE")
    lines = {round(m.p0[1] / IN, 2) for m in roof.members if m.category == "rafter"}
    assert min(lines, key=lambda y: abs(y - station)) == pytest.approx(36)
    assert station == pytest.approx(36, abs=0.1)


def test_a_kit_with_no_recorded_rise_range_is_refused():
    assert set(MYLEN_CONDOR_60_RISE) == {12, 13}
    with pytest.raises(ValueError, match="14 treads"):
        mylen_condor_60(center=pt(inch(0), inch(0)), tread_count=14, platform_quadrant="nw",
                        platform_sides=("east",))


@pytest.mark.catlin
def test_the_nook_post_is_on_the_floor_plan(catlin_model_ro):
    from typehaus.emit.draw.floorplan import build_floorplan

    scene = build_floorplan(catlin_model_ro, "second")
    assert [node.tag for node in scene.nodes if getattr(node, "layer", "") == "S-COLS"] == [
        "P-S-NOOK"]
