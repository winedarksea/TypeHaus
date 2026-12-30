"""Resolve one physical placement contract for furniture, fixtures, and MEP devices."""

from __future__ import annotations

import math

# ``shapely`` ships no ``py.typed``. The ``shapely.geometry`` line below does not trip the
# same check, so the ignore is scoped to this one import rather than to the module.
from shapely import get_coordinates  # type: ignore[import-untyped]
from shapely.geometry import Point, Polygon

from typehaus.findings import Finding, Result, Severity, advisory
from typehaus.model.enums import EquipmentKind
from typehaus.model.plan import PlanModel
from typehaus.resolve.device_banks import PendingBox, place_banks
from typehaus.resolve.device_boxes import plan_box
from typehaus.resolve.mep_door_swing import door_leaves, leaf_stop_degrees
from typehaus.resolve.model import ResolvedCanvasObject, ResolvedModel, Ring
from typehaus.resolve.mount_blocks import plan_standoff
from typehaus.resolve.placeable_clear_floor_obstruction import (
    CLEAR_FLOOR_SPACE_OBSTRUCTION_THRESHOLDS,
    HAND_MOVABLE,
    ClearFloorSpaceObstruction,
    PlaceableBodyProfile,
    clear_floor_space_obstruction,
)
from typehaus.resolve.placeable_groups import PlacementGroupAnchorZone, assign_placement_groups
from typehaus.resolve.placeable_refs import unknown_room_finding, unknown_type_finding
from typehaus.resolve.room_floor import (
    floor_fall_at,
    room_finished_floor_elevation,
    room_floor_elevation,
)
from typehaus.resolve.room_lookup import axis_polygon
from typehaus.resolve.shower_enclosures import derive_shower_enclosures
from typehaus.resolve.solid_categories import SLAB_FAMILY
from typehaus.resolve.storage_pairs import paired_inverters
from typehaus.resolve.wall_hosting import resolve_location, room_on_host_storey

_TYPE_COLLECTIONS = (
    ("furniture_types", "Furniture", "furniture"),
    ("fixture_types", "Fixture", "plumbing"),
    ("appliance_types", "Appliance", "appliance"),
    ("equipment_types", "Equipment", "mechanical"),
    ("register_types", "Register", "mechanical"),
    ("electrical_device_types", "ElectricalDevice", "electrical"),
)


