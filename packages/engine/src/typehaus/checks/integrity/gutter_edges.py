"""An authored gutter edge that is no level eave takes no gutter, so it has to be said."""

from __future__ import annotations

from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding, failed
from typehaus.model.spatial import Roof

_CID = "integrity.gutter_edges"


@check(Tier.INTEGRITY, _CID)
def gutter_edges(ctx: CheckContext) -> list[Finding]:
    """``EaveGutter.edges`` against the two sides the roof's ridge direction makes eaves."""
    findings: list[Finding] = []
    for roof in ctx.plan.instances_of(Roof):
        gutter = roof.eave_trim.gutter if roof.eave_trim is not None else None
        if gutter is None:
            continue
        eaves = ("south", "north") if roof.ridge_direction == "x" else ("west", "east")
        rakes = [edge for edge in gutter.edges if edge not in eaves]
        if rakes:
            findings.append(failed(
                _CID, f"roof {roof.tag} hangs a gutter on its {' and '.join(rakes)} edge, but its "
                f"ridge runs {roof.ridge_direction}, so that is a rake and takes no gutter",
                (roof.tag,), fix=f"its level eaves are {' and '.join(eaves)}"))
    return findings
