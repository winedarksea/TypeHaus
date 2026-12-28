"""Shared constructors and geometry helpers for the residential rules.

The rules live in topic modules (``egress``, ``stairs``, ``fall_protection``, ``alarms``,
``circulation``, ``fire_separation``, ``ventilation``, ``attic``); what they share lands
here.

Nothing in this module registers a check. The tri-state constructors are the contract that
matters: a rule that cannot evaluate reports UNKNOWN with the reason (#32), never a pass.
"""

from __future__ import annotations

import math

from typehaus.checks._authoring import failed, not_applicable, passed, unknown
from typehaus.checks.registry import CheckContext
from typehaus.findings import Finding
from typehaus.model.enums import Occupancy, WindowOperation
from typehaus.quantities import inch
from typehaus.resolve.building_enclosures import foundation_enclosures
from typehaus.resolve.geometry import opening_center, wall_frame
from typehaus.resolve.geometry_door_products import finish_faces
from typehaus.resolve.room_floor import SLAB_MATCH_TOLERANCE_M
from typehaus.resolve.room_openings import room_windows, rooms_by_storey, wall_is_exterior
from typehaus.resolve.walking_surface import surfaces_at, underfoot

#: R202's definition of habitable space — "a space in a building for living, sleeping, eating
#: or cooking" — whose very next sentence excludes bathrooms, toilet rooms, closets, halls,
#: storage and utility spaces. Every rule that says "habitable" takes this same subject
#: (R303.1 glazing, R305.1 ceiling height, R304's minimum areas), so it is defined once here
#: rather than re-typed per module, where the copies drift.
HABITABLE_OCCUPANCIES = frozenset({
    Occupancy.BEDROOM, Occupancy.LIVING, Occupancy.DINING, Occupancy.KITCHEN,
    Occupancy.MEDIA, Occupancy.OFFICE, Occupancy.HOBBY,
})

#: Square feet per square metre. Findings are read by people who think in feet.
SF_PER_M2 = 10.7639
#: R304.1 / R305.1: the least floor a habitable room has.
MIN_HABITABLE_AREA_M2 = 70.0 / SF_PER_M2
#: R311.7.6: a landing's least depth in the direction of travel.
MIN_STAIR_LANDING_DEPTH = inch(36)
#: R311.7.5.1: the tallest riser.
MAX_STAIR_RISER = inch(7.75)
#: The deepest covering (tile on a mud bed) an unstated finish depth could hide.
MAX_FINISH_M = inch(3).meters


# Thin, signature-preserving adapters over ``checks._authoring``: every call site in this
# package's topic modules (egress, stairs, alarms, ...) calls these three positionally as
# ``(cid, msg, code)`` / ``(cid, msg, tags, code)`` — a shape the shared constructors don't
# take directly (they put ``tags`` before ``code``, and ``code`` is optional there). Rather
# than touch the ~150 call sites across this package, these adapters keep the old shape and
# delegate the actual ``Finding(...)`` construction to the shared module.
def _pass(cid: str, msg: str, code: str) -> Finding:
    return passed(cid, msg, code=code)


def _fail(cid: str, msg: str, tags: tuple[str, ...], code: str) -> Finding:
    return failed(cid, msg, tags, code=code)


def _unknown(cid: str, reason: str, tags: tuple[str, ...], code: str) -> Finding:
    return unknown(cid, reason, tags, code=code)


def _na(cid: str, reason: str, tags: tuple[str, ...], code: str) -> Finding:
    return not_applicable(cid, reason, tags, code=code)


def no_such_room(ctx: CheckContext, cid: str, what: str, code: str) -> Finding:
    """A room rule's answer with nothing to grade: N/A where rooms are drawn, else UNKNOWN."""
    if any(e.element_kind == "Room" for e in ctx.plan.all_elements()):
        return _na(cid, f"rooms are drawn and none is {what}", (), code)
    return _unknown(cid, "no room is drawn", (), code)


def _room_storey(ctx: CheckContext, room_tag: str):
    for storey in ctx.plan.storeys:
        if any(e.tag == room_tag for e in ctx.plan.storey_elements(storey.tag)):
            return storey
    return None


