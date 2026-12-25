"""``advisory.body_in_wall``: a floor-standing fixture, appliance or furniture inside a wall.

``structural.placeable_interference`` grades Equipment and ``integrity.wall_mount_on_face`` a
wall-mounted body; this covers what stands on the floor. A body is graded at its own height, so
a foundation wall proud of the wall above it counts.

Pardoned: the wall it is hosted on or names in a ``*_ref``, a body recessed on purpose, and an
opening or niche that holds it over its full height. A fixture's ``wall_ref`` is only the wall
its pipes are in, and pardons nothing.
"""

from __future__ import annotations

from shapely.geometry import Polygon

from typehaus.checks._authoring import advisory, not_applicable, passed
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.checks.structural.placeable_interference import relations
from typehaus.findings import Finding, Result
from typehaus.quantities import inch
from typehaus.resolve.geometry import opening_center, wall_frame
from typehaus.resolve.model import ResolvedCanvasObject, ResolvedModel, ResolvedWall
from typehaus.resolve.overlay import difference, intersection, union_all

_CID = "advisory.body_in_wall"
_KINDS = frozenset({"Fixture", "Appliance", "Furniture"})
_TOL_M = inch(0.25).meters  # the wall mount's own tolerance
_MIN_AREA_M2 = inch(1).meters ** 2


@check(Tier.ADVISORY, _CID)
def body_in_wall(ctx: CheckContext) -> list[Finding]:
    bodies = [o for o in ctx.model.canvas_objects
              if o.kind in _KINDS and len(o.footprint) >= 3
              and o.body_z0_m is not None and o.body_z1_m is not None
              and (o.mount is None or (o.mount.kind.value == "floor"
                                       and not o.mount.recessed_into_host_surface))]
    if not bodies:
        return [not_applicable(_CID, "no fixture, appliance or furniture stands on a floor")]
    related = relations(ctx, {o.tag for o in bodies})
    out: list[Finding] = []
    for obj in bodies:
        wet_wall = getattr(ctx.plan.by_tag(obj.tag), "wall_ref", None)
        pardoned = related[obj.tag] - {wet_wall} | {obj.attachment_wall}
        core = Polygon(obj.footprint).buffer(-_TOL_M, join_style="mitre")
        for wall in ctx.model.walls:
            if wall.tag in pardoned or core.is_empty:
                continue
            inside = _buried(ctx.model, wall, obj, core)
            if inside.area <= _MIN_AREA_M2:
                continue
            depth_in = _depth_m(inside, wall) / inch(1).meters + 0.25
            out.append(advisory(
                _CID, f"{obj.tag} stands {depth_in:.1f}\" inside {wall.tag}",
                (obj.tag, wall.tag), Result.ADVISORY,
                fix="move it off the wall, or host it on the wall it is built into"))
    return out or [passed(_CID, f"{len(bodies)} floor-standing bodies clear every wall")]


def _buried(model: ResolvedModel, wall: ResolvedWall, obj: ResolvedCanvasObject, core: Polygon):
    """The part of the body in the wall's layers at its height, less any opening holding it."""
    z0, z1 = obj.body_z0_m + _TOL_M, obj.body_z1_m - _TOL_M
    rings = [Polygon(layer.polygon) for layer in wall.body_layers()
             if len(layer.polygon) >= 3
             and (layer.z0_m if layer.z0_m is not None else wall.z0_m) < z1
             and (layer.z1_m if layer.z1_m is not None else wall.z1_m) > z0]
    hits = [intersection(ring, core) for ring in rings if ring.intersects(core)]
    if not hits:
        return Polygon()
    inside = union_all(hits)
    for opening in model.openings:
        sill = wall.base_ref_z_m + opening.sill_m
        if opening.host_wall == wall.tag and sill <= z0 and sill + opening.height_m >= z1:
            inside = difference(inside, _hole(wall, opening))
    return inside


def _hole(wall: ResolvedWall, opening) -> Polygon:
    _origin, (tx, ty), (nx, ny), length = wall_frame(wall)
    centre = opening_center(wall, opening)
    if centre is None or length <= 0:
        return Polygon()
    half, deep = opening.width_m / 2, 2 * wall.thickness_m
    return Polygon([(centre[0] + tx * a * half + nx * b * deep,
                     centre[1] + ty * a * half + ny * b * deep)
                    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])


def _depth_m(inside, wall: ResolvedWall) -> float:
    """How far the overlap reaches across the wall."""
    _origin, _along, (nx, ny), _length = wall_frame(wall)
    across = [x * nx + y * ny for x, y in inside.convex_hull.exterior.coords]
    return max(across) - min(across)
