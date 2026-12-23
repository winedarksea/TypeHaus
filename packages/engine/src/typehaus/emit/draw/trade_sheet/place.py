"""Lettering a mark near what it names: beside it, else farther off on a leader."""

from __future__ import annotations

import logging
import math
from collections.abc import Sequence
from dataclasses import dataclass, field

from shapely.geometry import LineString, Point, box

from typehaus.emit.draw.floor_sheet.canvas import HARD, NOTE, TAG, Canvas, Style
from typehaus.emit.draw.lineweights import REFERENCE
from typehaus.emit.draw.print_report import Finding

_LOG = logging.getLogger(__name__)

LEADER = "A-ANNO-SYMB"
_TURNS = tuple(math.radians(a) for a in range(0, 360, 20))
_REACH_IN = (0.0, 0.05, 0.12, 0.2, 0.3, 0.42, 0.56, 0.72, 0.9, 1.15, 1.45, 1.8)
_LEAD_FROM_IN = 0.09        #: farther than this from its thing, a label takes a leader
_CROSS = 9.0                #: a leader across lettering or another leader
_INSIDE = HARD + 8.0        #: its own outline's body, and the ink a label may cover there
_PER_INCH = 6.0             #: what an inch of distance costs


@dataclass
class Labels:
    """The lettering of one plan, each placed clear of what is already there."""

    c: Canvas
    leads: list[LineString] = field(default_factory=list)
    boxes: list = field(default_factory=list)

    def near(self, targets: Sequence[tuple[float, float]], lines: Sequence[str] | str, *,
             clear_in: float = 0.05, style: Style = TAG, layer: str = "A-ANNO-TEXT",
             inside=None) -> bool:
        """Letter ``lines`` by the cheapest of ``targets`` (model inches); ``clear_in`` is the
        paper the thing itself takes round its target. ``inside`` is its outline: a label, or
        its mark alone, that fits there cannot be read as its neighbor's."""
        c = self.c
        lines = [lines] if isinstance(lines, str) else list(lines)
        if inside is not None and self._within(inside, lines, style, layer):
            return True
        styles = [style, *[NOTE] * (len(lines) - 1)]
        sizes = [c.size(t, s) for t, s in zip(lines, styles, strict=True)]
        w = max(s[0] for s in sizes) + 0.06 * c.per
        h = sum(s[1] for s in sizes)
        best = None
        for rank, target in enumerate(targets):
            if not c.holds(target):
                continue
            for reach in _REACH_IN:
                own = reach * _PER_INCH + 0.35 * min(rank, 6)
                if best is not None and own >= best[0]:
                    break
                for turn in _TURNS:
                    dx, dy = math.cos(turn), math.sin(turn)
                    off = (clear_in + reach) * c.per
                    # The box's near edge, not its middle, stands ``off`` from the thing.
                    at = (target[0] + dx * off + _side(dx) * w / 2.0,
                          target[1] + dy * off + _side(dy) * h / 2.0)
                    if c.window is not None and not (c.window[1] + h / 2.0 <= at[1]
                                                     <= c.window[3] - h / 2.0):
                        continue
                    total = own + c.cost((at[0] - w / 2, at[1] - h / 2,
                                          at[0] + w / 2, at[1] + h / 2))
                    if best is not None and total >= best[0]:
                        continue
                    lead = self._lead(target, at, w, h, clear_in)
                    if lead is not None:
                        total += 0.5 + _CROSS * self._crossed(lead)
                    if best is None or total < best[0]:
                        best = (total, at, lead)
        if best is None:
            return False
        if best[0] >= HARD:
            x, y = best[1]
            c.issues.append(Finding(_LOG, "overlap", " ".join(lines), "no clear paper",
                                    "no clear paper for %s", (" ".join(lines),),
                                    (x - w / 2, y - h / 2, x + w / 2, y + h / 2)))
        _cost, at, lead = best
        if lead is not None:
            c.line(list(lead.coords), LEADER, REFERENCE, soft=2.0)
            self.leads.append(lead)
        y = at[1] + h / 2.0
        for text, s, size in zip(lines, styles, sizes, strict=True):
            c.text((at[0], y - size[1] / 2.0), text, s, layer=layer)
            y -= size[1]
        self.boxes.append(box(at[0] - w / 2, at[1] - h / 2, at[0] + w / 2, at[1] + h / 2))
        return True

    def _within(self, shape, lines: list[str], style: Style, layer: str) -> bool:
        c = self.c
        x0, y0, x1, y1 = shape.bounds
        for words in dict.fromkeys((tuple(lines), tuple(lines[:1]))):
            styles = [style, *[NOTE] * (len(words) - 1)]
            sizes = [c.size(t, s) for t, s in zip(words, styles, strict=True)]
            w, h = max(s[0] for s in sizes) + 0.04 * c.per, sum(s[1] for s in sizes)
            for t in (0.5, 0.75, 0.25):
                x, y = (x0 + (x1 - x0) * t, (y0 + y1) / 2.0)
                own = box(x - w / 2, y - h / 2, x + w / 2, y + h / 2)
                if not c.holds((x, y)) or not shape.covers(own) or c.cost(own.bounds) > _INSIDE:
                    continue
                y += h / 2.0
                for text, s, size in zip(words, styles, sizes, strict=True):
                    c.text((x, y - size[1] / 2.0), text, s, layer=layer)
                    y -= size[1]
                self.boxes.append(own)
                return True
        return False

    def _lead(self, target, at, w: float, h: float, clear_in: float) -> LineString | None:
        c = self.c
        shape = box(at[0] - w / 2, at[1] - h / 2, at[0] + w / 2, at[1] + h / 2)
        gap = shape.distance(Point(target))
        if gap <= (clear_in + _LEAD_FROM_IN) * c.per:
            return None
        edge = min(((at[0] - w / 2, at[1]), (at[0] + w / 2, at[1]), (at[0], at[1] + h / 2),
                    (at[0], at[1] - h / 2)), key=lambda p: math.dist(p, target))
        run = math.dist(edge, target)
        back = min(clear_in * 0.8 * c.per, run / 2.0) / run
        tip = (target[0] + (edge[0] - target[0]) * back, target[1] + (edge[1] - target[1]) * back)
        return LineString([edge, tip])

    def _crossed(self, lead: LineString) -> int:
        return (sum(lead.crosses(other) for other in self.leads)
                + sum(lead.intersects(b) for b in self.boxes))


def _side(v: float) -> float:
    """Which edge of the box faces the target: hard over past 30 degrees, else its middle."""
    return 0.0 if abs(v) < 0.34 else math.copysign(1.0, v)


def along(path: Sequence[tuple[float, float]], per: float) -> list[tuple[float, float]]:
    """Places on a run to letter it, its longest leg's middle first."""
    legs = sorted(((math.dist(a, b), a, b) for a, b in zip(path, path[1:], strict=False)),
                  key=lambda leg: -leg[0])
    out: list[tuple[float, float]] = []
    for length, a, b in legs[:4]:
        steps = (0.5, 0.3, 0.7, 0.15, 0.85) if length > 0.8 * per else (0.5,)
        out += [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in steps]
    return out or [path[0]]
