"""``integrity.dormer`` — a Dormer's refs resolve and its roof really cuts its host.

Its host and own roof are Roofs, its front and cheek walls are Walls, the dormer roof bears
on the cheeks, and resolution found where it meets the host (``resolve/roof_intersection.py``:
valleys, and a hole in the host deck). N/A only when no Dormer is authored.
"""

from __future__ import annotations

from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import failed, not_applicable, passed
from typehaus.model.elements import Wall
from typehaus.model.spatial import Roof
from typehaus.resolve.roof_intersection import dormers

_CID = "integrity.dormer"


@check(Tier.INTEGRITY, _CID)
def dormer(ctx: CheckContext) -> list:
    authored = dormers(ctx.plan)
    if not authored:
        return [not_applicable(_CID, "no Dormer is authored")]
    roofs = {r.tag: r for r in ctx.model.roofs}
    out = []
    for item in authored:
        miss = []
        for ref in (item.host_roof, item.roof):
            if not isinstance(ctx.plan.by_tag(ref), Roof):
                miss.append(f"{ref} is not a Roof")
        for ref in (*item.front_wall, *item.cheek_walls):
            if not isinstance(ctx.plan.by_tag(ref), Wall):
                miss.append(f"{ref} is not a Wall")
        own = ctx.plan.by_tag(item.roof)
        if isinstance(own, Roof) and set(own.bearing_refs) != set(item.cheek_walls):
            miss.append(f"{item.roof} bears on {', '.join(own.bearing_refs)}, not its cheeks")
        host, resolved = roofs.get(item.host_roof), roofs.get(item.roof)
        if not miss and (resolved is None or resolved.host_roof != item.host_roof
                         or host is None or not any(p.holes for p in host.planes)):
            miss.append(f"{item.roof} does not resolve into {item.host_roof}'s plane")
        if miss:
            out.append(failed(_CID, f"{item.tag}: " + "; ".join(miss), (item.tag,)))
        else:
            valleys = sum(1 for j in host.junctions
                          if j.kind == "valley" and j.dormer == item.tag)
            out.append(passed(_CID, f"{item.tag}: {item.roof} cuts {item.host_roof} "
                              f"({valleys} valleys, front {', '.join(item.front_wall)})",
                              (item.tag,)))
    return out
