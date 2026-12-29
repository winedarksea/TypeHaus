"""The starter's sunken court (decision #191) against ``notes/starter_basis.md`` section 18:
the derived record, and the Minn. R. 1309.0404 table read off it."""

from __future__ import annotations

import copy
from dataclasses import replace
from types import SimpleNamespace

import pytest

from typehaus.checks.code.residential.stair_end_risers import stair_end_risers
from typehaus.checks.code.residential.window_well import _grade, well_drainage, well_ladder
from typehaus.checks.structural._mn_r404_cantilever_table import row_for
from typehaus.checks.structural.cast_well import cast_well_wall
from typehaus.findings import Result

IN = 0.0254


@pytest.fixture(scope="module")
def starter(starter_dir):
    from typehaus.jurisdictions import get_profile
    from typehaus.resolve import resolve
    from typehaus.source import load_plan

    plan = load_plan(starter_dir).plan
    model, _ = resolve(plan)
    return plan, model, get_profile("mn-2020")


@pytest.fixture(scope="module")
def well(starter):
    return starter[1].window_wells[0]


def _ctx(starter, record):
    return SimpleNamespace(plan=starter[0], profile=starter[2],
                           model=SimpleNamespace(window_wells=[record]))


def _walls(starter, record, **cast):
    return cast_well_wall(_ctx(starter, replace(record, cast=replace(record.cast, **cast))))


def test_the_court_is_poured_with_the_basement(starter, well):
    model, cast = starter[1], well.cast
    house = model.wall(well.wall_tag)
    assert well.rim_z_m == pytest.approx(house.z1_m)
    assert cast.wall_base_z_m == pytest.approx(house.z0_m)
    assert cast.slab_top_z_m / IN == pytest.approx(-74.375)
    assert cast.wall_height_m / IN == pytest.approx(65.0)
    assert cast.backfill_m / IN == pytest.approx(50.4, abs=0.05)
    slab = next(s for s in model.solids if s.category == "window_well_slab")
    assert len(slab.voids) == 2 and slab.z1_m / IN == pytest.approx(-73.5625, abs=0.01)
    assert _grade(well, "R310.2.3").result is Result.PASS


def test_the_table_row(starter, well):
    """10 in. wall, 6' x 5' row, ML: #4 @ 40 needed, #5 @ 48 drawn. Note f is the owner's word."""
    (_t, height, fill), cells = row_for(10.0, 65.0 / 12, 50.4 / 12)
    assert (height, fill) == (6, 5)
    assert cells[1][:2] == (4, 40)
    passed, bearing = cast_well_wall(_ctx(starter, well))
    assert passed.result is Result.PASS and "#5 @ 48\"" in passed.message
    assert bearing.result is Result.PASS and "owner's assumption" in bearing.message
    plan, model, profile = starter
    site = plan.project.site.model_copy(update={"cast_well_soil_bearing_psf": None})
    silent = plan.model_copy(update={"project": plan.project.model_copy(update={"site": site})})
    open_ = cast_well_wall(_ctx((silent, model, profile), well))[1]
    assert open_.result is Result.UNKNOWN and "2,000 psf" in open_.message


@pytest.mark.parametrize("change, expected, words", [
    ({"slab_thickness_m": 0.0}, Result.UNKNOWN, "no floor slab"),
    ({"wall_height_m": 120 * IN, "backfill_m": 110 * IN}, Result.FAIL, "outside the table"),
    ({"slab_edge_m": 0.0}, Result.FAIL, "touches a wall"),
    ({"vertical_spacing_m": 66 * IN}, Result.FAIL, "less steel"),
    ({"bar_centre_from_soil_m": 3 * IN}, Result.FAIL, "note c"),
    ({"bar_grade_ksi": 40}, Result.FAIL, "Grade 60"),
])
def test_a_condition_off_the_table_is_never_a_pass(starter, well, change, expected, words):
    first = _walls(starter, well, **change)[0]
    assert first.result is expected and words in first.message


