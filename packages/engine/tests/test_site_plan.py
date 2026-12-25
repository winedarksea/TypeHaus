"""Site plan builder — real C-101 (→ Permit-ready plan set Phase 4)."""

from __future__ import annotations

from pathlib import Path

import pytest
from _helpers import CATLIN as CATLIN_DIR

from typehaus.emit.draw.scene import ArchDimension, Polyline
from typehaus.emit.draw.siteplan import build_site_plan
from typehaus.resolve import resolve
from typehaus.source import load_plan


def test_layer_census_for_parcel_and_setbacks(catlin_model):
    scene = build_site_plan(catlin_model)
    layers = scene.by_layer()
    assert "C-PROP" in layers
    assert "C-PROP-SETB" in layers
    assert {"C-UTIL-SEWER", "C-UTIL-WATER", "C-UTIL-POWER"} <= set(layers)


def test_setback_dimensions_present(catlin_model):
    scene = build_site_plan(catlin_model)
    dims = [n for n in scene.nodes if isinstance(n, ArchDimension)]
    # one setback dimension per authored SetbackSpec (4) plus the existing bbox chain (0
    # here — build_site_plan never called emit_bbox_dimension_chain).
    assert len(dims) == 4


def test_drainage_arrows_point_downhill(catlin_model):
    scene = build_site_plan(catlin_model)
    arrows = [n for n in scene.nodes if isinstance(n, Polyline) and n.layer == "C-TOPO-ARRW"]
    assert arrows
    m_to_in = 39.37007874015748
    spots = {round(s.position.xy_m[1] * m_to_in): s.elevation.meters
            for s in catlin_model.plan.project.site.spot_elevations}
    for arrow in arrows:
        y0, y1 = arrow.points[0][1], arrow.points[1][1]
        e0 = spots.get(round(y0))
        e1 = spots.get(round(y1))
        if e0 is not None and e1 is not None:
            assert e1 < e0  # arrow tip is downhill of its start


def test_starter_draws_its_utilities(starter_dir: Path):
    result = load_plan(starter_dir)
    model, findings = resolve(result.plan)
    errors = [f for f in findings if f.severity.value == "error"]
    assert not errors, errors
    scene = build_site_plan(model)
    layers = scene.by_layer()
    assert {"C-UTIL-POWER", "C-UTIL-SEWER", "C-UTIL-WATER"} <= set(layers)


def test_site_plan_dxf_round_trips(catlin_model, tmp_path: Path):
    import ezdxf

    from typehaus.emit.draw.dxf_writer import write_dxf

    scene = build_site_plan(catlin_model)
    path = write_dxf(scene, tmp_path / "site.dxf")
    doc = ezdxf.readfile(path)
    assert doc.units == 1
    names = {layer.dxf.name for layer in doc.layers}
    assert {"C-PROP", "C-PROP-SETB"} <= names


def test_contours_draw_only_where_they_agree_with_the_grade_spots(catlin_model):
    """Catlin's basemap is hand-drawn and its 0.0' line runs past a -3.0' spot."""
    from typehaus.emit.draw.scene import Polyline

    def contour_lines(model):
        return [n for n in build_site_plan(model).nodes
                if isinstance(n, Polyline) and n.layer == "C-TOPO-MINR"]

    site = catlin_model.plan.project.site
    assert site.contours, "manifest should load basemap contours"
    assert not contour_lines(catlin_model)
    surveyed = _with_site(catlin_model, parcel_basis="survey", survey_by="A. Surveyor")
    assert len(contour_lines(surveyed)) == len(site.contours)


def test_foundation_grading_arrows_point_away_and_read_slope(catlin_model):
    from shapely.geometry import Point

    from typehaus.emit.draw.scene import Polyline, Text
    from typehaus.quantities import M_PER_IN
    from typehaus.resolve.building_enclosures import foundation_enclosures

    scene = build_site_plan(catlin_model)
    arrows = [n for n in scene.nodes
              if isinstance(n, Polyline) and n.layer == "C-TOPO-GRAD"]
    labels = [n.content for n in scene.nodes
              if isinstance(n, Text) and n.layer == "C-TOPO-GRAD"]
    assert arrows  # one grade-away arrow per near-foundation spot station
    assert labels and all("AWAY" in label for label in labels)
    # Every building the check grades, not only the largest: the garage has its own arrows.
    buildings = foundation_enclosures(catlin_model)
    feet = [Point(arrow.points[0]) for arrow in arrows]
    assert len(buildings) == 2
    assert all(any(b.exterior.distance(Point(f.x * M_PER_IN, f.y * M_PER_IN)) < 1e-6
                   for f in feet) for b in buildings)


