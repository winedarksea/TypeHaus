"""Where every plan of the set lands on its sheet, and at what scale: the one rule for all.

A series (the floor plans, the framing plans, the HVAC plans ...) prints at one scale: the
largest all its plans take, or, below the scale plans are read at, the largest most of them do.
Plans at one scale then share one place whatever their series, so the same corner of the house
is at the same point of every sheet and sheets overlay when flipped. A plan that cannot take the
scale or the place keeps its own: nothing is dropped, cut or run on to another sheet for this.

A builder asks :func:`spot_of` where its view goes and answers with ``Scene.plan_reach``, what
it covered. It is asked first with no spot, then with ones to try. Outside a print there is no
spot and each plan is laid out by itself.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Any

from typehaus.emit.draw.annotation_scene import resolve_scene_annotations
from typehaus.emit.draw.paper import ARCH_SCALES, scale_for_label
from typehaus.emit.draw.print_report import collect_issues, emit, graded_labels, hold_issues
from typehaus.emit.draw.sheet_frame import set_paper
from typehaus.emit.draw.sheet_geometry import (
    PAD_IN,
    STROKE_IN,
    Rect,
    Size,
    keep_out,
    overlaps,
    viewport_box,
)
from typehaus.emit.draw.sheet_writer import without_titles
from typehaus.emit.draw.stamp_clear import clear_with_one_of
from typehaus.emit.draw.view_caption import Caption, caption_places
from typehaus.emit.draw.view_index import printed_index, set_view_index

if TYPE_CHECKING:
    from typehaus.emit.draw.scene import Frame, Scene
    from typehaus.emit.draw.sheet_spec import SheetSpec, SheetView
    from typehaus.emit.draw.view_index import ViewIndex
    from typehaus.resolve.model import ResolvedModel

#: The series of a view, by its id up to the first dot.
SERIES = {"plan": "plan", "roof": "plan", "foundation": "foundation", "framing": "framing",
          "roof_framing": "roof_framing", "bracing": "bracing", "hvac": "hvac",
          "plumbing": "plumbing", "drainage": "drainage", "electrical": "electrical",
          "lighting": "lighting"}
_READING = 0.375        #: the scale plans are read at: one long plan takes no series below it
_CAPTION_IN = 0.62      #: under a plan, for its title and scale
_ARROW_IN = 0.80        #: the north arrow's corner
_SHARES = (0.5, 0.25, 0.1, 0.0)   #: how much of the spare paper to move the plans in by
_MOST_IN = 6.0          #: a small plan stays by its tables


@dataclass(frozen=True)
class Spot:
    """``scale`` to draw at and ``origin``, the paper point of the model's own; ``None`` leaves
    either to the builder."""

    scale: tuple[float, str] | None = None
    origin: Size | None = None

    def rungs(self, scales: Sequence[tuple[float, str]]) -> Sequence[tuple[float, str]]:
        return scales if self.scale is None else (self.scale,)


@dataclass(frozen=True)
class Reach:
    """What a laid-out plan covers: ``box`` the drawing with its strings, model inches; the rest
    in paper inches: ``right`` the edge of the tables and key beside it, ``foot`` the lowest it
    and the tables under it come."""

    box: Rect
    right: float
    foot: float
    #: The schedules on each sheet they run over.
    pages: tuple[Any, ...] = ()

    def on(self, scale: float) -> Rect:
        """The drawing round the model's origin, paper inches."""
        x0, y0, x1, y1 = (v * scale / 12.0 for v in self.box)
        return x0, y0, x1, y1


NO_SPOT = Spot()
_TRIED: ContextVar[Mapping[str, Spot] | None] = ContextVar("_TRIED", default=None)


def spot_of(view_id: str) -> Spot:
    """Where ``view_id`` goes on its sheet."""
    tried = _TRIED.get()
    if tried is not None:
        return tried.get(view_id, NO_SPOT)
    index = printed_index()
    plans = index.plans if index is not None else None
    return plans.spot(view_id, index.placing) if plans is not None and index else NO_SPOT


@contextmanager
def _trying(spots: Mapping[str, Spot]) -> Iterator[None]:
    token = _TRIED.set(spots)
    try:
        yield
    finally:
        _TRIED.reset(token)


