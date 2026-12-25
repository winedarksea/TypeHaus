"""How a device's mount block meets its metal wall: crown-set sides, head closure, screws.

A block bears on the panel's crowns, so behind its head lie the profile's voids: the panel's
own closure fills them (``TrimCondition.PANEL_TOP``). On a
profile with no flat (corrugated) the block widens to whole pitches so each side lands on a
crown and takes the bead; on a pan profile its sides stay open, like its bottom. Its
``screws`` go in one line through its margins into a girt course, or on a wall with no
girts a stud, ``screw_edge`` inside both edges. Foam and sheathing are not backing.
"""

from __future__ import annotations

from dataclasses import replace
from typing import Any

#: (key, horizontal, station lo, station hi, z0, z1)
_Member = tuple[str, bool, float, float, float, float]


def crown_span(model: Any, wall: Any, lo: float, hi: float) -> tuple[float, float]:
    """``lo..hi`` widened to the crowns outside it, on a profile with no flat."""
    from typehaus.resolve.panel_flats import crown_stations, has_flats, panel_profile

    profile = panel_profile(model, wall)
    if profile is None or has_flats(profile):
        return lo, hi
    pitch = profile.pitch_m
    crowns = crown_stations(model, wall, lo - pitch, hi + pitch)
    below = [c for c in crowns if c <= lo + 1e-6]
    above = [c for c in crowns if c >= hi - 1e-6]
    return (below[-1] if below else lo), (above[0] if above else hi)


def fix_block(model: Any, block: Any, row: Any) -> Any:
    """``block`` with its head closure, side bearing, screws and backing."""
    from typehaus.library.trim.catalog import kit_part
    from typehaus.model.cladding_trim import TrimCondition
    from typehaus.resolve.panel_flats import cladding_layer, has_flats, panel_profile

    wall = model.wall(block.wall_tag)
    profile = panel_profile(model, wall)
    layer = cladding_layer(model, wall)
    panel = next((m for m in model.plan.library.materials
                  if layer is not None and m.tag == layer.material_ref), None)
    screws, backing = ((), None)
    if row.screw_ref is not None:
        screws, backing = block_screws(block, row, backing_members(model, wall))
    return replace(
        block,
        head_closure=kit_part(panel, TrimCondition.PANEL_TOP),
        sides_bear=profile is not None and not has_flats(profile), screws=screws,
        screw_product=row.screw_ref, backing=backing)


def backing_members(model: Any, wall: Any) -> list[_Member]:
    """Girt courses (else framing) of every wall on the block's skin line, in its stations."""
    from typehaus.resolve.framing.furring import STRAPPING_CATEGORY
    from typehaus.resolve.geometry import nominal_actual_m
    from typehaus.resolve.mount_blocks import station_of

    tags = next(({m.wall_tag for m in line.members} for line in model.layout_lines
                 if wall.tag in {m.wall_tag for m in line.members}), {wall.tag})
    out: list[_Member] = []
    for tag in sorted(tags):
        other = model.wall(tag)
        if other is None:
            continue
        girts = [m for m in other.members if m.category == STRAPPING_CATEGORY]
        for m in girts or other.members:
            a, b = sorted((station_of(wall, m.p0), station_of(wall, m.p1)))
            if b - a > 1e-6:
                out.append((m.child_key, True, a, b, m.z0_m, m.z1_m))
            else:
                half = nominal_actual_m(m.profile) / 2
                out.append((m.child_key, False, a - half, a + half, m.z0_m, m.z1_m))
    return out


def block_screws(block: Any, row: Any, members: list[_Member]
            ) -> tuple[tuple[tuple[float, float], ...], str | None]:
    edge, inset = row.screw_edge.meters, row.margin.meters / 2
    lo, hi, z0, z1 = block.station_lo_m, block.station_hi_m, block.z0_m, block.z1_m
    n = max(row.screws, 2)
    # A girt course: the line across the block at the course's height, both ends held.
    ends = (lo + inset, hi - inset)
    for key, horizontal, a, b, mz0, mz1 in members:
        z_lo, z_hi = max(mz0, z0) + edge, min(mz1, z1) - edge
        if not horizontal or z_lo > z_hi + 1e-6 or not a - 1e-6 <= ends[0] <= b + 1e-6:
            continue
        z = (z_lo + z_hi) / 2
        if any(h and a2 - 1e-6 <= ends[1] <= b2 + 1e-6 and m0 + edge <= z + 1e-6
               and z <= m1 - edge + 1e-6 for _k, h, a2, b2, m0, m1 in members):
            return tuple((ends[0] + (ends[1] - ends[0]) * i / (n - 1), z)
                         for i in range(n)), key
    # A stud or vertical girt: the line up the block on its centre.
    heights = (z0 + inset, z1 - inset)
    for key, horizontal, a, b, mz0, mz1 in members:
        s = (a + b) / 2
        if (horizontal or b - a < 2 * edge - 1e-6 or not lo + edge <= s <= hi - edge
                or mz0 > heights[0] + 1e-6 or mz1 < heights[1] - 1e-6):
            continue
        return tuple((s, heights[0] + (heights[1] - heights[0]) * i / (n - 1))
                     for i in range(n)), key
    return (), None
