"""The solids of a spiral kit beside its treads: column, base, hubs, platform and rail.

``spiral_solids(stair)`` is the whole interface. It reads one ``ResolvedStair`` whose
``spiral`` (:class:`~.spiral_geometry.ResolvedSpiral`) carries the axis, radii, tread and
arrival angles, platform ring and z band, column z band and rail spec, all in project-frame
metres; the treads are ``stair.members`` (``winder``, bottom up). It returns
``ResolvedSolid``s in the ``spiral_stair_*`` categories, ``host_ref`` and ``group`` the
stair's tag, uids ``<stair uid>-<part>``. The checks measure the record, so a finer drawing
here moves no finding; the one exception is the wall clearance, which reads the helix, so the
handrail stays the first ``spiral_stair_rail`` solid and its path is the record's.

Shapes a maker does not publish come from ``SpiralDetail``, and are left out where unset.
"""

from __future__ import annotations

import math

from shapely.geometry import Polygon

from typehaus.quantities import inch
from typehaus.resolve.geometry import circle_outline
from typehaus.resolve.geometry_ir import GMesh
from typehaus.resolve.geometry_panel import panel
from typehaus.resolve.model import ResolvedSolid, ResolvedStair, SolidSweep
from typehaus.resolve.overlay import difference
from typehaus.resolve.stairs.spiral_geometry import SPIRAL_FACETS, ResolvedSpiral
from typehaus.resolve.stairs.spiral_solids_mesh import (
    FACETS,
    bar,
    combine_meshes,
    cylinder,
    hull_prism,
    revolve,
    tube,
)
from typehaus.resolve.stairs.spiral_solids_rail import (
    BALUSTER_FACETS,
    baluster_mesh,
    foot_station,
    guard_mesh,
    rail_line_radius_m,
    rail_overruns,
    rail_path,
    tie_bars,
)
from typehaus.resolve.sweep import round_profile, sweep_plan_silhouette, sweep_z_extent

COLUMN = "spiral_stair_column"
PLATFORM = "spiral_stair_platform"
RAIL = "spiral_stair_rail"

_PLATE_THICKNESS_M = inch(0.25).meters
_RAIL_FACETS = 12
_CAP_STEPS = 3
_SLACK_M = 1e-6


def _m(length) -> float | None:
    return length.meters if length is not None else None


def drawn_hub_radius_m(spiral: ResolvedSpiral) -> float:
    """The sleeve the drawing shows: published, else scaled, else the bare column."""
    scaled = _m(spiral.detail.hub_diameter)
    return spiral.hub_radius_m or (scaled / 2 if scaled else spiral.column_radius_m)


def spiral_solids(stair: ResolvedStair, material: str | None = None) -> list[ResolvedSolid]:
    spiral = stair.spiral
    if spiral is None:
        return []
    out = [_column(stair, spiral, material), *_base(stair, spiral, material),
           *_hubs(stair, spiral, material), _platform(stair, spiral, material)]
    if spiral.rail is not None:
        out += _rail(stair, spiral, material)
    return out


def _solid(stair: ResolvedStair, key: str, category: str, outline, z0: float, z1: float,
           material: str | None, sweep: SolidSweep | None = None,
           mesh: GMesh | None = None) -> ResolvedSolid:
    return ResolvedSolid(uid=f"{stair.uid}-{key}", tag=f"{stair.tag}-{key.upper()}",
                         storey=stair.storey, category=category, outline=list(outline),
                         z0_m=z0, z1_m=z1, material=material, sweep=sweep, body_mesh=mesh,
                         product=stair.spiral.product_ref, host_ref=stair.tag, group=stair.tag)


def _meshed(stair, key, category, outline, mesh: GMesh, material) -> ResolvedSolid:
    zs = [z for *_, z in mesh.positions]
    return _solid(stair, key, category, outline, min(zs), max(zs), material, mesh=mesh)


def _bar(stair, key, path, diameter, facets, material) -> ResolvedSolid:
    sweep = SolidSweep(path=tuple(path), profile=round_profile(diameter / 2, facets))
    return _solid(stair, key, RAIL, sweep_plan_silhouette(sweep), *sweep_z_extent(sweep),
                  material, sweep)