def landed(box: Rect, per: float, spot: Spot, left: float, top: float) -> Size:
    """The upper left corner on paper of a drawing covering ``box``: the spot's, or as given."""
    if spot.origin is None:
        return left, top
    return spot.origin[0] + box[0] / per, spot.origin[1] + box[3] / per


def reach_of(box: Rect, frame: Frame, key_right: float, pieces: Iterable[Any],
             pages: tuple[Any, ...] = ()) -> Reach:
    """``key_right`` is the edge of the key beside it; ``pieces`` its tables on the sheet."""
    x, y, w, h = frame.viewport
    per = frame.scale / 12.0
    right = x + w / 2.0 + (box[2] - frame.center[0]) * per
    foot = y + h / 2.0 + (box[1] - frame.center[1]) * per
    under = [p for p in pieces if p.x < right and p.top <= foot + 0.1]
    beside = [p for p in pieces if p not in under]
    return Reach(box, max([right, key_right, *(p.x + p.laid.width for p in beside)]),
                 min([foot, *(p.bottom for p in under)]), pages)


def drawn_once(key: tuple, make: Callable[[], Any]) -> Any:
    """``make()``, kept for the print: a plan is measured, then drawn. What it reports is
    reported each time."""
    index = printed_index()
    if index is None or index.plans is None:
        return make()
    kept = index.plans.kept
    if key not in kept:
        with collect_issues(), hold_issues() as held:
            kept[key] = make(), held
    found, held = kept[key]
    for issue in held:
        emit(issue)
    return found


def labelled(scene: Scene, frame: Frame) -> Scene:
    """``scene`` with its labels where ``frame`` puts them. A trial asks this of one frame
    several times over, and the plan drawn at last asks it again."""
    if not scene.annotation_requests:
        return scene
    asked = scene.nodes, scene.annotation_requests
    _asked, nodes, said = drawn_once(
        ("labels", *map(id, asked), frame.scale, frame.center, frame.viewport),
        lambda: (asked, (done := resolve_scene_annotations(scene, frame)).nodes,
                 done.annotation_diagnostics))      # ``asked`` is kept so its ids stay its own
    return scene.model_copy(update={"nodes": nodes, "annotation_diagnostics": said})


def _origin(frame: Frame) -> Size:
    """Where the model's origin lands on paper."""
    x, y, w, h = frame.viewport
    per = frame.scale / 12.0
    return x + w / 2.0 - frame.center[0] * per, y + h / 2.0 - frame.center[1] * per


@dataclass(frozen=True)
class _Laid:
    scale: float
    label: str
    reach: Reach
    lost: int       #: things lost or overprinted
    captioned: bool = True     #: whether its caption has the sheet's lower left

    def no_worse(self, own: _Laid) -> bool:
        """Nothing more is lost or overprinted, each schedule is on the sheet it was, and the
        caption is where it was."""
        return (self.lost <= own.lost and self.reach.pages == own.reach.pages
                and self.captioned >= own.captioned)


