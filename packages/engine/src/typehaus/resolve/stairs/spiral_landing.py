"""The authored landing a spiral's kit platform is one corner of, where there is one.

A kit's platform usually bolts to the storey's own floor. It may instead arrive part way up, as
one corner of a larger landing framed in ordinary decks, with another flight going on from it.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

from shapely.geometry import LineString, Polygon

from typehaus.quantities import inch
from typehaus.resolve.overlay import union_all
from typehaus.resolve.walking_surface import (
    FloorSurface,
    deck_owning_opening,
    finish_depth_in,
    own_finish,
    room_finish_at,
)

Point2 = tuple[float, float]
#: A deck this near the platform's edge carries on from it.
_TOUCH_M = inch(1).meters


@dataclass(frozen=True)
class OnwardFlight:
    """A flight climbing off the landing: its first riser's line and the way it climbs."""

    tag: str
    foot: tuple[Point2, Point2]
    climbs: Point2


@dataclass(frozen=True)
class SpiralLanding:
    decks: tuple[FloorSurface, ...]
    shape: Any  # the platform and its decks, one walking surface
    onward: tuple[OnwardFlight, ...]

    @property
    def tags(self) -> tuple[str, ...]:
        return tuple(deck.deck_tag for deck in self.decks)


def _surface(model: Any, floor: Any) -> FloorSurface:
    point = Polygon(floor.deck_outline).representative_point()
    room, ref, depth = room_finish_at(model, floor.storey, (point.x, point.y))
    own = own_finish(model, floor.tag)
    if own is not None:
        ref, depth = own, finish_depth_in(model, own)
    return FloorSurface(floor.tag, floor.deck_top_at(point.x, point.y), room, ref, depth)


def spiral_landing(model: Any, stair: Any) -> SpiralLanding | None:
    """The landing round ``stair``'s platform, or None where it meets the storey's floor."""
    spiral = stair.spiral
    tol, top = stair.riser_height_m / 4, spiral.platform_z1_m

    def level(surface: FloorSurface) -> bool:
        return abs((surface.surface_m if surface.surface_m is not None
                    else surface.deck_top_m) - top) <= tol

    host = deck_owning_opening(model, stair.to_storey, getattr(
        model.plan.by_tag(stair.tag), "floor_opening", None) or "")
    hosts = [f for f in model.floors if host is not None and f.tag == host[0]]
    if any(level(_surface(model, f)) for f in hosts if len(f.deck_outline) >= 3):
        return None
    plate = Polygon(spiral.platform)
    decks, shapes = [], [plate]
    for floor in model.floors:
        if len(floor.deck_outline) < 3 or floor in hosts:
            continue
        shape = Polygon(floor.deck_outline)
        if shape.distance(plate) <= _TOUCH_M and level(surface := _surface(model, floor)):
            decks.append(surface)
            shapes.append(shape)
    if not decks:
        return None
    # A hair of growth joins shapes that only touch.
    whole = union_all([s.buffer(1e-5, join_style=2) for s in shapes])
    return SpiralLanding(tuple(decks), whole, _onward(model, stair, whole, top))


def _onward(model: Any, stair: Any, whole: Any, top: float) -> tuple[OnwardFlight, ...]:
    out = []
    for other in model.stairs:
        if (other.tag == stair.tag or other.base_elevation_m is None
                or abs(other.base_elevation_m - top) > inch(0.5).meters):
            continue
        treads = sorted((m for m in other.members if m.category == "tread" and m.riser_line),
                        key=lambda m: m.z1_m)
        if not treads:
            continue
        a, b = treads[0].riser_line
        if LineString([a, b]).distance(whole) > _TOUCH_M:
            continue
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        run = math.dist(a, b)
        nx, ny = (b[1] - a[1]) / run, -(b[0] - a[0]) / run
        axis = [(treads[0].p0[i] + treads[0].p1[i]) / 2 - mid[i] for i in (0, 1)]
        if axis[0] * nx + axis[1] * ny < 0:
            nx, ny = -nx, -ny
        out.append(OnwardFlight(other.tag, (a, b), (nx, ny)))
    return tuple(out)
