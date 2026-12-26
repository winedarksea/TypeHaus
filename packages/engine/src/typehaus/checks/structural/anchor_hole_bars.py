"""A screw anchor's drilled hole against the bars of the wall it names.

Graded on where the steel is drawn, so a miss is not a promise: bars move in a pour, and the
crew still scans. A hit is worth knowing before the pour, when moving the bar is free.
Cast-in anchors are set around the bars and are not read. An anchor whose hole cannot be
measured is UNKNOWN: only a hole square into a wall's face, from a listed screw, is read.
"""

from __future__ import annotations

from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding, not_applicable, passed, recommendation, unknown
from typehaus.hardware.catalog import hardware_by_model
from typehaus.hardware.connector_dimensions import SCREW_ANCHORS, LedgerAnchorDimensions
from typehaus.hardware.roles import (
    ROLE_EMBEDDED_STRAP_HOLDOWN,
    ROLE_HOLDOWN_ANCHOR_BOLT,
    ROLE_MUDSILL_ANCHOR,
    ROLE_POST_BASE_ANCHOR,
    ROLE_SILL_ANCHOR_BOLT,
)
from typehaus.model.enums import ConnectorKind
from typehaus.model.structure import Beam, Connector
from typehaus.quantities import M_PER_IN
from typehaus.resolve.rebar.junctions import _box, _seg_dist
from typehaus.resolve.rebar.walls import structure_layer, wall_frame

_ID = "structural.anchor_hole_clear_of_bars"
_CAST_IN = frozenset({ROLE_MUDSILL_ANCHOR, ROLE_SILL_ANCHOR_BOLT, ROLE_POST_BASE_ANCHOR,
                      ROLE_EMBEDDED_STRAP_HOLDOWN, ROLE_HOLDOWN_ANCHOR_BOLT})
#: A bar farther than this from a hole is not measured.
_NEAR_IN = 12.0


def _drilled(ctx: CheckContext, el) -> bool:
    if not isinstance(el, Connector):
        return False
    if el.size.upper() in SCREW_ANCHORS:
        return True
    item = hardware_by_model(el.size, ctx.plan) if el.size else None
    return el.kind is ConnectorKind.ANCHOR_BOLT and getattr(item, "role", None) not in _CAST_IN


def _walls(ctx: CheckContext, el: Connector) -> list:
    """The walls it names, or the one its ledger is authored on."""
    named = [ctx.model.wall(tag) for tag in el.connects]
    if not any(named):
        beams = [ctx.plan.by_tag(tag) for tag in el.connects]
        named = [ctx.model.wall(b.ledger_on) for b in beams
                 if isinstance(b, Beam) and b.ledger_on]
    return [wall for wall in named if wall is not None]


def _hole(wall, size: LedgerAnchorDimensions, at, z: float):
    """``(the hole's axis, None)``, square into the concrete from the face the anchor stands
    off, or ``(None, why it cannot be measured)``. The anchor is authored at its ledger's
    centre, so the ledger is twice that stand-off."""
    frame, _ = wall_frame(wall, structure_layer(wall))
    s, t = (sum((at[i] - frame.origin[i]) * d[i] for i in (0, 1)) for d in (frame.u, frame.n))
    if frame.t0 + 1e-6 < t < frame.t1 - 1e-6:
        return None, "it stands inside the wall's thickness, not at a face"
    if not (frame.s0 <= s <= frame.s1 and frame.z0 <= z <= frame.z1):
        return None, "it stands past the edge of the wall's face"
    face, into = (frame.t1, -1.0) if t > (frame.t0 + frame.t1) / 2.0 else (frame.t0, 1.0)
    embedment = size.length_in * M_PER_IN - 2.0 * abs(t - face)
    if embedment <= 0.0:
        return None, "it stands too far off the wall for its screw to reach the concrete"
    tip = face + into * (embedment + size.hole_overdrill_in * M_PER_IN)
    return (frame.world(s, face, z), frame.world(s, tip, z)), None


def _nearest(hole, diameter_in: float, bars) -> tuple[float, str]:
    """Hole edge to bar edge, inches (negative: a hit), and the bar; ``_NEAR_IN`` for none."""
    lo_hi = _box(hole, _NEAR_IN * M_PER_IN)
    return min((((_seg_dist(*hole, a, b) - bar.diameter_m / 2.0) / M_PER_IN - diameter_in / 2.0,
                 bar.key)
                for bar, path, box in bars
                if all(lo_hi[i] <= box[i + 3] and box[i] <= lo_hi[i + 3] for i in range(3))
                for a, b in zip(path, path[1:], strict=False)), default=(_NEAR_IN, ""))


@check(Tier.STRUCTURAL, _ID)
def anchor_hole_clear_of_bars(ctx: CheckContext) -> list[Finding]:
    """Each drilled anchor's hole, against every bar drawn in or into the wall it names."""
    reinforced = {s.host_tag for s in ctx.model.rebar}
    bars = [(b, path, _box(path, 0.0)) for s in ctx.model.rebar for b in s.bars
            for path in [(*b.path, b.path[0]) if b.closed else b.path]]
    out: list[Finding] = []
    holes: dict[str, list[tuple[float, str]]] = {}
    for el in filter(lambda e: _drilled(ctx, e), ctx.plan.all_elements()):
        walls, size = _walls(ctx, el), SCREW_ANCHORS.get(el.size.upper())
        if not walls:
            out.append(unknown(_ID, f"{el.tag} names no wall, so the bars its hole could meet "
                                    f"are not read", (el.tag,),
                               fix="name the wall it is drilled into in `connects`"))
        for wall in (w for w in walls if w.tag in reinforced):
            hole, why = None, "it states no elevation"
            if size is None:
                why = f"no hole size is listed for {el.size or 'an unnamed anchor'!r}"
            elif el.elevation is not None:
                hole, why = _hole(wall, size, el.position.xy_m, el.elevation.meters)
            if size is None or hole is None:
                out.append(unknown(_ID, f"{el.tag}'s hole in {wall.tag} is not read: {why}",
                                   (el.tag, wall.tag),
                                   fix="author a listed screw anchor at its ledger's centre"))
                continue
            gap, bar = _nearest(hole, size.diameter_in, bars)
            holes.setdefault(wall.tag, []).append((gap, el.tag))
            if gap < 0.0:
                out.append(recommendation(
                    _ID, f"{el.tag}'s hole in {wall.tag} runs into bar {bar} where it is drawn",
                    (el.tag, wall.tag), fix="move the bar or the anchor before the pour"))
    for tag, gaps in sorted(holes.items()):
        clear = sorted(g for g in gaps if g[0] >= 0.0)
        others = sum(1 for f in out if f.element_tags[-1] == tag)
        if clear:
            gap, nearest = clear[0]
            by = f"by {gap:.1f}\"" if gap < _NEAR_IN else f"by over {_NEAR_IN:g}\""
            count = (f"{len(clear)} screw anchor holes miss" if not others else
                     f"{len(clear)} of {len(clear) + others} screw anchor holes miss")
            out.append(passed(_ID, f"{tag}: {count} every drawn bar, the nearest ({nearest}) {by}"
                                   + (f"; {others} do not or are not read" if others else ""),
                              (tag,)))
    return out or [not_applicable(_ID, "no drilled anchor names a reinforced wall")]
