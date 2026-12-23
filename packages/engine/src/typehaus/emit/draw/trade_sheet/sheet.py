"""A printed trade plan: the storey, or its side of the floor plan's match line, at the largest
scale that leaves room for its key, notes and tables. Nothing is shown out of its place.
"""

from __future__ import annotations

import logging
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, field
from functools import partial
from typing import Any

from typehaus.emit.draw._shared import wall_face_bounds
from typehaus.emit.draw.datum import model_at_level
from typehaus.emit.draw.floor_sheet.canvas import NAME, TAG, Box, Canvas
from typehaus.emit.draw.floor_sheet.dims import Frame as Faces
from typehaus.emit.draw.floor_sheet.part import (
    CAPTION_IN,
    LARGEST,
    StoreyView,
    match_height,
    storey_key,
)
from typehaus.emit.draw.floor_sheet.refs import emit_match_line
from typehaus.emit.draw.floor_sheet.walls import cut_walls
from typehaus.emit.draw.paper import ARCH_SCALES
from typehaus.emit.draw.plan_series import NO_SPOT, Spot, drawn_once, landed, reach_of, spot_of
from typehaus.emit.draw.print_report import report
from typehaus.emit.draw.scene import Frame, Scene
from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleBlock
from typehaus.emit.draw.sheet_frame import current_paper, view_scale
from typehaus.emit.draw.sheet_geometry import PAD_IN, content_box, keep_out, viewport_box
from typehaus.emit.draw.trade_sheet import closeup, inset
from typehaus.emit.draw.trade_sheet.context import (
    emit_context,
    emit_room_names,
    house_walls,
)
from typehaus.emit.draw.trade_sheet.sides import (
    cut_height,
    lone_side,
    on_side,
    sides_of,
    trade_views,
    way,
)
from typehaus.emit.draw.view_index import view_index
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel

_LOG = logging.getLogger(__name__)

_GAP_IN, _ARROW_IN, _ROW_IN = 0.35, 0.80, 0.24
_TABLES_IN = 8.0       #: what the scale leaves beside the plan where it can
_LEAST_TABLES_IN = 3.5
_LEAST_UNDER_IN = 2.0
_ROOMY_IN, _INSET_IN = 11.0, 0.4
_NOTES_IN = 4.2        #: the measure the notes are set to, under the key
_FAR = 1e6
_CROP_AIR_IN = 12.0    #: model inches round an enlarged plan's rooms

Glyph = Callable[[Canvas, tuple[float, float]], None]


@dataclass
class Drawn:
    """What a trade put on its plan, for the paper beside it."""

    key: list[tuple[Glyph, str]] = field(default_factory=list)
    tables: list[ScheduleBlock] = field(default_factory=list)   #: the first is the last to go
    notes: list[str] = field(default_factory=list)
    title: str = "PLAN NOTES"


@dataclass(frozen=True)
class Plan:
    """One view being drawn: ``model`` is the level's, ``house`` the whole."""

    c: Canvas
    house: ResolvedModel
    model: ResolvedModel
    storey: str
    names: Callable[[], None]      #: letters the rooms; a trade calls it before its marks
    enlarged: bool = False

    def holds(self, at_m) -> bool:
        return self.c.holds((at_m[0] / M_PER_IN, at_m[1] / M_PER_IN))


@dataclass(frozen=True)
class Trade:
    family: str
    draw: Callable[[Plan], Drawn]
    #: Where the trade has work on a storey, metres; which side of a match line needs a sheet.
    points: Callable[[ResolvedModel, str], Iterable[tuple[float, float]]]
    build: Any = None       #: the bare plan the DXF set and the viewer draw
    #: The ground of ``(house, level, storey)`` to draw again larger, model inches.
    crowded: Callable[[ResolvedModel, ResolvedModel, str], list[Box]] | None = None


