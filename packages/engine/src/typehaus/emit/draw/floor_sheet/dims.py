"""Dimension strings round the plan: openings, then inside walls, then the overall.

Every string stands past what is drawn on its side (a porch, a pad, the marks), 3/8" of paper
apart. An inside wall is one station (``wall_stations``), its studs' south or west face: its
thickness is its wall type's to say, not a sliver in every string (``wall_steps`` has the rest).
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field

from shapely.geometry import box

from typehaus.emit.draw._shared import is_masonry_host, wall_face_bounds
from typehaus.emit.draw.dimension_rows import snap_chain
from typehaus.emit.draw.floor_sheet.canvas import HARD, TAG, Canvas
from typehaus.emit.draw.floor_sheet.wall_stations import (
    THIN_M,
    Step,
    free_ends,
    side_strings,
)
from typehaus.emit.draw.floor_sheet.walls import cut_walls, cuts_through
from typehaus.emit.draw.lineweights import LIGHT, REFERENCE
from typehaus.emit.draw.print_report import DimensionKind
from typehaus.emit.draw.typography import feet_inches_8th
from typehaus.quantities import M_PER_IN
from typehaus.resolve.geometry import opening_center
from typehaus.resolve.model import ResolvedModel

LAYER = "A-ANNO-DIMS"
ROW_IN = 0.36
_THIN_ROW_IN = 0.48     #: where a row's under-line lettering faces its neighbour's
FIRST_IN = 0.36         #: off the outermost thing drawn on that side
_WIDE_M = 96.0 * M_PER_IN  #: a door this wide is set out by its jambs
_TICK_IN = 0.05
_GAP_IN = 0.06
_AIR_IN = 0.07          #: between a figure and a line it stands beside
_TOL_M = 0.02

#: side -> (axis measured along, outward sign)
SIDES = {"S": (0, -1), "N": (0, 1), "W": (1, -1), "E": (1, 1)}


@dataclass
class Frame:
    """The dimensioned block of a part (metres) and how far out each side has got (inches)."""

    faces: tuple[float, float, float, float]          #: minx, maxx, miny, maxy
    out: dict[str, float] = field(default_factory=dict)
    rows: dict[str, int] = field(default_factory=dict)
    first: dict[str, float] = field(default_factory=dict)  #: a side's string nearest the plan
    located: set[str] = field(default_factory=set)    #: openings a string gives, by tag
    steps: list[Step] = field(default_factory=list)   #: where a wall changes size
    past: dict[str, float] = field(default_factory=dict)   #: a side's match line, inches
    inside: list = field(default_factory=list)             #: the walls inside those faces
    #: by side, each opening's center off the building's south or west corner, metres
    centers: dict[str, dict[str, float]] = field(default_factory=dict)

    def ends(self, side: str) -> tuple[float, float]:
        return self.faces[:2] if side in "SN" else self.faces[2:]

    def face(self, side: str) -> float:
        return self.faces[{"W": 0, "E": 1, "S": 2, "N": 3}[side]]


def plan_faces(c: Canvas, model: ResolvedModel, storey: str,
               ) -> tuple[list, tuple[float, float, float, float] | None]:
    """The walls round rooms on this part of the plan, and the outside faces of them all."""
    walls = [w for w in cut_walls(model, storey) if c.window is None or c.holds(_middle(w))]
    house = [w for w in walls if any(_encloses(model, storey, w))]
    return house, wall_face_bounds(house or walls)


def emit_dimensions(c: Canvas, model: ResolvedModel, storey: str, sides: str,
                    past: tuple[str, float] | None = None,
                    posts: Sequence[tuple[float, float]] = (),
                    cuts: Mapping[str, Sequence[float]] | None = None,
                    only: DimensionKind | None = None) -> Frame | None:
    """``past``: the side with a match line, and where it runs, model inches: that side's
    strings stand beyond it. ``posts``: outside posts to locate, metres. ``cuts``: where section
    lines cross each side's strings, inches: no figure stands on one. ``only``: the one kind of
    string wanted."""
    house, faces = plan_faces(c, model, storey)
    if faces is None:
        return None
    frame = Frame(faces)
    for side in SIDES:
        reach = _reach(c, frame, side)
        if past is not None and side == past[0]:
            frame.past[side] = past[1]
            reach = SIDES[side][1] * max(SIDES[side][1] * v for v in (reach, past[1]))
        frame.out[side] = reach + SIDES[side][1] * (FIRST_IN if side in sides else 0.1) * c.per
        frame.rows[side] = 0
        frame.first[side] = frame.out[side]
    frame.inside = [w for w in house if not any(_on_side(w, frame, s) for s in SIDES)]
    strings = side_strings(frame.inside, _loose_ends(model, storey, frame.inside), faces,
                           {side: frame.out[side] for side in sides})
    for side in sides:
        lo, hi = frame.ends(side)
        frame.steps += strings[side].steps
        rows: list[tuple[list[float], DimensionKind]] = [
            (_openings(model, house, frame, side), "opening"),
            (strings[side].chain, "setout"),
            *((alone, "setout") for alone in strings[side].alone),
            (_posts(frame, side, posts), "setout"),
            ([lo, hi] if side in "SW" else [], "overall")]   # the far sides would say it again
        rows = [row for row in rows if len(row[0]) > 1 and only in (None, row[1])]
        for i, (stations, kind) in enumerate(rows):
            inner = stations[1:-1]     # a short span at an end letters past the end
            thin = any(b - a < THIN_M for a, b in zip(inner, inner[1:], strict=False))
            # Lettering reads from the bottom or the right, so an under-line figure faces the
            # building on the north and west and the next string on the south and east.
            more = SIDES[side][1] * (_THIN_ROW_IN - ROW_IN) * c.per * thin
            if thin and side in "NW" and i:
                frame.out[side] += more
            crossed = [s / M_PER_IN for later, _kind in rows[i + 1:] for s in later]
            _row(c, frame, side, stations, kind, (*crossed, *(cuts or {}).get(side, ())))
            if thin and side in "SE":
                frame.out[side] += more
        if not frame.rows[side] and side in "NE":
            frame.out[side] -= SIDES[side][1] * (FIRST_IN - 0.1) * c.per
    return frame


def _loose_ends(model: ResolvedModel, storey: str, inside) -> list[tuple[int, float, float]]:
    """The south or west end of each wall no other wall meets, as :func:`side_strings` wants."""
    out, ends = [], {}
    for free in free_ends(cut_walls(model, storey), inside):
        ends.setdefault(free.wall.tag, []).append(free)
    for pair in ends.values():
        if len(pair) == 2 and not any(free.meets for free in pair):
            (ax, ay), (bx, by) = pair[0].wall.axis
            along = 1 if abs(by - ay) > abs(bx - ax) else 0
            origin, sign = (ax, ay)[along], 1.0 if (bx - ax, by - ay)[along] > 0 else -1.0
            at = min(origin + sign * free.end * M_PER_IN for free in pair)
            out.append((along, at, (ax, ay)[1 - along]))
    return out


def _posts(frame: Frame, side: str, posts) -> list[float]:
    """Along a side with posts out past it, their centres off the building's faces."""
    along, sign = SIDES[side]
    lo, hi = frame.ends(side)
    past = [p for p in posts if sign * (p[1 - along] - frame.face(side)) > 0]
    inside = sorted({round(p[along], 3) for p in past if lo < p[along] < hi})
    return snap_chain([lo, *inside, hi]) if inside else []


