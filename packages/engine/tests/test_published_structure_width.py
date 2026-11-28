"""``PublishedSpan.structure_width_ft`` is an increase-only drift guard."""

from __future__ import annotations

import pytest

from typehaus.checks.structural.published import graded_against_published
from typehaus.findings import Result
from typehaus.model.refs import PublishedSpan
from typehaus.quantities import ft

_ROW = PublishedSpan(source="synthetic", table="row", member="2-ply LVL", span=ft(6, 8),
                     condition="none", structure_width_ft=32.0)


def _grade(width_ft):
    return graded_against_published("t.c", "opening X", ("X",), 5.0, _ROW, "2-ply LVL",
                                    structure_width_ft=width_ft)


@pytest.mark.parametrize(("width_ft", "result"), [
    (36.0, Result.UNKNOWN),  # wider than the row: drift
    (32.0, Result.PASS),
    (24.0, Result.PASS),  # narrower is fine
    (None, Result.UNKNOWN),  # an unanswerable guard is a mismatch
])
def test_structure_width_only_drifts_upward(width_ft, result):
    assert _grade(width_ft).result == result
