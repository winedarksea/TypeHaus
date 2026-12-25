"""R806.2 attic ventilation: the nested roof eave trim is walked, and the ratio is graded.

The garage's vented eave is ``Roof.eave_trim`` (``RF-GARAGE``), not a top-level element.
Its ridge is the RDM p. 41 vented peak, so the ridge takes Profile Vent's printed rating; the
grade tests supply authored ratings through a plan wrapper, which keeps the house source
untouched.
"""

from __future__ import annotations

import dataclasses
from types import SimpleNamespace

import pytest
from shapely.geometry import Polygon

from typehaus.checks.code.residential.attic_ventilation import attic_ventilation
from typehaus.findings import Result
from typehaus.model.spatial import Roof


class _PlanWithEaveRatings:
    """The catlin plan with the named roofs' eave trims swapped for rated copies."""

    def __init__(self, plan, trims_by_tag):
        self._plan = plan
        self._trims = trims_by_tag

    def __getattr__(self, name):
        return getattr(self._plan, name)

    def all_elements(self):
        return (self._swap(element) for element in self._plan.all_elements())

    def by_tag(self, tag):
        return self._swap(self._plan.by_tag(tag))

    def _swap(self, element):
        if isinstance(element, Roof) and element.tag in self._trims:
            return element.model_copy(update={"eave_trim": self._trims[element.tag]})
        return element


def _without_profile_vent(model):
    """The model with RF-GARAGE's Profile Vent members dropped: an unrated vented ridge."""
    roofs = [roof if roof.tag != "RF-GARAGE" else dataclasses.replace(roof, members=tuple(
        m for m in roof.members if m.connection != "ridge:profile-vent")) for roof in model.roofs]
    return dataclasses.replace(model, roofs=roofs)


def _rated_garage_ctx(catlin_plan, catlin_ctx, *, soffit, ridge, model=None):
    garage = catlin_plan.by_tag("RF-GARAGE")
    rated = garage.eave_trim.model_copy(update={
        "soffit_nfva_in2_per_ft": soffit,
        "ridge_vent_nfva_in2_per_ft": ridge,
    })
    plan = _PlanWithEaveRatings(catlin_plan, {"RF-GARAGE": rated})
    return SimpleNamespace(model=model or catlin_ctx.model, plan=plan)


def test_nested_vented_eave_is_graded_on_the_profile_vent_rating(catlin_ctx):
    """RF-GARAGE vents through its nested trim: 6.48 at the eaves, Profile Vent's 23.4 up top."""
    findings = attic_ventilation(catlin_ctx)
    assert len(findings) == 1
    finding = findings[0]
    assert "no vented eave" not in finding.message
    # 23.4 in²/ft over 24'-0" of ridge (562) + 6.48 over 48 LF of eave (311); rakes are not intake.
    assert finding.result is Result.PASS
    assert finding.message.startswith("873 in² net free area over 576 sf")


@pytest.mark.parametrize("soffit, ridge", [(10.0, 12.5), (10.0, None)])
def test_intake_at_one_fifty_passes_and_unrated_ridge_cannot_fail_it(
        catlin_plan, catlin_ctx, soffit, ridge):
    """Ratings clear 1/150 (553 in²) on intake alone: unrated runs can only add."""
    ctx = _rated_garage_ctx(catlin_plan, catlin_ctx, soffit=soffit, ridge=ridge)
    (finding,) = attic_ventilation(ctx)
    assert finding.result is Result.PASS
    assert "in² net free area" in finding.message


def test_short_intake_with_unrated_ridge_is_unknown_not_fail(catlin_plan, catlin_ctx):
    ctx = _rated_garage_ctx(catlin_plan, catlin_ctx, soffit=2.0, ridge=None,
                            model=_without_profile_vent(catlin_ctx.model))
    (finding,) = attic_ventilation(ctx)
    assert finding.result is Result.UNKNOWN
    assert "RF-GARAGE ridge vent net free area" in finding.message
    assert "RF-GARAGE soffit" not in finding.message


def test_known_short_ratings_fail(catlin_plan, catlin_ctx):
    """2 in²/ft intake and ridge is about 200 in² over ~576 sf: short of 1/150 and 1/300."""
    ctx = _rated_garage_ctx(catlin_plan, catlin_ctx, soffit=2.0, ridge=2.0)
    (finding,) = attic_ventilation(ctx)
    assert finding.result is Result.FAIL
    assert "1/150" in finding.message and "1/300" in finding.message


def test_balanced_exhaust_clears_the_one_three_hundredth_exception(catlin_plan, catlin_ctx):
    """283 in² with 47% up high clears 1/300 (~277 in²) though it misses 1/150 (553 in²)."""
    ctx = _rated_garage_ctx(catlin_plan, catlin_ctx, soffit=3.1, ridge=5.6)
    (finding,) = attic_ventilation(ctx)
    assert finding.result is Result.PASS
    assert "exception 2" in finding.message


def test_the_house_roof_is_still_graded_beside_the_vented_garage(catlin_ctx):
    """R806.5 partitions the roofs with R806.2: the vented garage leaves the house graded."""
    from typehaus.checks.code.unvented_roof import _vented_roof_tags, unvented_roof_insulation

    assert _vented_roof_tags(catlin_ctx) == {"RF-GARAGE"}
    findings = unvented_roof_insulation(catlin_ctx)
    assert findings and all(f.result is not Result.NOT_APPLICABLE for f in findings)
    assert any("ROOF" in f.message and f.result is Result.PASS for f in findings)


def _with_soffit(ctx, roof_tag, **fields):
    """A second roof's vented soffit: the plan plus one EaveSoffit along ``roof_tag``'s edge."""
    from typehaus import inch
    from typehaus.model.trim import EaveSoffit
    from typehaus.quantities import Point2D, m

    roof = next(r for r in ctx.model.roofs if r.tag == roof_tag)
    x0, y0, x1, _ = Polygon(roof.footprint).bounds
    path = (Point2D(x=m(x0), y=m(y0)), Point2D(x=m(x1), y=m(y0)))
    soffit = EaveSoffit(tag="TR-SOFFIT", path=path, vented=True, thickness=inch(12),
                        depth=inch(1), top_elevation=m(roof.eave_z_m),
                        net_free_area_in2_per_ft=9.0, **fields)
    elements = [*ctx.plan.all_elements(), soffit]
    plan = _PlanWithEaveRatings(ctx.plan, {})
    plan.all_elements = lambda: iter(elements)
    return SimpleNamespace(plan=plan, model=ctx.model, profile=ctx.profile)


def test_a_free_standing_vented_soffit_vents_only_the_roof_it_runs_along(catlin_ctx):
    from typehaus.checks.code.unvented_roof import _vented_roof_tags, unvented_roof_insulation

    ctx = _with_soffit(catlin_ctx, "RF-GARAGE", host_ref="FS-GARAGE")
    assert _vented_roof_tags(ctx) == {"RF-GARAGE"}
    assert Result.NOT_APPLICABLE not in {f.result for f in unvented_roof_insulation(ctx)}
    # Along the house's own eave it vents the house, whatever the garage's trim does.
    assert "RF-HOUSE" in _vented_roof_tags(_with_soffit(catlin_ctx, "RF-HOUSE"))
