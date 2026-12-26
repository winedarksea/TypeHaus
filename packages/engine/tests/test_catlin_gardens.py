"""catlin's gardens reproduce their four hand-worked notes.

notes/rain_garden_sizing.md, notes/sidewalk_layout.md, notes/driveway_layout.md,
notes/grid_garden.md and notes/espalier_trellis.md. Every number asserted here is worked by
hand there.
"""

from __future__ import annotations

from collections import Counter

import pytest
from _helpers import catlin_params, check_context

from typehaus.findings import Result
from typehaus.resolve.rain_garden import ponding_volume_m3
from typehaus.resolve.roof_catchment import roof_catchments
from typehaus.takeoff.drainage import drainage_takeoff
from typehaus.takeoff.planting import planting_takeoff

_SF = 1 / 0.3048 ** 2
_CF = 35.3146667


def test_rain_garden_catchment_and_volume(catlin_model_ro) -> None:
    catchment = roof_catchments(catlin_model_ro)
    for side in ("W", "E"):
        # Garage half 338.75 + canopy half 80.0: the canopy's trough names both leaders.
        assert catchment.by_leader[f"TR-G-LEADER-{side}"] * _SF == pytest.approx(418.75, abs=0.1)
        assert catchment.by_leader[f"TR-RF-LEADER-{side}"] * _SF == pytest.approx(690.7, abs=0.2)
        basin = catlin_model_ro.plan.by_tag(f"RG-{side}-BASIN")
        assert ponding_volume_m3(basin) * _CF == pytest.approx(108.58, abs=0.05)
    assert catchment.uncounted == []


def test_rain_garden_and_extension_quantities(catlin_model_ro) -> None:
    rows = {r["category"]: r for r in drainage_takeoff(catlin_model_ro)
            if r["category"] in ("leader_extension", "rain_garden_media", "rain_garden_stone")}
    assert rows["rain_garden_media"]["aggregate_cubic_yards"] == pytest.approx(13.61, abs=0.01)
    assert rows["rain_garden_stone"]["aggregate_cubic_yards"] == pytest.approx(6.81, abs=0.01)
    # 59.8 -> 59.9: the 5" box moved the trough centre line, and the leaders with it, 1/2" in.
    assert rows["leader_extension"]["length_ft"] == pytest.approx(59.9, abs=0.1)


def test_garden_checks_read_as_the_note_says(catlin_model_ro) -> None:
    from typehaus.checks.code.site_utilities import utility_clearance
    from typehaus.checks.mep.landscape_drainage import (
        infiltration_setback,
        leader_extension_fall,
        rain_garden_capacity,
    )

    ctx = check_context(model=catlin_model_ro)
    capacity = rain_garden_capacity(ctx)
    for side in ("W", "E"):
        assert any(f.result is Result.PASS and f"RG-{side}-BASIN ponds 108.6 cf against "
                   "107.8 cf" in f.message for f in capacity)
    setbacks = infiltration_setback(ctx)
    assert any(f.result is Result.PASS and "RG-W-BASIN is 10.5 ft" in f.message
               for f in setbacks)
    # 10.4 -> 10.5: the east basement pour went 12" -> 10" on 2026-11-05 (rain_garden_sizing.md).
    assert any(f.result is Result.PASS and "RG-E-BASIN is 10.4 ft" in f.message
               for f in setbacks)
    assert sum(f.result is Result.UNKNOWN for f in setbacks) == 4   # garage, lot line x2
    assert {f.result for f in leader_extension_fall(ctx)} == {Result.PASS}
    assert {f.result for f in utility_clearance(ctx)} == {Result.PASS}


