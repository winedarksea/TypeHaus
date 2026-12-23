"""A plan with its schedules beside it, in paper space (S-100, S-101.n, S-102.n, C-101).

The plan takes the largest scale it fits on its own. Its schedules then fill the paper it
leaves, at the set's one table size, and what does not fit continues on a companion sheet
(``S-100.1``). So a longer schedule costs a row on the next sheet and never a scale step.
"""

from __future__ import annotations

import inspect
from collections.abc import Callable, Mapping, Sequence
from copy import copy
from dataclasses import dataclass, replace
from functools import partial
from typing import Any

from typehaus.emit.draw.datum import model_at_level
from typehaus.emit.draw.dimension_rows import dimension_reserve
from typehaus.emit.draw.key_plan import KeyPlan
from typehaus.emit.draw.paper import ARCH_SCALES, ENG_SCALES
from typehaus.emit.draw.plan_schedules import together
from typehaus.emit.draw.plan_series import (
    NO_SPOT,
    Reach,
    Spot,
    drawn_once,
    labelled,
    reach_of,
    spot_of,
)
from typehaus.emit.draw.print_report import built_scene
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
from typehaus.emit.draw.sheet_geometry import (
    PAD_IN,
    Rect,
    Size,
    content_box,
    keep_out,
    viewport_box,
)
from typehaus.emit.draw.sheet_style import MARK
from typehaus.emit.draw.view_caption import CAPTION_IN
from typehaus.emit.draw.view_index import printed_index
from typehaus.resolve.model import ResolvedModel

#: ``build(scale)``: the bare plan with dimension tiers and marks for that rung, and its blocks.
Build = Callable[[float], tuple[Scene, list[ScheduleBlock]]]

_ROOMY = 0.5             #: a plan at 1/2" or more gives up a scale step before a sheet
_GAP_IN = 0.40           #: between the plan and its schedules
_MIN_BESIDE_IN = 5.0     #: a narrower strip beside the plan holds no schedule
_MIN_UNDER_IN = 3.0
_STROKE_IN = 0.02        #: half the heaviest pen, kept off the viewport's clip
_ARROW_IN = 0.80         #: the north arrow's corner of the viewport
_CAPTION_W_IN = 6.2     #: the lower left corner the plan's own caption takes
_LABEL_ROOM_IN = 3.0     #: paper the labels of a held plan may use past the drawing


def lay_out(build: Build, paper: tuple[float, float],
            scales: Sequence[tuple[float, str]] = (*ARCH_SCALES, *ENG_SCALES),
            ) -> tuple[Scene, list[list[Piece]]]:
    """The plan framed at its own best scale, and its schedules paged from that sheet on.

    The first page is what stands beside the plan; it may be empty. A plan drawn larger than
    1/2" comes down as far as that to keep every schedule on its own sheet; a builder that sets
    ``together``, as far as it takes.
    """
    spread = None
    while scales:
        placed = _scaled(build, paper, scales)
        scenes, pages = _paged([placed], paper)
        if len(pages) == 1 or placed.frame is None:
            return (scenes[0], pages) if len(pages) == 1 or spread is None else spread
        spread = spread or (scenes[0], pages)
        least = 0.0 if getattr(build, "together", False) else _ROOMY
        scales = [s for s in scales if least <= s[0] < placed.frame.scale - 1e-9]
    assert spread is not None
    return spread


@dataclass(frozen=True)
class _Placed:
    """A plan on its sheet: ``frame`` is ``None`` where no rung holds it."""

    scene: Scene
    blocks: list[ScheduleBlock]
    frame: Frame | None
    area: Area | None
    key: KeyPlan | None = None
    stays: bool = False


