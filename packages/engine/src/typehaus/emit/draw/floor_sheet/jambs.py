"""Where an opening no string outside the plan locates stands: its nearer rough jamb, off the
face of the studs (or the concrete) of the wall beside it. A wall that stops on its own is as long
as from the studs of the last wall it meets."""

from __future__ import annotations

import math
from collections.abc import Collection
from dataclasses import dataclass, replace

from shapely.geometry import LineString, Point, Polygon, box

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.floor_sheet.canvas import HARD, TAG, Box, Canvas, polygons
from typehaus.emit.draw.floor_sheet.outdoor import leader
from typehaus.emit.draw.floor_sheet.wall_stations import framing, free_ends
from typehaus.emit.draw.floor_sheet.walls import cut_walls, cuts_through, wall_shape
from typehaus.emit.draw.lineweights import LIGHT, REFERENCE
from typehaus.emit.draw.plan_marks import opening_type_marks
from typehaus.quantities import M_PER_IN
from typehaus.resolve.geometry import opening_center, wall_frame
from typehaus.resolve.model import ResolvedModel, ResolvedOpening, ResolvedWall
from typehaus.resolve.overlay import union_all
from typehaus.takeoff.stone_pieces import inches_text

_MEET_IN = 2.0        #: framing this near a wall's framing stands against it, or its board does
_SQUARE = 0.1         #: how far off square a wall beside may stand
_LEAST_IN = 0.25      #: a rough opening this near the studs beside it starts at them
_LANES = 12           #: how far off its wall a string may stand, and its step on paper
_LANE_IN = 0.05
_TICK_IN = 0.04
_TIGHT_IN = 0.2       #: a string shorter than this on paper takes outside arrows, with room
_TAIL_IN = 0.12
_TICKS_IN = 0.08      #: a string shorter than this has no room for its two ticks
_CLOSE_IN = 0.55      #: two strings nearer than this on paper say which door each is
_KNOT_IN = 0.35       #: this near two others, a tight string says itself in a note instead
_CROWDED = 0.8        #: what a figure hard against a mark or another figure costs
_BESIDE_IN = 0.16     #: where a wall's length is lettered, off its face
_HOLD = 2.0           #: what an inch of that place costs a name
LAYER = "A-ANNO-DIMS"


@dataclass(frozen=True)
class Jamb:
    opening: ResolvedOpening | None   #: ``None``: the string is a wall's length
    wall: ResolvedWall
    face: float                       #: stations along the wall from its start, inches
    edge: float
    ends_wall: bool = False           #: no wall beside: ``face`` is the end of its own framing
    arrows: bool = False              #: too short for ticks: its arrows stand outside, pointing in

    @property
    def distance(self) -> float:
        return round(abs(self.edge - self.face) * 8.0) / 8.0

    def point(self, station: float, off: float = 0.0) -> tuple[float, float]:
        (ox, oy), (tx, ty), (nx, ny), _length = wall_frame(self.wall)
        return (ox / M_PER_IN + tx * station + nx * off, oy / M_PER_IN + ty * station + ny * off)


def jambs(model: ResolvedModel, storey: str, located: Collection[str]) -> list[Jamb]:
    """One a cut opening not in ``located`` (tags)."""
    walls = cut_walls(model, storey)
    studs = {w.tag: framing(w) for w in walls}
    hosts = {w.tag: w for w in walls}
    out = []
    for opening in model.openings:
        wall = hosts.get(opening.host_wall)
        if wall is None or opening.tag in located or not cuts_through(opening):
            continue
        found = _nearer(opening, wall, walls, studs)
        if found is not None:
            out.append(found)
    return out


def lengths(model: ResolvedModel, storey: str, inside: Collection[ResolvedWall]) -> list[Jamb]:
    """Each wall of ``inside`` that stops on its own, once."""
    found = {}
    for free in free_ends(cut_walls(model, storey), inside):
        found.setdefault((free.wall.tag, *sorted((free.start, free.end))),
                         Jamb(None, free.wall, free.start, free.end))
    return list(found.values())


def reserve_lengths(c: Canvas, model: ResolvedModel, storey: str) -> None:
    """Hold names a little off the walls that stop on their own: their length goes beside them."""
    for wall in lengths(model, storey, cut_walls(model, storey)):
        off = wall.wall.thickness_m / M_PER_IN / 2.0 + _BESIDE_IN * c.per
        for side in (-off, off):
            c.keep_clear(LineString([wall.point(wall.face, side), wall.point(wall.edge, side)]),
                         _HOLD)


