"""Dimension strings round the plan: openings, then inside walls, then the overall.

Every string stands past what is drawn on its side (a porch, a pad, the marks), 3/8" of paper
apart. An inside wall is one station, its studs' south or west face: its thickness is its wall
type's to say, not a sliver in every string.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field

from shapely.geometry import box

from typehaus.emit.draw._shared import is_masonry_host, wall_face_bounds
from typehaus.emit.draw.dimension_rows import snap_chain
from typehaus.emit.draw.floor_sheet.canvas import TAG, Canvas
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
_THIN_M = 12.0 * M_PER_IN
_MIN_CLEAR_M = 8.0 * M_PER_IN     #: a lining this near the outside wall is not a room's
_ONE_LINE_M = 2.1 * M_PER_IN      #: 2x4 and 2x6 runs of one wall, not two walls
_TICK_IN = 0.05
_GAP_IN = 0.06
_TOL_M = 0.02
_EIGHTH_M = M_PER_IN / 8.0
_SHORT_WALL_M = 24.0 * M_PER_IN

#: side -> (axis measured along, outward sign)
SIDES = {"S": (0, -1), "N": (0, 1), "W": (1, -1), "E": (1, 1)}


@dataclass
class Frame:
    """The dimensioned block of a part (metres) and how far out each side has got (inches)."""

    faces: tuple[float, float, float, float]          #: minx, maxx, miny, maxy
    out: dict[str, float] = field(default_factory=dict)
    rows: dict[str, int] = field(default_factory=dict)
    located: set[str] = field(default_factory=set)    #: openings a string gives, by tag
    stepped: bool = False       #: a string runs to the longer run of a wall that changes size

    def ends(self, side: str) -> tuple[float, float]:
        return self.faces[:2] if side in "SN" else self.faces[2:]

    def face(self, side: str) -> float:
        return self.faces[{"W": 0, "E": 1, "S": 2, "N": 3}[side]]


def emit_dimensions(c: Canvas, model: ResolvedModel, storey: str, sides: str,
                    past: tuple[str, float] | None = None,
                    posts: Sequence[tuple[float, float]] = ()) -> Frame | None:
    """``past``: the side with a match line, and where it runs, model inches: that side's
    strings stand beyond it. ``posts``: outside posts to locate, metres."""
    walls = [w for w in cut_walls(model, storey) if c.window is None or c.holds(_middle(w))]
    house = [w for w in walls if any(_encloses(model, storey, w))]
    faces = wall_face_bounds(house or walls)
    if faces is None:
        return None
    frame = Frame(faces)
    for side in SIDES:
        reach = _reach(c, frame, side)
        if past is not None and side == past[0]:
            reach = SIDES[side][1] * max(SIDES[side][1] * v for v in (reach, past[1]))
        frame.out[side] = reach + SIDES[side][1] * (FIRST_IN if side in sides else 0.1) * c.per
        frame.rows[side] = 0
    partitions = _partitions(house, frame)
    for side in sides:
        lo, hi = frame.ends(side)
        inside, stepped = _faces(partitions[side], lo, hi)
        frame.stepped |= stepped
        thin = any(b - a < _THIN_M for a, b in zip(inside, inside[1:], strict=False))
        more = SIDES[side][1] * (_THIN_ROW_IN - ROW_IN) * c.per * thin
        # Lettering reads from the bottom or the right, so an under-line figure faces the
        # building on the north and west and the next string on the south and east.
        if _row(c, frame, side, _openings(model, house, frame, side), "opening") \
                and side in "NW":
            frame.out[side] += more
        if _row(c, frame, side, inside, "setout") and side in "SE":
            frame.out[side] += more
        if not frame.rows[side] and side in "NE":
            frame.out[side] -= SIDES[side][1] * (FIRST_IN - 0.1) * c.per
        stations = _posts(frame, side, posts)
        if stations:
            _row(c, frame, side, stations, "setout")
        if side in "SW":  # the far sides would only say it again
            _row(c, frame, side, [lo, hi], "overall")
    return frame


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
        half = opening.width_m / 2 if wide or is_masonry_host(wall) else 0.0
        stations += [at[along] - half, at[along] + half] if half else [at[along]]
    return snap_chain([lo, *sorted(s for s in stations if lo < s < hi), hi]) if stations else []


def _partitions(walls, frame: Frame) -> dict[str, list[tuple[float, float]]]:
    """Each inside wall's ``(south or west stud face, length)``, on the side it is nearer."""
    out: dict[str, list] = {side: [] for side in SIDES}
    for wall in walls:
        (ax, ay), (bx, by) = wall.axis
        length = abs(bx - ax) + abs(by - ay)
        if length < _SHORT_WALL_M or any(_on_side(wall, frame, s) for s in SIDES):
            continue
        axis = 0 if abs(by - ay) > abs(bx - ax) else 1
        near = "SN" if axis == 0 else "WE"
        middle = ((ay + by) if axis == 0 else (ax + bx)) / 2
        lo, hi = frame.faces[2:] if axis == 0 else frame.faces[:2]
        face = min((p[axis] for layer in wall.layers if layer.function == "structure"
                    for p in layer.polygon), default=None)
        if face is not None:
            out[near[middle > (lo + hi) / 2]].append((face, length))
    return out