def test_load_basemap_geojson_parses_parcel_and_contours(tmp_path: Path):
    import json

    from typehaus.model.site import load_basemap_geojson

    geojson = {
        "type": "FeatureCollection",
        "features": [
            {"type": "Feature", "properties": {"role": "parcel"},
             "geometry": {"type": "Polygon",
                          "coordinates": [[[0, 0], [10, 0], [10, 10], [0, 10], [0, 0]]]}},
            {"type": "Feature", "properties": {"role": "contour", "elevation": -1.5},
             "geometry": {"type": "LineString", "coordinates": [[0, 5], [10, 5]]}},
        ],
    }
    path = tmp_path / "bm.geojson"
    path.write_text(json.dumps(geojson))
    basemap = load_basemap_geojson(path)
    assert len(basemap.parcel) == 4  # closing vertex dropped
    assert basemap.parcel[1].xy_m[0] == pytest.approx(10 * 0.3048)
    assert len(basemap.contours) == 1
    assert basemap.contours[0].elevation.meters == pytest.approx(-1.5 * 0.3048)
    assert len(basemap.contours[0].points) == 2


def test_catlin_basemap_fixture_loads(catlin_model):
    from typehaus.model.site import load_basemap_geojson

    fixture = CATLIN_DIR / "plan" / "basemap.geojson"
    basemap = load_basemap_geojson(fixture)
    assert len(basemap.parcel) == 4
    assert basemap.contours  # contour lines present in the survey fixture


# --- C3: what a zoning reviewer reads on C-101 -------------------------------------------

def _with_site(model, **updates):
    """Frozen pydantic edit path (mirrors ``test_site_checks._model_with_site``)."""
    import copy

    edited = copy.copy(model)
    site = model.plan.project.site.model_copy(update=updates)
    project = model.plan.project.model_copy(update={"site": site})
    edited.plan = model.plan.model_copy(update={"project": project})
    return edited


def _texts(scene, layer: str) -> list[str]:
    from typehaus.emit.draw.scene import Text

    return [n.content for n in scene.nodes if isinstance(n, Text) and n.layer == layer]


def _fully_annotated(catlin_model):
    """Catlin plus every C-101 input the house may not have authored yet.

    C3's drawing code lands before (and independently of) the house data, so the sheet is
    exercised here against a site that carries one of everything rather than waiting on
    ``houses/catlin`` to grow a driveway.
    """
    from typehaus.model.site import (
        Benchmark,
        Easement,
        ErosionControl,
        StreetFrontage,
        ZoningLimits,
    )
    from typehaus.quantities import ft, pt

    easement = Easement(kind="utility", width=ft(6),
                        outline=(pt(ft(62), ft(-60)), pt(ft(68), ft(-60)),
                                 pt(ft(68), ft(105)), pt(ft(62), ft(105))),
                        description="DOC. NO. TBD")
    fence = ErosionControl(kind="silt_fence",
                           path=(pt(ft(-32), ft(-60)), pt(ft(68), ft(-60))))
    entrance = ErosionControl(kind="construction_entrance", path=(pt(ft(18), ft(105)),))
    return _with_site(
        catlin_model,
        zoning_district="RL",
        zoning_limits=ZoningLimits(max_lot_coverage_pct=40.0, max_height_ft=35.0),
        parcel_basis="placeholder",
        easements=(easement,),
        erosion_controls=(fence, entrance),
        streets=(StreetFrontage(name="TBD Avenue", edge=2, right_of_way_ft=60.0),),
        benchmark=Benchmark(position=pt(ft(68), ft(105)), elevation=ft(0),
                            description="top nut of hydrant"),
    )