def _nearer(opening, wall, walls, studs) -> Jamb | None:
    (ox, oy), (tx, ty), _n, _length = wall_frame(wall)
    at = opening_center(wall, opening)
    own = studs[wall.tag]
    if at is None or not own:
        return None

    def along(shape: Polygon) -> list[float]:
        return [(x - ox / M_PER_IN) * tx + (y - oy / M_PER_IN) * ty
                for x, y in shape.exterior.coords]

    middle = ((at[0] - ox) * tx + (at[1] - oy) * ty) / M_PER_IN
    half = opening.width_m / M_PER_IN / 2.0
    low, high = middle - half, middle + half
    pocket = (opening.pocket_run_m or 0.0) * (opening.pocket_sign or 0) / M_PER_IN
    low, high = min(low, low + pocket), max(high, high + pocket)  # its frame is in the opening
    found: list[Jamb] = []
    for other in walls:
        _o, (ux, uy), _m, _l = wall_frame(other)
        if other is wall or abs(tx * ux + ty * uy) > _SQUARE:
            continue
        for shape in studs[other.tag]:
            if min(shape.distance(mine) for mine in own) > _MEET_IN:
                continue
            stations = along(shape)
            if max(stations) <= low + 0.1:
                found.append(Jamb(opening, wall, max(stations), low))
            if min(stations) >= high - 0.1:
                found.append(Jamb(opening, wall, min(stations), high))
    if found:
        return min(found, key=lambda j: abs(j.edge - j.face))
    ends = [s for mine in own for s in along(mine)]
    return min((Jamb(opening, wall, min(ends), low, True),
                Jamb(opening, wall, max(ends), high, True)),
               key=lambda j: abs(j.edge - j.face))


def emit_jambs(c: Canvas, model: ResolvedModel, storey: str, located: Collection[str],
               walls, inside: Collection[ResolvedWall] = (), steps: Collection = ()) -> bool:
    """A short string beside each, clear of every mark and of the others; whether there was
    one. ``walls`` is their cut poche, ``inside`` the walls to give a length to, ``steps``
    where ``wall_steps`` puts a figure too, model inches."""
    marks = opening_type_marks(model)
    found = [j for j in jambs(model, storey, located) if c.holds(j.point(j.edge))]
    found += [j for j in lengths(model, storey, inside)
              if c.holds(j.point(j.edge)) and c.holds(j.point(j.face))]
    # The shortest go last: they alone have another way to be said.
    found = sorted((j for j in found if j.distance >= _LEAST_IN),
                   key=lambda j: j.opening is not None and _is_tight(c, j, _TICKS_IN))
    flights = union_all([Polygon([to_in(p) for p in s.outline]).buffer(0) for s in model.stairs
                         if storey in (s.storey, s.to_storey) and len(s.outline) >= 3])
    runs = [LineString([j.point(j.face), j.point(j.edge)]) for j in found]
    beside = [*runs, *map(Point, steps)]
    drawn = False
    for jamb, run in zip(found, runs, strict=True):
        text = _text(jamb.distance)
        mark = marks.get(jamb.opening.tag) if jamb.opening is not None else None
        if mark and any(run is not other and run.distance(other) < _CLOSE_IN * c.per
                        for other in runs):
            text = f"{mark}: {text}"
        # In a flight a wall's length reads as the flight's: beside it, or saying what it is.
        length = jamb.opening is None and not flights.is_empty
        spot = None
        # An arrow's tail takes the paper of a string at the same corner.
        alone = not any(run is not other and run.distance(other) < _TIGHT_IN * c.per
                        and not _is_tight(c, it, _TICKS_IN)
                        for it, other in zip(found, runs, strict=True))
        knot = sum(run is not other and run.distance(other) < _KNOT_IN * c.per
                   for other in beside) > 1
        if mark and knot and _is_tight(c, jamb) and _noted(c, jamb, mark):
            drawn = True
            continue
        if _is_tight(c, jamb) and (alone or _is_tight(c, jamb, _TICKS_IN)):
            tight = replace(jamb, arrows=True)
            if (spot := _spot(c, tight, text, walls, flights if length else None)) is not None:
                jamb = tight
            elif mark and _is_tight(c, jamb, _TICKS_IN) and _noted(c, jamb, mark):
                drawn = True
                continue
        spot = spot or _spot(c, jamb, text, walls, flights if length else None)
        if length and spot is None and flights.distance(run) < 1.0 * c.per:
            text = f"WALL {text}"
            spot = _spot(c, jamb, text, walls)
        if spot is not None:
            _reserve(c, jamb, spot[0])
            _draw(c, jamb, spot[0])
            c.text(spot[1], text, TAG, rotation=spot[2], layer=LAYER)
            drawn = True
            continue
        # No room beside its line: the line, and the figure at a leader's end.
        off = _clearest(c, jamb, walls)
        clash = _clash(c, jamb, off, walls)
        _reserve(c, jamb, off)
        middle = jamb.point((jamb.face + jamb.edge) / 2.0, off)
        if leader(c, middle, [(text, TAG)], "opening"):
            _draw(c, jamb, off)
            drawn = True
            if clash:
                c.lose(text, _around(jamb.point(jamb.face, off), jamb.point(jamb.edge, off)),
                       kind="overlap", detail="its line runs through a mark or another dimension",
                       dimension_kind="opening")
    return drawn


