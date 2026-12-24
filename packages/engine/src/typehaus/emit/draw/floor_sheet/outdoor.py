"""Sizes of what stands outside the walls: decks, courts, steps, posts, the gap to a garage."""

from __future__ import annotations

from collections.abc import Sequence

from shapely.geometry import LineString, Point, Polygon, box

from typehaus.emit.draw._shared import to_in, wall_face_bounds
from typehaus.emit.draw.elevation_annotate import feet_inches_signed
from typehaus.emit.draw.floor_sheet.canvas import HARD, NOTE, TAG, Canvas
from typehaus.emit.draw.floor_sheet.walls import cut_walls, floor_z
from typehaus.emit.draw.lineweights import LIGHT, REFERENCE
from typehaus.emit.draw.print_report import DimensionKind
from typehaus.emit.draw.stair_symbol import PLAN_CUT_HEIGHT_M
from typehaus.emit.draw.typography import feet_inches_8th
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.overlay import union_all

LAYER = "A-ANNO-DIMS"
_LEAST_SF = 10.0
_AGAINST_IN = 18.0      #: a deck this near the building is measured from its sheathing
_FIGURE_IN = 0.105


def string(c: Canvas, across: bool, level: float, stations: Sequence[float],
           anywhere: bool = False, figures: bool = True) -> None:
    """A dimension string where it stands, model inches; ``across`` runs along x."""
    def at(s: float, q: float = level) -> tuple[float, float]:
        return (s, q) if across else (q, s)

    c.line([at(stations[0]), at(stations[-1])], LAYER, REFERENCE, fixed=True, soft=8.0,
           anywhere=anywhere)
    k = 0.05 * c.per
    for s in stations:
        x, y = at(s)
        c.line([(x - k, y - k), (x + k, y + k)], LAYER, LIGHT * 1.4, fixed=True,
               anywhere=anywhere)
    for a, b in zip(stations, stations[1:], strict=False) if figures else ():
        text = feet_inches_8th(b - a)
        text = text.removeprefix("0'-") if b - a < 12.0 else text
        up = (1.0 if across else -1.0) * _FIGURE_IN * c.per
        c.text(at((a + b) / 2, level + up), text, TAG, rotation=0.0 if across else 90.0,
               layer=LAYER)


def emit_outdoor_sizes(c: Canvas, model: ResolvedModel, storey: str,
                       decks: dict[str, Polygon]) -> None:
    """Width and depth of each outdoor floor and flight, inside it, clear of its furniture."""
    walls = cut_walls(model, storey)
    near = [w for w in walls if any(layer.function == "cladding" for layer in w.layers)]
    faces = wall_face_bounds(near) if near else None
    shapes: list[tuple[Polygon, bool]] = []
    for shape in sorted(decks.values(), key=lambda s: -s.area):
        if shape.area >= _LEAST_SF * 144.0 and c.holds(shape.centroid.coords[0]) \
                and not any(o.distance(shape) < 2.0 for o, _flight in shapes):
            shapes.append((shape, False))
    rooms = [Polygon([to_in(p) for p in r.clear_face]).buffer(0) for r in model.rooms
             if r.storey == storey and len(r.clear_face) >= 3]
    for stair in model.stairs:
        if storey not in (stair.storey, stair.to_storey) or len(stair.outline) < 3:
            continue
        shape = Polygon([to_in(p) for p in stair.outline]).buffer(0)
        if c.holds(shape.centroid.coords[0]) and not any(r.intersects(shape) for r in rooms):
            shapes.append((shape, True))
    flights = union_all([shape for shape, flight in shapes if flight])
    seen: list[tuple[bool, float]] = []
    for shape, flight in shapes:
        body = shape if flight or flights is None else shape.difference(flights.buffer(1.0))
        if body.is_empty:
            continue
        x0, y0, x1, y1 = body.bounds if flight else _to_sheathing(body.bounds, faces)
        for across in (True, False):
            span, side = ((x0, x1), (y0, y1)) if across else ((y0, y1), (x0, x1))
            # Steps as wide as the landing they meet say so once.
            if flight and any(way is across and abs(span[1] - span[0] - other) < 6.0
                              for way, other in seen):
                continue
            seen.append((across, span[1] - span[0]))
            if c.window is not None and not (c.window[1 - across] < span[0]
                                             and span[1] < c.window[3 - across]):
                continue   # it runs under the match line: the string across the gap has it
            size_inside(c, across, span, side)