def resolve_placeables(plan: PlanModel, model: ResolvedModel) -> list[Finding]:
    """Resolve transformed footprints, wall-face attachments, and room containment."""
    findings: list[Finding] = []
    types = {item.tag: (item, domain) for collection, _, domain in _TYPE_COLLECTIONS
             for item in getattr(plan.library, collection)}
    kind_domains = {kind: domain for _, kind, domain in _TYPE_COLLECTIONS}
    # Objects are collected before they are published: a placeable's furniture group depends
    # on the peers standing in its zone, so no object's record is final until all are placed.
    resolved_objects: list[ResolvedCanvasObject] = []
    pending_boxes: list[PendingBox] = []  # banked after every device is placed
    anchor_zones: list[PlacementGroupAnchorZone] = []
    # Whether each body actually stands in a clear floor space, keyed by uid. Built here
    # because it needs the product type, which the resolved record deliberately does not carry.
    obstruction_by_uid: dict[str, ClearFloorSpaceObstruction] = {}
    # The profile the verdict above was computed from, kept rather than discarded: the
    # over-the-fixture exemption in ``_clearance_conflicts`` needs a *pair* of bodies, and
    # ``ClearFloorSpaceObstruction`` is a per-body answer with the numbers already spent.
    profiles_by_uid: dict[str, PlaceableBodyProfile] = {}
    # The two floor planes walk every wall, slab and deck, so the pair is memoised per room
    # tag — a hundred placeables in the same room ask the same question.
    floor_by_room: dict[str, tuple[float, float]] = {}
    fall_rooms: dict[str, object] = {}
    slabs = [s for s in model.solids if s.category in SLAB_FAMILY]  # only boxes are added here
    from typehaus.resolve.attic_regions import bare_chord_z
    from typehaus.resolve.ceilings import CeilingIndex, finished_ceiling_at
    from typehaus.resolve.sloped_ceiling import follow_roof_face_at, unhung_mount_findings

    ceilings = CeilingIndex(model)

    def ceiling_over(storey_tag: str, room_tag: str | None, xy: tuple[float, float],
                     served: str | None) -> float | None:
        """The face a ceiling mount hangs from.

        The underside of the stair the fixture serves (``serves_stair``) is the lid of what
        it lights, not its ceiling: probe again from that stair's walking surface.
        """
        found = finished_ceiling_at(ceilings, storey_tag, room_tag, xy)
        if found.kind == "stair" and found.host.tag == served:
            walk = _stair_walk_top(found.host, xy, found.z_m)
            if walk is None:
                slope = follow_roof_face_at(model, room_tag, xy)
                return None if slope is None else slope[0]
            found = finished_ceiling_at(ceilings, storey_tag, room_tag, xy, above_m=walk)
        return found.z_m

    dish_drains = {dish.drain_ref for slab in plan.elements_of_kind("Slab")
                   for dish in slab.drain_dishes}
    for storey in plan.storeys:
        # One shape per room, not one per (room, placeable): a per-placeable rebuild costs
        # ~1,700 GEOS polygon builds per resolve. The bounds ride along so the common
        # far-away case never reaches ``covers``.
        room_shapes: list[tuple[str, Polygon, _Bounds]] = []
        for room in model.rooms:
            if room.storey == storey.tag:
                shape = axis_polygon(room)
                room_shapes.append((room.tag, shape, shape.bounds))
        for item in plan.storey_elements(storey.tag):
            domain = kind_domains.get(item.element_kind)
            if domain is None:
                continue
            type_ref = getattr(item, "type_ref", None)
            type_entry = types.get(type_ref)
            product_type = type_entry[0] if type_entry is not None else None
            if product_type is None:
                # These three may stand untyped; a type they do name has to exist.
                may_be_untyped = item.element_kind in {"Equipment", "Register",
                                                       "ElectricalDevice"}
                if type_ref is not None or not may_be_untyped:
                    findings.append(unknown_type_finding(
                        plan, item, storey.tag,
                        (name for name, kind, _ in _TYPE_COLLECTIONS
                         if kind == item.element_kind)))
                if not may_be_untyped:
                    continue
            if _drops_type_wall_mount(product_type, item):
                height = product_type.mount.elevation.inches
                findings.append(_finding(
                    "integrity.placeable_mount", item.tag,
                    f"placeable {item.tag} stands on the floor, but its type {type_ref} mounts "
                    f'on a wall {height:g}" up: author that mount on the instance'))
            local_footprint = _local_footprint(product_type, item)
            center, rotation, attachment, attachment_face = resolve_location(
                item, model, findings, local_footprint)
            if center is None:
                continue
            resolved_room = _containing_room(room_shapes, center)
            explicit_room = getattr(item, "room", None)
            if (unknown_room := unknown_room_finding(plan, item, storey.tag)) is not None:
                findings.append(unknown_room)
                explicit_room = None
            # Mount heights are measured off the FINISHED floor the thing stands on —
            # subfloor plus covering, and not the storey datum (→ resolve/room_floor.py).
            # Resolved before the elevation, not after, because the elevation depends on it.
            floor, structural_floor = _floor_elevation(
                model, storey, explicit_room or resolved_room, floor_by_room)
            mount = getattr(item, "mount", None)
            hung = mount is not None and mount.kind.value == "ceiling"
            plan_ring = _transformed_polygon(local_footprint, center, rotation)
            center_fall = _floor_fall(model, explicit_room or resolved_room, center, fall_rooms,
                                      slabs, frame_hung=hung)
            # On a dish a rigid body bears on the highest floor under it; its drain does not.
            fall = (center_fall if hung or item.tag in dish_drains else
                    _floor_fall(model, explicit_room or resolved_room, center, fall_rooms,
                                slabs, under=plan_ring))
            floor, structural_floor = floor + fall, structural_floor + fall
            ceiling = None
            if hung and mount.elevation is None:
                ceiling = ceiling_over(storey.tag, explicit_room or resolved_room, center,
                                       getattr(item, "serves_stair", None))
                if ceiling is None:
                    findings.extend(unhung_mount_findings(
                        model, item, explicit_room or resolved_room))
                    if explicit_room or resolved_room:
                        ceiling = bare_chord_z(model, storey.tag, center)
            mount_elevation = resolved_mount_elevation(
                storey, item, floor_m=floor, structural_floor_m=structural_floor,
                soffit_underside_m=_soffit_underside(model, item), ceiling_m=ceiling)
            enclosure = getattr(item, "tub_enclosure", None)
            if (getattr(product_type, "excludes_floor_finish", False)
                    and enclosure is None and item.mount.elevation is None):
                from typehaus.resolve.fixture_floor_finish import fixture_support_elevation

                try:
                    # Read at the centre; a pan on a dish beds level at its highest point.
                    mount_elevation = fixture_support_elevation(
                        model, center, structural_floor, fixture_tag=item.tag,
                        footprint=Polygon(plan_ring)) + fall - center_fall
                except ValueError as exc:
                    findings.append(_finding("integrity.fixture_floor_finish", item.tag,
                                             str(exc)))
                    continue
            if enclosure is not None and item.mount.elevation is None:
                knee_walls = [model.wall(ref) for ref in enclosure.knee_wall_refs]
                if any(wall is None for wall in knee_walls):
                    findings.append(_finding("integrity.tub_enclosure", item.tag,
                                             "Tub enclosure knee wall reference is unresolved"))
                    continue
                # The knee walls stand on the subfloor. Bedding belongs on that same
                # plane, independently of the room's tile and its top-of-joist datum.
                mount_elevation = (min(wall.z0_m for wall in knee_walls)
                                   + enclosure.mortar_bed_thickness.meters)
            profile = _body_profile(product_type, item, floor, mount_elevation, local_footprint)
            body_z0 = floor + profile.base_above_storey_floor_m
            body_z1 = (body_z0 + profile.body_height_m
                       if profile.body_height_m is not None else None)
            band = (body_z0, body_z1 if body_z1 is not None else body_z0)
            box = plan_box(model, item, product_type, band) if attachment is not None else None
            standoff = (plan_standoff(model, item, product_type, band)
                        if attachment is not None else None)
            if attachment is not None:
                # Second pass: the finish face over the body's own band, not the tallest
                # layer anywhere on the wall. A surface box, or a metal wall's derived
                # block or strut (#142), stands the device off it.
                center, rotation, _, _ = resolve_location(
                    item, model, findings, local_footprint, band=band,
                    extra_gap_m=(box.projection_m if box is not None else 0.0)
                    + (standoff.depth_m if standoff is not None else 0.0))
                resolved_room = _containing_room(room_shapes, center) or resolved_room
            footprint = _transformed_polygon(local_footprint, center, rotation)
            if box is not None:
                pending_boxes.append(PendingBox(len(resolved_objects), item, product_type, box,
                                                storey.tag, explicit_room or resolved_room, band))
            profiles_by_uid[item.uid] = profile
            obstruction_by_uid[item.uid] = (
                HAND_MOVABLE if getattr(product_type, "hand_movable", False)
                else clear_floor_space_obstruction(profile))
            elsewhere = (room_on_host_storey(model, attachment, storey.tag, center)
                         if resolved_room is None else None)
            if elsewhere is not None and explicit_room in (None, elsewhere.tag):
                findings.append(_finding(
                    "integrity.placeable_room_mismatch", item.tag,
                    f"placeable {item.tag} is declared on storey {storey.tag}, but wall "
                    f"{attachment} and room {elsewhere.tag} are on storey {elsewhere.storey}: "
                    "declare it there, or that room's rules do not count it", Severity.WARN))
            elif (explicit_room is not None and explicit_room != resolved_room
                    and not _set_into_room_wall(item, explicit_room, center, model, room_shapes)):
                findings.append(_finding("integrity.placeable_room_mismatch", item.tag,
                    f"placeable {item.tag} is assigned to {explicit_room} but its "
                    "footprint center is outside that room",
                    Severity.WARN))
            zones = _resolved_clearance_zones(
                product_type, center, rotation, plan.project.active_code_profile,
                mirrored=_rehinged(product_type, item),
            )
            resolved_objects.append(ResolvedCanvasObject(
                uid=item.uid, tag=item.tag, storey=storey.tag, domain=domain,
                kind=item.element_kind, type_ref=type_ref,
                room=explicit_room or resolved_room, position=center, rotation_degrees=rotation,
                z_m=mount_elevation, body_z0_m=body_z0, body_z1_m=body_z1,
                footprint=footprint,
                required_clearances=tuple(ring for zone, ring in zones if _is_required(zone)),
                recommended_clearances=tuple(
                    ring for zone, ring in zones if not _is_required(zone)),
                attachment_wall=attachment, attachment_face=attachment_face,
                host_fixture_ref=getattr(item, "host_fixture_ref", None),
                circuit=getattr(item, "circuit", None),
                mount=getattr(item, "mount", None),
            ))
            anchor_zones.extend(
                PlacementGroupAnchorZone(anchor_uid=item.uid, anchor_tag=item.tag,
                                         storey=storey.tag,
                                         zone_polygon=(
                                             _transformed_polygon(
                                                 [point.xy_m for point in
                                                  zone.occupant_footprint.points],
                                                 center, rotation)
                                             if zone.occupant_footprint is not None else ring),
                                         occupant_types=frozenset(zone.occupant_types))
                for zone, ring in zones if zone.occupant_types and not _is_required(zone))
    findings.extend(place_banks(model, pending_boxes, resolved_objects))
    model.canvas_objects.extend(assign_placement_groups(resolved_objects, anchor_zones))
    # One shape per placed object, shared by both conflict passes: separately, each pass
    # rebuilds the same ~300 footprints, plus ~800 more per-pair rebuilds inside them.
    footprints = {obj.uid: Polygon(obj.footprint) for obj in model.canvas_objects}
    findings.extend(_clearance_conflicts(model, obstruction_by_uid, footprints, profiles_by_uid))
    findings.extend(_door_swing_conflicts(model, profiles_by_uid, footprints))
    derive_shower_enclosures(model, obstruction_by_uid, footprints)
    return findings