def _noted(c: Canvas, jamb: Jamb, mark: str) -> bool:
    """The offset in words, its leader's end on the bit of wall it measures."""
    half = 0.4 * jamb.wall.thickness_m / M_PER_IN
    middle = (jamb.face + jamb.edge) / 2.0
    tips = [jamb.point(middle, off) for off in (0.0, half, -half)]
    return leader(c, tips[0], [(f"{mark}: RO {_text(jamb.distance)}", TAG),
                               ("OFF THE STUDS", TAG)], "opening", cross=8.0, also=tips[1:],
                  must=False)


def _text(distance: float) -> str:
    from typehaus.emit.draw.typography import feet_inches_8th

    return inches_text(distance) if distance < 24.0 else feet_inches_8th(distance)


def _spot(c: Canvas, jamb: Jamb, text: str, walls, off_limits=None):
    """``(offset of the line from the wall's axis, lettering centre, its turn)``, neither over
    ``off_limits``."""
    _o, (tx, ty), (nx, ny), _length = wall_frame(jamb.wall)
    if min(abs(tx), abs(ty)) > 0.02:
        return None  # lettering stands level or upright
    level = abs(tx) > abs(ty)
    low, high = sorted((jamb.face, jamb.edge))
    middle, span = (low + high) / 2.0, high - low
    w, h = c.size(text, TAG)
    p = c.per
    fits = span > w + 0.06 * p
    turns = (0.0,) if level else (90.0,) if fits else (90.0, 0.0)
    best = None
    for side, step, off in _lanes(c, jamb):
        a, b = jamb.point(low + min(0.8, span / 4), off), jamb.point(high, off)
        line = 0.35 * step + 0.5 * c.cost(_around(a, b, 0.3))
        if (best is not None and line >= best[0]) or _clash(c, jamb, off, walls):
            continue
        if off_limits is not None and LineString([a, b]).intersects(off_limits):
            continue
        own_ink = [LineString(stroke) for stroke in _strokes(c, jamb, off)]
        for turn in turns:
            size = (w, h) if turn == 0.0 else (h, w)
            along = size[0] if level else size[1]    # of the lettering, on the wall's run
            deep = size[1] if level else size[0]
            spots = [(middle + slide, off + way * (deep / 2.0 + 0.045 * p),
                      0.15 * abs(slide) / p + (0.0 if way == side else 0.2))
                     for way in (side, -side)
                     for slide in (0.0, *(k * 0.08 * p * s for k in range(1, 7)
                                          for s in (1, -1)))
                     if abs(slide) < (span + along) / 2.0]   # still beside its line
            spots += [(end + s * (along / 2.0 + 0.07 * p + _past(c, jamb)), off, 0.3)
                      for end, s in ((high, 1.0), (low, -1.0))]
            for station, out, own in spots:
                x, y = jamb.point(station, out)
                if not c.holds((x, y)):
                    continue
                at = (x - size[0] / 2, y - size[1] / 2, x + size[0] / 2, y + size[1] / 2)
                cost = line + own + 3.0 * sum(
                    box(*at).intersects(stroke) for stroke in own_ink)
                if (best is not None and cost >= best[0]) or (
                        off_limits is not None and box(*at).intersects(off_limits)):
                    continue
                under = c.cost(at)
                cost += under + _CROWDED * (under < HARD <= c.cost(_grown(at, 0.05 * p)))
                if best is None or cost < best[0]:
                    best = (cost, off, (x, y), turn)
    return None if best is None or best[0] >= HARD else best[1:]


def _wall_faces(jamb: Jamb) -> dict[float, float]:
    """Offsets of the wall's two faces from its axis, by side."""
    _o, _t, (nx, ny), _length = wall_frame(jamb.wall)
    x0, y0 = jamb.point(0.0)
    across = [(x - x0) * nx + (y - y0) * ny for part in polygons(wall_shape(jamb.wall))
              for x, y in part.exterior.coords]
    return {1.0: max(across), -1.0: min(across)}