def _reach(c: Canvas, frame: Frame, side: str) -> float:
    """The outermost thing drawn abreast of the block on ``side``."""
    along, sign = SIDES[side]
    pick = {"W": 0, "E": 2, "S": 1, "N": 3}[side]
    lo, hi = (v / M_PER_IN for v in frame.ends(side))
    if side == "W":   # its strings run on to the match line, past what stands short of it
        lo, hi = min(lo, frame.past.get("S", lo)), max(hi, frame.past.get("N", hi))
    ends = [b[pick] for b in c.boxes() if b[along] < hi and b[along + 2] > lo]
    return sign * max(sign * v for v in ends)


def _middle(wall) -> tuple[float, float]:
    (ax, ay), (bx, by) = wall.axis
    return ((ax + bx) / 2 / M_PER_IN, (ay + by) / 2 / M_PER_IN)


def _encloses(model: ResolvedModel, storey: str, wall):
    """Rooms ``wall`` stands against: a screen or a garden wall has none."""
    from shapely.geometry import LineString, Polygon

    line = LineString(wall.axis).buffer(wall.thickness_m)
    for room in model.rooms:
        if room.storey == storey and len(room.clear_face) >= 3 and \
                line.intersection(Polygon(room.clear_face).buffer(0)).area > 1e-3:
            yield True


