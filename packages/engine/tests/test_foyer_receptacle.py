"""210.52(I): a foyer over 60 sq ft has a receptacle on each wall space of 3 ft or more."""

from __future__ import annotations

from _box_plan import box_plan, resolved
from _nec_box import room

from typehaus.checks import run_from_model
from typehaus.checks.registry import Tier
from typehaus.model import Occupancy, ft

_CID = "electrical.foyer_receptacle"


def _graded(width_ft: float, depth_ft: float):
    model = resolved(box_plan(room("RM-F", 3, 3, Occupancy.FOYER),
                              width=ft(width_ft), depth=ft(depth_ft)))
    report = run_from_model(model, [], tier=Tier.CODE, only=_CID)
    return next(f for f in report.findings if f.check_id == _CID)


def test_small_foyer_is_out_of_scope_and_bare_wall_space_fails():
    assert _graded(8, 7).result.value == "not_applicable"
    large = _graded(20, 14)
    assert large.result.value == "fail" and "wall space with no receptacle" in large.message