_Bounds = tuple[float, float, float, float]

#: How far a room's clear face may stand off the wall solid bounding it and still count as
#: bounded by it. The clear face is built from those wall faces, so the true answer is zero;
#: the allowance only absorbs the finish-face rounding that a resolved polygon carries.
_WALL_BOUNDS_ROOM_M = 0.01


def _set_into_room_wall(item: object, room_tag: str, center: tuple[float, float],
                        model: ResolvedModel,
                        room_shapes: list[tuple[str, Polygon, _Bounds]]) -> bool:
    """True when the placeable is set INTO a wall that bounds the room it names.

    A wall hydrant pierces the wall between its room and the weather: the escutcheon is
    outdoors, so the footprint centre is *necessarily* outside the room, and the room behind
    the wall is still the true answer for the permit fixture schedule
    (``advisory.fixture_room_unassigned`` is what asks for it). Reporting that as a room
    mismatch asks the author to choose between two findings rather than to fix anything.

    Both halves of the claim are checked, so an ordinary drag error still reports: the body
    has to stand in the wall it names, and that wall has to bound the room it names. A
    placeable pulled off its host, or one naming a wall on the far side of the house, fails
    the first test; one set into a wall of some other room fails the second.
    """
    location = getattr(item, "location", None)
    attachment = getattr(location, "attachment", None)
    ref = attachment.wall_ref if attachment is not None else getattr(item, "wall_ref", None)
    wall = model.wall(ref or "")
    if wall is None:
        return False
    rings = [Polygon(layer.polygon) for layer in wall.layers if len(layer.polygon) >= 3]
    point = Point(center)
    if not any(ring.covers(point) for ring in rings):
        return False
    shape = next((s for tag, s, _bounds in room_shapes if tag == room_tag), None)
    return shape is not None and any(shape.distance(ring) <= _WALL_BOUNDS_ROOM_M
                                     for ring in rings)


