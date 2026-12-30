"""R311.7.6 at a spiral's foot: the floor before the first nosing, and the way in to it.

The landing is as wide as the flight. One that is not square is judged by area, against a
quarter circle of that width; 36" of depth is for a straight run only. What stands in it is
whatever a person would strike below R311.7.10.1's 6'-6": walls, columns, railings, placed
bodies that are not hand-movable, and the kit's own rail and low upper treads.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

from shapely.geometry import LineString, Point, Polygon

from typehaus.checks.code.residential.stair_arrival import _wall_polygon
from typehaus.quantities import inch
from typehaus.resolve.overlay import difference, intersection, union_all
from typehaus.resolve.placeable_clear_floor_obstruction import (
    PlaceableBodyProfile,
    clear_floor_space_obstruction,
)
from typehaus.resolve.railings.parts import RAILING_CATEGORY
from typehaus.resolve.stairs.spiral_geometry import SPIRAL_HEADROOM_M
from typehaus.resolve.walking_surface import surfaces_at

_STEPS = 12  # bisection: a 36" bracket to under 0.01"
_REACH_M = inch(36).meters  # this far past the stair's rim, the climber has left it
_ARC_STEP = math.radians(2)
_EPS_M = 1e-4
_STEP_M = inch(1).meters  # lower than this is floor, not an obstacle


@dataclass(frozen=True)
class SpiralFoot:
    clear_m: float  # the widest round body that gets in, up to 36"
    area_m2: float  # free floor in the quarter turn before the first nosing
    pinched_by: tuple[str, ...]  # what narrows the way or the area, where it is short
    floor: str  # "level" | "missing" (none at some of it) | "unmodelled"


def _sector(spiral: Any, start: float, end: float, radius: float) -> Polygon:
    """The wedge between two turns past the first nosing; negative is before it."""
    (x, y), first = spiral.center, spiral.nosing_angle(1)
    steps = max(1, math.ceil(abs(end - start) / _ARC_STEP))
    angles = [first - spiral.sign * (start + (end - start) * k / steps)
              for k in range(steps + 1)]
    return Polygon([(x, y), *((x + radius * math.cos(a), y + radius * math.sin(a))
                              for a in angles)])


def _own_parts(stair: Any, limit: float) -> tuple[list[Any], list[Any]]:
    """The kit's bodies in the way, and the near treads a climber's middle may not cross."""
    spiral = stair.spiral
    low = max(1, sum(m.category == "winder" and m.z0_m < limit for m in stair.members))
    turn = low * spiral.tread_angle
    ring = _sector(spiral, 0.0, turn, spiral.radius_m)
    d = spiral.rail.diameter_m if spiral.rail is not None else _EPS_M
    solid = [Point(spiral.center).buffer(spiral.inner_radius_m, 64),
             difference(ring, Point(spiral.center).buffer(spiral.radius_m - d, 64))]
    # Treads a quarter turn on cannot be brushed from the first nosing: full obstacles.
    quarter = math.ceil(math.pi / 2 / spiral.tread_angle - 1e-9) * spiral.tread_angle
    if turn > quarter + 1e-9:
        solid.append(_sector(spiral, quarter, turn, spiral.radius_m))
    if spiral.platform_z0_m < limit:
        solid.append(Polygon(spiral.platform))
    return solid, [_sector(spiral, 0.0, min(turn, quarter), spiral.radius_m)]


def _wall_shape(model: Any, wall: Any) -> Any:
    """The wall's plan less each opening a person walks through."""
    hull = _wall_polygon(wall)
    if hull is None:
        return None
    axis = LineString(wall.axis)
    for hole in model.openings:
        if hole.host_wall != wall.tag or not (hole.is_door or hole.seated_passage):
            continue
        ends = [axis.interpolate(max(0.0, hole.center_along_m + s * hole.width_m / 2))
                for s in (-1, 1)]
        hull = difference(hull, LineString(ends).buffer(1.0, cap_style="flat"))
    return hull


