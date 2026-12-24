"""A printed detail's labels: one tidy column each side of the drawing, no leader crossing.

Layer names, part names and numbered keyed notes share the two columns. Each goes to its
nearer side, takes the row nearest what it names, and swaps places until no leader crosses.
"""

from __future__ import annotations

import logging
import re
from collections.abc import Sequence
from dataclasses import dataclass, field

from shapely.geometry import LineString
from shapely.geometry.base import BaseGeometry
from shapely.ops import nearest_points

from typehaus.emit.draw.keyed_notes import PRINT_RADIUS_IN, print_bubble
from typehaus.emit.draw.print_report import report
from typehaus.emit.draw.scene import IRNode, Leader, NamedPoint, Pt
from typehaus.emit.draw.sheet_style import LABEL, text_width, wrap_text
from typehaus.emit.draw.typography import model_in_per_pt

_LOG = logging.getLogger(__name__)

#: Just under the 3/32" step, which a scene letters as a mark: labels are ``LABEL``.
LABEL_PT = 9.4
_LINE_PT = 12.5          #: line pitch inside one label
_GAP_PT = 5.0            #: air between two labels
_INSET_IN = 0.16         #: paper inches a leader runs into a band lying along the cut
_REACH_IN = 4.0          #: and how far one may reach to even them out
WINDOW_PAD_IN = 0.12     #: air kept above and below a column inside the drawing
_LOPSIDED = 5            #: labels one column may have over the other
_MOVABLE = 0.05          #: how hard a label with a whole layer to point at holds its row


@dataclass(frozen=True)
class Callout:
    """One thing named beside the drawing: a label, or the number of a keyed note."""

    text: str = ""
    key: str = ""
    at: Pt | None = None                 #: the point it names
    shape: BaseGeometry | None = None    #: or the band it names, anywhere along it
    side: int = 0                        #: -1 left, 1 right, 0 the nearer
    label: bool = False                  #: stays a label however long it is
    own: str = ""                        #: tags of the pieces drawn over the band that are it


@dataclass
class _Row:
    item: Callout
    side: int                            #: -1 left, 1 right
    lines: list[str]
    height: float
    ideal: float
    weight: float
    z: float = 0.0
    tip: Pt = (0.0, 0.0)
    ends: tuple[float, float] = field(default=(0.0, 0.0))


def column_nodes(callouts: Sequence[Callout], drawing: tuple[float, float, float, float],
                 outer: tuple[float, float], window: tuple[float, float], width_in: float,
                 scale: float) -> list[IRNode]:
    """The labels and leaders. ``drawing`` is the crop, ``outer`` where each column's edge
    stands past the dimensions, ``window`` the heights it may use (model inches), ``width_in``
    the paper a line may take."""
    per_pt = model_in_per_pt(scale)
    rows = [_row(item, _side(item, callouts, drawing), drawing, width_in, scale)
            for item in callouts]
    _balance(rows, drawing, outer, window, width_in, scale, per_pt)
    out: list[IRNode] = []
    for side in (-1, 1):
        column = sorted((r for r in rows if r.side == side), key=lambda r: (-r.ideal, r.tip[0]))
        if not column:
            continue
        x = outer[0] if side < 0 else outer[1]
        need = sum(r.height for r in column)
        spare = min(max(0.0, need - window[1] + window[0]) / 2.0, WINDOW_PAD_IN * 12.0 / scale)
        within = (window[0] - spare, window[1] + spare)   # a full column takes the margin too
        _uncross(column, x, within, per_pt)
        room = within[1] - within[0]
        if need > room + 1e-6:
            report(_LOG, "overlap", f"{len(column)} labels {'left' if side < 0 else 'right'}",
                   f"need {need * scale / 12.0:.1f} in of paper, the drawing has "
                   f"{room * scale / 12.0:.1f}", box=(x, within[0], x, within[1]))
        radius = PRINT_RADIUS_IN * 12.0 / scale
        for row in column:
            _aim(row, x)
            if row.item.key:
                middle = (x + side * radius, row.z)
                out.append(_leader(row, (x, row.z), ""))
                out += print_bubble(row.item.key, middle, scale)
            else:
                out.append(_leader(row, (x, row.z), "\n".join(row.lines)))
    return out


