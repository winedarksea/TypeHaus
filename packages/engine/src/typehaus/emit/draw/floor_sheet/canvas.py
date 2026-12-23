"""Ink and lettering at one printed scale: what is drawn, what a label must clear, what yields.

Coordinates are model inches; ``per`` is model inches to a paper inch. Linework under a label is
cut away when the canvas is finished, so nothing prints through lettering.
"""

from __future__ import annotations

import logging
import math
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, replace

from shapely.geometry import LineString, Point, Polygon, box
from shapely.strtree import STRtree

from typehaus.emit.draw.lineweights import LIGHT
from typehaus.emit.draw.print_report import DimensionKind, Finding, Kind, emit
from typehaus.emit.draw.scene import Hatch, IRNode, Polyline, Text
from typehaus.emit.draw.sheet_style import LABEL, MARK, ROOM_NAME, TextRole, text_width
from typehaus.resolve.overlay import union_all

Pt = tuple[float, float]
Box = tuple[float, float, float, float]

#: (role, scene ``height_pt``, printed points): the writer reads the role off the height.
NAME = (ROOM_NAME, 12.0, 12.0)
TAG = (MARK, 9.5, 10.0)
NOTE = (LABEL, 9.0, 9.0)
Style = tuple[TextRole, float, float]

HARD = 1000.0
_LOG = logging.getLogger(__name__)
_PITCH = 1.22 / 72.0   #: line pitch, inches a point
_CLEAR_IN = 0.03       #: air kept round lettering


@dataclass(frozen=True)
class Ink:
    line: LineString
    layer: str
    weight: float
    linetype: str
    fixed: bool        #: prints through nothing and is never cut for a label


class Canvas:
    def __init__(self, scale: float, window: Box | None = None, clip=None) -> None:
        """``clip`` is an exact outline inside ``window``, for a plan cut out at its walls."""
        self.scale, self.per = scale, 12.0 / scale
        self.window = window
        self.clip = clip if clip is not None else box(*window) if window else None
        self.nodes: list[IRNode] = []
        self.ink: list[Ink] = []
        self._texts: list[Text] = []
        self._masks: list[Polygon] = []
        self._things: list = []
        self._weights: list[float] = []
        self._tree: STRtree | None = None
        self.name = ""                  #: the drawing, for a warning
        self.issues: list[Finding] = []   #: reported if this canvas is the one drawn

    # ---------------------------------------------------------------- drawing
    def holds(self, at: Pt) -> bool:
        return self.clip is None or self.clip.intersects(Point(at))

    def line(self, points: Sequence[Pt], layer: str, weight: float = LIGHT, *,
             closed: bool = False, linetype: str = "CONTINUOUS", soft: float = 0.0,
             fixed: bool = False, anywhere: bool = False) -> None:
        """A stroke; ``soft`` is what an inch of it costs a label that covers it."""
        ring = [*points, points[0]] if closed else list(points)
        if len(ring) < 2:
            return
        shape = LineString(ring)
        if self.clip is not None and not anywhere:
            shape = shape.intersection(self.clip)
        for part in _lines(shape):
            self.ink.append(Ink(part, layer, weight, linetype, fixed))
            if soft:
                self.keep_clear(part, soft)

    def fill(self, shape, color: str, pattern: str = "SOLID") -> None:
        if self.clip is not None:
            shape = shape.intersection(self.clip)
        for part in polygons(shape):
            for piece in _without_holes(part):
                self.nodes.append(Hatch(boundary=tuple(piece.exterior.coords[:-1]),
                                        pattern=pattern, layer="A-WALL-PATT", fill=color))

    def text(self, at: Pt, content: str, style: Style = NOTE, *, align: str = "center",
             rotation: float = 0.0, layer: str = "A-ANNO-TEXT", hard: bool = True) -> Box:
        self._texts.append(Text(anchor=at, content=content, height_pt=style[1], layer=layer,
                                align=align, rotation=rotation))
        bounds = self.extent(at, content, style, align, rotation)
        self.mask(bounds, hard=hard)
        return bounds

    def mask(self, bounds: Box, *, hard: bool = True) -> None:
        shape = box(*bounds)
        self._masks.append(shape)
        if hard:
            self.keep_clear(shape, HARD)

    # ---------------------------------------------------------------- measuring
    def size(self, content: str, style: Style) -> tuple[float, float]:
        """Width and height of lettering, model inches."""
        role, _pt, printed = style
        return (text_width(content, role, printed) * self.per, printed * _PITCH * self.per)

    def extent(self, at: Pt, content: str, style: Style, align: str = "center",
               rotation: float = 0.0) -> Box:
        w, h = self.size(content, style)
        clear = _CLEAR_IN * self.per
        x0 = {"left": 0.0, "center": -w / 2.0, "right": -w}[align]
        if abs(rotation) > 45.0:
            return (at[0] - h / 2.0, at[1] + x0 - clear, at[0] + h / 2.0,
                    at[1] + x0 + w + clear)
        return (at[0] + x0 - clear, at[1] - h / 2.0, at[0] + x0 + w + clear, at[1] + h / 2.0)

    # ---------------------------------------------------------------- placing
    def keep_clear(self, shape, weight: float) -> None:
        self._things.append(shape)
        self._weights.append(weight)
        self._tree = None

    def cost(self, bounds: Box) -> float:
        """``HARD`` for each thing nothing may cover, plus the soft ink under ``bounds``."""
        if self._tree is None:
            self._tree = STRtree(self._things)
        shape, total = box(*bounds), 0.0
        for index in self._tree.query(shape, predicate="intersects"):
            weight = self._weights[index]
            if weight >= HARD:
                common = self._things[index].intersection(shape)
                total += weight if common.area > 1e-6 or common.length > 1e-6 else 0.0
            else:
                total += weight * self._things[index].intersection(shape).length / self.per
        return total

    def crosses(self, a: Pt, b: Pt, walls=None, least: float = HARD) -> int:
        """How many small hard things, marks and lettering, a line would run through; the
        pieces of ``walls`` are not counted. ``least`` counts softer shapes too."""
        if self._tree is None:
            self._tree = STRtree(self._things)
        line, small = LineString([a, b]), (0.6 * self.per) ** 2
        return sum(self._weights[i] >= least and 0.0 < self._things[i].area < small
                   and not (walls is not None
                            and walls.contains(self._things[i].representative_point()))
                   for i in self._tree.query(line, predicate="intersects"))

    def through(self, a: Pt, b: Pt) -> float:
        """How much of a line, paper inches, runs through walls and other large hard things."""
        if self._tree is None:
            self._tree = STRtree(self._things)
        line, small = LineString([a, b]), (0.6 * self.per) ** 2
        return sum(self._things[i].intersection(line).length
                   for i in self._tree.query(line, predicate="intersects")
                   if self._weights[i] >= HARD and self._things[i].area >= small) / self.per

    def best(self, size: tuple[float, float], spots: Iterable[tuple[Pt, float]],
             ) -> tuple[Pt, float] | None:
        """The cheapest centre for a ``size`` block of ``(centre, own cost)`` spots."""
        w, h = size[0] / 2.0, size[1] / 2.0
        found = None
        for at, own in spots:
            if found is not None and own >= found[1]:
                continue
            total = own + self.cost((at[0] - w, at[1] - h, at[0] + w, at[1] + h))
            if found is None or total < found[1] - 1e-9:
                found = (at, total)
        return found

    def lose(self, what: str, near: Box | None = None, *, kind: Kind = "lost",
             detail: str = "no clear paper", dimension_kind: DimensionKind | None = None) -> None:
        """No clear paper was found for ``what``, wanted at ``near``."""
        self.issues.append(Finding(_LOG, kind, what, detail, box=near,
                                   dimension_kind=dimension_kind))

    # ---------------------------------------------------------------- finishing
    def boxes(self) -> list[Box]:
        return [i.line.bounds for i in self.ink] + [m.bounds for m in self._masks]

    def bounds(self) -> Box | None:
        boxes = self.boxes()
        if not boxes:
            return None
        return (min(b[0] for b in boxes), min(b[1] for b in boxes),
                max(b[2] for b in boxes), max(b[3] for b in boxes))

    def finished(self) -> list[IRNode]:
        """Fills, then linework cut round every label, then lettering."""
        for found in dict.fromkeys(self.issues):
            emit(found if found.message else replace(
                found, message="%s: no clear paper for %r",
                args=(self.name or "plan", found.what)))
        out = list(self.nodes)
        tree = STRtree(self._masks) if self._masks else None
        for ink in self.ink:
            shape = ink.line
            if tree is not None and not ink.fixed:
                hit = [self._masks[i] for i in tree.query(shape, predicate="intersects")]
                if hit:
                    shape = shape.difference(union_all(hit))
            out += [Polyline(points=tuple(part.coords), layer=ink.layer, lineweight=ink.weight,
                             linetype=ink.linetype) for part in _lines(shape)
                    if part.length > 0.01]
        return [*out, *self._texts]


