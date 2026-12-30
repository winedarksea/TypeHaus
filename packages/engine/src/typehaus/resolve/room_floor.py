"""Where a room's floor actually sits — the one answer the whole pipeline shares.

Usually a room's storey walls bottom out exactly where its floor structure does, so the
wall base is a fine default. That assumption breaks when a room's real floor slab is filed
on a different storey than the room itself (the Catlin garage: its slab is poured at grade
and filed on "main", while its wood walls — and so the room — sit on the "garage" storey,
22" up on the ICF stem).

It lives in ``resolve`` rather than ``emit`` because ``resolve/placeables.py`` needs it too,
and needs it *before* either emitter runs: a placeable's mount elevation is measured off the
floor it stands on, not off its storey datum, or everything standing in the garage — the
hydrant, the workbench, every receptacle and switch — resolves 22" above the floor the
viewer draws under it.

Two planes, two functions, and mixing them up is a real 1 1/2" error:
:func:`room_floor_elevation` is the structure and :func:`room_finished_floor_elevation` is
what a foot lands on. Anything authored "AFF" wants the second. The storey CEILING plane
wants the first — it is fixed by the frame above, and a thicker carpet eats the clear height
rather than lifting the ceiling.
"""

from __future__ import annotations

from shapely.geometry import Point, Polygon

from typehaus.resolve.model import ResolvedModel, ResolvedRoom
from typehaus.resolve.shape_cache import ring_centroid, ring_polygon
from typehaus.resolve.slab_clip import floor_plan
from typehaus.resolve.solid_categories import SLAB_FAMILY
from typehaus.resolve.walking_surface import surfaces_at

# A slab filed on a different storey than the room it floors is still a low step-up, not a
# full storey. Bounding the match to this tolerance lets it catch that step-up while
# refusing to let, say, a main-storey room fall through to the basement slab a full storey
# below — every storey in this house is taller than 4' between finish floors, so nothing
# legitimate is lost.
SLAB_MATCH_TOLERANCE_M = 1.2192  # 4 ft
_RIM_SHIM_M = 0.25 * 0.0254  # a body this near a dish's rim is levelled off it


def room_floor_elevation(model: ResolvedModel, room: ResolvedRoom) -> float:
    """The absolute elevation (m) of ``room``'s STRUCTURAL floor — subfloor or slab top.

    Defaults to the storey's wall base (:func:`_wall_datum`). Where a slab under
    the room's footprint sits closer to that default than ``SLAB_MATCH_TOLERANCE_M``,
    prefers the slab's top instead (see module docstring).

    ** THIS IS NOT THE PLANE "ABOVE THE FLOOR" MEANS. ** The floor covering stands on it.
    Use :func:`room_finished_floor_elevation` for anything measured AFF; this one is for
    what bears on the structure — and for the storey ceiling plane, which is fixed by the
    frame above and does NOT rise when a thicker carpet goes down.
    """
    wall_z = _wall_datum(model, room.storey)
    if not room.clear_face:
        return wall_z
    centroid = ring_centroid(tuple(room.clear_face))
    best = _room_slab(model, centroid, wall_z)
    # A falling pour is read at the room's centroid, a dish at its rim (``floor_fall_at``
    # moves it per point), so the base, casing and backing at the walls stay put.
    return best.z1_m + _plane_lift(best, centroid) if best is not None else wall_z


def _wall_datum(model: ResolvedModel, storey_tag: str) -> float:
    """The storey's wall base nearest its own elevation; that elevation where it has no wall.

    A storey also bases walls on a plinth, a stem or a dropped deck, so which one is listed
    first says nothing. ``base_ref_z_m``, not ``z0_m``: a clad wall's skin is run down over the
    mudsill and rim to lap the foundation, 13 7/16" under the floor the wall stands on.
    """
    elevation = next((s.elevation.meters for s in model.plan.storeys if s.tag == storey_tag), 0.0)
    return min((w.base_ref_z_m for w in model.walls if w.storey == storey_tag),
               key=lambda z: (abs(z - elevation), z), default=elevation)


