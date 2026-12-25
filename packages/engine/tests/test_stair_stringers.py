"""``structural.stair_stringer`` / ``structural.stair_tread_span`` against catlin's flights.

Reproduces ``houses/catlin/notes/stair_stringer_basis.md`` §3–§5. The 10'-0" run and the
published row's refusals are ``test_winder_rules.py``'s.
"""

from __future__ import annotations

from dataclasses import replace

import pytest
from _helpers import check_context

from typehaus.checks.structural.stair_stringers import (
    _flights,
    _grade,
    _run_in,
    _throat_in,
    stair_stringer,
    stair_tread_span,
)
from typehaus.findings import Result


def _stair(model, tag):
    return next(stair for stair in model.stairs if stair.tag == tag)


@pytest.mark.catlin
def test_catlin_passes_both_rules(catlin_model):
    ctx = check_context(model=catlin_model)
    findings = stair_stringer(ctx) + stair_tread_span(ctx)
    assert findings and all(f.result is Result.PASS for f in findings), [
        f.message for f in findings if f.result is not Result.PASS]


@pytest.mark.parametrize(("tag", "runs_in", "throat_in"), [
    ("ST-B2M", (61.0, 61.625), 5.32), ("ST-M2S", (71.375, 70.0), 5.23)])
def test_hand_numbers(catlin_model, tag, runs_in, throat_in):
    """§3's table: every flight's free run, carrier to carrier, and its notch throat."""
    stair = _stair(catlin_model, tag)
    for name, members in _flights(stair).items():
        run_in = runs_in["upper" in name]
        assert max(_run_in(m) for m in members) == pytest.approx(run_in, abs=0.01)
        assert _throat_in(stair, members[0].profile) == pytest.approx(throat_in, abs=0.01)


@pytest.mark.parametrize("tag", ["ST-B2M", "ST-M2S"])
def test_interior_flights_carry_three_stringers(catlin_model, tag):
    for members in _flights(_stair(catlin_model, tag)).values():
        assert len(members) == 3


def test_a_flight_ledgered_throughout_does_not_span(catlin_model):
    stair = _stair(catlin_model, "ST-SG-PORCH")
    carried = replace(stair, members=tuple(
        replace(m, connection="concrete-wall-hanger:W-TEST") if m.category == "stringer"
        else m for m in stair.members))
    [(flight, members)] = _flights(carried).items()
    finding = _grade(carried, None, flight, members)
    assert finding.result is Result.PASS and "ledgered" in finding.message