def test_layer_census_gains_the_c3_annotation_layers(catlin_model):
    layers = set(build_site_plan(_fully_annotated(catlin_model)).by_layer())
    assert {"C-ANNO-TABL", "C-PROP-EASE", "C-EROS", "C-ANNO-BMRK"} <= layers


def test_setback_labels_carry_required_and_provided(catlin_model):
    labels = _texts(build_site_plan(catlin_model), "C-PROP-SETB")
    front = [line for line in labels if line.startswith("FRONT SETBACK")]
    # H1's 10' front, and the garage's north wall 17'-3 3/8" off the real 50' x 133' lot's
    # front line. It read 30' REQ / 37'-9" PROVIDED against RL and the retired placeholder
    # ring — RL is unavailable on a 50'-wide lot (houses/catlin/plan/site.py).
    assert front == ["FRONT SETBACK 10'-0\" REQ / 17'-3 3/8\" PROVIDED"]  # 1/8" (C7-E2)
    assert all("REQ" in line and "PROVIDED" in line for line in labels)


def test_lot_lines_print_length_and_bearing(catlin_model):
    from typehaus.emit.draw.site_metrics import lot_line_dimensions

    labels = _texts(build_site_plan(catlin_model), "C-PROP")
    dims = lot_line_dimensions(catlin_model.plan.project.site)
    assert len(dims) == 4
    for _edge, length_ft, bearing in dims:
        assert f"{length_ft:.2f}'  {bearing}" in labels


def test_coverage_percentage_agrees_with_site_metrics(catlin_model):
    """The one number the cover and C-101 must not disagree about."""
    from typehaus.emit.draw.site_metrics import building_coverage_ft2, lot_area_ft2

    site = catlin_model.plan.project.site
    expected = building_coverage_ft2(catlin_model) / lot_area_ft2(site) * 100.0
    rows = [line for line in _texts(build_site_plan(catlin_model), "C-ANNO-TABL")
            if line.startswith("BUILDING COVERAGE")]
    assert rows and f"({expected:.1f}%)" in rows[0]


def test_the_zoning_table_prints_the_district_maximum(catlin_model):
    rows = [line for line in _texts(build_site_plan(_fully_annotated(catlin_model)),
                                    "C-ANNO-TABL")
            if line.startswith(("BUILDING COVERAGE", "BUILDING HEIGHT"))]
    assert any("40% MAX" in row for row in rows)  # the authored limit
    assert any("35' MAX" in row for row in rows)


def test_a_placeholder_parcel_says_so_on_the_face_of_the_sheet(catlin_model):
    notes = " ".join(_texts(build_site_plan(_fully_annotated(catlin_model)), "C-ANNO-TABL"))
    assert "PLACEHOLDER PARCEL" in notes and "NOT A SURVEY" in notes
    surveyed = _with_site(_fully_annotated(catlin_model), parcel_basis="survey",
                          survey_by="A. Surveyor", survey_date="2026-01-01")
    notes = " ".join(_texts(build_site_plan(surveyed), "C-ANNO-TABL"))
    assert "PLACEHOLDER" not in notes
    # the note is wrapped, so read it back word-wise rather than as one span
    assert "CERTIFIED SURVEY" in notes and "A. SURVEYOR" in notes and "2026-01-01" in notes


def test_erosion_control_street_easement_and_benchmark_read(catlin_model):
    scene = build_site_plan(_fully_annotated(catlin_model))
    assert "SILT FENCE" in _texts(scene, "C-EROS")
    assert "ROCK CONSTRUCTION ENTRANCE" in _texts(scene, "C-EROS")
    assert any("6'-0\" UTILITY EASEMENT" in t for t in _texts(scene, "C-PROP-EASE"))
    assert any("TBD AVENUE — 60' R.O.W." in t for t in _texts(scene, "C-PROP"))
    assert any("BENCHMARK EL." in t for t in _texts(scene, "C-ANNO-BMRK"))


