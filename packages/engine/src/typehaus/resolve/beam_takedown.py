"""The load on a floor beam, walked down onto its own axis: strips in plf, points in lb.

* A floor bearing on the line brings half the distance to its nearest bearing line each side,
  segment by segment, at ``typehaus.loads``' 40/10 psf (every storey, sleeping rooms too).
  Its joists are cut on their bearing lines, so each side is a simple span.
* A wall standing on the beam, or on the floor whose joists are on it, brings its own weight
  and, recursively, what bears on it and the walls above it: under a gable, the strip of roof
  deck it carries. A stair bringing a ledger is a strip, half its width.
* A beam landing on the line is a point at its landing's centre, from its own takedown. So is
  one whose end stands over it through a wall (``beam_stack``). A point over the line's own
  lap is all that support's: it loads the plate and studs there, not the span.
* A beam lying on walls from end to end (a ridge plate) hands down what bears on it.
* A post or a spiral's column on it is a point, a stair hung on its face a strip and one foot,
  and the floor beside a flush beam that no floor names a strip (``beam_points``). A post in a
  wall over it is not walked.
* An opening that names the beam, its edge along the beam from support to support, has no
  deck on its side: the joists it cuts bring the other side's half, and its trimmers land
  past the span.

Any other floor opening, and an opening in a wall above, is read as if it were filled.
Trimmers and jacks move that strip's load to the opening's edges, and the influence lines of
a simple span's shear and moment are concave, so the strip bounds the points. Partitions
crossing the beam are not counted: they stand on the joists. What this cannot walk (a
stair point, a cantilevered deck, joists along the line) returns the reason as a string.
Oracle: ``houses/catlin/notes/center_beams.md``.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace

from typehaus.loads import (
    FLOOR_DEAD_LOAD_PSF,
    FLOOR_LIVE_LOAD_PSF,
    ROOF_DEAD_PSF,
)
from typehaus.model.floors import FloorOpening, FloorSystem
from typehaus.model.spatial import Stair
from typehaus.model.structure import Post
from typehaus.quantities import M_PER_FT
from typehaus.resolve.assembly_weight import wall_line_plf
from typehaus.resolve.beam_bearings import BeamLine, BeamSpan
from typehaus.resolve.beam_points import beam_points
from typehaus.resolve.beam_stack import beams_over, lies_on_walls, stands_on
from typehaus.resolve.beam_stairs import flights_on
from typehaus.resolve.floor_shape import storey_points
from typehaus.resolve.header_line_load import _roof_tributary
from typehaus.resolve.header_loads import LoadIndex
from typehaus.resolve.layout_lines import collinear_overlap
from typehaus.resolve.roof_snow import roof_load

_IN = 0.0254
_LINE_M = 2.0 * _IN  # a wall whose axis is this near the beam's stands on it
_EDGE_M = 6.0 * _IN  # deck past its last bearing line by less is its own rim
_STAND_M = (-0.5 * _IN, 2.5 * _IN)  # a wall's plate above the beam top: the subfloor
_FLOOR_M = 48.0 * _IN  # a wall further above the beam than a floor is deep is over a room
_MIN_M = 1.0 * _IN
_STEPS = 400


@dataclass(frozen=True)
class Load:
    """Dead, live, snow over ``lo``..``hi`` of the beam (plf), or at a point (lb)."""

    lo: float
    hi: float
    dead: float
    live: float
    snow: float
    what: str

    @property
    def point(self) -> bool:
        return self.lo == self.hi

    def of(self, factors: tuple[float, float, float]) -> float:
        d, l_, s = factors
        return self.dead * d + self.live * l_ + self.snow * s


#: ASCE 7-16 §2.4.1 ASD, of these three; and the variable part of each, for live deflection.
TOTAL_COMBOS = ((1.0, 1.0, 0.0), (1.0, 0.0, 1.0), (1.0, 0.75, 0.75))
LIVE_COMBOS = ((0.0, 1.0, 0.0), (0.0, 0.0, 1.0), (0.0, 0.75, 0.75))


@dataclass(frozen=True)
class SpanDemand:
    """One simple span's demands. The plf figures are the uniform loads giving the same
    midspan moment or deflection, the larger: what a uniform-load row is read against."""

    total_plf: float
    live_plf: float
    shear_lb: float
    reactions_lb: tuple[float, float]
    points: tuple[str, ...]
    #: The beams standing over each end's lap, in ``reactions_lb``.
    over: tuple[tuple[str, ...], tuple[str, ...]] = ((), ())


class BeamTakedown:
    def __init__(self, ctx, lines: dict[str, BeamLine]) -> None:
        self.ctx, self.plan, self.model = ctx, ctx.plan, ctx.model
        self.index = LoadIndex.of(ctx.plan, ctx.model)
        self.lines = lines
        self._memo: dict[str, tuple[Load, ...] | str] = {}

    # --- loads -------------------------------------------------------------------------
    def loads(self, line: BeamLine) -> tuple[Load, ...] | str:
        tag = line.beam.tag
        if tag not in self._memo:
            self._memo[tag] = f"{tag} carries itself round a loop of bearing refs"
            self._memo[tag] = self._beam(line)
        return self._memo[tag]

    def _beam(self, line: BeamLine) -> tuple[Load, ...] | str:
        out: list[Load] = []
        try:
            whole = (0.0, line.length_m)
            tag = line.beam.tag
            self._bearers(line, [*self.index.on_beams.get(tag, ()), *self.index.on.get(tag, ())],
                          line.axis, whole, out)
            points = beam_points(self, line)
            if isinstance(points, str):
                raise _Underivable(points)
            out.extend(Load(lo, hi, *parts, what) for lo, hi, parts, what in points)
            for wall in sorted(self.model.walls, key=lambda w: w.frame_base_z_m):
                run = collinear_overlap(line.axis, wall.axis, _LINE_M)
                up = wall.frame_base_z_m - line.top_z
                if (run is None or run[1] - run[0] <= _MIN_M or not _STAND_M[0] <= up <= _FLOOR_M
                        # One lower on the line has already brought it down.
                        or up > _STAND_M[1] and any(x.what == wall.tag for x in out)):
                    continue
                on = up <= _STAND_M[1] or stands_on(self.model, line, wall)
                if on is False:
                    continue
                if on is None:
                    raise _Underivable(f"{wall.tag} stands over the line, and what carries it "
                                       "down is not drawn")
                self._wall(line, wall, run, out, set())
            self._stacked(line, out)
        except _Underivable as why:
            return str(why)
        return tuple(out)

    def _stacked(self, line, out) -> None:
        """The ends standing over the line that no wall's axis brought down."""
        for other, i, end, s, followed in beams_over(self.model, line, self.lines.values()):
            tag = other.beam.tag
            if any(x.point and x.what == tag and abs(x.lo - s) <= _EDGE_M for x in out):
                continue
            if not followed:
                raise _Underivable(f"{tag} ends over the line, and the walls between cannot be "
                                   "followed down to it")
            parts = self.reaction_parts(other, i)
            if isinstance(parts, str):
                raise _Underivable(f"{tag} stands over the line and {parts}")
            out.append(Load(s, s, *parts[end], tag))

    def _posts(self, tag: str) -> None:
        """A post in or on a wall or a plate that the walk passes through."""
        for e in self.plan.all_elements():
            if isinstance(e, Post) and tag in (getattr(e, "supported_by", None),
                                               getattr(e, "within_wall", None)):
                raise _Underivable(f"{e.tag} stands on {tag}, a point this does not size")

    def _wall(self, line, wall, run, out, seen) -> None:
        """What ``wall`` brings down over ``run`` (stations on the beam)."""
        if wall.tag in seen:
            return
        seen.add(wall.tag)
        plf, basis = wall_line_plf(self.ctx, wall)
        if plf is None:
            raise _Underivable(f"{wall.tag} on it has no derivable weight ({basis})")
        out.append(Load(*run, plf, 0.0, 0.0, wall.tag))
        self._posts(wall.tag)
        self._bearers(line, self.index.on.get(wall.tag, ()), wall.axis, run, out)
        for upper, _on in self.index.walls_above(wall):
            over = collinear_overlap(line.axis, upper.axis, _LINE_M)
            if over is not None and (hit := _clip(over, run)) is not None:
                self._wall(line, upper, hit, out, seen)

    def _bearers(self, line, loads, axis, run, out) -> None:
        floors = {tag for load in loads if not load.point for tag in load.floors}
        holes: dict[str, int] = {}
        if axis is line.axis:
            for load in loads:
                if side := _hole_side(line, self.plan.by_tag(load.source)):
                    holes[load.floor] = side
        for load in loads:
            element = self.plan.by_tag(load.source)
            if load.source in self.lines or load.source in self.index.beams:
                if (over := self._lies_along(line, load.source, run)) is not None:
                    on_it = [*self.index.on_beams.get(load.source, ()),
                             *self.index.on.get(load.source, ())]
                    self._posts(load.source)
                    self._bearers(line, on_it, self.lines[load.source].axis, over, out)
                else:
                    self._landing(line, load.source, axis, run, out)
            elif isinstance(element, FloorOpening):
                if load.floor in holes and load.floor not in floors:
                    floors.add(load.floor)
                    out.extend(self._floor(line, self.plan.by_tag(load.floor), run,
                                           holes[load.floor]))
                elif load.floor not in floors:
                    raise _Underivable(f"{load.source} hangs a trimmer on the line")
            elif isinstance(element, Stair):
                ledger = load.footprint if load.strip else self._ledger(line, element)
                if not ledger and axis is line.axis and any(
                        stair.tag == element.tag for stair, _hung in flights_on(
                            self.model, line, self.lines.values())):
                    continue  # ``beam_points`` brings it
                if not ledger:
                    raise _Underivable(f"{load.source} bears on the line as a point")
                stations = [line.station(p) for p in ledger]
                hit = _clip((min(stations), max(stations)), run)
                if hit is not None:
                    half = element.width.meters / M_PER_FT / 2
                    out.append(Load(*hit, FLOOR_DEAD_LOAD_PSF * half,
                                    FLOOR_LIVE_LOAD_PSF * half, 0.0, load.source))
            elif load.edge is not None:
                out.append(self._deck(load.source, load.edge.width_m, run,
                                      f"{load.source}'s edge"))
            else:
                for tag in load.floors:
                    out.extend(self._floor(line, self.plan.by_tag(tag), run, holes.get(tag, 0)))
                for tag in load.roofs:
                    out.append(self._roof(line, tag, run))

    def _lies_along(self, line, tag, run) -> tuple[float, float] | None:
        """Where beam ``tag`` runs along ``run``, a plate on walls from end to end."""
        other = self.lines.get(tag)
        if (other is None or len(other.bearings) != 1
                or not all(ref in self.index.walls for ref in other.bearings[0].refs)):
            return None
        both = collinear_overlap(line.axis, other.axis, _LINE_M)
        over = _clip(both, run) if both is not None else None
        return over if over is not None and lies_on_walls(self.model, other) else None

    def _ledger(self, line, stair) -> tuple:
        """The stair's ledger along this line: it names one wall and may run on past it."""
        resolved = next((s for s in self.model.stairs if s.tag == stair.tag), None)
        for ref in stair.bearing_refs:
            wall = self.index.walls.get(ref)
            if wall is not None and collinear_overlap(
                    line.axis, wall.axis, _LINE_M) is not None and (
                    ends := self.index._stair_ledger(resolved, ref)):
                return ends
        return ()

    def _roof(self, line, tag, run) -> Load:
        axis = _across(line, tag)
        return self._deck(tag, _roof_tributary(self.index, tag, axis, line.axis[0][axis]),
                          run, tag)

    def _deck(self, tag, trib, run, what) -> Load:
        """``trib`` metres of roof ``tag`` over ``run``."""
        if trib is None:
            raise _Underivable(f"{tag} has no tributary to this line")
        load = roof_load(self.plan)
        if isinstance(load, str):
            raise _Underivable(load)
        feet = trib / M_PER_FT
        return Load(*run, ROOF_DEAD_PSF * feet, 0.0, load.variable_psf * feet, what)

    def _floor(self, line, floor: FloorSystem, run, hole: int = 0) -> list[Load]:
        """``hole``: the side (+/-1) of the line that an opening leaves without deck."""
        if floor.service == "deck":
            raise _Underivable(f"{floor.tag} is an outdoor deck, whose snow this does not size")
        across = 0 if floor.joists.direction == "x" else 1
        if _across(line, floor.tag) != across:
            raise _Underivable(f"{floor.tag}'s joists run along the line")
        c = line.axis[0][across]
        bearers = []  # (offset off the line, lo, hi) of every other bearing line
        for ref in self.index._on_the_lines(floor.joists.bearing_refs):
            ends = self.index._axis_of(ref)
            if ends is None or abs(ends[0][across] - ends[1][across]) > _LINE_M:
                continue
            offset = (ends[0][across] + ends[1][across]) / 2 - c
            if abs(offset) > _LINE_M:
                s = sorted(line.station(p) for p in ends)
                bearers.append((offset, s[0], s[1]))
        outline = [p.xy_m for p in floor.outline] or storey_points(
            self.model.plan, self.model.walls, self.index.storey_of.get(floor.tag))
        deck = [p[across] - c for p in outline]
        extent = _clip((min(line.station(p) for p in outline),
                        max(line.station(p) for p in outline)), run)
        if extent is None:
            return []
        cuts = sorted({*extent, *(s for b in bearers for s in b[1:] if extent[0] < s < extent[1])})
        out: list[Load] = []
        for lo, hi in zip(cuts, cuts[1:], strict=False):
            mid = (lo + hi) / 2
            feet = 0.0
            for sign, reach in ((-1, -min(deck)), (1, max(deck))):
                if sign == hole:
                    continue
                near = [abs(o) for o, a, b in bearers if o * sign > 0 and a <= mid <= b]
                if near:
                    feet += min(near) / 2 / M_PER_FT
                elif reach > _EDGE_M:
                    raise _Underivable(
                        f"{floor.tag} runs {reach / M_PER_FT:.1f}' past the line to no bearing")
            if out and abs(out[-1].dead - feet * FLOOR_DEAD_LOAD_PSF) < 1.0:  # a wall's axis jog
                heavy = max(out[-1].dead / FLOOR_DEAD_LOAD_PSF, feet)
                out[-1] = replace(out[-1], hi=hi, dead=heavy * FLOOR_DEAD_LOAD_PSF,
                                  live=heavy * FLOOR_LIVE_LOAD_PSF)
            else:
                out.append(Load(lo, hi, feet * FLOOR_DEAD_LOAD_PSF, feet * FLOOR_LIVE_LOAD_PSF,
                                0.0, f"{floor.tag} at {feet:.2f}'"))
        return out

    def _landing(self, line, tag, axis, run, out) -> None:
        """A beam landing on ``axis``: its reaction where its own span delivers it."""
        other = self.lines.get(tag)
        if other is None:
            raise _Underivable(f"{tag} lands on the line with no readable axis")
        met = False
        for i, span in enumerate(other.spans()):
            for end, centre in enumerate((span.lo, span.hi)):
                p = other.point(centre)
                s = line.station(p)
                off = math.dist(p, line.point(s))
                if off > _LINE_M:
                    continue
                met = True
                if not run[0] - 1e-6 <= s <= run[1] + 1e-6:
                    continue
                parts = self.reaction_parts(other, i)
                if isinstance(parts, str):
                    raise _Underivable(f"{tag} lands on the line and {parts}")
                dead, live, snow = parts[end]
                out.append(Load(s, s, dead, live, snow, tag))
        if not met:
            raise _Underivable(f"{tag} lands on the line and no span of its own ends there")

    # --- statics -----------------------------------------------------------------------
    def _single(self, line: BeamLine, index: int) -> BeamSpan | str:
        spans = line.spans()
        tag = line.beam.tag
        if not spans:
            return f"{tag} names fewer than two supports with a span between them"
        if len(spans) > 1:
            return f"{tag} runs over {len(spans) + 1} supports; only a simple span is read"
        span = spans[index]
        over = max(span.left.lo, line.length_m - span.right.hi)
        if over > _EDGE_M:
            return f"{tag} runs {over / M_PER_FT:.1f}' past its last support"
        return span

    def reaction_parts(self, line: BeamLine, index: int = 0):
        """((D, L, S) at the left, at the right) in lb, the lap's own load included."""
        span = self._single(line, index)
        if isinstance(span, str):
            return span
        loads = self.loads(line)
        if isinstance(loads, str):
            return loads
        out = []
        for right in (False, True):
            out.append(tuple(sum(_reaction(x, getattr(x, part), span, right) for x in loads)
                             for part in ("dead", "live", "snow")))
        return tuple(out)

    def demand(self, line: BeamLine, index: int = 0) -> SpanDemand | str:
        ends = self.reaction_parts(line, index)
        if isinstance(ends, str):
            return ends
        span, loads = line.spans()[index], self.loads(line)
        total = max(_equivalent_plf(loads, f, span) for f in TOTAL_COMBOS)
        live = max(_equivalent_plf(loads, f, span) for f in LIVE_COMBOS)
        inside = [x for x in loads if x.point and span.left.hi < x.lo < span.right.lo]
        over = tuple(tuple(x.what for x in loads if x.point and (
            x.lo >= span.right.lo if right else x.lo <= span.left.hi)) for right in (False, True))
        shears = [abs(v) for f in TOTAL_COMBOS for v in _end_shears(loads, f, span)]
        reactions = tuple(max(sum(p * f for p, f in zip(end, combo, strict=True))
                              for combo in TOTAL_COMBOS) for end in ends)
        return SpanDemand(total, live, max(shears), reactions,
                          tuple(f"{x.what} {max(x.of(f) for f in TOTAL_COMBOS):,.0f} lb at "
                                f"{(x.lo - span.lo) / M_PER_FT:.1f}'" for x in inside), over)