def test_sidewalk_quantities(catlin_model_ro) -> None:
    from typehaus.takeoff.bom import bill_of_materials

    bom = bill_of_materials(catlin_model_ro)
    walk = next(r for r in bom["structural_solids"] if r.get("assembly") == "SIDEWALK_FRC_CLASS5")
    assert walk["count"] == 4
    # +0.035 sf at walk C since the canopy east column moved 3 3/8" west (sidewalk_layout.md).
    assert walk["plan_area_sqft"] == pytest.approx(581.0, abs=0.2)
    assert walk["volume_cubic_yards"] == pytest.approx(7.16, abs=0.01)
    base = next(r for r in bom["envelope_layers"]
                if r["material"] == "mndot-class-5-base" and r["thickness_in"] == 6.0)
    assert base["net_area_sqft"] == pytest.approx(581.0, abs=0.2)
    pockets = Counter(e.tag.split("-")[2][0] for e in catlin_model_ro.plan.all_elements()
                      if e.tag.startswith("FO-WK-"))
    assert pockets == {"A": 3, "B": 6, "D": 9}   # FO-WK-A01 struck at the leader


def test_driveway_quantities(catlin_model_ro) -> None:
    """notes/driveway_layout.md §2: the tapered outline, 4" of concrete on 8" of Class 5."""
    from typehaus.takeoff.bom import bill_of_materials

    bom = bill_of_materials(catlin_model_ro)
    drive = next(r for r in bom["structural_solids"]
                 if r.get("assembly") == "DRIVEWAY_FRC_CLASS5")
    assert drive["tags"] == ["SL-DW-DRIVE"]
    assert drive["plan_area_sqft"] == pytest.approx(218.38, abs=0.1)
    assert drive["volume_cubic_yards"] == pytest.approx(2.70, abs=0.01)
    base = next(r for r in bom["envelope_layers"]
                if r["material"] == "mndot-class-5-base" and r["thickness_in"] == 8.0)
    assert base["net_area_sqft"] == pytest.approx(218.4, abs=0.1)


@pytest.mark.catlin
def test_walk_a_clears_the_driveway_taper(catlin_plan) -> None:
    """notes/sidewalk_layout.md §2a: A is notched 1/2" off the taper, no lap anywhere."""
    driveway, landscape_walk = catlin_params("driveway", "landscape_walk")
    from shapely.geometry import Polygon

    walk, drive = Polygon(landscape_walk.A_RING), Polygon(driveway.OUTLINE)
    assert walk.intersection(drive).area == 0.0
    assert walk.distance(drive) * 12 == pytest.approx(0.5, abs=1e-6)
    assert Polygon(landscape_walk.A).area - walk.area == pytest.approx(5.96, abs=0.01)


@pytest.mark.catlin
def test_every_pocket_is_on_the_grid(catlin_model_ro) -> None:
    """No hand-placed void: every pocket is on its leg's pocket line, clear of the edges.

    A leader-foot pocket used to be appended off-grid; on leg D it sat in the 36" walking
    band with 1.6" of concrete to the slab edge (notes/sidewalk_layout.md §3).
    """
    from shapely.geometry import Point, Polygon

    plan = catlin_model_ro.plan
    # Each leg's pocket line(s): the coordinate every pocket on that slab must share.
    lines = {"SL-WK-A": ("y", (68.9983, 73.3317)), "SL-WK-B": ("x", (33.7783,)),
             "SL-WK-D": ("x", (40.3683,))}
    for slab_tag, (axis, values) in lines.items():
        slab = plan.by_tag(slab_tag)
        ring = Polygon([p.xy_m for p in slab.outline])
        centres = []
        for tag in slab.openings:
            opening = plan.by_tag(tag)
            c = Polygon([p.xy_m for p in opening.outline]).centroid
            centres.append(c)
            on = (c.y if axis == "y" else c.x) / 0.3048
            assert min(abs(on - v) for v in values) < 1e-3, f"{tag} is off {slab_tag}'s line"
            edge = ring.exterior.distance(Point(c.x, c.y)) / 0.3048 * 12 - 8.0
            assert edge >= 11.9, f"{tag} leaves {edge:.2f}in of concrete to {slab_tag}'s edge"
        for i, a in enumerate(centres):
            for b in centres[i + 1:]:
                assert a.distance(b) / 0.3048 >= 2.0, f"two {slab_tag} pockets are under 2' apart"