def test_a_site_description_keeps_its_private_remark_off_the_sheet(catlin_model):
    model = _fully_annotated(catlin_model)
    site = model.plan.project.site
    model = _with_site(model, **{
        "easements": tuple(e.model_copy(update={"description": "DOC 1 ((call them))"})
                           for e in site.easements),
        "erosion_controls": tuple(c.model_copy(update={"description": "staked ((call them))"})
                                  for c in site.erosion_controls),
        "benchmark": site.benchmark.model_copy(update={"description": "nut ((call them))"}),
    })
    scene = build_site_plan(model)
    said = [t for layer in ("C-EROS", "C-PROP-EASE", "C-ANNO-BMRK") for t in _texts(scene, layer)]
    assert any("DOC 1" in t for t in said) and any("STAKED" in t for t in said)
    assert not any("CALL THEM" in t.upper() for t in said)


def test_the_table_sits_clear_of_the_lot_it_describes(catlin_model):
    from typehaus.emit.draw.scene import Text

    scene = build_site_plan(_fully_annotated(catlin_model))
    parcel_x = [p.xy_m[0] / 0.0254 for p in catlin_model.plan.project.site.parcel]
    table = [n for n in scene.nodes if isinstance(n, Text) and n.layer == "C-ANNO-TABL"]
    assert table and all(n.anchor[0] > max(parcel_x) for n in table)


def test_starter_omits_the_site_data_it_does_not_have(starter_dir: Path):
    result = load_plan(starter_dir)
    model, _findings = resolve(result.plan)
    layers = set(build_site_plan(model).by_layer())
    assert not ({"C-PROP-EASE", "C-EROS", "C-ANNO-BMRK"} & layers)
    # The zoning table is not optional: a lot with no easements still has an area.
    assert "C-ANNO-TABL" in layers


@pytest.mark.parametrize("frame", ["crs", "lonlat"])
def test_surveyed_basemap_rotates_into_the_plan_frame(tmp_path: Path, frame: str):
    """A plan point sent out to the survey frame comes back where it started, at θ = 37°."""
    import json

    import pyproj

    from typehaus import Site, deg, ft
    from typehaus.model.site import load_basemap_geojson
    from typehaus.resolve import compass

    site = Site(lat=44.97, lon=-93.26, elevation=ft(800), true_north=deg(37))
    plan = [(0.0, 0.0), (30.0, 0.0), (30.0, 40.0), (0.0, 40.0)]
    grid = [compass.plan_to_grid(x, y, site) for x, y in plan]
    if frame == "lonlat":
        back = pyproj.Transformer.from_crs(site.crs, "EPSG:4326", always_xy=True)
        grid = [back.transform(e, n) for e, n in grid]
    ring = [list(p) for p in grid]
    geojson = {"type": "FeatureCollection", "features": [
        {"type": "Feature", "properties": {"role": "parcel"},
         "geometry": {"type": "Polygon", "coordinates": [ring + [ring[0]]]}}]}
    path = tmp_path / "survey.geojson"
    path.write_text(json.dumps(geojson))
    basemap = load_basemap_geojson(path, frame=frame, site=site)
    for got, (x, y) in zip(basemap.parcel, plan, strict=True):
        assert got.xy_m == pytest.approx((x, y), abs=1e-3)
    with pytest.raises(ValueError, match="needs the Site"):
        load_basemap_geojson(path, frame=frame)


def test_a_deep_lot_turns_whole_to_print_larger(catlin_model):
    """Every line and label turns once: one turned twice would push the sheet off its paper."""
    from typehaus.emit.draw.paper import ARCH_D
    from typehaus.emit.draw.sheet_frame import set_paper
    from typehaus.emit.draw.siteplan_layout import site_sheet

    with set_paper(ARCH_D):
        scene = site_sheet(catlin_model)
    assert abs(scene.plan_turn) == 90.0
    assert scene.frame is not None and scene.frame.scale == 3 / 16