class _Underivable(Exception):
    pass


def _hole_side(line, opening) -> int:
    """+/-1, the side of the line across the joists where ``opening`` leaves no deck beside
    any of the beam's spans; 0 where its edge is not along them all."""
    if not isinstance(opening, FloorOpening) or not line.spans():
        return 0
    across = _across(line, opening.tag)
    offsets = [p.xy_m[across] - line.axis[0][across] for p in opening.outline]
    side = 1 if sum(offsets) > 0 else -1
    edge = [p.xy_m for p, off in zip(opening.outline, offsets, strict=True)
            if abs(off) <= line.section.width_m / 2 + _LINE_M]
    if len(edge) != 2 or min(o * side for o in offsets) < -_LINE_M:
        return 0
    lo, hi = sorted(line.station(p) for p in edge)
    clear = all(lo <= s.left.hi + _MIN_M and hi >= s.right.lo - _MIN_M for s in line.spans())
    return side if clear else 0


def _across(line, tag: str) -> int:
    """The plan axis square to the line; ``tag``'s tributary is only read along that."""
    drift = [abs(d) * line.length_m for d in line.direction]
    if min(drift) > _LINE_M:
        raise _Underivable(f"{tag} loads it on a skew: the line runs along neither plan axis")
    return drift.index(min(drift))


