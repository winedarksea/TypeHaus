"""The starter's Cape roof: shingle checks, venting, ridge, flat ceiling and its takeoff."""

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
        "code.R806_2_attic_ventilation", "code.R806_3_vent_space",
        "structural.ridge_published_span", "structural.ridge_bearing",
        "structural.wall_post_bearing", "structural.uplift_capacity")


@pytest.fixture(scope="module")
def results(ctx):
    out: dict[str, list] = {}
    for finding in run_checks(ctx, only=(*_IDS, "code.R305_ceiling_height")).findings:
        out.setdefault(finding.check_id, []).append(finding)
    return out


@pytest.mark.parametrize("cid", _IDS)
def test_cape_roof_lines_pass(results, cid) -> None:
    # The dormer's own findings are test_starter_dormer.py's.
    found = [f for f in results[cid] if "DM-S" not in f.element_tags]
    assert found and {f.result for f in found} == {Result.PASS}, [f.message for f in found]


def test_flat_at_caps_the_sloped_rooms_for_r305(results) -> None:
    upper = [f for f in results["code.R305_ceiling_height"]
             if f.message.split(" ")[0] in ("RM-Bed2", "RM-Bed3", "RM-Upper-Hall")]
    assert len(upper) == 3 and {f.result for f in upper} == {Result.PASS}


def test_ice_barrier_short_of_24_inches_fails(ctx, monkeypatch) -> None:
    standard = roofing_checks.roofing_standard(ctx.plan)
    short = standard.model_copy(update={"ice_barrier_inside_wall": inch(12)})
    monkeypatch.setattr(roofing_checks, "roofing_standard", lambda plan: short)
    [finding] = [f for f in roofing_checks.ice_barrier(ctx) if f.element_tags == ("RF-MAIN",)]
    assert finding.result is Result.FAIL and "under 24" in finding.message


def test_flat_ceiling_rakes_and_roofing_accessories(ctx) -> None:
    roof = next(r for r in ctx.model.roofs if r.tag == "RF-MAIN")
    joists = [m for m in roof.members if m.child_key.startswith("ceiling-joist")]
    assert joists and {m.profile for m in joists} == {"2x6"}
    # 12" rakes are laddered: outlookers over the dropped end rafters, a barge each side.
    kinds = {m.category for m in roof.members}
    assert {"outlooker", "barge_rafter"} <= kinds
    rows = {row["item"]: row for row in roofing_rows(ctx.model) if row["roof"] == "RF-MAIN"}
    assert set(rows) == {"ice_barrier", "starter_strip", "ridge_vent", "roofing_nails",
                         "valley_lining", "valley_ice_band", "step_flashing", "apron_flashing"}
    assert rows["roofing_nails"]["unit"] == "EA"
    assert {r["material"] for r in rows.values()} <= {m.tag for m in ctx.plan.library.materials}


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
