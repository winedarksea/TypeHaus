"""C-101 on its paper: the largest scale the lot prints at, turned a quarter where that is
larger, with its key, notes and tables beside it or under it.
"""

from __future__ import annotations

import logging
from collections.abc import Iterator

from typehaus.emit.draw.floor_sheet.canvas import Canvas
from typehaus.emit.draw.paper import ARCH_SCALES
from typehaus.emit.draw.print_report import report
from typehaus.emit.draw.scene import Frame, Scene
from typehaus.emit.draw.schedule_block import NoteBlock
from typehaus.emit.draw.schedules.paged_tables import Area, paginate
from typehaus.emit.draw.sheet_frame import current_paper
from typehaus.emit.draw.sheet_geometry import content_box, keep_out, viewport_box
from typehaus.emit.draw.siteplan_facts import site_tables
from typehaus.emit.draw.siteplan_frame import turned
from typehaus.emit.draw.siteplan_sheet import draw_site
from typehaus.emit.draw.trade_sheet.sheet import _key, compose
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel

_LOG = logging.getLogger(__name__)

_BESIDE_IN = 10.0       #: paper the tables keep beside the lot
_CAPTION_IN = 0.7
_GAP_IN = 0.45
_NOTES_IN = 4.6         #: the measure of the notes under the key
_ARROW_IN = 0.9
_CAPTION_WIDE_IN = 7.0
#: What the lettering outside the lot lines takes, across and up: a cheap no before drawing.
_ROUND_IN = 0.5


def site_sheet(model: ResolvedModel) -> Scene:
    """The ``SceneFn`` of C-101."""
    paper = current_paper()
    _vx, _vy, vw, vh = viewport_box(paper)
    high = vh - _CAPTION_IN
    for rung in ARCH_SCALES:
        for quarters in (0, _street_left(model)):
            if not _might_fit(model, rung[0], quarters, (vw, high)):
                continue
            with turned(quarters):
                c, drawn = draw_site(model, rung[0])
            w, h = _size(c)
            if w <= vw - _BESIDE_IN and h <= high:
                return _turned(compose("site-plan", rung, paper, c, drawn, None), quarters)
            if (w <= vw and h <= high
                    and (scene := _over_tables(rung, paper, c, drawn)) is not None):
                return _turned(scene, quarters)
    for beside, rung in _tighter():
        if _might_fit(model, rung[0], 0, (vw - beside, high)):
            c, drawn = draw_site(model, rung[0])
            w, h = _size(c)
            if w <= vw - beside and h <= high:
                return compose("site-plan", rung, paper, c, drawn, None)
    from typehaus.emit.draw.siteplan import build_site_plan

    lost = ", ".join(t.title for t in site_tables(model, model.plan.project.site))
    report(_LOG, "lost", f"the notes, {lost}", "the lot fits no standard scale",
           "site plan: the lot fits no standard scale on this paper, so the sheet prints "
           "without its notes and these tables: %s", lost)
    return build_site_plan(model)


def _tighter() -> Iterator[tuple[float, tuple[float, str]]]:
    for beside in (_BESIDE_IN * 0.7, 0.0):
        for rung in ARCH_SCALES:
            yield beside, rung


def _turned(scene: Scene, quarters: int) -> Scene:
    return scene.model_copy(update={"plan_turn": quarters * 90.0})


def _street_left(model: ResolvedModel) -> int:
    """The quarter turn that puts the street on the left; north goes left where none is named."""
    site = model.plan.project.site
    ring = [p.xy_m for p in site.parcel]
    if len(ring) < 3 or not site.streets:
        return 1
    a, b = (ring[(site.streets[0].edge + i) % len(ring)] for i in (0, 1))
    middle = sum(y for _x, y in ring) / len(ring)
    return 1 if (a[1] + b[1]) / 2.0 >= middle else -1


def _might_fit(model: ResolvedModel, scale: float, quarters: int,
               room: tuple[float, float]) -> bool:
    points = [p.xy_m for p in model.plan.project.site.parcel]
    if not points:
        return not quarters
    spans = [(max(axis) - min(axis)) / M_PER_IN * scale / 12.0 + _ROUND_IN
             for axis in zip(*points, strict=True)]
    w, h = reversed(spans) if quarters else spans
    return w <= room[0] and h <= room[1]


def _size(c: Canvas) -> tuple[float, float]:
    x0, y0, x1, y1 = c.bounds() or (0.0, 0.0, 1.0, 1.0)
    return (x1 - x0) / c.per, (y1 - y0) / c.per


def _over_tables(rung, paper, c: Canvas, drawn) -> Scene | None:
    """The lot across the top; key, notes and tables under it. ``None`` where they do not fit."""
    vx, vy, vw, vh = viewport_box(paper)
    top, right, per = vy + vh, vx + vw, 12.0 / rung[0]
    bounds = c.bounds() or (0.0, 0.0, 1.0, 1.0)
    w, h = _size(c)
    left = vx + max(0.0, vw - w) / 2.0
    if left + w > right - _ARROW_IN:
        left = max(vx, right - _ARROW_IN - w)
    if left + w > right - _ARROW_IN:
        top -= _ARROW_IN

    def model_at(x: float, y: float) -> tuple[float, float]:
        return bounds[0] + (x - left) * per, bounds[1] + (y - top + h) * per

    head, floor = top - h - _GAP_IN, content_box(paper)[1] + 0.1
    key, (wide, deep) = _key(rung[0], model_at(vx, head), drawn.key)
    wide = max(wide, _NOTES_IN)
    caption = (vx, vy, vx + _CAPTION_WIDE_IN, vy + _CAPTION_IN)
    avoid = tuple(r for r in (caption, keep_out(paper)) if r is not None)
    if head - deep - _GAP_IN <= floor:
        return None
    notes = paginate([NoteBlock(drawn.title, tuple(n for n in drawn.notes if n))], paper,
                     (Area(vx, floor, vx + wide, head - deep - 0.15, avoid),), level=False)
    tables = paginate(drawn.tables, paper,
                      (Area(vx + wide + _GAP_IN, floor, right, head, avoid),))
    if len(notes) > 1 or len(tables) > 1:
        return None
    frame = Frame(paper=paper, viewport=(vx, vy, vw, vh), scale=rung[0], scale_label=rung[1],
                  center=model_at(vx + vw / 2.0, vy + vh / 2.0))
    return Scene(name="site-plan", nodes=(*c.finished(), *key.finished()), frame=frame,
                 paper_schedules=(*notes[0], *tables[0]))