def _clip(a, b) -> tuple[float, float] | None:
    lo, hi = max(a[0], b[0]), min(a[1], b[1])
    return (lo, hi) if hi - lo > _MIN_M else None


def _reaction(load: Load, w: float, span: BeamSpan, right: bool) -> float:
    """One support's share of a load of intensity ``w``, by moments about the other; a load
    beyond a support's centre, or a point over its lap, is all that support's."""
    def share(s: float) -> float:
        if load.point and not span.left.hi < s < span.right.lo:
            return float((s >= span.right.lo) == right)
        f = min(1.0, max(0.0, (s - span.lo) / span.length_m))
        return f if right else 1.0 - f

    if load.point:
        return w * share(load.lo)
    cuts = sorted({load.lo, load.hi, *(s for s in (span.lo, span.hi) if load.lo < s < load.hi)})
    return sum(w * (b - a) / M_PER_FT * (share(a) + share(b)) / 2
               for a, b in zip(cuts, cuts[1:], strict=False))


def _inside(loads, span: BeamSpan):
    """``loads`` on the span alone, stations from its left centre in feet."""
    for x in loads:
        lo, hi = max(x.lo, span.lo), min(x.hi, span.hi)
        if x.point and not span.left.hi < x.lo < span.right.lo or hi < lo:
            continue
        yield (lo - span.lo) / M_PER_FT, (hi - span.lo) / M_PER_FT, x