def polygons(shape) -> list[Polygon]:
    return [p for p in getattr(shape, "geoms", (shape,))
            if isinstance(p, Polygon) and not p.is_empty]


def _lines(shape) -> list[LineString]:
    return [p for p in getattr(shape, "geoms", (shape,))
            if isinstance(p, LineString) and not p.is_empty and p.length > 0.0]


def _without_holes(shape: Polygon) -> list[Polygon]:
    """``shape`` cut through its holes: a scene fill is one ring."""
    if not shape.interiors:
        return [shape]
    x0, y0, x1, y1 = shape.bounds
    x = Polygon(shape.interiors[0]).centroid.x
    halves = (box(x0, y0, x, y1), box(x, y0, x1, y1))
    return [piece for half in halves for part in polygons(shape.intersection(half))
            for piece in _without_holes(part)]


def pill(at: Pt, w: float, h: float, door: bool) -> list[Pt]:
    """A mark's outline: the door hexagon and the window circle, drawn out to their lettering."""
    x, y = at
    if door:
        nose = h * 0.32
        return [(x - w / 2, y), (x - w / 2 + nose, y + h / 2), (x + w / 2 - nose, y + h / 2),
                (x + w / 2, y), (x + w / 2 - nose, y - h / 2), (x - w / 2 + nose, y - h / 2)]
    r, reach = h / 2.0, max(w / 2.0 - h / 2.0, 0.0)
    out = []
    for side, start in ((1.0, -90.0), (-1.0, 90.0)):
        out += [(x + side * reach + r * math.cos(math.radians(start + a)),
                 y + r * math.sin(math.radians(start + a))) for a in range(0, 181, 15)]
    return out
