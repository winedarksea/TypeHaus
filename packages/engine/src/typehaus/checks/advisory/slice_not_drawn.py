"""``advisory.slice_not_drawn`` — an authored PLAN or ELEVATION slice draws nothing yet.

Only SECTION and DETAIL slices are drawn (``emit/draw/section_cuts``); floor plans and
elevations are derived from the model whatever is authored.
"""

from __future__ import annotations

from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding, not_applicable, recommendation
from typehaus.model.enums import SliceKind

_CID = "advisory.slice_not_drawn"
_UNDRAWN = (SliceKind.PLAN, SliceKind.ELEVATION)


@check(Tier.ADVISORY, _CID)
def slice_not_drawn(ctx: CheckContext) -> list[Finding]:
    undrawn = [item for item in ctx.model.plan.elements_of_kind("Slice")
               if item.kind in _UNDRAWN]
    if not undrawn:
        return [not_applicable(_CID, "no authored slice is a plan or an elevation")]
    return [recommendation(
        _CID, f"ADVISORY — {item.tag} is a {item.kind.value} slice, which is not drawn yet",
        (item.tag,), fix="remove it, or author it as a section") for item in undrawn]
