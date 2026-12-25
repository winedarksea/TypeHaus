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
from typehaus.source import load_plan

#: The checks still silent, by house. One that starts to answer comes off this list.
_SPA = {"code.NEC_680_spa"}  # its permit line prints only where a spa is found
_POCKET = {"mep.pocket_occupancy"}  # cites no section, as every CODE finding must
#: UNKNOWN is the honest answer: nothing states what the posts of a heat-pump stand carry.
_RACKING = {"structural.lateral_racking"}
SILENT = {"empty": _SPA | _POCKET, "starter": _SPA | _POCKET | _RACKING}


@pytest.mark.parametrize("house", [
    "empty", pytest.param("starter", marks=pytest.mark.starter)])
def test_every_code_and_structural_check_answers(house: str) -> None:
    report = run(load_plan(HOUSES / house).plan, HOUSES / house)
    graded = {cid for tier in (Tier.CODE, Tier.STRUCTURAL) for cid, _fn in registered(tier)}
    said = {f.check_id for f in (*report.findings, *report.suppressed)}
    assert graded <= set(report.ran)
    assert graded - said == SILENT[house]
