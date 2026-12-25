"""What one sheet says, off its views: drawings at the sheet's scale, tables, notes.

Everything is built as the 24x36 sheet builds it (call this under its paper, its review stamp
and its reference index); only the framing is the field pages' own.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator, Sequence
from contextlib import suppress
from dataclasses import dataclass, replace
from functools import partial
from typing import Any

from shapely import box

from typehaus.emit.draw.detail_sheet import write_detail_sheet
from typehaus.emit.draw.field.drawing import Drawing
from typehaus.emit.draw.keyed_notes import one_numbering
from typehaus.emit.draw.open_items import one_list
from typehaus.emit.draw.paper import ARCH_SCALES, NTS_LABEL
from typehaus.emit.draw.plan_enlarged_sheet import tables_apart
from typehaus.emit.draw.print_report import built_scene, emit, on_view
from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleBlock
from typehaus.emit.draw.schedule_plan_sheet import SchedulePlan, shared_blocks
from typehaus.emit.draw.sheet_frame import current_paper, frame_for_scene, set_paper
from typehaus.emit.draw.sheet_spec import SheetSpec, SheetView
from typehaus.emit.draw.sheet_style import BODY_FLOOR
from typehaus.emit.draw.sheet_writer import without_titles
from typehaus.emit.draw.view_caption import Caption
from typehaus.emit.draw.view_index import view_index
from typehaus.emit.draw.view_sheet import PlacedView, _measured, _own_blocks, _placed
from typehaus.preferences.print_layout import PrintLayoutError
from typehaus.resolve.model import ResolvedModel

_ISLAND_IN = 0.30     #: air that parts one key from another
_LEAST_PT = BODY_FLOOR.pt - 0.01
_LESS_PAPER = (0.95, 0.9, 0.85, 0.8, 0.75, 0.7, 0.65, 0.6)


@dataclass(frozen=True)
class Content:
    drawings: tuple[Drawing, ...] = ()
    keys: tuple[Drawing, ...] = ()          #: the sheet's symbol key and key plan
    blocks: tuple[ScheduleBlock, ...] = ()
    keyed: tuple[str, ...] = ()             #: ``K1  text`` for the bubbles on the drawings
    tables_on: str = ""                     #: the sheet that prints this one's schedules
    #: A drawing one step down the ladder, or ``None`` where that would lose or shrink words.
    smaller: Callable[[Drawing], Drawing | None] = lambda _drawing: None
    #: A derived detail framed for a cell of its own, where the sheet's is too big for a page;
    #: with a third argument, that part of it (``detail_enlarged.head_and_sill``).
    refit: Callable[..., Drawing | None] = lambda _d, _cell, _part=None: None


def sheet_content(spec: SheetSpec, model: ResolvedModel) -> Content:
    with tables_apart() as apart:
        found = _content(spec, model)
    blocks = [block for each in apart.values() for block in each]
    notes = dict.fromkeys(line for b in blocks if isinstance(b, NoteBlock) for line in b.notes)
    tables = [block for block in blocks if not isinstance(block, NoteBlock)]
    if notes:
        tables.append(NoteBlock("Enlarged plan notes", tuple(notes)))
    # A plan whose table came apart drew that table as its sheet's only "key".
    return replace(found, keys=() if apart else found.keys, blocks=(*found.blocks, *tables))


def _content(spec: SheetSpec, model: ResolvedModel) -> Content:
    views = tuple(view for view in spec.views if view.scene is not None)
    if getattr(spec.page, "func", None) is write_detail_sheet:
        return _details(spec, model)
    tables = one_list([v.blocks(model) for v in spec.views if v.blocks is not None])
    if len(views) == 1 and len(spec.views) == 1 and views[0].scale is None:
        return _alone(spec, views[0], model)
    if not views:
        return Content(blocks=tuple(tables))
    placed = _placed(views, model, current_paper(), spec.number)
    plans = tuple((v.title, v.scene) for v in views if isinstance(v.scene, SchedulePlan))
    blocks = [*(shared_blocks(plans, model) if plans else []), *_own_blocks(placed, model),
              *tables]
    scenes, keyed = one_numbering([item.scene for item in placed])
    drawings = [_drawing(replace(item, scene=scene))
                for item, scene in zip(placed, scenes, strict=True)]
    return Content(drawings=tuple(drawings), blocks=_distinct(blocks), keyed=tuple(keyed),
                   smaller=partial(_smaller, views, model, spec.number))


def _alone(spec: SheetSpec, view: SheetView, model: ResolvedModel) -> Content:
    """A drawing with a sheet to itself. Its tables are the ones that sheet laid out beside it;
    its key, what that sheet drew past the plan."""
    assert view.scene is not None
    paper = current_paper()
    own = without_titles(built_scene(view.scene, model), view.scene_titles)
    frame = own.frame or frame_for_scene(own, paper)
    if frame is None:
        return Content()
    own = own.model_copy(update={"frame": frame})
    after, keys = "", ()
    if frame.scale_label == NTS_LABEL or view.id.startswith("detail."):
        # As that sheet drew it: a wall section broken to fit, its levels beside it.
        drawing = _as_drawn(view, own, frame, model)
    else:
        drawing = _drawing(_measured(replace(view, scale=frame.scale_label), model, paper,
                                     spec.number))
        keys = _keys(own, drawing)
        _rest_of(own, drawing.scene, view.id)
    if isinstance(view.scene, SchedulePlan):
        blocks = view.scene.blocks(model)
        if view.scene.after is not None:
            found = view_index(model).ref(view.scene.after)
            after = found.sheet if found is not None else ""
    else:
        blocks = [piece.block for piece in own.paper_schedules]
    keyed = [str(n).strip() for n in drawing.scene.notes if _is_keyed(n)]
    return Content((drawing,), keys, _distinct(blocks), tuple(keyed), after,
                   smaller=partial(_smaller, (view,), model, spec.number))


def _rest_of(own, drawn, view_id: str) -> None:
    """The issues of the sheet's own scene past the plan's: its tables', which are these too."""
    said = {(found.kind, found.what) for found in drawn.print_issues}
    with on_view(view_id):
        for found in own.print_issues:
            if (found.kind, found.what) not in said:
                emit(found)


