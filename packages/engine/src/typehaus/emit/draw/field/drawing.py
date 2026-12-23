"""One drawing of a sheet at its true scale, ready to be framed whole or in parts.

Its plane is paper inches at that scale, the model's origin at (0, 0).
"""

from __future__ import annotations

import math
from collections import Counter
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, field, replace
from functools import cached_property
from typing import Any

from typehaus.emit.draw.keyed_notes import KEY_LAYER
from typehaus.emit.draw.lineweights import LIGHT
from typehaus.emit.draw.scene import (
    ArchDimension,
    Frame,
    IRNode,
    Leader,
    Polyline,
    Scene,
    Text,
)
from typehaus.emit.draw.scene_bounds import _LEADER_TEXT_H, _leader_align
from typehaus.emit.draw.sheet_geometry import Rect, overlaps
from typehaus.emit.draw.sheet_style import (
    BODY_FLOOR,
    DIMENSION,
    LABEL,
    MARK,
    ROOM_NAME,
    print_size_pt,
    text_width,
)
from typehaus.emit.draw.typography import DIM_STRING_PT, ROOM_NAME_PT, feet_inches_8th
from typehaus.emit.draw.view_caption import Caption

_AIR_IN = 0.05     #: round the ink, for the pen
_RUN_IN = 0.12     #: of a letter's height, that two lines may share
_BACKGROUND = ("-ANNO", "-CNTX", "-PATT")   #: layers of lines that say nothing by themselves
_WEIGHTS = {ROOM_NAME: 6.0, MARK: 3.0, LABEL: 1.0}