def _room_windows(ctx: CheckContext, room, point_type, polygon_type, *,
                  exterior_only: bool = False) -> list:
    """Re-export of ``resolve.room_openings.room_windows`` — see there for the reasoning.

    Lives in ``resolve`` because ``resolve_rooms`` needs it to total a room's glazing, and
    ``checks`` imports ``resolve``, never the reverse. The signature matches the R310 and
    R303.1 callers; ``point_type`` and ``polygon_type`` were only ever a way of deferring the
    shapely import and are now ignored.
    """
    del point_type, polygon_type
    return room_windows(ctx.model, room, exterior_only=exterior_only)


def _window_type(ctx: CheckContext, opening):
    library = getattr(ctx.plan, "library", None)
    types = library.window_types if library is not None else ()
    return next((t for t in types if t.tag == opening.type_ref), None)


def opens(ctx: CheckContext, opening) -> bool | None:
    """R310.1 wants an "operable" opening: a door or a bare hole is one, a fixed window is not.
    None for a window whose type the library does not have."""
    if opening.is_door or opening.type_ref is None:
        return True
    spec = _window_type(ctx, opening)
    return None if spec is None else spec.operation is not WindowOperation.FIXED


def arrival_nosing(stations):
    """``(a, b, travel, z)`` of the top nosing on a flight's or walking route's stations:
    its two ends, the unit plan direction the climb arrives in (None where the last two
    stations coincide), and its elevation."""
    (a0, b0, _z0), (a, b, z) = stations[-2], stations[-1]
    dx = (a[0] + b[0] - a0[0] - b0[0]) / 2.0
    dy = (a[1] + b[1] - a0[1] - b0[1]) / 2.0
    run = math.hypot(dx, dy)
    return a, b, None if run < 1e-9 else (dx / run, dy / run), z


def _rooms_by_storey(ctx: CheckContext) -> dict[str, list]:
    return rooms_by_storey(ctx.model)


def _wall_is_exterior(ctx: CheckContext, wall, rooms_by_storey_index=None) -> bool:
    return wall_is_exterior(ctx.model, wall, rooms_by_storey_index)


def floor_offset_m(ctx: CheckContext, wall) -> float:
    """How far ``wall``'s sill datum stands above its storey's floor: negative for a foundation
    wall on its footing, positive on a curb. A dormer's deck wall stands on the roof, over a
    floor no storey datum states, so its sills are read from its own base."""
    from typehaus.resolve.roof_intersection import deck_walls

    storey = next((s for s in ctx.plan.storeys if s.tag == wall.storey), None)
    if storey is None or wall.tag in deck_walls(ctx.plan):
        return 0.0
    return wall.base_ref_z_m - storey.elevation.meters


def finished_floor_range_m(ctx: CheckContext, wall, opening) -> tuple[float, float]:
    """``(least, most)`` elevation of the finished floor inside at ``opening``; the two differ
    only where the covering states no depth. No floor drawn there: the wall's sill datum."""
    datum = wall.base_ref_z_m - floor_offset_m(ctx, wall)
    model = ctx.model
    centre = opening_center(wall, opening)
    drawn = getattr(model, "floors", None) or getattr(model, "solids", None)
    if centre is None or not drawn:
        return datum, datum
    _origin, _along, (nx, ny), _length = wall_frame(wall)
    faces = finish_faces(wall) or (-wall.thickness_m / 2.0, wall.thickness_m / 2.0)
    found = []
    for out in (min(faces) - 0.05, max(faces) + 0.05):
        here = [s for s in underfoot(surfaces_at(model, (centre[0] + nx * out,
                                                         centre[1] + ny * out)))
                if abs(s.deck_top_m - datum) < SLAB_MATCH_TOLERANCE_M]
        if here:
            found.append(min(here, key=lambda s: abs(s.deck_top_m - datum)))
    inside = [s for s in found if s.room_tag is not None] or found
    if not inside:
        return datum, datum
    spans = [(s.deck_top_m, s.deck_top_m + MAX_FINISH_M) if s.finish_in is None
             else (s.surface_m, s.surface_m) for s in inside]
    return max(low for low, _ in spans), max(high for _, high in spans)


