"""Fixture setout on the enlarged bath plans (I2-005/006): what the plumber sets out from.

Per drained fixture, read off the resolved model, not a table. The drain is the one the house
authors (``drain_position``), else the type's DRAIN port; with neither it is an open item
(:func:`open_setouts`), never a guess. A drain in the floor runs to a finished wall both ways (the
one behind it is the rough-in); a basin's centerline runs to the nearer finished wall. A water
closet adds the nearest obstruction beside it (UPC 402.5), and a water closet or lav the clear
floor in front. A towel bar or a paper holder is not an obstruction.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from shapely.geometry import LineString, Point, Polygon

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.scene import ArchDimension, NamedPoint
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.overlay import union_all
from typehaus.takeoff.stone_pieces import inches_text

_KINDS = frozenset({"Fixture", "Appliance", "Furniture"})
#: Below this plan area (m², ~72 sq in) a wall-hung piece is an accessory, not an obstruction.
_MIN_OBSTACLE_M2 = 72 * M_PER_IN**2
_RAY_M = 8.0
_MIN_STRING_M = 1.0 * M_PER_IN
#: Past these an obstruction and the front clear are a room width, not a setout.
_SIDE_M = 24 * M_PER_IN
_FRONT_M = 48 * M_PER_IN
#: How far past its own body a drain's back wall may stand and still be its rough-in wall.
_BACK_SLACK_M = 3.0 * M_PER_IN
_CLEAR_STEP_IN = 0.5
NOMINAL = "*"                #: marks a drain to confirm on the fixture bought
_DRAIN_STRINGS = ("back", "side", "x", "y")
_FINISH_IN = 6.0             #: the most finish a wall wears over its studs
_WING_M = 2.5 * M_PER_IN      #: a wall thinner than this in a room is its finish, not a wing


@dataclass(frozen=True)
class Drain:
    """A drained fixture's own point, meters; ``at`` is ``None`` where nothing gives it."""

    item: object                     #: the canvas object
    kind: object                     #: its type
    at: tuple[float, float] | None
    in_floor: bool = False           #: down through the floor under the body, not into a wall

    @property
    def water_closet(self) -> bool:
        from typehaus.model import Service

        return not self.kind.basin and Service.WATER_COLD in self.kind.needs \
            and Service.WATER_HOT not in self.kind.needs

    @property
    def nominal(self) -> bool:
        """Its type gives it as approximate, whatever product is chosen."""
        port = drain_port(self.kind)
        return port is not None and not port.is_exact()

    @property
    def star(self) -> str:
        return NOMINAL if self.nominal else ""


def drain_port(kind):
    from typehaus.model import Service

    return next((p for p in getattr(kind, "ports", ()) if p.service is Service.DRAIN), None)


def drains(model: ResolvedModel, rooms) -> list[Drain]:
    """One a fixture of ``rooms`` that needs a drain."""
    from typehaus.model import Service
    from typehaus.resolve.mep_sleeves import placed_port_point

    types = {t.tag: t for t in model.plan.library.fixture_types}
    out = []
    for item in model.canvas_objects:
        kind = types.get(item.type_ref or "")
        if item.kind != "Fixture" or item.room not in rooms or kind is None \
                or Service.DRAIN not in kind.needs or len(item.footprint) < 3:
            continue
        authored = getattr(model.plan.by_tag(item.tag), "drain_position", None)
        port, at = drain_port(kind), None
        if authored is not None:
            at = authored.xy_m
        elif port is not None and (point := placed_port_point(model, item.tag, port)):
            at = point[:2]
        # Under the body, not on its face or in the wall behind it (a carrier's waste), and
        # down: a basin's only where its port says so.
        way = port.direction if port is not None else None
        down = not kind.basin if way is None else way[2] < -0.5
        in_floor = at is not None and down and Polygon(item.footprint).buffer(
            -M_PER_IN).contains(Point(at))
        out.append(Drain(item, kind, at, in_floor))
    return out


def open_setouts(model: ResolvedModel, rooms) -> list[str]:
    """What the sheet leaves open: ``Bath 1 toilet: flange location not set.``"""
    from typehaus.emit.draw.view_titles import rooms_named

    named = {r.tag: r.name for r in model.plan.elements_of_kind("Room") if r.name}
    out: dict[str, None] = {}
    for drain in drains(model, rooms):
        if drain.at is None:
            room = rooms_named((drain.item.room,), named)
            what, part = (("toilet", "flange") if drain.water_closet
                          else (drain.kind.name.lower(), "drain"))
            out[f"{room[:1].upper()}{room[1:]} {what}: {part} location not set."] = None
    return list(out)


