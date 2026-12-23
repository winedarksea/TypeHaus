"""Finding clear paper on a section: names, keys and bubbles never print over the drawing."""

from __future__ import annotations

import math
from collections.abc import Callable, Iterable, Iterator
from contextlib import contextmanager

from shapely import STRtree
from shapely.geometry import LineString, Point, box
from shapely.geometry.base import BaseGeometry

from typehaus.emit.draw.scene import IRNode, Polyline, Pt
from typehaus.emit.draw.typography import model_in_per_pt
from typehaus.resolve.overlay import union_all

#: Width of a printed character per point of size, a little over what the sheet face sets.
_CHAR = 0.58
_SCRAP_IN = 1.0      #: a piece of a line this short between two labels is a speck, model inches

LEVEL_LINE = "level-line"   #: the tag of a level's own light line, broken like a line beyond
TEXTURE = "texture"         #: a material's own marks: lettering stands on them, and opens them


class ClearPaper:
    """What is already on the sheet, model inches at one scale. ``faint`` is what stands
    beyond a cut: kept clear of while there is room, and broken round the lettering if not."""

    def __init__(self, scale: float, drawn: Iterable[BaseGeometry],
                 faint: Iterable[BaseGeometry] = ()) -> None:
        self.scale = scale
        self.per_pt = model_in_per_pt(scale)
        self._tree = STRtree([shape for shape in drawn if not shape.is_empty])
        self._faint = STRtree([shape for shape in faint if not shape.is_empty])
        self._over_faint = False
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
        if over_drawing:
            return True
        return not (len(self._tree.query(shape, predicate="intersects")) or not self._over_faint
                    and len(self._faint.query(shape, predicate="intersects")))

    def faint_run(self, shape: BaseGeometry) -> float:
        """How much faint line runs through ``shape``, model inches."""
        return sum(self._faint.geometries[i].intersection(shape).length
                   for i in self._faint.query(shape, predicate="intersects"))

    @contextmanager
    def over_faint(self) -> Iterator[None]:
        """Lettering may stand on faint lines inside this block."""
        self._over_faint = True
        try:
            yield
        finally:
            self._over_faint = False

    def either(self, find: Callable[[], Pt | None]) -> Pt | None:
        """``find()`` on clear paper, else over the faint lines."""
        if (at := find()) is not None:
            return at
        with self.over_faint():
            return find()

    def text_box(self, at: Pt, text: str, pt: float, align: str = "center",
                 pad_pt: float = 2.0) -> BaseGeometry:
        w, h = self.text_size(text, pt)
        pad = pad_pt * self.per_pt
        left = {"center": at[0] - w / 2.0, "left": at[0], "right": at[0] - w}[align]
        return box(left - pad, at[1] - h / 2.0 - pad, left + w + pad, at[1] + h / 2.0 + pad)

    def beside(self, target: Pt, half: float, reach: float, *, prefer: Pt = (0.0, 0.0),
               near: float = 0.0, within: BaseGeometry | None = None,
               tall: float | None = None) -> Pt | None:
        """The nearest centre for a mark ``half`` wide each way whose leader to ``target``
        crosses no label. ``prefer`` leans the choice one way (a unit vector); ``tall`` makes
        it a line of lettering, half that high."""
        best: tuple[float, Pt] | None = None
        gap = max(near, (half if tall is None else tall) * 1.5)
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
                spot = Point(at).buffer(half) if tall is None else \
                    box(at[0] - half, at[1] - tall, at[0] + half, at[1] + tall)
                if tall is not None and spot.buffer(tall).contains(Point(target)):
                    continue
                if within is not None and not within.contains(spot):
                    continue
                if self.free(spot) and self.free(leader(target, at, half, tall),
                                                     over_drawing=True):
                    best = (cost, at)
        return best[1] if best is not None else None


def leader(target: Pt, centre: Pt, half: float, tall: float | None = None) -> BaseGeometry:
    """The line from a mark's rim to what it names."""
    if tall is not None:
        return LineString([centre, target]).difference(
            box(centre[0] - half, centre[1] - tall, centre[0] + half, centre[1] + tall))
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


def broken_round(nodes: Iterable[IRNode], layer: str, lettering: BaseGeometry) -> list[IRNode]:
    """``nodes`` with ``layer``'s lines, the level lines and the textures opened where ``lettering``
    stands."""
    out: list[IRNode] = []
    for node in nodes:
        if not isinstance(node, Polyline) or (
                node.layer != layer and node.tag not in (LEVEL_LINE, TEXTURE)):
            out.append(node)
            continue
        line = LineString([*node.points, node.points[0]] if node.closed else node.points)
        if not line.intersects(lettering):
            out.append(node)
            continue
        left = line.difference(lettering)
        out += [node.model_copy(update={"points": tuple(part.coords), "closed": False})
                for part in getattr(left, "geoms", (left,)) if part.length > _SCRAP_IN]
    return out