def _scaled(build: Build, paper: tuple[float, float], scales: Sequence[tuple[float, str]],
            key: KeyPlan | None = None, origin: Size | None = None) -> _Placed:
    """The plan at the first of ``scales`` it fits, no larger than the builder's ``largest``,
    with the model's origin at ``origin`` on the sheet if that is settled."""
    largest = getattr(build, "largest", None) or float("inf")
    for scale, label in [s for s in scales if s[0] <= largest] or scales:
        scene, blocks = build(scale)
        reserve = dimension_reserve(scene, scale)
        frame = frame_for_scene(scene, paper, reserve=reserve)
        if frame is None:
            break
        if frame.scale < scale - 1e-9:
            continue
        frame = frame_for_scene(scene, paper, scale_label=label, reserve=reserve)
        frame, area = _place(scene, frame, paper, key, origin)
        return _Placed(scene, blocks, frame, area, key, origin is not None)
    return _Placed(scene, blocks, None, None)  # the writer fits it N.T.S.


def _paged(sheets: Sequence[_Placed], paper: tuple[float, float],
           ) -> tuple[list[Scene], list[list[Piece]]]:
    """Each sheet's scene with its page of the first plan's schedules, and every page."""
    areas = [sheet.area for sheet in sheets]
    pages = _flowed(sheets, paper, areas)
    scenes = []
    for index, sheet in enumerate(sheets):
        frame = sheet.frame
        if (frame is not None and areas[index] is not None and pages[index]
                and not sheet.stays):
            frame, areas, pages = _centred(sheets, paper, areas, pages, index)
        update: dict[str, Any] = {"paper_schedules": tuple(pages[index]),
                                  "schedules_continue": any(pages[index + 1:])}
        if frame is not None:
            update |= {"frame": frame, "plan_stays": sheet.stays,
                       "plan_reach": _reach(sheet.scene, frame, pages, index)}
            if sheet.key is not None:
                update["nodes"] = (*sheet.scene.nodes, *_keyed(sheet.key, frame, paper))
        scenes.append(sheet.scene.model_copy(update=update))
    return scenes, pages


def _reach(scene: Scene, frame: Frame, pages: list[list[Piece]], index: int) -> Reach:
    x, y, w, h = frame.viewport
    ink, per = _inked(scene, frame), 12.0 / frame.scale
    at = (x + w / 2.0, y + h / 2.0)
    box = tuple(frame.center[i % 2] + (v - at[i % 2]) * per for i, v in enumerate(ink))
    return reach_of(box, frame, ink[2], pages[index],  # type: ignore[arg-type]
                    tuple(frozenset(piece.laid.title for piece in page) for page in pages))


def _flowed(sheets: Sequence[_Placed], paper: tuple[float, float],
            areas: Sequence[Area | None]) -> list[list[Piece]]:
    """The first plan's schedules run over every sheet; an ``own_sheet`` one stays on its own."""
    return paginate(sheets[0].blocks, paper, areas, own=[sheet.blocks for sheet in sheets[1:]])


def _own(block: ScheduleBlock) -> bool:
    return getattr(block, "own_sheet", False)


def _keyed(key: KeyPlan, frame: Frame, paper: tuple[float, float]) -> list:
    """The key plan at its corner of the sheet, as model coordinates."""
    rect, per = key.rect(paper), 12.0 / frame.scale
    vx, vy, vw, vh = frame.viewport
    return key.nodes((frame.center[0] + (rect[0] - vx - vw / 2.0) * per,
                      frame.center[1] + (rect[3] - vy - vh / 2.0) * per), per)


def _drawn(scene: Scene, frame: Frame) -> Scene:
    """``scene`` with its leader notes where the sheet will put them."""
    from typehaus.emit.draw.annotation_scene import resolve_scene_annotations

    return resolve_scene_annotations(scene, frame) if scene.annotation_requests else scene


def _inked(scene: Scene, frame: Frame) -> Rect:
    """What the plan covers on the sheet, its leaders and dimensions included."""
    from typehaus.emit.draw.stamp_clear import _shapes

    return _around([shape.bounds for node in labelled(scene, frame).nodes
                    for shape in _shapes(node, frame, True)])


