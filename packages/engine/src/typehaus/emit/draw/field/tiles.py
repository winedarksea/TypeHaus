"""Where a drawing too big for a page is cut: paper inches, no matplotlib.

A cut is a match line. Each side shows ``OVERLAP_IN`` past it, so lettering that straddles the
line is whole on one page; the cuts go where they cross the least lettering. A drawing is cut as
a grid, or in rows or columns each cut to its own ink (a porch under a wide house is one page).
"""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass

from typehaus.emit.draw.sheet_geometry import Rect

OVERLAP_IN = 0.40    #: shown past a match line
LANE_IN = 0.20       #: beyond that, for the line's lettering
_STEP_IN = 0.05
_TORN = 40.0         #: cost of lettering whole on neither page, in crossings
_EVEN = 0.02         #: cost of an inch off the even cut, so ties fall near it
_TOL_IN = 0.02
_TRIM_IN = 1.0       #: least background worth leaving out

#: Lettering along one axis: ``(from, to, weight)``.
Span = tuple[float, float, float]


@dataclass(frozen=True)
class Tile:
    core: Rect       #: between match lines: this page's own part
    window: Rect     #: what it shows, overlap included


#: The sides of a tile as ``Rect`` counts them.
LEFT, FOOT, RIGHT, TOP = range(4)


def count(length: float, room: float) -> int:
    """The fewest pieces ``length`` takes where one shows ``room``."""
    if length <= room + 1e-6:
        return 1
    side = OVERLAP_IN + LANE_IN
    ends, middle = room - side, room - 2.0 * side
    if middle <= 0.0:
        raise ValueError(f"no room for a match line in {room:.2f} in")
    return 2 + max(0, math.ceil((length - 2.0 * ends) / middle - 1e-6))


def cuts(low: float, high: float, room: float, spans: Sequence[Span]) -> list[float]:
    """The match lines between ``low`` and ``high``: as few as fit, through the least lettering."""
    pieces = count(high - low, room)
    if pieces == 1:
        return []
    side = OVERLAP_IN + LANE_IN
    even = (high - low) / pieces
    steps = int((high - low) / _STEP_IN)
    grid = [low + i * _STEP_IN for i in range(1, steps)]
    price = [_crossing(at, spans) for at in grid]
    best: list[tuple[float, tuple[float, ...]] | None] = [
        (price[i] + _EVEN * abs(at - low - even), (at,)) if at - low <= room - side + 1e-6
        else None for i, at in enumerate(grid)]
    reach = int((room - 2.0 * side) / _STEP_IN + 1e-6)
    for piece in range(2, pieces):
        further: list[tuple[float, tuple[float, ...]] | None] = [None] * len(grid)
        for i, at in enumerate(grid):
            befores = [b for b in best[max(0, i - reach):i] if b is not None]
            if befores:
                cost, line = min(befores)
                further[i] = (cost + price[i] + _EVEN * abs(at - low - piece * even),
                              (*line, at))
        best = further
    last = [found for at, found in zip(grid, best, strict=True)
            if found is not None and high - at <= room - side + 1e-6]
    if not last:    # the pieces fit too tightly for the grid: fill each page
        return [low + room - side + i * (room - 2.0 * side) for i in range(pieces - 1)]
    return list(min(last)[1])


def _crossing(at: float, spans: Sequence[Span]) -> float:
    cost = 0.0
    for a, b, weight in spans:
        if a < at < b:
            whole = a >= at - OVERLAP_IN or b <= at + OVERLAP_IN
            cost += weight * (1.0 if whole else _TORN)
    return cost


