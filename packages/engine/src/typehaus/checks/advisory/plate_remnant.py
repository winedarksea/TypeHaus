"""``advisory.plate_remnant`` — what a riser leaves of the top plate either side of it.

IRC R602.6.1 governs exterior and bearing walls only, so a 3 1/4" stack through a partition's
3 1/2" plate passes ``mep.run_through_plate`` with 1/8" lips. That is no plate: nothing holds
the studs, and there is no edge to nail board to. This is house practice, not code: at least
3/4" of plate on one side, or a ``PlateTie`` across the cut. 3/4" is what a 4" riser centred
in a 2x6 leaves, the largest run a wall is normally framed for. Bottom plates are nailed to
the deck through their length and are not read.
"""

from __future__ import annotations

import math

from typehaus.checks.mep.routing_bores import _crossings, plate_ties, standing_beside
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding, not_applicable, passed, recommendation
from typehaus.quantities import M_PER_IN as _IN

_CID = "advisory.plate_remnant"
MIN_REMNANT_IN = 0.75


def remnants(plate, cut) -> tuple[float, float] | None:
    """Inches of ``plate`` left each side of ``cut``; None where the plate is interrupted."""
    from typehaus.resolve.framing.profiles import cross_section

    section = cross_section(plate.profile)
    width = max(section.depth_m, section.width_m) / _IN
    run = math.dist(plate.p0, plate.p1)
    if cut.spans_width or cut.diameter_in >= width - 1e-9 or run <= 0.0:
        return None  # a framed opening: mep.run_through_plate
    (x0, y0), (x1, y1) = plate.p0[:2], plate.p1[:2]
    off = ((cut.station[0] - x0) * (y1 - y0) - (cut.station[1] - y0) * (x1 - x0)) / run / _IN
    half = (width - cut.diameter_in) / 2
    return half - off, half + off


@check(Tier.ADVISORY, _CID)
def plate_remnant(ctx: CheckContext) -> list[Finding]:
    """Each riser through an untied top plate leaves 3/4" of it on at least one side."""
    ties, beside = plate_ties(ctx), standing_beside(ctx)
    out: list[Finding] = []
    kept: list[tuple[float, str]] = []
    for tag, wall, cuts in _crossings(ctx):
        covered = ties.get(wall.tag, frozenset())
        if (tag, wall.tag) in beside or "*" in covered or tag in covered:
            continue
        members = {m.child_key: m for m in wall.members}
        left = [r for cut in cuts if cut.category == "plate" and "top" in cut.member_key
                and (r := remnants(members[cut.member_key], cut)) is not None]
        if not left:
            continue
        best = min(max(r) for r in left)
        if best < MIN_REMNANT_IN - 1e-3:
            out.append(recommendation(
                _CID, f"ADVISORY — {tag} leaves {best:.2f}\" of {wall.tag}'s top plate at most, "
                      f"under {MIN_REMNANT_IN:.2f}\" on both sides (house practice, not code)",
                (tag, wall.tag),
                fix="frame the wall in 2x6, split the run, or author a PlateTie over the cut"))
        else:
            kept.append((best, f"{tag} in {wall.tag}"))
    if kept:
        worst = min(kept)
        out.append(passed(_CID, f"{len(kept)} riser(s) leave {MIN_REMNANT_IN:.2f}\" or more of "
                                f"an untied top plate (least {worst[0]:.2f}\", {worst[1]})"))
    return out or [not_applicable(_CID, "no riser cuts an untied top plate")]
