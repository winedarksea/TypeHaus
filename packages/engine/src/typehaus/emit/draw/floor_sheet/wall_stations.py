"""Which string gives each inside wall: the one it stands nearer, unless it would be a sliver there.

A station is a wall's own south or west stud face, metres, to 1/8". Two walls under a foot apart
never share a string: the shorter goes to the far side's, or takes a string of its own to the
nearer corner. Where one straight wall changes stud size its longer run is the station, and a
:class:`Step` says how far the other's face is off it.
"""

from __future__ import annotations

from collections.abc import Collection, Iterable
from dataclasses import dataclass, field, replace

from shapely.geometry import LineString, Point, Polygon, box

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.dimension_rows import snap_chain
from typehaus.quantities import M_PER_IN
from typehaus.resolve.geometry import wall_frame
from typehaus.resolve.model import ResolvedWall
from typehaus.resolve.overlay import union_all

THIN_M = 12.0 * M_PER_IN
_LEAST_M = 11.9 * M_PER_IN        #: nearer stations than this make a sliver
_MIN_CLEAR_M = 8.0 * M_PER_IN     #: a lining this near the outside wall is not a room's
_STEP_M = 2.1 * M_PER_IN          #: 2x4 and 2x6 runs of one wall are this near one line
_JOIN_M = 4.0 * M_PER_IN          #: and end this near each other
_EIGHTH_M = M_PER_IN / 8.0
_MEET_IN = 2.0        #: framing this near a wall's framing stands against it, or its board does
_SQUARE = 0.1
_OPPOSITE = {"S": "N", "N": "S", "W": "E", "E": "W"}


@dataclass(frozen=True)
class Run:
    axis: int              #: of its station: 0 for a wall running north and south
    at: float
    low: float             #: its ends, across
    high: float

    @property
    def length(self) -> float:
        return self.high - self.low


@dataclass(frozen=True)
class Station:
    at: float
    length: float          #: of the wall there; nothing for the end of one


@dataclass(frozen=True)
class Step:
    """Where a straight wall changes size: its stud face at ``near`` (south or west) moves to
    ``far`` past ``where`` along it, for ``length`` toward ``way``. Metres."""

    axis: int
    near: float
    far: float
    where: float
    way: int
    length: float


@dataclass
class SideString:
    chain: list[float] = field(default_factory=list)
    alone: list[list[float]] = field(default_factory=list)   #: a wall's own, from a corner
    steps: list[Step] = field(default_factory=list)


def side_strings(walls: Iterable[ResolvedWall], ends: Collection[tuple[int, float, float]],
                 faces: tuple[float, float, float, float], out: dict[str, float],
                 ) -> dict[str, SideString]:
    """``walls`` stand inside; ``ends`` are ``(axis, station, where it stands across)`` of ones
    that touch no other; ``out`` is where each side's strings begin, inches."""
    found: dict[str, list[Run]] = {side: [] for side in out}
    runs = [run for wall in walls if (run := _run(wall)) is not None]
    for run in runs:
        found[_nearer(run.axis, (run.low + run.high) / 2, out)].append(run)
    for axis, at, middle in ends:
        if all(abs(run.at - at) > _EIGHTH_M for run in runs if run.axis == axis):
            found[_nearer(axis, middle, out)].append(Run(axis, at, middle, middle))
    strings, loose = {}, []
    for side, own in found.items():
        lo, hi = faces[:2] if side in "SN" else faces[2:]
        lines, steps = _lines([r for r in own
                               if r.at - lo >= _MIN_CLEAR_M and hi - r.at >= _MIN_CLEAR_M])
        while (weak := _sliver(lines)) is not None:
            lines.remove(weak)
            loose.append((side, weak))
        strings[side] = (lines, steps)
    alone: dict[str, list] = {side: [] for side in found}
    for side, line in loose:
        there = strings.get(_OPPOSITE[side], ([], []))[0]
        if any(abs(line.at - other.at) <= _EIGHTH_M for other in there):
            continue
        if _OPPOSITE[side] in strings and all(abs(line.at - o.at) >= _LEAST_M for o in there):
            there.append(line)
        else:
            alone[side].append(line.at)
    result = {}
    for side, (lines, steps) in strings.items():
        lo, hi = faces[:2] if side in "SN" else faces[2:]
        at = sorted(line.at for line in lines)
        result[side] = SideString(
            snap_chain([lo, *at, hi]) if at else [],
            [[lo, s] if s - lo <= hi - s else [s, hi] for s in sorted(alone[side])], steps)
    return result


def _run(wall: ResolvedWall) -> Run | None:
    (ax, ay), (bx, by) = wall.axis
    axis = 0 if abs(by - ay) > abs(bx - ax) else 1
    face = min((p[axis] for layer in wall.layers if layer.function == "structure"
                for p in layer.polygon), default=None)
    if face is None:
        return None
    return Run(axis, face, *sorted((ay, by) if axis == 0 else (ax, bx)))


def _nearer(axis: int, middle: float, out: dict[str, float]) -> str:
    return min((side for side in out if side in ("SN" if axis == 0 else "WE")),
               key=lambda side: abs(out[side] * M_PER_IN - middle))


