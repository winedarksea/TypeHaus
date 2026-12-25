"""Nothing may occupy the cavity a pocket door's leaf slides into.

The wall over a pocket looks like any other partition and is not one. Between the mouth
and the closed end there is no stud to fasten to, no bay to bore, and no depth to recess a
box into — the leaf is using all of it. Every kit publishes the same warning and it is the
single most common way a pocket door is ruined after the drywall goes on.

The model could not say so before: ``mep.wet_wall_occupancy`` tests a pipe against the
*empty* cavity depth and never asks what else is in the bay, and an ``ElectricalDevice``
carries no enforced ``wall_ref`` at all, so nothing correlated a box with the wall behind
it. This check closes both by testing plan geometry against the pocket's own footprint.

INTEGRITY, not CODE: two trades cannot share the space, and no code section says so.
"""

from __future__ import annotations

from typehaus.checks._authoring import failed as _fail
from typehaus.checks._authoring import passed as _pass
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding
from typehaus.resolve.framing.pockets import pocket_segments
from typehaus.resolve.geometry import length, normal, pocket_centerline_offset, sub, unit
from typehaus.resolve.placeables import placed_xy

_CID = "mep.pocket_occupancy"
# A fastening or a box needs the wall's depth, so anything whose plan point lands within
# the structure band is in the leaf's way. The tolerance only forgives authoring noise.
_BAND_TOLERANCE_M = 0.01


def _pocket_bands(ctx: CheckContext):
    """``(opening, wall_tag, shapely polygon)`` for every pocket cavity in the plan."""
    from shapely.geometry import LineString

    for op in ctx.model.openings:
        if not op.pocket_run_m:
            continue
        segments, _shortfall = pocket_segments(ctx.plan, ctx.model, op)
        for segment in segments:
            wall = ctx.model.wall(segment.wall_tag)
            if wall is None:
                continue
            structure = next((ly for ly in wall.layers if ly.function == "structure"), None)
            if structure is None:
                continue
            (sx, sy), (ex, ey) = wall.axis
            axis_len = length(sub((ex, ey), (sx, sy)))
            if axis_len <= 1e-9:
                continue
            ux, uy = unit(sub((ex, ey), (sx, sy)))
            nx, ny = normal((ux, uy))
            offset = pocket_centerline_offset(wall)
            low = (sx + ux * segment.low_m + nx * offset,
                   sy + uy * segment.low_m + ny * offset)
            high = (sx + ux * segment.high_m + nx * offset,
                    sy + uy * segment.high_m + ny * offset)
            half_depth = structure.thickness_m / 2.0 + _BAND_TOLERANCE_M
            # Flat caps: the band is the cavity's own length, not a rounded sweep past it.
            # The z band is the leaf's own travel: from the wall's base (the floor track)
            # to the RO head, which already holds the head track (``resolve/door_sizing``:
            # the kit's allowance). A pocket is a hole in a wall, not a hole in a *storey* —
            # see :func:`pocket_occupancy`.
            top = wall.z0_m + op.sill_m + op.height_m
            yield (op, segment.wall_tag,
                   LineString([low, high]).buffer(half_depth, cap_style=2),
                   (wall.z0_m, top))


def _onto_pocket_line(wall, xy):
    """``xy`` moved square onto ``wall``'s pocket centre line, keeping its station."""
    (sx, sy), (ex, ey) = wall.axis
    ux, uy = unit(sub((ex, ey), (sx, sy)))
    nx, ny = normal((ux, uy))
    station = (xy[0] - sx) * ux + (xy[1] - sy) * uy
    offset = pocket_centerline_offset(wall)
    return (sx + ux * station + nx * offset, sy + uy * station + ny * offset)


