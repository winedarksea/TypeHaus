"""Windows on a drawing its own sheet has made: the wall, floor or corner one task page is about.

Nothing is drawn again. A crop is the sheet's own lines and lettering inside a rectangle; words
and marks its edge would cut are left to the sheet.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, replace

from typehaus.emit.draw.field.drawing import Drawing
from typehaus.emit.draw.field.figures import left_over
from typehaus.emit.draw.field.figures import ticks as ticks_of
from typehaus.emit.draw.field.tiles import inside
from typehaus.emit.draw.lineweights import LIGHT
from typehaus.emit.draw.scene import Polyline, Text
from typehaus.emit.draw.sheet_geometry import Rect
from typehaus.emit.draw.view_caption import Caption
from typehaus.quantities import M_PER_IN
from typehaus.resolve import compass
from typehaus.resolve.geometry import opening_center

_FRAME_IN = 0.01
AIR_IN = 0.05         #: lettering stands about this far inside a window's edge
PAST_IN = 0.55        #: shown past a string, a corner or the last opening
_SMALL_IN = 0.75      #: a closed figure this small is a mark, whole or not at all
_LINE_IN = 0.24       #: two lines of one tag stand this near
_JOIN_IN = 0.25       #: between a wall and strings drawn far outside it
_DEEP_IN = 2.8        #: the most floor worth showing inside a wall
_FAR_IN = 1.4         #: strings further out than this are brought in
_FIGURE_IN = 0.30     #: a string's figures stand within this of its line
_ONE_LINE_IN = 0.40   #: walls this near one line are one wall
WEST, SOUTH, EAST, NORTH = range(4)


class Window(Drawing):
    """A drawing whose edge is where it was cut, whatever is drawn there."""

    @property
    def ink(self) -> Rect:   # type: ignore[override]
        assert self.box is not None
        x0, y0, x1, y1 = (v * self.per for v in self.box)
        return x0, y0, x1, y1


@dataclass(frozen=True)
class TaskCaption(Caption):
    """A caption that says which numbered drawing this is part of."""

    source: str = ""

    @property
    def called(self) -> str:
        return f"FROM {self.source}" if self.source else ""


def window(drawing: Drawing, rect: Rect) -> Window:
    """``rect`` (paper inches of the drawing's plane) of ``drawing``, in a thin frame."""
    part = drawing.part(rect, (_everywhere(drawing, rect),), AIR_IN)
    per = drawing.per
    here = {id(node) for node in part.nodes}
    words = [node for node in drawing.scene.nodes if isinstance(node, Text)]
    lost = [word for word in words if id(word) not in here]
    cut = {id(node): found for node in part.nodes
           if (found := _cut_mark(node, rect, per, words, lost)) is not None}
    drawn = {id(node) for node in drawing.scene.nodes}   # not a leader that lost its words
    nodes = [node for node in part.nodes if id(node) in drawn and id(node) not in cut
             and not (isinstance(node, Text) and any(
                 _holds(b, node, per) for b in cut.values()))]
    nodes = _whole_tags(nodes, drawing)
    # A figure whose string runs off the edge is read against the wrong tick.
    opened = {i for i, ends in drawing.measured.items()
              if not all(inside((*end, *end), rect) for end in ends)}
    kept = {id(node) for node in nodes}
    opened |= left_over(drawing, opened,
                        {i for i, node in enumerate(drawing.scene.nodes) if id(node) in kept})
    idle = {id(drawing.scene.nodes[i]) for i in opened}
    nodes = [node for node in nodes if id(node) not in idle]
    x0, y0, x1, y1 = (v / per for v in rect)
    d = _FRAME_IN / per
    nodes.append(Polyline(points=((x0 + d, y0 + d), (x1 - d, y0 + d), (x1 - d, y1 - d),
                                  (x0 + d, y1 - d)), closed=True, layer="A-ANNO-MTCH",
                          lineweight=LIGHT))
    return Window(drawing.id, part.model_copy(update={"nodes": tuple(nodes)}), drawing.frame,
                  None, drawing.north, (x0, y0, x1, y1))


def shows(rect: Rect, box: Rect) -> bool:
    """Whether a window on ``rect`` keeps the lettering in ``box``."""
    return inside(box, (rect[0] + AIR_IN, rect[1] + AIR_IN, rect[2] - AIR_IN, rect[3] - AIR_IN))


def _whole_tags(nodes: list, drawing: Drawing) -> list:
    """``nodes`` without the lines of a stacked tag (a room's name, area, ceiling) that lost
    another line to the edge."""
    per = drawing.per
    kept = {id(node) for node in nodes}
    gone = [n for n in drawing.scene.nodes if isinstance(n, Text) and id(n) not in kept]
    while gone:
        lost = gone.pop()
        torn = [n for n in nodes if isinstance(n, Text) and n.layer == lost.layer
                and abs(n.anchor[0] - lost.anchor[0]) * per < 0.02
                and abs(n.anchor[1] - lost.anchor[1]) * per < _LINE_IN]
        gone += torn
        ids = {id(n) for n in torn}
        nodes = [n for n in nodes if id(n) not in ids]
    return nodes


def _everywhere(drawing: Drawing, rect: Rect) -> Rect:
    x0, y0, x1, y1 = drawing.ink
    return (min(x0, rect[0]) - 99.0, min(y0, rect[1]) - 99.0,
            max(x1, rect[2]) + 99.0, max(y1, rect[3]) + 99.0)


def _cut_mark(node, rect: Rect, per: float, words: Sequence[Text],
              lost: Sequence[Text]) -> Rect | None:
    """The bounds of ``node`` where it is the ring round a mark that ``rect`` does not hold
    whole."""
    if not isinstance(node, Polyline) or not (
            node.closed or len(node.points) > 3 and node.points[0] == node.points[-1]):
        return None
    us, vs = zip(*((x * per, y * per) for x, y in node.points), strict=True)
    bounds = (min(us), min(vs), max(us), max(vs))
    if max(bounds[2] - bounds[0], bounds[3] - bounds[1]) >= _SMALL_IN or (
            inside(bounds, rect) and not any(_holds(bounds, word, per) for word in lost)):
        return None
    ring = "-ANNO" in node.layer or any(_holds(bounds, word, per) for word in words)
    return bounds if ring else None


def _holds(bounds: Rect, node: Text, per: float) -> bool:
    x, y = node.anchor[0] * per, node.anchor[1] * per
    return bounds[0] < x < bounds[2] and bounds[1] < y < bounds[3]


# --- along an outside wall ---------------------------------------------------------------


@dataclass(frozen=True)
class WallCrop:
    """One stretch of an outside wall: ``rects`` from outdoors in, all of one length."""

    side: int                 #: the way outdoors is, ``WEST`` … ``NORTH``
    rects: tuple[Rect, ...]
    deep: float               #: how much more floor could be shown inside

    @property
    def upright(self) -> bool:
        return self.side in (WEST, EAST)

    def size(self) -> tuple[float, float]:
        across = 1 - self.side % 2
        w = [r[2] - r[0] for r in self.rects]
        h = [r[3] - r[1] for r in self.rects]
        return (sum(w) + _JOIN_IN * (len(w) - 1), max(h)) if across else (
            max(w), sum(h) + _JOIN_IN * (len(h) - 1))

    def deeper(self, by: float) -> WallCrop:
        """With ``by`` more of the floor inside, as far as there is any."""
        *outer, last = self.rects
        x0, y0, x1, y1 = last
        by = max(0.0, min(by, self.deep))
        grown = {WEST: (x0, y0, x1 + by, y1), EAST: (x0 - by, y0, x1, y1),
                 SOUTH: (x0, y0, x1, y1 + by), NORTH: (x0, y0 - by, x1, y1)}[self.side]
        return replace(self, rects=(*outer, grown), deep=self.deep - by)

    def placed(self, drawing: Drawing, x: float, top: float) -> list[tuple[Window, Rect]]:
        """Its windows on the page, upper left at ``(x, top)``."""
        out = []
        for rect in self.rects if self.side in (WEST, NORTH) else self.rects[::-1]:
            w, h = rect[2] - rect[0], rect[3] - rect[1]
            out.append((window(drawing, rect), (x, top - h, x + w, top)))
            if self.upright:
                x += w + _JOIN_IN
            else:
                top -= h + _JOIN_IN
        return out


def outdoors(model, opening) -> int:
    """The way outdoors is from an outside opening, on paper."""
    nx, ny = compass.wall_outward_normal(model.wall(opening.host_wall), model)
    if abs(nx) >= abs(ny):
        return EAST if nx > 0 else WEST
    return NORTH if ny > 0 else SOUTH


def wall_lines(model, plan: Drawing, openings: Sequence) -> list[tuple[int, list]]:
    """``(side, openings)`` a wall line, each group in one plane of the outside."""
    out: list[tuple[int, float, list]] = []
    for opening in openings:
        side = outdoors(model, opening)
        at = center_of(model, plan, opening)[side % 2]
        same = next((g for g in out if g[0] == side and abs(g[1] - at) < _ONE_LINE_IN), None)
        if same is None:
            out.append((side, at, [opening]))
        else:
            same[2].append(opening)
    return [(side, found) for side, _at_, found in out]


def center_of(model, plan: Drawing, opening) -> tuple[float, float]:
    """The middle of an opening on ``plan``'s plane, paper inches."""
    x, y = opening_center(model.wall(opening.host_wall), opening)
    return x / M_PER_IN * plan.per, y / M_PER_IN * plan.per


def wall_crops(model, storeys: frozenset[str], plan: Drawing, side: int, openings: Sequence,
               room: float, inner: float, apart: float = 99.0, from_corner: bool = True,
               ) -> list[WallCrop] | None:
    """The stretches of one wall line that show ``openings``, each with the corner or inside
    wall its string is measured from (``None`` where ``room`` does not hold it), or unless
    ``from_corner`` the next opening, and ``inner`` inches of floor inside. Openings further
    than ``apart`` from each other are in different ones, and none is longer than ``room``."""
    along, across = 1 - side % 2, side % 2
    out = -1.0 if side in (WEST, SOUTH) else 1.0
    walls = _on_line(model, storeys, plan, side, openings)
    face = max(b[across + 2] * out if out > 0 else b[across] * out for b in walls.values()) * out
    back = min(b[across] * out if out > 0 else b[across + 2] * out for b in walls.values()) * out
    low = min(b[along] for b in walls.values())
    high = max(b[along + 2] for b in walls.values())
    spans = sorted(_span(model, plan, o, along) for o in openings)
    others = [_span(model, plan, o, along) for o in model.openings if o.host_wall in walls]
    groups = [[spans[0]]]
    for span in spans[1:]:
        if span[0] - groups[-1][-1][1] > apart or span[1] - groups[-1][0][0] + 2 * PAST_IN > room:
            groups.append([span])
        else:
            groups[-1].append(span)

    def reach(group: Sequence[tuple[float, float]], corner: bool = True,
              by: tuple[float, float] | None = None) -> tuple[float, float] | None:
        """``group`` and the nearest place its string is measured from that ``room`` holds: a
        corner, an inside wall or the opening ``by`` it, or without ``corner`` any opening."""
        first, last = group[0][0], group[-1][1]
        points = _strings(plan, side, face, group)[1] or [sum(o) / 2.0 for o in others]
        fixed = [v for v in points if not corner or not any(
            abs(v - at_) < 0.04 for p, q in others for at_ in (p, (p + q) / 2.0, q))
            or by and by[0] - 0.04 < v < by[1] + 0.04]
        for near in sorted((max([low, *(v for v in fixed if low < v < first - 0.1)]),
                            min([high, *(v for v in fixed if last + 0.1 < v < high)])),
                           key=lambda v: max(first - v, v - last)):
            if max(last, near) - min(first, near) + 2 * PAST_IN <= room:
                return min(first, near), max(last, near)
        return None

    def stretches(group: list) -> list[tuple[list, tuple[float, float]]] | None:
        """``group`` whole, or one too long to reach a corner in two that do, the second by way
        of the first."""
        if not from_corner:
            return [(group, reach(group, False) or (group[0][0], group[-1][1]))]
        if whole := reach(group):
            return [(group, whole)]
        ways = []
        for i in range(1, len(group)):
            a, b = group[:i], group[i:]
            low_, high_ = reach(a), reach(b)
            low_, high_ = low_ or high_ and reach(a, by=b[0]), high_ or low_ and reach(b, by=a[-1])
            if low_ and high_:
                ways.append([(a, low_), (b, high_)])
        return min(ways, key=lambda two: sum(q - p for _g, (p, q) in two), default=None)

    found = [stretches(group) for group in groups]
    if None in found:
        return None
    shown: list[tuple[list, tuple[float, float]]] = []
    for group, (a, b) in (pair for pairs in found for pair in pairs or ()):
        if shown and a < shown[-1][1][1] and (
                max(b, shown[-1][1][1]) - min(a, shown[-1][1][0]) + 2 * PAST_IN <= room):
            before, (c, d) = shown.pop()   # over one another: one stretch
            group, a, b = [*before, *group], min(a, c), max(b, d)
        shown.append((group, (a, b)))
    crops = []
    for group, (a, b) in shown:
        string, _ticks = _strings(plan, side, face, group)
        a, b = max(a - PAST_IN, low - PAST_IN), min(b + PAST_IN, high + PAST_IN)
        crops.append(WallCrop(side, _bands(side, a, b, face, back, string, inner),
                              min(_DEEP_IN, _behind(plan, side, back)) - inner))
    return crops if side in (SOUTH, NORTH) else crops[::-1]


def _span(model, plan: Drawing, opening, along: int) -> tuple[float, float]:
    middle = center_of(model, plan, opening)[along]
    half = opening.width_m / 2.0 / M_PER_IN * plan.per
    return middle - half, middle + half


def _bands(side: int, a: float, b: float, face: float, back: float, string: float | None,
           inner: float) -> tuple[Rect, ...]:
    out = -1.0 if side in (WEST, SOUTH) else 1.0

    def rect(p: float, q: float) -> Rect:
        p, q = sorted((p, q))
        return (p, a, q, b) if side % 2 == 0 else (a, p, b, q)

    inside_ = back - out * inner
    if string is None:
        return (rect(face + out * 0.8, inside_),)
    if (string - face) * out <= _FAR_IN:
        return (rect(string + out * _FIGURE_IN, inside_),)
    return (rect(string + out * _FIGURE_IN, string - out * _FIGURE_IN),
            rect(face + out * 0.62, inside_))


def _behind(plan: Drawing, side: int, back: float) -> float:
    """How far the drawing goes on inside the wall."""
    x0, y0, x1, y1 = plan.ink
    return {WEST: x1 - back, EAST: back - x0, SOUTH: y1 - back, NORTH: back - y0}[side]


def _on_line(model, storeys: frozenset[str], plan: Drawing, side: int, openings,
             ) -> dict[str, Rect]:
    """The bounds, by tag, of every wall in line with the openings' on their side of it."""
    hosts = {o.host_wall for o in openings}
    bounds = {}
    for wall in model.walls:
        if wall.storey in storeys or wall.tag in hosts:
            points = [p for layer in wall.layers for p in layer.polygon] or list(wall.axis)
            us, vs = zip(*((x / M_PER_IN * plan.per, y / M_PER_IN * plan.per)
                           for x, y in points), strict=True)
            bounds[wall.tag] = (min(us), min(vs), max(us), max(vs))
    own = {tag: bounds[tag] for tag in hosts}
    along, across = 1 - side % 2, side % 2
    lo = min(b[across] for b in own.values())
    hi = max(b[across + 2] for b in own.values())
    line = {tag: b for tag, b in bounds.items()
            if b[along + 2] - b[along] > b[across + 2] - b[across]
            and b[across] > lo - _ONE_LINE_IN and b[across + 2] < hi + _ONE_LINE_IN}
    found, grew = own, True
    while grew:   # and joined to them end to end
        ends = min(b[along] for b in found.values()), max(b[along + 2] for b in found.values())
        more = {tag: b for tag, b in line.items() if tag not in found
                and b[along] < ends[1] + 0.3 and b[along + 2] > ends[0] - 0.3}
        found, grew = found | more, bool(more)
    return found


def _strings(plan: Drawing, side: int, face: float, spans: Sequence[tuple[float, float]],
             ) -> tuple[float | None, list[float]]:
    """The nearest string outside the wall that sets out the most of ``spans`` by their
    middles or edges, and its ticks along the wall."""
    across, along = side % 2, 1 - side % 2
    out = -1.0 if side in (WEST, SOUTH) else 1.0
    ticks: dict[float, set[float]] = {}
    for tick in ticks_of(plan):
        if (tick[across] - face) * out > 0.05:
            ticks.setdefault(round(tick[across], 2), set()).add(tick[along])

    def told(string: float) -> int:
        def on(at_: float) -> bool:
            return any(abs(t - at_) < 0.04 for t in ticks[string])

        return sum(on((a + b) / 2.0) or on(a) and on(b) for a, b in spans)

    best = max(ticks, key=lambda v: (told(v), -(v - face) * out), default=None)
    if best is None or not told(best):
        return None, []
    return best, sorted(ticks[best])


# --- inside the house ----------------------------------------------------------------------


@dataclass(frozen=True)
class RoomCrop:
    """The floor round some doors."""

    rect: Rect
    most: Rect        #: the floor there is to show

    def size(self) -> tuple[float, float]:
        return self.rect[2] - self.rect[0], self.rect[3] - self.rect[1]

    def deeper(self, by: float) -> RoomCrop:
        x0, y0, x1, y1 = (v + d for v, d in zip(self.rect, (-by / 2, -by / 2, by / 2, by / 2),
                                                strict=True))
        a, b, c, d = self.most
        return replace(self, rect=(max(a, x0), max(b, y0), min(c, x1), min(d, y1)))

    def placed(self, drawing: Drawing, x: float, top: float) -> list[tuple[Window, Rect]]:
        w, h = self.size()
        return [(window(drawing, self.rect), (x, top - h, x + w, top))]


def room_crop(model, storeys: frozenset[str], plan: Drawing, openings: Sequence,
              around: float) -> RoomCrop:
    """The floor within ``around`` inches of ``openings``, no further than the walls."""
    at = [center_of(model, plan, o) for o in openings]
    points = [(x / M_PER_IN * plan.per, y / M_PER_IN * plan.per) for wall in model.walls
              if wall.storey in storeys for layer in wall.layers for x, y in layer.polygon]
    us, vs = zip(*points, strict=True)
    ink = plan.ink
    most = (max(ink[0], min(us) - 0.1), max(ink[1], min(vs) - 0.1),
            min(ink[2], max(us) + 0.1), min(ink[3], max(vs) + 0.1))
    half = max(o.width_m for o in openings) / 2.0 / M_PER_IN * plan.per + around
    return RoomCrop((max(most[0], min(x for x, _y in at) - half),
                     max(most[1], min(y for _x, y in at) - half),
                     min(most[2], max(x for x, _y in at) + half),
                     min(most[3], max(y for _x, y in at) + half)), most)
