"""Room derivation (→ 11 §Room): polygonize the wall axis network, claim by seed,
derive the finish tier, and assert space-boundary zero-gap closure (#41)."""

from __future__ import annotations

from dataclasses import replace

from shapely.geometry import LineString, Point, Polygon
from shapely.ops import polygonize

from typehaus.findings import Finding, Result, Severity, failed
from typehaus.model.plan import PlanModel
from typehaus.resolve.model import ResolvedFinishZone, ResolvedModel, ResolvedRoom
from typehaus.resolve.overlay import union_all
from typehaus.resolve.roof_geometry import room_head_limited_area_m2
from typehaus.resolve.room_finish import with_field_finish
from typehaus.resolve.room_floor import room_finished_floor_elevation
from typehaus.resolve.room_openings import room_glazing_areas
from typehaus.resolve.wall_faces import clear_cell, storey_wall_mass


def _storey_faces(plan: PlanModel, storey_tag: str) -> list[Polygon]:
    """Extract closed faces from the storey's wall axis network via polygonize."""
    nodes = {e.tag: e.position.xy_m
             for e in plan.storey_elements(storey_tag) if e.element_kind == "Node"}
    segments = []
    for w in plan.storey_elements(storey_tag):
        if w.element_kind in ("Wall", "FoundationWall"):
            a, b = nodes.get(w.start_node), nodes.get(w.end_node)
            if a and b:
                segments.append(LineString([a, b]))
    if not segments:
        return []
    merged = union_all(segments)
    return list(polygonize(merged))


def claimed_room_faces(plan: PlanModel, storey_tag: str) -> list[tuple[object, Polygon]]:
    """``(Room, axis face)`` for each storey Room whose seed claims a face, one Room to a face;
    the others skip (``resolve_rooms`` reports them)."""
    return room_faces(plan, storey_tag)[0]


def room_faces(plan: PlanModel, storey_tag: str,
               ) -> tuple[list[tuple[object, Polygon]], list[Polygon]]:
    """:func:`claimed_room_faces`, plus the storey's axis faces no Room claims."""
    faces = _storey_faces(plan, storey_tag)
    out = []
    for room in plan.storey_elements(storey_tag):
        if room.element_kind != "Room":
            continue
        face = next((f for f in faces if f.contains(Point(room.seed.xy_m))), None)
        if face is not None and not any(face is claimed for _room, claimed in out):
            out.append((room, face))
    return out, [f for f in faces if not any(f is claimed for _room, claimed in out)]


# A wall's axis midpoint sits *on* its room face boundary exactly (the faces are polygonized
# from the wall axes themselves), so the tolerance only absorbs shapely's floating-point
# noise. Verified empirically on the catlin plan: boundary distance for a bounding wall is
# < 1e-12 m; the nearest non-bounding wall is a full wall thickness away.
_LINING_FACE_TOLERANCE_M = 1e-6


