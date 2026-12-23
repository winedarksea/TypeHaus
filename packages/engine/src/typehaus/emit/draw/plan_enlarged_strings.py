"""The strings of an enlarged plan: where each drain is, the fixtures' setout, each room's size."""

from __future__ import annotations

import math

from shapely.geometry import LineString, Point, Polygon, box

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.floor_sheet.canvas import HARD, TAG, Canvas
from typehaus.emit.draw.floor_sheet.outdoor import inside_level, size_inside, string
from typehaus.emit.draw.floor_sheet.walls import floor_z
from typehaus.emit.draw.lineweights import LIGHT, PROFILE, REFERENCE
from typehaus.emit.draw.plan_setout import Drain, setout_nodes
from typehaus.emit.draw.stair_symbol import PLAN_CUT_HEIGHT_M
from typehaus.emit.draw.typography import feet_inches_8th

DIMS = "A-ANNO-DIMS"
_NICK_IN = 12.0
_DRAIN_IN = 1.25         #: a drain mark's ring
_THROUGH = 4.0           #: what a string pays to run through another fixture
_OFFSETS = (0.0, *(s * v for v in (1.5, 3.0, 4.5, 6.0, 8.0, 12.0, 16.0, 20.0, 24.0, 28.0)
                   for s in (1, -1)))


def drain_marks(c: Canvas, found: list[Drain]) -> None:
    """The drains in the floor, each where its strings leave it; no number stands on one, nor
    on the middle of a basin."""
    for drain in found:
        if drain.in_floor and drain.at is not None:
            x, y = to_in(drain.at)
            c.line(list(Point(x, y).buffer(_DRAIN_IN, quad_segs=8).exterior.coords), "A-FIXT-PLAN",
                   PROFILE, fixed=True)
            for dx, dy in ((1.6 * _DRAIN_IN, 0.0), (0.0, 1.6 * _DRAIN_IN)):
                c.line([(x - dx, y - dy), (x + dx, y + dy)], "A-FIXT-PLAN", LIGHT, fixed=True)
        elif drain.kind.basin:
            x, y = to_in(drain.item.position)
        else:
            continue
        c.keep_clear(Point(x, y).buffer(1.6 * _DRAIN_IN), HARD)


def centerlines(found: list[Drain]) -> list[Polygon]:
    """Each basin's own, front to back."""
    out = []
    for drain in found:
        if drain.kind.basin:
            (x, y), turn = to_in(drain.item.position), math.radians(
                drain.item.rotation_degrees or 0.0)
            dx, dy = -100.0 * math.sin(turn), 100.0 * math.cos(turn)
            body = Polygon([to_in(p) for p in drain.item.footprint]).buffer(0)
            out.append(LineString([(x - dx, y - dy), (x + dx, y + dy)]).intersection(
                body).buffer(0.5))
    return out


def bodies(model, storey: str, rooms) -> dict[str, Polygon]:
    """What stands on the floor below the plan's cut, by tag."""
    cut = floor_z(model, storey) + PLAN_CUT_HEIGHT_M
    return {o.tag: Polygon([to_in(p) for p in o.footprint]).buffer(0)
            for o in model.canvas_objects if o.room in rooms and len(o.footprint) >= 3
            and o.domain in ("furniture", "plumbing", "appliance")
            and (o.body_z0_m is None or o.body_z0_m < cut)}


