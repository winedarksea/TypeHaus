"""A boot whose base meets a batten stands on a grooved cellular-PVC block (decision #142).

Where the boot's base neither lies on one flat nor trims to a batten with its row's seal left,
the block (``BootBlockRow``) laps the batten instead: laminated PVC bedded on the pan, its back
grooved over each rib it crosses, its face flat for the whole base. The rib is never cut, so
the run must clear it. A side that would stop on a rib, or leave a sliver beyond it, runs on
to the pan. Screwed to a girt at one height, through the pan at the other edge.
"""

from __future__ import annotations

from dataclasses import replace
from typing import Any

_TOL_M = 1e-3
Span = tuple[float, float]


def trimmed_seal(home: Span | None, s: float, half: float, r_pipe: float) -> float | None:
    """Seal left between the pipe and a batten face the base is cut to, when the base
    overhangs one edge of its flat only."""
    if home is None:
        return None
    lo_over, hi_over = home[0] > s - half + _TOL_M, home[1] < s + half - _TOL_M
    if lo_over == hi_over:
        return None
    return (s - r_pipe) - home[0] if lo_over else home[1] - (s + r_pipe)


def seats_on_flat(flats: list[Span], pen: Any, half: float) -> tuple[bool, float | None]:
    """Whether a closure ``half`` wide each way lies on one flat, whole or trimmed to its
    row's seal; and the seal a trimmed one keeps."""
    from typehaus.resolve.panel_flats import flat_at, flat_holding

    s = pen.station_m
    if not flats or flat_holding(flats, s - half, s + half) is not None:
        return True, None
    seal = trimmed_seal(flat_at(flats, s), s, half, pen.outside_d_m / 2)
    return (seal is not None and pen.min_trimmed_seal_m is not None
            and seal >= pen.min_trimmed_seal_m - _TOL_M), seal


def with_boot_block(model: Any, standard: Any, wall: Any, pen: Any, datums: Any) -> Any:
    """``pen``, its boot set on a derived block where the panel gives it no flat."""
    from typehaus.resolve.mount_block_fixing import backing_members, block_screws
    from typehaus.resolve.mount_blocks import ResolvedMountBlock
    from typehaus.resolve.panel_flats import panel_flats, panel_profile

    row = standard.boot_block
    if row is None or pen.closure != "boot" or not pen.boot_base_m:
        return pen
    bridge = standard.bridgeable_rib_height.meters if pen.boot_conforms else 0.0
    flats = panel_flats(model, wall, datums=datums, bridge_m=bridge)
    if seats_on_flat(flats, pen, pen.boot_base_m[0] / 2)[0]:
        return pen
    profile = panel_profile(model, wall)
    margin = row.margin.meters
    half_w, half_h = (b / 2 + margin for b in pen.boot_base_m)
    ribs = [(a[1], b[0]) for a, b in zip(flats, flats[1:], strict=False)]
    lo, hi = _to_the_pan(ribs, pen.station_m - half_w, pen.station_m + half_w, margin)
    fit = row.groove_fit.meters
    block = ResolvedMountBlock(
        uid=f"{pen.uid}-block", tag=f"MB-{pen.run_tag}", kind="boot_block", wall_tag=wall.tag,
        storey=wall.storey, holds=(pen.run_tag,), station_lo_m=lo, station_hi_m=hi,
        z0_m=pen.z_m - half_h, z1_m=pen.z_m + half_h, depth_m=row.thickness.meters,
        origin=pen.origin, tangent=pen.tangent, normal=pen.normal, product=row.product_ref,
        material=row.material_ref, back_n_m=-(profile.depth_m - profile.sheet_thickness_m),
        grooves=tuple((a - fit, b + fit) for a, b in ribs if a < hi and b > lo),
        groove_depth_m=profile.depth_m, screw_product=row.screw_ref)
    screws, backing = block_screws(block, row, backing_members(model, wall))
    if screws:  # the other edge, through the pan alone
        zs, edge = (block.z0_m, block.z1_m), row.screw_edge.meters
        held = sum(z for _s, z in screws) / len(screws)
        z = zs[0] + edge if held > sum(zs) / 2 else zs[1] - edge
        block = replace(block, pan_screws=tuple((s, z) for s, _z in screws),
                        pan_screw_product=row.pan_screw_ref)
    model.mount_blocks.append(replace(block, screws=screws, backing=backing))
    return replace(pen, block_ref=block.tag)


def _to_the_pan(ribs: list[Span], lo: float, hi: float, land: float) -> Span:
    """``lo..hi`` with a side that stops on a rib, or under ``land`` past one, run on beyond."""
    lo = min((a - land for a, b in ribs if a - land < lo < b), default=lo)
    hi = max((b + land for a, b in ribs if a < hi < b + land), default=hi)
    return lo, hi
