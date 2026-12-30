"""What the interior trim pass needs to know before it lays a board (→ interior_trim.py).

Three questions shared by the base and the casing: which ``TrimStandard`` (one, or an
error), which rooms take trim at all, and whether a wall face is a finish face.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from typehaus.findings import Finding, element_error
from typehaus.model.enums import DoorOperation, LayerFunction
from typehaus.model.millwork import TrimStandard
from typehaus.model.plan import PlanModel
from typehaus.resolve.model import ResolvedModel, ResolvedRoom, ResolvedWall

# How far into a wall the face test probes: inside any finish layer, short of the next.
_FACE_PROBE_M = 0.002


@dataclass(frozen=True)
class TrimScope:
    standard: TrimStandard
    materials: dict
    door_types: dict
    rooms: dict[str, ResolvedRoom]  # the rooms that take trim, by tag
    # Wall bodies and floor planes, each computed once for the whole pass.
    _cache: dict = field(default_factory=dict, compare=False, repr=False)

    def body(self, wall: ResolvedWall):
        from typehaus.resolve.wall_faces import wall_body

        key = ("body", wall.tag)
        if key not in self._cache:
            self._cache[key] = wall_body(wall, wall.z0_m, wall.z1_m)
        return self._cache[key]

    def floors(self, model: ResolvedModel, room: ResolvedRoom) -> tuple[float, float]:
        """``(finished, structural)`` floor elevations of ``room``."""
        from typehaus.resolve.room_floor import (
            room_finished_floor_elevation,
            room_floor_elevation,
        )

        key = ("floor", room.tag)
        if key not in self._cache:
            self._cache[key] = (room_finished_floor_elevation(model, room),
                                room_floor_elevation(model, room))
        return self._cache[key]

    def fixed_footprints(self, plan, model: ResolvedModel, storey: str) -> list:
        """``(tag, plan polygon, z0, z1)`` of the fixed things trim stops at, on ``storey``
        (``placeable_fixity.is_fixed``). The caller tests the body's height against the board
        it is laying."""
        from shapely.geometry import Polygon

        from typehaus.resolve.placeable_fixity import fixity_types, is_fixed

        key = ("fixed", storey)
        if key in self._cache:
            return self._cache[key]
        types = fixity_types(plan)
        out = []
        for item in model.canvas_objects:
            if item.storey != storey or len(item.footprint) < 3 or not is_fixed(item, types):
                continue
            footprint = Polygon(item.footprint)
            if not footprint.is_valid or footprint.is_empty:
                continue
            z0 = item.body_z0_m if item.body_z0_m is not None else item.z_m
            z1 = item.body_z1_m if item.body_z1_m is not None else float("inf")
            out.append((item.tag, footprint, z0, z1))
        self._cache[key] = out
        return out

    def casing_half_width(self, opening, room: str | None = None) -> float | None:
        """Half the width a door takes out of a wall face on a side it is cased.

        ``None`` for a door that takes no applied casing, whose base break is then the
        rough opening (trimless) or the factory frame (a bookcase door), per
        :func:`base_break_half_width`.
        """
        if opening.kind != "door":
            return None
        door_type = self.door_types.get(opening.type_ref or "")
        if not cased(door_type) or self.standard.is_uncased(opening.tag, room):
            return None
        inner, _head = casing_edges(opening, door_type, self.standard)
        return inner + self.standard.casing_width_for(room, opening.tag).meters

    def base_break_half_width(self, opening, room: str | None = None, *,
                              swing_face: bool = False) -> float | None:
        """Half the base break at a door; ``None`` where the base runs under it (a hatch).
        ``swing_face``: this face carries an access door's flange, which laps the RO."""
        frame = opening.access_frame if swing_face else None
        lap = (frame.overall.height.meters - opening.height_m) / 2.0 if frame else 0.0
        if opening.sill_m - lap >= self.standard.base_height.meters:
            return None
        if frame:
            return frame.overall.width.meters / 2.0
        half = self.casing_half_width(opening, room)
        return opening.width_m / 2.0 if half is None else half


def cased(door_type) -> bool:
    """Whether a door takes applied casing: not trimless, overhead or self-framed."""
    if door_type is None:
        return True
    return not (door_type.trimless or door_type.access_frame is not None
                or door_type.operation == DoorOperation.OVERHEAD)


def casing_edges(opening, door_type, standard: TrimStandard) -> tuple[float, float]:
    """``(inner edge from the opening centre, head bottom above the sill)`` of its casing.

    A site-hung door's casing stands ``jamb_allowance - reveal`` inside the rough opening. A
    bookcase door's laps its face frame by the product's ``casing_lap`` instead, and its head
    rise is above the finished floor the unit stands on.
    """
    product = getattr(door_type, "bookcase_door", None)
    if product is not None:
        lap = product.casing_lap.meters
        return product.body_width.meters / 2.0 - lap, product.body_height.meters - lap
    step = standard.jamb_allowance.meters - standard.reveal.meters
    return opening.width_m / 2.0 - step, opening.height_m - step


def cased_side(door_type, side: int) -> bool:
    """Whether the wall face at ``side`` (+1 = +normal) takes casing: a bookcase only its own."""
    product = getattr(door_type, "bookcase_door", None)
    if product is None:
        return True
    return side == (-1 if product.mounting_face == "negative_normal" else 1)


