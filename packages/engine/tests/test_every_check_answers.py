"""Every CODE and STRUCTURAL check says something about every house.

A rule that returns nothing reads as a rule nobody ran. It answers PASS when it looked and
found nothing wrong, N/A when the drawing shows its subject is absent, and UNKNOWN when there
is nothing drawn to read. INTEGRITY and ADVISORY checks may be silent.
"""

from __future__ import annotations

import pytest
from _helpers import HOUSES

from typehaus.checks.registry import Tier, registered
from typehaus.checks.run import run
from typehaus.findings import Result
from typehaus.source import load_plan

#: The checks still silent, by house. One that starts to answer comes off this list.
_SPA = {"code.NEC_680_spa"}  # its permit line prints only where a spa is found
#: UNKNOWN is the honest answer: nothing states what the posts of a heat-pump stand carry.
_RACKING = {"structural.lateral_racking"}
#: Rules about a wall, floor or roof: an empty plan does not show that none has the case.
NEEDS_A_DRAWING = {f"structural.{name}" for name in (
    "floor_opening_header", "corner_style_matches_preference", "member_interference",
    "ridge_beam_depth", "ridge_bearing", "stacked_line_ladder", "door_framing_module",
    "window_framing_module", "truss_wall_opening_support", "cantilever_point_load",
    "mixed_deck_bearing_seat", "deck_joist_span", "deck_joist_cantilever",
    "deck_beam_cantilever", "deck_beam_span", "deck_post_size", "deck_post_bearing",
    "deck_footing_size", "deck_guard", "deck_ledger", "header_span", "wall_role_load",
    "flat_2x4_nonbearing_header")}
SILENT = {"empty": _SPA, "starter": _SPA | _RACKING, "catlin": set()}


@pytest.mark.parametrize("house", [
    "empty", pytest.param("starter", marks=pytest.mark.starter),
    pytest.param("catlin", marks=pytest.mark.catlin)])
def test_every_code_and_structural_check_answers(house: str) -> None:
    report = run(load_plan(HOUSES / house).plan, HOUSES / house)
    graded = {cid for tier in (Tier.CODE, Tier.STRUCTURAL) for cid, _fn in registered(tier)}
    said = {f.check_id for f in (*report.findings, *report.suppressed)}
    assert graded <= set(report.ran)
    assert graded - said == SILENT[house]
    if house == "empty":
        read = {f.check_id for f in report.findings if f.result is not Result.UNKNOWN}
        assert not NEEDS_A_DRAWING & read
