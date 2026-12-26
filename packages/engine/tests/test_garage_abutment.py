"""Where the starter's garage dies into the house, and the fill beside the basement's dig
(decision 174). Drift numbers are oracled against houses/starter/notes/garage_reads.md §4."""

from __future__ import annotations

from dataclasses import replace

import pytest

from typehaus.checks.code.residential.slab_fill import slab_fill
from typehaus.checks.run import build_context
from typehaus.checks.structural.footing_bearing import footing_bearing
from typehaus.emit.draw.structural_common import truss_snow
from typehaus.findings import Result
from typehaus.resolve.excavation import zone_plans
from typehaus.resolve.roof_flashing import roof_flashings
from typehaus.resolve.step_drift import drifts_on, mean_psf, surcharge_psf
from typehaus.source.loader import load_plan


@pytest.fixture(scope="module")
def ctx(starter_dir):
    return build_context(load_plan(starter_dir).plan, starter_dir)[0]


def test_siding_stops_over_the_garage_roof_and_flashing_follows(ctx):
    flash = [f for f in roof_flashings(ctx.model, 0.14) if f.roof == "RF-GARAGE"]
    assert {f.wall for f in flash if f.kind == "step"} == {"W-102", "W-202", "W-202N"}
    assert sum(f.count for f in flash if f.kind == "kickout") == 1  # the south eave only
    wall = ctx.model.wall("W-102")
    pieces = [ly for ly in wall.layers if ly.function == "cladding"]
    inside = [ly for ly in pieces if ly.bottom_plane is None]
    assert len(pieces) == 3 and len(inside) == 1
    assert max(y for _x, y in inside[0].polygon) < 4 * 0.3048  # none inside the garage


def test_the_west_truss_spans_the_garage_clear_of_the_lining(ctx):
    """W-1G-W/-WS are board with no studs: a common truss stands against them, on W-1G-S/-N."""
    roof = next(r for r in ctx.model.roofs if r.tag == "RF-GARAGE")
    end = next(m for m in roof.members if m.child_key == "truss-000")
    board = max(x for w in ("W-1G-W", "W-1G-WS") for layer in ctx.model.wall(w).layers
                for x, _y in layer.polygon)
    assert not end.truss.gable
    assert end.p0[0] - 0.0381 / 2 == pytest.approx(board, abs=1e-6)


def test_garage_walls_take_no_house_rim_foam(ctx):
    """The garage stands beside FS-MAIN, its stem level with the house pour."""
    foam = [r for r in ctx.model.construction_returns if r.tag == "CR-RIM-FOAM"]
    storeys = {ctx.model.wall(r.element_tags[0]).storey for r in foam}
    assert len(foam) == 11 and "garage" not in storeys


def test_step_drift_matches_the_hand_note(ctx):
    (drift,) = drifts_on(ctx.model, "RF-GARAGE")  # three walls stacked on one face line
    assert drift.case == "leeward" and drift.upper == "RF-MAIN"
    assert drift.height_ft == pytest.approx(2.52, abs=0.01)
    assert drift.peak_psf == pytest.approx(51.7, abs=0.1)
    assert drift.width_ft == pytest.approx(10.1, abs=0.05)
    assert drifts_on(ctx.model, "RF-MAIN") == ()


def test_a_roof_in_a_corner_takes_a_drift_off_each_wall(monkeypatch):
    """A lean-to under two walls at 90 degrees read one, square to the first by name.

    50 psf ground, 20.5 pcf (garage_reads.md §4's formula). Leeward off 50' of roof square to
    the west wall: 0.43 x 3.684 x 2.783 - 1.5 = 2.91'; off 44' square to the north one: 2.73'.
    """
    from types import SimpleNamespace as NS

    from typehaus.resolve import roof_snow, step_drift
    from typehaus.resolve.roof_planes import RoofJunction, RoofPlane

    monkeypatch.setattr(step_drift, "roof_snow_thermal_factor", lambda *_a: 1.0)

    def ring(x0, y0, x1, y1):
        return [(x * 0.3048, y * 0.3048) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]

    def edge(wall, *ends):
        return RoofJunction("sidewall", *((x * 0.3048, y * 0.3048, 3.0) for x, y in ends),
                            None, wall=wall)

    low = NS(tag="LOW", footprint=ring(0, 0, 20, 14), host_roof=None, planes=(), ridge_z_m=3.0,
             junctions=(edge("W-W", (0, 0), (0, 14)), edge("W-A-N", (0, 14), (20, 14))))
    high = NS(tag="HIGH", footprint=ring(-30, 0, 20, 44), host_roof=None, ridge_z_m=9.0,
              planes=(RoofPlane("p", tuple(ring(-30, 0, 20, 44)), (0.0, 0.0, 9.0)),),
              junctions=())
    walls = {"W-W": NS(tag="W-W", axis=((0.0, 0.0), (0.0, 4.2))),
             "W-A-N": NS(tag="W-A-N", axis=((0.0, 4.2672), (6.0, 4.2672)))}
    model = NS(roofs=[low, high], wall=walls.get,
               plan=NS(project=NS(site=NS(ground_snow_load_psf=50.0))))
    west, north = drifts = drifts_on(model, "LOW")
    assert (west.walls, north.walls) == (("W-W",), ("W-A-N",))
    assert west.normal == pytest.approx((1, 0)) and north.normal == pytest.approx((0, -1))
    assert west.height_ft == pytest.approx(2.91, abs=0.01)
    assert north.height_ft == pytest.approx(2.73, abs=0.01)
    # At the wall the header under it carries that wall's peak, however far from the other.
    far_east = (19 * 0.3048, 14 * 0.3048)
    assert surcharge_psf(drifts, far_east) == pytest.approx(north.peak_psf)
    assert mean_psf(drifts, far_east, (20 * 0.3048, 14 * 0.3048)) == pytest.approx(north.peak_psf)
    assert surcharge_psf(drifts, (0.0, 4.2672)) == pytest.approx(west.peak_psf)  # not the sum
    # A truss clear of the west drift whose far end dies into the north wall carries its peak.
    monkeypatch.setattr(roof_snow, "roof_snow_thermal_factor", lambda *_a: 1.0)
    low.members = [NS(category="roof_truss", child_key="t", p0=(far_east[0], 0.0), p1=far_east)]
    low.ridge_direction = "x"
    (load,) = truss_snow(model, low, None)
    assert load.drift_psf == pytest.approx(north.peak_psf)