def trade_sheet(trade: Trade, storey: str, view: StoreyView | None = None) -> Any:
    """The ``SceneFn`` of one trade plan."""

    def scene(house: ResolvedModel) -> Scene:
        paper = current_paper()
        level = model_at_level(house, storey)
        views = trade_views(level, storey, paper, trade)
        here = view or views[0]
        return _composed(trade, house, level, storey, here, views, paper)

    def beside(house: ResolvedModel, members) -> list[ScheduleBlock]:
        level = model_at_level(house, storey)
        here = view or trade_views(level, storey, current_paper(), trade)[0]
        scale = members[0][2]
        drawn = _drawn(trade, house, level, storey, scale, here)[1]
        for _c, extra in _insets(trade, house, level, storey, (scale, ""), current_paper())[:1]:
            drawn = inset.joined(drawn, extra)
        return _blocks(drawn)

    scene.sheet_blocks = beside           # type: ignore[attr-defined]
    scene.func = trade.build              # type: ignore[attr-defined]
    scene.keywords = {"storey": storey}   # type: ignore[attr-defined]
    return scene


def enlarged_sheet(trade: Trade, group, rung: tuple[float, str]) -> Any:
    """The ``SceneFn`` of a room group cropped from ``trade``'s plan."""

    u0, v0, u1, v1 = group.box
    air = _CROP_AIR_IN
    window = (u0 - air, v0 - air, u1 + air, v1 + air)

    def cut(house: ResolvedModel, scale: float) -> tuple[Canvas, Drawn]:
        return _drawn(trade, house, model_at_level(house, group.level), group.level, scale,
                      None, window)

    def scene(house: ResolvedModel) -> Scene:
        at = view_scale() or rung
        c, drawn = cut(house, at[0])
        if view_scale() is not None:
            return _alone(trade, group.level, at, current_paper(), c, drawn)
        return compose(f"{trade.family}-{group.level}", at, current_paper(), c, drawn, None)

    def beside(house: ResolvedModel, members) -> list[ScheduleBlock]:
        return _blocks(cut(house, members[0][2])[1])

    scene.sheet_blocks = beside           # type: ignore[attr-defined]
    return scene


def _blocks(drawn: Drawn) -> list[ScheduleBlock]:
    """A plan's tables and notes, for a sheet it shares."""
    notes = tuple(n for n in drawn.notes if n)
    return [*drawn.tables, *([NoteBlock(drawn.title, notes)] if notes else [])]


def _composed(trade: Trade, house, level, storey: str, view: StoreyView, views, paper) -> Scene:
    held = view_scale()
    if held is not None:
        c, drawn = _drawn(trade, house, level, storey, held[0], view)
        return _alone(trade, storey, held, paper, c, drawn,
                      _insets(trade, house, level, storey, held, paper))
    _vx, _vy, vw, vh = viewport_box(paper)
    vh -= CAPTION_IN
    spot = spot_of(view.id)
    rungs = [rung for rung in spot.rungs(ARCH_SCALES) if rung[0] <= LARGEST]
    bare = None
    for beside in (_TABLES_IN, _LEAST_TABLES_IN, 0.0):
        for rung in rungs:
            if not all(_could_fit(level, storey, rung[0], v, vw - beside, vh) for v in views):
                continue
            # Every sheet of a storey takes the scale they all fit at.
            fitted = {}
            for each in (view, *(v for v in views if v.id != view.id)):
                c, drawn = drawn_once((trade.family, storey, rung, each), partial(
                    _drawn, trade, house, level, storey, rung[0], each))
                w, h = _size(c)
                if w > vw - beside or h > vh:
                    break
                fitted[each.id] = (c, drawn)
            if len(fitted) == len(views):
                key = storey_key(house, storey, view) if view.beyond_view else None
                insets = drawn_once((trade.family, storey, rung, "insets"), partial(
                    _insets, trade, house, level, storey, rung, paper))
                scene = compose(f"{trade.family}-{storey}", rung, paper, *fitted[view.id], key,
                                insets, spot, _enlarge(trade, house, level, storey))
                if scene is not None:
                    return scene
                bare = bare or (rung, *fitted[view.id], key)
    if bare is not None:
        name = f"{trade.family}-{storey}"
        report(_LOG, "lost", "the inset past the match line", "no room beside the plan",
               "%s: no room for its inset", name)
        return compose(name, bare[0], paper, *bare[1:], spot=spot)
    raise ValueError(f"no scale holds the {trade.family} plan of {storey!r}")