def _wrapped(item: Callout, width_in: float) -> list[str]:
    """The label's lines, a fraction never parted from its whole inches."""
    return wrap_text(re.sub(r"(\d) (\d+/\d)", "\\1\u00a0\\2", item.text), width_in, LABEL,
                     LABEL_PT)


def _leader(row: _Row, at: Pt, text: str) -> Leader:
    return Leader(anchor=NamedPoint(xy=row.tip), at=at, to=row.tip, text=text,
                  height_pt=LABEL_PT, layer="A-ANNO-TEXT")


def centre(item: Callout) -> Pt:
    if item.at is not None:
        return item.at
    assert item.shape is not None
    point = item.shape.centroid
    return (point.x, point.y)


def lies(item: Callout) -> bool:
    """A band running along the cut (a roof layer, a slab), not standing in it (a wall layer)."""
    if item.shape is None:
        return False
    u0, z0, u1, z1 = max(_parts(item.shape), key=lambda g: g.area).bounds
    return u1 - u0 > z1 - z0


def tallest(item: Callout) -> tuple[float, float]:
    """The heights of the piece its label points at."""
    if item.shape is None:
        z = centre(item)[1]
        return z, z
    _u0, low, _u1, high = max(_parts(item.shape), key=lambda g: g.area).bounds
    return low, high


def _parts(shape: BaseGeometry) -> list:
    return list(getattr(shape, "geoms", [shape]))


def _side(item: Callout, every: Sequence[Callout], drawing) -> int:
    if item.side:
        return item.side
    u0, _z0, u1, _z1 = drawing
    if lies(item) and item.shape is not None:
        a, _b, c, _d = item.shape.bounds
        west, east = a - u0, u1 - c
        if abs(west - east) > 0.05 * (u1 - u0):
            return -1 if west < east else 1
        # A band crossing the whole cut: away from the parts named one by one.
        points = [c.at[0] for c in every if c.at is not None]
        mean = sum(points) / len(points) if points else u0
        return 1 if mean < (u0 + u1) / 2.0 else -1
    return -1 if centre(item)[0] < (u0 + u1) / 2.0 else 1


def _row(item: Callout, side: int, drawing, width_in: float, scale: float) -> _Row:
    per_pt = model_in_per_pt(scale)
    lines = [] if item.key else _wrapped(item, width_in)
    height = 2.0 * PRINT_RADIUS_IN * 12.0 / scale if item.key else len(lines) * _LINE_PT * per_pt
    row = _Row(item, side, lines, height, centre(item)[1], 1.0)
    if item.at is not None:
        row.tip, row.ends = item.at, (item.at[1], item.at[1])
        return row
    if lies(item):
        row.tip = _tip_along(item, side, drawing, scale)
        row.ideal, row.ends = row.tip[1], (row.tip[1], row.tip[1])
        return row
    assert item.shape is not None
    part = max(_parts(item.shape), key=lambda g: g.area)
    _u0, z0, _u1, z1 = part.bounds
    inset = min(1.0, (z1 - z0) / 4.0)
    row.ends, row.weight = (z0 + inset, z1 - inset), _MOVABLE
    row.ideal = (z0 + z1) / 2.0
    row.tip = (part.centroid.x, row.ideal)
    return row


def _tip_along(item: Callout, side: int, drawing, scale: float) -> Pt:
    """Just inside the band's end on ``side``, mid-depth."""
    assert item.shape is not None
    u0, z0, u1, z1 = item.shape.bounds
    inset = min(_INSET_IN * 12.0 / scale, (u1 - u0) / 3.0)
    u = u0 + inset if side < 0 else u1 - inset
    chord = item.shape.intersection(LineString([(u, z0 - 1.0), (u, z1 + 1.0)]))
    if chord.is_empty:
        point = item.shape.representative_point()
        return (point.x, point.y)
    _a, low, _b, high = max(_parts(chord), key=lambda g: g.length).bounds
    return (u, (low + high) / 2.0)


