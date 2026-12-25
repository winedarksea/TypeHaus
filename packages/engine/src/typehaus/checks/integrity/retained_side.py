"""``FoundationWall.retained_side`` must name the side the wall's exterior face stands on.

The word turns the toe and heel. The assembly's outer layers, and bars authored
``face="exterior"``, follow the wall's authored direction instead, so a word on the other side
puts them on the air face with nothing to show for it. A bare pour whose bars name no face has
nothing on either, so it may say what it likes.
"""

from __future__ import annotations

from typing import Any

from typehaus.checks._authoring import failed
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding
from typehaus.resolve.opening_hand import _OPPOSITE
from typehaus.resolve.orientation import retained_side_sign
from typehaus.resolve.sill_alignment import outward_sign


@check(Tier.INTEGRITY, "integrity.retained_side")
def retained_side(ctx: CheckContext) -> list[Finding]:
    findings: list[Finding] = []
    for resolved in ctx.model.walls:
        wall = ctx.plan.by_tag(resolved.tag)
        stated = getattr(wall, "retained_side", None)
        if stated is None:
            continue
        sign = retained_side_sign(ctx.plan, wall, resolved.storey)
        # None: the wall runs along its word, which the retaining records already refuse.
        if (sign is None or sign == outward_sign(resolved)
                or not (len(resolved.layers) > 1 or _names_a_face(wall))):
            continue
        way_out = ("reverse its start_node and end_node, and the sign of its footing's offset"
                   if wall.interior_room is None else
                   f"correct its interior_room, {wall.interior_room}, which sets that face")
        findings.append(failed(
            "integrity.retained_side",
            f"wall {wall.tag} retains soil on its {stated} side, but its exterior face is on "
            f"the {_OPPOSITE[stated]}: its outer layers and exterior-face bars stand on the "
            "air side", (wall.tag,), fix=way_out))
    return findings


def _names_a_face(wall: Any) -> bool:
    spec = wall.reinforcement
    return spec is not None and any(bar.face in ("interior", "exterior") for bar in spec.bars)
