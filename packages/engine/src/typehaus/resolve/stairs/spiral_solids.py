"""The solids of a spiral kit beside its treads: column, base plate, platform, rail.

``spiral_solids(stair)`` is the whole interface. It reads one ``ResolvedStair`` whose
``spiral`` (:class:`~.spiral_geometry.ResolvedSpiral`) carries the axis, radii, tread and
arrival angles, platform ring and z band, column z band and rail spec, all in project-frame
metres; the treads are ``stair.members`` (``winder``, bottom up, ``z1_m`` the walking top).
It returns ``ResolvedSolid``s in the ``spiral_stair_*`` categories, ``host_ref`` the stair's
tag, ``group`` the stair's tag, uids ``<stair uid>-<part>``. Nothing else reads these shapes:
the checks measure the record, so a finer drawing here moves no finding.

A drawing standard, not a maker's: balusters are spaced at the stated clear gap or fewer.
"""

from __future__ import annotations

import math

from typehaus.resolve.geometry import circle_outline
from typehaus.resolve.model import ResolvedSolid, ResolvedStair, SolidSweep
from typehaus.resolve.stairs.spiral_geometry import SPIRAL_FACETS, ResolvedSpiral
from typehaus.resolve.sweep import round_profile, sweep_plan_silhouette, sweep_z_extent

COLUMN = "spiral_stair_column"
PLATFORM = "spiral_stair_platform"
RAIL = "spiral_stair_rail"

_PLATE_THICKNESS_M = 0.25 * 0.0254
_RAIL_FACETS = 12
_BALUSTER_FACETS = 8
#: Helix facet: fine enough that a chord strays under 1/16" from the rim at 30".
_HELIX_STEP = math.radians(7.5)


def spiral_solids(stair: ResolvedStair, material: str | None = None) -> list[ResolvedSolid]:
    spiral = stair.spiral
    if spiral is None:
        return []
    out = [_solid(stair, "column", COLUMN, circle_outline(
        spiral.center, spiral.column_radius_m, SPIRAL_FACETS), spiral.column_z0_m,
        spiral.column_z1_m, material)]
    if spiral.base_plate_radius_m is not None:
        out.append(_solid(stair, "base-plate", COLUMN, circle_outline(
            spiral.center, spiral.base_plate_radius_m, SPIRAL_FACETS), spiral.column_z0_m,
            spiral.column_z0_m + _PLATE_THICKNESS_M, material))
    out.append(_solid(stair, "platform", PLATFORM, list(spiral.platform),
                      spiral.platform_z0_m, spiral.platform_z1_m, material))
    if spiral.rail is not None:
        out += _helical_rail(stair, spiral, material)
        for side in spiral.rail.platform_sides:
            out += _platform_rail(stair, spiral, side, material)
    return out


def _solid(stair: ResolvedStair, key: str, category: str, outline, z0: float, z1: float,
           material: str | None, sweep: SolidSweep | None = None) -> ResolvedSolid:
    return ResolvedSolid(uid=f"{stair.uid}-{key}", tag=f"{stair.tag}-{key.upper()}",
                         storey=stair.storey, category=category, outline=list(outline),
                         z0_m=z0, z1_m=z1, material=material, sweep=sweep,
                         product=stair.spiral.product_ref, host_ref=stair.tag, group=stair.tag)


def _bar(stair, key, path, diameter, facets, material) -> ResolvedSolid:
    sweep = SolidSweep(path=tuple(path), profile=round_profile(diameter / 2, facets))
    return _solid(stair, key, RAIL, sweep_plan_silhouette(sweep), *sweep_z_extent(sweep),
                  material, sweep)


def rail_line_radius_m(spiral: ResolvedSpiral) -> float:
    """The handrail's centreline: its outer face is the kit's stated diameter."""
    return spiral.radius_m - spiral.rail.diameter_m / 2


def _helical_rail(stair, spiral, material) -> list[ResolvedSolid]:
    rail, radius = spiral.rail, rail_line_radius_m(spiral)
    (cx, cy), riser = spiral.center, stair.riser_height_m
    total = spiral.tread_count * spiral.tread_angle
    steps = max(2, math.ceil(total / _HELIX_STEP))
    start = spiral.nosing_angle(1)

    def at(swept: float, z: float) -> tuple[float, float, float]:
        angle = start - spiral.sign * swept
        return cx + radius * math.cos(angle), cy + radius * math.sin(angle), z

    def nosing_z(swept: float) -> float:
        return stair.base_elevation_m + riser * (1 + swept / spiral.tread_angle)

    centre = rail.height_m - rail.diameter_m / 2
    out = [_bar(stair, "handrail",
                [at(total * k / steps, nosing_z(total * k / steps) + centre)
                 for k in range(steps + 1)], rail.diameter_m, _RAIL_FACETS, material)]
    pitch = (rail.baluster_gap_m + rail.baluster_diameter_m
             if rail.baluster_gap_m is not None else None)
    per_tread = (1 if pitch is None else
                 max(1, math.ceil(radius * spiral.tread_angle / pitch - 1e-9)))
    for tread in range(spiral.tread_count):
        top = stair.base_elevation_m + riser * (tread + 1)
        for k in range(per_tread):
            swept = spiral.tread_angle * (tread + (k + 0.5) / per_tread)
            x, y, z = at(swept, nosing_z(swept) + centre)
            out.append(_solid(stair, f"baluster-{tread:02d}-{k}", RAIL, circle_outline(
                (x, y), rail.baluster_diameter_m / 2, _BALUSTER_FACETS),
                top - 0.0254, z, material))
    return out


def _platform_rail(stair, spiral, side, material) -> list[ResolvedSolid]:
    """A top rail and pickets just inside one platform edge."""
    rail = spiral.rail
    (ax, ay), (bx, by) = spiral.platform_edge(side)
    length = math.hypot(bx - ax, by - ay)
    ux, uy, inset = (bx - ax) / length, (by - ay) / length, rail.diameter_m / 2
    # The edge runs counter-clockwise, so its left is into the platform. The end standing on
    # the column starts at the column's face.
    clear = spiral.inner_radius_m + inset
    lo = clear if math.hypot(ax - spiral.center[0], ay - spiral.center[1]) < 1e-6 else inset
    hi = length - (clear if math.hypot(bx - spiral.center[0], by - spiral.center[1]) < 1e-6
                   else inset)

    def at(s: float) -> tuple[float, float]:
        return ax + ux * s - uy * inset, ay + uy * s + ux * inset

    top = spiral.platform_z1_m + rail.platform_height_m
    axis = top - rail.diameter_m / 2
    out = [_bar(stair, f"platform-rail-{side}", [(*at(lo), axis), (*at(hi), axis)],
                rail.diameter_m, _RAIL_FACETS, material)]
    pitch = (rail.baluster_gap_m or 0.1016) + rail.baluster_diameter_m
    count = max(1, math.ceil((hi - lo) / pitch - 1e-9))
    for k in range(count + 1):
        out.append(_solid(stair, f"platform-{side}-{k:02d}", RAIL, circle_outline(
            at(lo + (hi - lo) * k / count), rail.baluster_diameter_m / 2, _BALUSTER_FACETS),
            spiral.platform_z1_m, axis, material))
    return out