def _round(scene: Scene, frame: Frame) -> Frame:
    """``frame`` grown to hold the lettering too, which a small scale prints past the work."""
    x, y, w, h = frame.viewport
    ink = _inked(scene, frame)
    x0, y0 = min(x, ink[0] - _STROKE_IN), min(y, ink[1] - _STROKE_IN)
    x1, y1 = max(x + w, ink[2] + _STROKE_IN), max(y + h, ink[3] + _STROKE_IN)
    per = 12.0 / frame.scale
    return frame.model_copy(update={
        "viewport": (x, y, x1 - x0, y1 - y0),
        "center": (frame.center[0] + ((x0 + x1) / 2.0 - x - w / 2.0) * per,
                   frame.center[1] + ((y0 + y1) / 2.0 - y - h / 2.0) * per)})


def _settled(scene: Scene, frame: Frame) -> Scene:
    """``scene`` with its labels placed for good and its frame round them."""
    x, y, w, h = frame.viewport
    loose = frame.model_copy(update={"viewport": (x, y, w + _LABEL_ROOM_IN, h + _LABEL_ROOM_IN)})
    scene = _drawn(scene, loose).model_copy(update={"annotation_requests": ()})
    return scene.model_copy(update={"frame": _round(scene, frame)})


def _around(boxes: Sequence[Rect]) -> Rect:
    return (min(b[0] for b in boxes), min(b[1] for b in boxes),
            max(b[2] for b in boxes), max(b[3] for b in boxes))


def _shifted(frame: Frame, dx: float, dy: float = 0.0) -> Frame:
    per = 12.0 / frame.scale
    return frame.model_copy(update={"center": (frame.center[0] - dx * per,
                                               frame.center[1] - dy * per)})


def _place(scene: Scene, frame: Frame, paper: tuple[float, float], key: KeyPlan | None = None,
           origin: Size | None = None) -> tuple[Frame, Area | None]:
    """The plan moved to one side of the viewport, or to ``origin``, and the paper that leaves."""
    from typehaus.emit.draw.stamp_clear import clear_of

    vx, vy, vw, vh = viewport_box(paper)
    ink = _inked(scene, frame)
    ink = (ink[0] - _STROKE_IN, *ink[1:])
    stamp = keep_out(paper)
    arrow = (vx + vw - _ARROW_IN, vy + vh - _ARROW_IN, vx + vw, vy + vh + PAD_IN)
    avoid = (arrow, *((stamp,) if stamp else ()), *((key.rect(paper),) if key else ()))
    beside, under = vw - (ink[2] - ink[0]) - _GAP_IN, vh - (ink[3] - ink[1]) - _GAP_IN
    if origin is not None:
        per = frame.scale / 12.0
        frame = _shifted(frame, origin[0] - vx - vw / 2.0 + frame.center[0] * per,
                         origin[1] - vy - vh / 2.0 + frame.center[1] * per)
        ink = _inked(scene, frame)
        beside, under = vx + vw - ink[2] - _GAP_IN, ink[1] - vy - _GAP_IN
    if origin is not None and max(beside - _MIN_BESIDE_IN, under - _MIN_UNDER_IN) >= 0.0:
        pass
    elif beside >= _MIN_BESIDE_IN and beside * vh >= under * vw:
        frame = _shifted(frame, vx - ink[0])
    elif under >= _MIN_UNDER_IN:
        frame = _shifted(frame, max(0.0, vx - ink[0]), vy + vh - ink[3])
    else:
        return frame, None
    if stamp is not None and origin is None:
        frame, _clear = clear_of(_drawn(scene, frame), frame, stamp)
    ink = _inked(scene, frame)
    if beside >= _MIN_BESIDE_IN and beside * vh >= under * vw:
        return frame, Area(ink[2] + _GAP_IN, vy, vx + vw, content_box(paper)[3], avoid)
    corner = content_box(paper)[:2]
    caption = (*corner, corner[0] + _CAPTION_W_IN, corner[1] + CAPTION_IN + 2 * PAD_IN)
    return frame, Area(vx, vy, vx + vw, ink[1] - _GAP_IN, (*avoid, caption))


