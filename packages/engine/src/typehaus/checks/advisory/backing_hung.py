"""Wall-hung bodies that need no backing band: a cabinet on its rail, a hood under a cabinet.

Read by ``advisory.wall_backing_present`` after no band is found behind the body.
"""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from shapely.geometry import Polygon

from typehaus.checks.registry import CheckContext
from typehaus.model.fixture_class import FixtureClass
from typehaus.model.placeable_symbols.symbol_classes import fixture_class
from typehaus.quantities import M_PER_IN
from typehaus.resolve.backing_datum import band_datum_offset_m
from typehaus.resolve.framing.backing_panels import BackingBand
from typehaus.resolve.model import ResolvedWall

#: Categories that prove a wall was actually framed with a stud cavity.
STUD_CATEGORIES = frozenset({"stud", "corner", "king", "jack", "cripple"})
_REACH_M = 1.0 * M_PER_IN
_TOUCH_M = 0.25 * M_PER_IN
_RAIL_DROP_M = 2.0 * M_PER_IN  # the rail's screws, below a frame's top


def rail_support(ctx: CheckContext, body: Any, wall: ResolvedWall,
                 bands: Iterable[BackingBand]) -> str | None:
    """What a suspension rail (a type's ``role="rail"`` part) screws to in ``wall``.

    The rail is one strip through every rail-hung body abutting this one at its height: two
    studs behind that strip hold it, or a band at the rail. One stud alone does not.
    """
    railed = {t.tag for t in ctx.plan.library.furniture_types
              if any(part.role == "rail" for part in t.parts)}
    placed = {obj.uid: obj for obj in ctx.model.canvas_objects
              if obj.type_ref in railed and obj.body_z1_m is not None}
    start = placed.pop(body.uid, None)
    if start is None:
        return None
    top = start.body_z1_m
    run, queue = [], [start]
    while queue:
        item = queue.pop()
        run.append(item)
        for obj in list(placed.values()):
            if (obj.rotation_degrees == item.rotation_degrees
                    and abs(obj.body_z1_m - top) < _TOUCH_M
                    and Polygon(obj.footprint).distance(Polygon(item.footprint)) < _TOUCH_M):
                queue.append(placed.pop(obj.uid))
    (x0, y0), (x1, y1) = wall.axis
    length = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5 or 1.0

    def along(point: tuple[float, float]) -> float:
        return ((point[0] - x0) * (x1 - x0) + (point[1] - y0) * (y1 - y0)) / length

    span = [along(point) for item in run for point in item.footprint]
    studs = sum(1 for m in wall.members if m.category in STUD_CATEGORIES
                and m.z1_m >= top - _REACH_M and min(span) <= along(m.p0) <= max(span))
    if studs >= 2:
        return f"{studs} studs"
    own = [along(point) for point in start.footprint]
    for band in bands:
        low = (wall.base_ref_z_m + band.elevation_m
               + (band_datum_offset_m(ctx.model, wall, band) or 0.0))
        begin = band.start_m or 0.0
        end = length if band.length_m is None else begin + band.length_m
        if (low < top - _RAIL_DROP_M < low + band.height_m + _REACH_M
                and begin <= min(own) + _REACH_M and end >= max(own) - _REACH_M):
            return band.tag
    return None


def cabinet_over(ctx: CheckContext, body: Any, body_type: object) -> str | None:
    """The wall cabinet an under-cabinet hood screws up into: storage right on its top."""
    if fixture_class(body_type) is not FixtureClass.RANGE_HOOD:
        return None
    storage = {t.tag for t in ctx.plan.library.furniture_types if t.storage}
    placed = next((obj for obj in ctx.model.canvas_objects if obj.uid == body.uid), None)
    if placed is None or placed.body_z1_m is None:
        return None
    outline = Polygon(placed.footprint)
    for obj in ctx.model.canvas_objects:
        if (obj.type_ref in storage and obj.storey == placed.storey and obj.body_z0_m is not None
                and abs(obj.body_z0_m - placed.body_z1_m) <= _REACH_M
                and Polygon(obj.footprint).intersection(outline).area >= outline.area / 2):
            return obj.tag
    return None