def tilings(ink: Rect, room: tuple[float, float], lettering: Sequence[tuple[Rect, float]],
            within: Callable[[Rect], Rect | None]) -> list[list[Tile]]:
    """``ink`` cut to pages of ``room``: as a grid, in rows and in columns. ``within`` gives the
    bounds of what is drawn in a rectangle."""
    x0, y0, x1, y1 = ink
    ys = [y0, *cuts(y0, y1, room[1], [(b[1], b[3], w) for b, w in lettering]), y1]
    xs = [x0, *cuts(x0, x1, room[0], [(b[0], b[2], w) for b, w in lettering]), x1]
    rows = list(zip(ys, ys[1:], strict=False))[::-1]      # from the top
    columns = list(zip(xs, xs[1:], strict=False))
    grid = [_tile(ink, (a, c, b, d)) for c, d in rows for a, b in columns]
    if len(rows) == 1 or len(columns) == 1:
        return [grid]
    by_row, by_column = [], []
    # What shows past a match line is on the page before it, and does not widen this one.
    for c, d in rows:
        if (own := within((x0, _in(c, y0, 1.0), x1, _in(d, y1, -1.0)))) is not None:
            ends = [own[0], *cuts(own[0], own[2], room[0], [
                (b[0], b[2], w) for b, w in lettering if b[1] < d and b[3] > c]), own[2]]
            by_row += [_tile(ink, (a, c, b, d), own) for a, b in zip(ends, ends[1:],
                                                                     strict=False)]
    for a, b in columns:
        if (own := within((_in(a, x0, 1.0), y0, _in(b, x1, -1.0), y1))) is not None:
            ends = [own[1], *cuts(own[1], own[3], room[1], [
                (r[1], r[3], w) for r, w in lettering if r[0] < b and r[2] > a]), own[3]]
            by_column += [_tile(ink, (a, c, b, d), own) for c, d in
                          list(zip(ends, ends[1:], strict=False))[::-1]]
    return [grid, by_row, by_column]


def _in(at: float, end: float, way: float) -> float:
    return at if at == end else at + way * OVERLAP_IN


def trimmed(ink: Rect, subject: Rect) -> tuple[Rect, tuple[bool, ...]]:
    """``ink`` without the background past ``subject``, where that is worth leaving out: room is
    kept to show the drawing going on and to say so. With it, the sides cut off."""
    side, out = OVERLAP_IN + LANE_IN, []
    for i in range(4):
        sign = -1.0 if i < 2 else 1.0
        out.append(sign * (ink[i] - subject[i]) > side + _TRIM_IN)
    kept = [subject[i] + (-side if i < 2 else side) if cut else ink[i]
            for i, cut in enumerate(out)]
    return (kept[0], kept[1], kept[2], kept[3]), tuple(out)


def without_ends(tiles: Sequence[Tile], ink: Rect, cut: Sequence[bool]) -> list[Tile]:
    """``tiles`` of a :func:`trimmed` ink, its ``cut`` sides made edges the drawing runs past."""
    out = []
    for one in tiles:
        core, window = list(one.core), list(one.window)
        for i in range(4):
            if cut[i] and abs(core[i] - ink[i]) < 1e-9:
                inward = 1.0 if i < 2 else -1.0
                core[i] += inward * (OVERLAP_IN + LANE_IN)
                window[i] = core[i] - inward * OVERLAP_IN
        out.append(Tile((core[0], core[1], core[2], core[3]),
                        (window[0], window[1], window[2], window[3])))
    return out


def _tile(ink: Rect, core: Rect, own: Rect | None = None) -> Tile:
    """``core`` with the overlap past each side that is a match line: not an end of ``ink``, nor
    of its ``own`` row or column."""
    ends = [{ink[side], (own or ink)[side]} for side in range(4)]
    past = [0.0 if any(abs(core[side] - end) < 1e-9 for end in ends[side]) else OVERLAP_IN
            for side in range(4)]
    return Tile(core, (core[0] - past[0], core[1] - past[1], core[2] + past[2],
                       core[3] + past[3]))


def beside(one: Tile, tiles: Sequence[Tile], side: int) -> list[int]:
    """The tiles across the match line on ``side`` of ``one``, by how much of it they share."""
    along = 1 - side % 2
    shared = []
    for i, other in enumerate(tiles):
        over = min(one.core[along + 2], other.core[along + 2]) - max(one.core[along],
                                                                     other.core[along])
        if other is not one and over > OVERLAP_IN and abs(
                other.core[(side + 2) % 4] - one.core[side]) < 1e-6:
            shared.append((over, i))
    return [i for _over, i in sorted(shared, reverse=True)]


def inside(box: Rect, window: Rect) -> bool:
    return (box[0] >= window[0] - _TOL_IN and box[1] >= window[1] - _TOL_IN
            and box[2] <= window[2] + _TOL_IN and box[3] <= window[3] + _TOL_IN)
