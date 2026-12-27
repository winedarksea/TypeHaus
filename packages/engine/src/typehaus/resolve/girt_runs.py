"""Girts as the boards a crew nails up, across the walls that own them.

A facade split into walls is one line: girts in one plane, at one height, of one stock, that touch
end to end are one board (``FramedMember.board``), each wall keeping its own part. A corner, a
change of plane or an opening ends it. A board past the longest lumber stock is cut, midway between
two blocks and on a stud where one stands there, so each side overhangs its block by no more than
half a bay and the joint needs no block of its own.
"""

from __future__ import annotations

import math
from collections.abc import Iterable
from dataclasses import dataclass, replace

from typehaus.quantities import M_PER_FT, M_PER_IN
from typehaus.resolve.framing.tables import LUMBER_STOCK_FT
from typehaus.resolve.framing.truss_common import JAMB_PREFIX
from typehaus.resolve.framing.truss_girts import truss_girt_bands
from typehaus.resolve.girt_screws import GirtWall, Wood
from typehaus.resolve.model import FramedMember, ResolvedModel, ResolvedWall

Point3 = tuple[float, float, float]
_TOUCH_M = M_PER_IN / 16.0
#: Girt one screw may take, over the block module: ``structural.girt_fastening``'s continuity.
SCREW_REACH = 1.25
STOCK_M = tuple(ft * M_PER_FT for ft in LUMBER_STOCK_FT)
_NARROW_M = 3.5 * M_PER_IN  #: a stick no wider than this along the wall is a stud to cut on


def _ends(member: FramedMember) -> tuple[Point3, Point3]:
    z1 = member.z0_m if member.z0_end_m is None else member.z0_end_m
    return (*member.p0, member.z0_m), (*member.p1, z1)


def whole_board(member: FramedMember) -> FramedMember:
    """``member`` run out to the ends of the board it is part of."""
    if member.board is None:
        return member
    (x0, y0, za), (x1, y1, zb) = member.board
    depth = member.z1_m - member.z0_m
    level = member.z0_end_m is None
    return replace(member, p0=(x0, y0), p1=(x1, y1), z0_m=za, z1_m=za + depth,
                   z0_end_m=None if level else zb, z1_end_m=None if level else zb + depth)


def _runs(plan, wall: ResolvedWall) -> list[int]:
    bands = truss_girt_bands(plan, wall.assembly)
    names = tuple(f"strapping-{band.name}-" for band in bands or () if band is not None)
    return [i for i, m in enumerate(wall.members) if names and m.child_key.startswith(names)
            and not m.child_key.startswith(JAMB_PREFIX) and m.p0 != m.p1]


def join_girts(model: ResolvedModel) -> None:
    """State on every girt the whole board it is part of (itself, where it meets no other)."""
    found = [(w, i, wall.members[i]) for w, wall in enumerate(model.walls)
             for i in _runs(model.plan, wall)]
    near: dict[tuple[int, int, int], list[int]] = {}
    for n, (_w, _i, m) in enumerate(found):
        for end in _ends(m):
            near.setdefault(_cell(end), []).append(n)
    group = list(range(len(found)))

    def root(n: int) -> int:
        while group[n] != n:
            n = group[n]
        return n

    for n, (_w, _i, m) in enumerate(found):
        for end in _ends(m):
            x, y, z = _cell(end)
            for cell in ((x + a, y + b, z + c) for a in (-1, 0, 1) for b in (-1, 0, 1)
                         for c in (-1, 0, 1)):
                for k in near.get(cell, ()):
                    if k > n and _in_line(m, found[k][2], end):
                        group[root(k)] = root(n)
    runs: dict[int, list[int]] = {}
    for n in range(len(found)):
        runs.setdefault(root(n), []).append(n)
    whole: dict[tuple[int, int], FramedMember] = {}
    for parts in runs.values():
        board = _span([found[n][2] for n in parts])
        whole.update({found[n][:2]: replace(found[n][2], board=board) for n in parts})
    _put(model, whole)