def _on_side(wall, frame: Frame, side: str) -> bool:
    perp = 1 - SIDES[side][0]
    reach = wall.thickness_m + _TOL_M
    return all(abs(p[perp] - frame.face(side)) <= reach for p in wall.axis)


def _looks_out(model: ResolvedModel, wall, side: str) -> bool:
    """An outside wall set back from ``side`` that faces it: a garage's front beside the house."""
    from shapely.geometry import Point, Polygon

    along, sign = SIDES[side]
    if not any(layer.function == "cladding" for layer in wall.layers):
        return False
    (ax, ay), (bx, by) = wall.axis
    if abs((bx - ax, by - ay)[1 - along]) > _TOL_M:
        return False
    rooms = [Polygon(r.clear_face).buffer(0) for r in model.rooms
             if r.storey == wall.storey and len(r.clear_face) >= 3]

    def room(way: float) -> bool:
        at = [(ax + bx) / 2, (ay + by) / 2]
        at[1 - along] += way * (wall.thickness_m + 0.1)
        return any(r.contains(Point(at)) for r in rooms)

    return room(-sign) and not room(sign)


def _openings(model: ResolvedModel, walls, frame: Frame, side: str) -> list[float]:
    """Centres of a framed wall's openings, both edges of a concrete one's or a wide door's."""
    along, (lo, hi) = SIDES[side][0], frame.ends(side)
    hosts = {w.tag: w for w in walls if _on_side(w, frame, side) or _looks_out(model, w, side)}
    stations = []
    for opening in model.openings:
        wall = hosts.get(opening.host_wall)
        at = opening_center(wall, opening) if wall is not None and cuts_through(opening) else None
        if at is None:
            continue
        frame.located.add(opening.tag)
        wide = opening.is_door and opening.width_m >= _WIDE_M
        half = opening.width_m / 2 if wide or is_masonry_host(model.plan, wall) else 0.0
        stations += [at[along] - half, at[along] + half] if half else [at[along]]
        if not half and lo < at[along] < hi:
            frame.centers.setdefault(side, {})[opening.tag] = at[along] - lo
    return snap_chain([lo, *sorted(s for s in stations if lo < s < hi), hi]) if stations else []


def _row(c: Canvas, frame: Frame, side: str, stations: list[float],
         kind: DimensionKind = "other", avoid: Sequence[float] = ()) -> bool:
    """One string; ``avoid`` is where other lines cross it, inches."""
    if len(stations) < 2:
        return False
    along, sign = SIDES[side]
    level = frame.out[side]
    frame.rows[side] += 1

    def at(s: float, off: float = 0.0) -> tuple[float, float]:
        q = level + sign * off * c.per
        return (s, q) if along == 0 else (q, s)

    marks = [s / M_PER_IN for s in stations]
    c.line([at(marks[0]), at(marks[-1])], LAYER, REFERENCE, fixed=True, anywhere=True)
    tick = _TICK_IN * c.per
    for s in marks:
        x, y = at(s)
        c.line([(x - tick, y - tick), (x + tick, y + tick)], LAYER, LIGHT * 1.4, fixed=True,
               anywhere=True)
        start = _drawn_to(c, frame, side, s) + sign * _GAP_IN * c.per
        if side in frame.past:   # nothing of this sheet's crosses its match line
            start = sign * max(sign * start, sign * frame.past[side] + 0.09 * c.per)
        if sign * (level - start) > 0:
            ends = [(s, start), (s, level + sign * 0.05 * c.per)]
            c.line(ends if along == 0 else [(b, a) for a, b in ends], LAYER, REFERENCE,
                   anywhere=True)
    taken: list = []
    for a, b in zip(marks, marks[1:], strict=False):
        thin = (b - a) * M_PER_IN < THIN_M
        text = feet_inches_8th(b - a)
        text = text.removeprefix("0'-") if thin else text
        past = -1 if a == marks[0] else 1 if b == marks[-1] else 0
        if thin and past and len(marks) > 2 and _letter_past(
                c, at, along, b if past > 0 else a, past, text, avoid):
            continue
        _letter(c, at, along, (a + b) / 2, b - a, text, thin, taken, kind, avoid)
    frame.out[side] = level + sign * ROW_IN * c.per
    return True