def wall_lining_overrides(plan: PlanModel,
                          storey_tag: str) -> tuple[dict[str, tuple], list[Finding]]:
    """Per-wall lining overrides authored on the storey's Rooms, plus their findings.

    ``Room.wall_lining`` / ``wall_lining_exceptions`` do not reach wall geometry on
    their own. This is the map —
    wall tag → lining layer tuple — computed from plan inputs only (the same seed-claimed
    faces :func:`resolve_rooms` uses) so :func:`~typehaus.resolve.topology.resolve_storey_walls`
    can consume it before any wall resolves.

    Rules: a room's override reaches every wall whose axis midpoint lies on its claimed
    face boundary; a ``WallLiningException`` naming one of those walls wins over the
    room-wide lining. Two rooms overriding one shared wall apply NEITHER and warn
    (``integrity.wall_lining_conflict``); an override on a wall whose assembly has no
    ``default_lining`` is not applied and warns (``integrity.wall_lining_unlined``) — that
    assembly carries its finishes in ``layers`` (or has no finish at all), so swapping a
    lining it does not have would silently do nothing or invent a face.
    """
    findings: list[Finding] = []
    if not any(e.element_kind == "Room" and (e.wall_lining or e.wall_lining_exceptions)
               for e in plan.storey_elements(storey_tag)):
        return {}, findings
    rooms = [(room, face) for room, face in claimed_room_faces(plan, storey_tag)
             if room.wall_lining or room.wall_lining_exceptions]
    nodes = {e.tag: e.position.xy_m
             for e in plan.storey_elements(storey_tag) if e.element_kind == "Node"}
    walls = {e.tag: e for e in plan.storey_elements(storey_tag)
             if e.element_kind in ("Wall", "FoundationWall")}
    # wall tag -> [(room tag, lining), ...]: every claim first, then conflicts resolved.
    claims: dict[str, list[tuple[str, tuple]]] = {}
    for room, face in rooms:
        boundary = face.exterior
        exceptions = {exc.wall_ref: tuple(exc.lining)
                      for exc in room.wall_lining_exceptions}
        for wall in walls.values():
            a, b = nodes.get(wall.start_node), nodes.get(wall.end_node)
            if a is None or b is None:
                continue
            midpoint = Point((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
            if boundary.distance(midpoint) > _LINING_FACE_TOLERANCE_M:
                continue
            if wall.tag in exceptions:
                lining = exceptions[wall.tag]
            elif room.wall_lining:
                lining = tuple(room.wall_lining)
            else:
                continue
            claims.setdefault(wall.tag, []).append((room.tag, lining))
    overrides: dict[str, tuple] = {}
    for wall_tag in sorted(claims):
        claimed = claims[wall_tag]
        room_tags = sorted({room_tag for room_tag, _lining in claimed})
        if len(room_tags) > 1:
            findings.append(Finding(
                severity=Severity.WARN,
                check_id="integrity.wall_lining_conflict",
                message=f"wall {wall_tag}: rooms {', '.join(room_tags)} both override its "
                        "lining — a wall has one interior lining stack, so neither is "
                        "applied",
                element_tags=(wall_tag, *room_tags),
                fix_hint="keep the room-wide wall_lining on one room and name the shared "
                         "wall in the other room's wall_lining_exceptions (or drop one)",
                result=Result.UNKNOWN,
            ))
            continue
        assembly = plan.library.resolve_assembly(walls[wall_tag].assembly)
        if assembly is None or not assembly.default_lining:
            findings.append(Finding(
                severity=Severity.WARN,
                check_id="integrity.wall_lining_unlined",
                message=f"wall {wall_tag} ({walls[wall_tag].assembly}) has no "
                        f"default_lining for room {room_tags[0]}'s override to replace — "
                        "not applied",
                element_tags=(wall_tag, room_tags[0]),
                fix_hint="that assembly carries its finish in `layers` (or is deliberately "
                         "unlined); author a variant assembly instead of a lining override",
                result=Result.UNKNOWN,
            ))
            continue
        overrides[wall_tag] = claimed[0][1]
    return overrides, findings


def resolve_rooms(plan: PlanModel, model: ResolvedModel) -> list[Finding]:
    """Claim faces by room seeds; derive clear-face polygons + areas; check closure.

    **Two passes, and the split is load-bearing.** A room's clear height is measured from
    the plane a foot lands on, and ``walking_surface.surfaces_at`` reads a room's
    ``floor_finish`` off ``model.rooms`` to find the covering's depth. So a head derived
    while the list is still filling sees the subfloor sheet and not the covering — 3/4"
    instead of the 1 1/2" that is really there over a wood floor, and the answer would
    depend on which storey happened to resolve first. Every room is appended first; only
    then is any head derived.
    """
    findings: list[Finding] = []
    pending: list[tuple[int, object, Polygon]] = []
    for storey in plan.storeys:
        faces = _storey_faces(plan, storey.tag)
        claimed: dict[int, str] = {}  # id of a face in ``faces`` -> the Room that has it
        mass = None
        for room in (e for e in plan.storey_elements(storey.tag)
                     if e.element_kind == "Room"):
            seed = Point(room.seed.xy_m)
            face = next((f for f in faces if f.contains(seed)), None)
            if face is None:
                findings.append(
                    Finding(
                        severity=Severity.ERROR,
                        check_id="integrity.room_unclaimed",
                        message=f"room {room.tag} seed lands in no closed face — loop not "
                                "closed here",
                        element_tags=(room.tag,),
                        result=Result.FAIL,
                    )
                )
                continue
            owner = claimed.setdefault(id(face), room.tag)
            if owner != room.tag:
                findings.append(failed(
                    "integrity.room_seed_shared",
                    f"rooms {owner} and {room.tag} on storey {storey.tag} are seeded in one "
                    f"enclosed space — {room.tag} claims no floor", (owner, room.tag),
                    fix="keep one Room and give it a FinishZone for a second floor finish, or "
                        "draw the wall between them"))
                continue
            # Clear face: the axis cell minus every wall layer standing on the storey.
            if mass is None:
                mass = storey_wall_mass(model, storey.tag, faces)
            clear = clear_cell(face, mass, seed)
            if clear is None:
                findings.append(Finding(
                    severity=Severity.ERROR,
                    check_id="integrity.room_seed_in_wall",
                    message=f"room {room.tag} seed lies inside a wall's layers — it "
                            "claims no floor",
                    element_tags=(room.tag,),
                    fix_hint="move the seed off the wall body into the room's floor",
                    result=Result.FAIL,
                ))
                continue
            ring = [(x, y) for x, y in clear.exterior.coords[:-1]]
            resolved = ResolvedRoom(
                uid=room.uid, tag=room.tag, storey=storey.tag,
                occupancy=room.occupancy.value, conditioned=room.conditioned,
                clear_face=ring, area_m2=clear.area, floor_finish=room.floor_finish,
                axis_face=[(x, y) for x, y in face.exterior.coords[:-1]],
                finish_zones=_finish_zones(plan, storey.tag, room, clear),
                head_limited_area_m2=room_head_limited_area_m2(
                    model, ring, storey.elevation.meters),
                exposed_services=room.exposed_services,
                closed_to_services=room.closed_to_services,
            )
            resolved = with_field_finish(model, resolved, clear)
            glazing = room_glazing_areas(plan, model, resolved)
            if glazing is not None:
                resolved = replace(resolved, glazed_area_m2=glazing[0],
                                   operable_glazed_area_m2=glazing[1])
            pending.append((len(model.rooms), storey, clear))
            model.rooms.append(resolved)
    # Second pass: the finished-floor datum needs the whole room list (see the docstring).
    # Floors resolve before rooms in ``resolve/pipeline.py``, so the decks themselves are
    # already there; it is only the coverings that had to wait.
    for index, storey, clear in pending:
        room = model.rooms[index]
        head, soffit_m2 = _clear_head(plan, model, storey, clear,
                                      room_finished_floor_elevation(model, room), room.tag)
        model.rooms[index] = replace(room, clear_height_m=head, soffit_area_m2=soffit_m2)
    return findings


def _clear_head(plan: PlanModel, model, storey, clear: Polygon,
                datum: float, room_tag: str) -> tuple[float | None, float]:
    """``(clear height above the room's FINISHED floor, soffited area)`` for a room face.

    **The soffit is the point.** ``ceiling_over._is_ceiling_deck`` admits a ``FloorSystem``
    and a non-walking ``Slab`` and nothing else, which is exactly why a dropped duct box was
    invisible to every question about head height in this engine: R305 measured the deck two
    feet above the box and passed a room you cannot stand up in half of. ``ResolvedSoffit``
    has carried ``z0_m`` — the finished underside — all along, so nothing had to be derived,
    only looked at.

    The height returned is the LOWEST underside over any part of the room, so it is the
    number a "can you stand here" question wants at its worst point. ``soffit_area_m2`` is
    what that low head actually covers, which is what keeps the answer usable: SF-S-HP1
    covers 43 sf of RM-S-STUDY2's 160, and a room is not disqualified by a duct box in one
    corner. A consumer that needs to grade the two areas separately has both numbers; one
    that only needs "how low does it get" has the height.

    ``datum`` is the plane a foot lands on — ``room_finished_floor_elevation``, not the
    storey elevation. The storey datum is the TOP OF JOISTS, so measuring from it read the
    subfloor sheet AND the covering as head room: 1 1/2" generous in a bedroom over a wood
    floor, 0" on a bare basement slab. It is not a flat 3/4" and never was. The ceiling end
    of the measurement stays structural on purpose — a thicker carpet eats the clear height
    rather than lifting the deck (``resolve/room_floor.py``).
    """
    from typehaus.resolve.ceiling_over import ceiling_decks_over, ceiling_underside_m
    from typehaus.resolve.ceilings import truss_ceiling_z_m

    undersides = [value for value in
                  (ceiling_underside_m(deck_storey, deck, plan.library, room_tag)
                   for deck_storey, deck in ceiling_decks_over(plan, storey.tag, clear))
                  if value is not None]
    room = plan.by_tag(room_tag)
    if not undersides and room is not None and room.ceiling is None:
        # No deck: the board on the trusses' bottom chords, where the room authors no height.
        board = truss_ceiling_z_m(model, storey.tag, room, clear)
        undersides = [] if board is None else [board]
    soffit_m2 = 0.0
    for soffit in getattr(model, "soffits", ()):
        if soffit.storey != storey.tag or len(soffit.outline) < 3:
            continue
        box = Polygon(soffit.outline)
        if not box.is_valid:
            continue
        covered = box.intersection(clear).area
        if covered <= 1e-9:
            continue
        soffit_m2 += covered
        undersides.append(soffit.z0_m)
    if not undersides:
        return None, soffit_m2
    return min(undersides) - datum, soffit_m2


def _finish_zones(plan: PlanModel, storey_tag: str, room,
                  clear: Polygon) -> tuple[ResolvedFinishZone, ...]:
    """In-room finish overrides — authored on the room, then derived from the floor under it.

    Clipping is what makes the areas subtractable — a hearth pad drawn a little proud of
    the wall must not bill more tile than the room has floor. The clipped ring is also what
    is DRAWN. Until 2026-09-05 an authored zone billed clipped but carried its authored
    outline downstream, so a zone deliberately over-extended past the room — the idiom that
    keeps a zone edge from going stale when a wall moves, since only the edges that are real
    numbers have to be authored — put its finish on every drawing a foot outside the house.
    The area was right the whole time, which is why nothing caught it.

    The derived half answers a room that spans two structures. ``Room.floor_finish`` is one
    string, so a room half over a joisted deck and half over a slab whose cap *is* the
    finished floor bills the covering across both. A ``Slab`` carrying ``floor_finish``
    claims its own footprint back: the intersection with the room's clear face becomes a
    zone, and the room's string stays the field finish over everything else. Authored zones
    win — a hearth pad laid on the band is still a hearth pad — so the derived rings are cut
    against them.
    """
    zones: list[ResolvedFinishZone] = []
    authored: list[Polygon] = []
    for zone in room.finish_zones:
        outline = Polygon([point.xy_m for point in zone.outline])
        if not outline.is_valid:
            outline = outline.buffer(0)
        clipped = outline.intersection(clear)
        if clipped.is_empty or clipped.area <= 0.0:
            continue
        authored.append(outline)
        # One zone per clipped piece: a pad the room's own geometry cuts in two is two
        # rings to draw, and the areas still sum to what the single zone billed before.
        for piece in getattr(clipped, "geoms", (clipped,)):
            if piece.geom_type != "Polygon" or piece.area <= 0.0:
                continue
            zones.append(ResolvedFinishZone(
                outline=[(x, y) for x, y in piece.exterior.coords[:-1]],
                material_ref=zone.material_ref, area_m2=piece.area,
            ))
    zones.extend(_derived_finish_zones(plan, storey_tag, room, clear, authored))
    return tuple(zones)


# A derived zone whose remnant is a sliver — a slab edge crossing a room by a millimetre of
# floating-point overlap — is not a finish change anyone builds. 1 cm2, comfortably below
# any authored geometry and far above shapely's noise on these coordinates.
_DERIVED_ZONE_MIN_AREA_M2 = 1e-4


def _derived_finish_zones(plan: PlanModel, storey_tag: str, room, clear: Polygon,
                          authored: list[Polygon]) -> list[ResolvedFinishZone]:
    """Zones taken from the slabs under the room whose own top face is the finished floor.

    A derived zone's outline is the clipped ring, as an authored one's now is too. It has no
    reason to be drawn proud of the room: it is not a thing someone laid out, it is the part
    of the room that sits on that slab.
    """
    out: list[ResolvedFinishZone] = []
    blocked = union_all(authored) if authored else None
    for slab in plan.storey_elements(storey_tag):
        if slab.element_kind != "Slab" or not slab.floor_finish:
            continue
        if slab.floor_finish == room.floor_finish:
            continue  # the field finish already says it; a zone here would be a duplicate
        footprint = Polygon([point.xy_m for point in slab.outline])
        if not footprint.is_valid:
            footprint = footprint.buffer(0)
        part = footprint.intersection(clear)
        if blocked is not None and not part.is_empty:
            part = part.difference(blocked)
        if part.is_empty:
            continue
        for piece in getattr(part, "geoms", (part,)):
            if piece.geom_type != "Polygon" or piece.area <= _DERIVED_ZONE_MIN_AREA_M2:
                continue
            out.append(ResolvedFinishZone(
                outline=[(x, y) for x, y in piece.exterior.coords[:-1]],
                material_ref=slab.floor_finish, area_m2=piece.area,
                source_ref=slab.tag,
            ))
    return out


def room_storey(plan: PlanModel, room) -> str:
    for storey in plan.storeys:
        if any(e.tag == room.tag for e in plan.storey_elements(storey.tag)):
            return storey.tag
    return plan.storeys[0].tag if plan.storeys else ""
