"""The A-1xx sheet: the largest scale its part of the storey prints at, key and tables beside it.

A storey cut at a match line (``part.storey_views``) prints each side where it stands, at one
scale, with a key plan. The tables stay off when they do not fit whole, since the schedules
carry them.
"""

from __future__ import annotations

import logging
from typing import Any

from typehaus.emit.draw.datum import model_at_level
from typehaus.emit.draw.floor_sheet.canvas import Canvas
from typehaus.emit.draw.floor_sheet.corner_table import corner_table
from typehaus.emit.draw.floor_sheet.differing import differing_block
from typehaus.emit.draw.floor_sheet.part import (
    CAPTION_IN,
    LARGEST,
    Part,
    StoreyView,
    draw_part,
    fits,
    storey_key,
    storey_views,
)
from typehaus.emit.draw.floor_sheet.tables import (
    draw_key,
    note_block,
    opening_blocks,
    room_block,
    sample_marks,
)
from typehaus.emit.draw.floor_sheet.wall_types import wall_table
from typehaus.emit.draw.key_plan import KeyPlan
from typehaus.emit.draw.paper import ARCH_SCALES
from typehaus.emit.draw.plan_series import Spot, drawn_once, landed, reach_of, spot_of
from typehaus.emit.draw.print_report import collect_issues, emit, hold_issues, report
from typehaus.emit.draw.scene import Frame, Scene
from typehaus.emit.draw.schedules.opening_facts import escape_words
from typehaus.emit.draw.sheet_frame import current_paper, view_scale
from typehaus.emit.draw.sheet_geometry import PAD_IN, Rect, content_box, keep_out, viewport_box
from typehaus.emit.draw.window_well_words import well_blocks
from typehaus.resolve.model import ResolvedModel

_LOG = logging.getLogger(__name__)

_GAP_IN = 0.35
_ARROW_IN = 0.80
_MIN_TABLES_IN = 4.0


def floor_sheet(model: ResolvedModel, storey: str, view: StoreyView) -> Scene | None:
    """``None`` when the storey has no walls to plan, or no rung holds it."""
    level = model_at_level(model, storey)
    held = view_scale()
    if held is not None:
        part = draw_part(model, storey, held[0], view)
        return None if part is None else _framed(storey, held, current_paper(), part)
    paper = current_paper()
    _vx, _vy, vw, vh = viewport_box(paper)
    vh -= CAPTION_IN
    # Both sheets of a storey take the scale both sides fit at.
    others = [v for v in storey_views(level, storey, paper) if view.half and v.id != view.id]
    spot = spot_of(view.id)

    def drawn(scale: float, each: StoreyView) -> Part | None:
        return drawn_once((each, storey, scale), lambda: draw_part(model, storey, scale, each))

    bare = None     # the largest scale, where none leaves paper for the notes
    for scale, label in spot.rungs(ARCH_SCALES):
        if scale > LARGEST or not fits(level, storey, scale, bool(view.half), paper):
            continue
        parts = []
        for each in (view, *others):
            part = drawn(scale, each)
            if part is None or part.size()[0] > vw or part.size()[1] > vh:
                break
            parts.append(part)
        if len(parts) == 1 + len(others):
            with collect_issues(), hold_issues() as held:
                scene = _arranged(level, storey, (scale, label), paper, parts[0], spot,
                                  storey_key(model, storey, view),
                                  garage=view.name == "GARAGE", house=model)
            bare = bare or (scene, held)
            if scene.paper_schedules:
                bare = scene, held
                break
    if bare is not None:
        for issue in bare[1]:
            emit(issue)
        return bare[0]
    return _least(model, level, storey, view, paper) if view.half else None


def _least(model: ResolvedModel, level: ResolvedModel, storey: str, view: StoreyView,
           paper) -> Scene | None:
    """This side of the match line by itself, where no rung holds both sides."""
    _vx, _vy, vw, vh = viewport_box(paper)
    part = None
    for rung in (r for r in ARCH_SCALES if r[0] <= LARGEST):
        part = draw_part(model, storey, rung[0], view)
        if part is None or (part.size()[0] <= vw and part.size()[1] <= vh - CAPTION_IN):
            break
    if part is None:
        return None
    if part.size()[0] > vw or part.size()[1] > vh - CAPTION_IN:
        report(_LOG, "lost", "part of the plan", "runs off the sheet",
               "%s runs off its sheet: at %s it needs %.1f x %.1f in, and there is "
               "%.1f x %.1f", view.id, rung[1], *part.size(), vw, vh - CAPTION_IN)
    return _arranged(level, storey, rung, paper, part, spot_of(view.id),
                     storey_key(model, storey, view), garage=view.name == "GARAGE", house=model)


def _framed(storey: str, held, paper, part: Part) -> Scene:
    """A view placed among others: no more paper than it needs, no key."""
    w, h = part.size()
    frame = Frame(paper=paper, viewport=(0.0, 0.0, w, h), scale=held[0], scale_label=held[1],
                  center=((part.box[0] + part.box[2]) / 2, (part.box[1] + part.box[3]) / 2))
    return Scene(name=f"floor-{storey}", nodes=tuple(part.canvas.finished()), frame=frame)