def _lanes(c: Canvas, jamb: Jamb) -> list[tuple[float, int, float]]:
    """``(side, step, offset from the wall's axis)`` of each place its line may stand."""
    middle = (jamb.face + jamb.edge) / 2.0
    lanes = [(side, step, face + side * (0.08 + _LANE_IN * step) * c.per)
             for side, face in _wall_faces(jamb).items() for step in range(_LANES)]
    return [lane for lane in lanes if c.holds(jamb.point(middle, lane[2]))] or lanes[:1]


def _past(c: Canvas, jamb: Jamb) -> float:
    """How far the line runs on past its two ends: a tick's reach, or an outside arrow's."""
    return (_TAIL_IN if jamb.arrows else _TICK_IN) * c.per


def _is_tight(c: Canvas, jamb: Jamb, limit: float = _TIGHT_IN) -> bool:
    return abs(jamb.edge - jamb.face) < limit * c.per


def _strokes(c: Canvas, jamb: Jamb, off: float) -> list[tuple]:
    """Its line, past its ticks, and its two witness lines from the wall's face."""
    k, past = _TICK_IN * c.per, _past(c, jamb)
    low, high = sorted((jamb.face, jamb.edge))
    side = math.copysign(1.0, off - sum(_wall_faces(jamb).values()) / 2.0)
    face = _wall_faces(jamb)[side] + side * 0.2
    return [(jamb.point(low - past, off), jamb.point(high + past, off)),
            *((jamb.point(at, face), jamb.point(at, off + side * k)) for at in (low, high))]


def _clash(c: Canvas, jamb: Jamb, off: float, walls) -> int:
    """How many marks, figures and other strings its line and witness lines would run through."""
    return sum(c.crosses(a, b, walls) for a, b in _strokes(c, jamb, off))


def _clearest(c: Canvas, jamb: Jamb, walls) -> float:
    return min((off for _side, _step, off in _lanes(c, jamb)),
               key=lambda off: (_clash(c, jamb, off, walls), c.cost(
                   _around(jamb.point(jamb.face, off), jamb.point(jamb.edge, off), 0.3))))


def _reserve(c: Canvas, jamb: Jamb, off: float) -> None:
    line, *witnesses = _strokes(c, jamb, off)
    c.keep_clear(box(*_around(*line, _TICK_IN * c.per)), HARD)
    for a, b in witnesses:
        c.keep_clear(box(*_around(a, b, 0.3)), HARD)


def _draw(c: Canvas, jamb: Jamb, off: float) -> None:
    a, b = jamb.point(jamb.face, off), jamb.point(jamb.edge, off)
    k = _TICK_IN * c.per
    if jamb.arrows:
        _arrows(c, jamb, off)
        for station in (jamb.face, jamb.edge):
            c.line([jamb.point(station, off / 3.0), jamb.point(station, off + math.copysign(
                k, off))], LAYER, REFERENCE, fixed=True)
        return
    c.line([a, b], LAYER, REFERENCE, fixed=True, soft=8.0)
    past = off + math.copysign(k, off)
    for station, (x, y) in ((jamb.face, a), (jamb.edge, b)):
        c.line([(x - k, y - k), (x + k, y + k)], LAYER, LIGHT * 1.4, fixed=True)
        c.line([jamb.point(station, off / 3.0), jamb.point(station, past)], LAYER, REFERENCE,
               fixed=True)


def _arrows(c: Canvas, jamb: Jamb, off: float) -> None:
    low, high = sorted((jamb.face, jamb.edge))
    for tip, way in ((low, -1.0), (high, 1.0)):
        tail, back = tip + way * _TAIL_IN * c.per, tip + way * 0.065 * c.per
        c.line([jamb.point(tip, off), jamb.point(tail, off)], LAYER, REFERENCE, fixed=True,
               soft=8.0)
        c.line([jamb.point(back, off + 0.025 * c.per), jamb.point(tip, off),
                jamb.point(back, off - 0.025 * c.per)], LAYER, LIGHT * 1.4, fixed=True)


def _grown(at: Box, by: float) -> Box:
    return at[0] - by, at[1] - by, at[2] + by, at[3] + by


def _around(a, b, air: float = 0.0) -> Box:
    return (min(a[0], b[0]) - air, min(a[1], b[1]) - air,
            max(a[0], b[0]) + air, max(a[1], b[1]) + air)
