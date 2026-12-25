"""The key plan: a storey or foundation whole and in true relation, this sheet's part shaded.

A plan too long for its scale is cut at a match line onto two sheets; nothing on either is
moved. This says where each part stands and which sheet it is on.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass

from shapely.geometry import Polygon, box

from typehaus.emit.draw.lineweights import CUT, LIGHT, REFERENCE
from typehaus.emit.draw.scene import Hatch, IRNode, Polyline, Text
from typehaus.emit.draw.sheet_geometry import Rect, keep_out, viewport_box
from typehaus.emit.draw.sheet_style import LABEL, text_width
from typehaus.emit.draw.typography import feet_inches_8th
from typehaus.quantities import M_PER_IN
from typehaus.resolve.overlay import union_all

SHADE = "#c9c9c9"
_LAYER = "A-ANNO-TEXT"
_WIDE_IN, _TALL_IN = 1.9, 3.4       #: the most the outlines take
_HEAD_IN = 0.56                      #: the title and its line under it
_NOTE_PT, _MARK_PT, _TITLE_PT = 9.0, 9.5, 12.0   #: scene heights of LABEL, MARK, ROOM_NAME
_SLIVER_IN = 12.0                    #: half the width of a wall standing by itself, model inches
_BESIDE_IN = 0.85                    #: the clear distance's string and figure
_LINE_IN = 0.17


@dataclass(frozen=True)
class KeyPart:
    shape: Polygon      #: model inches
    name: str
    sheet: str
    here: bool


@dataclass(frozen=True)
class KeyPlan:
    parts: tuple[KeyPart, ...]
    gap: tuple[float, float] | None = None   #: the faces across the clear ground, model inches

    def _box(self) -> Rect:
        bounds = [p.shape.bounds for p in self.parts]
        return (min(b[0] for b in bounds), min(b[1] for b in bounds),
                max(b[2] for b in bounds), max(b[3] for b in bounds))

    def _scale(self) -> float:
        """Paper inches a model inch."""
        x0, y0, x1, y1 = self._box()
        return min(_WIDE_IN / (x1 - x0), _TALL_IN / (y1 - y0))

    def size(self) -> tuple[float, float]:
        x0, y0, x1, y1 = self._box()
        k = self._scale()
        wide = (x1 - x0) * k + (_BESIDE_IN if self.gap else 0.0)
        return max(wide, text_width("SHADED: THIS SHEET", LABEL)), (y1 - y0) * k + _HEAD_IN

    def rect(self, paper: tuple[float, float]) -> Rect:
        """The viewport's lower right corner, over the kept-clear space."""
        vx, vy, vw, _vh = viewport_box(paper)
        stamp = keep_out(paper)
        w, h = self.size()
        foot = max(vy, stamp[3] if stamp else vy) + 0.25
        return vx + vw - w - 0.1, foot, vx + vw - 0.1, foot + h

    def nodes(self, at: tuple[float, float], per: float) -> list[IRNode]:
        """Drawn with its top left at ``at``; ``per`` is model inches to a paper inch."""
        x0, _y0, _x1, y1 = self._box()
        k = self._scale() * per

        def to(p) -> tuple[float, float]:
            return at[0] + (p[0] - x0) * k, at[1] - _HEAD_IN * per + (p[1] - y1) * k

        def words(x: float, y: float, text: str, height: float, align: str = "center") -> Text:
            return Text(anchor=(x, y), content=text, height_pt=height, layer=_LAYER, align=align)

        def line(points, weight: float, closed: bool = False) -> Polyline:
            return Polyline(points=tuple(points), layer=_LAYER, lineweight=weight, closed=closed)

        out: list[IRNode] = [
            words(at[0], at[1] - 0.10 * per, "KEY PLAN", _TITLE_PT, "left"),
            words(at[0], at[1] - 0.33 * per, "SHADED: THIS SHEET", _NOTE_PT, "left")]
        for part in self.parts:
            ring = tuple(to(p) for p in part.shape.exterior.coords[:-1])
            if part.here:
                out.append(Hatch(boundary=ring, pattern="SOLID", fill=SHADE, layer=_LAYER))
            out.append(line(ring, CUT if part.here else LIGHT, True))
            x, y = to(_label_spot(part.shape))
            up = _LINE_IN / 2.0 * per
            out += [words(x, y + up, part.name, _NOTE_PT), words(x, y - up, part.sheet, _MARK_PT)]
        if self.gap is not None:
            out += self._distance(to, line, words, per)
        return out

    def _distance(self, to, line, words, per: float) -> list[IRNode]:
        lo, hi = self.gap or (0.0, 0.0)
        edges = [max(x for part in self.parts for x in _east(part.shape, y))
                 for y in (lo, hi)]
        east = max(edges)
        (x, a), (_x, b) = to((east, lo)), to((east, hi))
        x += 0.14 * per
        tick = 0.04 * per
        out: list[IRNode] = [line(((x, a), (x, b)), REFERENCE)]
        for y, edge in ((a, edges[0]), (b, edges[1])):
            out += [line(((to((edge, 0.0))[0] + 0.03 * per, y), (x + 0.05 * per, y)), REFERENCE),
                    line(((x - tick, y - tick), (x + tick, y + tick)), LIGHT)]
        return [*out, words(x + 0.08 * per, (a + b) / 2.0, feet_inches_8th(hi - lo), _NOTE_PT,
                            "left")]


