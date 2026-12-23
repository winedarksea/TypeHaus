"""A tub's or shower's symbol with its drain where the drain is, not where the symbol's artist
put one: the ring moves, a pan's lines run to it, and a tub drained at the other end turns over."""

from __future__ import annotations

import math
from collections.abc import Sequence

from typehaus.quantities import M_PER_IN

_RING_M = 6.0 * M_PER_IN     #: a ring this small is a drain, a head or a tap
_MID_M = 1.0 * M_PER_IN      #: a drain is drawn on the symbol's own centerline
_END_M = 5.0 * M_PER_IN      #: nearer the middle than this a drain is at neither end


def at_drain(strokes: Sequence[dict], drain: tuple[float, float]) -> list[dict]:
    """``strokes`` and ``drain`` in the symbol's own frame, meters."""
    ring = next((s for s in strokes if _is_ring(s) and abs(_middle(s)[1]) < _MID_M), None)
    if ring is None:
        return list(strokes)
    x, y = _middle(ring)
    turn = -1.0 if min(abs(x), abs(drain[0])) > _END_M and x * drain[0] < 0 else 1.0
    out = []
    for stroke in strokes:
        points = [(turn * px, py) for px, py in stroke["points"]]
        if stroke is ring:
            points = [(px - turn * x + drain[0], py - y + drain[1]) for px, py in points]
        elif len(points) == 2 and _off(points, (turn * x, y)) < _MID_M:
            points = [points[0], drain, points[1]]
        out.append({**stroke, "points": points})
    return out


def _middle(stroke) -> tuple[float, float]:
    xs, ys = zip(*stroke["points"], strict=True)
    return (min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0


def _is_ring(stroke) -> bool:
    xs, ys = zip(*stroke["points"], strict=True)
    wide, deep = max(xs) - min(xs), max(ys) - min(ys)
    return stroke["closed"] and len(xs) > 6 and wide < _RING_M and abs(wide - deep) < _MID_M / 4


def _off(points, at) -> float:
    (ax, ay), (bx, by) = points
    return abs((bx - ax) * (ay - at[1]) - (ax - at[0]) * (by - ay)) / math.dist(*points)
