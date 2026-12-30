"""Where a garage meets the house: the walls between them, their lining and their garage-side
board (IRC R302.5/R302.6). The check, the wall types and the plan notes all read it here."""

from __future__ import annotations

from shapely.geometry import LineString, Polygon

from typehaus.model.enums import Occupancy
from typehaus.quantities import inch
from typehaus.resolve.model import ResolvedModel, ResolvedRoom, ResolvedWall

# How close two room faces must come before the wall between them is a separating element.
# The resolved faces are interior finish faces, so a shared wall leaves its own thickness
# plus lining between them; 18" clears the thickest assembly in this model without reaching
# across a breezeway.
_SEPARATION_REACH_M = inch(18).meters
_MIN_SHARED_M = inch(36).meters  # a separating wall shares a run, not a corner
_MIN_BAND_OVERLAP_M = 1.0  # storeys a garage stands beside, not above or below
_LINING_HEIGHT_M = 0.3  # a lining stands over this much of the wall it lines
_NOT_DWELLING = (Occupancy.GARAGE.value, Occupancy.UNCONDITIONED.value)


def gypsum_grade(model: ResolvedModel, layer) -> str | None:
    """The gypsum grade of this layer's material, or None if it is not gypsum board.

    Read off ``Material.gypsum_type``, which the material states. Matching on substrings in
    the tag and name would work for a library that spells it "gwb" and break silently for
    one that spells it "board-58" — the same class of mistake as the tag-prefix envelope
    list the energy check had to unwind.
    """
    ref = getattr(layer, "material_ref", None)
    material = next((m for m in model.plan.library.materials if m.tag == ref), None)
    return getattr(material, "gypsum_type", None)


def _storey_band(model: ResolvedModel, tag: str) -> tuple[float, float] | None:
    """``(floor, ceiling)`` of a storey: its datum up to its default ceiling height."""
    storey = next((s for s in model.plan.storeys if s.tag == tag), None)
    if storey is None:
        return None
    height = getattr(storey, "default_ceiling_height", None)
    z0 = storey.elevation.meters
    return z0, z0 + (height.meters if height is not None else 2.4)


def storeys_beside(model: ResolvedModel, a: str, b: str) -> bool:
    """Do two storeys' bands (floor to default ceiling) overlap by a metre or more?"""
    if a == b:
        return True
    ba, bb = _storey_band(model, a), _storey_band(model, b)
    if ba is None or bb is None:
        return False
    return min(ba[1], bb[1]) - max(ba[0], bb[0]) >= _MIN_BAND_OVERLAP_M


def _beside(model: ResolvedModel, garage: ResolvedRoom, room: ResolvedRoom) -> bool:
    """Is ``room`` in the garage's building and storey band (an attached garage drawn on a
    ``level`` storey of its own sits beside the floor it shares a wall with)?"""
    storeys = {s.tag: s for s in model.plan.storeys}
    a, b = storeys.get(garage.storey), storeys.get(room.storey)
    if a is None or b is None or a.building != b.building:
        return False
    return storeys_beside(model, garage.storey, room.storey)


def dwelling_rooms(model: ResolvedModel, garage: ResolvedRoom) -> list:
    """The dwelling rooms beside ``garage``, each with its clear-face polygon."""
    return [(room, Polygon(room.clear_face)) for room in model.rooms
            if room.occupancy not in _NOT_DWELLING
            and _beside(model, garage, room) and len(room.clear_face) >= 3]


def separating_walls(model: ResolvedModel, garage: ResolvedRoom, rooms: list | None = None):
    """``(wall, room)`` for each wall bordering both the garage and a dwelling room for a real
    length: a corner touch is not a separating element. Any storey: a garage's lining wall
    and the house wall it lines are on different storeys."""
    rooms = dwelling_rooms(model, garage) if rooms is None else rooms
    garage_face = Polygon(garage.clear_face)
    storeys = {garage.storey} | {room.storey for room, _ in rooms}
    out = []
    for wall in model.walls:
        if wall.storey not in storeys:
            continue
        axis = LineString(wall.axis)
        reach = wall.thickness_m / 2.0 + _SEPARATION_REACH_M
        if axis.distance(garage_face) > reach:
            continue
        near_garage = axis.intersection(garage_face.buffer(reach))
        for room, face in rooms:
            if near_garage.intersection(face.buffer(reach)).length >= _MIN_SHARED_M:
                out.append((wall, room))
                break
    return out


def room_side_gypsum(model: ResolvedModel, wall: ResolvedWall, room: ResolvedRoom,
                     grade: str | None = None) -> float:
    """Metres of gypsum on ``room``'s face of ``wall``: a layer no farther from the room than
    the wall's axis. ``grade`` counts only that :func:`gypsum_grade`."""
    face = Polygon(room.clear_face)
    axis = LineString(wall.axis).distance(face)
    total = 0.0
    seen: set[str] = set()  # a board cut round an opening is still one board
    for layer in wall.layers:
        if (layer.source_layer_name or layer.name) in seen:
            continue
        if layer.thickness_m <= 0 or len(layer.polygon) < 3:
            continue
        found = gypsum_grade(model, layer)
        if found is None or (grade is not None and found != grade):
            continue
        if Polygon(layer.polygon).distance(face) <= axis + 1e-3:
            total += layer.thickness_m
            seen.add(layer.source_layer_name or layer.name)
    return total


def garage_side_gypsum(model: ResolvedModel, wall: ResolvedWall, garage: ResolvedRoom) -> float:
    """Metres of gypsum on the garage face of ``wall``. Board on the dwelling face is not the
    R302.6 membrane."""
    return room_side_gypsum(model, wall, garage)


def wall_top_m(wall: ResolvedWall) -> float:
    return max(z for z in (wall.z1_m, wall.top_z0_m, wall.top_z1_m) if z is not None)


def is_lining(model: ResolvedModel, wall: ResolvedWall) -> bool:
    assembly = model.plan.library.resolve_assembly(wall.assembly) if wall.assembly else None
    return getattr(assembly, "role", None) == "lining"


def lining_walls(model: ResolvedModel, wall: ResolvedWall) -> list[ResolvedWall]:
    """The lining walls standing against ``wall``: parallel, within a foot, sharing a run
    and a height."""
    a = LineString(wall.axis)
    out = []
    for other in model.walls:
        if other.tag == wall.tag or not is_lining(model, other):
            continue
        b = LineString(other.axis)
        height = min(wall.z1_m, wall_top_m(other)) - max(wall.z0_m, other.z0_m)
        if a.distance(b) <= 0.3 and a.buffer(0.3).intersection(b).length >= _MIN_SHARED_M \
                and height > _LINING_HEIGHT_M:
            out.append(other)
    return out
