"""The A-1xx sheet: the largest scale the storey prints at, broken once where that buys one.

At each rung the whole plan is tried first, then its two halves side by side. The key and the
opening tables take the paper that leaves; the tables stay off when they do not fit whole,
since the schedules carry them.
"""

from __future__ import annotations

import logging
from typing import Any

from typehaus.emit.draw._shared import wall_face_bounds
from typehaus.emit.draw.datum import model_at_level
from typehaus.emit.draw.floor_sheet.canvas import Canvas
from typehaus.emit.draw.floor_sheet.labels import escape_openings
from typehaus.emit.draw.floor_sheet.part import Part, draw_part, match_height
from typehaus.emit.draw.floor_sheet.tables import draw_key, note_block, opening_blocks
from typehaus.emit.draw.floor_sheet.walls import cut_walls
from typehaus.emit.draw.paper import ARCH_SCALES
from typehaus.emit.draw.scene import Frame, Scene, Text
from typehaus.emit.draw.sheet_frame import current_paper, view_scale
from typehaus.emit.draw.sheet_geometry import PAD_IN, Rect, content_box, keep_out, viewport_box
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel

_LOG = logging.getLogger(__name__)

_LARGEST = 0.375
_GAP_IN = 0.35
_CAPTION_IN = 0.62        #: at the sheet's lower left, for the view's title and scale bar
_ARROW_IN = 0.80
_LEAST_PAST_IN = 1.4      #: a side of the plan never takes less for its strings
_MIN_TABLES_IN = 4.0


def floor_sheet(model: ResolvedModel, storey: str) -> Scene | None:
    """``None`` when the storey has no walls to plan, or no rung holds it."""
    level = model_at_level(model, storey)
    held = view_scale()
    if held is not None:
        part = draw_part(model, storey, held[0])
        return None if part is None else _framed(storey, held, current_paper(), _alone(part))
    paper = current_paper()
    _vx, _vy, vw, vh = viewport_box(paper)
    vh -= _CAPTION_IN
    for scale, label in ARCH_SCALES:
        if scale > _LARGEST:
            continue
        for halves in (("",), ("S", "N")):
            if not _may_fit(level, storey, scale, halves, vw, vh):
                continue
            parts = [draw_part(model, storey, scale, half=h) for h in halves]
            if any(p is None for p in parts):
                continue
            sizes = [p.size() for p in parts]
            if (sum(w for w, _h in sizes) + _GAP_IN * (len(parts) - 1) <= vw
                    and max(h for _w, h in sizes) <= vh):
                return _arranged(level, storey, (scale, label), paper, parts)
    return None


def _may_fit(model, storey: str, scale: float, halves, vw: float, vh: float) -> bool:
    """Whether the walls alone, with the least their strings take, could fit: a cheap no."""
    faces = wall_face_bounds(cut_walls(model, storey))
    if faces is None:
        return False
    x0, x1, y0, y1 = (v / M_PER_IN * scale / 12.0 for v in faces)
    width, height = x1 - x0 + 2 * _LEAST_PAST_IN, y1 - y0 + 2 * _LEAST_PAST_IN
    if len(halves) == 1:
        return width <= vw and height <= vh
    strip = match_height(model, storey)
    if strip is None:
        return False
    at = strip[0] * scale / 12.0
    return max(at - y0, y1 - at) + _LEAST_PAST_IN <= vh


def _alone(part: Part) -> list[tuple[Part, float, float]]:
    return [(part, 0.0, 0.0)]


def _framed(storey: str, held, paper, placed) -> Scene:
    """A view placed among others: no more paper than it needs, no key."""
    part = placed[0][0]
    w, h = part.size()
    frame = Frame(paper=paper, viewport=(0.0, 0.0, w, h), scale=held[0], scale_label=held[1],
                  center=((part.box[0] + part.box[2]) / 2, (part.box[1] + part.box[3]) / 2))
    return Scene(name=f"floor-{storey}", nodes=tuple(part.canvas.finished()), frame=frame)