@pytest.mark.catlin
def test_the_walk_turns_the_corner_under_open_concrete(catlin_model_ro) -> None:
    """Leg A's pocket rows cross leg B's whole width; nothing may stand in B's walk.

    Leg A is anchored to the corner for this (notes/sidewalk_layout.md §3) — its first
    station is leg B's own pocket column. Centred at 4'-0" it put a void in the turn.
    """
    from shapely.geometry import Polygon

    plan = catlin_model_ro.plan
    a, b = plan.by_tag("SL-WK-A"), plan.by_tag("SL-WK-B")
    bx0 = min(p.xy_m[0] for p in b.outline) / 0.3048
    lane = (bx0, bx0 + 3.0)            # B's 36" walk, against the garage, in x
    stations = set()
    for tag in a.openings:
        c = Polygon([p.xy_m for p in plan.by_tag(tag).outline]).centroid
        x = c.x / 0.3048
        stations.add(round(x, 3))
        assert x + 8.0 / 12 <= lane[0] + 1e-4 or x - 8.0 / 12 >= lane[1] - 1e-4, (
            f"{tag} stands in leg B's walking lane")
    assert round(bx0 + 44.0 / 12, 3) in stations, "leg A's stations must carry B's column"


@pytest.mark.catlin
def test_the_east_garage_leader_drops_clear_of_both_walks(catlin_model_ro) -> None:
    """TR-G-LEADER-E goosenecks from the trough to the garage north wall, so its drop stands
    in walk A's 12" edge band and out of the A-to-B turn (plan/storeys/garage.py)."""
    landscape_walk = catlin_params("landscape_walk")
    from shapely.geometry import LineString, Point, box

    leader = next(s for s in catlin_model_ro.solids if s.tag == "TR-G-LEADER-E")
    _top, knee, heel, foot = leader.sweep.path
    radius = max(u for u, _v in leader.sweep.profile)
    drop = Point(foot[:2]).buffer(radius)
    x0, y0 = landscape_walk.B_X0, landscape_walk.A[0][1]
    lane_b = box(x0 * 0.3048, 40 * 0.3048, (x0 + 3.0) * 0.3048, y0 * 0.3048 + 1.0)
    lane_a = box(24 * 0.3048, (y0 + 28 / 12) * 0.3048, x0 * 0.3048 + 1.0, (y0 + 64 / 12) * 0.3048)
    assert not drop.intersects(lane_b) and not drop.intersects(lane_a)
    face_y = 67.2917 * 0.3048                 # W-G-N's cladding face
    assert 1.5 <= (drop.bounds[1] - face_y) / 0.0254 <= 3.0, "hung 2in off the wall"
    # The rake back to the wall passes over the walks at better than 6'-8".
    rake = LineString([knee, heel])
    walk = max(s.z1_m for s in catlin_model_ro.solids if s.tag in ("SL-WK-A", "SL-WK-B"))
    for lane in (lane_a, lane_b):
        over = rake.intersection(lane.buffer(radius))
        if not over.is_empty:
            low = min(z for _x, _y, z in over.coords) - radius * 2 ** 0.5
            assert (low - walk) / 0.0254 >= 80.0