def test_the_stair_stands_clear_of_the_escape_opening(starter, well):
    assert [f.result for f in well_ladder(_ctx(starter, well))] == [Result.PASS]
    crowded = replace(well, cast=replace(well.cast, steps_encroachment_m=7 * IN))
    assert [f.result for f in well_ladder(_ctx(starter, crowded))] == [Result.FAIL]


def test_the_notch_opens_the_wall_down_to_the_stair_head(starter, well):
    model = starter[1]
    rim = [s for s in model.solids if s.tag.startswith(f"{well.tag}-RIM")]
    assert len(rim) == 2 and well.cast.notch_sill_m / IN == pytest.approx(-36.6875)
    stair = next(s for s in model.stairs if s.tag == well.cast.steps_ref)
    assert stair.riser_count == 5


@pytest.mark.parametrize("thin, gap, expected, words", [
    (None, 0.0, Result.PASS, "notch, 7.50\" onto SL-GATE-SILL"),
    (8.0, 0.0, Result.FAIL, "R311.7.5.2 asks 10"),
    (None, 1.0, Result.FAIL, "riser"),
])
def test_the_notched_wall_is_a_graded_step(starter, well, thin, gap, expected, words):
    """The wall top is the fifth step: its own depth and the riser past it are both read."""
    plan, model, profile = starter
    moved = replace(well.cast, thickness_m=thin * IN if thin else well.cast.thickness_m,
                    notch_sill_m=well.cast.notch_sill_m - gap * IN)
    ours = copy.copy(model)
    ours.window_wells = [replace(well, cast=moved)]
    ours.stairs = [s for s in model.stairs if s.tag == well.cast.steps_ref]
    found = stair_end_risers(SimpleNamespace(plan=plan, model=ours, profile=profile))
    assert [f.result for f in found] == [expected] and words in found[0].message


def test_rain_reaches_the_drain_tile(starter, well):
    trench = next(s for s in starter[1].solids if s.category == "window_well_drain_column")
    bed = next(b for b in starter[1].footing_beddings if b.tag == well.bed_tag)
    assert trench.z0_m == pytest.approx(bed.stone_z0_m)
    assert trench.z1_m == pytest.approx(well.cast.wall_base_z_m)
    sealed = replace(well, cast=replace(well.cast, opening_rings=()))
    dry = replace(well, drain_column_m3=0.0)
    assert [well_drainage(_ctx(starter, r))[0].result for r in (well, sealed, dry)] == [
        Result.PASS, Result.FAIL, Result.FAIL]


@pytest.mark.parametrize("change, resolves", [
    ({"steps_ref": "ST-MAIN"}, True),  # a stair, but not one in the court
    ({"sill": -90}, False),  # a notch cut below the floor
])
def test_a_bad_way_out_is_caught(starter, change, resolves):
    from typehaus.model import WindowWell
    from typehaus.quantities import inch
    from typehaus.resolve import resolve

    def edit(el):
        if not isinstance(el, WindowWell):
            return el
        if "sill" in change:
            low = el.notch.model_copy(update={"sill_elevation": inch(change["sill"])})
            return el.model_copy(update={"notch": low})
        return el.model_copy(update=change)

    plan = starter[0]
    model, _ = resolve(plan.model_copy(update={"elements": {
        key: tuple(edit(el) for el in els) for key, els in plan.elements.items()}}))
    assert bool(model.window_wells) is resolves
    if resolves:
        assert not model.window_wells[0].cast.steps_found


def test_the_notes_name_a_gate_only_where_one_is_modelled(starter):
    from typehaus.emit.draw.foundation_court_notes import court_notes

    plan, model, _profile = starter
    said = " ".join(court_notes(model))
    assert "gate at its head" in said
    assert "dig a trench inside it down to the footing drain tile" in said
    bare = SimpleNamespace(
        window_wells=model.window_wells, stairs=model.stairs, plan=SimpleNamespace(
            project=plan.project, elements_of_kind=lambda kind: [
                e for e in plan.elements_of_kind(kind) if kind != "Railing"]))
    said = " ".join(court_notes(bare))
    assert "Sunken patio stair:" in said and "gate" not in said