def setout_nodes(model: ResolvedModel, rooms: tuple[str, ...]) -> list[ArchDimension]:
    from typehaus.model import Service

    faces = {room.tag: Polygon(room.clear_face) for room in model.rooms
             if room.tag in rooms and room.clear_face and len(room.clear_face) >= 3}
    bounds = {tag: _finished(model, tag, face) for tag, face in faces.items()}
    placed = [obj for obj in model.canvas_objects
              if obj.room in faces and obj.kind in _KINDS and len(obj.footprint) >= 3]
    out: list[ArchDimension] = []
    clears: dict[str, set[str | None]] = {}
    for drain in drains(model, faces):
        fixture = drain.item
        walls = bounds[fixture.room]
        theta = math.radians(fixture.rotation_degrees or 0.0)
        if abs(math.sin(2 * theta)) > 1e-3:   # turned off square: its drain, off the walls
            if drain.in_floor:
                for name, way in (("x", (1.0, 0.0)), ("y", (0.0, 1.0))):
                    out += _nearer(drain.at, way, walls, f"{fixture.tag}-{name}", drain.star)
            continue
        back = (-math.sin(theta), math.cos(theta))
        side = (math.cos(theta), math.sin(theta))
        body = Polygon(fixture.footprint)
        # The footprint is centred on ``position`` (the symbol frame), so it reaches as far
        # forward as back.
        reach = max((p[0] - fixture.position[0]) * back[0]
                    + (p[1] - fixture.position[1]) * back[1] for p in fixture.footprint)
        origin = drain.at if drain.in_floor else tuple(fixture.position)
        if drain.at is not None and not drain.in_floor:   # a wall outlet: its own station
            off = ((drain.at[0] - origin[0]) * side[0] + (drain.at[1] - origin[1]) * side[1])
            origin = (origin[0] + off * side[0], origin[1] + off * side[1])
        if drain.in_floor:
            aft = ((origin[0] - fixture.position[0]) * back[0]
                   + (origin[1] - fixture.position[1]) * back[1])
            out += (_string(origin, back, walls, [], f"{fixture.tag}-back",   # a wall it is against
                            limit=reach - aft + _BACK_SLACK_M, star=drain.star)
                    or _nearer(origin, back, walls, f"{fixture.tag}-back", drain.star))
        elif not (drain.kind.basin or drain.at is not None):
            continue   # nothing to measure from: an open item
        out += _nearer(origin, side, walls, f"{fixture.tag}-side", drain.star)
        obstacles = [Polygon(obj.footprint) for obj in placed
                     if obj.room == fixture.room and obj.tag != fixture.tag
                     and not Polygon(obj.footprint).intersection(body).area > 1e-6  # its filler
                     and (obj.kind != "Furniture" or (_same_band(obj, fixture) and Polygon(
                         obj.footprint).area >= _MIN_OBSTACLE_M2))
                     and not Polygon(obj.footprint).buffer(1e-4).contains(Point(origin))]
        if drain.water_closet:
            # Halfway to the front, clear of the strings that leave the flange.
            start = tuple(o - 0.6 * reach * b for o, b in zip(fixture.position, back, strict=True))
            beside = [_string(start, (sign * side[0], sign * side[1]), walls, obstacles,
                              f"{fixture.tag}-beside{int(sign)}", limit=_SIDE_M)
                      for sign in (1.0, -1.0)]
            seen = {d.text.rstrip(NOMINAL) for d in out
                    if d.ends[0].name.startswith(f"{fixture.tag}-side")}
            nearest = min((d for found in beside for d in found), key=_length, default=None)
            out += [nearest] if nearest is not None and nearest.text not in seen else []
        elif Service.WATER_HOT in drain.kind.needs and not drain.kind.basin:
            continue  # a tub or shower: its front clear is no setout
        front = (fixture.position[0] - back[0] * reach, fixture.position[1] - back[1] * reach)
        clear = _string(front, (-back[0], -back[1]), walls, obstacles,
                        f"{fixture.tag}-front", clear=True, limit=_FRONT_M)
        # Two fixtures facing across one clear floor print it once.
        room_clears = clears.setdefault(fixture.room, set())
        out += [d for d in clear if d.text not in room_clears]
        room_clears.update(d.text for d in clear)
    return out


