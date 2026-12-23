"""What each figure of a drawing's dimension strings measures, from the ticks it stands by."""

from __future__ import annotations

from typing import TYPE_CHECKING

from typehaus.emit.draw.scene import ArchDimension, Polyline, Text
from typehaus.emit.draw.typography import feet_inches_8th

if TYPE_CHECKING:
    from typehaus.emit.draw.field.drawing import Drawing

DIMS_LAYER = "A-ANNO-DIMS"
_TICK_IN = 0.3        #: the longest tick of a string
_BESIDE_IN = 0.2      #: a figure stands this near its line
_ALONG_IN = 1.2       #: and a short span's this near its middle
_LINE_IN = 0.01

Point = tuple[float, float]


def ticks(drawing: Drawing) -> list[Point]:
    """The middle of every tick of its strings, paper inches."""
    out = []
    for node in drawing.scene.nodes:
        if isinstance(node, Polyline) and node.layer == DIMS_LAYER and len(node.points) == 2:
            (a, b), (c, d) = (tuple(v * drawing.per for v in point) for point in node.points)
            if min(abs(a - c), abs(b - d)) > 0.02 and max(abs(a - c), abs(b - d)) < _TICK_IN:
                out.append(((a + c) / 2.0, (b + d) / 2.0))
    return out


def measured(drawing: Drawing) -> dict[int, tuple[Point, Point]]:
    """Figure -> the two ends on its line that it is the distance between, paper inches."""
    per, marks, out = drawing.per, ticks(drawing), {}
    for i, node in enumerate(drawing.scene.nodes):
        if isinstance(node, ArchDimension):
            (x0, y0), (x1, y1) = node.p0, node.p1
            if node.kind == "linear" and abs(x1 - x0) < abs(y1 - y0):
                x0 = x1 = x0 + node.offset
            elif node.kind == "linear":
                y0 = y1 = y0 + node.offset
            out[i] = (x0 * per, y0 * per), (x1 * per, y1 * per)
        elif isinstance(node, Text) and node.layer == DIMS_LAYER:
            at = node.anchor[0] * per, node.anchor[1] * per
            if (found := _ends(node.content, at, node.rotation == 90.0, marks, per)) is not None:
                out[i] = found
    return out


def _ends(text: str, at: Point, upright: bool, marks: list[Point], per: float,
          ) -> tuple[Point, Point] | None:
    """The pair of ticks as far apart as ``text`` says, the nearest to it; ``None`` for words
    and for a figure led off its line."""
    along, across = (1, 0) if upright else (0, 1)
    near = sorted((m for m in marks if abs(m[across] - at[across]) < _BESIDE_IN),
                  key=lambda m: m[along])
    best = None
    for i, p in enumerate(near):
        for q in near[i + 1:]:
            off = abs((p[along] + q[along]) / 2.0 - at[along])
            if abs(p[across] - q[across]) > _LINE_IN or off > max(
                    _ALONG_IN, (q[along] - p[along]) / 2.0) or (best and best[0] <= off):
                continue
            said = feet_inches_8th((q[along] - p[along]) / per)
            if text in (said, said.removeprefix("0'-")):
                best = off, (p, q)
    return best[1] if best else None
