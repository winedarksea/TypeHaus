"""Which windows belong to which room, and how much glass and openable sash that is.

This lives in ``resolve`` because it answers a question about the *building* — "what can
this room see out of" — and because two different layers need the answer. A check needs it
to grade R303.1; the server needs it to put a glazing table in front of a reader without
scraping numbers back out of a check message. Checks import resolve and never the reverse,
so the moment a second consumer appeared this had to come down out of ``checks/``.

``checks/code/residential/_common.py`` re-exports this as ``_room_windows`` so its own
callers keep reading unchanged.
"""

from __future__ import annotations

from typing import Any

from typehaus.quantities import inch
from typehaus.resolve.geometry import opening_center

#: How far past a room's clear face a bounding wall's axis may lie. Generous enough to reach
#: an exterior wall's centreline through lining and junction resolution, tight enough not to
#: claim a window in the room on the far side of an interior partition.
_BOUNDARY_BAND_M = inch(12).meters

#: How far to either side of a wall axis to probe for modeled space. Past the wall's own half
#: thickness by enough to clear lining and junction resolution, and no further.
_WALL_SIDE_PROBE_M = 0.15


def rooms_by_storey(model: Any) -> dict[str, list]:
    """``{storey: [(room, polygon)]}`` — built once and passed down, never per opening."""
    from shapely.geometry import Polygon

    out: dict[str, list] = {}
    for room in model.rooms:
        if len(room.clear_face) >= 3:
            out.setdefault(room.storey, []).append((room, Polygon(room.clear_face)))
    return out


def wall_is_exterior(model: Any, wall, index: dict[str, list] | None = None) -> bool:
    """Does this wall have modeled space on one side only?

    Derived, never named: there is no ``Assembly.exterior`` flag, and a tag-prefix list is
    the exact mistake the energy check had to unwind — one house's naming convention
    compiled into the engine. A wall with a room on both sides is a partition; a wall with a
    room on one side is the envelope. Foundation walls count as exterior outright: what is
    on the other side of them is earth.
    """
    return wall.is_foundation or exterior_side(model, wall, index) is not None


def exterior_side(model: Any, wall, index: dict[str, list] | None = None) -> str | None:
    """The axis side (``"left"``/``"right"``) with no room beside it, when the other has one."""
    from shapely.geometry import Point

    rooms = (index if index is not None else rooms_by_storey(model)).get(wall.storey, ())
    if not rooms:
        return None
    (sx, sy), (ex, ey) = wall.axis
    run = ((ex - sx) ** 2 + (ey - sy) ** 2) ** 0.5
    if run <= 1e-9:
        return None
    nx, ny = -(ey - sy) / run, (ex - sx) / run  # unit normal
    reach = wall.thickness_m / 2.0 + _WALL_SIDE_PROBE_M
    sides = [False, False]
    for t in (0.25, 0.5, 0.75):
        mx, my = sx + (ex - sx) * t, sy + (ey - sy) * t
        for position, sign in enumerate((1.0, -1.0)):
            probe = Point(mx + nx * reach * sign, my + ny * reach * sign)
            if any(poly.covers(probe) for _room, poly in rooms):
                sides[position] = True
    if sides[0] == sides[1]:
        return None
    return "right" if sides[0] else "left"


def room_windows(model: Any, room, *, exterior_only: bool = False) -> list:
    """Windows on this room's bounding wall, not every window in the building.

    ``exterior_only`` decides whether an *interior* window counts, and the two callers
    genuinely want different answers — which is why it is a flag rather than a behaviour
    change.

    **R310 passes it True, and that is a safety fix, not a refinement.** The band below
    selects on proximity to the room boundary and nothing else, so without this flag an
    interior transom or a borrowed-light sash of adequate size gets credited to a sleeping
    room as its *emergency escape opening*. R310.1's subject is an opening "opening directly
    into a public way, yard or court"; a window into the next room reaches none of those, and
    a false pass there is the one class of false pass this engine cannot afford.

    **R303.1 leaves it False, deliberately.** Borrowed light through an interior opening is
    not what R303.1's 8% is measured on either, but that rule already adjudicates its own
    Exception 1 and reports the shortfall in the finding text, so the conservative default
    there is to keep counting what the room can see and let the exception do the arguing. The
    day this house authors real borrowed-light glazing, that choice is worth revisiting on
    its own evidence — it is recorded here rather than left to be rediscovered.

    ``room`` may be a ``ResolvedRoom`` or anything else carrying ``clear_face`` and
    ``storey``: ``resolve_rooms`` calls this while building the very dataclass the checks
    later hand back, so it cannot require the finished object.
    """
    return _openings_on_boundary(model, room, doors=False, exterior_only=exterior_only)


def room_doors(model: Any, room) -> list:
    """Typed doors on this room's bounding wall, interior and exterior alike."""
    return _openings_on_boundary(model, room, doors=True, exterior_only=False)


def room_passages(model: Any, room) -> list:
    """Leafless floor-level through holes (a cased opening, an alcove's mouth) on this room's
    bounding wall: entries with no door."""
    return _openings_on_boundary(model, room, doors=False, exterior_only=False, passages=True)