def _centred(sheets: Sequence[_Placed], paper: tuple[float, float],
             areas: list[Area | None], pages: list[list[Piece]], index: int,
             ) -> tuple[Frame, list[Area | None], list[list[Piece]]]:
    """Slack the schedules left at the sheet's right is shared: they move out to the edge and
    the plan to the middle of what is left, unless that would print other rows anywhere."""
    frame, area = sheets[index].frame, areas[index]
    assert frame is not None and area is not None
    spare = area.x1 - max(piece.x + piece.laid.width for piece in pages[index])
    if area.x0 <= viewport_box(paper)[0] + 1e-6 or spare < 0.5:
        return frame, areas, pages
    shifted = [replace(area, x0=area.x0 + spare) if i == index else a
               for i, a in enumerate(areas)]
    moved = _flowed(sheets, paper, shifted)
    stamp = keep_out(paper)
    if _rows(moved[index]) != _rows(pages[index]) or (
            stamp and area.x0 + spare / 2.0 > stamp[0]):
        return frame, areas, pages
    return _shifted(frame, spare / 2.0), shifted, moved


def _rows(page: list[Piece]) -> list[tuple[int, int, str]]:
    return [(piece.start, piece.stop, piece.laid.title) for piece in page]


def _builder(model: ResolvedModel, build: Any, level: str | None, kwargs: Mapping,
             plan: str) -> Build:
    here = model if level is None else model_at_level(model, level)
    takes = inspect.signature(build).parameters

    def built(scale: float) -> tuple[Scene, list[ScheduleBlock]]:
        return drawn_once((plan, scale), partial(made, scale))

    def made(scale: float) -> tuple[Scene, list[ScheduleBlock]]:
        blocks: list[ScheduleBlock] = []
        sized = {"metrics": metrics_at_scale(scale, MARK.pt), "dimension_scale": scale}
        scene = built_scene(build, here, collect=blocks,
                            **{k: v for k, v in sized.items() if k in takes},
                            **({} if level is None else {"storey": level}), **kwargs)
        return scene, blocks

    built.together = getattr(build, "together", False)  # type: ignore[attr-defined]
    built.largest = getattr(build, "largest", None)  # type: ignore[attr-defined]
    return built


class SchedulePlan:
    """The ``SceneFn`` of a plan with schedules: beside it on a sheet of its own, and all on
    further sheets where the plan shares one or is held to a scale. ``func``/``keywords`` say
    which builder a sheet uses.

    A plan cut at a match line is several of these. ``joined`` ones share the first's schedules,
    which run beside each in turn; one standing alone but for the first prints none. ``key``
    draws the key plan of such a sheet. ``view`` is its id, by which ``plan_series`` knows it."""

    def __init__(self, build: Any, level: str | None, kwargs: Mapping, *,
                 key: Callable[[ResolvedModel], KeyPlan | None] | None = None,
                 after: str | None = None, view: str = "") -> None:
        self._view = view
        self.func, self._level, self._kwargs = build, level, kwargs
        self.keywords = {**({} if level is None else {"storey": level}), **kwargs}
        self.after, self._key = after, key
        self._run = _Run((self,))
        self._place = 0

    def _builder(self, model: ResolvedModel) -> Build:
        return _builder(model, self.func, self._level, self._kwargs, self._view or str(id(self)))

    @property
    def spot(self) -> Spot:
        return spot_of(self._view) if self._view else NO_SPOT

    def __call__(self, model: ResolvedModel) -> Scene:
        held = view_scale()
        if held is None:
            return self._run.laid(model, current_paper())[0][self._place]
        scene = self._builder(model)(held[0])[0]
        frame = frame_for_scene(scene, current_paper(),
                                reserve=dimension_reserve(scene, held[0]))
        return scene if frame is None else _settled(scene, frame)

    def placed(self, model: ResolvedModel, paper: tuple[float, float],
               scales: Sequence[tuple[float, str]]) -> _Placed:
        key = self._key(model) if self._key is not None else None
        spot = self.spot
        found = _scaled(self._builder(model), paper, spot.rungs(scales), key, spot.origin)
        return found if self.after is None else replace(found, blocks=[
            block for block in found.blocks if _own(block)])

    def beyond(self, model: ResolvedModel, paper: tuple[float, float]) -> list[list[Piece]]:
        """The pages after its sheet that are no other plan's."""
        plans = self._run.plans
        return self._run.laid(model, paper)[1][len(plans):] if plans[-1] is self else []

    def blocks(self, model: ResolvedModel) -> list[ScheduleBlock]:
        blocks = self._builder(model)(ARCH_SCALES[0][0])[1]
        return blocks if self.after is None else [block for block in blocks if _own(block)]


