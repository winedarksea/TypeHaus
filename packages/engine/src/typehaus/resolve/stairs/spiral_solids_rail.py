"""The lines a spiral kit's rail is built on: the helix, its balusters, the platform guard.

A baluster stands on the tread below each nosing, tangent to the next tread's front face (the
last one to the platform's), and its top is cut to the handrail's slope.
"""

from __future__ import annotations

import math

from typehaus.quantities import inch
from typehaus.resolve.geometry_ir import GMesh, Vec3
from typehaus.resolve.stairs.spiral_geometry import ResolvedSpiral
from typehaus.resolve.stairs.spiral_solids_mesh import bar, combine_meshes, cylinder

BALUSTER_FACETS = 8
#: Helix facet: fine enough that a chord strays under 1/16" from the rim at 30".
_HELIX_STEP = math.radians(7.5)
_SPHERE_M = inch(4).meters  # R312.1.3: the widest a guard leaves open
#: The platform guard stands this far off the column and the platform's ends (Condor
#: installation manual p.20).
_GUARD_END_M = inch(0.25).meters

Point2 = tuple[float, float]


def rail_line_radius_m(spiral: ResolvedSpiral) -> float:
    """The handrail's centreline: its outer face is the kit's stated diameter."""
    return spiral.radius_m - spiral.rail.diameter_m / 2


def _on_line(spiral: ResolvedSpiral, swept: float) -> Point2:
    radius = rail_line_radius_m(spiral)
    angle = spiral.nosing_angle(1) - spiral.sign * swept
    return (spiral.center[0] + radius * math.cos(angle),
            spiral.center[1] + radius * math.sin(angle))


def _axis_z(stair, swept: float) -> float:
    spiral = stair.spiral
    return (stair.base_elevation_m + stair.riser_height_m * (1 + swept / spiral.tread_angle)
            + spiral.rail.height_m - spiral.rail.diameter_m / 2)


def rail_path(stair) -> list[Vec3]:
    """First nosing to the platform. The wall clearance check reads these very points."""
    spiral = stair.spiral
    total = spiral.tread_count * spiral.tread_angle
    steps = max(2, math.ceil(total / _HELIX_STEP))
    return [(*_on_line(spiral, total * k / steps), _axis_z(stair, total * k / steps))
            for k in range(steps + 1)]


def rail_overruns(stair) -> list[tuple[str, list[Vec3]]]:
    """The straight ends past the helix. The foot's always covers the first baluster."""
    spiral, path = stair.spiral, rail_path(stair)
    stated = spiral.detail.handrail_overrun
    past = stated.meters if stated is not None else 0.0
    ends = [("foot", path[1], path[0], past + spiral.rail.baluster_diameter_m)]
    if past > 0:
        ends.append(("head", path[-2], path[-1], past))
    out = []
    for name, inner, end, reach in ends:
        scale = reach / math.dist(inner, end)
        out.append((name, [end, tuple(e + (e - i) * scale
                                      for e, i in zip(end, inner, strict=True))]))
    return out


def _lag(spiral: ResolvedSpiral) -> float:
    """How far behind its nosing a baluster stands to be tangent to it."""
    return math.asin(spiral.rail.baluster_diameter_m / 2 / rail_line_radius_m(spiral))


def balusters_per_tread(spiral: ResolvedSpiral) -> int:
    """The fewest that keep the stated clear gap, measured on the chord."""
    rail = spiral.rail
    if rail.baluster_gap_m is None:
        return 1
    pitch, radius = rail.baluster_gap_m + rail.baluster_diameter_m, rail_line_radius_m(spiral)
    if pitch >= 2 * radius:
        return 1
    return max(1, math.ceil(spiral.tread_angle / (2 * math.asin(pitch / 2 / radius)) - 1e-9))


def foot_station(spiral: ResolvedSpiral) -> Point2:
    """Where the first baluster comes down to the floor, in front of the first tread."""
    return _on_line(spiral, -_lag(spiral))


def baluster_mesh(stair, foot_m: float) -> GMesh:
    spiral, per_tread = stair.spiral, balusters_per_tread(stair.spiral)
    tops = sorted(m.z1_m for m in stair.members if m.category == "winder")
    parts = []
    for k in range(spiral.tread_count * per_tread + 1):
        swept = spiral.tread_angle * k / per_tread - _lag(spiral)
        # Nosing balusters come down on the tread below; the first, on the floor.
        z0 = (stair.base_elevation_m + foot_m if k == 0
              else tops[math.ceil(k / per_tread) - 1])
        parts.append(cylinder(_on_line(spiral, swept), spiral.rail.baluster_diameter_m / 2, z0,
                              _underside(stair, swept), BALUSTER_FACETS))
    return combine_meshes(*parts)


def _underside(stair, swept: float):
    """The plane along the handrail's underside over one baluster, as z at a plan point."""
    spiral, path = stair.spiral, rail_path(stair)
    total = spiral.tread_count * spiral.tread_angle
    legs = len(path) - 1
    leg = min(max(int(swept / total * legs + 1e-9), 0), legs - 1)
    (ax, ay, az), (bx, by, bz) = path[leg], path[leg + 1]
    run = math.hypot(bx - ax, by - ay)
    ux, uy, slope = (bx - ax) / run, (by - ay) / run, (bz - az) / run
    drop = spiral.rail.diameter_m / 2 * math.hypot(1.0, slope)
    return lambda p: az + ((p[0] - ax) * ux + (p[1] - ay) * uy) * slope - drop


