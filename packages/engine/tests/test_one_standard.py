"""A house declares each kind of ``*Standard`` once (``PlanModel.standard``)."""

from __future__ import annotations

import pytest

import typehaus.model as model
from typehaus.checks.unregistered_ids import UNREGISTERED_IDS
from typehaus.findings import Result, Severity
from typehaus.model.base import Element
from typehaus.resolve.standards import ADDITIVE_KINDS, duplicate_standard_findings

KINDS = sorted({cls.__name__: cls for cls in vars(model).values()
                if isinstance(cls, type) and issubclass(cls, Element)
                and cls.__name__.endswith("Standard")}.items())


def test_every_kind_is_covered() -> None:
    assert {"BoxStandard", "HeaderStandard", "TrimStandard", "RoofingStandard"} <= dict(
        KINDS).keys()


@pytest.mark.parametrize("cls", [cls for _name, cls in KINDS], ids=[name for name, _ in KINDS])
def test_a_second_standard_is_one_error_and_no_winner(catlin_plan, cls) -> None:
    """Two would need a precedence rule nobody could guess from the source."""
    storey = catlin_plan.storeys[0].tag
    one, two = (cls.model_construct(uid=f"TESTUID{n}", tag=f"STD-{n}") for n in "AB")
    plan = catlin_plan.model_copy(update={"elements": {storey: (one,)}})
    assert plan.standard(cls) is one and not duplicate_standard_findings(plan)

    plan = plan.with_elements(storey, [one, two])
    found = duplicate_standard_findings(plan)
    if cls.__name__ in ADDITIVE_KINDS:
        assert not found
        return
    assert plan.standard(cls) is None
    (finding,) = found
    assert (finding.severity, finding.result) == (Severity.ERROR, Result.FAIL)
    assert finding.element_tags == ("STD-A", "STD-B") and finding.check_id in UNREGISTERED_IDS
