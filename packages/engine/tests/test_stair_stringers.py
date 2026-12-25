"""``structural.stair_stringer`` / ``structural.stair_tread_span`` (``_stair_house``).

The 10'-0" run and the published row's refusals are ``test_winder_rules.py``'s.
"""

from __future__ import annotations

from dataclasses import replace

import pytest
from _helpers import check_context
from _stair_house import stair_house, stair_of

from typehaus.checks.structural.stair_stringers import (
    _flights,
    _grade,
    _run_in,
    _throat_in,
    stair_stringer,
    stair_tread_span,
)
from typehaus.findings import Result


def test_the_house_passes_both_rules():
    ctx = check_context(model=stair_house())
    findings = stair_stringer(ctx) + stair_tread_span(ctx)
    assert findings and all(f.result is Result.PASS for f in findings), [
        f.message for f in findings if f.result is not Result.PASS]


@pytest.mark.parametrize(("tag", "runs_in", "throat_in"), [
    ("ST-SPLIT", (71.25, 61.25), 5.20), ("ST-LEVEL", (70.75, 70.75), 5.25),
    ("ST-EXT", (44.0,), 5.72)])
def test_hand_numbers(tag, runs_in, throat_in):
    """Free run carrier to carrier, and the 2x12's throat: 11.25 - R*G/hypot(R, G)."""
    stair = stair_of(stair_house(), tag)
    for name, members in _flights(stair).items():
        run_in = runs_in["upper" in name]
        assert max(_run_in(m) for m in members) == pytest.approx(run_in, abs=0.01)
        assert _throat_in(stair, members[0].profile) == pytest.approx(throat_in, abs=0.01)


@pytest.mark.parametrize("tag", ["ST-SPLIT", "ST-LEVEL"])
def test_interior_flights_carry_three_stringers(tag):
    for members in _flights(stair_of(stair_house(), tag)).values():
        assert len(members) == 3


def test_a_flight_ledgered_throughout_does_not_span():
    stair = stair_of(stair_house(), "ST-EXT")
    carried = replace(stair, members=tuple(
        replace(m, connection="concrete-wall-hanger:W-TEST") if m.category == "stringer"
        else m for m in stair.members))
    [(flight, members)] = _flights(carried).items()
    finding = _grade(carried, None, flight, members)
    assert finding.result is Result.PASS and "ledgered" in finding.message


@pytest.mark.catlin
def test_catlin_passes_both_rules(catlin_model_ro):
    ctx = check_context(model=catlin_model_ro)
    findings = stair_stringer(ctx) + stair_tread_span(ctx)
    assert findings and all(f.result is Result.PASS for f in findings), [
        f.message for f in findings if f.result is not Result.PASS]
