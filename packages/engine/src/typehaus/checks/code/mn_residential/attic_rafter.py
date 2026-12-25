"""R807.1 under rafters, on the top storey: the attic is what stands over a flat ceiling.

A room that follows the roof has no attic over it. An unfinished top storey is itself the
attic, reached by a stair or by a hatch in its own deck.
"""

from __future__ import annotations

from shapely.geometry import Polygon

from typehaus.checks.code.mn_residential._common import (
    HABITABLE_OCCUPANCIES,
    SF_PER_M2,
    _fail,
    _na,
    _pass,
    _unknown,
)
from typehaus.checks.code.mn_residential.attic_trussed import (
    _CID,
    _CODE,
    _IN,
    _MIN_HEIGHT,
    _MIN_LONG,
    _MIN_SHORT,
    obstructions,
)
from typehaus.checks.registry import CheckContext
from typehaus.findings import Finding
from typehaus.model.refs import FollowRoof
from typehaus.resolve.attic_regions import RafterAttic, rafter_attic_area_m2, rafter_attics
from typehaus.resolve.model import ResolvedModel, ResolvedRoof
from typehaus.resolve.model_attic_access import ResolvedAtticAccess
from typehaus.resolve.roof_geometry import (
    roof_headroom_areas,
    roof_underside_at,
    roof_underside_depth_m,
)

_MIN_AREA_SF = 30.0  # R807.1 applicability


def rafter_attic_access(ctx: CheckContext, top, roofs: list[ResolvedRoof]) -> list[Finding]:
    unframed = next((r for r in roofs if roof_underside_depth_m(ctx.model, r) is None), None)
    if unframed is not None:
        return [_unknown(_CID, f"{unframed.tag} has no framed structure to measure attic "
                         "headroom under", (unframed.tag,), _CODE)]
    attics = rafter_attics(ctx.model, top.tag, roofs)
    if attics:
        return [f for attic in attics for f in _over_ceiling(ctx.model, top.tag, attic)]
    return _storey_is_the_attic(ctx, top, roofs)


def _over_ceiling(model: ResolvedModel, storey: str, attic: RafterAttic) -> list[Finding]:
    names = ", ".join(attic.roofs)
    area_sf = rafter_attic_area_m2(model, attic, _MIN_HEIGHT) * SF_PER_M2
    if area_sf < _MIN_AREA_SF:
        return [_pass(_CID, f"the attic over {storey}'s ceiling under {names} has "
                      f"{area_sf:.0f} sf at 30\" of height — under the 30 sf R807.1 "
                      "threshold, so no access is required", _CODE)]
    cover = attic.polygon.buffer(1e-6)
    inside = [r for r in model.attic_accesses
              if r.storey == storey and cover.contains(Polygon(r.ring))]
    if not inside:
        return [_fail(_CID, f"the attic over {storey}'s ceiling under {names} has "
                      f"{area_sf:.0f} sf at 30\" of height and no ceiling access; R807.1 "
                      "requires a 22\" x 30\" opening", (storey, *attic.roofs), _CODE)]
    return [_grade(model, attic, r, area_sf) for r in inside]


def _grade(model: ResolvedModel, attic: RafterAttic, record: ResolvedAtticAccess,
           area_sf: float) -> Finding:
    tags = (record.tag,)
    size = f"{record.short_m / _IN:g}\" x {record.long_m / _IN:g}\""
    if record.short_m + 1e-9 < _MIN_SHORT or record.long_m + 1e-9 < _MIN_LONG:
        return _fail(_CID, f"{record.tag} is {size}; R807.1 requires 22\" x 30\"", tags, _CODE)
    centre = Polygon(record.ring).centroid
    over = [r for r in model.roofs if r.tag in attic.roofs
            and Polygon(r.footprint).covers(centre)]
    head = max((roof_underside_at(model, r, p) for r in over
                for p in (*record.ring, (centre.x, centre.y))),
               default=attic.framing_z_m) - attic.framing_z_m
    if head + 1e-9 < _MIN_HEIGHT:
        return _fail(_CID, f"{record.tag} has {head / _IN:.0f}\" of headroom above it from "
                     "the bottom of the ceiling framing; R807.1 requires 30\"", tags, _CODE)
    blocked = obstructions(model, record)
    if blocked:
        return _fail(_CID, f"{record.tag} is over {', '.join(blocked)}; R807.1 asks a "
                     "readily accessible location, with floor under it for a ladder",
                     (*tags, *blocked), _CODE)
    return _pass(_CID, f"attic under {', '.join(attic.roofs)} ({area_sf:.0f} sf at 30\") is "
                 f"reached by {record.tag}: {size}, {head / _IN:.0f}\" of headroom above the "
                 "ceiling framing, clear floor below", _CODE)