def _drops_type_wall_mount(product_type: object | None, item: object) -> bool:
    """The type states a wall height the instance never repeats, so the body falls to the floor.

    Only the instance's ``mount`` places a body; reported rather than inherited.
    """
    declared, placed = getattr(product_type, "mount", None), getattr(item, "mount", None)
    return (declared is not None and declared.kind.value == "wall"
            and declared.elevation is not None
            and (placed is None or (placed.kind.value == "floor" and placed.elevation is None)))


def _containing_room(room_shapes: list[tuple[str, Polygon, _Bounds]],
                     center: tuple[float, float]) -> str | None:
    """Tag of the first room whose clear face covers ``center``, in ``model.rooms`` order."""
    x, y = center
    point = None
    for tag, shape, (min_x, min_y, max_x, max_y) in room_shapes:
        if not (min_x <= x <= max_x and min_y <= y <= max_y):
            continue
        if point is None:
            point = Point(center)
        if shape.covers(point):
            return tag
    return None


def _floor_elevation(model: ResolvedModel, storey: object, room_tag: str | None,
                     cache: dict[str, tuple[float, float]]) -> tuple[float, float]:
    """(finished, structural) absolute Z for the floor a placeable in ``room_tag`` is on.

    Two planes because two things are measured off them and only one is "AFF": an authored
    mount height and a body's base stand on the FINISHED floor, and the storey ceiling plane
    a ceiling mount hangs from is fixed by the frame above — a thicker carpet eats clear
    height rather than lifting the ceiling.
    """
    if room_tag is None:
        return storey.elevation.meters, storey.elevation.meters
    if room_tag not in cache:
        room = next((r for r in model.rooms if r.tag == room_tag), None)
        cache[room_tag] = ((storey.elevation.meters, storey.elevation.meters) if room is None
                           else (room_finished_floor_elevation(model, room),
                                 room_floor_elevation(model, room)))
    return cache[room_tag]


def _floor_fall(model: ResolvedModel, room_tag: str | None, center: tuple[float, float],
                cache: dict[str, object], slabs: list, frame_hung: bool = False,
                under: list[tuple[float, float]] | None = None) -> float:
    """A falling or dished pour's rise at ``center`` over the room's centroid
    (``floor_fall_at``)."""
    if room_tag is None:
        return 0.0
    if room_tag not in cache:
        cache[room_tag] = next((r for r in model.rooms if r.tag == room_tag), None)
    room = cache[room_tag]
    return 0.0 if room is None else floor_fall_at(model, room, *center, frame_hung=frame_hung,
                                                  under=under, slabs=slabs)


def _stair_walk_top(stair: object, xy: tuple[float, float], above_m: float) -> float | None:
    """The top of ``stair``'s tread or landing over ``xy``, higher than ``above_m``."""
    from typehaus.resolve.framing.footprint import member_footprint

    point = Point(xy)
    tops = []
    for member in stair.members:
        if member.category not in ("tread", "landing"):
            continue
        ring, _, z_hi = member_footprint(member)
        if z_hi > above_m and len(ring) >= 3 and Polygon(ring).covers(point):
            tops.append(z_hi)
    return max(tops) if tops else None


def _soffit_underside(model: ResolvedModel, item: object) -> float | None:
    """The clear underside of the ``Soffit`` a placeable names, if it names one.

    The *clear* underside — inside the lining and the ladder's bottom rail — not the
    finished face of the box: a machine hung in a soffit sits on the framing, not on the
    gypsum. Unnamed, or naming a soffit that does not resolve, gives None and the caller
    falls back to the storey ceiling exactly as before; a dangling ``soffit_ref`` is
    reported by ``mep.duct_soffit_occupancy``, not silently here.
    """
    from typehaus.resolve.framing.soffit import soffit_clear_section

    ref = getattr(item, "soffit_ref", None)
    if not ref:
        return None
    soffit = next((s for s in model.soffits if s.tag == ref), None)
    if soffit is None:
        return None
    section = soffit_clear_section(soffit)
    return soffit.z0_m if section is None else section.z[0]


