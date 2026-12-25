"""Site setback check (→ Permit-ready plan set Phase 4)."""

from __future__ import annotations

import pytest
import copy

from typehaus.checks import run_from_model
from typehaus.checks.registry import Tier


def _model_with_site(catlin_model, **site_updates):
    """Pydantic models are frozen — model_copy(update=...) is the immutable-edit path."""
    model = copy.copy(catlin_model)
    site = catlin_model.plan.project.site.model_copy(update=site_updates)
    project = catlin_model.plan.project.model_copy(update={"site": site})
    model.plan = catlin_model.plan.model_copy(update={"project": project})
    return model


@pytest.mark.catlin
def test_catlin_site_setback_passes(catlin_model):
    report = run_from_model(catlin_model, [], tier=Tier.CODE, only="code.site_setback")
    matched = [f for f in report.findings if f.check_id == "code.site_setback"]
    assert matched and all(f.result.value == "pass" for f in matched)


def test_shrunk_parcel_fails(catlin_model):
    from typehaus.quantities import ft, pt

    model = _model_with_site(
        catlin_model,
        parcel=(pt(ft(0), ft(0)), pt(ft(36), ft(0)), pt(ft(36), ft(36)), pt(ft(0), ft(36))),
    )
    report = run_from_model(model, [], tier=Tier.CODE, only="code.site_setback")
    matched = [f for f in report.findings if f.check_id == "code.site_setback"]
    assert matched and any(f.result.value == "fail" for f in matched)


def test_a_building_past_the_lot_line_fails(catlin_model):
    """The whole house stands south of this parcel, farther from its front edge than the
    setback asks: distance alone would pass it."""
    from typehaus.model.site import SetbackSpec
    from typehaus.quantities import ft, pt

    model = _model_with_site(
        catlin_model,
        parcel=(pt(ft(-200), ft(500)), pt(ft(200), ft(500)), pt(ft(200), ft(700)),
                pt(ft(-200), ft(700))),
        setbacks=(SetbackSpec(edge=0, distance=ft(10), label="FRONT"),),
    )
    report = run_from_model(model, [], tier=Tier.CODE, only="code.site_setback")
    failed = [f for f in report.findings if f.result.value == "fail"]
    assert len(failed) == 1 and "outside the parcel" in failed[0].message


def test_no_parcel_is_unknown(catlin_model):
    model = _model_with_site(catlin_model, parcel=(), setbacks=())
    report = run_from_model(model, [], tier=Tier.CODE, only="code.site_setback")
    matched = [f for f in report.findings if f.check_id == "code.site_setback"]
    assert matched and all(f.result.value == "unknown" for f in matched)


@pytest.mark.catlin
def test_catlin_foundation_grading_wants_6in_within_10ft(catlin_model):
    from typehaus.model.site import SpotElevation
    from typehaus.quantities import ft, inch, pt

    # R401.3 is 6" of fall within 10'. The garage's west spot shows 3" at 4.5'; no spot beside
    # it reaches 6", but RG-W-BASIN's floor, 15" down at 8.75', is grade on that stretch.
    report = run_from_model(catlin_model, [], tier=Tier.CODE, only="code.R401_3_grading")
    [finding] = [f for f in report.findings if f.check_id == "code.R401_3_grading"]
    assert finding.result.value == "pass" and "RG-W-BASIN" in finding.message
    site = catlin_model.plan.project.site
    spot = SpotElevation(position=pt(ft(-3), ft(55)), elevation=site.grade - inch(6))
    model = _model_with_site(catlin_model, spot_elevations=(*site.spot_elevations, spot))
    report = run_from_model(model, [], tier=Tier.CODE, only="code.R401_3_grading")
    matched = [f for f in report.findings if f.check_id == "code.R401_3_grading"]
    assert matched and all(f.result.value == "pass" for f in matched)
    assert all(f.code_ref == "R401.3" for f in matched)


