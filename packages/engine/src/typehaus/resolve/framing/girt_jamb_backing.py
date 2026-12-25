"""Wood behind a girt jamb block beside a hole that cuts no stud.

Such a hole (a duct sleeve) has a rough sill and a head nailer across its bay and no jacks.
The jamb posts' end blocks bear on those two boards. A field course crossing the hole's
height blocks the posts between them too, where the bay is bare sheathing: the framer closes
the box with a short upright from the sill to the head, behind that block and nowhere else.
"""

from __future__ import annotations

from collections.abc import Sequence

from typehaus.resolve.framing.short_members import MIN_STUD_LINE_M
from typehaus.resolve.framing.truss_common import BLOCK_CATEGORY, BandFrame
from typehaus.resolve.geometry import add, scale
from typehaus.resolve.model import FramedMember, ResolvedOpening

_TOL = 1e-6


def _rail(frame: BandFrame, opening: ResolvedOpening, category: str,
          edge: float) -> FramedMember | None:
    """The board across the bay whose face is the hole's own edge at elevation ``edge``."""
    for member in frame.wall.members:
        if member.category != category or member.p0 == member.p1:
            continue
        lo = frame.station_of(member)
        if (lo < opening.center_along_m < lo + member.length_m
                and abs((member.z1_m if category == "sill" else member.z0_m) - edge) < _TOL):
            return member
    return None


def jamb_backing(frame: BandFrame, opening: ResolvedOpening, index: int,
                 pieces: list[FramedMember],
                 verticals: Sequence[tuple[float, float, float]],
                 voids: Sequence[tuple[float, float, float, float]]) -> list[FramedMember]:
    """The uprights ``pieces`` (this opening's girt frame) need, at most one a side.

    ``verticals`` are the wall's uprights as ``(station, z0, z1)``. A block is backed when it
    covers one's centreline. No upright goes where another stands, or into one of the ``voids``
    (``(lo, hi, z0, z1)``): beside a second hole that close there is no room for it.
    """
    z_sill = frame.wall.base_ref_z_m + opening.sill_m
    z_head = z_sill + opening.height_m
    if opening.height_m < MIN_STUD_LINE_M:
        return []
    sill = _rail(frame, opening, "sill", z_sill)
    if sill is None or _rail(frame, opening, "blocking", z_head) is None:
        return []
    out: list[FramedMember] = []
    for side in (0, 1):
        blocks = [m for m in pieces if m.category == BLOCK_CATEGORY
                  and f"-jamb-{index:03d}-{side}-" in m.child_key
                  and z_sill < (m.z0_m + m.z1_m) / 2.0 < z_head]
        bare = [b for b in blocks if not any(
            z0 < b.z1_m - _TOL and b.z0_m < z1 - _TOL
            and abs(centre - frame.station_of(b)) <= b.length_m / 2.0 + _TOL
            for centre, z0, z1 in verticals)]
        if not bare:
            continue
        station, half = frame.station_of(bare[0]), (sill.z1_m - sill.z0_m) / 2.0
        if any(abs(centre - station) < 2.0 * half - _TOL and z0 < z_head and z_sill < z1
               for centre, z0, z1 in verticals) or any(
                   lo < station + half - _TOL and station - half < hi - _TOL
                   and z0 < z_head and z_sill < z1 for lo, hi, z0, z1 in voids):
            continue
        run = station - frame.station_of(sill)
        point = add(sill.p0, scale(frame.direction, run))
        out.append(FramedMember(
            frame.wall.uid, f"cripple-side-{index:03d}-{side}", "cripple", sill.profile,
            point, point, z_sill, z_head, z_head - z_sill, orient=frame.direction,
            material=sill.material))
    return out
