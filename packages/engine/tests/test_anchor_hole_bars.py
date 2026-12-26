"""``structural.anchor_hole_clear_of_bars``: a screw anchor's hole against the drawn bars."""

from __future__ import annotations

import pytest
from _helpers import check_context
from _ledger_fixture import plan

from typehaus.checks.structural.anchor_hole_bars import anchor_hole_clear_of_bars
from typehaus.findings import Result
from typehaus.model import pt
from typehaus.model.rebar import BarSpec, ReinforcementSpec
from typehaus.quantities import ft, inch


def _graded(rows: int | None, fastener: str = "THD50600H6SS", *, first: dict | None = None,
            **changes):
    """The ledger court with ``rows`` of #4 on both faces of W-W: anchors 5 5/8" below 0'-0",
    rows evenly from 6" below the wall's top (42") to 6" above its foot (-96"). ``changes``
    are made to W-W's seven anchors, ``first`` to CN-BM-LW-0 alone."""
    built = plan(fastener=fastener)
    if rows is not None:
        spec = ReinforcementSpec(cover=inch(3.0), source="test", bars=(
            BarSpec(role="horizontal", bar=4, count=rows, layers=2),))
        built = built.model_copy(update={"elements": {k: tuple(
            e.model_copy(update={"reinforcement": spec}) if e.tag == "W-W" else e for e in v)
            for k, v in built.elements.items()}})
    built = built.model_copy(update={"elements": {k: tuple(
        e.model_copy(update={**changes, **((first or {}) if e.tag == "CN-BM-LW-0" else {})})
        if e.tag.startswith("CN-BM-LW-") else e for e in v)
        for k, v in built.elements.items()}})
    return anchor_hole_clear_of_bars(check_context(built, profile=None))


def test_a_row_at_the_anchors_height_is_advice_on_each_one() -> None:
    found = _graded(4)   # rows at -90, -48, -6 and +36
    assert len(found) == 7 and all(f.result is Result.ADVISORY for f in found)
    assert found[0].element_tags == ("CN-BM-LW-0", "W-W")


def test_rows_clear_of_the_holes_pass_with_the_nearest_distance() -> None:
    (finding,) = _graded(5)   # nearest row +4.5: 10.125 less half a bar and half a hole
    assert finding.result is Result.PASS and 'by 9.6"' in finding.message


def test_no_bar_and_a_cast_in_bolt_are_not_this_rules_case() -> None:
    assert [f.result for f in _graded(None)] == [Result.NOT_APPLICABLE]
    assert [f.result for f in _graded(4, "SSTB16")] == [Result.NOT_APPLICABLE]


@pytest.mark.parametrize("change, says", [
    ({"position": pt(ft(0), inch(6))}, "inside the wall's thickness"),       # a sill anchor
    ({"position": pt(inch(9.5), inch(6))}, "too far off the wall"),          # a 7" ledger
    ({"position": pt(inch(6.75), inch(-30))}, "past the edge"),
    ({"elevation": inch(60)}, "past the edge"),                              # over the top
    ({"elevation": None}, "states no elevation"),
    ({"size": "1/2 adhesive anchor"}, "no hole size is listed for '1/2 adhesive anchor'"),
    ({"connects": ()}, "names no wall"),
])
def test_a_hole_that_cannot_be_measured_is_unknown(change, says) -> None:
    first, wall = _graded(5, first=change)
    assert first.result is Result.UNKNOWN and first.element_tags[0] == "CN-BM-LW-0"
    assert says in first.message
    assert wall.result is Result.PASS
    assert ("6 of 7 screw" in wall.message) is (change != {"connects": ()})


def test_a_ledgers_wall_stands_in_for_one_not_named() -> None:
    assert len(_graded(4, connects=("BM-LW",))) == 7


def test_a_wall_with_a_hit_does_not_read_as_clear() -> None:
    """Six anchors lowered to clear the -6" row; the first still meets it."""
    hit, wall = _graded(4, first={"elevation": inch(-5.625)}, elevation=inch(-12))
    assert hit.result is Result.ADVISORY and hit.element_tags == ("CN-BM-LW-0", "W-W")
    assert "6 of 7 screw anchor holes miss" in wall.message
    assert wall.message.endswith("1 do not or are not read")


@pytest.mark.catlin
def test_every_court_ledger_anchor_misses_the_steel(catlin_ctx) -> None:
    """The walls' top bar sits 6" down so both anchor rows clear it by 1.6" or more; the
    nearest bar to a stair anchor is a vertical on E1's other face."""
    found = {f.element_tags[0]: f for f in anchor_hole_clear_of_bars(catlin_ctx)}
    assert {tag: f.result for tag, f in found.items()} == {
        "W-SG-W1": Result.PASS, "W-SG-E1": Result.PASS}
    assert 'by 1.6"' in found["W-SG-W1"].message
    assert "CN-SG-STLDG-3" in found["W-SG-E1"].message
