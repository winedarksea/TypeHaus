"""A smaller deck standing inside a stair well at the well's own level.

The framing solver opens rectangles only, so an L-shaped well is a rectangle with a second
``FloorSystem`` filling one corner. Where that deck meets the well's edge the floor carries
on; the deck's own edges over the hole are the open sides instead.
"""

from __future__ import annotations

from typing import Any

from shapely.geometry import LineString, Point, Polygon

from typehaus.quantities import inch
from typehaus.resolve.overlay import difference, intersection, union_all

_LEVEL_M = inch(1).meters
_INSET_M = inch(1).meters

Point2 = tuple[float, float]


def without_voids(ring: Any, voids: Any) -> Any:
    """A deck's plan less the holes a foot falls into."""
    shape = Polygon(ring)
    return difference(shape, union_all([Polygon(v) for v in voids])) if voids else shape


def decks_inside(model: Any, host_tag: str, well: Polygon, surface: float) -> list[Any]:
    """``(tag, deck polygon)`` of every other floor filling part of ``well`` at its level."""
    out = []
    for floor in model.floors:
        if floor.tag == host_tag or not floor.deck_outline or len(floor.deck_outline) < 3:
            continue
        deck = Polygon(floor.deck_outline, [list(v) for v in floor.open_voids])
        inside = intersection(deck, well)
        if inside.area <= _INSET_M ** 2:
            continue
        c = inside.representative_point()
        if abs(floor.deck_top_at(c.x, c.y) - surface) <= _LEVEL_M:
            out.append((floor.tag, deck))
    return out


def carried_intervals(decks: list[Any], well: Polygon, p0: Point2,
                      p1: Point2) -> list[tuple[float, float]]:
    """Stations along the well edge ``p0``-``p1`` where an inner deck meets it."""
    edge = LineString([p0, p1])
    just_inside = intersection(edge.buffer(_INSET_M, cap_style="flat"), well)
    out = []
    for _tag, deck in decks:
        meet = intersection(deck, just_inside)
        if meet.is_empty or meet.area < _INSET_M ** 2:
            continue
        for part in getattr(meet, "geoms", (meet,)):
            if isinstance(part, Polygon):  # one per contact: a notch between two stays open
                stations = [edge.project(Point(xy)) for xy in part.exterior.coords]
                out.append((min(stations), max(stations)))
    return out


def inner_edges(decks: list[Any], well: Polygon) -> list[tuple[str, Point2, Point2]]:
    """Each inner deck's edges that stand over the hole rather than against its rim."""
    hole = well.buffer(-_INSET_M)
    out = []
    for tag, deck in decks:
        ring = list(deck.exterior.coords)
        for a, b in zip(ring, ring[1:], strict=False):
            piece = intersection(LineString([a, b]), hole)
            if piece.length > _INSET_M:
                x0, y0, x1, y1 = *piece.coords[0], *piece.coords[-1]
                out.append((tag, (x0, y0), (x1, y1)))
    return out