def _as_drawn(view: SheetView, scene, frame, model: ResolvedModel) -> Drawing:
    from typehaus.emit.draw.section_callouts import called_from

    return _drawing(PlacedView(view, scene, frame, Caption(
        view.bubble, view.title, frame.scale_label, frame.scale,
        called_from(model).get(view.id, ""))))


def _details(spec: SheetSpec, model: ResolvedModel) -> Content:
    from typehaus.emit.draw.detail_sheet import _build, _grid
    from typehaus.emit.draw.section_callouts import called_from

    size, calls = current_paper(), called_from(model)
    _view, cells = _grid(size)
    # Each is framed again for its page: a detail past the grid's last cell takes a like one.
    last = max(int(view.bubble) for view in spec.views)
    rects = [cells[i % len(cells)] for i in range(max(last, len(cells)))]
    built = [scene for scene, _rect in _build(model, spec.views, rects, size)]
    scenes, keyed = one_numbering(built)

    def drawing(view: SheetView, scene) -> Drawing:
        frame = scene.frame or frame_for_scene(scene, size)
        return _drawing(PlacedView(view, without_titles(scene, view.scene_titles), frame, Caption(
            view.bubble, view.title, frame.scale_label, frame.scale, calls.get(view.id, ""))))

    drawings = [drawing(view, scene) for view, scene in zip(spec.views, scenes, strict=True)]

    def refit(old: Drawing, cell: tuple[float, float], part=None) -> Drawing | None:
        at = next(i for i, view in enumerate(spec.views) if view.id == old.id)
        whole = {i: (0.0, 0.0, *cell) for i in range(len(rects))}
        if part is not None:   # numbered after the sheet's own, so their numbers hold
            view = replace(spec.views[at], detail=part)
            scene = _build(model, (view,), whole, size)[0][0]
            return drawing(view, one_numbering([*built, scene])[0][-1])
        scene = _build(model, (spec.views[at],), whole, size)[0][0]
        renumbered, _k = one_numbering([scene if i == at else s for i, s in enumerate(built)])
        return drawing(spec.views[at], renumbered[at])

    return Content(tuple(drawings), keyed=tuple(keyed), refit=refit)