def _cell(p: Point3) -> tuple[int, int, int]:
    return tuple(math.floor(v / (2.0 * _TOUCH_M)) for v in p)  # type: ignore[return-value]


def _in_line(a: FramedMember, b: FramedMember, at: Point3) -> bool:
    """Whether ``b`` carries ``a`` on past ``at``: one stock, one slope, no lap."""
    if (a.profile, a.material, a.category) != (b.profile, b.material, b.category):
        return False
    touch = next((e for e in _ends(b) if math.dist(e, at) <= _TOUCH_M), None)
    if touch is None:
        return False
    out = [[p - q for p, q in zip(other, here, strict=True)]
           for ends, here in ((_ends(a), at), (_ends(b), touch))
           for other in [max(ends, key=lambda e: math.dist(e, here))]]
    lengths = [math.hypot(*v) for v in out]
    return min(lengths) > _TOUCH_M and sum(
        p * q for p, q in zip(*out, strict=True)) <= -(1.0 - 1e-6) * lengths[0] * lengths[1]


def _span(parts: Iterable[FramedMember]) -> tuple[Point3, Point3]:
    points = [end for m in parts for end in _ends(m)]
    (x0, y0, _z0), (x1, y1, _z1) = points[:2]
    points.sort(key=lambda p: (p[0] - x0) * (x1 - x0) + (p[1] - y0) * (y1 - y0))
    return points[0], points[-1]


def _put(model: ResolvedModel, changed: dict[tuple[int, int], FramedMember]) -> None:
    model.walls = [wall if not any((w, i) in changed for i in _runs(model.plan, wall))
                   else replace(wall, members=tuple(
                       changed.get((w, i), m) for i, m in enumerate(wall.members)))
                   for w, wall in enumerate(model.walls)]


# --- a board over its walls ------------------------------------------------------------


@dataclass(frozen=True)
class Board:
    """One board or post: its part in each wall read, and that wall's stations along it."""

    parts: tuple[tuple[int, Wood, bool], ...]  #: (the read, the wood there, runs backwards)
    length: float
    post: bool

    def along(self, wood: Wood, back: bool, s: float, z: float) -> float:
        """``(s, z)`` on ``wood`` as a length from the board's first end."""
        return z - wood.z0 if self.post else wood.s1 - s if back else s - wood.s0


def boards_of(reads: list[GirtWall], face: float) -> list[Board]:
    """Every girt, course and jamb post of ``reads``, each once however many walls it crosses."""
    shared: dict[object, list[tuple[int, Wood, bool]]] = {}
    for n, read in enumerate(reads):
        for k, wood in enumerate(read.girts):
            back = bool(wood.board) and (read.frame.station(wood.board[0])
                                         > read.frame.station(wood.board[1]))
            shared.setdefault(wood.board or (n, k), []).append((n, wood, back))
    out = []
    for parts in shared.values():
        wood = parts[0][1]
        post = wood.s1 - wood.s0 <= face + 1e-6 < wood.z1 - wood.z0
        out.append(Board(tuple(parts), wood.z1 - wood.z0 if post else wood.s1 - wood.s0, post))
    return out


def reach_of(length: float, held: list[float]) -> float:
    """The most girt any one screw takes: an overhang ``a`` past a bay ``b`` leans
    ``(a + b)^2 / 2b`` on the screw between them; one screw alone takes the whole piece."""
    if len(held) < 2:
        return length if held else math.inf
    first, last = held[1] - held[0], held[-1] - held[-2]
    return max((held[0] + first) ** 2 / (2.0 * first),
               (length - held[-1] + last) ** 2 / (2.0 * last))


# --- cutting it to stock ---------------------------------------------------------------