def _column(stair, spiral, material) -> ResolvedSolid:
    """The post, its cap a rounded top edge inside the record's height."""
    r, z0, z1 = spiral.column_radius_m, spiral.column_z0_m, spiral.column_z1_m
    cap = min(_m(spiral.detail.column_cap_height) or 0.0, r)
    profile = [(0.0, z0), (r, z0)]
    if cap > 0:
        profile += [(r - cap + cap * math.cos(a), z1 - cap + cap * math.sin(a))
                    for a in (math.pi / 2 * k / _CAP_STEPS for k in range(_CAP_STEPS + 1))]
        if profile[-1][0] < _SLACK_M:
            profile.pop()  # a full dome closes on the axis
    else:
        profile.append((r, z1))
    profile.append((0.0, z1))
    return _meshed(stair, "column", COLUMN, circle_outline(spiral.center, r, SPIRAL_FACETS),
                   revolve(spiral.center, profile, closed=False), material)


def _base_collar_top(spiral) -> float:
    """Where the base's own steel stops and the spacer stack starts."""
    height = _m(spiral.detail.base_collar_height)
    if height is None or spiral.detail.base_collar_diameter is None:
        height = _plate_thickness(spiral) if _plate_radius(spiral) is not None else 0.0
    return spiral.column_z0_m + height


def _plate_radius(spiral) -> float | None:
    drawn = _m(spiral.detail.base_plate_diameter)
    return spiral.base_plate_radius_m or (drawn / 2 if drawn else None)


def _plate_thickness(spiral) -> float:
    return _m(spiral.detail.base_plate_thickness) or _PLATE_THICKNESS_M


def _base(stair, spiral, material) -> list[ResolvedSolid]:
    """The plate and the collar the column is set-screwed into, one weldment."""
    plate = _plate_radius(spiral)
    if plate is None or plate <= spiral.column_radius_m:
        return []
    r, z0 = spiral.column_radius_m, spiral.column_z0_m
    z1, top = z0 + _plate_thickness(spiral), _base_collar_top(spiral)
    profile = [(r, z0), (plate, z0), (plate, z1)]
    collar = _m(spiral.detail.base_collar_diameter)
    if collar is not None and r < collar / 2 < plate and top > z1:
        profile += [(collar / 2, z1), (collar / 2, top), (r, top)]
    else:
        profile.append((r, z1))
    return [_meshed(stair, "base-plate", COLUMN,
                    circle_outline(spiral.center, plate, SPIRAL_FACETS),
                    revolve(spiral.center, profile, closed=True), material)]


def _treads(stair) -> list:
    return sorted((m for m in stair.members if m.category == "winder"), key=lambda m: m.z1_m)


def _hubs(stair, spiral, material) -> list[ResolvedSolid]:
    """The sleeves stacked on the column: every hub, the spacers between, the side flanges."""
    detail, hub = spiral.detail, drawn_hub_radius_m(spiral)
    column = spiral.column_radius_m
    height = _m(detail.hub_height)
    if hub <= column + _SLACK_M or height is None:
        return []
    treads = _treads(stair)
    steel_platform = spiral.platform_z1_m - spiral.cover_thickness_m
    tops = [m.z1_m for m in treads] + [steel_platform]
    spacer = _m(detail.spacer_diameter)
    parts, below = [], _base_collar_top(spiral)
    for index, top in enumerate(tops):
        own = _m(detail.bottom_hub_height) if index == 0 else None
        bottom = max(top - (own or height), below)
        parts.append(tube(spiral.center, column, hub, bottom, top))
        if spacer is not None and spacer / 2 > column and bottom - below > _SLACK_M:
            parts.append(tube(spiral.center, column, spacer / 2, below, bottom))
        below = top
    for index, tread in enumerate(treads):
        parts += _flanges(spiral, index + 1, tread, hub)
    return [_meshed(stair, "hubs", COLUMN, circle_outline(spiral.center, hub, SPIRAL_FACETS),
                    combine_meshes(*parts), material)]