def _end_shears(loads, factors, span: BeamSpan) -> tuple[float, float]:
    length = span.length_m / M_PER_FT
    left = right = 0.0
    for a, b, x in _inside(loads, span):
        w = x.of(factors) * (1.0 if x.point else b - a)
        right += w * (a + b) / 2 / length
        left += w * (1 - (a + b) / 2 / length)
    return left, right


def _moments(loads, factors, span: BeamSpan) -> list[float]:
    """lb-ft at ``_STEPS`` + 1 even stations."""
    length = span.length_m / M_PER_FT
    left, _right = _end_shears(loads, factors, span)
    inside = [(a, b, x.of(factors), x.point) for a, b, x in _inside(loads, span)]

    def moment(s: float) -> float:
        m = left * s
        for a, b, w, point in inside:
            if s > a:
                m -= w * (s - a) if point else w * (min(s, b) - a) * (s - (a + min(s, b)) / 2)
        return m

    return [moment(i * length / _STEPS) for i in range(_STEPS + 1)]


def _equivalent_plf(loads, factors, span: BeamSpan) -> float:
    """The uniform load with the same greatest moment or deflection, whichever is more."""
    length = span.length_m / M_PER_FT
    ms, h = _moments(loads, factors, span), length / _STEPS
    # EI times the deflection, by integrating M twice and closing the far end on its support.
    slope = [0.0]
    for m0, m1 in zip(ms, ms[1:], strict=False):
        slope.append(slope[-1] + (m0 + m1) / 2 * h)
    drop = [0.0]
    for t0, t1 in zip(slope, slope[1:], strict=False):
        drop.append(drop[-1] + (t0 + t1) / 2 * h)
    sag = max(drop[-1] * i / _STEPS - y for i, y in enumerate(drop))
    return max(8 * max(ms) / length ** 2, sag * 384 / (5 * length ** 4))