def _insets(trade: Trade, house, level, storey: str, rung, paper) -> list[tuple[Canvas, Drawn]]:
    """The lone side's plan at ``rung``, whole and then cropped closer; none for no lone side."""
    lone = lone_side(level, storey, paper, trade)
    if lone is None:
        return []
    whole, _all = _drawn(trade, house, level, storey, rung[0], lone)
    side = whole.bounds()
    at = next(at[0] for (half, *_n), at in sides_of(level, storey, paper, trade)
              if half == lone.half)
    out = []
    for window in inset.windows(side or (*at, *at), at):
        c, drawn = _drawn(trade, house, level, storey, rung[0], None, window)
        inset.captioned(c, f"{lone.name}, {way(lone)} OF THE MATCH LINE", f"SCALE {rung[1]}")
        out.append((c, drawn))
    return out


def _enlarge(trade: Trade, house, level, storey: str):
    """The crowded ground of a storey, and how to draw it at a scale."""
    if trade.crowded is None or not (grounds := trade.crowded(house, level, storey)):
        return None
    return grounds, lambda ground, scale: drawn_once(
        (trade.family, storey, scale, ground), lambda: _drawn(
            trade, house, level, storey, scale, None, ground)[0])


def _could_fit(level, storey: str, scale: float, view: StoreyView, vw: float, vh: float) -> bool:
    """Whether the walls alone would: a cheap no."""
    walls = [w for w in house_walls(level, storey) if on_side(level, storey, view, w)]
    faces = wall_face_bounds(walls)
    if faces is None:
        return True
    x0, x1, y0, y1 = (v / M_PER_IN * scale / 12.0 for v in faces)
    return x1 - x0 <= vw and y1 - y0 <= vh


def _size(c: Canvas) -> tuple[float, float]:
    bounds = c.bounds()
    if bounds is None:
        return (1.0, 1.0)
    return (bounds[2] - bounds[0]) / c.per, (bounds[3] - bounds[1]) / c.per


def _drawn(trade: Trade, house, level, storey: str, scale: float, view: StoreyView | None,
           crop: Box | None = None) -> tuple[Canvas, Drawn]:
    y, half = None, view.half if view is not None else ""
    if half:
        strip = match_height(level, storey)
        assert strip is not None
        y = cut_height(level, storey, strip)
    window = crop if y is None else (
        (-_FAR, -_FAR, _FAR, y) if half == "S" else (-_FAR, y, _FAR, _FAR))
    c = Canvas(scale, window)
    emit_context(c, level, storey, list(trade.points(level, storey)))
    if y is not None and view is not None and (view.beyond_view or lone_side(
            level, storey, current_paper(), trade) not in (None, view)):
        _match(c, house, level, storey, view, y)
    drawn = trade.draw(Plan(c, house, level, storey,
                            lambda: emit_room_names(c, level, storey), crop is not None))
    return c, drawn


def _match(c: Canvas, house, level, storey: str, view: StoreyView, y: float) -> None:
    walls = [w for w in cut_walls(level, storey) if on_side(level, storey, view, w)]
    faces = wall_face_bounds(walls) or (0.0, 0.0, 0.0, 0.0)
    where = view_index(house).where(view.beyond_view) if view.beyond_view else "INSET"
    side = "NORTH" if view.half == "S" else "SOUTH"
    out = {"W": faces[0] / M_PER_IN - 0.2 * c.per, "E": faces[1] / M_PER_IN + 0.2 * c.per}
    emit_match_line(c, y, Faces(faces, out=out), view.half == "S", (
        "MATCH LINE", f"{view.beyond}, {side}" + (f": SEE {where}" if where else "")))


