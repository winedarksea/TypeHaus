"""S-100 in two parts: where a long foundation breaks, and how a part is cut and moved.

A house with a garage behind it is longer than a sheet is tall. Breaking the plan at a match
line between the two, and standing the parts side by side, buys a scale step for both.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

from shapely.geometry import LineString, Polygon, box

from typehaus.emit.draw.annotation_layout import AnnotationRequest
from typehaus.emit.draw.foundation_geometry import concrete_polygon, structures
from typehaus.emit.draw.foundation_marks import (
    bearing_solids,
    foundation_walls,
    slabs_on_grade,
)
from typehaus.emit.draw.lineweights import CUT_HEAVY, LIGHT, REFERENCE
from typehaus.emit.draw.scene import (
    ArchDimension,
    Hatch,
    IRNode,
    Leader,
    NamedPoint,
    Polyline,
    Scene,
    SceneBuilder,
    Symbol,
    Text,
)
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel

BEYOND = "S-FNDN-BEYD"
MATCH_LAYER = "S-FNDN-MTCH"
_FAR = 1e6
_MIN_SHARE = 0.2   #: neither part is less than this much of the length
_TIE_M = 0.45      #: how far past the nearest wall beyond the line the light work runs


@dataclass(frozen=True)
class Part:
    """A band of the plan between ``lo`` and ``hi`` (metres north), and where it is drawn."""

    lo: float = -_FAR
    hi: float = _FAR
    beyond: float | None = None   #: work past the match line is drawn light down to here
    name: str = ""
    tie: tuple[float, float] | None = None   #: a wall corner both parts draw and dimension

    def holds(self, y: float) -> bool:
        return self.lo <= y < self.hi


WHOLE = Part()


def match_line(model: ResolvedModel) -> tuple[Part, Part] | None:
    """South and north parts broken where no footing is cut, or ``None``."""
    concrete = [Polygon(s.outline).bounds for s in bearing_solids(model)]
    concrete += [concrete_polygon(w).bounds for w in foundation_walls(model)]
    slabs = [Polygon(s.outline).bounds for s in slabs_on_grade(model)]
    if not concrete:
        return None
    every = concrete + slabs
    y0, y1 = min(b[1] for b in every), max(b[3] for b in every)
    if y1 - y0 <= max(b[2] for b in every) - min(b[0] for b in every):
        return None
    edges = sorted({round(v, 4) for b in every for v in (b[1], b[3])})
    best = None
    for lo, hi in zip(edges, edges[1:], strict=False):
        at = (lo + hi) / 2.0
        if min(at - y0, y1 - at) < _MIN_SHARE * (y1 - y0) or any(b[1] < at < b[3]
                                                                for b in concrete):
            continue
        rank = (sum(b[1] < at < b[3] for b in slabs), lo - hi)
        if best is None or rank < best[0]:
            best = (rank, at)
    if best is None:
        return None
    at = best[1]
    south = max((s for s in structures(model) if s.bounds[3] < at),
                key=lambda s: s.bounds[3], default=None)
    if south is None:
        return None
    near = south.bounds[3]
    tie = min(p for p in south.exterior.coords if p[1] > near - 1e-4)
    return (Part(hi=at, name="SOUTH PART", tie=tie),
            Part(lo=at, beyond=near - _TIE_M, name="NORTH PART", tie=tie))


def clipped(nodes: tuple[IRNode, ...], part: Part) -> list[IRNode]:
    """``nodes`` inside ``part``; the walls and footings just past its line drawn light."""
    if part.lo <= -_FAR and part.hi >= _FAR:
        return list(nodes)
    out = _inside(nodes, part.lo, part.hi)
    if part.beyond is not None:
        light = [n for n in nodes if isinstance(n, Polyline)
                 and n.layer in ("S-FNDN", "S-FNDN-FTNG")]
        out += [n.model_copy(update={"layer": BEYOND, "lineweight": LIGHT})
                for n in _inside(tuple(light), part.beyond, part.lo)]
    return out


def _inside(nodes: tuple[IRNode, ...], lo_m: float, hi_m: float) -> list[IRNode]:
    lo, hi = lo_m / M_PER_IN, hi_m / M_PER_IN
    window = box(-_FAR, lo, _FAR, hi)
    out: list[IRNode] = []
    for node in nodes:
        if isinstance(node, Polyline):
            ys = [p[1] for p in node.points]
            if min(ys) >= lo and max(ys) <= hi:
                out.append(node)
            elif max(ys) > lo and min(ys) < hi:
                ring = [*node.points, node.points[0]] if node.closed else node.points
                cut = LineString(ring).intersection(window)
                out += [node.model_copy(update={"points": tuple(line.coords), "closed": False})
                        for line in getattr(cut, "geoms", (cut,))
                        if isinstance(line, LineString) and line.length > 0.1]
        elif isinstance(node, Hatch):
            cut = Polygon(node.boundary).buffer(0).intersection(window)
            out += [node.model_copy(update={"boundary": tuple(ring.exterior.coords[:-1])})
                    for ring in getattr(cut, "geoms", (cut,)) if isinstance(ring, Polygon)
                    and not ring.is_empty]
        elif isinstance(node, Symbol | Text):
            y = node.insert[1] if isinstance(node, Symbol) else node.anchor[1]
            if lo <= y < hi:
                out.append(node)
        else:
            raise TypeError(f"no rule places a {type(node).__name__} in a part of the plan")
    return out


def emit_match_line(b: SceneBuilder, part: Part, x0: float, x1: float, text: str,
                    height_pt: float, gap_in: float) -> None:
    """The heavy broken line at a part's edge, named for the part beyond it."""
    for y_m, side in ((part.hi, 1.0), (part.lo, -1.0)):
        if abs(y_m) >= _FAR:
            continue
        y = y_m / M_PER_IN
        b.add(Polyline(points=((x0, y), (x1, y)), layer=MATCH_LAYER, lineweight=CUT_HEAVY,
                       linetype="PHANTOM"))
        # Off the light work beyond the line, where there is any.
        at = (y + gap_in if side > 0 or part.beyond is None
              else part.beyond / M_PER_IN - gap_in)
        b.add(Text(anchor=(x1, at), content=text, height_pt=height_pt,
                   layer=MATCH_LAYER, align="right"))