def resolved_mount_elevation(storey: object, item: object,
                             floor_m: float | None = None,
                             soffit_underside_m: float | None = None,
                             structural_floor_m: float | None = None,
                             ceiling_m: float | None = None) -> float:
    """The one project-frame Z for a placeable — glTF, the UI, and IFC all read this.

    ``Mount`` is the single authoritative height contract: an explicit ``elevation`` is a
    floor-relative height and wins outright, because a ceiling-mounted fixture hung at a
    stated 8' must stay at 8' whatever the storey's default ceiling height is. Only a
    ceiling mount with no stated elevation falls back to hanging off the ceiling plane.

    ``floor_m`` is the plane those heights are measured from: the storey datum by default,
    or (from ``resolve_placeables``) the room's FINISHED floor — subfloor plus covering, and
    tracking a slab filed on another storey (→ resolve/room_floor.py). Callers holding an
    element that is not in a room — a PipeRun, an unplaced device — keep the storey default.

    ``structural_floor_m`` is the same room's floor WITHOUT its covering, and it is what the
    storey ceiling plane is built on. The ceiling is fixed by the frame above: laying a
    thicker carpet spends clear height, it does not lift the joists. Defaults to ``floor_m``,
    which is the right answer for every caller that has only one plane.

    ``soffit_underside_m`` is the *other* plane a ceiling mount can hang from: a device
    installed in a dropped ``Soffit`` box hangs off its clear underside, not the storey
    ceiling plane, the same fix ``resolve/ceiling_over.py`` makes for room height.
    ``resolve_placeables`` passes it whenever the item names a modeled ``Soffit`` through
    ``soffit_ref``. Otherwise it passes ``ceiling_m``, the resolved finished ceiling over the
    item (``ceilings.finished_ceiling_at``); the storey default is the last fallback.
    """
    mount = getattr(item, "mount", None)
    floor = storey.elevation.meters if floor_m is None else floor_m
    structural = floor if structural_floor_m is None else structural_floor_m
    if mount is None:
        return floor
    if mount.elevation is not None:
        return floor + mount.elevation.meters
    if mount.kind.value == "ceiling":
        drop = mount.drop.meters if mount.drop is not None else 0.0
        plane = (soffit_underside_m if soffit_underside_m is not None
                 else ceiling_m if ceiling_m is not None
                 else structural + storey.default_ceiling_height.meters)
        return plane - drop
    return floor


def _body_profile(product_type: object | None, item: object, floor_m: float,
                  mount_elevation_m: float,
                  local_footprint: list[tuple[float, float]]) -> PlaceableBodyProfile:
    """Measure the placeable's solid against the floor it stands on.

    ``resolved_mount_elevation`` gives the *base* of the body, so the band is
    ``[base, base + height]`` — except for a recessed floor mount, whose body drops into the
    floor cavity and whose face lands flush, making the band ``[base - height, base]``. A
    recessed wall mount reaches nothing into the room for the same reason.
    """
    mount = getattr(item, "mount", None)
    mount_kind = mount.kind.value if mount is not None else "floor"
    recessed = bool(getattr(mount, "recessed_into_host_surface", False))
    height = getattr(product_type, "height", None)
    body_height_m = height.meters if height is not None else None
    base_above_floor_m = mount_elevation_m - floor_m
    if recessed and mount_kind == "floor" and body_height_m is not None:
        base_above_floor_m -= body_height_m
    projection_m = None
    if mount_kind == "wall":
        # Local ``-y`` is the room-facing front of every authored placeable footprint
        # (→ library/placeables/_zones), so the local y extent is how far a wall-mounted body
        # reaches off its wall — the dimension A117.1 §307.2 caps.
        projection_m = 0.0 if recessed else _local_depth_extent(local_footprint)
    return PlaceableBodyProfile(base_above_storey_floor_m=base_above_floor_m,
                                body_height_m=body_height_m,
                                horizontal_projection_from_wall_m=projection_m)


def _local_depth_extent(local_footprint: list[tuple[float, float]]) -> float:
    depths = [y for _, y in local_footprint]
    return max(depths) - min(depths) if depths else 0.0


def placed_xy(model: ResolvedModel, element: object) -> tuple[float, float] | None:
    """Plan (x, y) m where a placeable resolved: its wall-face centre when it is attached,
    else its authored point. The one accessor for a placeable's position."""
    objects = model.canvas_objects
    cached = _PLACED.get(id(model))
    if cached is None or cached[0] is not objects or cached[1] != len(objects):
        cached = (objects, len(objects), {obj.uid: obj.position for obj in objects})
        if len(_PLACED) > 8:
            _PLACED.clear()  # a small memo, not a registry of every model ever resolved
        _PLACED[id(model)] = cached
    xy = cached[2].get(getattr(element, "uid", None))
    if xy is not None:
        return xy
    location = getattr(element, "location", None)
    point = getattr(location, "position", None) or getattr(element, "position", None)
    return point.xy_m if point is not None else None


