"""R807.1 under a truss roof: only a ceiling hatch between two chords reaches the attic."""

from __future__ import annotations

from dataclasses import replace

import pytest
from _helpers import check_context
from shapely.geometry import Polygon

from typehaus.checks.code.mn_residential.attic import attic_access_insulation
from typehaus.checks.code.mn_residential.attic_trussed import _grade as _grade_record
from typehaus.checks.code.mn_residential.attic_trussed import trussed_attic_access
from typehaus.findings import Result
from typehaus.model.attic_access import AtticAccess
from typehaus.quantities import inch, pt
from typehaus.resolve import resolve
from typehaus.resolve.attic_accesses import _record
from typehaus.resolve.roof_geometry import roof_is_trussed
from typehaus.source import load_plan


@pytest.fixture(scope="module")
def starter(starter_dir):
    model, _ = resolve(load_plan(starter_dir).plan)
    return model


def _grade(model, hatches, grader=None):
    """Grade with the upper storey's hatches (and records) swapped; the model is restored."""
    plan, records = model.plan, model.attic_accesses
    keep = [e for e in plan.storey_elements("upper") if not isinstance(e, AtticAccess)]
    model.plan = plan.model_copy(update={"elements": {**plan.elements,
                                                      "upper": (*keep, *hatches)}})
    roofs = [r for r in model.roofs if r.storey == "upper" and roof_is_trussed(model, r)]
    model.attic_accesses = [_record(model, "upper", roofs, h) for h in hatches]
    try:
        if grader is not None:
            return grader(check_context(model=model))
        return trussed_attic_access(model, "upper", roofs)
    finally:
        model.plan, model.attic_accesses = plan, records


def test_stair_does_not_reach_a_truss_attic(starter):
    assert any(s.to_storey == "upper" for s in starter.stairs)
    [finding] = _grade(starter, [])
    assert finding.result is Result.FAIL and "no ceiling access" in finding.message


def test_hatch_between_chords_passes_and_across_one_fails(starter):
    def hatch(x0):  # 22 1/2" x 30 1/2"; chords at x = 144" and 168"
        return AtticAccess(uid="TESTAAAAAA", tag="AA-T", outline=(
            pt(inch(x0), inch(212.75)), pt(inch(x0 + 22.5), inch(212.75)),
            pt(inch(x0 + 22.5), inch(243.25)), pt(inch(x0), inch(243.25))))

    [ok] = _grade(starter, [hatch(144.75)])
    assert ok.result is Result.PASS, ok.message
    [cut] = _grade(starter, [hatch(150.0)])
    assert cut.result is Result.FAIL and "truss-007" in cut.message


def test_hatch_lid_is_graded_against_the_r49_floor(starter):
    [real] = [e for e in starter.plan.storey_elements("upper") if isinstance(e, AtticAccess)]
    [ok] = _grade(starter, [real], attic_access_insulation)
    assert ok.result is Result.PASS, ok.message
    thin = real.model_copy(update={"r_value": 48.6})
    [low] = _grade(starter, [thin], attic_access_insulation)
    assert low.result is Result.FAIL and "R-48.6" in low.message


def test_a_hatch_over_the_stair_is_not_readily_accessible(starter):
    """R807.1's "readily accessible": no ladder stands on a flight (decision #173)."""
    [record] = starter.attic_accesses
    assert _grade_record(starter, record, "attic").result is Result.PASS
    stair = next(s for s in starter.stairs if s.to_storey == "upper")
    c = Polygon(stair.outline).representative_point()
    x0, y0 = c.x - record.short_m / 2, c.y - record.long_m / 2
    moved = replace(record, ring=((x0, y0), (x0 + record.short_m, y0),
                                  (x0 + record.short_m, y0 + record.long_m),
                                  (x0, y0 + record.long_m)))
    finding = _grade_record(starter, moved, "attic")
    assert finding.result is Result.FAIL and stair.tag in finding.message
