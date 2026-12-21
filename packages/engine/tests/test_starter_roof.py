"""The starter's truss roof and its overframed dormer: shingle checks, venting, uplift, takeoff."""

from __future__ import annotations

import pytest
from _helpers import check_context

from typehaus.checks.code.mn_residential import attic_ventilation
from typehaus.checks.code.mn_residential import roofing as roofing_checks
from typehaus.checks.registry import run_checks
from typehaus.findings import Result
from typehaus.quantities import inch
from typehaus.source.loader import load_plan
from typehaus.takeoff.roofing import roofing_rows


@pytest.fixture(scope="module")
def ctx(starter_dir):
    return check_context(plan=load_plan(starter_dir).plan)


_IDS = ("code.R905_2_2_shingle_slope", "code.R905_1_2_ice_barrier",
        "code.R905_2_4_shingle_wind_class", "code.R905_2_5_shingle_fasteners",
        "code.R806_2_attic_ventilation", "structural.uplift_capacity",
        "integrity.dormer", "code.R905_2_8_2_valley_lining",
        "code.R903_2_1_wall_roof_flashing", "integrity.siding_roof_clearance")


@pytest.fixture(scope="module")
def results(ctx):
    out: dict[str, list] = {}
    for finding in run_checks(ctx, only=_IDS).findings:
        out.setdefault(finding.check_id, []).append(finding)
    return out


@pytest.mark.parametrize("cid", _IDS)
def test_roof_lines_pass(results, cid) -> None:
    found = results[cid]
    assert found and {f.result for f in found} == {Result.PASS}, [f.message for f in found]


def test_trusses_and_ladders_and_roofing_accessories(ctx) -> None:
    roof = next(r for r in ctx.model.roofs if r.tag == "RF-MAIN")
    # 12" rakes are laddered: outlookers over the gable-end trusses, a barge each side.
    assert {"roof_truss", "outlooker", "barge_rafter"} <= {m.category for m in roof.members}
    (record,) = ctx.model.overframed_dormers
    assert record.dormer == "DM-S" and not ctx.model.roof_openings
    rows = {row["item"]: row for row in roofing_rows(ctx.model) if row["roof"] == "RF-MAIN"}
    assert set(rows) == {"ice_barrier", "starter_strip", "ridge_vent", "roofing_nails",
                         "valley_lining", "valley_ice_band", "step_flashing", "apron_flashing"}
    assert rows["roofing_nails"]["unit"] == "EA"
    assert {r["material"] for r in rows.values()} <= {m.tag for m in ctx.plan.library.materials}


def test_ice_barrier_short_of_24_inches_fails(ctx, monkeypatch) -> None:
    standard = roofing_checks.roofing_standard(ctx.plan)
    short = standard.model_copy(update={"ice_barrier_inside_wall": inch(12)})
    monkeypatch.setattr(roofing_checks, "roofing_standard", lambda plan: short)
    [finding] = [f for f in roofing_checks.ice_barrier(ctx) if f.element_tags == ("RF-MAIN",)]
    assert finding.result is Result.FAIL and "under 24" in finding.message


def test_unresolved_assembly_is_unknown(ctx, monkeypatch) -> None:
    monkeypatch.setattr(type(ctx.plan.library), "resolve_assembly", lambda self, tag: None)
    for fn in (roofing_checks.shingle_slope, roofing_checks.ice_barrier,
               roofing_checks.shingle_wind_class, roofing_checks.shingle_fasteners,
               attic_ventilation.vent_space):
        assert {f.result for f in fn(ctx)} == {Result.UNKNOWN}, fn.__name__


def test_low_slope_without_a_standard_is_unknown(ctx, monkeypatch) -> None:
    monkeypatch.setattr(roofing_checks, "roofing_standard", lambda plan: None)
    monkeypatch.setattr(roofing_checks, "_rise", lambda resolved: 3.0)
    findings = roofing_checks.shingle_slope(ctx)
    assert findings and {f.result for f in findings} == {Result.UNKNOWN}


def test_every_leader_hangs_from_its_trough_and_lets_go_on_grade(ctx) -> None:
    """The tops are authored numbers; the troughs move with the roof."""
    grade = ctx.plan.project.site.grade.meters
    leaders = [s for s in ctx.model.solids if s.category == "downspout"]
    assert {s.tag for s in leaders} == {"DS-SW", "DS-NW", "DS-G-SE", "DS-G-NE"}
    for leader in leaders:
        x, y, top = leader.sweep.path[0]
        roof = next(r for r in ctx.model.roofs
                    if r.tag == ("RF-GARAGE" if "-G-" in leader.tag else "RF-MAIN"))
        floor = min((m for m in roof.members if m.child_key.endswith("gutter-bottom")),
                    key=lambda m: abs(m.p0[1] - y))
        assert floor.z0_m - 0.002 <= top <= floor.z1_m, leader.tag
        assert abs(floor.p0[1] - y) < 0.02 and floor.p0[0] < x < floor.p1[0], leader.tag
        foot = next(s for s in ctx.model.solids if s.tag == f"{leader.tag}-EXT")
        assert foot.sweep.path[0] == pytest.approx(leader.sweep.path[-1]), leader.tag
        assert foot.z0_m >= grade - 0.001, leader.tag


def test_dormer_front_is_closed_from_siding_to_shingles(ctx) -> None:
    """The apron laps up behind the siding's hem and down the slope; the ZIP covers the sill."""
    from typehaus.resolve.cladding_trim.roof_line import roofing_top_at

    model = ctx.model
    host = next(r for r in model.roofs if r.tag == "RF-MAIN")
    for tag in ("W-DM-F", "W-DM-FE"):
        wall = model.wall(tag)
        (apron,) = [s for s in model.solids if s.tag.startswith(f"{tag}-APRON")]
        siding = next(ly for ly in wall.layers if ly.function == "cladding")
        assert apron.derived and apron.z1_m > siding.band(wall)[0] + inch(2).meters
        x, y = min(((p[0], p[1]) for p in apron.body_mesh.positions), key=lambda p: p[1])
        assert 0.0 < apron.z0_m - roofing_top_at(model, host, (x, y)) < inch(0.25).meters
        zip_ = next(ly for ly in wall.layers if ly.name == "zip")
        sill = next(m for m in wall.members if m.child_key == "plate-bevel-sill")
        assert zip_.band(wall)[0] <= sill.z0_m
    for tag in ("W-DM-W", "W-DM-E"):  # up each cheek, the steps reach behind the J's hem
        (steps,) = [s for s in model.solids if s.tag.startswith(f"{tag}-STEP")]
        (j,) = [s for s in model.solids if s.tag.startswith(f"{tag}-ROOF-LINE")]
        assert steps.z0_m < j.z0_m and steps.z1_m > j.z1_m
