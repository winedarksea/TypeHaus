"""1D interval arithmetic on ``(lo, hi)`` float pairs (meters, along a wall/run axis).

Four resolvers hand-rolled the same merge-then-subtract logic for cutting openings out of a
band (``framing/furring.py``, ``checks/mep/electrical.py``, ``geometry_walls.py``,
``paneling.py``). This is that logic, in one place — ``framing/furring.py``'s was the most
complete of the four and is what this module is built from.
"""

from __future__ import annotations

from collections.abc import Iterable

Interval = tuple[float, float]


def merge(intervals: Iterable[Interval], gap: float = 1e-9) -> list[Interval]:
    """Sorted, overlap-merged form of ``intervals``. Touching intervals (within ``gap``) merge
    too, so a caller never has to worry about a zero-width gap surviving as its own span.
    An empty or inverted interval is dropped."""
    ordered = sorted((lo, hi) for lo, hi in intervals if hi > lo)
    merged: list[Interval] = []
    for lo, hi in ordered:
        if merged and lo <= merged[-1][1] + gap:
            merged[-1] = (merged[-1][0], max(merged[-1][1], hi))
        else:
            merged.append((lo, hi))
    return merged


def subtract(lo: float, hi: float, cuts: Iterable[Interval],
             shortest: float = 1e-9) -> list[Interval]:
    """``[lo, hi]`` with each interval in ``cuts`` removed, left to right.

    ``cuts`` may be unsorted, overlap each other, or reach outside ``[lo, hi]`` — every cut is
    clamped to ``[lo, hi]`` here, so a caller (an opening taller than the wall, one that sits
    right at the band's edge) never has to clamp its own cuts before calling. An empty ``cuts``
    returns ``[(lo, hi)]`` unchanged, the identity a wall with no openings relies on. A piece
    no longer than ``shortest`` is dropped.
    """
    if hi - lo <= shortest:
        return []
    clamped = merge([(max(lo, c0), min(hi, c1)) for c0, c1 in cuts if c1 > c0])

    segments: list[Interval] = []
    cursor = lo
    for c0, c1 in clamped:
        if c0 - cursor > shortest:
            segments.append((cursor, c0))
        cursor = max(cursor, c1)
    if hi - cursor > shortest:
        segments.append((cursor, hi))
    return segments


def cut(spans: Iterable[Interval], c0: float, c1: float, tol: float = 0.0) -> list[Interval]:
    """Each of ``spans`` less ``[c0, c1]``, in the order given; a cut within ``tol`` of a
    span's end does not reach into it."""
    out: list[Interval] = []
    for lo, hi in spans:
        if c1 <= lo + tol or c0 >= hi - tol:
            out.append((lo, hi))
            continue
        if c0 > lo + tol:
            out.append((lo, c0))
        if c1 < hi - tol:
            out.append((c1, hi))
    return out
