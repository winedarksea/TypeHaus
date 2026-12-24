"""How a duct prints: each kind of air by a line pattern of its own, with color to help.

Supply is open, return hatched, exhaust dark down one side, stale air to an ERV both, outdoor
air barred like a ladder; a riser carries its duct's pattern. Where two cross, the higher one is
whole, the lower dashed.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass, field

from shapely.geometry import LineString, MultiLineString, Polygon

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.floor_sheet.canvas import HARD, Canvas, polygons
from typehaus.emit.draw.hvacplan import _system_layer, _wrap_m
from typehaus.emit.draw.lineweights import LIGHT, PROFILE, REFERENCE
from typehaus.emit.draw.trade_sheet import glyphs
from typehaus.emit.draw.trade_sheet.duct_reducers import Reducer
from typehaus.emit.draw.trade_sheet.duct_runs import Riser, Shown
from typehaus.quantities import M_PER_IN
from typehaus.resolve.overlay import union_all

Pt = tuple[float, float]

_TINT = {"supply": "#e3eefa", "return": "#f6e3d8", "exhaust": "#eeeed8", "outdoor_air": "#dcefe2",
         "stale_air": "#eeeed8"}
_DARK_SIDE = frozenset({"exhaust", "stale_air"})
_CROSSED = frozenset({"supply", "stale_air"})
_HATCHED = frozenset({"return", "stale_air"})
_DARK = "#77803a"           #: the exhaust duct's dark side
_HATCH_IN = 0.10            #: paper between a return duct's hatch lines
_BAR_IN = 0.07              #: and between an outdoor air duct's bars
_ARROW_IN = 0.10            #: an air arrow's length
_ARROW_LEG_IN = 0.36        #: the shortest leg that takes one
_ARROW_EVERY_IN = 3.5


@dataclass
class Laid:
    """What the plan shows of the ducts, model inches."""

    crossed: bool = False               #: one passes under another
    bodies: dict[str, list] = field(default_factory=dict)          #: duct tag -> its runs' areas
    legs: dict[tuple[str, int], list[LineString]] = field(default_factory=dict)
    #: (tag, run) -> the straight pieces of its middle that no higher duct covers

    def seen(self, tag: str, runs: Sequence[int]) -> list[LineString]:
        return [leg for i in runs for leg in self.legs.get((tag, i), ())]

    def spots(self, tag: str, runs: Sequence[int], per: float) -> list[Pt]:
        """Where to letter a duct: on its long legs, clear of its neighbors first."""
        others = union_all([b for t, bodies in self.bodies.items() if t != tag for b in bodies])
        out = []
        for leg in self.seen(tag, runs):
            steps = (0.5, 0.3, 0.7, 0.15, 0.85) if leg.length > 0.8 * per else (0.5,)
            for t in steps:
                at = leg.interpolate(t, normalized=True)
                air = min(at.distance(others) / per, 1.0) if not others.is_empty else 1.0
                out.append((-air - 0.12 * min(leg.length / per, 3.0) + 0.1 * abs(t - 0.5),
                            (at.x, at.y)))
        return [at for _cost, at in sorted(out)][:12]


def draw_ducts(c: Canvas, shown: Sequence[Shown], forward: dict[str, bool | None],
               airs: dict[str, str], reducers: Sequence[Reducer] = ()) -> Laid:
    """Every run and reducer, the highest first; then the arrows over them."""
    over, laid = None, Laid()
    runs = []
    for part in shown:      # each the way its air goes, so joined ducts darken one side
        turn = -1 if forward.get(part.duct.tag) is False else 1
        runs += [(z, part.duct, i, [to_in(p) for p in run][::turn])
                 for i, (run, z) in enumerate(zip(part.runs, part.heights, strict=True))]
    between = [(one.height, None, one,
                list(one.ends)[::-1 if forward.get(one.duct) is False else 1]) for one in reducers]
    for _z, duct, i, plan in sorted([*runs, *between], key=lambda r: -r[0]):
        if duct is None:
            _body(c, airs[i.duct], plan, i.half, i.shape, over)
            laid.bodies.setdefault(i.duct, []).append(i.shape)
            over = i.shape if over is None else union_all([over, i.shape])
            continue
        half = duct.width_m / M_PER_IN / 2.0
        body = _band(plan, half)
        laid.crossed |= over is not None and body.intersection(over).area > half * half
        _body(c, airs[duct.tag], plan, half, body, over)
        wrap = _wrap_m(duct)
        if wrap:
            for part in polygons(_band(plan, half + wrap / M_PER_IN)):
                line = LineString(part.exterior.coords)
                c.line(list(line.coords), _system_layer(duct.system), REFERENCE,
                       linetype="PHANTOM", soft=2.0)
        c.keep_clear(LineString(plan), 16.0)
        laid.bodies.setdefault(duct.tag, []).append(body)
        for a, b in zip(plan, plan[1:], strict=False):
            leg = LineString([a, b]) if over is None else LineString([a, b]).difference(over)
            laid.legs.setdefault((duct.tag, i), []).extend(
                g for g in getattr(leg, "geoms", (leg,)) if g.length > 1.0)
        over = body if over is None else union_all([over, body])
    for part in shown:
        if forward.get(part.duct.tag) is not None:
            for i in range(len(part.runs)):
                _arrows(c, laid.seen(part.duct.tag, [i]), part.duct.width_m / M_PER_IN / 2.0)
    return laid


def _band(plan: Sequence[Pt], half: float):
    return LineString(plan).buffer(half, cap_style=2, join_style=2, mitre_limit=2.0)


def _body(c: Canvas, system: str, plan: Sequence[Pt], half: float, body, over) -> None:
    layer = _system_layer(system)
    seen = body if over is None else body.difference(over)
    c.fill(seen, _TINT.get(system, "#e4e4e4"))
    if system in _DARK_SIDE:
        side = LineString(plan).buffer(-half, cap_style=2, join_style=2, mitre_limit=2.0,
                                       single_sided=True)
        c.fill(side.intersection(seen), _DARK)
    for part in polygons(body):
        edge = LineString(part.exterior.coords)
        _strokes(c, edge if over is None else edge.difference(over), layer, PROFILE, soft=16.0)
        if over is not None:
            _strokes(c, edge.intersection(over), layer, REFERENCE, linetype="HIDDEN")
    if system in _HATCHED:
        _strokes(c, _hatch(seen, _HATCH_IN * c.per), layer, REFERENCE)
    elif system == "outdoor_air":
        _strokes(c, _bars(plan, half, _BAR_IN * c.per).intersection(seen), layer, LIGHT)


def _bars(plan: Sequence[Pt], half: float, step: float) -> MultiLineString:
    """Short lines square across a run."""
    out = []
    for (x0, y0), (x1, y1) in zip(plan, plan[1:], strict=False):
        length = math.dist((x0, y0), (x1, y1))
        if length < 1e-6:
            continue
        u, v = (x1 - x0) / length, (y1 - y0) / length
        for n in range(1, int(length / step) + 1):
            x, y = x0 + u * step * (n - 0.5), y0 + v * step * (n - 0.5)
            out.append(((x - v * half, y + u * half), (x + v * half, y - u * half)))
    return MultiLineString(out)


def _hatch(shape, step: float) -> MultiLineString:
    """45 degree lines over ``shape``, on one grid for the sheet so joined ducts agree."""
    if shape.is_empty:
        return MultiLineString()
    x0, y0, x1, y1 = shape.bounds
    n0, n1 = math.floor((x0 - y1) / step), math.ceil((x1 - y0) / step)
    lines = MultiLineString([((n * step + y0, y0), (n * step + y1, y1))
                             for n in range(n0, n1 + 1)] or [])
    return lines.intersection(shape)


def _strokes(c: Canvas, shape, layer: str, weight: float, *, soft: float = 0.0,
             linetype: str = "CONTINUOUS") -> None:
    for line in getattr(shape, "geoms", (shape,)):
        if isinstance(line, LineString) and not line.is_empty:
            c.line(list(line.coords), layer, weight, linetype=linetype, soft=soft)


def draw_risers(c: Canvas, shown: Sequence[Shown], airs: dict[str, str]) -> None:
    """After the machines: a machine's openings stand inside its outline."""
    for part in shown:
        for riser in part.risers:
            draw_riser(c, riser, airs[part.duct.tag])


