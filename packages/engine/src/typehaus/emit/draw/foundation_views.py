"""S-100 on two sheets: where a long foundation breaks, and what each sheet draws of it.

A house with a garage behind it is longer than a sheet is tall. Breaking the plan at a match
line between the two, a sheet to each, buys a scale step for both.
"""

from __future__ import annotations

from dataclasses import dataclass

from shapely.geometry import LineString, Polygon, box

from typehaus.emit.draw.foundation_geometry import concrete_polygon, structures
from typehaus.emit.draw.foundation_marks import (
    bearing_solids,
    foundation_walls,
    slabs_on_grade,
)
from typehaus.emit.draw.key_plan import (
    KeyPart,
    KeyPlan,
    inches_of,
    outline,
    part_names,
    rooms_beside,
)
from typehaus.emit.draw.lineweights import CUT_HEAVY, LIGHT, REFERENCE
from typehaus.emit.draw.scene import (
    Hatch,
    IRNode,
    Polyline,
    SceneBuilder,
    Symbol,
    Text,
)
from typehaus.emit.draw.sheet_geometry import viewport_box
from typehaus.emit.draw.view_index import view_index
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel

BEYOND = "S-FNDN-BEYD"
MATCH_LAYER = "S-FNDN-MTCH"
VIEW = "foundation.plan"
_SPLIT_AT = 0.25   #: a plan is broken to reach 1/4", never to pass it
_STRINGS_IN = 2.0  #: paper its dimension strings and title take at the least
_FAR = 1e6
_FLOOR_M2 = 14.0   #: a smaller slab is a step or a pad, left off the key plan
_MIN_SHARE = 0.2   #: neither part is less than this much of the length
_TIE_M = 0.45      #: how far past the nearest wall beyond the line the light work runs


@dataclass(frozen=True)
class Part:
    """A band of the plan between ``lo`` and ``hi`` (metres north), and where it is drawn."""

    lo: float = -_FAR
    hi: float = _FAR
    beyond: float | None = None   #: work past the match line is drawn light down to here
    name: str = ""                #: "HOUSE", "GARAGE"
    view: str = VIEW              #: the id of the sheet view that draws it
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
    names = part_names(*rooms_beside(model.rooms, at))
    views = [VIEW, f"{VIEW}.{names[1].split()[0].lower()}"]
    if names[0] == "GARAGE":  # the house keeps the plan's own sheet
        views = [f"{VIEW}.garage", VIEW]
    return (Part(hi=at, name=names[0], tie=tie, view=views[0]),
            Part(lo=at, beyond=near - _TIE_M, name=names[1], tie=tie, view=views[1]))


def sheet_parts(model: ResolvedModel, paper: tuple[float, float]) -> tuple[Part, ...]:
    """What each foundation sheet draws, the plan's own sheet first. Settled off the concrete
    alone, before anything is drawn."""
    parts = match_line(model)
    if parts is None:
        return (WHOLE,)
    ys = [y for s in _every(model) for y in (s.bounds[1], s.bounds[3])]
    length = (max(ys) - min(ys)) / M_PER_IN * _SPLIT_AT / 12.0
    if length + _STRINGS_IN <= viewport_box(paper)[3]:
        return (WHOLE,)
    return tuple(sorted(parts, key=lambda p: p.view != VIEW))


def view_at(model: ResolvedModel, y_m: float) -> str:
    """The view id of the foundation sheet that draws what stands at ``y_m``."""
    found = next((p.view for p in match_line(model) or () if p.holds(y_m)), VIEW)
    return found if found in view_index(model).known else VIEW


def foundation_key(model: ResolvedModel, here: Part) -> KeyPlan | None:
    parts = match_line(model) if here is not WHOLE else None
    if parts is None:
        return None
    index = view_index(model)
    solid = [*(concrete_polygon(w) for w in foundation_walls(model)),
             *(s for s in (Polygon(s.outline) for s in slabs_on_grade(model))
               if s.area > _FLOOR_M2)]
    drawn = [(p, outline(inches_of(s) for s in solid if p.holds(s.centroid.y)))
             for p in parts]
    walls = [s.bounds for s in structures(model)]
    gap = (max(b[3] for b in walls if b[3] < parts[0].hi) / M_PER_IN,
           min(b[1] for b in walls if b[1] > parts[0].hi) / M_PER_IN)
    return KeyPlan(tuple(KeyPart(shape, p.name, index.where(p.view), p.view == here.view)
                         for p, shape in drawn if shape is not None), gap)


def _every(model: ResolvedModel) -> list[Polygon]:
    return [*(Polygon(s.outline) for s in (*bearing_solids(model), *slabs_on_grade(model))),
            *(concrete_polygon(w) for w in foundation_walls(model))]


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


def emit_view_title(b: SceneBuilder, at: tuple[float, float], title: str, width: float,
                    height_pt: float, per_pt: float) -> None:
    b.add(Text(anchor=at, content=title, height_pt=height_pt, layer="A-ANNO-TEXT"))
    y = at[1] - height_pt * 0.75 * per_pt
    b.add(Polyline(points=((at[0], y), (at[0] + width, y)), layer="A-ANNO-TEXT",
                   lineweight=REFERENCE * 2))
