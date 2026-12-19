"""The starter's dormer (decision #160): planes, junctions, framing, flashing, headroom, J."""

from __future__ import annotations

import copy
from dataclasses import replace

import pytest
from _helpers import check_context

from typehaus.checks.registry import run_checks
from typehaus.findings import Result
from typehaus.source.loader import load_plan
from typehaus.takeoff.roofing import roofing_rows

_IN = 0.0254
_IDS = ("integrity.dormer", "structural.roof_opening_framing",
        "structural.parallel_wall_support", "code.R905_2_8_2_valley_lining",
        "code.R903_2_1_wall_roof_flashing", "integrity.siding_roof_clearance")


@pytest.fixture(scope="module")
def ctx(starter_dir):
    return check_context(plan=load_plan(starter_dir).plan)


@pytest.fixture(scope="module")
def results(ctx):
    out: dict[str, list] = {}
    for finding in run_checks(ctx, only=(*_IDS, "code.R305_ceiling_height")).findings:
        out.setdefault(finding.check_id, []).append(finding)
    return out


def _roof(ctx, tag):
    return next(r for r in ctx.model.roofs if r.tag == tag)


def test_dormer_cuts_one_hole_and_two_valleys(ctx) -> None:
    host, dormer = _roof(ctx, "RF-MAIN"), _roof(ctx, "RF-DM-S")
    assert sum(len(p.holes) for p in host.planes) == 1
    assert dormer.host_roof == "RF-MAIN" and dormer.clip_planes
    kinds = sorted(j.kind for j in host.junctions)
    assert kinds == ["headwall", "headwall", "sidewall", "sidewall", "valley", "valley"]
    # Each front-wall half takes its own stretch of the apron.
    assert {j.wall for j in host.junctions if j.kind == "headwall"} == {"W-DM-F", "W-DM-FE"}
    # Both valleys run from the cheek line up to the apex on the dormer ridge.
    apex = {tuple(round(v, 4) for v in max(j.p0, j.p1, key=lambda p: p[2]))
            for j in host.junctions if j.kind == "valley"}
    assert len(apex) == 1 and abs(next(iter(apex))[2] - dormer.ridge_z_m) < 1e-3


@pytest.mark.parametrize("cid", _IDS)
def test_dormer_lines_pass(results, cid) -> None:
    assert results[cid] and {f.result for f in results[cid]} == {Result.PASS}, \
        [f.message for f in results[cid] if f.result is not Result.PASS]


def test_dormer_bath_headroom_passes(results) -> None:
    bath = [f for f in results["code.R305_ceiling_height"] if "RM-Bath2" in f.element_tags
            or "RM-Bath2" in f.message]
    assert bath and bath[0].result is Result.PASS, bath[0].message


def test_cheek_roof_line_j_clears_the_host_roofing(ctx) -> None:
    js = [s for s in ctx.model.solids if s.category == "cladding_trim"
          and "-ROOF-LINE-RF-MAIN" in s.tag and s.tag.startswith("W-DM-")]
    assert {s.tag.split("-ROOF-LINE-")[0] for s in js} >= {"W-DM-W", "W-DM-E", "W-DM-F"}


def test_dormer_flashing_is_billed(ctx) -> None:
    rows = {r["item"]: r for r in roofing_rows(ctx.model) if r["roof"] == "RF-MAIN"}
    assert rows["valley_lining"]["quantity"] > 0
    assert rows["step_flashing"]["quantity"] > 0 and rows["apron_flashing"]["quantity"] > 0


def _with(ctx, **changes):
    model = copy.copy(ctx.model)
    for name, value in changes.items():
        setattr(model, name, value)
    return replace(ctx, model=model)


def test_unresolved_junction_is_unknown_naming_the_dormer(ctx) -> None:
    from typehaus.checks.code.mn_residential.roof_flashing import (
        valley_lining,
        wall_roof_flashing,
    )

    bare = _with(ctx, roofs=[replace(r, junctions=()) for r in ctx.model.roofs])
    for found in (valley_lining(bare), wall_roof_flashing(bare)):
        assert [(f.result, f.element_tags) for f in found] == [(Result.UNKNOWN, ("DM-S",))]


def test_bearing_wall_with_no_stud_band_is_unknown(ctx) -> None:
    from typehaus.checks.structural.roof_opening import parallel_wall_support

    walls = [replace(w, layers=()) if w.tag == "W-DM-W" else w for w in ctx.model.walls]
    found = [f for f in parallel_wall_support(_with(ctx, walls=walls))
             if "W-DM-W" in f.element_tags]
    assert [f.result for f in found] == [Result.UNKNOWN]


def test_header_past_six_feet_fails_for_its_missing_hangers(ctx) -> None:
    from typehaus.checks.structural.roof_opening import roof_opening_framing

    host = _roof(ctx, "RF-MAIN")
    longer = tuple(replace(m, length_m=2.2) if m.category == "header" else m
                   for m in host.members)
    roofs = [replace(r, members=longer) if r.tag == "RF-MAIN" else r for r in ctx.model.roofs]
    (found,) = roof_opening_framing(_with(ctx, roofs=roofs))
    assert found.result is Result.FAIL and "hangers" in found.message


def test_each_dormer_frames_its_own_hole(ctx) -> None:
    from typehaus.resolve.framing.roof_opening import _hole

    host = _roof(ctx, "RF-MAIN")
    assert _hole(host, "DM-S")[1] is not None and _hole(host, "DM-OTHER") == (None, None)


def test_dormer_adds_no_catchment_its_host_already_holds(ctx) -> None:
    from typehaus.resolve.roof_catchment import roof_catchments
    from typehaus.resolve.roof_planes import own_plan_fraction

    assert not [u for u in roof_catchments(ctx.model).uncounted if u[0] == "RF-DM-S"]
    assert own_plan_fraction(ctx.model, _roof(ctx, "RF-DM-S")) < 0.9


def test_dormer_ridge_is_a_board_its_ceiling_joists_tie(ctx) -> None:
    board = [m for m in _roof(ctx, "RF-DM-S").members if m.connection == "ridge:board"]
    assert [m.profile for m in board] == ["1.75x16 LVL"]


def test_tail_bays_over_the_header_open_into_the_attic(ctx) -> None:
    found = run_checks(ctx, only=("code.R806_3_vent_space",)).findings
    assert [f.result for f in found if "DM-S" in f.element_tags] == [Result.PASS]


def test_step_flashing_records_why_no_kickout(results) -> None:
    steps = [f for f in results["code.R903_2_1_wall_roof_flashing"] if "step" in f.message]
    assert steps and all("no kickout" in f.message for f in steps)