def joined(first: SchedulePlan, rest: Sequence[SchedulePlan]) -> tuple[SchedulePlan, ...]:
    """Copies whose schedules run on from sheet to sheet."""
    plans = tuple(copy(plan) for plan in (first, *rest))
    run = _Run(plans)
    for place, plan in enumerate(plans):
        plan._run, plan._place = run, place
    return plans


class _Run:
    """The sheets one flow of schedules crosses, all at the first plan's scale."""

    def __init__(self, plans: tuple[SchedulePlan, ...]) -> None:
        self.plans = plans
        self._last: tuple | None = None

    def laid(self, model: ResolvedModel, paper: tuple[float, float],
             ) -> tuple[list[Scene], list[list[Piece]]]:
        """Kept for the next asker of the same print: paging, then each sheet."""
        at = (printed_index(), paper, tuple(plan.spot for plan in self.plans))
        last = self._last
        if last is None or last[0] is not model or last[1][0] is not at[0] or last[1] != at:
            last = self._last = (model, at, self._lay(model, paper))
        return last[2]

    def _lay(self, model: ResolvedModel, paper: tuple[float, float]):
        first, scales = self.plans[0], (*ARCH_SCALES, *ENG_SCALES)
        if (len(self.plans) == 1 and first._key is None and first.after is None
                and first.spot == NO_SPOT):
            scene, pages = lay_out(first._builder(model), paper)
            return [scene], pages
        sheets = [first.placed(model, paper, scales)]
        frame = sheets[0].frame
        if frame is not None:
            scales = tuple(s for s in scales if s[0] <= frame.scale + 1e-9)
        sheets += [plan.placed(model, paper, scales) for plan in self.plans[1:]]
        return _paged(sheets, paper)


def schedule_plan_sheet(build: Any, level: str | None = None, *,
                        key: Callable[[ResolvedModel], KeyPlan | None] | None = None,
                        after: str | None = None, view: str = "",
                        **kwargs: Any) -> SchedulePlan:
    """``build`` as a plan with schedules. ``level`` draws that level's whole datum
    (``datum.at_level``); ``key`` its key plan; ``after`` names the view whose schedules it
    carries on; ``view`` its own id; ``kwargs`` go to the builder."""
    return SchedulePlan(build, level, kwargs, key=key, after=after, view=view)


def companion_pages(plans: Sequence[tuple[str, SchedulePlan]], model: ResolvedModel,
                    paper: tuple[float, float], alone: bool) -> list[list[Piece]]:
    """The schedules the ``(title, plan)`` sheet has no room for, by companion sheet."""
    if alone:
        return plans[0][1].beyond(model, paper)
    blocks = shared_blocks(plans, model)
    return paginate(blocks, paper) if blocks else []


def shared_blocks(plans: Sequence[tuple[str, SchedulePlan]],
                  model: ResolvedModel) -> list[ScheduleBlock]:
    """The schedules of every ``(title, plan)`` on one sheet."""
    return together([(title, plan.blocks(model)) for title, plan in plans])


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
