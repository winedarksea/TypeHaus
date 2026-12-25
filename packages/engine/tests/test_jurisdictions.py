"""A profile is data, and the engine refuses what it cannot answer for."""

from __future__ import annotations

from dataclasses import replace

import pytest

from typehaus.checks.code.mn_residential.profile import MN_2020
from typehaus.checks.jurisdiction import UnsupportedEdition
from typehaus.checks.permit import evaluate_permit_checklist
from typehaus.checks.registry import CheckReport


def test_a_checklist_with_nothing_that_must_pass_keeps_the_permit_gate_shut() -> None:
    staged = tuple(replace(spec, blocking=False) for spec in MN_2020.permit_items)
    for items in ((), staged):
        checklist = evaluate_permit_checklist(
            CheckReport(findings=[]), replace(MN_2020, permit_items=items))
        assert not checklist.ok and not checklist.sealed
        assert "lists no permit requirement" in next(
            item.detail for item in checklist.items if item.label == "Permit checklist")


@pytest.mark.parametrize("field, value", [
    ("nec_edition", "2023 NEC"), ("irc_year", 2021), ("asce7_edition", "7-22")])
def test_a_profile_naming_an_edition_no_rule_is_read_from_is_refused(field, value) -> None:
    with pytest.raises(UnsupportedEdition, match=f"{field}.*{value}"):
        replace(MN_2020, **{field: value}).refuse_other_editions()
    assert MN_2020.refuse_other_editions() is MN_2020