def _lines(runs: list[Run]) -> tuple[list[Station], list[Step]]:
    """One station a wall face, and the steps to the faces that take none: a run of a wall whose
    longer run is another size."""
    straight: list[list[Run]] = []
    for run in sorted(runs, key=lambda r: (r.low, r.at)):
        joined = [line for line in straight if any(_joined(run, other) for other in line)]
        straight = [line for line in straight if line not in joined]
        straight.append([run, *(other for line in joined for other in line)])
    lengths: dict[float, float] = {}
    steps: list[Step] = []
    for line in straight:
        total: dict[float, float] = {}
        for run in line:
            at = _same(total, run.at)
            total[at] = total.get(at, 0.0) + run.length
        best = max(total, key=lambda at: (total[at], -at))
        at = _same(lengths, best)
        lengths[at] = lengths.get(at, 0.0) + sum(total.values())
        placed = [replace(r, at=at) for r in line if abs(r.at - best) <= _EIGHTH_M]
        rest = [r for r in line if abs(r.at - best) > _EIGHTH_M]
        while rest:   # each step from the run before it
            here, run = next((p, r) for r in rest for p in placed if _joined(p, r))
            rest.remove(run)
            placed.append(run)
            if abs(run.at - here.at) > _EIGHTH_M:
                steps.append(_step(here, run))
    return [Station(at, length) for at, length in sorted(lengths.items())], steps


def _same(known: Iterable[float], at: float) -> float:
    return next((other for other in known if abs(other - at) <= _EIGHTH_M), at)


def _joined(a: Run, b: Run) -> bool:
    """Whether two runs are one straight wall: end to end, their faces no more than a stud size
    apart."""
    gap = max(a.low, b.low) - min(a.high, b.high)
    return min(a.length, b.length) > 0.0 and abs(a.at - b.at) <= _STEP_M and abs(gap) <= _JOIN_M


def _step(a: Run, b: Run) -> Step:
    near, far = sorted((a, b), key=lambda r: r.at)
    way = 1 if far.low + far.high > near.low + near.high else -1
    return Step(near.axis, near.at, far.at, far.low if way > 0 else far.high, way, far.length)


def _sliver(lines: list[Station]) -> Station | None:
    """The shorter of two walls too near each other for one string."""
    for a, b in zip(lines, lines[1:], strict=False):
        if b.at - a.at < _LEAST_M:
            return min(a, b, key=lambda line: line.length)
    return None


# --------------------------------------------------------------- walls that stop on their own


@dataclass(frozen=True)
class Free:
    """A wall end no other wall meets, by stations along ``wall`` from its start, inches."""

    wall: ResolvedWall
    end: float
    start: float           #: the studs of the nearest wall its run meets, or its own other end
    meets: bool


def framing(wall: ResolvedWall) -> list[Polygon]:
    return [Polygon([to_in(p) for p in layer.polygon]).buffer(0) for layer in wall.layers
            if layer.function == "structure" and len(layer.polygon) >= 3]


def free_ends(walls: list[ResolvedWall], inside: Iterable[ResolvedWall]) -> list[Free]:
    shapes = {w.tag: framing(w) for w in walls}
    outline = box(*union_all([p for found in shapes.values() for p in found]).bounds).exterior \
        if any(shapes.values()) else None
    out = []
    for wall in inside:
        own = shapes[wall.tag]
        if not own:
            continue
        along = _along(wall)
        low, high = min(s for p in own for s in along(p)), max(s for p in own for s in along(p))
        for end, other in ((low, high), (high, low)):
            at = Point(_point(wall, end))
            if outline is not None and outline.distance(at) < _MIN_CLEAR_M / M_PER_IN:
                continue   # it stops at the building's face, under the roof
            if any(shape.distance(at) <= _MEET_IN + 1.0 for tag, found in shapes.items()
                   if tag != wall.tag for shape in found):
                continue
            stops = [s for s in _crossings(wall, walls, shapes) if abs(s - end) > 6.0
                     and (s < end) == (other < end)]
            out.append(Free(wall, end, min(stops, key=lambda s: abs(s - end)) if stops else other,
                            bool(stops)))
    return out


def _along(wall: ResolvedWall):
    (ox, oy), (tx, ty), _n, _length = wall_frame(wall)
    return lambda shape: [(x - ox / M_PER_IN) * tx + (y - oy / M_PER_IN) * ty
                          for x, y in shape.exterior.coords]


def _point(wall: ResolvedWall, station: float) -> tuple[float, float]:
    (ox, oy), (tx, ty), _n, _length = wall_frame(wall)
    return ox / M_PER_IN + tx * station, oy / M_PER_IN + ty * station


def _square_to(wall: ResolvedWall, other: ResolvedWall) -> bool:
    (_o, (tx, ty), _n, _l), (_p, (ux, uy), _m, _k) = wall_frame(wall), wall_frame(other)
    return abs(tx * ux + ty * uy) <= _SQUARE


def _crossings(wall: ResolvedWall, walls, shapes) -> list[float]:
    """Both stud faces of every wall that meets the straight run ``wall`` is part of."""
    line, run, grown = _line_through(wall), [wall], True
    while grown:
        grown = False
        for other in walls:
            if other in run or _square_to(wall, other) or not shapes[other.tag]:
                continue
            if max(line.distance(Point(p)) for p in other.axis) < 3.0 * M_PER_IN and any(
                    a.distance(b) < _MEET_IN for mine in run
                    for a in shapes[mine.tag] for b in shapes[other.tag]):
                run.append(other)
                grown = True
    along, out = _along(wall), []
    for other in walls:
        if not _square_to(wall, other):
            continue
        for shape in shapes[other.tag]:
            if any(shape.distance(mine) <= _MEET_IN for part in run for mine in shapes[part.tag]):
                stations = along(shape)
                out += [min(stations), max(stations)]
    return out


def _line_through(wall: ResolvedWall) -> LineString:
    (ax, ay), (bx, by) = wall.axis
    dx, dy = bx - ax, by - ay
    return LineString([(ax - 99 * dx, ay - 99 * dy), (bx + 99 * dx, by + 99 * dy)])
