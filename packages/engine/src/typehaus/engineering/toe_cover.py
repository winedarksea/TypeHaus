"""Soil over a retaining wall's toe, for the passive term: only what the model shows is there.

The ground in front is read off a surface the house states on the LOW side: a poured floor
over the toe, or a grade station in front of the wall. ``Site.grade`` alone is one level for
both sides of the wall, so it never counts. Whatever is dug out near the toe lowers the
answer: the credit stops at the dug surface, and there is none above the footing's top.
"""

from __future__ import annotations

from shapely.geometry import LineString, Point, Polygon

from typehaus.resolve.orientation import retained_side_sign
from typehaus.resolve.site_earth import (
    DEFAULT_EXCAVATION_REACH_M,
    grade_strip,
    open_excavation_floors,
)
from typehaus.resolve.solid_categories import is_pour_slab

_M_PER_FT = 0.3048
#: How far in front of the toe a grade station still describes the ground over it.
STATION_REACH_FT = 10.0
#: The share of the toe a poured floor must cover to be the surface over it.
_COVERS = 0.95
_BASIN = "rain_garden_media"


def toe_cover_ft(ctx, wall, toe_ft: float, stem_ft: float) -> float:  # type: ignore[no-untyped-def]
    """Depth of soil above the footing's top over the toe, ft; 0 where no surface shows it."""
    resolved = next((w for w in ctx.model.walls if w.tag == wall.tag), None)
    if resolved is None or toe_ft <= 0.0:
        return 0.0
    sign = retained_side_sign(ctx.plan, wall, resolved.storey)
    (x0, y0), (x1, y1) = resolved.axis[:2]
    length = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
    if sign is None or not length:
        return 0.0
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    out = (sign * uy, -sign * ux)          # away from the retained soil
    half = stem_ft / 2.0 * _M_PER_FT

    def strip(reach_ft: float) -> Polygon:
        face = LineString([(x + out[0] * half, y + out[1] * half)
                           for x, y in ((x0, y0), (x1, y1))])
        return grade_strip(face, out, reach_ft * _M_PER_FT)

    toe, front = strip(toe_ft), strip(toe_ft + STATION_REACH_FT)
    near = toe.buffer(DEFAULT_EXCAVATION_REACH_M).intersection(front)
    floors = [(Polygon(s.outline), s.z0_m) for s in ctx.model.solids
              if is_pour_slab(s.category) and len(s.outline) >= 3]
    # A floor's soil starts at its underside.
    shown = [z for ring, z in floors if ring.intersection(toe).area >= _COVERS * toe.area]
    shown += [spot.elevation.meters for spot in ctx.plan.project.site.spot_elevations
              if spot.kind == "grade" and front.covers(Point(spot.position.xy_m))]
    base = wall.bottom_elevation.meters
    retained_top = base + wall.unbalanced_fill.meters
    if not shown or min(shown) >= retained_top:
        return 0.0
    dug = [z for ring, z in floors if ring.intersects(toe)]
    dug += [z for _tag, ring, z in open_excavation_floors(ctx.model) if ring.intersects(near)]
    dug += [well.floor_z_m for well in getattr(ctx.model, "window_wells", ())
            if Polygon(well.outer_ring).intersects(near)]
    dug += [s.z0_m for s in ctx.model.solids
            if s.category == _BASIN and Polygon(s.outline).intersects(near)]
    return max(0.0, (min([*shown, *dug]) - base) / _M_PER_FT)