def draw_riser(c: Canvas, riser: Riser, system: str) -> None:
    """A duct seen on end: supply crossed, return one diagonal, exhaust half dark, stale air
    both of those and crossed, outdoor air barred, as the runs and the grilles are."""
    shape = riser.shape
    at = (shape.centroid.x, shape.centroid.y)
    if not c.holds(at):
        return
    layer = _system_layer(system)
    ring = list(shape.exterior.coords)[:-1]
    glyphs.closed(c, ring, layer, fill=_TINT.get(system, "#e4e4e4"))
    x0, y0, x1, y1 = shape.bounds
    if system in _DARK_SIDE:
        c.fill(Polygon([(x0, y0), (x1, y0), (x1, y1)]).intersection(shape), _DARK)
    if system == "outdoor_air":
        marks = [((x0, y0 + t * (y1 - y0)), (x1, y0 + t * (y1 - y0))) for t in (0.25, 0.5, 0.75)]
    else:
        marks = [((x0, y0), (x1, y1)), *([((x0, y1), (x1, y0))] if system in _CROSSED else [])]
    for a, b in marks:
        _fixed(c, LineString([a, b]).intersection(shape), layer)
    c.line(ring, layer, PROFILE, closed=True, fixed=True)


def _fixed(c: Canvas, shape, layer: str) -> None:
    for line in getattr(shape, "geoms", (shape,)):
        if isinstance(line, LineString) and not line.is_empty:
            c.line(list(line.coords), layer, LIGHT, fixed=True)