def _flanges(spiral, number: int, tread, hub: float) -> list[GMesh]:
    """A tread's two side plates under its slab, deepest at the hub."""
    sheet, depth = _m(spiral.detail.sheet_thickness), _m(spiral.detail.flange_depth)
    if sheet is None or depth is None or depth <= tread.z1_m - tread.z0_m:
        return []
    (cx, cy), half = spiral.center, spiral.tread_angle / 2
    first, last = spiral.nosing_angle(number), spiral.nosing_angle(number + 1)
    middle, root = (first + last) / 2, max(hub, sheet / math.tan(half))
    # The plates stop where the rim's chord and the centre line meet them.
    rim = spiral.radius_m * math.cos(math.pi / SPIRAL_FACETS) - sheet
    z1, z0 = tread.z0_m, tread.z1_m - depth
    out = []
    for angle in (first, last):
        ux, uy = math.cos(angle), math.sin(angle)
        inward = 1.0 if math.sin(middle - angle) > 0 else -1.0
        nx, ny = -uy * inward * sheet, ux * inward * sheet

        def at(r: float, side: int, z: float, u=(ux, uy), n=(nx, ny)):
            return cx + u[0] * r + n[0] * side, cy + u[1] * r + n[1] * side, z

        corners = [(root, 0), (rim, 0), (rim, 1), (root, 1)]
        if inward < 0:
            corners.reverse()
        out.append(hull_prism([at(r, s, z0 if r == root else z1) for r, s in corners],
                              [at(r, s, z1) for r, s in corners]))
    return out


def _platform(stair, spiral, material) -> ResolvedSolid:
    """The landing, round the hub: an open-bottomed pan where its sheet is known."""
    outline, sheet = list(spiral.platform), _m(spiral.detail.sheet_thickness)
    z0, z1 = spiral.platform_z0_m, spiral.platform_z1_m - spiral.cover_thickness_m
    plate = drawn_platform(spiral)
    ring = tuple(plate.exterior.coords)[:-1]
    if sheet is None or sheet >= z1 - z0:
        mesh = panel(ring, (), z0, z1, constrained=True)
    else:
        inside = plate.buffer(-sheet, join_style="mitre")
        mesh = combine_meshes(
            panel(ring, (), z1 - sheet, z1, constrained=True),
            panel(ring, (tuple(inside.exterior.coords)[:-1],), z0, z1 - sheet,
                  constrained=True))
    return _meshed(stair, "platform", PLATFORM, outline, mesh, material)


def drawn_platform(spiral: ResolvedSpiral) -> Polygon:
    """The platform's plan, cut round the drawn hub."""
    xs, ys = zip(*(*spiral.platform, spiral.center), strict=True)
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    return difference(Polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), Polygon(
        circle_outline(spiral.center, drawn_hub_radius_m(spiral), FACETS)))


def _rail(stair, spiral, material) -> list[ResolvedSolid]:
    rail, detail = spiral.rail, spiral.detail
    rim = circle_outline(spiral.center, rail_line_radius_m(spiral) + rail.diameter_m / 2,
                         SPIRAL_FACETS)
    out = [_bar(stair, "handrail", rail_path(stair), rail.diameter_m, _RAIL_FACETS, material)]
    out += [_bar(stair, f"handrail-{name}", path, rail.diameter_m, _RAIL_FACETS, material)
            for name, path in rail_overruns(stair)]
    foot = _m(detail.baluster_foot_diameter)
    thick = _m(detail.baluster_foot_thickness) or _PLATE_THICKNESS_M
    balusters = baluster_mesh(stair, thick if foot else 0.0)
    out.append(_meshed(stair, "balusters", RAIL, rim, balusters, material))
    if foot:
        at = foot_station(spiral)
        out.append(_meshed(stair, "baluster-foot", RAIL, circle_outline(at, foot / 2, FACETS),
                           cylinder(at, foot / 2, stair.base_elevation_m,
                                    stair.base_elevation_m + thick, FACETS), material))
    for side in rail.platform_sides:
        mesh = guard_mesh(spiral, side)
        out.append(_meshed(stair, f"platform-rail-{side}", RAIL, _box(mesh), mesh, material))
    for index, (a, b, width, bands) in enumerate(tie_bars(spiral)):
        mesh = combine_meshes(*(bar(a, b, width, z0, z1) for z0, z1 in bands))
        out.append(_meshed(stair, f"guard-tie-{index}", RAIL, _box(mesh), mesh, material))
    return out


def _box(mesh: GMesh) -> list[tuple[float, float]]:
    """The plan hull of a straight part."""
    from shapely.geometry import MultiPoint

    hull = MultiPoint([(x, y) for x, y, _ in mesh.positions]).convex_hull
    return [(x, y) for x, y in hull.exterior.coords[:-1]]


__all__ = ["BALUSTER_FACETS", "COLUMN", "PLATFORM", "RAIL", "drawn_hub_radius_m",
           "drawn_platform", "rail_line_radius_m", "spiral_solids"]