#: id(model) -> (the canvas_objects list indexed, its length, uid -> position).
_PLACED: dict[int, tuple[list, int, dict[str, tuple[float, float]]]] = {}


def _local_footprint(product_type: object | None, item: object) -> list[tuple[float, float]]:
    shape = getattr(product_type, "footprint_shape", None)
    if shape is not None:
        return [point.xy_m for point in shape.points]
    footprint = getattr(product_type, "footprint", getattr(item, "footprint", None))
    if footprint is None:
        return [(-0.225, -0.225), (0.225, -0.225), (0.225, 0.225), (-0.225, 0.225)]
    width, depth = (part.meters for part in footprint)
    return [(-width / 2, -depth / 2), (width / 2, -depth / 2),
            (width / 2, depth / 2), (-width / 2, depth / 2)]


def _is_required(zone: object) -> bool:
    return zone.policy.value == "required"


def _rehinged(product_type: object | None, item: object) -> bool:
    """An appliance hung on the other side from its type's factory hinge (a reversal kit)."""
    side, factory = getattr(item, "door_hinge", None), getattr(product_type, "door_hinge", None)
    return side is not None and factory is not None and side != factory


def _resolved_clearance_zones(product_type: object | None, center: tuple[float, float],
                              rotation: float, active_code_profile: str | None,
                              *, mirrored: bool = False) -> list[tuple[object, Ring]]:
    """Each clearance zone that applies to the active code profile, with its project ring.

    The zone object is kept alongside its geometry so callers can read ``policy`` and
    ``occupant_types`` without re-walking the product type. ``mirrored`` flips local x.
    """
    if product_type is None:
        return []
    flip = -1.0 if mirrored else 1.0
    return [
        (zone, _transformed_polygon([(flip * point.xy_m[0], point.xy_m[1])
                                     for point in zone.footprint.points], center, rotation))
        for zone in getattr(product_type, "clearances", ())
        if zone.code_profile is None or zone.code_profile == active_code_profile
    ]


def _local_y_values(geometry: object, center: tuple[float, float],
                    rotation: float) -> list[float]:
    """Every vertex of ``geometry`` expressed as a depth in the owner's own frame.

    The inverse of the rotation ``_transformed_polygon`` applies, taking only the component
    that matters here: ``+y`` runs toward the object's back (the frame convention documented
    at resolve/mep_sleeves.py). Minimising a linear functional over a polygon is attained at a
    vertex, so reading the coordinates is exact — and ``shapely.get_coordinates`` walks the
    multipart geometry that ``zone − owner footprint`` routinely produces.
    """
    radians = math.radians(rotation)
    cos, sin = math.cos(radians), math.sin(radians)
    return [-(px - center[0]) * sin + (py - center[1]) * cos
            for px, py in get_coordinates(geometry)]


def _mounted_over_the_fixture(item: ResolvedCanvasObject, peer: ResolvedCanvasObject,
                              overlap: object, own_footprint: Polygon,
                              profiles: dict[str, PlaceableBodyProfile]) -> bool:
    """A body hung above a fixture, beside or behind it, takes none of its use space.

    UPC 402.5's 15 in is elbow room for someone SEATED on the fixture and its 24 in is
    standing room in front of it. Both are measured through a person, not up to the ceiling,
    so a body whose lowest edge is above the fixture's own can reduce neither — which is why
    stock over-toilet storage is 24-30 in wide and 8-12 in DEEP and is built without comment.
    The A117.1 protrusion allowance the obstruction test offers instead is an accessibility
    limit, and Minn. R. 1341 does not reach a detached one- or two-family dwelling. A117.1
    §604.3.2 says the same thing positively: grab bars, dispensers, coat hooks and *shelves*
    are permitted to overlap the clearance around a water closet.

    The last condition is what keeps the check honest: a cabinet on the wall someone FACES
    from the fixture is in front of it, is walked into, and still reports.

    ``item.kind == "Fixture"`` is a **proxy**, and an acknowledged one — the obstruction test
    it sits beside promises to be about geometry, never about domain. It is the only axis
    available: ``ResolvedCanvasObject`` carries ``required_clearances`` as bare rings, having
    dropped ``policy``, ``code_profile`` and ``purpose``. The honest model is a
    ``ClearanceZone`` field separating body space from keep-out; scoping to fixtures leaves
    the catalogue's other required zone — ``EQ-T-ESS-BATT``'s separation band, which is about
    heat and fire spread, not use space — graded exactly as before.
    """
    own = profiles.get(item.uid)
    hung = profiles.get(peer.uid)
    if own is None or hung is None:
        return False
    if hung.horizontal_projection_from_wall_m is None:
        return False  # not wall-mounted: it stands on the floor the fixture's user needs
    if own.body_height_m is None:
        return False  # an unknown body is never assumed short enough
    own_top_m = own.base_above_storey_floor_m + own.body_height_m
    if hung.base_above_storey_floor_m < own_top_m - 1e-9:
        return False
    front_m = min(_local_y_values(own_footprint, item.position, item.rotation_degrees))
    return min(_local_y_values(overlap, item.position, item.rotation_degrees)) >= front_m - 1e-9