def _arrows(c: Canvas, pieces: Sequence[LineString], half: float) -> None:
    legs = [(line.length, line.coords[0], line.coords[-1]) for line in pieces]
    longest = max((leg[0] for leg in legs), default=0.0)
    for length, a, b in legs:
        if length < _ARROW_LEG_IN * c.per or length < 0.3 * longest:
            continue
        count = max(1, round(length / (_ARROW_EVERY_IN * c.per)))
        for i in range(count):
            t = (i + 0.36) / count
            arrow(c, (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t),
                  ((b[0] - a[0]) / length, (b[1] - a[1]) / length), half)


def arrow(c: Canvas, at: Pt, way: Pt, half: float) -> None:
    """A solid head pointing the way the air goes."""
    if not c.holds(at):
        return
    long, wide = _ARROW_IN * c.per, min(0.042 * c.per, max(half * 0.8, 0.024 * c.per))
    (x, y), (u, v) = at, way
    head = Polygon([(x + u * long / 2, y + v * long / 2),
                    (x - u * long / 2 - v * wide, y - v * long / 2 + u * wide),
                    (x - u * long / 2 + v * wide, y - v * long / 2 - u * wide)])
    c.fill(head, glyphs.INK)
    c.keep_clear(head, HARD)


def duct_sample(system: str):
    """A key row's piece of duct, its arrow with it."""
    def sample(c: Canvas, at: Pt) -> None:
        w, h = 0.22 * c.per, 0.055 * c.per
        plan = [(at[0] - w, at[1]), (at[0] + w, at[1])]
        _body(c, system, plan, h, _band(plan, h), None)
        arrow(c, (at[0], at[1]), (1.0, 0.0), h)

    return sample


def lower_sample(c: Canvas, at: Pt) -> None:
    """A key row's crossing: the lower duct dashed under the higher."""
    w, h = 0.22 * c.per, 0.05 * c.per
    top = [(at[0], at[1] - 1.7 * h), (at[0], at[1] + 1.7 * h)]
    upper = _band(top, h)
    _body(c, "supply", top, h, upper, None)
    low = [(at[0] - w, at[1]), (at[0] + w, at[1])]
    _body(c, "supply", low, h * 0.8, _band(low, h * 0.8), upper)


def riser_sample(system: str):
    def sample(c: Canvas, at: Pt) -> None:
        draw_riser(c, Riser(at, Polygon(glyphs.ring(at, 0.075 * c.per))), system)

    return sample
