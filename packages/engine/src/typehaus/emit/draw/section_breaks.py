"""Break lines: where a section's window cuts the building off, and where a tall wall is
shortened to print larger.

A crop's edge gets one broken line over each stretch of building it cuts through, never over
a building that ends there. ``Shortened`` takes plain wall out of a tall drawing.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, replace

import numpy as np
import shapely
from shapely.geometry import LineString, Polygon, box
from shapely.geometry.base import BaseGeometry

from typehaus.emit.draw.elevation_project import solid_vertices
from typehaus.emit.draw.lineweights import LIGHT
from typehaus.emit.draw.scene import ArchDimension, Hatch, IRNode, Polyline, Pt
from typehaus.quantities import M_PER_IN
from typehaus.resolve import overlay
from typehaus.resolve.geometry_slice import CutPlane
from typehaus.resolve.model import ResolvedModel

BREAK_LAYER = "A-ANNO-SYMB"

_JOIN_IN = 30.0        #: stretches this near share one line: a floor's deck and its ceiling
_APART_IN = 72.0       #: the same for what stands beyond: a window's head and its sill
_PAST_IN = 0.12        #: how far the line runs past what it breaks, paper
_ZIG_IN = 0.07         #: half its zigzag, paper
_TOUCH_IN = 0.3        #: this near the edge is cut by it
_STRIP_IN = 0.22       #: the paper between a shortened wall's two break lines
_CLEAR_IN = 9.0        #: plain wall left each side of one
_LEAST_IN = 18.0       #: a shorter piece is not worth taking out


def crop_breaks(model: ResolvedModel, plane: CutPlane, cut, crop, per_in: float,
                view_beyond: bool = True) -> list[IRNode]:
    """The broken lines on ``crop``'s edges (metres); ``per_in`` is model inches a paper inch."""
    if crop is None or cut is None:
        return []
    u0, z0, u1, z1 = _window(crop)
    out: list[IRNode] = []
    for side, at in (("left", u0), ("right", u1), ("bottom", z0), ("top", z1)):
        upright = side in ("left", "right")
        edge = box(at - _TOUCH_IN, z0, at + _TOUCH_IN, z1) if upright else \
            box(u0, at - _TOUCH_IN, u1, at + _TOUCH_IN)
        spans = []
        for uid, shape in cut.by_uid.items():
            if shape.intersects(edge) and _goes_on(model, uid, plane, side, at):
                spans += _spans(shape.intersection(edge), upright)
        spans = _joined(spans)
        if view_beyond:   # what stands behind, where the cut has no line already
            behind = _joined(_spans(cut.beyond.intersection(edge), upright), _APART_IN)
            spans = _joined([*spans, *(b for b in behind if b[1] - b[0] > 6.0)])
        for low, high in spans:
            past = _PAST_IN * per_in
            ends = (low - past, high + past)
            inward = 1.0 if side in ("left", "bottom") else -1.0
            out.append(_broken(ends, at, upright, _ZIG_IN * per_in, inward))
    return out


def _window(crop) -> tuple[float, float, float, float]:
    (a, b), (c, d) = crop
    return tuple(v / M_PER_IN for v in (min(a, c), min(b, d), max(a, c), max(b, d)))


def _goes_on(model: ResolvedModel, uid: str, plane: CutPlane, side: str, at: float) -> bool:
    """Whether what is cut runs on past the edge, so that the edge is not its own end; a part
    standing clear of the plane (a longer eave elsewhere) says nothing."""
    parts = [e for name in (uid, f"{uid}::framing", f"{uid}::skin")
             if model.geometry is not None and (e := model.geometry.by_uid(name)) is not None]
    along = plane.u_index if side in ("left", "right") else 2
    reach: list[float] = []
    for element in parts:
        for solid in (s for part in element.parts for s in part.solids):
            corners = list(solid_vertices(solid))
            depths = [v[plane.perp_index] for v in corners]
            if depths and min(depths) <= plane.station_m <= max(depths):
                reach += [v[along] / M_PER_IN for v in corners]
    if not reach:
        return True
    return min(reach) < at - 1.0 if side in ("left", "bottom") else max(reach) > at + 1.0


def _spans(shape: BaseGeometry, upright: bool) -> list[tuple[float, float]]:
    out = []
    for part in getattr(shape, "geoms", (shape,)):
        if not part.is_empty:
            u0, z0, u1, z1 = part.bounds
            out.append((z0, z1) if upright else (u0, u1))
    return out


def _joined(spans: list[tuple[float, float]], gap: float = _JOIN_IN) -> list[tuple[float, float]]:
    out: list[tuple[float, float]] = []
    for low, high in sorted(spans):
        if out and low - out[-1][1] < gap:
            out[-1] = (out[-1][0], max(out[-1][1], high))
        else:
            out.append((low, high))
    return out


def _broken(ends: tuple[float, float], at: float, upright: bool, zig: float,
            inward: float = 0.0) -> Polyline:
    """A line with one zigzag; ``inward`` (+1 or -1) keeps it on the drawing's side."""
    low, high = ends
    middle = (low + high) / 2.0
    out, back = (2.0 * zig * inward, 0.0) if inward else (zig, -zig)
    along = [(low, 0.0), (middle - zig, 0.0), (middle - zig / 3.0, out),
             (middle + zig / 3.0, back), (middle + zig, 0.0), (high, 0.0)]
    points = tuple((at + off, run) if upright else (run, at + off) for run, off in along)
    return Polyline(points=points, layer=BREAK_LAYER, lineweight=LIGHT)


