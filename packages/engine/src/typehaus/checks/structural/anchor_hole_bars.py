"""A screw anchor's drilled hole against the bars of the wall it names.

Graded on where the steel is drawn, so a miss is not a promise: bars move in a pour, and the
crew still scans. A hit is worth knowing before the pour, when moving the bar is free.
Cast-in anchors are set around the bars and are not read.
"""

from __future__ import annotations

from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding, not_applicable, passed, recommendation, unknown
from typehaus.hardware.connector_dimensions import SCREW_ANCHORS, LedgerAnchorDimensions
from typehaus.model.structure import Connector
from typehaus.quantities import M_PER_IN
from typehaus.resolve.rebar.junctions import _seg_dist
from typehaus.resolve.rebar.walls import structure_layer, wall_frame

_ID = "structural.anchor_hole_clear_of_bars"


def _hole(wall, size: LedgerAnchorDimensions, at, z: float):
    """The hole's axis, square into the concrete from the face the anchor stands off. The
    anchor is authored at its ledger's centre, so the ledger is twice that stand-off."""
    frame, _ = wall_frame(wall, structure_layer(wall))
    s, t = (sum((at[i] - frame.origin[i]) * d[i] for i in (0, 1)) for d in (frame.u, frame.n))
    face, into = (frame.t1, -1.0) if t > (frame.t0 + frame.t1) / 2.0 else (frame.t0, 1.0)
    depth = (size.length_in + size.hole_overdrill_in) * M_PER_IN - 2.0 * abs(t - face)
    return frame.world(s, face, z), frame.world(s, face + into * depth, z)


@check(Tier.STRUCTURAL, _ID)
def anchor_hole_clear_of_bars(ctx: CheckContext) -> list[Finding]:
    """Each screw anchor's hole, against every bar drawn in or into the wall it names."""
    model = ctx.model
    reinforced = {s.host_tag for s in model.rebar}
    sites = [(el, wall) for el in ctx.plan.all_elements()
             if isinstance(el, Connector) and (el.size or "").upper() in SCREW_ANCHORS
             for wall in (model.wall(tag) for tag in el.connects)
             if wall is not None and wall.tag in reinforced]
    if not sites:
        return [not_applicable(_ID, "no screw anchor is drilled into a reinforced wall")]
    heights = {s.tag: (s.z0_m + s.z1_m) / 2.0 for s in model.solids}
    bars = [(b, (*b.path, b.path[0]) if b.closed else b.path)
            for s in model.rebar for b in s.bars]
    out: list[Finding] = []
    clear: dict[str, list[tuple[float, str]]] = {}
    for el, wall in sites:
        if el.position is None or el.tag not in heights:
            out.append(unknown(_ID, f"{el.tag} is not placed, so its hole is not read",
                               (el.tag, wall.tag), fix="author its position and elevation"))
            continue
        size = SCREW_ANCHORS[el.size.upper()]
        hole = _hole(wall, size, el.position.xy_m, heights[el.tag])
        gap, bar = min(((_seg_dist(*hole, a, b) - bar.diameter_m / 2.0) / M_PER_IN
                        - size.diameter_in / 2.0, bar.key)
                       for bar, path in bars for a, b in zip(path, path[1:], strict=False))
        if gap >= 0.0:
            clear.setdefault(wall.tag, []).append((gap, el.tag))
            continue
        out.append(recommendation(
            _ID, f"{el.tag}'s hole in {wall.tag} runs into bar {bar} where it is drawn",
            (el.tag, wall.tag), fix="move the bar or the anchor before the pour"))
    out += [passed(_ID, f"{tag}: {len(gaps)} screw anchor holes miss every drawn bar, the "
                        f"nearest ({min(gaps)[1]}) by {min(gaps)[0]:.1f}\"", (tag,))
            for tag, gaps in sorted(clear.items())]
    return out
