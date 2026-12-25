"""The side step off an escape ladder: which side of it is clear, and what blocks the other.

A side is the strip from the rail outward, over the ladder's own depth and the ground behind
the wall it hangs on, from the exit surface to head height.
"""

from __future__ import annotations

from shapely import affinity
from shapely.geometry import LineString, Polygon

from typehaus.checks.integrity.wall_mounts import _hosts_at
from typehaus.model.structure import Railing
from typehaus.quantities import inch
from typehaus.resolve.compass import plan_side_name

#: Heights above the exit surface at which walls, posts and soffits are cut.
_SAMPLES_M = tuple(inch(v).meters for v in (4, 36, 72))
_HEAD_M = inch(80).meters
_BODIES = ("Equipment", "Appliance", "Furniture", "Fixture")


def side_step_sides(ctx, obj, depth: float, width: float, surface: Polygon, top: float,
                    reach: float) -> tuple[list[str], list[str]]:
    """``(clear sides, blocked sides' reasons)`` for stepping off ``obj`` onto ``surface``."""
    clear: list[str] = []
    blocked: list[str] = []
    for sign in (-1, 1):
        x0, x1 = sorted((sign * width / 2, sign * (width / 2 + reach)))
        local = Polygon([(x0, -depth / 2), (x1, -depth / 2),
                         (x1, depth / 2 + reach), (x0, depth / 2 + reach)])
        strip = affinity.translate(
            affinity.rotate(local, obj.rotation_degrees, origin=(0, 0)), *obj.position)
        side = plan_side_name(strip.centroid.x - obj.position[0],
                              strip.centroid.y - obj.position[1])
        found = _blockers(ctx, obj, strip, top)
        if not strip.intersects(surface):
            found.append("nothing there to step onto")
        if found:
            blocked.append(f"{side}: {', '.join(found)}")
        else:
            clear.append(side)
    return clear, blocked


def _blockers(ctx, obj, strip: Polygon, top: float) -> list[str]:
    out: set[str] = set()
    for dz in _SAMPLES_M:
        out |= {tag for tag, solid, _, _ in _hosts_at(ctx.model, top + dz, ctx)
                if solid.intersection(strip).area > 1e-6}
    out |= {o.tag for o in ctx.model.canvas_objects
            if o.uid != obj.uid and o.kind in _BODIES and len(o.footprint) >= 3
            and o.body_z0_m is not None and o.body_z1_m is not None
            and o.body_z1_m > top + _SAMPLES_M[0] and o.body_z0_m < top + _HEAD_M
            and Polygon(o.footprint).intersection(strip).area > 1e-6}
    for rail in ctx.plan.all_elements():
        if not isinstance(rail, Railing) or rail.gate or len(rail.path) < 2:
            continue
        base = rail.base_elevation.meters
        if (base + rail.height.meters > top + _SAMPLES_M[0] and base < top + _HEAD_M
                and LineString([p.xy_m for p in rail.path]).intersects(strip)):
            out.add(f"guard {rail.tag} with no gate leaf (Railing.gate)")
    return sorted(out)
