"""Every girt board held near both its ends (``place_girt_screws`` runs this after the screws).

A board runs through the wall joints it crosses (``girt_runs``), so what is read is the board, with
the blocks of every wall behind it. On a one-tier wall no bay passes the block module plus one
board face, the first and last screws stand within half of that from the board's ends, and a board
short of either takes blocks on the wood nearest where they are wanted. A board no wood can hold is
left, and ``structural.girt_block_backing`` reports it.

Half a bay: an overhang a bends the girt w a^2 / 2 and a simple span L w L^2 / 8, equal at
a = L / 2; and it leans (a + b)^2 / 2b on the screw between it and a bay b, 9/8 of a bay there.
"""

from __future__ import annotations

import math
from collections.abc import Iterator
from dataclasses import replace

from typehaus.quantities import M_PER_IN
from typehaus.resolve.framing.girt_sill_course import sill_block_screws
from typehaus.resolve.framing.girt_support_spacing import screw_reach
from typehaus.resolve.framing.truss_common import BLOCK_CATEGORY
from typehaus.resolve.framing.truss_girts import OUTER
from typehaus.resolve.girt_runs import SCREW_REACH, STOCK_M, Board, boards_of, reach_of
from typehaus.resolve.girt_screws import GirtWall, Wood, blocked, find_screw, post_width
from typehaus.resolve.model import FramedMember, ResolvedModel

_TOL_M = 1e-6
_STUD_HALF_M = 0.75 * M_PER_IN  #: wood round a screw past a 2x stud's half earns nothing more
_THIN_M = 0.375 * M_PER_IN  #: a field screw with less than this gives way to better wood nearby


def _cover(read: GirtWall, at: tuple[float, float]) -> float:
    """The wood round a screw, to the nearest edge of the board it is deepest in."""
    deepest = max((w.edge(*at) for w in read.near(at[0], at[0])), default=-1.0)
    if deepest >= 0.0:  # a piece not reaching the station reads negative
        return deepest
    return max((w.edge(*at) for w in read.backing), default=0.0)


def _blocks(read: GirtWall) -> list[FramedMember]:
    return [m for m in read.wall.members if m.category == BLOCK_CATEGORY]


def held_along(reads: list[GirtWall], board: Board,
               blocks: list[list[FramedMember]] | None = None, *,
               undriven: bool = False) -> list[float]:
    """Where along ``board`` it is screwed, through whichever walls' blocks; ``undriven`` counts
    the centre of a block with no screw point too."""
    out = []
    for n, wood, back in board.parts:
        for block in _blocks(reads[n]) if blocks is None else blocks[n]:
            if block.screw is None and sill_block_screws(block) is None and not undriven:
                continue
            at = reads[n].screw_at(block)
            if wood.edge(*at) > 0.0:
                out.append(board.along(wood, back, *at))
    return sorted(out)


def shortfall(length: float, held: list[float], module: float, face: float,
              ) -> tuple[float, float, float] | None:
    """The first stretch of a board held too far apart, as ``(low, high, wanted)`` for one more
    screw, or None where it is held."""
    bay = module + face
    end = bay / 2.0
    if not held:
        if length <= bay + _TOL_M:
            return max(0.0, length - end), min(length, end), length / 2.0
        return 0.0, end, end
    if held[0] > end + _TOL_M:
        return 0.0, end, min(end, held[0] / 2.0)
    for a, b in zip(held, held[1:], strict=False):
        if b - a > bay + _TOL_M:
            return (max(a, b - bay), min(b, a + bay), (a + b) / 2.0) if b - a <= 2.0 * bay \
                else (a, a + bay, a + bay)
    if length - held[-1] > end + _TOL_M:
        return length - end, length, max(length - end, (length + held[-1]) / 2.0)
    return None


def _graded(reads: list[GirtWall]) -> tuple[float, list[Board]]:
    """The board face, and the boards of the one-tier walls with blocks: the ones held here. A
    door's sill beam is not one: its seats hold it (``girt_sill_connection``), and it stands
    outboard of the girts, where a field block does not reach it."""
    blocks = [b for read in reads if read.one_tier for b in _blocks(read)[:1]]
    if not blocks:
        return 0.0, []
    face = post_width(blocks[0])
    return face, [b for b in boards_of(reads, face) if reads[b.parts[0][0]].one_tier
                  and any(_blocks(reads[n]) for n, _w, _back in b.parts)
                  and not any(wood.seated for _n, wood, _back in b.parts)]


def loose_boards(reads: list[GirtWall]) -> Iterator[Board]:
    """The girts, courses and jamb posts that are not held as this module says, or are longer
    than any stick."""
    face, boards = _graded(reads)
    for board in boards:
        n, wood, _back = board.parts[0]
        if (board.length * math.hypot(1.0, wood.slope) > STOCK_M[-1] + _TOL_M
                or shortfall(board.length, held_along(reads, board), reads[n].module,
                             face) is not None):
            yield board