def closed_by_access_panel(model: Any, opening: Any) -> bool:
    """A bare hole with an access panel (``FurnitureType.access_opening``) set in it: reached
    through, but shut, so it joins no rooms."""
    from shapely.geometry import Point, Polygon

    wall = model.wall(opening.host_wall)
    point = opening_center(wall, opening) if wall is not None else None
    if point is None:
        return False
    z = wall.base_ref_z_m + opening.sill_m + opening.height_m / 2
    panels = {t.tag for t in model.plan.library.furniture_types if t.access_opening}
    return any(obj.type_ref in panels and obj.attachment_wall == wall.tag
               and obj.body_z0_m is not None and obj.body_z0_m <= z <= obj.body_z1_m
               and Polygon(obj.footprint).distance(Point(*point)) <= wall.thickness_m
               for obj in model.canvas_objects)


def _openings_on_boundary(model: Any, room, *, doors: bool, exterior_only: bool,
                          passages: bool = False) -> list:
    """The openings of one kind whose centre falls in this room's boundary band."""
    from shapely.geometry import Point, Polygon

    if room is None or not getattr(room, "clear_face", None):
        return []
    # A distance test, not `boundary.buffer(...).covers`: buffering a near-degenerate room
    # ring throws an uncatchable TopologyException under Pyodide's GEOS 3.12.
    boundary = Polygon(room.clear_face).boundary
    # Built once per call, not once per opening: `wall_is_exterior` rebuilds every room
    # polygon in the house when it is handed no index, and this loop asks it 80 times.
    index = rooms_by_storey(model) if exterior_only else None
    found = []
    for opening in model.openings:
        if passages:
            if opening.is_door or not opening.is_passage:
                continue
        elif bool(opening.is_door) != doors or opening.type_ref is None:
            continue
        wall = model.wall(opening.host_wall)
        if wall is None or wall.storey != room.storey:
            continue
        if exterior_only and not wall_is_exterior(model, wall, index):
            continue
        point = opening_center(wall, opening)
        if point is None:
            continue
        if boundary.distance(Point(*point)) <= _BOUNDARY_BAND_M:
            found.append(opening)
    return found


def room_glazed_doors(plan: Any, model: Any, room) -> list:
    """Exterior glazed doors on this room's bounding wall — fenestration, not windows.

    **A French door is glazing.** IRC R202 measures *glazing area* over "glazed
    fenestration", and its definition of fenestration names glazed doors alongside windows;
    the area is the opening "including sash, curbing or other framing elements", so the
    whole rough opening counts, exactly as it does for a window. Leaving these out understated
    ``RM-M-LIVING`` (48.4 → 81.7 sf), ``RM-S-STUDY2`` (29.0 → 62.3) and ``RM-B-GYM`` (0.0 →
    33.3, which is a room that read as windowless from behind a glass wall) by one 5'-0" x
    6'-8" pair apiece.

    **Exterior only.** R303.1 measures light *to the outdoors*, and a borrowed-light interior
    leaf — the study's ``DT-INT-SWING30-GLAZED`` — is not that.

    ** ``DoorType.exterior``, NOT ``wall_is_exterior``, and that is not a shortcut. ** This
    runs during ``resolve_rooms``, which appends each room as it finishes it, so the room
    index the probe walks is *incomplete* — a wall whose far-side room has not been resolved
    yet reads as exterior, and a wall neither of whose rooms exists yet reads as interior.
    Measured: it credited the interior ``D-M-STUDY`` to the study and dropped every one of the
    three French doors. ``room_windows``' ``exterior_only`` flag is safe only because its
    callers are checks, which run on a finished model.
    """
    types = {item.tag: item for item in plan.library.door_types}
    out = []
    for opening in _openings_on_boundary(model, room, doors=True, exterior_only=False):
        door_type = types.get(opening.type_ref)
        if door_type is not None and door_type.glazed and door_type.exterior:
            out.append(opening)
    return out


def room_glazing_areas(plan: Any, model: Any, room) -> tuple[float, float] | None:
    """``(glazed_m2, operable_glazed_m2)`` for a room, or ``None`` if a type won't resolve.

    **Two areas, not a ratio, and neither is an R303.1 number.** R303.1 states two
    independent tests — 8% of the floor in glazing and 4% of it openable, with an operable
    unit credited at half its area — and both have to stay expressible from what is stored.
    A single "glazing fraction" would collapse them, and applying the halving here would bake
    a code rule into the geometry. So this reports what the *building* has: the total glass,
    and how much of that glass is in an operable unit. The halving belongs to the check.

    **Glazed exterior doors count**, and their whole rough opening does (R202) — see
    ``room_glazed_doors``.

    ``None`` rather than zero when a window's type does not resolve. A room whose glazing
    cannot be totalled is not a room with no glazing, and the caller reports UNKNOWN — the
    distinction R303.1's own check already drew and which a 0.0 here would erase.
    """
    types = {item.tag: item for item in plan.library.window_types}
    glazed = 0.0
    operable = 0.0
    for opening in room_windows(model, room):
        window_type = types.get(opening.type_ref)
        if window_type is None:
            return None
        operation = getattr(window_type, "operation", None)
        if operation is None:
            return None
        area = opening.width_m * opening.height_m
        glazed += area
        if getattr(operation, "value", operation) != "fixed":
            operable += area
    # And the glazed exterior doors — see ``room_glazed_doors``. Every ``DoorOperation`` is
    # an operable one (there is no fixed door), so a glazed leaf is openable area too.
    for opening in room_glazed_doors(plan, model, room):
        glazed += opening.width_m * opening.height_m
        operable += opening.width_m * opening.height_m
    return glazed, operable