# --- a tall wall, shortened ---------------------------------------------------------------
@dataclass(frozen=True)
class Shortened:
    """A height map that takes ``bands`` (model inches, low first) out of a drawing, leaving
    ``strip`` of paper at each for its two break lines."""

    bands: tuple[tuple[float, float], ...]
    strip: float

    def z(self, z: float) -> float:
        gone = 0.0
        for low, high in self.bands:
            if z <= low:
                break
            taken = high - low - self.strip
            gone += taken if z >= high else (z - low) * taken / (high - low)
        return z - gone

    def shape(self, shape: BaseGeometry | None) -> BaseGeometry | None:
        if shape is None or shape.is_empty:
            return shape
        # Shapely 2.0 takes only a float array back.
        return shapely.transform(
            shape, lambda pts: np.asarray([self.point(p) for p in pts.tolist()], dtype=float))

    def point(self, at: Pt) -> Pt:
        return (at[0], self.z(at[1]))

    def nodes(self, nodes: Iterable[IRNode]) -> list[IRNode]:
        """Each node moved, with nothing left in the strips."""
        return [left for node in nodes for left in _outside(self._moved(node), self._strips())]

    def _strips(self) -> BaseGeometry:
        return overlay.union_all([box(-1e6, self.z(low), 1e6, self.z(low) + self.strip)
                                  for low, _high in self.bands])

    def _moved(self, node: IRNode) -> IRNode:
        if isinstance(node, Polyline):
            return node.model_copy(update={"points": tuple(map(self.point, node.points))})
        if isinstance(node, Hatch):
            return node.model_copy(update={"boundary": tuple(map(self.point, node.boundary))})
        if isinstance(node, ArchDimension):
            from typehaus.emit.draw.detail_components.stack_dimensions import dim_text

            text = node.text or dim_text(max(abs(node.p1[0] - node.p0[0]),
                                             abs(node.p1[1] - node.p0[1])))
            return node.model_copy(update={"p0": self.point(node.p0), "p1": self.point(node.p1),
                                           "text": text})
        for name in ("anchor", "insert"):
            if isinstance(at := getattr(node, name, None), tuple):
                return node.model_copy(update={name: self.point(at)})
        return node

    def callout(self, item):
        return replace(item, at=self.point(item.at) if item.at is not None else None,
                       shape=overlay.difference(self.shape(item.shape), self._strips())
                       if item.shape is not None else None)

    def marks(self, solid: BaseGeometry, per_in: float) -> list[IRNode]:
        """A break line above and below each strip, as wide as the wall it breaks."""
        out: list[IRNode] = []
        for low, _high in self.bands:
            z0 = self.z(low)
            here = solid.intersection(box(-1e6, z0 - 1.0, 1e6, z0 + self.strip + 1.0))
            for u0, u1 in _joined(_spans(here, upright=False)):
                ends = (u0 - _PAST_IN * per_in, u1 + _PAST_IN * per_in)
                out += [_broken(ends, z, False, _ZIG_IN * per_in)
                        for z in (z0, z0 + self.strip)]
        return out


def _outside(node: IRNode, strips: BaseGeometry) -> list[IRNode]:
    if isinstance(node, Polyline):
        line = LineString([*node.points, node.points[0]] if node.closed else node.points)
        if not line.intersects(strips):
            return [node]
        left = line.difference(strips)
        return [node.model_copy(update={"points": tuple(part.coords), "closed": False})
                for part in getattr(left, "geoms", (left,)) if not part.is_empty]
    if isinstance(node, Hatch):
        shape = Polygon(node.boundary).buffer(0)
        if not shape.intersects(strips):
            return [node]
        left = overlay.difference(shape, strips)
        return [node.model_copy(update={"boundary": tuple(part.exterior.coords)[:-1]})
                for part in getattr(left, "geoms", (left,)) if part.geom_type == "Polygon"
                and not part.is_empty]
    return [node]


def shortened(heights: Iterable[tuple[float, float]], span: tuple[float, float], surplus: float,
              per_in: float, clear: float = _CLEAR_IN) -> Shortened | None:
    """The bands to take out of ``span`` so it loses ``surplus``: plain wall between the
    ``heights`` things stand at, evenly. ``None`` where there is not enough of it."""
    strip = _STRIP_IN * per_in
    busy = _joined([(a - clear, b + clear) for a, b in heights], 0.0)
    edges = [(span[0], span[0]), *busy, (span[1], span[1])]
    plain = [(a[1], b[0]) for a, b in zip(edges, edges[1:], strict=False)
             if b[0] - a[1] > _LEAST_IN + strip]
    most = sum(b - a - strip for a, b in plain)
    if not plain or most < surplus:
        return None
    share = surplus / most
    bands = []
    for a, b in plain:
        taken = (b - a - strip) * share + strip
        middle = (a + b) / 2.0
        bands.append((middle - taken / 2.0, middle + taken / 2.0))
    return Shortened(tuple(bands), strip)


def along(shape: BaseGeometry, crop) -> BaseGeometry:
    """``shape``'s outline without the parts that lie on ``crop``'s edges, which are breaks."""
    u0, z0, u1, z1 = _window(crop)
    frame = LineString([(u0, z0), (u1, z0), (u1, z1), (u0, z1), (u0, z0)]).buffer(0.05)
    return shape.difference(frame)