def _to_sheathing(bounds, faces):
    """A deck against the house is as deep as from the house's sheathing."""
    x0, y0, x1, y1 = bounds
    if faces is None:
        return bounds
    west, east, south, north = (v / M_PER_IN for v in faces)
    if x0 < east and x1 > west:
        if 0.0 <= south - y1 <= _AGAINST_IN:
            y1 = south
        elif 0.0 <= y0 - north <= _AGAINST_IN:
            y0 = north
    if y0 < north and y1 > south:
        if 0.0 <= west - x1 <= _AGAINST_IN:
            x1 = west
        elif 0.0 <= x0 - east <= _AGAINST_IN:
            x0 = east
    return x0, y0, x1, y1


def size_inside(c: Canvas, across: bool, span: tuple[float, float],
                side: tuple[float, float], kind: DimensionKind = "other") -> None:
    """The size where it stands, or its figure led to it from clear paper."""
    if c.window is not None:
        near, far = c.window[across], c.window[across + 2]
        side = max(side[0], near), min(side[1], far)
    if side[1] <= side[0]:
        return   # the other sheet draws it
    best = inside_level(c, across, span, side)
    if best is not None and best[0] < HARD:
        string(c, across, best[1], span, anywhere=True)
    else:
        _led_size(c, across, span, side, kind)


def inside_level(c: Canvas, across: bool, span: tuple[float, float], side: tuple[float, float],
                 clear_of=None) -> tuple[float, float] | None:
    """``(cost, level)`` of the clearest string inside, none of it over ``clear_of``; ``None``
    where none could be read."""
    lo, hi = span
    middle, text = (lo + hi) / 2, feet_inches_8th(hi - lo)
    w, h = c.size(text, TAG)
    inset = 0.32 * c.per
    if side[1] - side[0] < 2.2 * inset or hi - lo < 0.3 * c.per:
        return None
    best = None
    steps = 24
    for i in range(steps + 1):
        level = side[0] + inset + (side[1] - side[0] - 2 * inset) * i / steps
        up = (1.0 if across else -1.0) * _FIGURE_IN * c.per
        tall, wide = h / 2, w / 2
        run = (lo + 1, level - 0.5, hi - 1, level + 0.5)
        word = (middle - wide, level + up - tall, middle + wide, level + up + tall)
        if not across:
            run = (run[1], run[0], run[3], run[2])
            word = (word[1], word[0], word[3], word[2])
        if clear_of is not None and (box(*run).intersects(clear_of)
                                     or box(*word).intersects(clear_of)):
            continue
        # Near an edge a string reads as the edge's.
        cost = c.cost(run) * 0.6 + c.cost(word) + 1.5 * min(i, steps - i) / steps
        if best is None or cost < best[0] - 1e-9:
            best = (cost, level)
    return best


def _led_size(c: Canvas, across: bool, span: tuple[float, float], side: tuple[float, float],
              kind: DimensionKind) -> None:
    """No room for the figure on its line: the line alone, and the figure at a leader's end."""
    lo, hi = span
    text, inset = feet_inches_8th(hi - lo), min(0.1 * c.per, (side[1] - side[0]) / 4.0)
    best = None
    for i in range(25):
        level = side[0] + inset + (side[1] - side[0] - 2 * inset) * i / 24
        run = (lo + 1, level - 0.2, hi - 1, level + 0.2)
        cost = c.cost(run if across else (run[1], run[0], run[3], run[2]))
        if best is None or cost < best[0]:
            best = (cost, level)
    assert best is not None
    level, middle = best[1], (lo + hi) / 2
    if leader(c, (middle, level) if across else (level, middle), [(text, TAG)], kind):
        string(c, across, level, span, anywhere=True, figures=False)


def floor_level(model: ResolvedModel, tag: str) -> str:
    """A court's floor below grade, as an elevation."""
    top = max((s.z1_m for s in model.solids if s.tag == tag), default=None)
    return "" if top is None else f"FLOOR EL. {feet_inches_signed(top)}"


def outside_posts(model: ResolvedModel, storey: str, faces) -> list[tuple[float, float]]:
    """Centres of the posts the plan cuts that stand clear of the building, metres."""
    at = floor_z(model, storey) + PLAN_CUT_HEIGHT_M
    west, east, south, north = faces
    house = box(west, south, east, north).buffer(6.0 * M_PER_IN)
    out = []
    for solid in model.solids:
        if solid.category == "column" and solid.storey == storey and len(solid.outline) >= 3 \
                and solid.z0_m < at < solid.z1_m:
            p = Polygon(solid.outline).centroid
            if not house.contains(p):
                out.append((p.x, p.y))
    return out