class PlanSet:
    """The plans of one print, each alone on its sheet, settled as they are first asked for."""

    def __init__(self, sheets: Iterable[SheetSpec], model: ResolvedModel, paper: Size,
                 index: ViewIndex) -> None:
        self._model, self._paper = model, paper
        self._index = replace(index, plans=self)
        self.kept: dict[tuple, Any] = {}     #: ``drawn_once``'s
        self._views: dict[str, SheetView] = {}
        self._held: dict[str, list[float]] = {}
        for sheet in sheets:
            for view in sheet.views:
                family = view.id.partition(".")[0]
                if view.scene is None or family not in SERIES:
                    continue
                held = scale_for_label(view.scale) if view.scale else None
                if held is not None:      # the house's, or its sheet's
                    self._held.setdefault(SERIES[family], []).append(held[0])
                elif len(sheet.views) == 1:
                    self._views[view.id] = view
        self._own: dict[str, _Laid | None] = {}
        self._scales: dict[str, dict[str, _Laid]] = {}
        self._spots: dict[str, Spot] | None = None

    def spot(self, view_id: str, placing: bool) -> Spot:
        """``placing`` only once every sheet is numbered: until then a plan has its scale, which
        is all its schedules' paging asks."""
        if view_id not in self._views:
            return NO_SPOT
        if placing:
            if self._spots is None:
                self._spots = self._settled()
            return self._spots.get(view_id, NO_SPOT)
        return self._scaled(_series(view_id)).get(view_id, NO_SPOT)

    # ------------------------------------------------------------------------------- scale
    def _scaled(self, series: str) -> dict[str, Spot]:
        return {view_id: Spot((laid.scale, laid.label))
                for view_id, laid in self._at_scale(series).items()}

    def _at_scale(self, series: str) -> dict[str, _Laid]:
        """The plans of ``series``, each at the scale it prints at."""
        if series not in self._scales:
            own = {view_id: laid for view_id in self._views if _series(view_id) == series
                   and (laid := self._alone(view_id)) is not None}
            self._scales[series] = own
            takes = [*(laid.scale for laid in own.values()), *self._held.get(series, ())]
            wanted = common_scale(takes) if takes and series != "foundation" else None
            for view_id, laid in own.items():
                rung = next((r for r in ARCH_SCALES if r[0] == wanted), None)
                if rung is None or laid.scale == wanted:
                    continue
                tried = self._try(view_id, {view_id: Spot(rung)})
                if tried is not None and tried.scale == wanted and tried.no_worse(laid):
                    self._scales[series] = {**self._scales[series], view_id: tried}
        return self._scales[series]

    def _alone(self, view_id: str) -> _Laid | None:
        if view_id not in self._own:
            self._own[view_id] = self._try(view_id, {})
        return self._own[view_id]

    def _try(self, view_id: str, spots: Mapping[str, Spot]) -> _Laid | None:
        """``view_id`` laid out at ``spots``; ``None`` where it does not go there."""
        build = self._views[view_id].scene
        assert build is not None
        with (_trying(spots), set_view_index(self._index), set_paper(self._paper),
              collect_issues(), hold_issues() as held):
            try:
                scene: Scene = build(self._model)
            except ValueError:
                return None
        if scene.frame is None or scene.plan_reach is None:
            return None
        found = [f.kind for f in (*held, *scene.print_issues)]
        scene = labelled(scene, scene.frame)
        found += graded_labels(scene)
        return _Laid(scene.frame.scale, scene.frame.scale_label, scene.plan_reach,
                     sum(kind in ("lost", "overlap") for kind in found),
                     self._captioned(scene, self._views[view_id]))

    def _captioned(self, scene: Scene, view: SheetView) -> bool:
        frame, reach = scene.frame, scene.plan_reach
        if reach.on(frame.scale)[1] + _origin(frame)[1] >= (
                viewport_box(self._paper)[1] + _CAPTION_IN):
            return True
        caption = Caption(view.bubble, view.title, frame.scale_label, frame.scale)
        x, _y, w, _h = frame.viewport
        return clear_with_one_of(without_titles(scene, view.scene_titles), frame, None,
                                 caption_places(caption, self._paper, x + w)[:1],
                                 still=True) is not None

    # ------------------------------------------------------------------------------- place
    def _settled(self) -> dict[str, Spot]:
        """A series settles whole: whole series then share a place, and none is split for it."""
        plans: dict[str, _Laid] = {}
        for series in dict.fromkeys(_series(view_id) for view_id in self._views):
            plans |= self._at_scale(series)
        spots = {view_id: Spot((laid.scale, laid.label)) for view_id, laid in plans.items()}
        room = {view_id: _Room(laid, self._paper) for view_id, laid in plans.items()}
        for scale in sorted({laid.scale for laid in plans.values()}, reverse=True):
            here = [view_id for view_id, laid in plans.items() if laid.scale == scale]
            crowds = [crowd for series in dict.fromkeys(map(_series, here))
                      for crowd in _crowds([v for v in here if _series(v) == series], room)]
            while crowds:
                found = self._together(crowds, room, plans, spots) or next(
                    (one for crowd in crowds if len(crowds) > 1
                     and (one := self._together([crowd], room, plans, spots))), {})
                spots |= found
                left = [crowd for crowd in crowds if crowd[0] not in found]
                if not found:   # one that goes nowhere but where it was stays there
                    first, *left = crowds
                    left = [*left, *([[first[0]], first[1:]] if len(first) > 1 else [])]
                crowds = left
        return spots

    def _together(self, crowds: Sequence[list[str]], room: Mapping[str, _Room],
                  plans: Mapping[str, _Laid], spots: dict[str, Spot]) -> dict[str, Spot]:
        """The most plans whole ``crowds`` of which can share a place, there; moved in from the
        corner by what paper every one of them has to spare."""
        corner, fits = _shared(crowds, room)
        found: dict[str, _Laid] = {}
        for crowd in fits:
            found |= self._landed(crowd, corner, plans, spots)
        if not found:
            return {}
        vx, vy, vw, _vh = viewport_box(self._paper)
        spare_x = min(vx + vw - laid.reach.right for laid in found.values())
        spare_y = min(laid.reach.foot - vy - _CAPTION_IN for laid in found.values())
        at = corner
        for share in _SHARES[:-1]:
            moved = (corner[0] + min(_MOST_IN, max(0.0, spare_x) * share),
                     corner[1] - min(_MOST_IN, max(0.0, spare_y) * share))
            if moved != corner and all(room[view_id].holds(moved) for view_id in found) and (
                    self._landed(list(found), moved, plans, spots)):
                at = moved
                break
        return {view_id: Spot(spots[view_id].scale, at) for view_id in found}

    def _landed(self, names: Sequence[str], at: Size, plans: Mapping[str, _Laid],
                spots: Mapping[str, Spot]) -> dict[str, _Laid]:
        """``names`` laid out at ``at``; none of them where one does not go there."""
        trial = {**spots, **{view_id: Spot(spots[view_id].scale, at) for view_id in names}}
        out = {}
        for view_id in names:
            laid = self._try(view_id, trial)
            if laid is None or laid.scale != plans[view_id].scale or not laid.no_worse(
                    plans[view_id]):
                return {}
            out[view_id] = laid
        return out


