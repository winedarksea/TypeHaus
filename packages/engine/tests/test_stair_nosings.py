"""Tread depth and nosings measured off the built stair (``_stair_house``)."""

from dataclasses import replace

import pytest
from _helpers import check_context
from _stair_house import SPLIT, stair_house, stair_of, stair_plan

from typehaus.checks.code.residential.stair_arrival import stair_head_landing
from typehaus.checks.code.residential.stair_nosings import runs, tread_depth
from typehaus.findings import Result
from typehaus.resolve import resolve

_IN = 0.0254


@pytest.mark.parametrize(("tag", "depth", "count", "projection", "noses"), [
    ("ST-SPLIT", 10.0, 13, 1.0, 15), ("ST-LEVEL", 10.0, 14, 1.0, 16),
    ("ST-EXT", 11.0, 4, 0.0, 4)])
def test_hand_numbers(tag, depth, count, projection, noses):
    """Every straight tread one going deep, the last to its landing or floor nosing."""
    measured = runs(stair_of(stair_house(), tag))
    depths = [d for run, _ in measured for d in run]
    projections = [p for _, run in measured for p in run]
    assert len(depths) == count and len(projections) == noses
    assert all(d / _IN == pytest.approx(depth, abs=1e-3) for d in depths)
    assert all(p / _IN == pytest.approx(projection, abs=1e-3) for p in projections)


def _findings(model, tag):
    return [f for f in tread_depth(check_context(model=model))
            if f.message.startswith(f"{tag}:")]


def test_a_landing_edge_without_its_nosing_fails():
    """Drop the landing lip and the last lower tread runs to the riser face: 11" vs 10"."""
    house = stair_house()
    stair = stair_of(house, "ST-LEVEL")
    assert [f.result for f in _findings(house, "ST-LEVEL")] == [Result.PASS]
    bare = replace(stair, finish_parts=tuple(
        p for p in stair.finish_parts if p.key != "landing-lower:nosing"))
    [finding] = _findings(replace(house, stairs=[bare]), "ST-LEVEL")
    assert finding.result is Result.FAIL and "R311.7.5.2.1" in finding.message


def test_a_carpeted_flight_with_no_nosing_at_its_head_fails():
    plan = stair_plan().with_elements("main", [
        SPLIT.model_copy(update={"head_nosing_material": None}) if e.tag == "ST-SPLIT" else e
        for e in stair_plan().storey_elements("main")])
    model, _ = resolve(plan)
    [finding] = _findings(model, "ST-SPLIT")
    assert finding.result is Result.FAIL and "head_nosing_material" in finding.message


def test_the_stairhead_has_36_inches_and_a_flight_outside_a_well_is_na():
    findings = stair_head_landing(check_context(model=stair_house()))
    assert {f.message.replace("N/A — ", "").split()[0]: f.result for f in findings} == {
        "ST-SPLIT": Result.PASS, "ST-LEVEL": Result.PASS, "ST-EXT": Result.NOT_APPLICABLE}


@pytest.mark.catlin
def test_catlin_treads_and_stairheads_pass(catlin_model_ro):
    ctx = check_context(model=catlin_model_ro)
    treads = tread_depth(ctx)
    assert treads and all(f.result in (Result.PASS, Result.NOT_APPLICABLE)
                          for f in treads), [f.message for f in treads]
    heads = stair_head_landing(ctx)
    passed = {f.message.split()[0] for f in heads if f.result is Result.PASS}
    assert passed == {"ST-B2M", "ST-M2S"}, [f.message for f in heads]
