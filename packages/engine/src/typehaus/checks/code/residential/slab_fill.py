"""``code.R506_2_1_slab_fill`` — how deep the fill under a room's slab is, and of what.

IRC R506.2.1: fill under a slab-on-ground is compacted, and stops at 24" of clean sand or
gravel, or 8" of earth, unless approved. A slab over the basement's over-dig stands on the
whole refilled hole. The depth runs from the underside of the slab's own base course to
``Excavation``'s cut face, read at the deepest-dug point; the material is the ``BackfillZone``
over it, else the dig's native spoil. A zone not claimed ``granular`` is earth; a deeper one
rests on ``BackfillZone.approval``.
Exterior flatwork (a stoop, a drive, an equipment pad) is no floor and is not a subject.
"""

from __future__ import annotations

from shapely.geometry import Polygon

from typehaus.checks._authoring import failed, unknown
from typehaus.checks.code.residential._common import _na, _pass
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding
from typehaus.model.excavation import Excavation
from typehaus.quantities import M_PER_IN as _IN
from typehaus.resolve.drain_tile import shoulder_depth_m
from typehaus.resolve.excavation import dug_plan_at, hole_floor_at, zone_plans
from typehaus.resolve.overlay import difference, intersection, union_all
from typehaus.resolve.solid_categories import is_pour_slab

_CID, _CODE = "code.R506_2_1_slab_fill", "IRC R506.2.1"
_SF = 0.09290304
_EPS = 1e-4
GRANULAR_MAX_IN, EARTH_MAX_IN = 24.0, 8.0
_FLOOR_SHARE = 0.1  # share of a room a slab covers before it is its floor, not a stoop tier
_MIN_OVER_M2 = 0.1


def _floors(ctx: CheckContext):
    slabs = {e.tag: e for e in ctx.plan.all_elements() if e.element_kind == "Slab"}
    for solid in sorted(ctx.model.solids, key=lambda s: s.tag):
        if solid.tag not in slabs or not is_pour_slab(solid.category) or len(solid.outline) < 3:
            continue
        plan = Polygon(solid.outline)
        for room in ctx.model.rooms:
            if room.storey != solid.storey or len(room.clear_face) < 3:
                continue
            face = Polygon(room.clear_face)
            if plan.intersection(face).area > _FLOOR_SHARE * face.area:
                yield solid, plan
                break


def _base_m(ctx: CheckContext, solid) -> float:
    """The assembly's own course under the pour (R506.2.2), not fill."""
    assembly = ctx.plan.library.resolve_assembly(solid.assembly) if solid.assembly else None
    if assembly is None:
        return 0.0
    return max(sum(layer.thickness.meters for layer in assembly.layers)
               - (solid.z1_m - solid.z0_m), 0.0)


@check(Tier.CODE, _CID)
def slab_fill(ctx: CheckContext) -> list[Finding]:
    digs = [e for e in ctx.plan.all_elements() if isinstance(e, Excavation)]
    if not digs:
        return [_na(_CID, "no Excavation is authored, so no slab stands on a refilled dig", (),
                    _CODE)]
    out: list[Finding] = []
    footings = union_all([Polygon(f.outline) for f in ctx.model.solids
                          if f.category == "footing" and len(f.outline) >= 3])
    for solid, plan in _floors(ctx):
        under = solid.z0_m - _base_m(ctx, solid)
        limit = under - EARTH_MAX_IN * _IN - _EPS
        # Over a footing is concrete, and over a bed's stone only what is above the stone is fill.
        plan = difference(plan, union_all([footings, *(
            Polygon(bed.drawn_outline) for bed in ctx.model.footing_beddings
            if bed.tile_offset_m and bed.z0_m + shoulder_depth_m(bed) >= limit)]))
        for dig in digs:
            tags = (solid.tag, dig.tag)
            zones = zone_plans(dig)
            bare = plan
            for row, area in zones:
                if not (row.granular or row.approval.strip()):
                    continue
                bare = difference(bare, area)
            deep = intersection(bare, dug_plan_at(ctx.model, dig, limit))
            if deep.area > _MIN_OVER_M2:
                face = hole_floor_at(ctx.model, dig, deep.buffer(-_IN)) or under
                out.append(failed(
                    _CID, f"{solid.tag} stands on up to {(under - face) / _IN:.0f}\" of "
                    f"{dig.tag}'s earth backfill, over 8\" deep across "
                    f"{deep.area / _SF:.0f} sf; earth fill stops at 8\"", tags, code=_CODE,
                    fix="author a granular Excavation.backfill_zones zone under it"))
                continue
            face = hole_floor_at(ctx.model, dig, plan.buffer(-_IN))
            if face is None or under - face <= _IN:
                continue
            depth = (under - face) / _IN
            rows = [row for row, area in zones if area.intersection(plan).area > _MIN_OVER_M2]
            names = ", ".join(sorted({row.material for row in rows}))
            if depth <= GRANULAR_MAX_IN:
                out.append(_pass(_CID, f"{solid.tag}: up to {depth:.0f}\" of {names or 'fill'}, "
                                 "within R506.2.1 or its approval", _CODE))
            elif rows and all(row.approval.strip() for row in rows):
                out.append(_pass(_CID, f"{solid.tag}: up to {depth:.0f}\" of {names}, past 24\" "
                                 f"on approval: {rows[0].approval}", _CODE))
            else:
                out.append(unknown(
                    _CID, f"{solid.tag} stands on up to {depth:.0f}\" of {names}, past the 24\" "
                    "R506.2.1 allows without approval", tags, code=_CODE,
                    fix="have the building official approve the placed fill (material, lifts, "
                        "consolidation) and quote it in BackfillZone.approval"))
    return out or [_na(_CID, "no room's slab stands over a refilled dig", (), _CODE)]
