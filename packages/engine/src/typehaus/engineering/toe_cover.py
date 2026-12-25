"""Soil over a retaining wall's toe, for the passive term: only what the model shows is there.

The ground in front is read off a surface the house states on the LOW side: a slab on grade
over the toe with nothing modelled below it, or a grade station in front of the wall.
``Site.grade`` alone is one level for both sides of the wall, so it never counts. Whatever is
dug out near the toe lowers the answer: the credit stops at the dug surface, and there is none
above the footing's top.
"""

from __future__ import annotations

from shapely.geometry import LineString, Point, Polygon

from typehaus.resolve.ground_slabs import slabs_on_grade
from typehaus.resolve.orientation import retained_side_sign
from typehaus.resolve.room_lookup import axis_ring
from typehaus.resolve.site_earth import (
    DEFAULT_EXCAVATION_REACH_M,
    grade_strip,
    open_excavation_floors,
)
from typehaus.resolve.site_surface import ground_surface
from typehaus.resolve.solid_categories import is_pour_slab

_M_PER_FT = 0.3048
#: How far in front of the toe a grade station still describes the ground over it.
STATION_REACH_FT = 10.0
#: The share of the toe a poured floor must cover to be the surface over it.
_COVERS = 0.95
#: A slab standing more than this (m, 6") off what is under it is not on the ground.
_LOWER_M = 0.1524
_BASIN = "rain_garden_media"


def _on_the_ground(ctx, slab, toe: Polygon) -> bool:  # type: ignore[no-untyped-def]
    """Nothing lower is modelled under ``slab`` over the toe: no room, deck, pour or lower
    ground, and no post stands under the slab."""
    model, ring, under = ctx.model, Polygon(slab.outline), slab.z0_m
    elevation = {s.tag: s.elevation.meters for s in ctx.plan.storeys}
    below = [Polygon(r) for room in model.rooms if elevation.get(room.storey, under) < under
             - _LOWER_M and len(r := axis_ring(room)) >= 3]
    below += [Polygon(f.deck_outline) for f in model.floors if len(f.deck_outline) >= 3
              and f.members and max(m.z1_m for m in f.members) <= under + _LOWER_M]
    below += [Polygon(s.outline) for s in model.solids if is_pour_slab(s.category)
              and s.uid != slab.uid and len(s.outline) >= 3 and s.z1_m <= under]
    posts = [Polygon(s.outline) for s in model.solids if s.category in ("column", "post")
             and len(s.outline) >= 3 and s.z0_m < under - _LOWER_M
             and abs(s.z1_m - under) <= _LOWER_M]
    ground = ground_surface(model)
    return (not any(p.intersects(toe) for p in below) and not any(p.intersects(ring) for p in posts)
            and min(ground.z_at(*xy) for xy in toe.exterior.coords) >= under - _LOWER_M)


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
    shown = [s.z0_m for s in slabs_on_grade(ctx.model) if len(s.outline) >= 3
             and Polygon(s.outline).intersection(toe).area >= _COVERS * toe.area
             and _on_the_ground(ctx, s, toe)]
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
