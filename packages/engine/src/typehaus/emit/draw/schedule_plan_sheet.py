"""A plan with its schedules beside it, in paper space (S-100, S-101.n, S-102.n, C-101).

The plan takes the largest scale it fits on its own. Its schedules then fill the paper it
leaves, at the set's one table size, and what does not fit continues on a companion sheet
(``S-100.1``). So a longer schedule costs a row on the next sheet and never a scale step.
"""

from __future__ import annotations

import inspect
from collections.abc import Callable, Mapping, Sequence
from dataclasses import replace
from typing import Any

from typehaus.emit.draw.datum import model_at_level
from typehaus.emit.draw.dimension_rows import dimension_reserve
from typehaus.emit.draw.paper import ARCH_SCALES, ENG_SCALES
from typehaus.emit.draw.scene import Frame, Scene
from typehaus.emit.draw.schedule_block import ScheduleBlock, metrics_at_scale
from typehaus.emit.draw.schedules.paged_tables import (
    Area,
    Piece,
    continuation_number,
    draw_continues,
    draw_pieces,
    paginate,
)
from typehaus.emit.draw.sheet_frame import current_paper, frame_for_scene, view_scale
from typehaus.emit.draw.sheet_geometry import PAD_IN, Rect, content_box, keep_out, viewport_box
from typehaus.emit.draw.sheet_style import MARK
from typehaus.resolve.model import ResolvedModel

#: ``build(scale)``: the bare plan with dimension tiers and marks for that rung, and its blocks.
Build = Callable[[float], tuple[Scene, list[ScheduleBlock]]]

_GAP_IN = 0.40           #: between the plan and its schedules
_MIN_BESIDE_IN = 5.0     #: a narrower strip beside the plan holds no schedule
_MIN_UNDER_IN = 3.0
_ARROW_IN = 0.80         #: the north arrow's corner of the viewport


def lay_out(build: Build, paper: tuple[float, float],
            scales: Sequence[tuple[float, str]] = (*ARCH_SCALES, *ENG_SCALES),
            ) -> tuple[Scene, list[list[Piece]]]:
    """The plan framed at its own best scale, and its schedules paged from that sheet on.

    The first page is what stands beside the plan; it may be empty.
    """
    for scale, label in scales:
        scene, blocks = build(scale)
        reserve = dimension_reserve(scene, scale)
        frame = frame_for_scene(scene, paper, reserve=reserve)
        if frame is None:
            break  # the writer fits it N.T.S.
        if frame.scale < scale - 1e-9:
            continue
        frame = frame_for_scene(scene, paper, scale_label=label, reserve=reserve)
        frame, area = _place(scene, frame, paper)
        pages = paginate(blocks, paper, first=area) if area else [[], *paginate(blocks, paper)]
        if area and pages[0]:
            frame, pages = _centred(scene, frame, paper, area, blocks, pages)
        return scene.model_copy(update={"frame": frame, "paper_schedules": tuple(pages[0]),
                                        "schedules_continue": len(pages) > 1}), pages
    pages = [[], *paginate(blocks, paper)]
    return scene.model_copy(update={"schedules_continue": len(pages) > 1}), pages


def _drawn(scene: Scene, frame: Frame) -> Scene:
    """``scene`` with its leader notes where the sheet will put them."""
    from typehaus.emit.draw.annotation_scene import resolve_scene_annotations

    return resolve_scene_annotations(scene, frame) if scene.annotation_requests else scene


def _inked(scene: Scene, frame: Frame) -> Rect:
    """What the plan covers on the sheet, its leaders and dimensions included."""
    from typehaus.emit.draw.stamp_clear import _shapes

    boxes = [shape.bounds for node in _drawn(scene, frame).nodes
             for shape in _shapes(node, frame, True)]
    return (min(b[0] for b in boxes), min(b[1] for b in boxes),
            max(b[2] for b in boxes), max(b[3] for b in boxes))


def _shifted(frame: Frame, dx: float, dy: float = 0.0) -> Frame:
    per = 12.0 / frame.scale
    return frame.model_copy(update={"center": (frame.center[0] - dx * per,
                                               frame.center[1] - dy * per)})


def _place(scene: Scene, frame: Frame, paper: tuple[float, float]) -> tuple[Frame, Area | None]:
    """The plan moved to one side of the viewport, and the paper that leaves."""
    from typehaus.emit.draw.stamp_clear import clear_of

    vx, vy, vw, vh = viewport_box(paper)
    ink = _inked(scene, frame)
    stamp = keep_out(paper)
    arrow = (vx + vw - _ARROW_IN, vy + vh - _ARROW_IN, vx + vw, vy + vh + PAD_IN)
    avoid = (arrow, *((stamp,) if stamp else ()))
    beside, under = vw - (ink[2] - ink[0]) - _GAP_IN, vh - (ink[3] - ink[1]) - _GAP_IN
    top = content_box(paper)[3]
    if beside >= _MIN_BESIDE_IN and beside * vh >= under * vw:
        frame = _shifted(frame, vx - ink[0])
    elif under >= _MIN_UNDER_IN:
        frame = _shifted(frame, max(0.0, vx - ink[0]), vy + vh - ink[3])
    else:
        return frame, None
    if stamp is not None:
        frame, _clear = clear_of(_drawn(scene, frame), frame, stamp)
    ink = _inked(scene, frame)
    if beside >= _MIN_BESIDE_IN and beside * vh >= under * vw:
        return frame, Area(ink[2] + _GAP_IN, vy, vx + vw, top, avoid)
    return frame, Area(vx, vy, vx + vw, ink[1] - _GAP_IN, avoid)