def _faces(faces: list[tuple[float, float]], lo: float, hi: float) -> tuple[list[float], bool]:
    """The chain through them, and whether one is only the longer run of a wall of two sizes."""
    lines: list[list[tuple[float, float]]] = []
    for face, length in sorted(faces):
        if face - lo < _MIN_CLEAR_M or hi - face < _MIN_CLEAR_M:
            continue
        if lines and face - lines[-1][0][0] <= _ONE_LINE_M:
            lines[-1].append((face, length))
        else:
            lines.append([(face, length)])
    kept, stepped = [], False
    for line in lines:
        runs: dict[float, float] = {}
        for face, length in line:
            runs[round(face, 3)] = runs.get(round(face, 3), 0.0) + length
        kept.append(max(runs, key=lambda face: (runs[face], -face)))
        stepped |= max(runs) - min(runs) > _EIGHTH_M
    return (snap_chain([lo, *kept, hi]) if kept else []), stepped


def _row(c: Canvas, frame: Frame, side: str, stations: list[float],
         kind: DimensionKind = "other") -> bool:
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
        if sign * (level - start) > 0:
            ends = [(s, start), (s, level + sign * 0.05 * c.per)]
            c.line(ends if along == 0 else [(b, a) for a, b in ends], LAYER, REFERENCE,
                   anywhere=True)
    taken: list = []
    for a, b in zip(marks, marks[1:], strict=False):
        thin = (b - a) * M_PER_IN < _THIN_M
        text = feet_inches_8th(b - a)
        text = text.removeprefix("0'-") if thin else text
        _letter(c, at, along, (a + b) / 2, b - a, text, thin, taken, kind)
    frame.out[side] = level + sign * ROW_IN * c.per
    return True


def _letter(c: Canvas, at, along: int, middle: float, span: float, text: str, thin: bool,
            taken: list, kind: DimensionKind) -> None:
    """``text`` over the line, or under it when its span is too short for it."""
    w, _h = c.size(text, TAG)
    # Read from the bottom or the right of the sheet: over a level line, left of an upright one.
    up = 1.0 if along == 0 else -1.0
    lanes = (-up, up) if thin else (up,) if span > w + 0.06 * c.per else (up, -up)
    best = None
    for rank, lane in enumerate(lanes):
        for step in range(0, 13):
            for way in (1, -1):
                shift = way * step * 0.08 * c.per
                spot = _place(c, along, at(middle)[1 - along], lane * (1.3 if thin else 1.0),
                              middle + shift)
                bounds = c.extent(spot, text, TAG, "center", 0.0 if along == 0 else 90.0)
                hits = sum(box(*bounds).intersects(t) for t in taken)
                cost = 100.0 * hits + step * 0.5 + rank * 1.4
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


def emit_overall(c: Canvas, frame: Frame, start: float, end: float, text: str) -> None:
    """The west string from ``start`` on past the match line at ``end`` (inches), broken there."""
    level = frame.out["W"]
    c.line([(level, start), (level, end)], LAYER, REFERENCE, fixed=True, anywhere=True)
    k = 0.05 * c.per
    c.line([(level - k, start - k), (level + k, start + k)], LAYER, LIGHT * 1.4, fixed=True,
           anywhere=True)
    c.line([(level - 2 * k, end - k), (level - k, end + k), (level + k, end - k),
            (level + 2 * k, end + k)], LAYER, LIGHT, fixed=True, anywhere=True)
    c.text((level - 0.105 * c.per, (start + end) / 2), text, TAG, rotation=90.0, layer=LAYER)
    frame.out["W"] = level - ROW_IN * c.per
