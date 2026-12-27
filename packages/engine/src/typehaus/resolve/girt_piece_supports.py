"""Every girt piece held near both its ends (``place_girt_screws`` runs this last).

Two boards that butt at a wall joint are two boards: a screw in one holds nothing of the other,
and a block standing across the joint can hold neither, its screw too near both cut ends. So each
piece on a one-tier wall is read by itself. No bay passes the block module plus one board face,
its first and last screws stand within half of that from its ends, and a piece short of either
takes blocks on the wood nearest where they are wanted. A piece no wood can hold is left, and
``structural.girt_block_backing`` reports it.

Half a bay: an overhang a bends the girt w a^2 / 2 and a simple span L w L^2 / 8, equal at
a = L / 2; and it leans (a + b)^2 / 2b on the screw between it and a bay b, 9/8 of a bay there.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from dataclasses import replace

from typehaus.quantities import M_PER_IN
from typehaus.resolve.framing.girt_sill_course import sill_block_screws
from typehaus.resolve.framing.truss_common import BLOCK_CATEGORY
from typehaus.resolve.framing.truss_girts import OUTER
from typehaus.resolve.girt_screws import GirtWall, Wood, blocked, find_screw, post_width
from typehaus.resolve.model import FramedMember, ResolvedModel

_TOL_M = 1e-6
_STUD_HALF_M = 0.75 * M_PER_IN  #: wood round a screw past a 2x stud's half earns nothing more
_THIN_M = 0.375 * M_PER_IN  #: a field screw with less than this gives way to better wood nearby


def _cover(read: GirtWall, at: tuple[float, float]) -> float:
    """The wood round a screw, to the nearest edge of the board it is deepest in."""
    return max((w.edge(*at) for w in read.backing), default=0.0)


def is_post(piece: Wood, face: float) -> bool:
    return piece.s1 - piece.s0 <= face + _TOL_M < piece.z1 - piece.z0


def held_at(read: GirtWall, piece: Wood, blocks: Iterable[FramedMember], face: float,
            ) -> list[float]:
    """Where along ``piece`` it is screwed: stations, or heights on a jamb post."""
    out = []
    for block in blocks:
        if block.screw is None and sill_block_screws(block) is None:
            continue
        s, z = read.screw_at(block)
        if piece.edge(s, z) > 0.0:
            out.append(z if is_post(piece, face) else s)
    return sorted(out)


def _ends(piece: Wood, face: float) -> tuple[float, float]:
    return (piece.z0, piece.z1) if is_post(piece, face) else (piece.s0, piece.s1)


def shortfall(read: GirtWall, piece: Wood, held: list[float], face: float,
              ) -> tuple[float, float, float] | None:
    """The first stretch of ``piece`` held too far apart, as ``(low, high, wanted)`` for one more
    screw, or None where it is held."""
    lo, hi = _ends(piece, face)
    bay = read.module + face
    end = bay / 2.0
    if not held:
        if hi - lo <= 2.0 * end + _TOL_M:
            return max(lo, hi - end), min(hi, lo + end), (lo + hi) / 2.0
        return lo, lo + end, lo + end
    if held[0] - lo > end + _TOL_M:
        return lo, lo + end, min(lo + end, (lo + held[0]) / 2.0)
    for a, b in zip(held, held[1:], strict=False):
        if b - a > bay + _TOL_M:
            return (max(a, b - bay), min(b, a + bay), (a + b) / 2.0) if b - a <= 2.0 * bay \
                else (a, a + bay, a + bay)
    if hi - held[-1] > end + _TOL_M:
        return hi - end, hi, max(hi - end, (hi + held[-1]) / 2.0)
    return None


def loose_pieces(read: GirtWall) -> Iterator[tuple[Wood, list[float]]]:
    """The wall's girts, courses and jamb posts that are not held as this module says."""
    blocks = [m for m in read.wall.members if m.category == BLOCK_CATEGORY]
    if not read.one_tier or not blocks:
        return
    face = post_width(blocks[0])
    for piece in read.girts:
        held = held_at(read, piece, blocks, face)
        if shortfall(read, piece, held, face) is not None:
            yield piece, held


def support_pieces(model: ResolvedModel, read: GirtWall) -> GirtWall:
    """``read`` with the blocks its girt pieces lack, and without those that hold nothing."""
    blocks = [m for m in read.wall.members if m.category == BLOCK_CATEGORY]
    if not read.one_tier or not blocks:
        return read
    idle = [b for b in blocks if "-jamb-" not in b.child_key and sill_block_screws(b) is None
            and (b.screw is None or _cover(read, read.screw_at(b)) < _THIN_M)]
    standing = [b for b in blocks if not any(b is i for i in idle)]
    face, added, loose = post_width(blocks[0]), [], []
    for piece in read.girts:
        if is_post(piece, face):
            continue
        while (short := shortfall(read, piece, held_at(read, piece, [*standing, *added], face),
                                  face)) is not None:
            block = _block_for(model, read, piece, short, [*standing, *added],
                               replace(blocks[0], child_key=f"block-{OUTER}-end-{len(added):03d}",
                                       screw=None))
            if block is None:
                loose.append(piece)
                break
            added.append(block)
    # An idle block goes once its girt is held without it; else it stays, to be reported.
    gone = {b.child_key for b in idle if not any(
        g.laps(read.station(b), face / 2.0, b.z0_m, b.z1_m) for g in loose)}
    if not added and not gone:
        return read
    return replace(read, wall=replace(read.wall, members=(
        *(m for m in read.wall.members if m.child_key not in gone), *added)))


def _block_for(model: ResolvedModel, read: GirtWall, piece: Wood,
               short: tuple[float, float, float], others: list[FramedMember],
               pattern: FramedMember) -> FramedMember | None:
    """A block under ``piece`` whose screw lands in ``short``'s stretch."""
    low, high, wanted = short
    face = post_width(pattern)
    half, start = face / 2.0, read.station(pattern)
    if piece.s1 - piece.s0 < face - _TOL_M:
        return None
    best = None
    for wood in read.backing:
        inset = min((wood.s1 - wood.s0) / 2.0, _STUD_HALF_M)
        aim = min(max(wanted, wood.s0 + inset), wood.s1 - inset)
        s = min(max(aim, piece.s0 + half), piece.s1 - half)
        z0 = piece.height(s)
        d = read.frame.d
        x, y = (pattern.p0[i] + d[i] * (s - start) for i in (0, 1))
        block = replace(pattern, p0=(x, y), p1=(x, y), z0_m=z0, z1_m=z0 + face)
        at = find_screw(read, block, s)
        if at is None or not low - _TOL_M <= at[0] <= high + _TOL_M:
            continue
        depth = min(_cover(read, at), _STUD_HALF_M)
        rank = (round(depth, 6), -round(abs(at[0] - wanted), 6))
        if (best is not None and rank <= best[0]) or any(
                abs(read.station(o) - s) < face - _TOL_M and abs(o.z0_m - z0) < face - _TOL_M
                for o in others) or blocked(model, read, block, s):
            continue
        best = rank, replace(block, screw=(
            x + d[0] * (at[0] - s), y + d[1] * (at[0] - s), at[1]))
    return best[1] if best else None