def test_a_basin_floor_is_evidence_for_its_stretch_only():
    from typehaus.checks.code.residential.lot_drainage import Station, verdict

    spot = Station((0.0, 1.37), 0, (0.0, 0.0), (0.0, 1.0), 1.37, 0.076, None)
    basin = Station((0.3, 2.67), 0, (0.3, 0.0), (0.0, 1.0), 2.67, 0.38, None, "RG-X")
    assert verdict(spot, [spot]) == "unspotted"
    assert verdict(spot, [spot, basin]) == "fall"
    far = Station((9.0, 2.67), 0, (9.0, 0.0), (0.0, 1.0), 2.67, 0.38, None, "RG-X")
    assert verdict(spot, [spot, far]) == "unspotted"  # another stretch proves nothing here


def test_grading_fails_when_grade_rises_toward_foundation(catlin_model):
    from typehaus.model.site import SpotElevation
    from typehaus.quantities import ft, pt

    # A spot 2' south of the house south wall (y=0) that sits +6" ABOVE the datum: grade
    # rises toward the foundation instead of falling away from it.
    rising = SpotElevation(position=pt(ft(18), ft(-2)), elevation=ft(0, 6))
    model = _model_with_site(catlin_model, spot_elevations=(rising,))
    report = run_from_model(model, [], tier=Tier.CODE, only="code.R401_3_grading")
    matched = [f for f in report.findings if f.check_id == "code.R401_3_grading"]
    assert matched and any(f.result.value == "fail" for f in matched)


def test_grading_unknown_without_spot_elevations(catlin_model):
    model = _model_with_site(catlin_model, spot_elevations=())
    report = run_from_model(model, [], tier=Tier.CODE, only="code.R401_3_grading")
    matched = [f for f in report.findings if f.check_id == "code.R401_3_grading"]
    assert matched and all(f.result.value == "unknown" for f in matched)


@pytest.mark.catlin
def test_catlin_impervious_grading_passes(catlin_model):
    report = run_from_model(catlin_model, [], tier=Tier.CODE, only="code.R401_3_impervious")
    matched = [f for f in report.findings if f.check_id == "code.R401_3_impervious"]
    assert matched and all(f.result.value == "pass" for f in matched)
    assert all(f.code_ref == "R401.3" for f in matched)


def test_impervious_grading_fails_when_surface_slopes_toward_foundation(catlin_model):
    from typehaus.model.site import ImperviousSurface
    from typehaus.quantities import ft, pt

    # A patio abutting the east wall (x=36') whose outer edge sits ABOVE its foundation edge:
    # the slab drains back toward the house instead of away from it.
    back_pitched = ImperviousSurface(
        label="bad patio",
        outline=(pt(ft(36), ft(10)), pt(ft(42), ft(10)),
                 pt(ft(42), ft(22)), pt(ft(36), ft(22))),
        near_elevation=ft(0, -4),
        far_elevation=ft(0, -1),
    )
    model = _model_with_site(catlin_model, impervious_surfaces=(back_pitched,))
    report = run_from_model(model, [], tier=Tier.CODE, only="code.R401_3_impervious")
    matched = [f for f in report.findings if f.check_id == "code.R401_3_impervious"]
    assert matched and any(f.result.value == "fail" for f in matched)


def test_impervious_grading_fails_when_slope_below_two_percent(catlin_model):
    from typehaus.model.site import ImperviousSurface
    from typehaus.quantities import ft, pt

    # 6' patio that falls only 1" (1.4%) — away from the foundation but short of the 2% minimum.
    shallow = ImperviousSurface(
        label="shallow patio",
        outline=(pt(ft(36), ft(10)), pt(ft(42), ft(10)),
                 pt(ft(42), ft(22)), pt(ft(36), ft(22))),
        near_elevation=ft(0, -1),
        far_elevation=ft(0, -2),
    )
    model = _model_with_site(catlin_model, impervious_surfaces=(shallow,))
    report = run_from_model(model, [], tier=Tier.CODE, only="code.R401_3_impervious")
    matched = [f for f in report.findings if f.check_id == "code.R401_3_impervious"]
    assert matched and any(f.result.value == "fail" for f in matched)


def test_impervious_grading_is_na_without_surfaces(catlin_model):
    # N/A, not silence: the erosion inspection folds this check alone, and no finding is UNKNOWN.
    model = _model_with_site(catlin_model, impervious_surfaces=())
    report = run_from_model(model, [], tier=Tier.CODE, only="code.R401_3_impervious")
    matched = [f for f in report.findings if f.check_id == "code.R401_3_impervious"]
    assert [f.result.value for f in matched] == ["not_applicable"]


