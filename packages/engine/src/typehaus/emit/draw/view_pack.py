"""Placing several views on one sheet, in the order the house lists them."""

from __future__ import annotations

from collections.abc import Sequence

from typehaus.emit.draw.sheet_geometry import Rect, overlaps

GAP_IN = 0.40  #: air between neighbouring views

Box = tuple[float, float]


def pack(boxes: Sequence[Box], area: Rect, keep: Rect | None) -> list[Rect] | None:
    """A rectangle for each ``(w, h)`` inside ``area`` clear of ``keep``, or ``None``.

    Views fill rows left to right, or else columns top to bottom. Of the arrangements that
    fit, the one with the most air in its tighter direction wins.
    """
    best: tuple[float, list[Rect]] | None = None
    for by_row in (True, False):
        for groups in _groupings(boxes, area, keep, by_row):
            for spread in (True, False):
                placed = _arrange(boxes, groups, area, by_row, spread)
                if placed is None:
                    break
                air, rects = placed
                if keep is not None and any(overlaps(rect, keep) for rect in rects):
                    continue
                if best is None or air > best[0] + 1e-6:
                    best = air, rects
                break
    return best[1] if best is not None else None


def _groupings(boxes: Sequence[Box], area: Rect, keep: Rect | None,
               by_row: bool) -> list[list[range]]:
    """Ways to cut the views in order into rows: for each length a row could be held to, the
    cut that is shallowest. Those are the only cuts with air to spare in both directions, and
    there are n*n/2 of them where every cut would be 2**n."""
    along = 0 if by_row else 1
    room = area[2 + along] - area[along]
    lengths = {room}
    for start in range(len(boxes)):
        total = -GAP_IN
        for box in boxes[start:]:
            total += box[along] + GAP_IN
            if total < room:
                lengths.add(total)
    found = (_shallowest(boxes, area, keep, by_row, length) for length in sorted(lengths))
    return [[range(a, b) for a, b in cut]
            for cut in dict.fromkeys(cut for cut in found if cut is not None)]


def _shallowest(boxes: Sequence[Box], area: Rect, keep: Rect | None, by_row: bool,
                length: float) -> tuple[tuple[int, int], ...] | None:
    """The cut into rows no longer than ``length`` that takes least depth, packed to the upper
    left clear of ``keep`` (which a higher row can only be further from)."""
    along, across = (0, 1) if by_row else (1, 0)
    best: list[tuple[float, tuple[tuple[int, int], ...]] | None] = [None] * (len(boxes) + 1)
    best[0] = (-GAP_IN, ())
    for start in range(len(boxes)):
        begun = best[start]
        if begun is None:
            continue
        top, cut = begun[0] + GAP_IN, begun[1]
        at, deep = 0.0, 0.0
        for end in range(start + 1, len(boxes) + 1):
            box = boxes[end - 1]
            if at + box[along] > length + 1e-6:
                break
            rect = _rect(area, box, at if by_row else top, top if by_row else at)
            if keep is not None and overlaps(rect, keep):
                break
            at += box[along] + GAP_IN
            deep = max(deep, box[across])
            known = best[end]
            if known is None or top + deep < known[0] - 1e-9:
                best[end] = (top + deep, (*cut, (start, end)))
    last = best[-1]
    return last[1] if last is not None else None


def _rect(area: Rect, box: Box, left: float, down: float) -> Rect:
    w, h = box
    return area[0] + left, area[3] - down - h, area[0] + left + w, area[3] - down


def _arrange(boxes: Sequence[Box], groups: list[range], area: Rect, by_row: bool,
             spread: bool) -> tuple[float, list[Rect]] | None:
    """``spread`` shares the spare paper out; otherwise all sits to the upper left."""
    along, across = (0, 1) if by_row else (1, 0)
    room = (area[2] - area[0], area[3] - area[1])
    depth = [max(boxes[i][across] for i in group) for group in groups]
    spare_across = room[across] - sum(depth) - GAP_IN * (len(groups) - 1)
    spare_along = [room[along] - sum(boxes[i][along] for i in group) - GAP_IN * (len(group) - 1)
                   for group in groups]
    if spare_across < -1e-6 or min(spare_along) < -1e-6:
        return None
    rects: dict[int, Rect] = {}
    pad = spare_across / (len(groups) + 1) if spread else 0.0
    at_across = pad
    for group, deep, spare in zip(groups, depth, spare_along, strict=True):
        step = spare / (len(group) + 1) if spread else 0.0
        at_along = step
        for i in group:
            left, down = (at_along, at_across) if by_row else (at_across, at_along)
            rects[i] = _rect(area, boxes[i], left, down)
            at_along += boxes[i][along] + GAP_IN + step
        at_across += deep + GAP_IN + pad
    air = min(spare_across / room[across], min(spare_along) / room[along])
    return air, [rects[i] for i in range(len(boxes))]