def _drawing(item: PlacedView) -> Drawing:
    frame = item.frame
    w, h = (v * 6.0 / frame.scale for v in frame.viewport[2:])
    u, v = frame.center
    return Drawing(item.view.id, item.scene, frame, item.caption, item.view.north_arrow,
                   (u - w, v - h, u + w, v + h))


def _smaller(views: Sequence[SheetView], model: ResolvedModel, number: str,
             old: Drawing) -> Drawing | None:
    """``old`` redrawn one step smaller, where every word it letters still prints, at 9 pt or
    more. A sheet's keyed bubbles are numbered together, so a drawing with them stays."""
    if old.marks() and len(views) > 1:
        return None
    step = next(((s, label) for s, label in ARCH_SCALES if s < old.frame.scale - 1e-9), None)
    view = next(v for v in views if v.id == old.id)
    if step is None:
        return None
    for new in _redrawn(view, model, step, number):
        if (new.words() == old.words() and new.crowded() <= old.crowded()
                and new.smallest_pt() >= _LEAST_PT):
            return new
    return None


def _redrawn(view: SheetView, model: ResolvedModel, step: tuple[float, str],
             number: str) -> Iterator[Drawing]:
    """``view`` at ``step``; a detail then on less and less paper, which it fills at that scale
    with room or none for the levels beside it."""
    paper = current_paper()
    with suppress(PrintLayoutError), tables_apart():
        yield _drawing(_measured(replace(view, scale=step[1]), model, paper, number))
    if not view.id.startswith("detail.") or view.scene is None:
        return
    for share in _LESS_PAPER:
        with set_paper((paper[0] * share, paper[1] * share)):
            scene = without_titles(built_scene(view.scene, model), view.scene_titles)
        if scene.frame is not None and scene.frame.scale_label == step[1]:
            yield _as_drawn(view, scene, scene.frame, model)


def _keys(own, drawing: Drawing) -> tuple[Drawing, ...]:
    """The clusters the sheet drew clear of the plan: its symbol key, its key plan."""
    from typehaus.resolve.overlay import union_all

    assert drawing.box is not None and own.frame is not None
    whole = Drawing(drawing.id, own, own.frame)
    x0, y0, x1, y1 = (v * whole.per for v in drawing.box)
    plan = box(x0, y0, x1, y1).buffer(-0.05)
    bounds: dict[int, list] = {}
    for i, b in whole.inked:
        bounds.setdefault(i, []).append(box(*b))
    outside = {i: union_all(shapes) for i, shapes in bounds.items()
               if not any(plan.intersects(shape) for shape in shapes)}
    if not outside:
        return ()
    joined = union_all([shape.buffer(_ISLAND_IN / 2.0) for shape in outside.values()])
    said, found = set(drawing.words()), []
    for island in getattr(joined, "geoms", (joined,)):
        nodes = tuple(own.nodes[i] for i in sorted(outside) if island.intersects(outside[i]))
        if any(getattr(node, "name", "") == "level-marker" for node in nodes):
            continue   # the levels beside a section: its own scene labels its floors
        key = Drawing("key", own.model_copy(update={"nodes": nodes, "notes": ()}), own.frame)
        words = set(key.words())
        if words - said:
            found.append(key)
    return tuple(sorted(found, key=lambda key: -key.ink[3]))


def _is_keyed(note: object) -> bool:
    text = str(note).strip()
    return text[:1] == "K" and text[1:2].isdigit()


def _distinct(blocks: Sequence[Any]) -> tuple[ScheduleBlock, ...]:
    return tuple(dict.fromkeys(block for block in blocks if block is not None))