@pytest.mark.catlin
def test_planting_counts(catlin_model_ro) -> None:
    rear_bed = Counter(p.type_ref for p in catlin_model_ro.plants
                       if p.source_ref == "PB-S-GRID")
    assert rear_bed == {
        "PT-SCH-JAZZ": 227, "PT-COR-MOONBEAM": 21, "PT-SED-ANGELINA": 4,
        "PT-HEU-CARAMEL": 4,
    }
    rows = {r["item"]: r["quantity"] for r in planting_takeoff(catlin_model_ro)}
    assert rows == {
        "PT-SCH-JAZZ": 339, "PT-COR-MOONBEAM": 21, "PT-SED-ANGELINA": 4,
        "PT-HEU-CARAMEL": 4, "PT-PAN-OCTSKY": 20,
        "PT-PAN-NORTHWIND": 20, "PT-IRI-VERS": 6, "PT-ASC-INCA": 4,
        "PT-CAL-NEPETA": 4, "PT-ALL-MILLENIUM": 5, "PT-SPO-TARA": 5, "PT-SAL-PURP": 4,
        "PT-MAL-HONEYCRISP": 1, "PT-MAL-ZESTAR": 1, "PT-MAL-HARALSON": 1,
        "PT-MAL-SNOWSWEET": 1, "PT-SOL-TOMATO": 17,
        "trellis-post:4x4:kdat": 6, "trellis-wire:12.5 ga high-tensile galvanized": 104.0,
    }
    assert len(catlin_model_ro.plants) == 457


@pytest.mark.catlin
def test_basin_plants_are_centred_in_their_beds(catlin_model_ro) -> None:
    """A widened basin keeps its rows centred: the grid splits its slack between edges."""
    plan = catlin_model_ro.plan
    for prefix in ("PB-RG-", "PB-RGE-"):
        for part in ("SLOPE-W", "SLOPE-E", "FLOOR"):
            bed = plan.by_tag(prefix + part)
            xs = [p.xy_m[0] for p in bed.outline]
            ys = [p.xy_m[1] for p in bed.outline]
            plants = [p.position for p in catlin_model_ro.plants if p.source_ref == bed.tag]
            assert plants, bed.tag
            for axis, lo, hi in ((0, min(xs), max(xs)), (1, min(ys), max(ys))):
                vals = [p[axis] for p in plants]
                assert (min(vals) + max(vals)) / 2 == pytest.approx((lo + hi) / 2, abs=1e-6)


@pytest.mark.catlin
def test_the_terrace_is_filled_and_planted(catlin_model_ro) -> None:
    """PB-TER-*: 12" of soil over fill to the yard, one row of tomatoes, between the walls."""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union

    earth = [s for s in catlin_model_ro.solids
             if s.category in ("planting_soil", "planting_fill")]
    cy = {c: sum(Polygon(s.outline).area * (s.z1_m - s.z0_m) for s in earth
                 if s.category == c) * _CF / 27.0
          for c in ("planting_soil", "planting_fill")}
    assert cy["planting_soil"] == pytest.approx(6.47, abs=0.01)
    assert cy["planting_fill"] == pytest.approx(15.09, abs=0.01)
    soil = [Polygon(s.outline) for s in earth if s.category == "planting_soil"]
    assert unary_union(soil).area == pytest.approx(sum(p.area for p in soil), abs=1e-9)
    assert unary_union(soil).area * _SF == pytest.approx(174.6, abs=0.1)
    assert {round(s.z1_m / 0.3048 * 12, 3) for s in earth if s.category == "planting_soil"} \
        == {0.0}
    assert {round(s.z0_m / 0.3048 * 12, 3) for s in earth if s.category == "planting_fill"} \
        == {-40.0}
    walls = unary_union([Polygon(s.outline) for s in catlin_model_ro.solids
                         if (s.tag or "").startswith(("W-RG-", "W-SG-"))
                         and s.category not in ("planting_soil", "planting_fill")
                         and len(s.outline) >= 3])
    assert unary_union(soil).intersection(walls).area * _SF < 0.01
    terrace = Counter(p.type_ref for p in catlin_model_ro.plants
                      if p.source_ref.startswith("PB-TER-"))
    assert terrace == {"PT-SOL-TOMATO": 17}
    # The 24" the escape ladder is climbed off onto stays bare (y -13.378' to -15.378').
    ys = sorted(p.position[1] / 0.3048 for p in catlin_model_ro.plants
                if p.source_ref == "PB-TER-E")
    assert len(ys) == 4 and ys[-1] + 1.0 < -15.378