def support_pieces(model: ResolvedModel, reads: list[GirtWall]) -> list[GirtWall]:
    """``reads`` with the blocks their boards lack, and without those that hold nothing."""
    face, boards = _graded(reads)
    if not boards:
        return reads
    idle = [[b for b in _blocks(read) if read.one_tier and "-jamb-" not in b.child_key
             and sill_block_screws(b) is None
             and (b.screw is None or _cover(read, read.screw_at(b)) < _THIN_M)] for read in reads]
    standing = [[b for b in _blocks(read) if not any(b is i for i in gone)]
                for read, gone in zip(reads, idle, strict=True)]
    added: list[list[FramedMember]] = [[] for _ in reads]
    loose: list[Board] = []
    spare: list[FramedMember] = []
    for board in boards:
        if board.post:
            continue
        module = reads[board.parts[0][0]].module
        spare += _doubled(reads, board, standing, face)
        while (short := shortfall(board.length, held_along(reads, board, standing), module,
                                  face)) is not None:
            found = _block_for(model, reads, board, short, standing, added)
            if found is None:
                loose.append(board)
                break
            n, block = found
            standing[n].append(block)
            added[n].append(block)
        else:
            spare += _spare(reads, board, standing, module, face)
    out = []
    for n, read in enumerate(reads):
        # An idle block goes once its board is held without it; else it stays, to be reported.
        keep = [wood for board in loose for i, wood, _back in board.parts if i == n]
        gone = {b.child_key for b in idle[n] if not any(
            wood.laps(read.station(b), face / 2.0, b.z0_m, b.z1_m) for wood in keep)}
        gone |= {b.child_key for b in read.wall.members if any(b is s for s in spare)}
        out.append(read if not added[n] and not gone else replace(read, wall=replace(
            read.wall, members=(*(m for m in read.wall.members if m.child_key not in gone),
                                *added[n]))))
    return out


def _doubled(reads: list[GirtWall], board: Board, standing: list[list[FramedMember]],
             face: float) -> list[FramedMember]:
    """The poorer of any two blocks that two walls put in one place under ``board`` at their
    joint; taken out of ``standing``."""
    out: list[FramedMember] = []
    found = [(board.along(wood, back, at := reads[n].station(b), wood.height(at)),
              _cover(reads[n], reads[n].screw_at(b)), n, b)
             for n, wood, back in board.parts for b in standing[n]
             if wood.edge(*reads[n].screw_at(b)) > 0.0] if len(board.parts) > 1 else []
    found.sort(key=lambda f: f[0])
    for a, b in zip(found, found[1:], strict=False):
        if a[2] != b[2] and b[0] - a[0] < face - _TOL_M and not any(a[3] is o for o in out):
            _at, _wood, n, block = min(a, b, key=lambda f: f[1])
            standing[n][:] = [o for o in standing[n] if o is not block]
            out.append(block)
    return out


def _spare(reads: list[GirtWall], board: Board, standing: list[list[FramedMember]],
           module: float, face: float) -> list[FramedMember]:
    """A head or sill course's module blocks it is held without; taken out of ``standing``."""
    out = []
    for n, wood, _back in board.parts:
        for block in [b for b in standing[n] if b.child_key.split("-")[2] in ("head", "sill")
                      and sill_block_screws(b) is None and wood.edge(*reads[n].screw_at(b)) > 0.0]:
            rest = [[b for b in found if b is not block] for found in standing]
            held = held_along(reads, board, rest)
            if (len(held) > 1 and shortfall(board.length, held, module, face) is None
                    and reach_of(board.length, held) <= module * SCREW_REACH + _TOL_M):
                standing[n][:] = rest[n]
                out.append(block)
    return out


def _block_for(model: ResolvedModel, reads: list[GirtWall], board: Board,
               short: tuple[float, float, float], standing: list[list[FramedMember]],
               added: list[list[FramedMember]]) -> tuple[int, FramedMember] | None:
    """The read, and a block of its wall under ``board`` whose screw lands in ``short``."""
    best = None
    for n, wood, back in board.parts:
        pattern = next(iter(_blocks(reads[n])), None)
        if pattern is None:
            continue
        key = f"block-{OUTER}-end-{len(added[n]):03d}"
        low, high, wanted = ((wood.s1 - v if back else wood.s0 + v) for v in short)
        found = _on_wall(model, reads[n], wood, (min(low, high), max(low, high), wanted),
                         standing[n], replace(pattern, child_key=key, screw=None))
        if found is not None and (best is None or found[0] > best[0]):
            best = found[0], (n, found[1])
    return best[1] if best else None


def _on_wall(model: ResolvedModel, read: GirtWall, piece: Wood,
             short: tuple[float, float, float], others: list[FramedMember],
             pattern: FramedMember) -> tuple[tuple[float, float], FramedMember] | None:
    """The best such block on one wall's own wood, and how good it is."""
    low, high, wanted = short
    face = post_width(pattern)
    half, start = face / 2.0, read.station(pattern)
    near = screw_reach(face, read.edge) + _TOL_M
    if piece.s1 - piece.s0 < face - _TOL_M:
        return None
    best, seen = None, set()
    # A screw lands near ``aim`` unless the board's own end clamps it into the window.
    a = -math.inf if piece.s0 + half >= low - near - _STUD_HALF_M else low - near
    b = math.inf if piece.s1 - half <= high + near + _STUD_HALF_M else high + near
    for wood in read.near(a, b):
        inset = min((wood.s1 - wood.s0) / 2.0, _STUD_HALF_M)
        aim = min(max(wanted, wood.s0 + inset), wood.s1 - inset)
        s = min(max(aim, piece.s0 + half), piece.s1 - half)
        # ``s`` alone settles the block, and its screw must be able to land where wanted.
        if s + near < low or s - near > high or s in seen:
            continue
        seen.add(s)
        z0 = piece.height(s) - abs(piece.slope) * half  # its top corner under the board's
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
    return best