def merged_scenes(name: str, scenes: list[tuple[Scene, tuple[float, float]]]) -> SceneBuilder:
    """Each scene moved by its own ``(dx, dy)`` model inches, on one sheet."""
    b = SceneBuilder(name=name, units="in")
    for scene, by in scenes:
        for node in scene.nodes:
            b.add(_moved(node, by))
        for request in scene.annotation_requests:
            assert isinstance(request, AnnotationRequest)
            b.add_annotation_request(replace(
                request, target=_add(request.target, by) if request.target else None,
                candidates=tuple(replace(c, at=_add(c.at, by)) for c in request.candidates)))
    return b


def _add(p: tuple[float, float], by: tuple[float, float]) -> tuple[float, float]:
    return p[0] + by[0], p[1] + by[1]


def _moved(node: IRNode, by: tuple[float, float]) -> IRNode:
    if by == (0.0, 0.0):
        return node
    if isinstance(node, Polyline):
        return node.model_copy(update={"points": tuple(_add(p, by) for p in node.points)})
    if isinstance(node, Hatch):
        return node.model_copy(update={"boundary": tuple(_add(p, by) for p in node.boundary)})
    if isinstance(node, Text):
        return node.model_copy(update={"anchor": _add(node.anchor, by)})
    if isinstance(node, Symbol):
        return node.model_copy(update={"insert": _add(node.insert, by)})
    if isinstance(node, Leader):
        return node.model_copy(update={"at": _add(node.at, by), "to": _add(node.to, by)})
    if isinstance(node, ArchDimension):
        p0, p1 = _add(node.p0, by), _add(node.p1, by)
        return node.model_copy(update={"p0": p0, "p1": p1, "ends": (
            NamedPoint(xy=p0), NamedPoint(xy=p1))})
    raise TypeError(f"no rule moves a {type(node).__name__} with its part of the plan")


def emit_view_title(b: SceneBuilder, at: tuple[float, float], title: str, width: float,
                    height_pt: float, per_pt: float) -> None:
    b.add(Text(anchor=at, content=title, height_pt=height_pt, layer="A-ANNO-TEXT"))
    y = at[1] - height_pt * 0.75 * per_pt
    b.add(Polyline(points=((at[0], y), (at[0] + width, y)), layer="A-ANNO-TEXT",
                   lineweight=REFERENCE * 2))
