"""``integrity.bypass_door_fit``: a bypass set's track and leaves lie inside its wall depth.

A bypass pair runs in the frame, so a track or a leaf lane past a finish face is a set the
wall is too thin for: the casing could not close over it.
"""

from __future__ import annotations

from typehaus.checks._authoring import failed, not_applicable, passed, unknown
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding
from typehaus.model.enums import DoorOperation
from typehaus.quantities import M_PER_IN as _IN
from typehaus.resolve.geometry_bypass_doors import sliding_door_dimensions

_CID = "integrity.bypass_door_fit"
_TOL_M = 1e-5


@check(Tier.INTEGRITY, _CID)
def bypass_door_fit(ctx: CheckContext) -> list[Finding]:
    """The track, and each leaf in its lane, against the host's finish faces."""
    types = {t.tag: t for t in ctx.plan.library.door_types}
    out: list[Finding] = []
    for opening in sorted(ctx.model.openings, key=lambda o: o.tag):
        spec = types.get(opening.type_ref) if opening.is_door else None
        if spec is None or spec.operation is not DoorOperation.SLIDE:
            continue
        placed = opening.bypass_door
        wall = ctx.model.wall(opening.host_wall)
        if placed is None or wall is None:
            if not (spec.exterior or spec.glazed):
                out.append(unknown(
                    _CID, f"{opening.tag} ({spec.tag}) names no bypass hardware set, so its "
                    f"track and leaf lanes cannot be read against the wall", (opening.tag,),
                    fix="author the type's bypass_door (a BypassDoorSpec)"))
            continue
        plan = sliding_door_dimensions(opening, wall)
        low, high = plan.frame_normal_low_m, plan.frame_normal_high_m
        spans = [("track", plan.centre_normal_m, placed.track_width_m)] + [
            (name, lane, plan.leaf_thickness_m) for name, (_along, lane)
            in zip(("room-side leaf", "back leaf"), plan.leaves(1.0), strict=True)]
        over = [(name, past) for name, centre, width in spans
                if (past := max(low - (centre - width / 2.0),
                                centre + width / 2.0 - high)) > _TOL_M]
        depth = f'{(high - low) / _IN:.2f}" wall'
        if over:
            what = ", ".join(f'the {name} by {past / _IN:.2f}"' for name, past in over)
            out.append(failed(
                _CID, f"{opening.tag}: the bypass set runs past the finish face of its {depth}: "
                f"{what}", (opening.tag, wall.tag),
                fix="use a thicker wall or a set with a narrower track"))
        else:
            out.append(passed(
                _CID, f'{opening.tag}: the {placed.track_width_m / _IN:.2f}" track and both '
                f"leaves lie inside its {depth}", (opening.tag, wall.tag)))
    return out or [not_applicable(_CID, "no interior bypass door in this plan")]