def _clearance_conflicts(model: ResolvedModel,
                         obstruction_by_uid: dict[str, ClearFloorSpaceObstruction],
                         footprints: dict[str, Polygon],
                         profiles_by_uid: dict[str, PlaceableBodyProfile]) -> list[Finding]:
    """Report use-space encroachments without rejecting the drag that created one.

    A clearance is an occupied planning zone, so compare it against other physical
    footprints rather than their own clearance zones.  That avoids false conflicts
    between two deliberately overlapping advisory envelopes.

    Plan overlap is necessary but not sufficient: the peer's *body* has to stand in the zone's
    clear floor space (→ resolve/placeable_clear_floor_obstruction). That vertical test is
    physics and so applies to required and recommended zones alike.

    Members of one furniture group (→ resolve/placeable_groups) are exempt from each other's
    *recommended* zones: the chairs tucked under a dining table are what its chair-use zone is
    for. A required zone is a code minimum and is never exempted — grouping describes intent,
    not permission.

    Two more things a zone is not. It is not the space its *owner* stands in: a
    ``surround_zone`` is authored as the whole enlarged rectangle, so the owner's own
    footprint is subtracted before comparing, and a pendant hung over the table it lights
    stops reading as an encroachment on that table's chair-use margin. And it does not reach
    through a partition: a zone drawn past a wall into the next room is already stopped by the
    wall, so a peer standing in a different room is not encroaching on it. And a third: a
    zone is not a column of air — a body hung on the wall above a fixture, beside or behind
    it, takes none of that fixture's use space (→ ``_mounted_over_the_fixture``). Nor does a
    battery's zone keep out its own inverter (→ ``storage_pairs``).
    """
    findings: list[Finding] = []
    paired = {e.tag: paired_inverters(model.plan, e) for e in model.plan.all_elements()
              if e.element_kind == "Equipment" and e.kind is EquipmentKind.BATTERY}
    peers_by_key = _obstructing_peers_by_key(model, obstruction_by_uid)
    for item in model.canvas_objects:
        # A list, not a generator: this is re-walked once per zone, and a generator was
        # exhausted by the first one — every zone after an object's first was silently never
        # compared against anything (a bed's second side-access zone, a fridge's swing).
        peers = [peer for peer in peers_by_key[(item.storey, item.room)]
                 if peer.uid != item.uid]
        own_footprint = footprints[item.uid]
        for zones, severity, policy_name in (
            (item.required_clearances, Severity.ERROR, "required"),
            (item.recommended_clearances, Severity.WARN, "recommended"),
        ):
            group_exempt = severity is Severity.WARN and item.placement_group is not None
            over_fixture_exempt = severity is Severity.ERROR and item.kind == "Fixture"
            for zone in zones:
                zone_shape = Polygon(zone)
                if zone_shape.is_valid and own_footprint.is_valid:
                    zone_shape = zone_shape.difference(own_footprint)
                if zone_shape.is_empty or not zone_shape.is_valid:
                    continue
                zone_min_x, zone_min_y, zone_max_x, zone_max_y = zone_shape.bounds
                for peer in peers:
                    if group_exempt and peer.placement_group == item.placement_group:
                        continue
                    if peer.tag in paired.get(item.tag, ()):
                        continue
                    peer_shape = footprints[peer.uid]
                    # Disjoint bounding boxes cannot intersect, so this skips the GEOS call
                    # for the overwhelming majority of pairs without changing any answer.
                    min_x, min_y, max_x, max_y = peer_shape.bounds
                    if (max_x < zone_min_x or min_x > zone_max_x
                            or max_y < zone_min_y or min_y > zone_max_y):
                        continue
                    overlap = zone_shape.intersection(peer_shape)
                    if overlap.area <= 1e-8:
                        continue
                    if over_fixture_exempt and _mounted_over_the_fixture(
                            item, peer, overlap, own_footprint, profiles_by_uid):
                        continue
                    findings.append(Finding(
                        severity=severity,
                        check_id=f"integrity.placeable_{policy_name}_clearance_conflict",
                        message=(f"{policy_name} clearance for {item.tag} conflicts with "
                                 f"physical footprint of {peer.tag}: "
                                 f"{obstruction_by_uid[peer.uid].reason}"),
                        element_tags=(item.tag, peer.tag),
                        code_ref=CLEAR_FLOOR_SPACE_OBSTRUCTION_THRESHOLDS.source,
                        result=Result.FAIL if severity is Severity.ERROR else Result.UNKNOWN,
                    ))
    return findings