def risers(model: ResolvedModel, system: str, at_z: float) -> list[tuple[float, float]]:
    """Where ``system``'s pipes pass up through height ``at_z``, metres."""
    out = []
    for run in model.pipe_runs:
        if run.system != system or run.z_m is None:
            continue
        for a, b, za, zb in zip(run.path, run.path[1:], run.z_m, run.z_m[1:], strict=False):
            if min(za, zb) < at_z < max(za, zb) and Point(a).distance(Point(b)) < 0.05:
                out.append(a)
    stacks = tuple(f"{run.tag}-{system}-" for run in model.plan.elements_of_kind("VentRun"))
    for solid in model.solids:
        if solid.category == "vent" and stacks and (solid.tag or "").startswith(stacks) \
                and solid.z0_m < at_z < solid.z1_m and len(solid.outline) >= 3:
            shape = Polygon(solid.outline)
            x0, y0, x1, y1 = shape.bounds
            if max(x1 - x0, y1 - y0) < 12.0 * M_PER_IN:  # upright, not a leg across
                out.append((shape.centroid.x, shape.centroid.y))
    return out


def emit_radon(c: Canvas, model: ResolvedModel, storey: str) -> list[tuple[float, float]]:
    """Each radon pipe where it passes up through this floor; :func:`name_radon` names them."""
    found = [to_in(at) for at in risers(model, "radon", floor_z(model, storey) + PLAN_CUT_HEIGHT_M)
             if c.holds(to_in(at))]
    for at in found:
        ring = Point(at).buffer(max(2.25, 0.05 * c.per), quad_segs=6)
        c.fill(ring, "#ffffff")
        c.line(list(ring.exterior.coords), "A-FLOR-PLAN", LIGHT * 1.4, fixed=True)
        c.keep_clear(ring, HARD)
    return found


def name_radon(c: Canvas, found: list[tuple[float, float]]) -> None:
    for at in found:
        leader(c, at, [("RADON VENT", NOTE)])


def _leader_spots(c: Canvas, at: tuple[float, float], size: tuple[float, float],
                  room: Polygon | None, cross: float) -> list[tuple]:
    """``(centre, cost)`` of each place round ``at`` for words of ``size``."""
    (w, h), p = size, c.per
    return [(spot, 1.2 * (i * i + j * j) ** 0.5 * 0.12 + cross * c.crosses(at, spot)
             + 0.8 * c.through(at, spot) + (2.0 if room is not None and not room.contains(
                 box(spot[0] - w / 2, spot[1] - h / 2, spot[0] + w / 2, spot[1] + h / 2))
                 else 0.0))
            for i in range(-14, 15) for j in range(-14, 15)
            for spot in ((at[0] + i * 0.12 * p, at[1] + j * 0.12 * p),)
            if abs(i) * 0.12 * p > w / 2 + 0.06 * p or abs(j) * 0.12 * p > h / 2 + 0.06 * p]


def leader(c: Canvas, at: tuple[float, float], lines,
           kind: DimensionKind | None = None, room: Polygon | None = None,
           cross: float = 1.5, also: Sequence[tuple[float, float]] = (),
           must: bool = True) -> bool:
    """``lines`` in the clear paper nearest ``at``, a line back to it; else they are lost.
    Words about a thing in ``room`` stay in it where they can; ``cross`` is what running the
    line through a mark costs, in paper inches; ``also`` are other ends for it, best first.
    Not ``must``: the caller has another way to say it."""
    from typehaus.emit.draw.floor_sheet.labels import _stack, _stack_size

    w, h = _stack_size(c, lines)
    tips = {tip: c.best((w, h), [s for s in _leader_spots(c, tip, (w, h), room, cross)
                                 if c.holds(s[0])]) for tip in (at, *also)}
    ranked = [(found[1] + 0.3 * n, tip, found) for n, (tip, found) in enumerate(tips.items())
              if found is not None]
    _cost, at, found = min(ranked, key=lambda it: it[0], default=(0.0, at, None))
    if found is None or found[1] >= HARD:
        if must:
            c.lose(" ".join(text for text, _style in lines), (*at, *at), dimension_kind=kind)
        return False
    x, y = found[0]
    body = box(x - w / 2, y - h / 2, x + w / 2, y + h / 2)
    _stack(c, (x, y), lines)
    lead = LineString([at, (x, y)]).difference(body)
    if not lead.is_empty:
        c.line(list(lead.coords), "A-ANNO-TEXT", REFERENCE, fixed=True, soft=20.0)
    return True
