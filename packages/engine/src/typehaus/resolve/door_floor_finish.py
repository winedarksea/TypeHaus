"""The floor build-up at a door, read from the plan before rooms and floors resolve.

A derived RO height is measured from the opening's base (the wall's sill datum plus its
sill) to the head, and has to clear the FINISHED floor (``resolve/door_sizing``). On a
joisted storey the wall stands on the TOP OF JOISTS, so the build-up is the subfloor sheet
and then the covering; on a slab it is the covering alone. Openings resolve before floors
and rooms, because framing needs their heights, so this reads the plan: the decks standing
at the opening's level (a ``FloorSystem``'s sheet, a ``Slab``'s top), then the covering a
deck states for itself, else an authored finish zone, else the room's field finish, as
``walking_surface.surfaces_at`` reads the resolved model. The room is found by its seed in
the wall-axis face, as ``resolve_rooms`` claims it. An unstated covering depth counts as
zero (``advisory.floor_finish_depth`` reports it); ``integrity.door_floor_finish`` grades
this read against the resolved walking surface. A flight that authors no elevations takes its
two ends from the same read (:meth:`DoorFloorFinish.walking_surface`, ``resolve/stairs/ends``).
"""
from __future__ import annotations

from shapely.geometry import Point, Polygon

from typehaus.resolve.door_sizing import CASED_DOOR_DEFAULTS, DoorSizing, door_sizing

_IN = 0.0254
# A deck counts as the door's floor when its top stands this close to the opening's base:
# a sheet on the joists (3/4"), a cap flush with a covering, not a tub platform or a pad.
_DECK_BELOW_M = 0.01
DECK_ABOVE_M = 0.10