def _alone(trade: Trade, storey: str, held, paper, c: Canvas, drawn: Drawn,
           insets: Sequence[tuple[Canvas, Drawn]] = ()) -> Scene:
    """A view placed among others, its key beside it: no more paper than it needs. Its tables
    and notes are the sheet's (``sheet_blocks``)."""
    b = c.bounds() or (0.0, 0.0, 1.0, 1.0)
    nodes = c.finished()
    if insets:      # beside the plan's foot
        extra, more = insets[0]
        drawn = inset.joined(drawn, more)
        nodes += inset.set_down(extra, (0.0, 0.0),
                                lambda _x, _y: (b[2] + _GAP_IN * c.per, b[1]))
        wide, high = (v * c.per for v in inset.size(extra))
        b = (b[0], b[1], b[2] + _GAP_IN * c.per + wide, max(b[3], b[1] + high))
    key, size = _key(held[0], (b[2] + _GAP_IN * c.per, b[3]), drawn.key)
    if drawn.key:
        b = (b[0], min(b[1], b[3] - size[1] * c.per), b[2] + (_GAP_IN + size[0]) * c.per, b[3])
    w, h = (b[2] - b[0]) / c.per, (b[3] - b[1]) / c.per
    frame = Frame(paper=paper, viewport=(0.0, 0.0, w, h), scale=held[0], scale_label=held[1],
                  center=((b[0] + b[2]) / 2.0, (b[1] + b[3]) / 2.0))
    return Scene(name=f"{trade.family}-{storey}", nodes=(*nodes, *key.finished()),
                 frame=frame)


def compose(name: str, rung, paper, c: Canvas, drawn: Drawn, key_plan,
            insets: Sequence[tuple[Canvas, Drawn]] = (), spot: Spot = NO_SPOT,
            enlarge=None) -> Scene | None:
    """The plan at its spot, or the top left; key, notes and tables in the paper beside it, and
    the first of ``insets`` that fits in what is left. ``None`` where none of them does."""
    vx, vy, vw, vh = viewport_box(paper)
    top, right, per = vy + vh, vx + vw, 12.0 / rung[0]
    arrow = (right - _ARROW_IN, top - _ARROW_IN, right, top + PAD_IN)
    bounds = c.bounds() or (0.0, 0.0, 1.0, 1.0)
    w, h = _size(c)
    beside = vw - w >= _LEAST_TABLES_IN
    left = vx if beside else vx + max(0.0, vw - w) / 2.0
    if left + w > arrow[0]:
        top -= _ARROW_IN
    if vw - w >= _ROOMY_IN:     # off the border, where the tables can spare it
        left += _INSET_IN
        top -= min(_INSET_IN, max(0.0, top - vy - h))
    left, top = landed(bounds, per, spot, left, top)
    beside = right - left - w >= _LEAST_TABLES_IN
    origin = (left, top - h)

    def model_at(x: float, y: float) -> tuple[float, float]:
        return bounds[0] + (x - origin[0]) * per, bounds[1] + (y - origin[1]) * per

    nodes: list[Any] = []
    corner = None
    if key_plan is not None:
        corner = key_plan.rect(paper)
        nodes += key_plan.nodes(model_at(corner[0], corner[3]), per)
    pieces, key_right = (), left + w
    taken: list = []
    if insets:
        drawn = inset.joined(drawn, insets[0][1])
    if beside:
        x0 = left + w + _GAP_IN
        key, size = _key(rung[0], model_at(x0, vy + vh), drawn.key)
        nodes += key.finished()
        key_right = x0 + size[0]
        avoid = tuple(r for r in (arrow, keep_out(paper), corner) if r is not None)
        pieces = _tables(name, drawn, paper,
                         (x0, content_box(paper)[1] + 0.1, right, vy + vh), size, avoid,
                         (vx + 0.1, vy + CAPTION_IN + 0.1, left + w, top - h - 0.3))
        taken = [(x0, vy + vh - size[1], x0 + size[0], vy + vh)]
    if insets or enlarge:
        taken = [(left, top - h, left + w, top), *taken, *(
            r for r in (arrow, keep_out(paper), corner) if r is not None), *(
            (p.x, p.bottom, p.x + p.laid.width, p.top) for p in pieces)]
    if insets:
        spots = ((i, inset.free_spot(inset.size(i), (vx, vy + CAPTION_IN, right, vy + vh), taken))
                 for i, _drawn_there in insets)
        found = next(((i, spot) for i, spot in spots if spot is not None), None)
        if found is None:
            return None
        nodes += inset.set_down(*found, model_at)
        taken.append((*found[1], *(a + b for a, b in zip(found[1], inset.size(found[0]),
                                                         strict=True))))
    if enlarge:
        c, larger = closeup.beside_plan(c, *enlarge, rung[0], (vx, vy + CAPTION_IN, right,
                                                               vy + vh), taken, model_at)
        nodes += larger
    cx, cy = model_at(vx + vw / 2.0, vy + vh / 2.0)
    frame = Frame(paper=paper, viewport=(vx, vy, vw, vh), center=(cx, cy), scale=rung[0],
                  scale_label=rung[1])
    return Scene(name=name, nodes=(*c.finished(), *nodes), frame=frame, paper_schedules=pieces,
                 plan_reach=reach_of(bounds, frame, key_right, pieces),
                 plan_stays=spot.origin is not None)