def stud_setouts(model: ResolvedModel, rooms) -> dict[str, str]:
    """``N 18 5/8", E 18 1/2"``: each drain's strings carried on to the framing or concrete
    behind the finish, which is all there is on the day the pipe goes in."""
    storeys = {room.storey for room in model.rooms if room.tag in rooms}
    cores = [Polygon([to_in(p) for p in layer.polygon]).buffer(0)
             for wall in model.walls if wall.storey in storeys for layer in wall.layers
             if layer.function == "structure" and not layer.is_cavity and len(layer.polygon) >= 3]
    found: dict[str, dict[str, str]] = {}
    for node in setout_nodes(model, tuple(rooms)):
        tag, _dash, what = node.ends[0].name.removesuffix("-0").rpartition("-")
        if what not in _DRAIN_STRINGS:
            continue
        (x0, y0), (x1, y1) = node.p0, node.p1
        length = math.dist(node.p0, node.p1)
        dx, dy = (x1 - x0) / length, (y1 - y0) / length
        beyond = LineString([(x1 - 0.1 * dx, y1 - 0.1 * dy),
                             (x1 + _FINISH_IN * dx, y1 + _FINISH_IN * dy)])
        hits = [Point(node.p0).distance(cut) for core in cores
                if not (cut := beyond.intersection(core)).is_empty]
        if hits:
            way = ("E" if dx > 0 else "W") if abs(dx) > abs(dy) else ("N" if dy > 0 else "S")
            found.setdefault(tag, {})[way] = (
                f"{way} {inches_text(round(min(hits) * 8) / 8)}"
                + (NOMINAL if (node.text or "").endswith(NOMINAL) else ""))
    return {tag: ", ".join(ways[way] for way in "NESW" if way in ways)
            for tag, ways in found.items()}


def _finished(model: ResolvedModel, tag: str, face: Polygon):
    """The room's finished faces, those of a wall that stands in it (a shower's wing) too."""
    storey = next(room.storey for room in model.rooms if room.tag == tag)
    inside = [union_all([Polygon(layer.polygon).buffer(0) for layer in wall.layers
                         if len(layer.polygon) >= 3])
              for wall in model.walls if wall.storey == storey]
    inside = [shape for shape in inside
              if not shape.intersection(face).buffer(-_WING_M / 2.0).is_empty]
    return (face.difference(union_all(inside)) if inside else face).boundary


def _nearer(start, way, walls, key: str, star: str = "") -> list[ArchDimension]:
    """The string to the nearer finished wall, fore or aft of ``start`` along ``way``."""
    found = [_string(start, (sign * way[0], sign * way[1]), walls, [], key, star=star)
             for sign in (1.0, -1.0)]
    return min((f for f in found if f), key=lambda f: _length(f[0]), default=[])


def _length(dimension: ArchDimension) -> float:
    return math.dist(dimension.p0, dimension.p1) * M_PER_IN


def _same_band(obj, fixture) -> bool:
    if None in (obj.body_z0_m, obj.body_z1_m, fixture.body_z0_m, fixture.body_z1_m):
        return True
    return obj.body_z0_m < fixture.body_z1_m - 1e-6 and obj.body_z1_m > fixture.body_z0_m + 1e-6


def _string(start, direction, walls, obstacles, key: str, clear: bool = False,
            limit: float = _RAY_M, star: str = "") -> list[ArchDimension]:
    """One string from ``start`` to the first face along ``direction``; none if it is
    shorter than an inch (the fixture is against that face)."""
    ray = LineString([start, (start[0] + direction[0] * _RAY_M,
                              start[1] + direction[1] * _RAY_M)])
    hits = [_nearest(start, ray.intersection(edge)) for edge in
            (walls, *(item.exterior for item in obstacles))]
    hits = [hit for hit in hits if hit is not None and hit[0] > 1e-6]
    if not hits:
        return []
    distance, end = min(hits)
    if distance < _MIN_STRING_M or distance > limit:
        return []
    p0, p1 = to_in(start), to_in(end)
    # Inches, the way a rough-in is read (12", 15"), and short enough for a 15" string. Clear
    # floor is stated as no more than there is.
    inches = distance / M_PER_IN
    text = (inches_text(math.floor(inches / _CLEAR_STEP_IN + 0.02) * _CLEAR_STEP_IN) + " CLR"
            if clear else inches_text(round(inches * 8) / 8) + star)
    return [ArchDimension(ends=(NamedPoint(xy=p0, name=f"{key}-0"),
                                NamedPoint(xy=p1, name=f"{key}-1")),
                          p0=p0, p1=p1, offset=0.0, text=text)]


def _nearest(start, geometry):
    if geometry.is_empty:
        return None
    points = [geometry] if geometry.geom_type == "Point" else [
        Point(c) for part in getattr(geometry, "geoms", [geometry]) for c in part.coords]
    points = [p for p in points if p.distance(Point(start)) > 1e-6]  # a face run along
    if not points:
        return None
    best = min(points, key=lambda p: p.distance(Point(start)))
    return best.distance(Point(start)), (best.x, best.y)