def _tube_size(spiral: ResolvedSpiral) -> float:
    post = spiral.detail.guard_post
    return post.meters if post is not None else spiral.rail.diameter_m


def _guard_line(spiral: ResolvedSpiral, side: str) -> tuple[Point2, Point2]:
    """The guard's centreline, post face to post face, on the platform's outside face."""
    (ax, ay), (bx, by) = spiral.platform_edge(side)
    length, off = math.hypot(bx - ax, by - ay), _tube_size(spiral) / 2
    ux, uy = (bx - ax) / length, (by - ay) / length
    hub = spiral.detail.hub_diameter
    column = max(spiral.column_radius_m + _GUARD_END_M, spiral.inner_radius_m,
                 hub.meters / 2 if hub is not None else 0.0)

    def end(x: float, y: float) -> float:
        at_column = math.hypot(x - spiral.center[0], y - spiral.center[1]) < 1e-6
        return column if at_column else _GUARD_END_M

    # The edge runs counter-clockwise, so its right is off the platform.
    return tuple((ax + ux * s + uy * off, ay + uy * s - ux * off)
                 for s in (end(ax, ay), length - end(bx, by)))


def _guard_posts(spiral: ResolvedSpiral, side: str) -> tuple[Point2, Point2]:
    (ax, ay), (bx, by) = _guard_line(spiral, side)
    half = _tube_size(spiral) / 2 / math.hypot(bx - ax, by - ay)
    return ((ax + (bx - ax) * half, ay + (by - ay) * half),
            (bx - (bx - ax) * half, by - (by - ay) * half))


def _guard_foot(spiral: ResolvedSpiral) -> float:
    gap = spiral.detail.guard_bottom_gap
    return spiral.platform_z1_m + (gap.meters if gap is not None else 0.0)


def guard_mesh(spiral: ResolvedSpiral, side: str) -> GMesh:
    """Two posts down the platform's side, a top and a bottom rail, and pickets between."""
    rail, tube = spiral.rail, _tube_size(spiral)
    a, b = _guard_line(spiral, side)
    pa, pb = _guard_posts(spiral, side)
    length = math.dist(a, b)
    ux, uy = (b[0] - a[0]) / length, (b[1] - a[1]) / length

    def at(s: float) -> Point2:
        return a[0] + ux * s, a[1] + uy * s

    top, foot = spiral.platform_z1_m + rail.platform_height_m, _guard_foot(spiral)
    parts = [bar(at(0.0), at(tube), tube, spiral.platform_z0_m, top),
             bar(at(length - tube), at(length), tube, spiral.platform_z0_m, top),
             bar(at(tube), at(length - tube), tube, top - tube, top),
             bar(at(tube), at(length - tube), tube, foot, foot + tube)]
    thick = rail.baluster_diameter_m
    gap = rail.platform_baluster_gap_m or rail.baluster_gap_m or _SPHERE_M
    clear = length - 2 * tube
    count = max(0, math.ceil((clear - gap) / (gap + thick) - 1e-9))
    for k in range(count):
        share = (clear - count * thick) / (count + 1)
        s = tube + share * (k + 1) + thick * (k + 0.5)
        parts.append(cylinder(at(s), thick / 2, foot + tube, top - tube, BALUSTER_FACETS))
    return combine_meshes(*parts)


def tie_bars(spiral: ResolvedSpiral) -> list[tuple[Point2, Point2, float, tuple]]:
    """``(from, to, width, z bands)`` per authored tie: the nearest kit post to the point.

    Raises where the reach would leave more than a guard may (R312.1.3).
    """
    rail = spiral.rail
    if rail is None or not rail.guard_ties:
        return []
    newel = rail.baluster_diameter_m / 2
    posts = [(_on_line(spiral, spiral.tread_count * spiral.tread_angle - _lag(spiral)), newel)]
    posts += [(post, _tube_size(spiral) / 2) for side in rail.platform_sides
              for post in _guard_posts(spiral, side)]
    width = min(_tube_size(spiral), 2 * newel)
    top = spiral.platform_z1_m + min(rail.platform_height_m, rail.height_m) - 2 * rail.diameter_m
    foot = _guard_foot(spiral)
    out = []
    for point in rail.guard_ties:
        post, half = min(posts, key=lambda item: math.dist(item[0], point))
        reach = math.dist(post, point)
        if reach - half > _SPHERE_M + 1e-9:
            raise ValueError(f"a guard tie at ({point[0] / .0254:.1f}\", {point[1] / .0254:.1f}\") "
                             f"is {(reach - half) / .0254:.1f}\" off the kit's nearest post; "
                             "over 4\" is an opening")
        if reach - half < 1e-6:
            continue  # the adjoining guard already meets the post
        t = half / reach
        start = (post[0] + (point[0] - post[0]) * t, post[1] + (point[1] - post[1]) * t)
        out.append((start, point, width, ((top - width, top), (foot, foot + width))))
    return out