def _key(scale: float, at, rows: list[tuple[Glyph, str]]) -> tuple[Canvas, tuple[float, float]]:
    c = Canvas(scale)
    if not rows:
        return c, (0.0, 0.0)
    x, y, p = at[0], at[1], c.per
    c.text((x, y - 0.1 * p), "PLAN KEY", NAME, align="left")
    y -= 0.42 * p
    wide = 0.0
    for glyph, text in rows:
        glyph(c, (x + 0.28 * p, y))
        c.text((x + 0.68 * p, y), text, TAG, align="left")
        wide = max(wide, c.size(text, TAG)[0])
        y -= _ROW_IN * p
    return c, (0.68 + wide / p, (at[1] - y) / p)


def _tables(name: str, drawn: Drawn, paper, rect, keyed, avoid, below) -> tuple:
    """The notes under the key; beside them, or in ``below`` under the plan, the tables: as many,
    in order, as print whole."""
    from typehaus.emit.draw.schedules.paged_tables import Area, paginate

    x0, y0, x1, y1 = rect
    wide = max(_NOTES_IN, keyed[0]) if x1 - x0 > _NOTES_IN + _LEAST_TABLES_IN else x1 - x0
    notes = [NoteBlock(drawn.title, tuple(n for n in drawn.notes if n))]
    pages = paginate(notes, paper, (Area(x0, y0, x0 + wide, y1 - keyed[1] - 0.15, avoid),),
                     level=False)
    if len(pages) > 1:
        report(_LOG, "lost", ", ".join(("its notes", *(t.title for t in drawn.tables))),
               "no room beside the plan", "%s: no room for its notes", name)
        return ()
    foot = min((p.bottom for p in pages[0]), default=y1)
    beside = Area(x0 + wide + _GAP_IN, y0, x1, y1, avoid)
    if beside.x1 - beside.x0 < _LEAST_TABLES_IN:
        beside = Area(x0, y0, x1, foot - 0.3, avoid)
    areas = [beside]
    if below[2] - below[0] >= _LEAST_TABLES_IN and below[3] - below[1] >= _LEAST_UNDER_IN:
        areas.append(Area(*below, avoid))
    for count in range(len(drawn.tables), 0, -1):
        for area in areas:
            tables = paginate(drawn.tables[:count], paper, (area,), level=area is not beside)
            if len(tables) == 1 and tables[0]:
                if count < len(drawn.tables):
                    _no_room(name, drawn.tables[count:])
                return (*pages[0], *tables[0])
    if drawn.tables:
        _no_room(name, drawn.tables)
    return tuple(pages[0])


def _no_room(name: str, tables: list[ScheduleBlock]) -> None:
    titles = ", ".join(table.title for table in tables)
    report(_LOG, "lost", titles, "no room beside the plan", "%s: no room for %s", name, titles)


def swatch(layer: str, weight: float, linetype: str = "CONTINUOUS", *, half_in: float = 0.22,
           ) -> Glyph:
    """A key row's sample line."""

    def draw(c: Canvas, at) -> None:
        c.line([(at[0] - half_in * c.per, at[1]), (at[0] + half_in * c.per, at[1])], layer,
               weight, linetype=linetype, fixed=True)

    return draw


__all__ = ["Drawn", "Plan", "Trade", "compose", "enlarged_sheet", "swatch", "trade_sheet",
           "trade_views"]