def _plane_lift(solid, point) -> float:
    return solid.top_plane.lift(point.x, point.y) if solid.top_plane is not None else 0.0


def _room_slab(model: ResolvedModel, centroid, wall_z: float, slabs=None):
    """The slab under ``centroid`` whose (low-edge) top is nearest the wall datum."""
    best = None
    for solid in model.solids if slabs is None else slabs:
        if solid.category not in SLAB_FAMILY:
            continue
        if abs(solid.z1_m - wall_z) >= SLAB_MATCH_TOLERANCE_M:
            continue
        outline, voids = floor_plan(model, solid)  # a flush footing is floor; a dish is its piece
        if not ring_polygon(tuple(outline)).contains(centroid) or any(
                len(v) >= 3 and ring_polygon(tuple(v)).contains(centroid) for v in voids):
            continue
        if best is None or abs(solid.z1_m - wall_z) < abs(best.z1_m - wall_z):
            best = solid
    return best


def floor_fall_at(model: ResolvedModel, room: ResolvedRoom, x: float, y: float,
                  frame_hung: bool = False, under=None, slabs=None) -> float:
    """How far ``room``'s floor at ``(x, y)`` stands above its datum (a fall's centroid, a
    dish's rim): 0 unless the room is floored by a falling or dished pour. Added to either
    floor plane, it seats a thing where it stands (the hydrant, the EV gear, a bench) rather
    than at the room's average.

    ``frame_hung`` (a ceiling mount): measured off the pour's low edge (a dish's rim)
    instead, the datum the frame above was set from, so nothing hung from it moves.

    ``slabs``: ``model.solids``' slab family, from a caller asking many times over.

    ``under`` (a footprint ring): on a dish, a rigid body bears on the highest point within
    1/4" of it, not its centre (#148): one set against the rim is shimmed level off it.
    A plane fall keeps the centre reading."""
    if not room.clear_face:
        return 0.0
    centroid = ring_centroid(tuple(room.clear_face))
    wall_z = _wall_datum(model, room.storey)
    best = _room_slab(model, centroid, wall_z, slabs)
    if best is None:
        return 0.0
    datum = _plane_lift(best, centroid)
    if best.dish is None:
        # A dish smaller than its room: the centroid reads the rim, so read the point's piece.
        local = _room_slab(model, Point(x, y), wall_z, slabs)
        if local is not None and local.dish is not None:
            best = local
    if not best.lifts:
        return 0.0
    here = 0.0 if frame_hung else best.lift_at(x, y)
    if under and best.dish is not None and not frame_hung:
        reach = Polygon(under).buffer(_RIM_SHIM_M, join_style=2).exterior.coords
        here = max(here, *(best.lift_at(px, py) for px, py in reach))
    return here - datum


