"""A planted bed over a drop: the model does not say whether it is walked on."""

from __future__ import annotations

from typehaus.checks._authoring import not_applicable, passed, recommendation
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding
from typehaus.quantities import M_PER_IN
from typehaus.resolve.bed_drops import bed_drops, bed_outlines

_CID = "advisory.bed_edge_drop"


@check(Tier.ADVISORY, _CID)
def bed_edge_drop(ctx: CheckContext) -> list[Finding]:
    if not bed_outlines(ctx.model):
        return [not_applicable(_CID, "no planting bed is drawn", code="R312.1")]
    worst: dict[str, float] = {}
    for drop in bed_drops(ctx.model):
        worst[drop.tag] = max(drop.drop_m, worst.get(drop.tag, 0.0))
    if not worst:
        return [passed(_CID, "no planting bed stands at an unguarded drop", code="R312.1")]
    return [recommendation(
        _CID, f"{tag}: {drop / M_PER_IN:.0f}\" over an outdoor floor with no guard at its edge; "
        "confirm it is planted ground nobody walks on, or add a guard", (tag,), code="R312.1")
        for tag, drop in sorted(worst.items())]