def trim_scope(plan: PlanModel, model: ResolvedModel) -> tuple[TrimScope | None, list[Finding]]:
    """The house's trim scope, or None (no standard, two standards, or a bad ref)."""
    standard = plan.standard(TrimStandard)
    if standard is None:
        return None, []
    materials = {material.tag: material for material in plan.library.materials}
    missing = [ref for ref in standard.material_refs() if ref not in materials]
    if missing:
        return None, [element_error(
            "integrity.trim_standard",
            f"trim standard {standard.tag} names no material {missing[0]!r}",
            standard.tag)]
    room_tags = {r.tag for r in model.rooms}
    findings = [element_error(
        "integrity.trim_standard",
        f"trim standard {standard.tag} {verb} {tag!r}, which is not a room", standard.tag)
        for verb, tags in (("excludes", standard.excluded_rooms),
                           ("trims", tuple(
                               t for o in standard.room_trims for t in o.rooms)))
        for tag in tags if tag not in room_tags]
    stair_tags = {stair.tag for stair in model.stairs}
    findings += [element_error(
        "integrity.trim_standard",
        f"trim standard {standard.tag} skirts stair {tag!r}, which is not a stair", standard.tag)
        for tag in (standard.stair_skirt.stair_refs if standard.stair_skirt else ())
        if tag not in stair_tags]
    opening_tags = {o.tag for o in model.openings}
    findings += [element_error(
        "integrity.trim_standard",
        f"trim standard {standard.tag} cases door {door!r}, which is not an opening",
        standard.tag)
        for door in (*(d for accent in standard.door_trims for d in accent.doors),
                     *standard.uncased_doors, *(d for d, _room in standard.uncased_faces))
        if door not in opening_tags]
    findings += [element_error(
        "integrity.trim_standard",
        f"trim standard {standard.tag} cases a face in {room!r}, which is not a room",
        standard.tag)
        for room in (*(accent.room for accent in standard.door_trims),
                     *(room for _door, room in standard.uncased_faces))
        if room is not None and room not in room_tags]
    excluded = set(standard.excluded_rooms)
    rooms = {room.tag: room for room in model.rooms
             if room.conditioned and room.floor_finish and room.tag not in excluded
             and len(room.clear_face) >= 3}
    return TrimScope(standard=standard, materials=materials,
                     door_types={dt.tag: dt for dt in plan.library.door_types},
                     rooms=rooms), findings


def base_kind(scope: TrimScope, room: ResolvedRoom) -> str:
    """``trim`` / ``tile`` / ``integral_cove`` / ``resilient_base`` / ``none``, off the floor."""
    material = scope.materials.get(room.floor_finish or "")
    detail = getattr(material, "base_detail", None)
    return detail or "trim"


def base_height(scope: TrimScope, room: ResolvedRoom) -> float:
    """The base's height in this room: the floor's ``Material.base_height``, else the board's."""
    material = scope.materials.get(room.floor_finish or "")
    return (getattr(material, "base_height", None) or scope.standard.base_height).meters


def face_function(wall: ResolvedWall, point: tuple[float, float],
                  into_wall: tuple[float, float], z0: float, z1: float) -> str | None:
    """The layer function at ``wall``'s face at ``point``, over the band ``z0..z1``.

    ``into_wall`` is a unit vector pointing from the room into the wall. ``None`` for a
    layerless wall (→ :func:`face_layer`).
    """
    layer = face_layer(wall, point, into_wall, z0, z1)
    return None if layer is None else layer.function


def face_layer(wall: ResolvedWall, point: tuple[float, float],
               into_wall: tuple[float, float], z0: float, z1: float, skip=None):
    """The layer at ``wall``'s face at ``point`` over ``z0..z1``, ignoring ``skip(layer)``.

    The layer whose polygon holds a point just behind the face is the face; failing that (a
    face exactly on a polygon edge), the nearest.
    """
    from shapely.geometry import Point, Polygon

    probe = Point(point[0] + into_wall[0] * _FACE_PROBE_M,
                  point[1] + into_wall[1] * _FACE_PROBE_M)
    best, best_d = None, float("inf")
    for layer in getattr(wall, "layers", ()):
        if layer.is_cavity or len(layer.polygon) < 3 or (skip is not None and skip(layer)):
            continue
        b0, b1 = layer.band(wall)
        if b1 <= z0 or b0 >= z1:
            continue
        polygon = Polygon(layer.polygon)
        if polygon.covers(probe):
            return layer
        distance = polygon.distance(probe)
        if distance < best_d:
            best, best_d = layer, distance
    return best


def face_is_gypsum(wall: ResolvedWall, point: tuple[float, float],
                   into_wall: tuple[float, float], z0: float, z1: float, materials: dict) -> bool:
    """Whether the board behind any coating at ``point`` is gypsum (``Material.gypsum_type``).

    Coatings are skipped rather than stepped through, so a zero-depth coat reads the same.
    """
    layer = face_layer(wall, point, into_wall, z0, z1, skip=lambda candidate: getattr(
        materials.get(candidate.material_ref), "coating", False))
    material = materials.get(layer.material_ref) if layer is not None else None
    return getattr(material, "gypsum_type", None) is not None


def is_finish(function: str | None) -> bool:
    return function == LayerFunction.FINISH.value