def setouts(c: Canvas, model, rooms, bodies: dict[str, Polygon]) -> list[Polygon]:
    """The fixtures' strings; returns the paper each line takes."""
    taken = []
    for node in setout_nodes(model, rooms):
        (ax, ay), (bx, by) = node.p0, node.p1
        across = abs(bx - ax) >= abs(by - ay)
        turn = 0.0 if across else 90.0
        w, h = c.size(node.text, TAG)
        w, h = (w, h) if across else (h, w)
        own_tag = node.ends[0].name.rpartition("-")[0].rpartition("-")[0]
        others = [shape for tag, shape in bodies.items() if tag != own_tag]
        # Its ends stand on a drain or a wall, which are nothing it runs through.
        trim = min(1.7 * _DRAIN_IN, math.dist((ax, ay), (bx, by)) / 4.0)
        best = None
        for off in _OFFSETS:
            run = (min(ax, bx) + trim, ay + off - 0.2, max(ax, bx) - trim, ay + off + 0.2) \
                if across else (ax + off - 0.2, min(ay, by) + trim, ax + off + 0.2,
                                max(ay, by) - trim)
            if off and not (c.holds((run[0], run[1])) and c.holds((run[2], run[3]))):
                continue
            line = 0.12 * abs(off) + 0.5 * c.cost(run) \
                + (_THROUGH if any(box(*run).intersects(o) for o in others) else 0.0)
            if best is not None and line >= best[0]:
                continue
            for side in (1.0, -1.0):
                for step in range(-6, 7):
                    slide, lift = step * 0.09 * c.per, side * 0.105 * c.per
                    at = ((ax + bx) / 2 + slide, ay + off + lift) if across \
                        else (ax + off - lift, (ay + by) / 2 + slide)
                    cost = line + 0.35 * abs(step) + (0.0 if side > 0 else 0.3) + c.cost(
                        (at[0] - w / 2, at[1] - h / 2, at[0] + w / 2, at[1] + h / 2))
                    if best is None or cost < best[0]:
                        best = (cost, at, off)
        assert best is not None and node.text is not None
        if best[0] >= HARD:
            c.lose(node.text, (min(ax, bx), min(ay, by), max(ax, bx), max(ay, by)),
                   kind="overlap", detail="no clear paper beside it", dimension_kind="setout")
        moved = best[2]
        if moved:  # witness lines back to the points it measures
            for x, y in ((ax, ay), (bx, by)):
                c.line([(x, y), (x, y + moved) if across else (x + moved, y)], DIMS, REFERENCE)
            (ax, ay), (bx, by) = ((ax, ay + moved), (bx, by + moved)) if across else (
                (ax + moved, ay), (bx + moved, by))
        c.line([(ax, ay), (bx, by)], DIMS, LIGHT, fixed=True, soft=25.0)
        k = 0.045 * c.per
        for x, y in ((ax, ay), (bx, by)):
            c.line([(x - k, y - k), (x + k, y + k)], DIMS, LIGHT * 1.4, fixed=True)
        c.text(best[1], node.text, TAG, rotation=turn, layer=DIMS)
        taken.append(LineString([(ax, ay), (bx, by)]).buffer(0.5))
    return taken


def room_size(c: Canvas, face: Polygon, taken, region) -> None:
    # Whole walls only: where unlike walls meet, the face has a nick in its corner.
    ring = list(face.exterior.coords)
    edges = [(a, b) for a, b in zip(ring, ring[1:], strict=False) if math.dist(a, b) > _NICK_IN]
    xs = [a[0] for a, b in edges if abs(a[0] - b[0]) < 0.1]
    ys = [a[1] for a, b in edges if abs(a[1] - b[1]) < 0.1]
    if len(xs) < 2 or len(ys) < 2:
        return
    x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
    if face.area < 0.85 * (x1 - x0) * (y1 - y0):
        return
    for across, span, side in ((True, (x0, x1), (y0, y1)), (False, (y0, y1), (x0, x1))):
        inside = inside_level(c, across, span, side, clear_of=taken)
        if inside is not None and inside[0] < 4.0:
            string(c, across, inside[1], span, anywhere=True)
        elif not _outside(c, across, span, side, region):
            size_inside(c, across, span, side, "setout")


def _outside(c: Canvas, across: bool, span, side, region) -> bool:
    """The room's size past the wall, its ends carried out to it; whether it fitted."""
    middle, text = sum(span) / 2.0, feet_inches_8th(span[1] - span[0])
    w, h = c.size(text, TAG)
    x0, y0, x1, y1 = region.bounds
    best = None
    for edge, sign in ((side[0], -1.0), (side[1], 1.0)):
        beyond = region.intersection(box(span[0] + 1, y0, span[1] - 1, edge) if across and sign < 0
                                     else box(span[0] + 1, edge, span[1] - 1, y1) if across
                                     else box(x0, span[0] + 1, edge, span[1] - 1) if sign < 0
                                     else box(edge, span[0] + 1, x1, span[1] - 1))
        if beyond.is_empty:
            continue
        wall = beyond.bounds[1 if across else 0] if sign < 0 else beyond.bounds[3 if across else 2]
        for step in range(8):
            level = wall + sign * (0.3 + 0.2 * step) * c.per
            up = (0.105 if across else -0.105) * c.per
            boxes = ((span[0], level - 0.2, span[1], level + 0.2),
                     (middle - w / 2, level + up - h / 2, middle + w / 2, level + up + h / 2))
            if not across:
                boxes = tuple((b[1], b[0], b[3], b[2]) for b in boxes)
            cost = sum(c.cost(b) for b in boxes) + 0.4 * step + abs(wall - edge) / c.per
            if best is None or cost < best[0]:
                best = (cost, level, edge, sign)
    if best is None or best[0] >= HARD:
        return False
    _cost, level, edge, sign = best
    for s in span:
        ends = [(s, edge), (s, level + sign * 0.06 * c.per)]
        c.line([p if across else (p[1], p[0]) for p in ends], DIMS, REFERENCE, anywhere=True)
    string(c, across, level, span, anywhere=True)
    return True