def _arranged(model: ResolvedModel, storey: str, rung, paper, parts: list[Part]) -> Scene:
    """Parts top-aligned from the left; key and tables in the paper beside or under them."""
    vx, vy, vw, vh = viewport_box(paper)
    top, right = vy + vh, vx + vw
    per = 12.0 / rung[0]
    arrow = (right - _ARROW_IN, top - _ARROW_IN, right, top + PAD_IN)
    stamp = keep_out(paper)
    w, h = parts[0].size()
    spare = vw - sum(p.size()[0] for p in parts) - _GAP_IN * (len(parts) - 1)
    boxes: list[Rect] = []
    if len(parts) == 1 and spare < _MIN_TABLES_IN:
        left = vx + spare / 2.0
        boxes.append((left, top - h, left + w, top))
    else:
        left = vx + (min(spare, 0.8) / 2.0 if len(parts) > 1 else 0.0)
        for part in parts:
            w, h = part.size()
            drop = _ARROW_IN if left + w > arrow[0] else 0.0
            boxes.append((left, top - drop - h, left + w, top - drop))
            left += w + _GAP_IN
    origin = boxes[0]

    def model_at(x: float, y: float) -> tuple[float, float]:
        first = parts[0].box
        return first[0] + (x - origin[0]) * per, first[1] + (y - origin[1]) * per

    nodes: list[Any] = []
    for part, place in zip(parts, boxes, strict=True):
        ax, ay = model_at(place[0], place[1])
        nodes += _moved(part.canvas.finished(), ax - part.box[0], ay - part.box[1])
    last = boxes[-1]
    under = len(parts) > 1
    rect = ((last[0], content_box(paper)[1] + 0.1, right, last[1] - _GAP_IN) if under
            else (last[2] + _GAP_IN, content_box(paper)[1] + 0.1, right, top))
    pieces: tuple = ()
    if rect[2] - rect[0] >= _MIN_TABLES_IN - 0.5 and rect[3] - rect[1] >= 2.5:
        key, size = _key(parts, rung[0], model_at(rect[0], rect[3]))
        nodes += key.finished()
        pieces = _tables(model, parts, paper, rect, size, (arrow, stamp))
    cx, cy = model_at(vx + vw / 2.0, vy + vh / 2.0)
    frame = Frame(paper=paper, viewport=(vx, vy, vw, vh), center=(cx, cy), scale=rung[0],
                  scale_label=rung[1])
    return Scene(name=f"floor-{storey}", nodes=tuple(nodes), frame=frame,
                 paper_schedules=pieces)


def _key(parts: list[Part], scale: float, at) -> tuple[Canvas, tuple[float, float]]:
    c = Canvas(scale)
    shown = [o for p in parts for o in p.openings]
    size = draw_key(c, at, set().union(*(p.alarms for p in parts)),
                    {"D" if o.is_door else "W" for o in shown},
                    set().union(*(p.walls for p in parts)), any(p.chases for p in parts))
    return c, size


def _tables(model, parts: list[Part], paper, rect: Rect, key, avoid) -> tuple:
    """The first of (all tables, notes alone) that prints whole in ``rect`` round the key."""
    from typehaus.emit.draw.schedules.paged_tables import Area, paginate

    shown = [o for p in parts for o in p.openings]
    notes = note_block(model, set().union(*(p.alarms for p in parts)),
                       set().union(*(p.walls for p in parts)))
    openings = opening_blocks(model, shown, escape_openings(model))
    keyed = (rect[0] - 0.1, rect[3] - key[1] - 0.15, rect[0] + key[0] + 0.3, rect[3] + 0.5)
    clear = tuple(r for r in (*avoid, keyed) if r is not None)

    def laid(blocks, x0: float, top: float) -> list | None:
        area = Area(x0, rect[1], rect[2], top, avoid=clear)
        if rect[2] - x0 < 2.5 or top - rect[1] < 1.0:
            return None
        pages = paginate(blocks, paper, first=area)
        return pages[0] if len(pages) == 1 and pages[0] else None

    for blocks in (openings, openings[:1]):  # beside the key, the notes under both
        beside = laid(blocks, keyed[2], rect[3]) if blocks else None
        under = laid([notes], rect[0], min(keyed[1], *(p.bottom - 0.3 for p in beside))) \
            if beside else None
        if beside and under:
            return (*beside, *under)
    for blocks in ([notes, *openings], [notes, *openings[:1]], [notes]):
        for x0, top in ((rect[0], rect[3]), (rect[0], keyed[1]), (keyed[2], rect[3])):
            found = laid(blocks, x0, top)
            if found:
                _LOG.warning("floor sheet: %d of %d opening tables left off", len(openings)
                             - len(blocks) + 1, len(openings))
                return tuple(found)
    _LOG.warning("floor sheet: no room for its tables or notes")
    return ()


def _moved(nodes, dx: float, dy: float) -> list:
    if abs(dx) < 1e-9 and abs(dy) < 1e-9:
        return list(nodes)
    out = []
    for node in nodes:
        if isinstance(node, Text):
            out.append(node.model_copy(update={"anchor": (node.anchor[0] + dx,
                                                          node.anchor[1] + dy)}))
            continue
        field = "points" if hasattr(node, "points") else "boundary"
        out.append(node.model_copy(update={field: tuple(
            (x + dx, y + dy) for x, y in getattr(node, field))}))
    return out