def _storey_is_the_attic(ctx: CheckContext, top, roofs: list[ResolvedRoof]) -> list[Finding]:
    from typehaus.model.floors import FloorOpening, FloorOpeningPurpose, FloorSystem

    area_sf = 0.0
    for roof in roofs:
        depth = roof_underside_depth_m(ctx.model, roof) or 0.0
        area_sf += SF_PER_M2 * roof_headroom_areas(
            roof.footprint, roof, top.elevation.meters, _MIN_HEIGHT + depth)[1]
    if area_sf < _MIN_AREA_SF:
        return [_pass(_CID, f"attic has {area_sf:.0f} sf at 30\" of height — under the 30 sf "
                      "R807.1 threshold, so no access is required", _CODE)]

    stair = next((s for s in ctx.model.stairs if s.to_storey == top.tag), None)
    if stair is not None:
        return [_pass(_CID, f"attic ({area_sf:.0f} sf at 30\") is reached by stair "
                      f"{stair.tag}", _CODE)]

    # Only a hatch in the top storey's own deck reaches the attic (a porch floor door does not).
    top_floors = {f.tag for f in ctx.model.floors if f.storey == top.tag}
    attic_openings = {tag for e in ctx.plan.all_elements()
                      if isinstance(e, FloorSystem) and e.tag in top_floors for tag in e.openings}
    hatches = [e for e in ctx.plan.all_elements()
               if isinstance(e, FloorOpening) and e.purpose is FloorOpeningPurpose.HATCH
               and e.tag in attic_openings]
    if not hatches and _lived_in(ctx, top):
        rooms, unshown = _not_shown_open(ctx, top, roofs)
        if unshown or not rooms:
            which = f"nothing says {', '.join(unshown)} follows the roof" if rooms else \
                "it has no Room"
            return [_unknown(_CID, f"{top.tag} has no flat ceiling drawn under its rafters and "
                             f"{which}, so whether there is an attic over it is unread; author "
                             "ceiling=FollowRoof(...) on a room open to the rafters, or a "
                             "ceiling_lining on one with a flat ceiling", (top.tag, *unshown),
                             _CODE)]
        return [_na(_CID, f"{top.tag} is open to the rafters of "
                    f"{', '.join(r.tag for r in roofs)}: no flat ceiling hangs under them, so "
                    "there is no attic to reach", (top.tag,), _CODE)]
    if not hatches:
        return [_fail(_CID, f"attic has {area_sf:.0f} sf at 30\" of height with no stair and "
                      "no hatch; R807.1 requires a 22\" x 30\" access", (top.tag,), _CODE)]
    return [_deck_hatch(hatch) for hatch in hatches]


def _not_shown_open(ctx: CheckContext, top, roofs: list[ResolvedRoof]) -> tuple[int, list[str]]:
    """``(rooms on the storey, those not stated to follow one of ``roofs`` with no flat)``."""
    over = {roof.tag for roof in roofs}
    rooms = [e for e in ctx.plan.storey_elements(top.tag) if e.element_kind == "Room"]
    return len(rooms), sorted(
        room.tag for room in rooms
        if not (isinstance(room.ceiling, FollowRoof) and room.ceiling.flat_at is None
                and room.ceiling.roof_ref in over))


def _lived_in(ctx: CheckContext, top) -> bool:
    """The storey is the house's floor, not an attic over one."""
    return (all(s.elevation.meters >= top.elevation.meters for s in ctx.plan.storeys)
            or any(e.element_kind == "Room" and e.occupancy in HABITABLE_OCCUPANCIES
                   for e in ctx.plan.storey_elements(top.tag)))


def _deck_hatch(hatch) -> Finding:
    verts = [p.xy_m for p in hatch.outline]
    if len(verts) < 3:
        return _unknown(_CID, f"{hatch.tag} has no usable outline to measure", (hatch.tag,), _CODE)
    xs, ys = [v[0] for v in verts], [v[1] for v in verts]
    short, long = sorted((max(xs) - min(xs), max(ys) - min(ys)))
    size = f"{short / _IN:.0f}\" x {long / _IN:.0f}\""
    if short + 1e-9 < _MIN_SHORT or long + 1e-9 < _MIN_LONG:
        return _fail(_CID, f"{hatch.tag} is {size}; R807.1 requires 22\" x 30\"", (hatch.tag,),
                     _CODE)
    return _pass(_CID, f"{hatch.tag} is {size} (>= 22\" x 30\")", _CODE)