def _letter_past(c: Canvas, at, along: int, end: float, way: int, text: str,
                 avoid: Sequence[float]) -> bool:
    """A short end span's figure in line with the string, past its end, where that is clear."""
    w, _h = c.size(text, TAG)
    middle, turn = end + way * (w / 2.0 + 0.1 * c.per), 0.0 if along == 0 else 90.0
    if any(abs(s - middle) < w / 2.0 + _AIR_IN * c.per for s in avoid) or c.cost(
            c.extent(at(middle), text, TAG, "center", turn)) >= HARD:
        return False
    c.text(at(middle), text, TAG, rotation=turn, layer=LAYER)
    return True


def _letter(c: Canvas, at, along: int, middle: float, span: float, text: str, thin: bool,
            taken: list, kind: DimensionKind, avoid: Sequence[float] = ()) -> None:
    """``text`` over the line, or under it when its span is too short for it; moved along it
    off a line that crosses there, while it still reads as its own span's."""
    w, _h = c.size(text, TAG)
    # Read from the bottom or the right of the sheet: over a level line, left of an upright one.
    up = 1.0 if along == 0 else -1.0
    lanes = (-up, up) if thin else (up,) if span > w + 0.06 * c.per else (up, -up)
    room, near = (span - w) / 2.0, w / 2.0 + _AIR_IN * c.per
    best = None
    for rank, lane in enumerate(lanes):
        for step in range(0, 13):
            for way in (1, -1):
                shift = way * step * 0.08 * c.per
                spot = _place(c, along, at(middle)[1 - along], lane * (1.3 if thin else 1.0),
                              middle + shift)
                bounds = c.extent(spot, text, TAG, "center", 0.0 if along == 0 else 90.0)
                hits = sum(box(*bounds).intersects(t) for t in taken)
                crossed = sum(abs(s - middle - shift) < near for s in avoid)
                cost = 100.0 * hits + step * 0.1 + rank * 1.4 + 2.0 * crossed + (
                    0.0 if abs(shift) <= max(room, 0.0) + 1e-9 else 3.0 + 0.4 * step)
                if best is None or cost < best[0]:
                    best = (cost, spot)
    assert best is not None
    bounds = c.text(best[1], text, TAG, rotation=0.0 if along == 0 else 90.0, layer=LAYER)
    if best[0] >= 100.0:
        c.lose(text, bounds, kind="overlap", detail="printed across another figure",
               dimension_kind=kind)
    taken.append(box(*bounds))


def _place(c: Canvas, along: int, level: float, lane: float, s: float) -> tuple[float, float]:
    off = lane * 0.105 * c.per
    return (s, level + off) if along == 0 else (level + off, s)


def _drawn_to(c: Canvas, frame: Frame, side: str, s: float) -> float:
    """The outermost linework at station ``s`` on ``side``, dimension lines apart."""
    along, sign = SIDES[side]
    pick = {"W": 0, "E": 2, "S": 1, "N": 3}[side]
    reach = frame.face(side) / M_PER_IN
    slack = 0.03 * c.per
    for ink in c.ink:
        if ink.layer == LAYER:
            continue
        b = ink.line.bounds
        if b[along] - slack <= s <= b[along + 2] + slack:
            reach = max(reach, b[pick]) if sign > 0 else min(reach, b[pick])
    return reach


def emit_overall(c: Canvas, frame: Frame, start: float, end: float, text: str,
                 avoid: Sequence[float] = ()) -> None:
    """The west string from ``start`` on past the match line at ``end`` (inches), broken there."""
    level = frame.out["W"]
    c.line([(level, start), (level, end)], LAYER, REFERENCE, fixed=True, anywhere=True)
    k = 0.05 * c.per
    c.line([(level - k, start - k), (level + k, start + k)], LAYER, LIGHT * 1.4, fixed=True,
           anywhere=True)
    c.line([(level - 2 * k, end - k), (level - k, end + k), (level + k, end - k),
            (level + 2 * k, end + k)], LAYER, LIGHT, fixed=True, anywhere=True)
    near = c.size(text, TAG)[0] / 2.0 + _AIR_IN * c.per
    at = min(((start + end) / 2 + way * step * 0.1 * c.per for step in range(20)
              for way in (1, -1)),
             key=lambda y: (sum(abs(s - y) < near for s in avoid), abs(y - (start + end) / 2)))
    c.text((level - 0.105 * c.per, at), text, TAG, rotation=90.0, layer=LAYER)
    frame.out["W"] = level - ROW_IN * c.per
