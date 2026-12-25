"""Tread depth and nosings measured off the built stair (notes/stair_nosing_basis.md)."""

from dataclasses import replace

import pytest
from _helpers import check_context

from typehaus.checks.code.mn_residential.stair_arrival import stair_head_landing
from typehaus.checks.code.mn_residential.stair_nosings import runs, tread_depth
from typehaus.findings import Result

_IN = 0.0254


def _stair(model, tag):
    return next(stair for stair in model.stairs if stair.tag == tag)


@pytest.mark.parametrize(("tag", "depth", "count", "projection", "noses"), [
    ("ST-B2M", 10.0, 12, 1.0, 14), ("ST-M2S", 10.0, 14, 1.0, 16),
    ("ST-G-SERVICE", 11.0, 4, 0.0, 4),
    ("ST-SG-PORCH", 11.0, 4, 0.0, 4)])
def test_hand_numbers(catlin_model_ro, tag, depth, count, projection, noses):
    """§3: every straight tread one going deep, the last to its landing or floor nosing."""
    measured = runs(_stair(catlin_model_ro, tag))
    depths = [d for run, _ in measured for d in run]
    projections = [p for _, run in measured for p in run]
    assert len(depths) == count and len(projections) == noses
    assert all(d / _IN == pytest.approx(depth, abs=1e-3) for d in depths)
    assert all(p / _IN == pytest.approx(projection, abs=1e-3) for p in projections)


@pytest.mark.catlin
def test_catlin_passes(catlin_model_ro):
    findings = tread_depth(check_context(model=catlin_model_ro))
    assert findings and all(f.result in (Result.PASS, Result.NOT_APPLICABLE)
                            for f in findings), [f.message for f in findings]


def _with_stair(model, stair):
    return replace(model, stairs=[stair if s.tag == stair.tag else s for s in model.stairs])


def test_a_landing_edge_without_its_nosing_fails(catlin_model_ro):
    """Drop the landing lip and the last lower tread runs to the riser face: 11" vs 10"."""
    stair = _stair(catlin_model_ro, "ST-M2S")
    bare = replace(stair, finish_parts=tuple(
        p for p in stair.finish_parts if p.key != "landing-lower:nosing"))
    [finding] = [f for f in tread_depth(check_context(
        model=_with_stair(catlin_model_ro, bare))) if "ST-M2S" in f.element_tags]
    assert finding.result is Result.FAIL and "R311.7.5.2.1" in finding.message


@pytest.mark.catlin
def test_catlin_stairheads_have_36_inches(catlin_model_ro):
    findings = stair_head_landing(check_context(model=catlin_model_ro))
    passed = {f.message.split()[0] for f in findings if f.result is Result.PASS}
    assert passed == {"ST-B2M", "ST-M2S"}, [f.message for f in findings]