@dataclass(frozen=True)
class Drawing:
    id: str
    scene: Scene
    frame: Frame
    caption: Caption | None = None    #: ``None`` for a key that says its own name
    north: bool = False
    box: Rect | None = field(default=None)   #: model inches to keep to, else all it inks

    @property
    def per(self) -> float:
        """Paper inches to a model inch."""
        return self.frame.scale / 12.0

    @cached_property
    def _plane(self) -> Frame:
        return self.frame.model_copy(update={"viewport": (0.0, 0.0, 0.0, 0.0),
                                             "center": (0.0, 0.0)})

    @cached_property
    def letters(self) -> dict[int, tuple[Rect, float]]:
        """Node index -> its lettering's box and how much a cut through it matters."""
        out = {}
        for i, node in enumerate(self.scene.nodes):
            if getattr(node, "space", "model") == "model":
                found = _letter_box(node, self.per)
                if found is not None:
                    out[i] = found
        return out

    @cached_property
    def measured(self) -> dict[int, tuple[tuple[float, float], tuple[float, float]]]:
        """Dimension figure -> the two ends it measures between, paper inches."""
        from typehaus.emit.draw.field.figures import measured

        return measured(self)

    @cached_property
    def inked(self) -> list[tuple[int, Rect]]:
        """Node index and bounds of everything drawn; lettering as the print measures it."""
        from typehaus.emit.draw.stamp_clear import _shapes

        out = []
        for i, node in enumerate(self.scene.nodes):
            shapes = _shapes(node, self._plane, False)
            if i in self.letters:
                shapes = shapes[:-1]
                out.append((i, self.letters[i][0]))
            out += [(i, shape.bounds) for shape in shapes if not shape.is_empty]
        return out

    @cached_property
    def ink(self) -> Rect:
        """What it covers, held to ``box`` where the sheet crops it."""
        bounds = [b for _i, b in self.inked]
        ink = (min(b[0] for b in bounds) - _AIR_IN, min(b[1] for b in bounds) - _AIR_IN,
               max(b[2] for b in bounds) + _AIR_IN, max(b[3] for b in bounds) + _AIR_IN)
        if self.box is None:
            return ink
        crop = tuple(v * self.per for v in self.box)
        return (max(ink[0], crop[0]), max(ink[1], crop[1]),
                min(ink[2], crop[2]), min(ink[3], crop[3]))

    @property
    def size(self) -> tuple[float, float]:
        return self.ink[2] - self.ink[0], self.ink[3] - self.ink[1]

    @cached_property
    def _traced(self) -> tuple[Any, list[int], list[Any]]:
        """Everything drawn but lettering, true to its lines: a tree of it, the node each is of,
        and the shapes."""
        from shapely import STRtree

        from typehaus.emit.draw.stamp_clear import _shapes

        nodes, shapes = [], []
        for i, node in enumerate(self.scene.nodes):
            found = _shapes(node, self._plane, False)
            for shape in found[:-1] if i in self.letters else found:
                if not shape.is_empty:
                    nodes.append(i)
                    shapes.append(shape)
        return STRtree(shapes), nodes, shapes

    def drawn_in(self, rect: Rect, but: Sequence[Rect] = ()) -> list[int]:
        """The nodes whose lines show in ``rect`` outside ``but``."""
        from shapely import box

        area = box(rect[0] + _AIR_IN, rect[1] + _AIR_IN, rect[2] - _AIR_IN, rect[3] - _AIR_IN)
        for other in but:
            area = area.difference(box(*other))
        tree, nodes, _shapes = self._traced
        return [nodes[k] for k in tree.query(area, predicate="intersects")]

    def empty(self, rect: Rect) -> bool:
        """Whether nothing at all shows in ``rect``."""
        inner = (rect[0] + _AIR_IN, rect[1] + _AIR_IN, rect[2] - _AIR_IN, rect[3] - _AIR_IN)
        return not self.drawn_in(rect) and not any(
            overlaps(letters, inner) for letters, _w in self.letters.values())

    def within(self, rect: Rect) -> Rect | None:
        """The bounds of what shows in ``rect``."""
        from shapely import box, clip_by_rect

        tree, _nodes, shapes = self._traced
        found = [clip_by_rect(shapes[k], *rect).bounds for k in tree.query(box(*rect))]
        found = [b for b in found if len(b) == 4 and b[0] == b[0]]
        found += [(max(b[0], rect[0]), max(b[1], rect[1]), min(b[2], rect[2]), min(b[3], rect[3]))
                  for b, _w in self.letters.values() if overlaps(b, rect)]
        if not found:
            return None
        return (max(rect[0], min(b[0] for b in found) - _AIR_IN),
                max(rect[1], min(b[1] for b in found) - _AIR_IN),
                min(rect[2], max(b[2] for b in found) + _AIR_IN),
                min(rect[3], max(b[3] for b in found) + _AIR_IN))

    def says(self, window: Rect, core: Rect, others: Sequence[Rect]) -> bool:
        """Whether a page of ``core``, showing ``window``, gives the reader anything the pages
        that show ``others`` do not: lettering, or lines of the sheet's own subject. Walls drawn
        as background, dimension tails and fills are none."""
        from typehaus.emit.draw.field.tiles import inside

        if any(inside(letters, window) and overlaps(letters, core)
               and not any(inside(letters, other) for other in others)
               for letters, _w in self.letters.values()):
            return True
        return any(_speaks(self.scene.nodes[i]) for i in self.drawn_in(core, others))

    def missed(self, windows: Sequence[Rect]) -> int:
        """How many letterings ``windows`` do not show whole, and lines they do not show."""
        from typehaus.emit.draw.field.tiles import inside

        torn = sum(not any(inside(letters, window) for window in windows)
                   for letters, _w in self.letters.values() if inside(letters, self.ink))
        return torn + len({i for i in self.drawn_in(self.ink, windows)
                           if _speaks(self.scene.nodes[i])})

    @cached_property
    def subject(self) -> Rect:
        """The part of ``ink`` that holds its lettering, its dimensions and its own lines."""
        _tree, nodes, shapes = self._traced
        found = [letters for letters, _w in self.letters.values() if overlaps(letters, self.ink)]
        found += [shape.bounds for i, shape in zip(nodes, shapes, strict=True)
                  if _speaks(self.scene.nodes[i], ArchDimension)]
        if not found:
            return self.ink
        x0, y0, x1, y1 = self.ink
        return (max(x0, min(b[0] for b in found)), max(y0, min(b[1] for b in found)),
                min(x1, max(b[2] for b in found)), min(y1, max(b[3] for b in found)))

    def crowded(self) -> int:
        """Pairs of letterings that run into each other."""
        found = sorted(box for box, _w in self.letters.values())
        return sum(1 for i, a in enumerate(found) for b in _reached(found, i)
                   if min(a[3], b[3]) - max(a[1], b[1]) > _RUN_IN * min(a[3] - a[1], b[3] - b[1])
                   and a[2] - b[0] > _AIR_IN)

    def smallest_pt(self) -> float:
        """The least lettering it prints, points."""
        return min((size for node in self.scene.nodes
                    if (size := _size_pt(node, self.per)) is not None),
                   default=BODY_FLOOR.pt)

    def words(self) -> Counter[str]:
        """Every word lettered, however its lines wrap, and every dimension."""
        said: Counter[str] = Counter()
        for node in self.scene.nodes:
            if isinstance(node, (Text, Leader)):
                said.update((node.text if isinstance(node, Leader) else node.content).split())
            elif isinstance(node, ArchDimension):
                said[node.text or feet_inches_8th(math.dist(node.p0, node.p1))] += 1
        return said

    def part(self, window: Rect, others: Sequence[Rect] = (), air: float = 0.0) -> Scene:
        """The nodes that show in ``window``. Lettering its edge would cut, or that stands
        nearer than ``air`` to it, is left to the one of ``others`` that shows it whole: half a
        dimension reads as another dimension."""
        from typehaus.emit.draw.field.tiles import inside

        shown = {i for i, bounds in self.inked if overlaps(bounds, window)}
        clear = window[0] + air, window[1] + air, window[2] - air, window[3] - air
        nodes: list[IRNode] = []
        for i in sorted(shown):
            node = self.scene.nodes[i]
            letter = self.letters.get(i)
            if letter is not None and not inside(letter[0], clear) and any(
                    inside(letter[0], other) for other in others):
                node = _unlettered(node)
            if node is not None:
                nodes.append(node)
        # Its issues are the whole drawing's, recorded once (``pages.draw_page``).
        return self.scene.model_copy(update={"nodes": tuple(nodes), "notes": (),
                                             "print_issues": (), "annotation_diagnostics": ()})

    def marks(self, window: Rect | None = None) -> set[str]:
        """The keyed notes bubbled in ``window``."""
        return {node.content for i, node in enumerate(self.scene.nodes)
                if isinstance(node, Text) and node.layer == KEY_LAYER and (
                    window is None or overlaps(self.letters[i][0], window))}

    def with_scene(self, scene: Scene) -> Drawing:
        return replace(self, scene=scene)


