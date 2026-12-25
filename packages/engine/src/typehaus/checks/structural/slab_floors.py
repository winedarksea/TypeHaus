"""Positive evidence that a building has no framed floor: every room stands on a pour."""

from __future__ import annotations

from typehaus.checks._authoring import none_found
from typehaus.checks.registry import CheckContext
from typehaus.findings import Finding
from typehaus.quantities import inch
from typehaus.resolve.solid_categories import is_pour_slab

#: A slab may stop short of the finished wall by the foam and board at its edge, no more.
_EDGE_M = inch(4).meters
_COVERED = 0.995


def slab_floors_reason(ctx: CheckContext) -> str | None:
    """Why no joist table applies, or None where any room's floor is not shown to be a slab."""
    from shapely.geometry import Polygon

    from typehaus.resolve.overlay import union_all
    from typehaus.resolve.slab_clip import floor_outline
    from typehaus.resolve.soffits import wall_footprint

    rooms, authored = ctx.model.rooms, list(ctx.plan.elements_of_kind("Room"))
    if not rooms or len(rooms) < len(authored):
        return None
    pours = [(Polygon(floor_outline(ctx.model, s)), s.z1_m) for s in ctx.model.solids
             if is_pour_slab(s.category) and len(s.outline) >= 3]
    # An unlined garage's room runs out over the frost wall its slab stops at: concrete too.
    pours += [(wall_footprint(w), w.z1_m) for w in ctx.model.walls if w.is_foundation]
    for room in rooms:
        storey = ctx.plan.storey(room.storey)
        if storey is None or len(room.clear_face) < 3:
            return None
        face = Polygon(room.clear_face).buffer(-_EDGE_M)
        under = [p for p, top in pours if abs(top - storey.elevation.meters) <= inch(12).meters]
        if face.is_empty or not under:
            return None
        if union_all(under).intersection(face).area < _COVERED * face.area:
            return None
    return "no framed floor is drawn, and every room stands on a concrete slab"


def no_floor_has(ctx: CheckContext, cid: str, reason: str) -> Finding:
    """N/A for a framed-floor rule: floors are drawn and none has the case, or none is needed."""
    slabs = None if ctx.model.floors else slab_floors_reason(ctx)
    return none_found(cid, ctx.model.floors or slabs, "no floor is drawn", slabs or reason)