def _series(view_id: str) -> str:
    return SERIES[view_id.partition(".")[0]]


def common_scale(takes: Sequence[float]) -> float:
    """The scale of a series whose plans can take these."""
    if min(takes) >= _READING:
        return min(takes)
    return max(s for s in takes if 2 * sum(t >= s for t in takes) > len(takes))


class _Room:
    """Where on ``paper`` a plan's origin may stand."""

    def __init__(self, laid: _Laid, paper: Size) -> None:
        vx, vy, vw, vh = viewport_box(paper)
        self._ink = x0, y0, x1, y1 = laid.reach.on(laid.scale)
        self._stamp = keep_out(paper)
        self.x = (vx + STROKE_IN - x0, vx + vw - STROKE_IN - x1)
        self.y = (vy + STROKE_IN - y0, vy + vh - STROKE_IN - y1)
        self._arrow = (vx + vw - _ARROW_IN, vy + vh - _ARROW_IN, vx + vw, vy + vh + PAD_IN)

    def holds(self, at: Size) -> bool:
        x0, y0, x1, y1 = self._ink
        ink = (at[0] + x0, at[1] + y0, at[0] + x1, at[1] + y1)
        if any(not low - 1e-6 <= v <= high + 1e-6
               for v, (low, high) in zip(at, (self.x, self.y), strict=True)):
            return False
        return not any(rect is not None and overlaps(ink, rect)
                       for rect in (self._arrow, self._stamp))

    def corners(self) -> tuple[list[float], list[float]]:
        """The origin's places with the drawing at the sheet's upper left, and under the arrow."""
        return [self.x[0]], [self.y[1], self.y[1] - _ARROW_IN + PAD_IN]


def _shared(crowds: Sequence[list[str]], room: Mapping[str, _Room],
            ) -> tuple[Size, list[list[str]]]:
    """The upper left place that the most plans can take, by whole ``crowds``, and which do."""
    rooms = [room[view_id] for crowd in crowds for view_id in crowd]
    xs = sorted({x for r in rooms for x in r.corners()[0]})
    ys = sorted({y for r in rooms for y in r.corners()[1]}, reverse=True)
    best: tuple[Size, list[list[str]]] = ((xs[0], ys[0]), [])
    for y in ys:
        for x in xs:
            fits = [crowd for crowd in crowds if all(room[v].holds((x, y)) for v in crowd)]
            if sum(map(len, fits)) > sum(map(len, best[1])):
                best = (x, y), fits
    return best


def _crowds(series: list[str], room: Mapping[str, _Room]) -> list[list[str]]:
    """``series`` whole, or where its plans have no place in common, the most that do, and so
    on: a plan cut at a match line is seldom where the other half is."""
    out = []
    while series:
        fits = [crowd[0] for crowd in _shared([[v] for v in series], room)[1]] or series[:1]
        out.append(fits)
        series = [v for v in series if v not in fits]
    return out
