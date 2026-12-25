"""Which pours lie on the ground, and which foundation walls stop under one.

A slab on grade needs no basement or crawl space behind its frost walls: the ground is
filled up to the floor. Read from geometry, never from the assembly's name.
"""

from __future__ import annotations

from shapely.geometry import LineString, Polygon
from shapely.ops import substring

from typehaus.quantities import inch
from typehaus.resolve.assembly_material import is_flatwork
from typehaus.resolve.foundation_storeys import foundation_only_storeys, too_low_for_basement
from typehaus.resolve.model import ResolvedModel, ResolvedSolid, ResolvedWall
from typehaus.resolve.room_lookup import axis_ring
from typehaus.resolve.slab_kind import bbox, bbox_overlap
from typehaus.resolve.solid_categories import is_pour_slab

# A deck's top and the slab riding on it are the same plane to within a subfloor sheet;
# anything further apart is a different level, not decking.
_DECK_COINCIDENCE_M = 0.3
#: The widest edge joint (thermal break, buck) read as a slab meeting a wall.
_EDGE_JOINT_M = 0.1
#: The thickest sill a floor sits on over a wall: two plates and their gasket.
_SILL_M = inch(3.25).meters


def slabs_on_grade(model: ResolvedModel) -> list[ResolvedSolid]:
    """Pours that bear on grade, in tag order.

    Only a ``pour`` kind qualifies (``resolve/slab_kind.py``): not a deck, framed platform
    (RM-M-BATH2's tub-deck cap) or band. A pour is still excluded when a joisted deck
    carries it at the same plane or a lower-storey room sits inside its footprint (the main
    deck over the basement). Elevation alone will not separate them.
    """
    storey_elevation = {storey.tag: storey.elevation.meters for storey in model.plan.storeys}
    out = [solid for solid in model.solids
           if is_pour_slab(solid.category) and not is_flatwork(model.plan, solid)
           and solid.dish is None  # a drain dish is inside its slab's row (#148)
           and not _carried_by_deck(model, solid)
           and not _room_below(model, solid, storey_elevation)]
    return sorted(out, key=lambda s: s.tag)


def _carried_by_deck(model: ResolvedModel, slab: ResolvedSolid) -> bool:
    slab_box = bbox(slab.outline)
    for floor in model.floors:
        if not floor.members:
            continue
        points = [point for member in floor.members for point in (member.p0, member.p1)]
        deck_top = max(member.z1_m for member in floor.members)
        if abs(deck_top - slab.z0_m) <= _DECK_COINCIDENCE_M and bbox_overlap(
                slab_box, bbox(points)):
            return True
    return False


def _room_below(model: ResolvedModel, slab: ResolvedSolid,
                storey_elevation: dict[str, float]) -> bool:
    x0, y0, x1, y1 = bbox(slab.outline)
    for room in model.rooms:
        ring = axis_ring(room)
        if storey_elevation.get(room.storey, 0.0) >= slab.z0_m or len(ring) < 3:
            continue
        cx = sum(p[0] for p in ring) / len(ring)
        cy = sum(p[1] for p in ring) / len(ring)
        if x0 <= cx <= x1 and y0 <= cy <= y1:
            return True
    return False


def floor_bears_on(model: ResolvedModel, wall: ResolvedWall) -> bool:
    """Does a framed floor bear on ``wall``: its joists name it, or a member of it (the rim
    beside the last joist, a collinear neighbour's joists) lies along or over its upper half?
    A floor that only meets the wall's end is its neighbour's."""
    axis = LineString(wall.axis)
    if axis.length > 3.0 * wall.thickness_m:
        axis = substring(axis, wall.thickness_m, axis.length - wall.thickness_m)
    strip = axis.buffer(wall.thickness_m / 2.0 + _EDGE_JOINT_M, cap_style="flat")
    low, high = (wall.z0_m + wall.z1_m) / 2.0, wall.z1_m + _SILL_M
    for floor in model.floors:
        joists = getattr(model.plan.by_tag(floor.tag), "joists", None)
        if joists is not None and wall.tag in joists.bearing_refs:
            return True
        if any(low < member.z0_m <= high
               and LineString((member.p0, member.p1)).intersects(strip)
               for member in floor.members):
            return True
    return False


def slab_at_top(model: ResolvedModel, wall: ResolvedWall, pours: list[ResolvedSolid]) -> bool:
    """Does one of ``pours`` (:func:`slabs_on_grade`) meet the wall at its top, and none at
    its foot, with no framed floor bearing on it? A garage slab against a crawl-space wall
    fills one side only."""
    # Flat ends: a floor the wall runs into end-on is not beside it.
    strip = LineString(wall.axis).buffer(wall.thickness_m + _EDGE_JOINT_M, cap_style="flat")
    beside = [pour.z1_m for pour in pours if len(pour.outline) >= 3
              and Polygon(pour.outline).intersection(strip).area > 1e-4]
    return (bool(beside) and min(beside) > (wall.z0_m + wall.z1_m) / 2.0
            and not floor_bears_on(model, wall))


def floor_heat_on(model: ResolvedModel, slab: ResolvedSolid) -> str | None:
    """The tag of a ``FloorHeat`` zone lying on ``slab``: over it in plan, on a storey whose
    floor it is."""
    top = {storey.tag: storey.elevation.meters for storey in model.plan.storeys}
    return next((zone.tag for zone in model.floor_heat
                 if (zone.storey == slab.storey
                     or abs(top[zone.storey] - slab.z1_m) <= _DECK_COINCIDENCE_M)
                 and len(zone.zone) >= 3
                 and Polygon(zone.zone).intersection(Polygon(slab.outline)).area > 1e-4), None)


def basement_storey(model: ResolvedModel, tag: str) -> bool:
    """A storey below grade that holds more than frost walls and strips."""
    from typehaus.resolve.finished_area import storey_below_grade

    return (tag not in foundation_only_storeys(model)
            and storey_below_grade(model.plan, model.plan.storey(tag)) is True)


def stem_under_slab(model: ResolvedModel, wall: ResolvedWall,
                    pours: list[ResolvedSolid]) -> bool:
    """A frost wall under a slab on grade: too low for a basement, on a storey that is none,
    with the ground filled up to the floor at its top. No room is behind it."""
    return (too_low_for_basement(wall) and slab_at_top(model, wall, pours)
            and not basement_storey(model, wall.storey))
