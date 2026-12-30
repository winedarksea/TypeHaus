"""The starter's truss roof and its overframed dormer: shingle checks, venting, uplift, takeoff."""

from __future__ import annotations

from collections import Counter
from itertools import pairwise

import numpy as np
import pytest
from _helpers import check_context
from shapely.geometry import Point, Polygon

from typehaus.checks.code.residential import attic_ventilation
from typehaus.checks.code.residential import roofing as roofing_checks
from typehaus.checks.mep.landscape_drainage import feeding_leaders
from typehaus.checks.registry import run_checks
from typehaus.findings import Result
from typehaus.library.drain_parts import RISER_DRAIN_PARTS
from typehaus.model import Downspout
from typehaus.quantities import inch
from typehaus.resolve.rain_garden import ponding_volume_m3
from typehaus.resolve.roof_catchment import roof_catchments
from typehaus.resolve.site_surface import ground_surface
from typehaus.source.loader import load_plan
from typehaus.takeoff.envelope import envelope_layer_takeoff
from typehaus.takeoff.roofing import roofing_rows
from typehaus.takeoff.sheet_goods import sheet_goods_takeoff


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
    assert set(rows) == {"ice_barrier", "starter_strip", "ridge_vent", "ridge_vent_sticks",
                         "ridge_cap", "ridge_cap_bundles", "ridge_cap_nails", "roofing_nails",
                         "valley_lining", "valley_ice_band", "step_flashing", "apron_flashing",
                         "vent_baffle"}
    assert rows["roofing_nails"]["unit"] == "EA"
    assert {r["material"] for r in rows.values()} <= {m.tag for m in ctx.plan.library.materials}
    # The ceiling's vapour-retarder primer is a coat: billed by area, never as sheets.
    primer = "vapor-retarder-primer"
    assert primer not in {row["material"] for row in sheet_goods_takeoff(ctx.model)}
    assert primer in {row["material"] for row in envelope_layer_takeoff(ctx.model)}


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


def test_every_leader_hangs_from_its_trough_and_lets_go_in_its_garden(ctx) -> None:
    """The tops are authored numbers; the troughs move with the roof."""
    ground = ground_surface(ctx.model)
    leaders = [s for s in ctx.model.solids if s.category == "downspout"]
    assert {s.tag for s in leaders} == {"DS-SE", "DS-NE", "DS-G-SW", "DS-G-NW"}
    for leader in leaders:
        x, y, top = leader.sweep.path[0]
        roof = next(r for r in ctx.model.roofs
                    if r.tag == ("RF-GARAGE" if "-G-" in leader.tag else "RF-MAIN"))
        floor = min((m for m in roof.members if m.child_key.endswith("gutter-bottom")),
                    key=lambda m: abs(m.p0[1] - y))
        assert floor.z0_m - 0.002 <= top <= floor.z1_m, leader.tag
        assert abs(floor.p0[1] - y) < 0.02 and floor.p0[0] < x < floor.p1[0], leader.tag
        foot = next(s for s in ctx.model.solids if s.tag == f"{leader.tag}-EXT")
        assert foot.sweep.path[0][:2] == pytest.approx(leader.sweep.path[-1][:2]), leader.tag
        garden = ctx.plan.by_tag("RG-FRONT" if y < 3.0 else "RG-BACK")
        bed = Polygon([p.xy_m for p in garden.outline])
        if leader.tag == "DS-NE":  # joins the garage leader's pipe under its foot
            trunk = next(s for s in ctx.model.solids if s.tag == "DS-G-NW-EXT")
            assert foot.sweep.path[-1] == pytest.approx(trunk.sweep.path[0])
        else:
            assert leader.tag in garden.inlet_refs
            assert bed.contains(Point(foot.sweep.path[-1][:2])), leader.tag
        run = [np.array(p) for p in foot.sweep.path]  # centreline, under the lawn to the rim
        elbow = Point(run[0][:2]).buffer(RISER_DRAIN_PARTS.elbow_radius_dia * inch(4).meters)
        for a, b in pairwise(run):
            for x, y, z in np.linspace(a, b, 20):
                # The foot elbow turns up out of the ground into the riser.
                if not (bed.contains(Point(x, y)) or elbow.contains(Point(x, y))):
                    assert ground.z_at(x, y) - (z + inch(2).meters) > inch(2.5).meters, leader.tag


def test_rain_gardens_match_their_note(ctx) -> None:
    """Oracle: houses/starter/notes/rain_gardens.md §1-§3 and §5."""
    areas = roof_catchments(ctx.model).by_leader
    leaders = [e for e in ctx.plan.all_elements() if isinstance(e, Downspout)]
    for tag, held in (("RG-FRONT", 87.2), ("RG-BACK", 87.75)):
        garden = ctx.plan.by_tag(tag)
        roof = sum(areas[e.tag] for e in feeding_leaders(leaders, tag)) * 10.7639
        assert roof == pytest.approx(870.0, abs=0.5)
        assert ponding_volume_m3(garden) * 35.3147 == pytest.approx(held, abs=0.1)
    counts = Counter(p.source_ref.split("-")[1] for p in ctx.model.plants)
    assert counts == {"RF": 97, "RB": 130, "DOOR": 2, "COURT": 7}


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


def test_shingle_ridge_slot_vent_and_caps_nest(ctx, monkeypatch) -> None:
    from typehaus.resolve import roof_shingle_ridge as ridge

    def inches(roof, edge_of=None):
        lay = ridge.shingle_ridge_layout(ctx.model, roof)
        return lay, [round(v / 0.0254, 2) for v in (*lay.slot, *lay.vent, lay.length_m)]

    roofs = {r.tag: r for r in ctx.model.roofs}
    # Slot 6" inside the end wall (12" rakes stay uncut), 12" from the roof the dormer ridge dies
    # into; the vent runs the whole ridge, or 6" short of that roof. A ridge board widens the slot.
    assert inches(roofs["RF-MAIN"])[1] == [18.0, 438.0, 0.0, 456.0, 456.0]
    dormer, got = inches(roofs["RF-DM-S"])
    assert got[0] == 18.0 and got[2] == 0.0 and round(got[4] - got[1], 2) == 12.0
    assert round(got[4] - got[3], 2) == 6.0 and round(dormer.slot_half_m / 0.0254, 3) == 1.625
    assert round(inches(roofs["RF-MAIN"])[0].slot_half_m / 0.0254, 3) == 0.875
    # The slot is cut from full sheets: planes carry it, the bought area does not shrink.
    assert all(p.slot and not p.holes for p in roofs["RF-GARAGE"].planes)
    # Vent sits on the shingles and the caps on the vent: apex to apex, no gap or overlap.
    vent, cap = (next(m for m in roofs["RF-MAIN"].members if m.child_key == key)
                 for key in ("ridge-vent", "ridge-cap"))
    assert abs((cap.z0_m + cap.section_ring[1][1]) - (vent.z0_m + vent.section_ring[4][1])) < 1e-9
    # An unvented ridge takes the caps alone: no slot, no vent.
    standard = ridge.roofing_standard(ctx.plan)
    bare = standard.model_copy(update={"ridge_vent_material": ""})
    monkeypatch.setattr(ridge, "roofing_standard", lambda plan: bare)
    lay = ridge.shingle_ridge_layout(ctx.model, roofs["RF-MAIN"])
    assert lay.slot is None and lay.vent is None
    assert [m.child_key for m in ridge.shingle_ridge_members(ctx.model, roofs["RF-MAIN"], lay)
            ] == ["ridge-cap"]
