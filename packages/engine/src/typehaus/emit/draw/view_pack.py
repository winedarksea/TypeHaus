"""Placing several views on one sheet, in the order the house lists them."""

from __future__ import annotations

from collections.abc import Iterator, Sequence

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
        for groups in _splits(len(boxes)):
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


def _splits(count: int) -> Iterator[list[range]]:
    """Every way to cut ``count`` views in order into rows, fewest rows first."""
    cuts = sorted(range(1 << (count - 1)), key=lambda mask: (bin(mask).count("1"), mask))
    for mask in cuts:
        edges = [0, *(i + 1 for i in range(count - 1) if mask >> i & 1), count]
        yield [range(a, b) for a, b in zip(edges, edges[1:], strict=False)]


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
            w, h = boxes[i]
            rects[i] = (area[0] + left, area[3] - down - h, area[0] + left + w, area[3] - down)
            at_along += boxes[i][along] + GAP_IN + step
        at_across += deep + GAP_IN + pad
    air = min(spare_across / room[across], min(spare_along) / room[along])
    return air, [rects[i] for i in range(len(boxes))]