def test_a_stem_gapped_under_a_door_is_still_a_building(catlin_model):
    """The garage stem is an open U under its overhead door; W-G-N above spans the gap."""
    from typehaus.checks.code.residential._common import _foundation_enclosures

    class _Ctx:
        model = catlin_model

    areas = sorted(round(p.area * 10.7639) for p in _foundation_enclosures(_Ctx()))
    assert areas == [576, 1296]  # the garage and the house; the sunken court is a hole


def test_a_slab_house_with_no_foundation_wall_is_graded_around_its_walls():
    """R401.3 falls back to the ground floor's ring, and no paving there is N/A, not silence."""
    from _helpers import BUNGALOW

    from typehaus.model.site import SpotElevation
    from typehaus.quantities import ft, inch, pt
    from typehaus.resolve import resolve
    from typehaus.resolve.building_enclosures import foundation_enclosures
    from typehaus.source import load_plan

    model = resolve(load_plan(BUNGALOW).plan)[0]
    [stem] = foundation_enclosures(model)
    model.walls = [wall for wall in model.walls if not wall.is_foundation]
    [ring] = foundation_enclosures(model)
    assert ring.symmetric_difference(stem).area < 0.02 * stem.area

    def verdicts(cid, grade):
        x0, y0, x1, y1 = (v / 0.3048 for v in ring.bounds)
        around = [(x0 - 9, (y0 + y1) / 2), (x1 + 9, (y0 + y1) / 2),
                  ((x0 + x1) / 2, y0 - 9), ((x0 + x1) / 2, y1 + 9)]
        spots = tuple(SpotElevation(position=pt(ft(x), ft(y)), elevation=grade)
                      for x, y in around)
        report = run_from_model(_model_with_site(model, spot_elevations=spots), [],
                                tier=Tier.CODE, only=cid)
        return [f.result.value for f in report.findings if f.check_id == cid]

    datum = model.plan.project.site.grade
    assert verdicts("code.R401_3_grading", datum - inch(7)) == ["pass"]
    assert verdicts("code.R401_3_grading", datum) != ["pass"]
    assert verdicts("code.R401_3_impervious", datum) == ["not_applicable"]
    model.walls = []
    assert verdicts("code.R401_3_impervious", datum) == ["unknown"]


def test_a_yard_wall_is_held_to_its_own_limit_not_the_buildings(starter_model):
    """The starter's cast egress court stands forward of the house: no building, so the front
    setback runs past it, and only a stated yard-wall limit judges it."""
    from typehaus.emit.draw.siteplan_facts import setback_rows
    from typehaus.model.site import ZoningLimits

    site = starter_model.plan.project.site
    front, *_, court = setback_rows(starter_model, site)
    assert court[:2] == ("Yard walls, south", "None stated") and court[2] != front[2]

    held = _model_with_site(starter_model, zoning_limits=ZoningLimits(yard_wall_setback_ft=30.0))
    report = run_from_model(held, [], tier=Tier.CODE, only="code.site_setback")
    failed = [f.message for f in report.findings if f.result.value == "fail"]
    assert len(failed) == 1 and failed[0].startswith("WW-B-EGRESS") and "yard-wall" in failed[0]


def test_a_walled_shed_with_no_roof_still_keeps_the_setback(starter_model):
    """Nothing shows these walls are yard walls, so the main setback holds them."""
    from dataclasses import replace

    from typehaus.quantities import ft

    # The front lot line is y = -35'; the shed stands 1' inside it.
    ring = [(ft(x).meters, ft(y).meters) for x, y in ((0, -34), (10, -34), (10, -26), (0, -26))]
    shed = [replace(starter_model.walls[0], tag=f"W-SHED-{i}", axis=(a, ring[(i + 1) % 4]))
            for i, a in enumerate(ring)]
    model = copy.copy(starter_model)
    model.walls = [*starter_model.walls, *shed]
    report = run_from_model(model, [], tier=Tier.CODE, only="code.site_setback")
    [failed] = [f for f in report.findings if f.result.value == "fail"]
    assert failed.message.startswith("wall W-SHED-") and '288.0" short of the FRONT' in failed.message