def _arranged(model: ResolvedModel, storey: str, rung, paper, part: Part, spot: Spot,
              key_plan: KeyPlan | None, garage: bool, house: ResolvedModel) -> Scene:
    """The plan at its spot, or the top left; key and tables in the paper beside it."""
    vx, vy, vw, vh = viewport_box(paper)
    top, right = vy + vh, vx + vw
    per = 12.0 / rung[0]
    arrow = (right - _ARROW_IN, top - _ARROW_IN, right, top + PAD_IN)
    stamp = keep_out(paper)
    w, h = part.size()
    spare = vw - w
    left = vx + (spare / 2.0 if spare < _MIN_TABLES_IN else 0.0)
    if spare >= _MIN_TABLES_IN and left + w > arrow[0]:
        top -= _ARROW_IN
    left, top = landed(part.box, per, spot, left, top)
    origin = (left, top - h)

    def model_at(x: float, y: float) -> tuple[float, float]:
        return part.box[0] + (x - origin[0]) * per, part.box[1] + (y - origin[1]) * per

    nodes: list[Any] = part.canvas.finished()
    corner = None
    if key_plan is not None:
        corner = key_plan.rect(paper)
        nodes += key_plan.nodes(model_at(corner[0], corner[3]), per)
    rect = (left + w + _GAP_IN, content_box(paper)[1] + 0.1, right, vy + vh)
    pieces, key_right = (), left + w
    if rect[2] - rect[0] >= _MIN_TABLES_IN - 0.5 and rect[3] - rect[1] >= 2.5:
        key, size = _key(model, part, rung[0], model_at(rect[0], rect[3]))
        nodes += key.finished()
        key_right = rect[0] + size[0]
        below = (vx + 0.1, vy + CAPTION_IN + 0.1, left + w, top - h - 0.3)
        notes = note_block(model, part, garage, storey, house, split=key_plan is not None)
        pieces = _tables(model, notes, part, paper, rect, size, (arrow, stamp, corner), below)
    else:
        _no_room()
    cx, cy = model_at(vx + vw / 2.0, vy + vh / 2.0)
    frame = Frame(paper=paper, viewport=(vx, vy, vw, vh), center=(cx, cy), scale=rung[0],
                  scale_label=rung[1])
    return Scene(name=f"floor-{storey}", nodes=tuple(nodes), frame=frame,
                 paper_schedules=pieces, plan_stays=spot.origin is not None,
                 plan_reach=reach_of(part.box, frame, key_right, pieces))


def _no_room() -> None:
    report(_LOG, "lost", "its tables and notes", "no room beside the plan",
           "floor sheet: no room for its tables or notes")


def _key(model, part: Part, scale: float, at) -> tuple[Canvas, tuple[float, float]]:
    c = Canvas(scale)
    size = draw_key(c, at, part.alarms,
                    sample_marks(model, part.openings, part.types.drawn if part.types else ()),
                    part.walls, part.chases, part.pipes, part.slopes)
    return c, size


def _tables(model, notes, part: Part, paper, rect: Rect, key, avoid, below: Rect) -> tuple:
    """The first of (all tables, notes alone) that prints whole in ``rect`` round the key. The
    corner table says the strings again, so it is the first to go."""
    corner = corner_table(model, part.centers)
    for extra in (corner, []) if corner else ([],):
        if found := _laid(model, notes, part, paper, rect, key, avoid, below, extra,
                          whole=bool(extra)):
            return found
    _no_room()
    return ()


def _laid(model, notes, part: Part, paper, rect: Rect, key, avoid, below: Rect, extra,
          whole: bool) -> tuple:
    """``whole``: every table or none."""
    from typehaus.emit.draw.schedules.paged_tables import Area, paginate

    openings = opening_blocks(model, part.openings, escape_words(model))
    walls = wall_table(part.types) if part.types is not None else None
    last = [*([walls] if walls else []), *well_blocks(model, (o.tag for o in part.openings)),
            *differing_block(model, part.openings),
            *extra, *room_block(part), notes]
    arrow = avoid[0]
    keyed = (rect[0] - 0.1, rect[3] - key[1] - 0.15, rect[0] + key[0] + 0.3, rect[3] + 0.5)
    clear = tuple(r for r in (*avoid, keyed) if r is not None)

    def laid(blocks, x0: float, top: float, x1: float = rect[2]) -> list | None:
        area = Area(x0, rect[1], x1, top, avoid=clear)
        if x1 - x0 < 2.5 or top - rect[1] < 1.0:
            return None
        pages = paginate(blocks, paper, (area,))
        return pages[0] if len(pages) == 1 and pages[0] else None

    for blocks in (openings, *([] if whole else [openings[:1]])):
        # Beside the key, the notes under both.
        # Clear of the north arrow, or all under it: the heads stand in one line.
        beside = (laid(blocks, keyed[2], rect[3], arrow[0] - 0.1)
                  or laid(blocks, keyed[2], arrow[1] - 0.1)) if blocks else None
        under = laid(last, rect[0], min(keyed[1], *(p.bottom - 0.3 for p in beside))) \
            if beside else None
        if beside and under:
            return (*beside, *under)
    if openings and below[3] - below[1] >= 1.0:  # the openings under the plan
        strip = Area(*below, avoid=clear)
        pages = paginate(openings, paper, (strip,))
        found = laid(last, rect[0], keyed[1]) if len(pages) == 1 else None
        if found:
            return (*pages[0], *found)
    for blocks in [[*last, *openings]] if whole else (
            [*last, *openings], [*last, *openings[:1]], last, [notes]):
        for x0, top in ((rect[0], rect[3]), (rect[0], keyed[1]), (keyed[2], rect[3])):
            found = laid(blocks, x0, top)
            if found:
                left_off = sum(b not in blocks for b in openings)
                if left_off:
                    # The schedules carry them whole.
                    report(_LOG, "moved", f"{left_off} of {len(openings)} opening tables",
                           "no room; see the schedules",
                           "floor sheet: %d of %d opening tables left off", left_off,
                           len(openings))
                return tuple(found)
    return ()
