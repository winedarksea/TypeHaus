"""``structural.anchor_hole_clear_of_bars``: a screw anchor's hole against the drawn bars."""

from __future__ import annotations

import pytest
from _helpers import check_context
from _ledger_fixture import plan

from typehaus.checks.structural.anchor_hole_bars import anchor_hole_clear_of_bars
from typehaus.findings import Result
from typehaus.model.rebar import BarSpec, ReinforcementSpec
from typehaus.quantities import inch


def _graded(rows: int | None, fastener: str = "THD50600H6SS"):
    """The ledger court with ``rows`` of #4 on both faces of W-W: anchors 5 5/8" below 0'-0",
    rows evenly from 6" below the wall's top (42") to 6" above its foot (-96")."""
    built = plan(fastener=fastener)
    if rows is not None:
        spec = ReinforcementSpec(cover=inch(3.0), source="test", bars=(
            BarSpec(role="horizontal", bar=4, count=rows, layers=2),))
        built = built.model_copy(update={"elements": {k: tuple(
            e.model_copy(update={"reinforcement": spec}) if e.tag == "W-W" else e for e in v)
            for k, v in built.elements.items()}})
    return anchor_hole_clear_of_bars(check_context(built, profile=None))


def test_a_row_at_the_anchors_height_is_advice_on_each_one() -> None:
    found = _graded(4)   # rows at -90, -48, -6 and +36
    assert len(found) == 7 and all(f.result is Result.ADVISORY for f in found)
    assert found[0].element_tags == ("CN-BM-LW-0", "W-W")


def test_rows_clear_of_the_holes_pass_with_the_nearest_distance() -> None:
    (finding,) = _graded(5)   # nearest row +4.5: 10.125 less half a bar and half a hole
    assert finding.result is Result.PASS and 'by 9.6"' in finding.message


def test_no_bar_and_no_screw_anchor_are_not_this_rules_case() -> None:
    assert [f.result for f in _graded(None)] == [Result.NOT_APPLICABLE]
    assert [f.result for f in _graded(4, "1/2 adhesive anchor")] == [Result.NOT_APPLICABLE]


@pytest.mark.catlin
def test_every_court_ledger_anchor_misses_the_steel(catlin_ctx) -> None:
    """The walls' top bar sits 6" down so both anchor rows clear it by 1.6" or more; the
    nearest bar to a stair anchor is a vertical on E1's other face."""
    found = {f.element_tags[0]: f for f in anchor_hole_clear_of_bars(catlin_ctx)}
    assert {tag: f.result for tag, f in found.items()} == {
        "W-SG-W1": Result.PASS, "W-SG-E1": Result.PASS}
    assert 'by 1.6"' in found["W-SG-W1"].message
    assert "CN-SG-STLDG-3" in found["W-SG-E1"].message