def test_a_footing_over_the_cut_face_fails(ctx):
    assert {f.result for f in footing_bearing(ctx)} == {Result.PASS}
    solids = ctx.model.solids
    index = next(i for i, s in enumerate(solids) if s.tag == "FT-GF-N3")
    kept = solids[index]
    solids[index] = replace(kept, z0_m=kept.z0_m + 0.6, z1_m=kept.z1_m + 0.6)
    try:
        failed = [f for f in footing_bearing(ctx) if f.result is Result.FAIL]
        assert failed and "FT-GF-N3" in failed[0].element_tags
    finally:
        solids[index] = kept


def test_slab_fill_reads_the_zone_and_fails_on_native(ctx, monkeypatch):
    def result(tag):
        return next(f.result for f in slab_fill(ctx) if tag in f.message)

    # Under the house the bank stands: the lay-back is cut outside the outline only.
    assert not any("SL-B-FLOOR" in f.message for f in slab_fill(ctx))
    assert result("SL-G-FLOOR") is Result.UNKNOWN  # 94" of stone, no approval yet
    module = "typehaus.checks.code.residential.slab_fill"
    monkeypatch.setattr(f"{module}.zone_plans", lambda dig: [
        (row.model_copy(update={"granular": False}), area) for row, area in zone_plans(dig)])
    assert result("SL-G-FLOOR") is Result.FAIL


def test_sill_anchors_stand_in_a_plate_and_never_in_a_garage_door(ctx):
    """R403.1.6: two in every plate piece, 3 1/2" to 12" from its ends; none on a door's curb."""
    from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG as config
    from typehaus.joints.sills import mudsill_anchor_stations

    category, inch = config.sill_plate_takeoff_category, 0.0254
    front = ctx.model.wall("W-1G-S")
    spots = [s.point_m[0] for s in mudsill_anchor_stations(
        ctx.model, config.sill_plate_anchors, category)
        if s.storey == front.storey and abs(s.point_m[1] - front.axis[0][1]) < front.thickness_m
        and min(front.axis[0][0], front.axis[1][0]) <= s.point_m[0]
        <= max(front.axis[0][0], front.axis[1][0])]
    way = 1 if front.axis[1][0] > front.axis[0][0] else -1
    doors = [(front.axis[0][0] + way * o.center_along_m, o.width_m / 2)
             for o in ctx.model.openings if o.host_wall == front.tag and o.is_door]
    assert len(doors) == 2
    assert not [x for x in spots for centre, half in doors if abs(x - centre) < half]
    pieces = [sorted((m.p0[0], m.p1[0])) for m in front.members
              if m.child_key.startswith("plate-bottom")]
    assert len(pieces) == 3  # one each side of the doors, one between
    for lo, hi in pieces:
        mine = sorted(x for x in spots if lo <= x <= hi)
        assert len(mine) >= 2
        assert all(3.5 * inch <= gap <= 12 * inch for gap in (mine[0] - lo, hi - mine[-1]))


def test_a_braced_pier_at_its_minimum_holds_the_door_off_the_stud_module(ctx):
    """D-G2 cuts a stud more than it needs: every module station shorts a CS-G pier."""
    from typehaus.checks.structural.door_module import door_framing_module

    found = [f for f in door_framing_module(ctx) if "D-G2" in f.element_tags]
    assert [f.result for f in found] == [Result.PASS]
    assert "BWP-1G-S-0270" in found[0].message and "R602.10.5" in found[0].message


def test_the_house_door_meets_the_garage_board_and_sheds_no_weather(ctx):
    """D-108's outside face is the R302.6 board's; its casing lies on it, under the truss."""
    door = next(o for o in ctx.model.openings if o.tag == "D-108")
    boards = {b.name: b for b in door.doorway.exterior_placement.boards}
    casing, inch = boards["exterior-casing-head"], 0.0254
    assert abs(casing.normal_m) - casing.depth_m / 2 == pytest.approx(1.4375 * inch)
    truss = min(m.z0_m for r in ctx.model.roofs if r.tag == "RF-GARAGE" for m in r.members
                if m.category == "roof_truss")
    assert casing.z_m + casing.height_m / 2 < truss
    assert not [s for s in ctx.model.solids if s.host_ref == "D-108" and "flashing" in s.category]
