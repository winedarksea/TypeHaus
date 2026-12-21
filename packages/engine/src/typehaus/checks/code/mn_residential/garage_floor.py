"""``code.R309_1_garage_floor`` — a garage floor is noncombustible and falls to a drain or
to the vehicle door (decision 171).

The floor is the pour slab under most of the garage room. Noncombustible is a cast slab
(``Slab.kind == "pour"``). The fall is ``Slab.fall`` (its low edge must lie at a wall
carrying an exterior door) or a ``Slab.drain_dishes`` dish; a level slab FAILs.
"""

from __future__ import annotations

from typehaus.checks.code.mn_residential._common import _fail, _na, _pass, _unknown
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding
from typehaus.model.enums import Occupancy

_CID, _CODE = "code.R309_1_garage_floor", "IRC R309.1"
_COVER = 0.5      # share of the room a slab must cover to be its floor
_EDGE_M = 0.6     # how near the low edge a door wall must stand


def _floor_slab(ctx: CheckContext, room):
    from shapely.geometry import Polygon

    face = Polygon(room.clear_face)
    slabs = {e.tag: e for e in ctx.plan.all_elements() if e.element_kind == "Slab"}
    best, share = None, 0.0
    for solid in ctx.model.solids:
        slab = slabs.get(solid.tag)
        if slab is None or solid.storey != room.storey or len(solid.outline) < 3:
            continue
        cover = Polygon(solid.outline).intersection(face).area / max(face.area, 1e-9)
        if cover > share:
            best, share = slab, cover
    return best if share >= _COVER else None


def _door_at_low_edge(ctx: CheckContext, room, slab) -> str | None:
    fall = slab.fall
    xs = [p.x.meters for p in slab.outline]
    ys = [p.y.meters for p in slab.outline]
    edge = {"south": min(ys), "north": max(ys), "west": min(xs), "east": max(xs)}[fall.toward]
    along_y = fall.toward in ("south", "north")
    doors = {e.tag for e in ctx.plan.all_elements() if e.element_kind == "Door"}
    for opening in ctx.model.openings:
        wall = ctx.model.wall(opening.host_wall) if opening.tag in doors else None
        if wall is None or wall.storey != room.storey:
            continue
        (ax, ay), (bx, by) = wall.axis
        a, b = (ay, by) if along_y else (ax, bx)
        if abs(a - b) < 1e-3 and abs(a - edge) <= _EDGE_M:
            return opening.tag
    return None


@check(Tier.CODE, _CID)
def garage_floor(ctx: CheckContext) -> list[Finding]:
    garages = [r for r in ctx.model.rooms
               if r.occupancy == Occupancy.GARAGE.value and len(r.clear_face) >= 3]
    if not garages:
        if ctx.model.rooms and all(r.occupancy for r in ctx.model.rooms):
            return [_na(_CID, "no room in this plan is a garage", (), _CODE)]
        return [_unknown(_CID, "no room names a garage occupancy", (), _CODE)]
    out: list[Finding] = []
    for room in garages:
        slab = _floor_slab(ctx, room)
        if slab is None:
            out.append(_unknown(_CID, f"{room.tag}: no slab on its storey covers it, so its "
                                "floor is not modelled", (room.tag,), _CODE))
            continue
        tags = (room.tag, slab.tag)
        if slab.kind != "pour":
            out.append(_fail(_CID, f"{room.tag}'s floor {slab.tag} is a {slab.kind} slab, not "
                             "a noncombustible pour", tags, _CODE))
            continue
        if slab.drain_dishes:
            out.append(_pass(_CID, f"{room.tag}: {slab.tag} is concrete and dishes to a floor "
                             "drain", _CODE))
            continue
        if slab.fall is None:
            out.append(_fail(_CID, f"{room.tag}: {slab.tag} is level; R309.1 asks it to fall "
                             "to a drain or the vehicle door", tags, _CODE))
            continue
        door = _door_at_low_edge(ctx, room, slab)
        if door is None:
            out.append(_fail(_CID, f"{room.tag}: {slab.tag} falls {slab.fall.toward} and no "
                             "door stands at its low edge", tags, _CODE))
        else:
            out.append(_pass(_CID, f"{room.tag}: {slab.tag} is concrete and falls "
                             f"{slab.fall.rate_in_per_ft:g}\"/ft {slab.fall.toward} to "
                             f"{door}", _CODE))
    return out