def _balance(rows: list[_Row], drawing, outer, window, width_in, scale, per_pt) -> None:
    """Send the innermost labels across while one column is over full and the other is not."""
    room = window[1] - window[0]
    gap = _GAP_PT * per_pt
    middle = (drawing[0] + drawing[2]) / 2.0
    for side in (-1, 1):
        for _ in range(len(rows)):
            here = [r for r in rows if r.side == side]
            there = [r for r in rows if r.side == -side]
            need = sum(r.height + gap for r in here)
            free = [r for r in here if not r.item.side and r.item.shape is not None
                    and abs(outer[side < 0] - centre(r.item)[0]) * scale / 12.0 < _REACH_IN]
            crowded = len(here) - len(there) > _LOPSIDED and free
            if not here or (need <= room and not crowded):
                break
            loose = free if crowded else [r for r in here if not r.item.side]
            if not loose:
                break
            nearest = min(loose, key=lambda r: abs(centre(r.item)[0] - middle))
            if sum(r.height + gap for r in there) + nearest.height > min(room, need):
                break
            moved = _row(nearest.item, -side, drawing, width_in, scale)
            rows[next(i for i, r in enumerate(rows) if r is nearest)] = moved


def _uncross(column: list[_Row], x: float, window, per_pt: float) -> None:
    """Rows spread to their heights, then neighbours swapped until no leader crosses."""
    seen: set[tuple[int, ...]] = set()
    best: tuple[int, list[_Row]] | None = None
    for _ in range(4 * len(column) + 4):
        _spread(column, window, per_pt)
        for row in column:
            _aim(row, x)
        crossed = [(i, j) for i in range(len(column)) for j in range(i + 1, len(column))
                   if LineString([(x, column[i].z), column[i].tip]).crosses(
                       LineString([(x, column[j].z), column[j].tip]))]
        if best is None or len(crossed) < best[0]:
            best = (len(crossed), list(column))
        order = tuple(id(row) for row in column)
        if not crossed or order in seen:
            break
        seen.add(order)
        i, j = min(crossed, key=lambda pair: pair[1] - pair[0])
        column[i], column[j] = column[j], column[i]
    assert best is not None
    column[:] = best[1]
    _spread(column, window, per_pt)


def _spread(column: list[_Row], window, per_pt: float) -> None:
    """Heights nearest the ideals, in order, a gap apart (pool adjacent violators)."""
    need = sum(r.height for r in column)
    room = window[1] - window[0]
    gap = min(_GAP_PT * per_pt, max(0.0, (room - need) / max(1, len(column) - 1)))
    offsets, down = [], 0.0
    for row in column:
        offsets.append(down + row.height / 2.0)
        down += row.height + gap
    pools: list[list[float]] = []   # [weighted top, weight, count]
    for row, offset in zip(column, offsets, strict=True):
        pools.append([(row.ideal + offset) * row.weight, row.weight, 1])
        while len(pools) > 1 and pools[-2][0] / pools[-2][1] < pools[-1][0] / pools[-1][1]:
            last = pools.pop()
            for k in range(3):
                pools[-1][k] += last[k]
    tops = [p[0] / p[1] for p in pools for _ in range(int(p[2]))]
    high, low = window[1], window[0] + down - gap
    for row, offset, top in zip(column, offsets, tops, strict=True):
        row.z = max(min(top, high), min(low, high)) - offset


def _aim(row: _Row, x: float) -> None:
    """The leader's far end: level with the label where the layer reaches that high."""
    if row.weight >= 1.0 or row.item.shape is None:
        return
    z = min(max(row.z, row.ends[0]), row.ends[1])
    part = max(_parts(row.item.shape), key=lambda g: g.area)
    u0, _z0, u1, _z1 = part.bounds
    chord = part.intersection(LineString([(u0 - 1.0, z), (u1 + 1.0, z)]))
    if chord.is_empty:
        near = nearest_points(part, LineString([(x, z), (x, z + 1e-6)]))[0]
        row.tip = (near.x, near.y)
        return
    a, _b, c, _d = max(_parts(chord), key=lambda g: g.length).bounds
    row.tip = ((a + c) / 2.0, z)


def column_width_in(callouts: Sequence[Callout], limit_in: float) -> float:
    """The paper the widest wrapped line takes, no more than ``limit_in``."""
    return max((text_width(line, LABEL, LABEL_PT) for item in callouts if item.text
                for line in _wrapped(item, limit_in)), default=0.0)


def column_height_in(callouts: Sequence[Callout], width_in: float) -> float:
    """The paper one column of these takes, lines wrapped to ``width_in``."""
    return sum((2.0 * PRINT_RADIUS_IN if item.key else
                len(_wrapped(item, width_in)) * _LINE_PT / 72.0)
               + _GAP_PT / 72.0 for item in callouts)
