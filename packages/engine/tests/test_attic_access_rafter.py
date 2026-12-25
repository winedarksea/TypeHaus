"""R807.1 under rafters: the attic is over a flat ceiling, never the vaulted room itself."""

from __future__ import annotations

from _helpers import check_context
from test_flat_truss_ceiling import _ranch

from typehaus.checks.code.mn_residential.attic import attic_access
from typehaus.findings import Result
from typehaus.model import FollowRoof, ft, inch, pt
from typehaus.model.attic_access import AtticAccess
from typehaus.resolve import resolve


def _graded(*more, **room):
    model, _ = resolve(_ranch(*more, frame="rafter", **room))
    [finding] = attic_access(check_context(model=model))
    return finding


def _hatch(y0_ft: float = 6.0, wide=22.5) -> AtticAccess:
    x0, y0 = ft(9), ft(y0_ft)
    x1, y1 = x0 + inch(30.5), y0 + inch(wide)
    return AtticAccess(uid="AA00000001", tag="AA", outline=(
        pt(x0, y0), pt(x1, y0), pt(x1, y1), pt(x0, y1)))


def test_a_vaulted_room_has_no_attic_over_it():
    finding = _graded(ceiling=FollowRoof(roof_ref="RF"))
    assert finding.result is Result.NOT_APPLICABLE and "open to the rafters" in finding.message


def test_a_ceiling_nobody_stated_is_not_a_vault():
    """No lining, so no ceiling record: that is not evidence of a room open to the rafters."""
    plan = _ranch(frame="rafter")
    walls, roof, *rest = plan.library.assemblies
    library = plan.library.model_copy(update={"assemblies": (
        walls, roof.model_copy(update={"default_lining": ()}), *rest)})
    model, _ = resolve(plan.model_copy(update={"library": library}))
    assert not model.ceilings
    [finding] = attic_access(check_context(model=model))
    assert finding.result is Result.UNKNOWN and "RM-BED" in finding.message


def test_a_flat_ceiling_under_rafters_needs_a_hatch():
    missing = _graded()
    assert missing.result is Result.FAIL and "no ceiling access" in missing.message
    reached = _graded(_hatch())
    assert reached.result is Result.PASS, reached.message
    small = _graded(_hatch(wide=20))
    assert small.result is Result.FAIL and "requires 22" in small.message
    low = _graded(_hatch(y0_ft=0.6))
    assert low.result is Result.FAIL and "headroom" in low.message


def test_a_low_peak_over_a_capped_slope_needs_none():
    finding = _graded(ceiling=FollowRoof(roof_ref="RF", flat_at=ft(10)))
    assert finding.result is Result.PASS and "under the 30 sf" in finding.message
