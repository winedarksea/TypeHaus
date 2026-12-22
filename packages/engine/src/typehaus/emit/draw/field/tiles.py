"""Where a drawing too big for a page is cut: paper inches, no matplotlib.

A cut is a match line. Each side shows ``OVERLAP_IN`` past it, so lettering that straddles the
line is whole on one page; the cuts go where they cross the least lettering.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

from typehaus.emit.draw.sheet_geometry import Rect

OVERLAP_IN = 0.40    #: shown past a match line
LANE_IN = 0.20       #: beyond that, for the line's lettering
_STEP_IN = 0.05
_TORN = 40.0         #: cost of lettering whole on neither page, in crossings
_EVEN = 0.02         #: cost of an inch off the even cut, so ties fall near it
_TOL_IN = 0.02

#: Lettering along one axis: ``(from, to, weight)``.
Span = tuple[float, float, float]


@dataclass(frozen=True)
class Tile:
    core: Rect       #: between match lines: this page's own part
    window: Rect     #: what it shows, overlap included
    column: int      #: from the left
    row: int         #: from the top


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


def tile(ink: Rect, room: tuple[float, float], lettering: Sequence[tuple[Rect, float]],
         ) -> list[Tile]:
    """``ink`` cut to pages of ``room``, left to right and top to bottom."""
    x0, y0, x1, y1 = ink
    xs = [x0, *cuts(x0, x1, room[0], [(b[0], b[2], w) for b, w in lettering]), x1]
    ys = [y0, *cuts(y0, y1, room[1], [(b[1], b[3], w) for b, w in lettering]), y1]
    out = []
    for row, j in enumerate(range(len(ys) - 2, -1, -1)):
        for i in range(len(xs) - 1):
            core = (xs[i], ys[j], xs[i + 1], ys[j + 1])
            out.append(Tile(core, (core[0] - (OVERLAP_IN if i else 0.0),
                                   core[1] - (OVERLAP_IN if j else 0.0),
                                   core[2] + (OVERLAP_IN if i < len(xs) - 2 else 0.0),
                                   core[3] + (OVERLAP_IN if j < len(ys) - 2 else 0.0)), i, row))
    return out


def inside(box: Rect, window: Rect) -> bool:
    return (box[0] >= window[0] - _TOL_IN and box[1] >= window[1] - _TOL_IN
            and box[2] <= window[2] + _TOL_IN and box[3] <= window[3] + _TOL_IN)