def room_finished_floor_elevation(model: ResolvedModel, room: ResolvedRoom) -> float:
    """The absolute elevation (m) of the plane a foot lands on in ``room``.

    "48 inches AFF" on a drawing means above the FINISHED floor, so this is what
    ``Mount.elevation`` is measured from and what a floor-standing placeable's base sits on.
    Three planes stack and only the last is it: the storey datum is the TOP OF JOISTS, the
    deck's ``deck_z1_m`` is the top of the subfloor sheet, and the covering stands on that.
    Reading the structural plane instead put every mount on catlin's second storey 15/16"
    low and every one in the attic 1 1/2" low, silently (same root as the
    stair-arrival bug ``walking_surface`` was written for).

    The covering is the one standing at the room's centroid, which is not always the room's
    own ``floor_finish``: a deck carrying its own outranks it (``surfaces_at``), and catlin's
    RM-M-LIVING is exactly that — authored LVP, and its centroid on SL-M-DECK's coated cap,
    which IS the finished floor there.

    ** AN UNSOURCED COVERING RESOLVES TO THE DECK, AND THAT IS NOT A PASS. ** A resolver
    returns a number and has nowhere to put UNKNOWN, so a covering whose depth the catalog
    does not state falls back to the plane it would have stood on — the deck's own top, the
    best structural answer available. ``advisory.floor_finish_depth`` reports those rooms,
    because a check is where UNKNOWN can be said (decision #32).
    """
    structural = room_floor_elevation(model, room)
    if not room.clear_face:
        return structural
    # The structural answer is the ANCHOR, not the base: it is a wall base or a slab top and
    # so it misses the subfloor sheet over a joisted bay entirely. What it is good for is
    # picking which of the surfaces standing at this point is the one underfoot — the same
    # job ``SLAB_MATCH_TOLERANCE_M`` already did, and the reason a main-storey room does not
    # fall through to the basement slab.
    centroid = ring_centroid(tuple(room.clear_face))
    if any(Polygon(outline, holes=list(holes)).covers(centroid)
           for outline, holes in room.floor_finish_exclusions):
        from typehaus.resolve.overlay import difference, union_all

        # AFF remains the room's exposed finished floor, even when its centroid happens
        # to fall inside a receptor. Point queries inside that receptor still see bare deck.
        finishes = [*room.field_finish,
                    *(part for zone in room.finish_zones for part in zone.parts)]
        remaining = difference(
            union_all([Polygon(outline, holes=list(holes)) for outline, holes in finishes]),
            union_all([Polygon(outline, holes=list(holes))
                       for outline, holes in room.floor_finish_exclusions]))
        if not remaining.is_empty:
            centroid = remaining.representative_point()
    point = (centroid.x, centroid.y)
    best = _underfoot(model, point, structural)
    if best is None:
        # The centroid can stand over a hole the room wraps — a stair well, a closet's chase
        # — where no covering stands at all. Read it at a point of the room that has a floor.
        point = _floored_point(model, room, structural)
        if point is not None:
            best = _underfoot(model, point, structural)
    if best is None:
        return structural
    # A dish is read at its rim, as ``room_floor_elevation`` reads it.
    dish = next((s.dish for s in model.solids if s.dish is not None and s.tag == best.deck_tag),
                None)
    rim = -dish.lift(*point) if dish is not None else 0.0
    return rim + (best.deck_top_m if best.surface_m is None else best.surface_m)


def finish_part_top(model: ResolvedModel, room: ResolvedRoom, finish: str | None,
                    outline, holes, default_m: float) -> float:
    """The finished plane of one field or zone part, read off the part's own deck.

    A room's centroid may stand on another finish zone, so ``default_m`` (the room's
    finished floor) is only the answer where nothing is read under the part."""
    probe = Polygon(outline, holes).representative_point()
    for surface in surfaces_at(model, (probe.x, probe.y)):
        if surface.room_tag == room.tag and surface.finish_ref == finish \
                and surface.surface_m is not None:
            return surface.surface_m
    return default_m


def _underfoot(model: ResolvedModel, point: tuple[float, float], structural: float):
    """The surface at ``point`` nearest the structural anchor, within the slab tolerance."""
    best = None
    for surface in surfaces_at(model, point):
        if abs(surface.deck_top_m - structural) >= SLAB_MATCH_TOLERANCE_M:
            continue
        if best is None or (abs(surface.deck_top_m - structural)
                            < abs(best.deck_top_m - structural)):
            best = surface
    return best


def _floored_point(model: ResolvedModel, room: ResolvedRoom, structural: float):
    """A point of the room clear of every void in the decks at its own level, or None."""
    from typehaus.resolve.overlay import union_all
    from typehaus.resolve.room_finish import level_voids

    voids = level_voids(model, structural)
    solid = Polygon(room.clear_face).difference(union_all(voids)) if voids else None
    if solid is None or solid.is_empty:
        return None
    point = solid.representative_point()
    return point.x, point.y
