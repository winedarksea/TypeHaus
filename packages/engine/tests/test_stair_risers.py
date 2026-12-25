"""Closed risers and ``code.R311_7_5_1_open_risers`` (``_stair_house``).

First asks whether the rule catches what it exists for: every flight as it was, open.
"""

from __future__ import annotations

from dataclasses import replace

import pytest
from _helpers import check_context
from _stair_house import stair_house, stair_of

from typehaus.checks.code.residential.open_risers import CHECK_ID, open_risers, steps
from typehaus.findings import Result
from typehaus.takeoff.hardwood import hardwood_takeoff

_IN = 0.0254


def _opened(stair):
    return replace(stair, members=tuple(m for m in stair.members if m.category != "riser"))


@pytest.mark.parametrize(("tag", "count", "opening_in", "top_in", "over_30"), [
    ("ST-SPLIT", 16, 6.09, 120.0, 12),  # 121.5" / 16 less the 1" tread
    ("ST-LEVEL", 16, 6.5, 119.0, 12),  # 120" / 16 less the 1" tread
    ("ST-EXT", 5, 5.4, 31.0, 1)])  # 32" / 5 less the 1" tread
def test_hand_numbers_open(tag, count, opening_in, top_in, over_30):
    """Each flight's openings with no riser boards."""
    flight = steps(_opened(stair_of(stair_house(), tag)))
    assert len(flight) == count
    assert not any(closed for *_, closed in flight)
    assert max(top - lo for lo, top, _, _ in flight) / _IN == pytest.approx(opening_in,
                                                                            abs=0.01)
    assert max(above for *_, above, _ in flight) / _IN == pytest.approx(top_in, abs=0.1)
    assert sum(above > 30 * _IN for *_, above, _ in flight) == over_30


@pytest.mark.parametrize("tag", ["ST-SPLIT", "ST-LEVEL", "ST-EXT"])
def test_a_closed_flight_passes_and_an_open_one_fails(tag):
    house = stair_house()
    opened = replace(house, stairs=[
        _opened(s) if s.tag == tag else s for s in house.stairs])
    for model, result in ((house, Result.PASS), (opened, Result.FAIL)):
        [finding] = [f for f in open_risers(check_context(model=model))
                     if f.message.startswith(f"{tag}:")]
        assert finding.check_id == CHECK_ID and finding.result is result


@pytest.mark.parametrize(("tag", "material", "height"), [
    ("ST-SPLIT", "plywood-subfloor", 6.094), ("ST-LEVEL", "riser-oak", 6.5),
    ("ST-EXT", "kdat", 5.4)])
def test_riser_boards(tag, material, height):
    """Every step carries a 3/4" board of the flight's riser stock."""
    stair = stair_of(stair_house(), tag)
    risers = [m for m in stair.members if m.category == "riser"]
    # A riser cut round a post (resolve/stairs/post_cuts.py) is still one step.
    assert len({m.child_key.split("-seg")[0] for m in risers}) == len(steps(stair))
    assert {m.material for m in risers} == {material}
    assert {round((m.z1_m - m.z0_m) / _IN, 3) for m in risers} == {height}
    assert {m.profile.split("x")[0] for m in risers} == {"0.750"}


def test_oak_risers_are_milled():
    rows = [r for r in hardwood_takeoff(stair_house()) if r["use"] == "stair riser"]
    assert sum(r["pieces"] for r in rows) == 16
    assert {r["nominal_stock"] for r in rows} == {"4/4"}
    assert {r["layup"] for r in rows} == {"one board"}


@pytest.mark.catlin
def test_catlin_closes_every_riser(catlin_model_ro):
    findings = open_risers(check_context(model=catlin_model_ro))
    # The spiral's treads close under R311.7.10.1's own check; nothing else may be N/A.
    left = [f for f in findings if f.result is not Result.PASS]
    assert len(left) < len(findings)
    assert [(f.element_tags, f.result) for f in left] == [(("ST-S2A",), Result.NOT_APPLICABLE)]