class DoorFloorFinish:
    """Per-resolve cache of storey faces, their rooms and their decks."""

    def __init__(self, plan):
        self._plan = plan
        self._faces: dict[str, list[tuple[Polygon, object | None]]] = {}
        self._decks: dict[str, list[tuple[str, Polygon | None, float, str | None]]] = {}
        self._depths = {material.tag: material for material in plan.library.materials}

    def at_opening(self, wall, center_along_m: float, sill_m: float) -> float:
        """Metres from the opening's base to the finished floor, the higher side; 0 for a
        raised sill."""
        if sill_m > CASED_DOOR_DEFAULTS.raised_sill_m:
            return 0.0
        base = wall.base_ref_z_m + sill_m
        (sx, sy), (ex, ey) = wall.axis
        run = ((ex - sx) ** 2 + (ey - sy) ** 2) ** 0.5 or 1.0
        ux, uy = (ex - sx) / run, (ey - sy) / run
        cx, cy = sx + ux * center_along_m, sy + uy * center_along_m
        reach = wall.thickness_m / 2 + CASED_DOOR_DEFAULTS.room_probe_m
        return max(self._build_up(wall.storey, (cx - uy * side * reach, cy + ux * side * reach),
                                  base) for side in (-1, 1))

    def _build_up(self, storey: str, point: tuple[float, float], base: float) -> float:
        probe = Point(point)
        surfaces = [self._finished(storey, probe, row) for row in self._storey_decks(storey)
                    if self._covers(row, probe) and self._stands_at(row, base)]
        return max(surfaces) - base if surfaces else self._covering_at(storey, probe)

    def walking_surface(self, storey: str, points, deck: str | None = None) -> float | None:
        """The finished plane at the first of ``points`` a floor of ``storey`` stands under: the
        highest of the decks near the storey's elevation, as at a door (decking laid on joists),
        else the nearest deck. ``deck`` names the deck instead (a flight's head is in that deck's
        own hole): the points find its covering, and any decking laid on it."""
        decks = self._storey_decks(storey)
        probes = [Point(point) for point in points]
        own = next((row for row in decks if deck and row[0] == deck), None)
        if own is not None:
            probe = next((p for p in probes if self._room_at(storey, p) is not None),
                         probes[0] if probes else None)
            if probe is None:
                return own[2] + self._depth(own[3])
            return max(self._finished(storey, probe, row) for row in decks if row is own
                       or (self._covers(row, probe) and self._stands_at(row, own[2])))
        datum = self._plan.storey(storey).elevation.meters
        for probe in probes:
            under = [row for row in decks if self._covers(row, probe)]
            if under:
                near = ([row for row in under if self._stands_at(row, datum)]
                        or [min(under, key=lambda row: abs(row[2] - datum))])
                return max(self._finished(storey, probe, row) for row in near)
        return None

    @staticmethod
    def _covers(row, probe: Point) -> bool:
        return row[1] is None or row[1].covers(probe)

    @staticmethod
    def _stands_at(row, base: float) -> bool:
        return base - _DECK_BELOW_M <= row[2] <= base + DECK_ABOVE_M

    def _finished(self, storey: str, probe: Point, row) -> float:
        _tag, _outline, top, own = row
        return top + (self._depth(own) if own else self._covering_at(storey, probe))

    def _room_at(self, storey: str, probe: Point):
        return next((room for face, room in self._storey(storey) if face.covers(probe)), None)

    def _covering_at(self, storey: str, probe: Point) -> float:
        room = self._room_at(storey, probe)
        if room is None:
            return 0.0
        for zone in room.finish_zones:
            outline = Polygon([p.xy_m for p in zone.outline])
            if outline.is_valid and outline.covers(probe):
                return self._depth(zone.material_ref)
        return self._depth(room.floor_finish)

    def _depth(self, ref: str | None) -> float:
        material = self._depths.get(ref) if ref else None
        if material is None or material.finish_thickness_in is None:
            return 0.0
        return material.finish_thickness_in * _IN

    def _storey_decks(self, storey_tag: str):
        """``(tag, outline or None for the whole storey, top, own floor_finish)`` per deck."""
        if storey_tag not in self._decks:
            from typehaus.resolve.envelope import _slab_elevations

            storey = next(s for s in self._plan.storeys if s.tag == storey_tag)
            decks = []
            for element in self._plan.storey_elements(storey_tag):
                if element.element_kind == "FloorSystem":
                    top = (element.top_elevation or storey.elevation).meters
                    if element.subfloor is not None:
                        top += element.subfloor.thickness.meters
                    ring = element.subfloor_outline or element.outline
                elif element.element_kind == "Slab":
                    top = _slab_elevations(element, storey.elevation.meters)[1]
                    ring = element.outline
                else:
                    continue
                outline = Polygon([p.xy_m for p in ring]) if len(ring) >= 3 else None
                if outline is not None and not outline.is_valid:
                    outline = outline.buffer(0)
                decks.append((element.tag, outline, top,
                              getattr(element, "floor_finish", None)))
            self._decks[storey_tag] = decks
        return self._decks[storey_tag]

    def _storey(self, storey: str):
        if storey not in self._faces:
            from typehaus.resolve.rooms import _storey_faces

            rooms = [e for e in self._plan.storey_elements(storey) if e.element_kind == "Room"]
            faces = []
            for face in _storey_faces(self._plan, storey):
                room = next((r for r in rooms if face.contains(Point(r.seed.xy_m))), None)
                faces.append((face, room))
            self._faces[storey] = faces
        return self._faces[storey]


def size_door(plan, el, wall, standard, finishes: DoorFloorFinish, sill_m: float,
              center_of) -> DoorSizing | None:
    """``door_sizing`` for a typed ``Door``; None for anything else. ``center_of(width)``
    places the opening along its wall."""
    from typehaus.hardware.catalog import pocket_frame_kit
    from typehaus.model.enums import DoorOperation
    from typehaus.resolve.framing.tables import pocket_wall_is_deep

    if el.element_kind != "Door":
        return None
    door_type = next((x for x in plan.library.door_types if x.tag == el.type_ref), None)
    if door_type is None:
        return None
    kit = None
    if door_type.operation == DoorOperation.POCKET and door_type.pocket_frame:
        # A family with no kit at this width raises in the takeoff; frame it at 2W + 1".
        try:
            kit = pocket_frame_kit(door_type.pocket_frame, round(door_type.width.inches),
                                   pocket_wall_is_deep(getattr(wall, "layers", ())), plan=plan)
        except LookupError:
            kit = None
    # The finish is probed at the opening's centre, which needs its width; the width never
    # depends on the finish.
    probe = door_sizing(el, door_type, standard, kit, 0.0)
    finish = finishes.at_opening(wall, center_of(probe.passage_w_m), sill_m)
    return door_sizing(el, door_type, standard, kit, finish, _finish_depth(wall))


def _finish_depth(wall) -> float | None:
    """The host's depth between its two outermost faces: what a jamb spans."""
    from typehaus.resolve.geometry_door_products import finish_faces

    faces = finish_faces(wall) if getattr(wall, "layers", None) else None
    return faces[1] - faces[0] if faces is not None else None