def _foundation_enclosures(ctx: CheckContext) -> list:
    """Every foundation-wall enclosure a building stands in, largest first."""
    return foundation_enclosures(ctx.model)


# The below-grade margin lives in `resolve/finished_area.BELOW_GRADE_MARGIN_M`.

def _storey_is_below_grade(ctx: CheckContext, storey) -> bool | None:
    """Is this storey's floor below the site's average grade?

    ``None`` — not ``False`` — when the site states no grade datum. The caller must report
    UNKNOWN in that case: "we do not know where grade is" is not "this storey is above it",
    and R310.1 and NEC 210.8(A) both change answer on the distinction.
    """
    from typehaus.resolve.finished_area import storey_below_grade

    return storey_below_grade(ctx.plan, storey)


def _min_clear_width(ring, *, ceiling_m: float = 4.0) -> float | None:
    """The narrowest clear width across a room polygon, in metres.

    Binary search on the erosion ``polygon.buffer(-w / 2)``: the largest ``w`` that still
    leaves something behind is the widest corridor the polygon admits everywhere, which for
    a hallway is exactly R311.6's measurement. ``None`` for a degenerate ring.
    """
    from shapely.geometry import Polygon

    if ring is None or len(ring) < 3:
        return None
    polygon = Polygon(ring)
    if not polygon.is_valid or polygon.area <= 1e-9:
        return None
    lo, hi = 0.0, ceiling_m
    if not polygon.buffer(-lo / 2.0).is_empty and polygon.buffer(-hi / 2.0).is_empty:
        for _ in range(40):  # 4 m / 2^40 — far past any dimension the code cares about
            mid = (lo + hi) / 2.0
            if polygon.buffer(-mid / 2.0).is_empty:
                hi = mid
            else:
                lo = mid
    return lo


# R310.1 (Minn. R. 1309.0310, as amended): "Basements, habitable attics and every sleeping
# room" need an escape opening. A basement is exempt only as a storm shelter, as one used
# only to house mechanical equipment and no more than 200 sf, or where sprinklered. The model
# states neither of the latter, so only the mechanical exception is read (decision #164).
_MECHANICAL_ONLY_MAX_SF = 200.0


def basement_rooms_needing_escape(ctx: CheckContext, storey) -> list | None:
    """The rooms that put a below-grade storey under R310.1, [] where it is exempt, or None
    where an all-mechanical storey's area cannot be measured (a room did not resolve).

    Every room counts unless every one is MECHANICAL and together they are <= 200 sf.
    """
    rooms = [e for e in ctx.plan.storey_elements(storey.tag) if e.element_kind == "Room"]
    if not rooms:
        return []
    if all(room.occupancy is Occupancy.MECHANICAL for room in rooms):
        tags = {room.tag for room in rooms}
        resolved = [r for r in ctx.model.rooms if r.tag in tags]
        if len({r.tag for r in resolved}) < len(tags):
            return None
        area_sf = sum(r.area_m2 for r in resolved) * 10.7639
        if area_sf <= _MECHANICAL_ONLY_MAX_SF:
            return []
    return rooms


#: The one rule that grades a spiral; straight-flight rules point at it.
SPIRAL_CHECK = "code.R311_7_10_1_spiral_stair"


def spiral_na(cid: str, stair, code: str) -> Finding:
    """A straight-flight rule's answer for a spiral: R311.7.10.1 replaces its numbers."""
    return _na(cid, f"{stair.tag} is a spiral, graded by {SPIRAL_CHECK}", (stair.tag,), code)


def no_rail_wanted(ctx: CheckContext, cid: str, code: str) -> Finding | None:
    """N/A where every stair is a spiral: its rail is the kit's, not an authored Railing."""
    if ctx.model.stairs and all(getattr(s, "spiral", None) for s in ctx.model.stairs):
        return _na(cid, "every stair is a spiral with its kit's own rail, graded by "
                   f"{SPIRAL_CHECK}", tuple(s.tag for s in ctx.model.stairs), code)
    return None