def test_a_turned_court_measures_along_its_own_walls():
    """Turning the whole site moves no offset; a square court's words are the oracle."""
    from shapely.affinity import rotate
    from shapely.geometry import Polygon, box

    from typehaus.emit.draw.foundation_court_notes import _place

    def said(turn: float) -> str:
        rings = [Polygon(rotate(shape, turn, origin=(0, 0)).exterior.coords[:-1])
                 for shape in (box(0.2, 0.3, 0.7, 0.9), box(0, 0, 3, 2))]
        model = SimpleNamespace(plan=SimpleNamespace(project=SimpleNamespace(
            site=None)))
        return _place(model, *(list(ring.exterior.coords[:-1]) for ring in rings))

    square = said(0)
    assert "off the W wall" in square and "off the S wall" in square
    assert said(20) == square


@pytest.mark.parametrize("site_says, place_says, why", [
    ({"soil_bearing_psf": 1500.0}, {}, "the site states 1,500 psf"),
    ({"soil_class": "CL"}, {}, "the soil is CL"),
    ({"soil_class": "ML", "soil_basis": "geotechnical"}, {}, "soils report"),
    ({}, {"extends": "mn-2020", "name": "river-county", "soil_bearing_psf": 1500.0},
     "river-county states 1,500 psf"),
])
def test_a_stated_worse_soil_beats_the_owners_assumption(starter, well, site_says, place_says,
                                                         why):
    from typehaus.emit.draw.schedules.structural_criteria import design_criteria_table
    from typehaus.model.site import SoilBasis

    plan, model, profile = starter
    if "soil_basis" in site_says:
        site_says = {**site_says, "soil_basis": SoilBasis(
            provenance="geotechnical", basis="test boring", source="test")}
    site = plan.project.site.model_copy(update=site_says)
    stated = plan.model_copy(update={"project": plan.project.model_copy(update={"site": site})})
    place = replace(profile, **place_says)
    finding = cast_well_wall(_ctx((stated, model, place), well))[1]
    assert finding.result is not Result.PASS and "not applied" in finding.message
    assert why in finding.message

    def bearing_row(plan_, profile_):
        drawn = copy.copy(model)
        drawn.plan = plan_
        return dict(design_criteria_table(drawn, profile_).rows)["Soil bearing"]

    assert "egress court" not in bearing_row(stated, place)
    assert "2,000 psf under the egress court footing" in bearing_row(plan, profile)


@pytest.mark.parametrize("soil", ["MH", "CH"])
def test_a_plastic_clay_refuses_the_assumption(starter, soil):
    from typehaus.checks.soil import cast_well_assumption

    plan, _model, profile = starter
    site = plan.project.site.model_copy(update={"soil_class": soil})
    stated = plan.model_copy(update={"project": plan.project.model_copy(update={"site": site})})
    assert cast_well_assumption(stated, profile) == (2000.0, f"the soil is {soil}")


def test_s001_says_a_soils_report_where_the_house_has_one(starter):
    from typehaus.emit.draw.schedules.structural_criteria import design_criteria_table
    from typehaus.model.site import SoilBasis

    plan, model, profile = starter
    report = SoilBasis(provenance="geotechnical", basis="test boring", source="test")
    site = plan.project.site.model_copy(update={"soil_basis": report})
    drawn = copy.copy(model)
    drawn.plan = plan.model_copy(update={"project": plan.project.model_copy(update={"site": site})})
    assert dict(design_criteria_table(drawn, profile).rows)["Soil class"] == "ML"
    assert "no soils report" in dict(design_criteria_table(model, profile).rows)["Soil class"]
