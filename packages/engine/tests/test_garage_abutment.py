"""Where the starter's garage dies into the house, and the fill beside the basement's dig
(decision 174). Drift numbers are oracled against houses/starter/notes/garage_reads.md §4."""

from __future__ import annotations

from dataclasses import replace

import pytest

from typehaus.checks.code.mn_residential.slab_fill import slab_fill
from typehaus.checks.run import build_context
from typehaus.checks.structural.footing_bearing import footing_bearing
from typehaus.findings import Result
from typehaus.resolve.excavation import zone_plans
from typehaus.resolve.roof_flashing import roof_flashings
from typehaus.resolve.step_drift import drift_on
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


def test_garage_walls_take_no_house_rim_foam(ctx):
    """The garage stands beside FS-MAIN, its stem level with the house pour."""
    foam = [r for r in ctx.model.construction_returns if r.tag == "CR-RIM-FOAM"]
    storeys = {ctx.model.wall(r.element_tags[0]).storey for r in foam}
    assert len(foam) == 11 and "garage" not in storeys


def test_step_drift_matches_the_hand_note(ctx):
    drift = drift_on(ctx.model, "RF-GARAGE")
    assert drift.case == "leeward" and drift.upper == "RF-MAIN"
    assert drift.height_ft == pytest.approx(2.52, abs=0.01)
    assert drift.peak_psf == pytest.approx(51.7, abs=0.1)
    assert drift.width_ft == pytest.approx(10.1, abs=0.05)
    assert drift_on(ctx.model, "RF-MAIN") is None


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
    module = "typehaus.checks.code.mn_residential.slab_fill"
    monkeypatch.setattr(f"{module}.zone_plans", lambda dig: [
        (row.model_copy(update={"granular": False}), area) for row, area in zone_plans(dig)])
    assert result("SL-G-FLOOR") is Result.FAIL