def _centred(scene: Scene, frame: Frame, paper: tuple[float, float], area: Area,
             blocks: list[ScheduleBlock], pages: list[list[Piece]],
             ) -> tuple[Frame, list[list[Piece]]]:
    """Slack the schedules left at the sheet's right is shared: they move out to the edge and
    the plan to the middle of what is left, unless that would print fewer rows here."""
    spare = area.x1 - max(piece.x + piece.laid.width for piece in pages[0])
    if area.x0 <= viewport_box(paper)[0] + 1e-6 or spare < 0.5:
        return frame, pages
    moved = paginate(blocks, paper, first=replace(area, x0=area.x0 + spare))
    same = [(p.start, p.stop, p.laid.title) for p in moved[0]] == [
        (p.start, p.stop, p.laid.title) for p in pages[0]]
    stamp = keep_out(paper)
    if not same or (stamp and area.x0 + spare / 2.0 > stamp[0]):
        return frame, pages
    return _shifted(frame, spare / 2.0), moved


def _builder(model: ResolvedModel, build: Any, level: str | None, kwargs: Mapping) -> Build:
    here = model if level is None else model_at_level(model, level)
    takes = inspect.signature(build).parameters

    def built(scale: float) -> tuple[Scene, list[ScheduleBlock]]:
        blocks: list[ScheduleBlock] = []
        sized = {"metrics": metrics_at_scale(scale, MARK.pt), "dimension_scale": scale}
        scene = build(here, collect=blocks, **{k: v for k, v in sized.items() if k in takes},
                      **({} if level is None else {"storey": level}), **kwargs)
        return scene, blocks

    return built


class SchedulePlan:
    """The ``SceneFn`` of a plan with schedules: beside it on a sheet of its own, and all on
    further sheets where the plan shares one or is held to a scale. ``func``/``keywords`` say
    which builder a sheet uses."""

    def __init__(self, build: Any, level: str | None, kwargs: Mapping) -> None:
        self.func, self._level, self._kwargs = build, level, kwargs
        self.keywords = {**({} if level is None else {"storey": level}), **kwargs}

    def _builder(self, model: ResolvedModel) -> Build:
        return _builder(model, self.func, self._level, self._kwargs)

    def __call__(self, model: ResolvedModel) -> Scene:
        held = view_scale()
        if held is None:
            return lay_out(self._builder(model), current_paper())[0]
        scene = self._builder(model)(held[0])[0]
        return scene.model_copy(update={"frame": frame_for_scene(
            scene, current_paper(), reserve=dimension_reserve(scene, held[0]))})

    def beside(self, model: ResolvedModel, paper: tuple[float, float]) -> list[list[Piece]]:
        """The schedules by page, the first what stands beside the plan."""
        return lay_out(self._builder(model), paper)[1]

    def blocks(self, model: ResolvedModel) -> list[ScheduleBlock]:
        return self._builder(model)(ARCH_SCALES[0][0])[1]


def schedule_plan_sheet(build: Any, level: str | None = None, **kwargs: Any) -> SchedulePlan:
    """``build`` as a plan with schedules. ``level`` draws that level's whole datum
    (``datum.at_level``); ``kwargs`` go to the builder."""
    return SchedulePlan(build, level, kwargs)


def companion_pages(plans: Sequence[tuple[str, SchedulePlan]], model: ResolvedModel,
                    paper: tuple[float, float], alone: bool) -> list[list[Piece]]:
    """The schedules the ``(title, plan)`` sheet has no room for, by companion sheet. Marks
    restart on each plan, so several plans' schedules say whose they are."""
    if alone:
        return plans[0][1].beside(model, paper)[1:]
    blocks = [block if len(plans) == 1 else
              replace(block, title=f"{title.upper()}: {block.title}")
              for title, plan in plans for block in plan.blocks(model)]
    return paginate(blocks, paper) if blocks else []


def write_companion(pdf, model: ResolvedModel, number: str, name: str, *,
                    plans: Sequence[tuple[str, SchedulePlan]], alone: bool, page: int) -> None:
    """Companion sheet ``page`` (from 1), numbered ``S-100.1``."""
    from typehaus.emit.draw.table_page import schedule_sheet

    pages = companion_pages(plans, model, current_paper(), alone)
    with schedule_sheet(pdf, model, number, name) as fig:
        size = tuple(fig.get_size_inches())
        draw_pieces(fig, pages[page - 1])
        if page < len(pages):
            draw_continues(fig, size, continuation_number(number.rsplit(".", 1)[0], page + 1))