def _speaks(node: IRNode, *also: type) -> bool:
    """Whether the lines of ``node`` say something by themselves."""
    return isinstance(node, also) or not (isinstance(node, (ArchDimension, Leader)) or any(
        mark in node.layer for mark in _BACKGROUND))


def _reached(found: Sequence[Rect], i: int) -> Iterator[Rect]:
    """The boxes after ``i`` that start before it ends; ``found`` sorted from the left."""
    for box in found[i + 1:]:
        if box[0] >= found[i][2]:
            return
        yield box


def _unlettered(node: IRNode) -> IRNode | None:
    if isinstance(node, Leader):
        return Polyline(points=(node.at, node.to), layer=node.layer, lineweight=LIGHT)
    if isinstance(node, ArchDimension):
        return node.model_copy(update={"text": " "})
    return None


def _size_pt(node: IRNode, per: float) -> float | None:
    if isinstance(node, ArchDimension):
        return print_size_pt(node.height_pt)
    if not isinstance(node, (Text, Leader)) or node.space != "model":
        return None
    if node.height_pt is not None:
        return print_size_pt(node.height_pt)
    return (node.height or _LEADER_TEXT_H) * per * 72.0


def _letter_box(node: IRNode, per: float) -> tuple[Rect, float] | None:
    pt = _size_pt(node, per)
    if pt is None:
        return None
    turn = 0.0
    if isinstance(node, ArchDimension):
        (x0, y0), (x1, y1) = node.p0, node.p1
        role, text = DIMENSION, node.text or feet_inches_8th(math.dist(node.p0, node.p1))
        wide, high = text_width(text, role, pt), pt * 1.25 / 72.0
        if abs(x1 - x0) < abs(y1 - y0):
            x, y = (x0 + node.offset) * per, ((y0 + y1) / 2.0 + node.text_along) * per
            return (x - high - 0.05, y - wide / 2.0, x, y + wide / 2.0), 3.0
        x, y = ((x0 + x1) / 2.0 + node.text_along) * per, (y0 + node.offset) * per
        return (x - wide / 2.0, y, x + wide / 2.0, y + high + 0.05), 3.0
    if isinstance(node, Leader):
        text, at, align = node.text, node.at, _leader_align(node)
    else:
        assert isinstance(node, Text)
        text, at, align, turn = node.content, node.anchor, node.align, node.rotation
    role = {ROOM_NAME_PT: ROOM_NAME, DIM_STRING_PT: MARK}.get(node.height_pt, LABEL)
    wide = text_width(text, role, pt)
    high = pt * 1.2 / 72.0 * (text.count("\n") + 1)
    x = {"left": 0.0, "center": -wide / 2.0, "right": -wide}[align]
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    corners = [(at[0] * per + u * c - v * s, at[1] * per + u * s + v * c)
               for u in (x, x + wide) for v in (-high / 2.0, high / 2.0)]
    us, vs = zip(*corners, strict=True)
    return (min(us), min(vs), max(us), max(vs)), _WEIGHTS[role]