def cuts_for(length: float, held: list[float], sticks: list[float], module: float, face: float,
             steep: float = 1.0) -> list[float] | None:
    """Where a board of ``length`` is cut: the least lumber ordered, then the fewest joints. Empty
    where it fits one stick; None where no cut leaves both sides held. ``steep`` is a rake's
    length over its plan length."""
    if length * steep <= STOCK_M[-1] + 1e-6:
        return []
    end = (module + face) / 2.0
    spots = [0.0]
    for a, b in zip(held, held[1:], strict=False):
        low, high = max(a, b - end), min(b, a + end)
        if low <= high:
            mid = (a + b) / 2.0
            spots.append(min((s for s in sticks if low <= s <= high),
                             key=lambda s: abs(s - mid), default=mid))
    spots.append(length)
    best: list[tuple[float, int, list[float]] | None] = [(0.0, 0, [])]
    for j in range(1, len(spots)):
        found = None
        for i in range(j):
            size = spots[j] - spots[i]
            stock = next((s for s in STOCK_M if size * steep <= s + 1e-6), None)
            inside = [h - spots[i] for h in held if spots[i] < h < spots[j]]
            limit = module * SCREW_REACH if len(inside) > 1 else module + face
            before = best[i]
            if before is None or stock is None or reach_of(size, inside) > limit + 1e-6:
                continue
            rank = (round(before[0] + stock, 6), before[1] + 1, [*before[2], spots[j]])
            if found is None or rank < found:
                found = rank
        best.append(found)
    return best[-1][2][:-1] if best[-1] is not None else None


def cut_girts(model: ResolvedModel, reads: list[GirtWall], held) -> None:
    """Cut every board longer than the longest stock, and leave ``board`` only on a part of one.
    ``held(board)`` gives a board's blocks along it. A two-tier wall's are left to the takeoff."""
    cuts: dict[object, list[float]] = {}
    for board in boards_of(reads, _NARROW_M):
        n, wood, _back = board.parts[0]
        if not wood.board or not reads[n].one_tier:
            continue
        sticks = [board.along(part, rev, (w.s0 + w.s1) / 2.0, 0.0)
                  for i, part, rev in board.parts for w in reads[i].backing
                  if w.s1 - w.s0 <= _NARROW_M + 1e-6 and part.z0 < w.z1 and w.z0 < part.z1]
        cuts[wood.board] = cuts_for(board.length, held(board), sticks, reads[n].module,
                                    _NARROW_M, math.hypot(1.0, wood.slope)) or []
    model.walls = [replace(wall, members=tuple(
        part for m in wall.members for part in (
            (m,) if m.board is None else _cut(m, m.board, cuts.get(m.board, []))))
        ) if any(m.board is not None for m in wall.members) else wall for wall in model.walls]


def _cut(m: FramedMember, board: tuple[Point3, Point3], cuts: list[float],
         ) -> list[FramedMember]:
    """``m``'s parts of the boards ``cuts`` leave; each cut a plan length along the whole."""
    start, stop = board
    length = math.dist(start[:2], stop[:2])

    def at(d: float) -> Point3:
        return tuple(p + (q - p) * d / length  # type: ignore[return-value]
                     for p, q in zip(start, stop, strict=True))

    edges = [0.0, *cuts, length]
    a, b = (math.dist(start[:2], p) for p in (m.p0, m.p1))
    rise = 0.0 if m.z0_end_m is None else m.z0_end_m - m.z0_m
    out: list[FramedMember] = []
    for lo, hi in zip(edges, edges[1:], strict=False):
        d0, d1 = (min(max(d, lo), hi) for d in (a, b))
        if abs(d1 - d0) <= _TOUCH_M:
            continue
        part = m
        if abs(abs(d1 - d0) - abs(b - a)) > _TOUCH_M:
            t0, t1 = (d0 - a) / (b - a), (d1 - a) / (b - a)
            z0, z1 = m.z0_m + rise * t0, m.z0_m + rise * t1
            depth, level = m.z1_m - m.z0_m, m.z0_end_m is None
            part = replace(
                m, child_key=f"{m.child_key}-s{len(out)}" if out else m.child_key,
                p0=at(d0)[:2], p1=at(d1)[:2], length_m=m.length_m * (t1 - t0),
                z0_m=z0, z1_m=z0 + depth, z0_end_m=None if level else z1,
                z1_end_m=None if level else z1 + depth)
        alone = abs(abs(d1 - d0) - (hi - lo)) <= _TOUCH_M
        out.append(replace(part, board=None if alone else (at(lo), at(hi))))
    return out