def _obstacles(model: Any, stair: Any, reach: Any) -> dict[str, Any]:
    """Tag -> plan shape of each body near the foot between the floor and 6'-6"."""
    base = stair.base_elevation_m
    limit = base + SPIRAL_HEADROOM_M
    out: dict[str, Any] = {}

    def add(tag: str, shape: Any) -> None:
        if shape is not None and not shape.is_empty and shape.intersects(reach):
            out[tag] = union_all([out[tag], shape]) if tag in out else shape

    for wall in model.walls:
        if wall.z0_m < limit and wall.z1_m > base + _STEP_M:
            add(wall.tag, _wall_shape(model, wall))
    for solid in model.solids:
        if (solid.category in ("column", RAILING_CATEGORY) and len(solid.outline) >= 3
                and solid.host_ref != stair.tag
                and solid.z0_m < limit and solid.z1_m > base + _STEP_M):
            add(solid.tag, Polygon(solid.outline).buffer(0))
    movable = {t.tag for t in model.plan.library.furniture_types if t.hand_movable}
    walls = {wall.tag: wall for wall in model.walls}
    for body in model.canvas_objects:
        if len(body.footprint) < 3 or body.type_ref in movable:
            continue
        z0 = body.body_z0_m if body.body_z0_m is not None else body.z_m
        if z0 >= limit or (body.body_z1_m is not None and body.body_z1_m <= base + _STEP_M):
            continue
        shape = Polygon(body.footprint)
        if not shape.intersects(reach):
            continue
        host = walls.get(body.attachment_wall or "")
        hull = _wall_polygon(host) if host is not None else None
        profile = PlaceableBodyProfile(
            z0 - base, None if body.body_z1_m is None else body.body_z1_m - z0,
            None if hull is None else max(Point(p).distance(hull) for p in body.footprint))
        if clear_floor_space_obstruction(profile).obstructs:
            add(body.tag, shape)
    return out


def _widest(spiral: Any, solid: list[Any], treads: list[Any], reach: Any) -> float:
    """The widest round body that crosses the first nosing from open floor, in metres."""
    blocked, near = union_all(solid), union_all(treads)
    first = LineString(spiral.ray(spiral.nosing_angle(1))).buffer(_EPS_M)
    away = Point(spiral.center).buffer(spiral.radius_m + _REACH_M, 64)

    def passes(width: float) -> bool:
        room = difference(difference(reach, blocked.buffer(width / 2, 32)), near)
        return any(part.intersects(first) and difference(part, away).area > 0
                   for part in getattr(room, "geoms", (room,)) if not part.is_empty)

    low, high = 0.0, _REACH_M
    for _ in range(_STEPS):
        mid = (low + high) / 2
        low, high = (mid, high) if passes(mid) else (low, mid)
    return low


def _floor_state(model: Any, stair: Any, free: Any) -> str:
    """Is there floor at the stair's foot everywhere the climber stands?"""
    spiral, base, found = stair.spiral, stair.base_elevation_m, []
    for turn in (15, 45, 75):
        angle = spiral.nosing_angle(1) + spiral.sign * math.radians(turn)
        for f in (0.4, 0.65, 0.9):
            at = (spiral.center[0] + f * spiral.radius_m * math.cos(angle),
                  spiral.center[1] + f * spiral.radius_m * math.sin(angle))
            if free.covers(Point(at)):
                found.append(any(
                    abs((s.surface_m if s.surface_m is not None else s.deck_top_m) - base)
                    <= stair.riser_height_m / 4 for s in surfaces_at(model, at)))
    return "level" if found and all(found) else "missing" if any(found) else "unmodelled"


def measure_foot(model: Any, stair: Any, need_m: float) -> SpiralFoot:
    """The foot of ``stair``, naming what narrows it where it is under ``need_m`` wide."""
    spiral = stair.spiral
    reach = Point(spiral.center).buffer(spiral.radius_m + 2 * _REACH_M, 64)
    bodies = _obstacles(model, stair, reach)
    own, treads = _own_parts(stair, stair.base_elevation_m + SPIRAL_HEADROOM_M)
    quarter = _sector(spiral, -math.pi / 2, 0.0, spiral.radius_m)
    first = LineString(spiral.ray(spiral.nosing_angle(1))).buffer(_EPS_M)

    def measure(skip: str | None = None) -> tuple[float, float, Any]:
        solid = own + [shape for tag, shape in bodies.items() if tag != skip]
        left = difference(quarter, union_all(solid))
        free = max((p for p in getattr(left, "geoms", (left,)) if p.intersects(first)),
                   key=lambda p: p.area, default=Polygon())
        return _widest(spiral, solid, treads, reach), free.area, free

    clear, area, free = measure()
    pinched: tuple[str, ...] = ()
    if clear < need_m or area < quarter_circle(need_m):
        near = [tag for tag, shape in bodies.items()
                if shape.distance(quarter) < need_m
                or intersection(shape, quarter).area > 0]
        eased = [tag for tag in near for wide, more, _ in (measure(tag),)
                 if wide > clear + _EPS_M or more > area + _EPS_M ** 2]
        pinched = tuple(sorted(eased or near))
    return SpiralFoot(clear, area, pinched, _floor_state(model, stair, free))


def quarter_circle(width_m: float) -> float:
    return math.pi / 4 * width_m ** 2
