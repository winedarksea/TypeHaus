"""Finding clear paper on a section: names, keys and bubbles never print over the drawing."""

from __future__ import annotations

import math
from collections.abc import Iterable

from shapely import STRtree
from shapely.geometry import LineString, Point, box
from shapely.geometry.base import BaseGeometry

from typehaus.emit.draw.scene import Pt
from typehaus.emit.draw.typography import model_in_per_pt
from typehaus.resolve.overlay import union_all

#: Width of a printed character per point of size, a little over what the sheet face sets.
_CHAR = 0.58


class ClearPaper:
    """What is already on the sheet, model inches at one scale."""

    def __init__(self, scale: float, drawn: Iterable[BaseGeometry]) -> None:
        self.per_pt = model_in_per_pt(scale)
        self._drawn = [shape for shape in drawn if not shape.is_empty]
        self._tree = STRtree(self._drawn)
        self._labels: list[BaseGeometry] = []
        self._leaders: list[BaseGeometry] = []

    def inches(self, paper_in: float) -> float:
        """Paper inches as model inches."""
        return paper_in * 72.0 * self.per_pt

    def text_size(self, text: str, pt: float) -> tuple[float, float]:
        lines = text.split("\n")
        return (max(map(len, lines)) * _CHAR * pt * self.per_pt,
                (1.0 + 1.35 * (len(lines) - 1)) * pt * self.per_pt)

    def take(self, shape: BaseGeometry) -> None:
        self._labels.append(shape)

    def labels(self) -> BaseGeometry:
        """Everything lettered so far, as one shape."""
        return union_all(self._labels)

    def take_line(self, shape: BaseGeometry) -> None:
        self._leaders.append(shape)

    def free(self, shape: BaseGeometry, over_drawing: bool = False) -> bool:
        if any(shape.intersects(other) for other in (*self._labels, *self._leaders)):
            return False
        return over_drawing or not len(self._tree.query(shape, predicate="intersects"))

    def text_box(self, at: Pt, text: str, pt: float, align: str = "center",
                 pad_pt: float = 2.0) -> BaseGeometry:
        w, h = self.text_size(text, pt)
        pad = pad_pt * self.per_pt
        left = {"center": at[0] - w / 2.0, "left": at[0], "right": at[0] - w}[align]
        return box(left - pad, at[1] - h / 2.0 - pad, left + w + pad, at[1] + h / 2.0 + pad)

    def beside(self, target: Pt, half: float, reach: float, *, prefer: Pt = (0.0, 0.0),
               near: float = 0.0, within: BaseGeometry | None = None) -> Pt | None:
        """The nearest centre for a mark ``half`` wide each way whose leader to ``target``
        crosses no label. ``prefer`` leans the choice one way (a unit vector)."""
        best: tuple[float, Pt] | None = None
        gap = max(near, half * 1.5)
        steps = 14
        for ring in range(steps + 1):
            distance = gap + (reach - gap) * ring / steps
            if best is not None and best[0] < distance - 0.6 * reach:
                break
            for k in range(32):
                angle = 2.0 * math.pi * k / 32
                ray = (math.cos(angle), math.sin(angle))
                at = (target[0] + distance * ray[0], target[1] + distance * ray[1])
                lean = 1.0 - (ray[0] * prefer[0] + ray[1] * prefer[1])
                cost = distance + 0.3 * reach * lean
                if best is not None and cost >= best[0]:
                    continue
                spot = Point(at).buffer(half)
                if within is not None and not within.contains(spot):
                    continue
                if self.free(spot) and self.free(leader(target, at, half), over_drawing=True):
                    best = (cost, at)
        return best[1] if best is not None else None


def leader(target: Pt, centre: Pt, half: float) -> BaseGeometry:
    """The line from a mark's rim to what it names."""
    length = math.dist(target, centre) or 1.0
    share = half / length
    rim = (centre[0] + (target[0] - centre[0]) * share, centre[1] + (target[1] - centre[1]) * share)
    return LineString([rim, target])


def spread(targets: list[float], heights: list[float]) -> list[float]:
    """Centres as near ``targets`` (ascending) as boxes ``heights`` tall can stand in order."""
    offsets, run = [], 0.0
    for i, height in enumerate(heights):
        run += height / 2.0 + (heights[i - 1] / 2.0 if i else 0.0)
        offsets.append(run)
    blocks: list[list[float]] = []   # [mean, count]
    for target, offset in zip(targets, offsets, strict=True):
        blocks.append([target - offset, 1.0])
        while len(blocks) > 1 and blocks[-2][0] > blocks[-1][0]:
            mean, count = blocks.pop()
            total = blocks[-1][1] + count
            blocks[-1] = [(blocks[-1][0] * blocks[-1][1] + mean * count) / total, total]
    means = [mean for mean, count in blocks for _ in range(int(count))]
    return [mean + offset for mean, offset in zip(means, offsets, strict=True)]
