"""Which string gives each inside wall: the one it stands nearer, unless it would be a sliver there.

A station is a wall's south or west stud face, metres. Two walls under a foot apart never share a
string: the shorter goes to the far side's, or takes a string of its own to the nearer corner.
"""

from __future__ import annotations

from collections.abc import Collection, Iterable
from dataclasses import dataclass, field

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
_ONE_LINE_M = 2.1 * M_PER_IN      #: 2x4 and 2x6 runs of one wall, not two walls
_EIGHTH_M = M_PER_IN / 8.0
_SHORT_WALL_M = 12.0 * M_PER_IN
_MEET_IN = 2.0        #: framing this near a wall's framing stands against it, or its board does
_SQUARE = 0.1
_OPPOSITE = {"S": "N", "N": "S", "W": "E", "E": "W"}


@dataclass(frozen=True)
class Station:
    at: float
    length: float          #: of the wall there; nothing for the end of one


@dataclass
class SideString:
    chain: list[float] = field(default_factory=list)
    alone: list[list[float]] = field(default_factory=list)   #: a wall's own, from a corner
    stepped: bool = False


def side_strings(walls: Iterable[ResolvedWall], ends: Collection[tuple[int, float, float]],
                 faces: tuple[float, float, float, float], out: dict[str, float],
                 ) -> dict[str, SideString]:
    """``walls`` stand inside; ``ends`` are ``(axis, station, where it stands across)`` of ones
    that touch no other; ``out`` is where each side's strings begin, inches."""
    found: dict[str, list[Station]] = {side: [] for side in out}
    runs = [run for wall in walls if (run := _run(wall)) is not None]
    for axis, at, length, middle in runs:
        if max(other[2] for other in runs if other[0] == axis
               and abs(other[1] - at) <= _ONE_LINE_M) < _SHORT_WALL_M:
            continue   # piers and nibs of an opening
        found[_nearer(axis, middle, out)].append(Station(at, length))
    for axis, at, middle in ends:
        if all(abs(run[1] - at) > _EIGHTH_M for run in runs if run[0] == axis):
            found[_nearer(axis, middle, out)].append(Station(at, 0.0))
    strings, loose = {}, []
    for side, stations in found.items():
        lo, hi = faces[:2] if side in "SN" else faces[2:]
        lines, stepped = _lines([s for s in stations
                                 if s.at - lo >= _MIN_CLEAR_M and hi - s.at >= _MIN_CLEAR_M])
        while (weak := _sliver(lines)) is not None:
            lines.remove(weak)
            loose.append((side, weak))
        strings[side] = (lines, stepped)
    alone: dict[str, list] = {side: [] for side in found}
    for side, line in loose:
        there = strings.get(_OPPOSITE[side], ([], False))[0]
        if any(abs(line.at - other.at) <= _EIGHTH_M for other in there):
            continue
        if _OPPOSITE[side] in strings and all(abs(line.at - o.at) >= _LEAST_M for o in there):
            there.append(line)
        else:
            alone[side].append(line.at)
    result = {}
    for side, (lines, stepped) in strings.items():
        lo, hi = faces[:2] if side in "SN" else faces[2:]
        at = sorted(line.at for line in lines)
        result[side] = SideString(
            snap_chain([lo, *at, hi]) if at else [],
            [[lo, s] if s - lo <= hi - s else [s, hi] for s in sorted(alone[side])], stepped)
    return result


def _run(wall: ResolvedWall) -> tuple[int, float, float, float] | None:
    """``(axis of its station, station, length, where its middle is across)``."""
    (ax, ay), (bx, by) = wall.axis
    axis = 0 if abs(by - ay) > abs(bx - ax) else 1
    face = min((p[axis] for layer in wall.layers if layer.function == "structure"
                for p in layer.polygon), default=None)
    if face is None:
        return None
    return axis, face, abs(bx - ax) + abs(by - ay), ((ay + by) if axis == 0 else (ax + bx)) / 2


def _nearer(axis: int, middle: float, out: dict[str, float]) -> str:
    return min((side for side in out if side in ("SN" if axis == 0 else "WE")),
               key=lambda side: abs(out[side] * M_PER_IN - middle))


def _lines(stations: list[Station]) -> tuple[list[Station], bool]:
    """Runs of one wall as one station, the longer run's, and whether any changes size."""
    groups: list[list[Station]] = []
    for station in sorted(stations, key=lambda s: s.at):
        last = groups[-1][0] if groups else None
        if last is not None and last.length and station.length \
                and station.at - last.at <= _ONE_LINE_M:
            groups[-1].append(station)
        else:
            groups.append([station])
    kept, stepped = [], False
    for group in groups:
        runs: dict[float, float] = {}
        for station in group:
            at = round(station.at, 3)
            runs[at] = runs.get(at, 0.0) + station.length
        best = max(runs, key=lambda at: (runs[at], -at))
        kept.append(Station(best, sum(runs.values())))
        stepped |= max(runs) - min(runs) > _EIGHTH_M
    return kept, stepped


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