def test_a_bed_over_a_drop_is_an_open_item_until_a_guard_stands_there(catlin_model_ro) -> None:
    from types import SimpleNamespace

    from typehaus.emit.draw.siteplan_beds import drop_items, drop_note
    from typehaus.model.structure import Railing
    from typehaus.quantities import ft
    from typehaus.resolve.bed_drops import bed_drops

    drops = bed_drops(catlin_model_ro)
    assert "sunken court with no guard" in drop_note(catlin_model_ro, "basement")
    assert drops and all(d.sunken for d in drops)
    assert len(drop_items(catlin_model_ro)) == 1

    plan = catlin_model_ro.plan
    rails = [Railing(uid=f"BEDDROP{i:03d}", tag=f"RL-T-{i}", path=b.outline + b.outline[:1],
                     base_elevation=b.ground_elevation or plan.project.site.grade, height=ft(3),
                     post_spacing=ft(4))
             for i, b in enumerate(plan.elements_of_kind("PlantingBed")) if b.outline]
    guarded = SimpleNamespace(
        project=plan.project, elements_of_kind=plan.elements_of_kind, storeys=plan.storeys,
        by_tag=plan.by_tag, all_elements=lambda: [*plan.all_elements(), *rails])
    fenced = SimpleNamespace(plan=guarded, solids=catlin_model_ro.solids,
                             walls=catlin_model_ro.walls, rooms=catlin_model_ro.rooms,
                             roofs=catlin_model_ro.roofs)
    assert bed_drops(fenced) == []


def test_an_espalier_draws_flat_on_its_trellis(catlin_model_ro) -> None:
    from typehaus.resolve.landscape import espalier_ring

    trained = [p for p in catlin_model_ro.plants if p.training == "espalier"]
    assert trained
    for plant in trained:
        xs, ys = zip(*espalier_ring(plant), strict=True)
        assert max(xs) - min(xs) == pytest.approx(6.0 * 0.0254)   # across the north-south frame
        assert max(ys) - min(ys) == pytest.approx(plant.spread_m)


def test_the_stone_under_the_yard_hydrant_is_not_called_a_drywell(catlin_model_ro) -> None:
    from typehaus.emit.draw.siteplan_ground import _under_hydrants

    assert _under_hydrants(catlin_model_ro, "DRW-G-HYDRANT")
    assert not _under_hydrants(catlin_model_ro, "no such drywell")


def test_a_bed_over_a_drop_is_advice_not_a_failure(catlin_model_ro) -> None:
    from types import SimpleNamespace

    from typehaus.checks.advisory.bed_edge_drop import bed_edge_drop
    from typehaus.findings import Result

    ctx = SimpleNamespace(model=catlin_model_ro, plan=catlin_model_ro.plan)
    assert {f.result for f in bed_edge_drop(ctx)} == {Result.ADVISORY}


def test_a_bed_with_no_ground_height_is_unknown_not_passed(catlin_model_ro) -> None:
    from types import SimpleNamespace

    from typehaus.checks.advisory.bed_edge_drop import bed_edge_drop
    from typehaus.findings import Result

    model = _with_site(catlin_model_ro, grade=None)
    bare = [b.model_copy(update={"ground_elevation": None})
            for b in model.plan.elements_of_kind("PlantingBed")]
    plan = model.plan
    model.plan = SimpleNamespace(
        project=plan.project, storeys=plan.storeys, by_tag=plan.by_tag,
        all_elements=plan.all_elements,
        elements_of_kind=lambda kind: bare if kind == "PlantingBed"
        else plan.elements_of_kind(kind))
    found = bed_edge_drop(SimpleNamespace(model=model, plan=model.plan))
    assert [f.result for f in found] == [Result.UNKNOWN]
    assert bare[0].tag in found[0].message


def test_the_ground_storey_is_found_by_elevation_not_by_name():
    from types import SimpleNamespace as NS

    from typehaus.emit.draw.siteplan import _ground_storeys
    from typehaus.quantities import ft

    levels = (("cellar", -9), ("ground", 0), ("chambers", 10), ("court", -9), ("garden", 0))
    homes = {"court": "court", "garden": "garden"}
    model = NS(
        plan=NS(project=NS(site=NS(grade=ft(-2))),
                storeys=[NS(tag=tag, elevation=ft(z)) for tag, z in levels],
                building_of=lambda tag: homes.get(tag, "house"),
                buildings=lambda: [NS(tag="house", kind="dwelling"),
                                   NS(tag="court", kind="accessory"),
                                   NS(tag="garden", kind="dwelling")]),
        rooms=[NS(storey=tag) for tag in ("cellar", "ground", "chambers")], roofs=[])
    # A dwelling with no room or roof still shows its walls; a roomless outbuilding does not.
    assert _ground_storeys(model) == {"cellar", "ground", "garden"}