def _east(shape: Polygon, y: float) -> tuple[float, ...]:
    """The east edge of ``shape`` where it stands within a yard of ``y``."""
    found = shape.intersection(box(-1e6, y - 36.0, 1e6, y + 36.0))
    return () if found.is_empty else (found.bounds[2],)


def _label_spot(shape: Polygon) -> tuple[float, float]:
    """The middle of the broadest level band of ``shape``."""
    x0, y0, x1, y1 = shape.bounds
    best = None
    for step in range(1, 20):
        y = y0 + (y1 - y0) * step / 20.0
        half = (y1 - y0) * 0.1
        band = shape.intersection(box(x0, y - half, x1, y + half))
        rank = (-round(band.area), abs(step - 10))
        if best is None or rank < best[0]:
            best = (rank, ((band.bounds[0] + band.bounds[2]) / 2.0, y))
    assert best is not None
    return best[1]


def outline(shapes: Iterable) -> Polygon | None:
    """The one filled outline round ``shapes`` (model inches): no openings, no stray wall."""
    solid = [s for s in shapes if not s.is_empty]
    if not solid:
        return None
    joined = union_all(solid).buffer(_SLIVER_IN, join_style=2).buffer(-_SLIVER_IN, join_style=2)
    filled = union_all([Polygon(p.exterior) for p in getattr(joined, "geoms", (joined,))])
    kept = filled.buffer(-_SLIVER_IN, join_style=2).buffer(_SLIVER_IN, join_style=2)
    pieces = [p for p in getattr(kept, "geoms", (kept,)) if not p.is_empty]
    if not pieces:  # walls that close round nothing: a garage's stem, open at its door
        return max(getattr(joined, "geoms", (joined,)), key=lambda p: p.length).convex_hull
    return max(pieces, key=lambda p: p.area).simplify(8.0)


def split_at(extent: list, candidates: Iterable[float], rank: Callable, solid: list,
             axis: int = 1, tol: float = 0.0) -> float | None:
    """Where a plan breaks across ``axis``: the best-ranked candidate that leaves each side a
    fifth of ``extent`` and cuts none of ``solid`` (both lists of shapely bounds)."""
    lo, hi = min(b[axis] for b in extent), max(b[axis + 2] for b in extent)
    ranked = [(key, at) for at in candidates
              if min(at - lo, hi - at) >= 0.2 * (hi - lo)
              and not any(b[axis] < at - tol and b[axis + 2] > at + tol for b in solid)
              and (key := rank(at, lo, hi)) is not None]
    return min(ranked, key=lambda pair: pair[0])[1] if ranked else None


def part_names(south: Iterable, north: Iterable) -> tuple[str, str]:
    """What the rooms on each side of a match line say it is."""
    garage = [bool(rooms) and all(str(r.occupancy) == "garage" for r in rooms)
              for rooms in (list(south), list(north))]
    if garage[0] == garage[1]:
        return "SOUTH PART", "NORTH PART"
    return ("GARAGE", "HOUSE") if garage[0] else ("HOUSE", "GARAGE")


def rooms_beside(rooms: Iterable, y_m: float) -> tuple[list, list]:
    """``rooms`` south and north of ``y_m``."""
    out: tuple[list, list] = ([], [])
    for room in rooms:
        if len(room.clear_face) >= 3:
            out[Polygon(room.clear_face).centroid.y >= y_m].append(room)
    return out


def inches_of(shape: Polygon) -> Polygon:
    """``shape`` (metres) in model inches."""
    return Polygon([(x / M_PER_IN, y / M_PER_IN) for x, y in shape.exterior.coords])