@check(Tier.INTEGRITY, _CID)
def pocket_occupancy(ctx: CheckContext) -> list[Finding]:
    """A pocket's cavity must hold no pipe, duct, wall-mounted device, or register.

    **A pocket is a hole in a wall, not a hole in a storey.** The plan band alone reported a
    second-storey lavatory branch running in the floor trusses 32" above ``D-M-LAUN``'s
    leaf — a wall that happens to stand under a bathroom one floor up forbade draining it.
    So a run's segment is tested against the leaf's own travel as well: from the wall's base
    up to its RO head. A segment clear of that band in z is
    not in the cavity however squarely it crosses in plan.

    A run with no resolved elevations keeps being tested in plan alone, which is the
    conservative reading and the only one available. Wall-mounted devices and registers are
    graded in plan for a different reason: a device's ``Mount.elevation`` is its base and
    nothing bounds its body upward, so "above the head track" is not a claim this model can
    make about one. That is a real asymmetry rather than an oversight — a device on a pocket
    wall is on the wall, and a pipe in the floor over it is not."""
    from shapely.geometry import LineString, Point

    out: list[Finding] = []
    resolved_storeys = {object_.tag: object_.storey for object_ in ctx.model.canvas_objects}
    for op, wall_tag, band, (low, high) in _pocket_bands(ctx):
        hits: list[tuple[str, str]] = []
        pocket_wall = ctx.model.wall(wall_tag)

        for run in ctx.model.pipe_runs:
            z = run.z_m if run.z_m and len(run.z_m) == len(run.path) else None
            for index in range(len(run.path) - 1):
                if z is not None and (min(z[index], z[index + 1]) > high
                                      or max(z[index], z[index + 1]) < low):
                    continue  # over the head track or under the floor — not in the travel
                segment = LineString([run.path[index], run.path[index + 1]])
                if segment.intersects(band):
                    hits.append((run.tag, "pipe run"))
                    break

        for duct in ctx.model.ducts:
            if duct.storey != pocket_wall.storey:
                continue
            elevations = duct.z_m if duct.z_m and len(duct.z_m) == len(duct.path) else None
            vertical_radius = duct.depth_m / 2.0
            horizontal_radius = duct.width_m / 2.0
            for index in range(len(duct.path) - 1):
                if elevations is not None and (
                        min(elevations[index], elevations[index + 1]) - vertical_radius > high
                        or max(elevations[index], elevations[index + 1]) + vertical_radius < low):
                    continue
                segment = LineString([duct.path[index], duct.path[index + 1]])
                if segment.buffer(horizontal_radius).intersects(band):
                    hits.append((duct.tag, "duct run"))
                    break

        for element in ctx.plan.all_elements():
            kind = element.element_kind
            if kind not in ("ElectricalDevice", "Register"):
                continue
            # Mount elevations are relative to a storey; a main-floor device cannot
            # occupy a basement pocket at the same plan coordinates.
            device_storey = resolved_storeys.get(element.tag)
            if device_storey is not None and device_storey != pocket_wall.storey:
                continue
            mount = getattr(element, "mount", None)
            mount_kind = getattr(getattr(mount, "kind", None), "value", None)
            if mount_kind != "wall":
                continue
            xy = placed_xy(ctx.model, element)
            if xy is None:
                continue
            # A device hosted on the pocket wall sits on its finished face, outside the
            # structure band, but its box recesses into the cavity: test its station there.
            attachment = getattr(getattr(element, "location", None), "attachment", None)
            if getattr(attachment, "wall_ref", None) == wall_tag:
                xy = _onto_pocket_line(pocket_wall, xy)
            if not Point(xy).within(band):
                continue
            hits.append((element.tag, "recessed device" if getattr(
                mount, "recessed_into_host_surface", False) else "wall-mounted device"))

        if not hits:
            out.append(_pass(
                _CID,
                f"{op.tag}'s pocket in {wall_tag} is clear — no pipe, duct, device or register "
                f"in the leaf's travel", (op.tag, wall_tag)))
            continue
        for tag, what in sorted(set(hits)):
            out.append(_fail(
                _CID,
                f"{what} {tag} sits in {op.tag}'s pocket cavity in {wall_tag}. That run of "
                f"wall is hollow for the leaf: it has no stud to fasten to, no bay to bore "
                f"and no depth to recess into. Move it, or shorten the pocket.",
                (op.tag, wall_tag, tag)))
    return out