def _obstructing_peers_by_key(model: ResolvedModel,
                              obstruction_by_uid: dict[str, ClearFloorSpaceObstruction],
                              ) -> dict[tuple[str, str | None], list[ResolvedCanvasObject]]:
    """Candidate peers for every ``(storey, room)`` an object can occupy, in model order.

    A peer only counts if it stands on the same storey, actually obstructs, and is not
    separated from the object by construction. Rooms are resolved from the wall faces that
    bound them, so two different room tags on one storey mean a partition (or a chase, or a
    stair well) stands between the two bodies: the 18" of side access a bed wants is not
    taken by the wardrobe standing on the *other* side of the bedroom wall, and reporting it
    as taken sends the reader to a room where nothing is wrong. ``None`` on either side means
    the object resolved to no room at all (a porch light, a body standing in a doorway),
    which is not evidence of separation — those still compare.

    All three conditions read only ``(storey, room)``, so the answer is shared by every
    object with that key instead of being recomputed per pair — the per-item filter was
    O(objects^2) with a dict lookup and a predicate call per pair. Self-exclusion is the
    caller's one remaining per-item step. Lists stay in ``model.canvas_objects`` order so the
    findings come out in exactly the order the per-item scan produced them.
    """
    obstructing: dict[str, list[ResolvedCanvasObject]] = {}
    for obj in model.canvas_objects:
        if obstruction_by_uid[obj.uid].obstructs:
            obstructing.setdefault(obj.storey, []).append(obj)
    out: dict[tuple[str, str | None], list[ResolvedCanvasObject]] = {}
    for obj in model.canvas_objects:
        key = (obj.storey, obj.room)
        if key in out:
            continue
        out[key] = [peer for peer in obstructing.get(obj.storey, ())
                    if obj.room is None or peer.room is None or peer.room == obj.room]
    return out


def _door_swing_conflicts(model: ResolvedModel,
                          profiles_by_uid: dict[str, PlaceableBodyProfile],
                          footprints: dict[str, Polygon]) -> list[Finding]:
    """Door leaf sweeps are advisory overlays: flag encroachments without blocking edits.

    The sweep is a plan polygon but a leaf is not infinitely tall: it stops at the head.
    A body whose base sits at or above that head is not in the leaf's way — a recessed can
    at the 9' ceiling plane cannot obstruct a 6'-8" door, and reporting that it does trains
    the reader to skip the whole check.

    Below the head the obstruction test is shared with the clearance zones
    (→ resolve/placeable_clear_floor_obstruction), less its 80" headroom clause: the leaf's
    own top governs, and a tall door or one on a step sweeps higher. A leaf passes over a
    flush floor register and clears a switch plate proud of its own wall by 2"; only a body
    that really stands in the sweep stops the door. The finding says how far the leaf opens.
    """
    findings: list[Finding] = []
    in_the_way = {uid for uid, profile in profiles_by_uid.items()
                  if clear_floor_space_obstruction(profile, grade_headroom=False).obstructs}
    wall_by_tag = {wall.tag: wall for wall in model.walls}
    for opening in model.openings:
        if not opening.swing_clearance:
            continue
        wall = wall_by_tag.get(opening.host_wall)
        if wall is None:
            continue
        leaf_head_m = wall.base_ref_z_m + opening.sill_m + opening.height_m
        leaves = door_leaves(opening, wall, model.plan.library.door_types)
        xs, ys = zip(*(point for leaf in leaves for point in leaf), strict=True)
        swing_min_x, swing_min_y, swing_max_x, swing_max_y = min(xs), min(ys), max(xs), max(ys)
        for item in model.canvas_objects:
            if item.storey != wall.storey or item.z_m >= leaf_head_m - 1e-6:
                continue
            if item.uid not in in_the_way:
                continue
            item_shape = footprints[item.uid]
            min_x, min_y, max_x, max_y = item_shape.bounds
            # Disjoint bounding boxes cannot intersect — a cheap exact prefilter.
            if (max_x < swing_min_x or min_x > swing_max_x
                    or max_y < swing_min_y or min_y > swing_max_y):
                continue
            stops = [stop for leaf in leaves
                     if (stop := leaf_stop_degrees(leaf, item_shape)) is not None]
            if not stops:
                continue
            findings.append(Finding(
                severity=Severity.WARN, check_id="integrity.door_swing_conflict",
                message=f"door swing for {opening.tag} conflicts with physical "
                        f"footprint of {item.tag}: the leaf opens to about "
                        f"{min(stops):.0f} degrees",
                element_tags=(opening.tag, item.tag), result=Result.UNKNOWN,
            ))
    return findings


def _transformed_polygon(points: list[tuple[float, float]], center: tuple[float, float],
                         rotation: float) -> list[tuple[float, float]]:
    radians = math.radians(rotation)
    cos, sin = math.cos(radians), math.sin(radians)
    return [(center[0] + x * cos - y * sin, center[1] + x * sin + y * cos) for x, y in points]


def _degrees(value: object | None) -> float:
    return float(getattr(value, "degrees", 0.0))


def _finding(check_id: str, tag: str, message: str, severity: Severity = Severity.ERROR) -> Finding:
    return advisory(check_id, message, (tag,),
                    Result.FAIL if severity is Severity.ERROR else Result.UNKNOWN,
                    severity=severity)
