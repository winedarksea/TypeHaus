"""Wood behind the girt blocks round a hole whose own framing leaves bare sheathing.

* **Beside a hole that cuts no stud** (a duct sleeve) there is a rough sill and a head nailer
  across the bay and no jacks. The jamb posts' end blocks bear on those two boards. A field
  course crossing the hole's height blocks the posts between them too: a short upright from
  sill to head closes the box behind that block and nowhere else (:func:`jamb_backing`).
* **Over a flat header** (R602.7.4) the head is open, no cripples. A block of a course that
  crosses it gets one cripple up to the plate, off the header or the board a hole above
  it brings across the bay (:func:`head_backing`).
"""

from __future__ import annotations

from collections.abc import Sequence

from typehaus.resolve.framing.girt_support_spacing import RAILS, is_flat_header
from typehaus.resolve.framing.short_members import MIN_STUD_LINE_M
from typehaus.resolve.framing.truss_common import BLOCK_CATEGORY, BandFrame
from typehaus.resolve.geometry import add, scale
from typehaus.resolve.model import FramedMember, ResolvedOpening

_TOL = 1e-6
_Uprights = Sequence[tuple[float, float, float]]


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


def _stock(frame: BandFrame, rail: FramedMember) -> str | None:
    """An upright is cut from the wall's stud stock; with none authored, as its rail is."""
    return next((m.material for m in frame.wall.members
                 if m.category == "stud" and m.material), rail.material)


def _on_upright(frame: BandFrame, block: FramedMember, verticals: _Uprights) -> bool:
    """Whether ``block`` covers the centreline of an upright at its height."""
    return any(z0 < block.z1_m - _TOL and block.z0_m < z1 - _TOL
               and abs(centre - frame.station_of(block)) <= block.length_m / 2.0 + _TOL
               for centre, z0, z1 in verticals)


def _jamb_blocks(pieces: list[FramedMember], index: int, side: str = "") -> list[FramedMember]:
    return [m for m in pieces if m.category == BLOCK_CATEGORY
            and f"-jamb-{index:03d}-{side}" in m.child_key]


def jamb_backing(frame: BandFrame, opening: ResolvedOpening, index: int,
                 pieces: list[FramedMember], verticals: _Uprights,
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
        bare = [b for b in _jamb_blocks(pieces, index, f"{side}-")
                if z_sill < (b.z0_m + b.z1_m) / 2.0 < z_head
                and not _on_upright(frame, b, verticals)]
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
            material=_stock(frame, sill)))
    return out


def _underside(rail: FramedMember, run: float) -> float:
    """The bottom of a level or raked rail, ``run`` along it."""
    rise = 0.0 if rail.z0_end_m is None else rail.z0_end_m - rail.z0_m
    return rail.z0_m + rise * run / rail.length_m


def head_backing(frame: BandFrame, pieces: list[FramedMember], verticals: _Uprights,
                 voids: Sequence[tuple[float, float, float, float]]) -> list[FramedMember]:
    """One cripple behind each block that stands over a flat header on bare sheathing.

    ``pieces`` is the whole wall's: another opening's jamb post can stand over the header too.
    Where a board or one of the ``voids`` is in the cripple's way there is none, and
    ``structural.girt_block_backing`` reports the block."""
    rails = [m for m in frame.wall.members if m.category in RAILS and m.p0 != m.p1]
    uprights = list(verticals)
    out: list[FramedMember] = []
    for block in pieces:
        if block.category != BLOCK_CATEGORY:
            continue
        station = frame.station_of(block)
        here = [(m, z, z + m.z1_m - m.z0_m) for m in rails
                if 0.0 < (run := station - frame.station_of(m)) < m.length_m
                for z in (_underside(m, run),)]
        header = next((m for m, _z0, z1 in here if is_flat_header(m) and z1 <= block.z0_m), None)
        if (header is None or _on_upright(frame, block, uprights)
                or any(z0 < block.z1_m - _TOL and block.z0_m < z1 - _TOL for _m, z0, z1 in here)):
            continue
        base = max(z1 for _m, _z0, z1 in here if z1 <= block.z0_m + _TOL)
        half = (header.z1_m - header.z0_m) / 2.0
        top = min((z0 for _m, z0, _z1 in here if z0 >= base - _TOL), default=0.0)
        if (block.z1_m > top + _TOL or top - base < MIN_STUD_LINE_M
                or any(lo < station + half - _TOL and station - half < hi - _TOL
                       and z0 < top and base < z1 for lo, hi, z0, z1 in voids)):
            continue
        point = add(header.p0, scale(frame.direction, station - frame.station_of(header)))
        key = f"cripple-girt-{header.child_key.removeprefix('header-')}-{len(out):02d}"
        out.append(FramedMember(
            frame.wall.uid, key, "cripple", header.profile, point, point, base, top, top - base,
            orient=frame.direction, material=_stock(frame, header), opening_tag=header.opening_tag))
        uprights.append((station, base, top))
    return out
