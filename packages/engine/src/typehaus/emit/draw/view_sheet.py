"""A sheet of several views, each at its own true scale over its own caption.

A view is drawn at the scale the house asks for, else the one it takes on a sheet of its own.
Nothing here ever changes a scale to make a sheet work: views that do not fit stop the print
with their measured sizes.
"""

from __future__ import annotations

import logging
from collections.abc import Sequence
from dataclasses import dataclass, replace
from types import SimpleNamespace
from typing import TYPE_CHECKING

from typehaus.emit.draw.callouts import link_callouts
from typehaus.emit.draw.detail_clipped import report_clipped
from typehaus.emit.draw.dimension_rows import dimension_reserve
from typehaus.emit.draw.keyed_notes import one_numbering
from typehaus.emit.draw.paper import ARCH_SCALES, NTS_LABEL, scale_for_label
from typehaus.emit.draw.pdf_writer import _apply_text_scale, _render_nodes
from typehaus.emit.draw.print_report import built_scene, on_view, report, report_scene
from typehaus.emit.draw.save_sheet import save_sheet
from typehaus.emit.draw.scene import Frame, Scene
from typehaus.emit.draw.scene_bounds import _scene_bounds
from typehaus.emit.draw.schedule_block import ScheduleBlock
from typehaus.emit.draw.schedules.paged_tables import (
    Piece,
    draw_pieces,
    draw_plan_continues,
    paginate,
)
from typehaus.emit.draw.section_keys import block_lines
from typehaus.emit.draw.sheet_frame import current_paper, frame_for_scene, set_view_scale
from typehaus.emit.draw.sheet_furniture import _draw_north_arrow
from typehaus.emit.draw.sheet_geometry import (
    BAR_LANE_IN,
    NOTES_W_IN,
    PAD_IN,
    Rect,
    Size,
    content_box,
    keep_out,
)
from typehaus.emit.draw.sheet_writer import record_scale, without_titles
from typehaus.emit.draw.stamp_clear import clear_of
from typehaus.emit.draw.title_block import _draw_chrome
from typehaus.emit.draw.view_caption import Caption, draw_caption
from typehaus.emit.draw.view_notes import dedupe_notes, draw_notes
from typehaus.emit.draw.view_pack import GAP_IN, pack
from typehaus.emit.draw.view_tables import flow, place, shared_blocks
from typehaus.preferences.print_layout import PrintLayoutError

if TYPE_CHECKING:
    from typehaus.emit.draw.sheet_spec import SheetView

_LOG = logging.getLogger(__name__)

AS_NOTED = "AS NOTED"
_LABEL_ROOM_IN = 3.0     #: paper the labels may use past the drawing, given back if unused
_MAX_DROP_IN = 3.0       #: views of quite different levels just hang from the top
_MIN_CAPTION_W_IN = 5.5  #: a narrow view's cell is at least this wide, for its caption


@dataclass(frozen=True)
class PlacedView:
    """A view's scene in a frame just big enough for it, and its caption."""

    view: SheetView
    scene: Scene
    frame: Frame
    caption: Caption

    @property
    def cell(self) -> tuple[float, float]:
        w, h = self.frame.viewport[2:]
        w = max(w, _MIN_CAPTION_W_IN)
        return w, h + PAD_IN + self.caption.size(w)[1]


def write_view_sheet(pdf, model, number: str, title: str, *,
                     views: Sequence[SheetView], continues: str = "",
                     blocks: Sequence[ScheduleBlock] = (),
                     tables: Sequence[ScheduleBlock] = (), steps_down: str = "") -> None:
    """Compose ``views`` onto one sheet (a ``SheetSpec.page``) with their schedules, the
    ``blocks`` that fit; ``continues`` is the sheet they are on instead. ``tables`` are ones the
    house put on the sheet: as much as fits prints here, the rest on ``continues``.
    ``steps_down``: the engine grouped them, so they take a smaller scale rather than not fit,
    down to this one; smaller still only where the drawings alone do not fit, and reported."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    size = current_paper()
    placed = _placed(views, model, size, number)
    while steps_down and not _all_in(placed, model, size) and (
            fewer := smaller(views, steps_down)):
        views, placed = fewer, _placed(fewer, model, size, number)
    scenes, keyed = one_numbering([item.scene for item in placed])
    placed = [replace(item, scene=scene) for item, scene in zip(placed, scenes, strict=True)]
    own = () if blocks or tables else _own_blocks(placed, model)
    lettered = bool(keyed) or any(item.scene.notes for item in placed)
    area = _area(size, lettered, bool(continues or tables))
    found = _with_tables(placed, blocks or own, area, size)
    pieces: list[Piece] = []
    if tables:
        rects, pages = _flowed(placed, tables, area, size)
        pieces = pages[0]
    elif found:
        placed, rects, pieces = found
    else:
        if own:   # no room for tables: they are the sheet's notes
            placed = [replace(item, scene=item.scene.model_copy(update={
                "notes": item.scene.notes + block_lines(_own_blocks([item], model))}))
                      for item in placed]
            area = _area(size, True, bool(continues))
        rects = pack([item.cell for item in placed], area, keep_out(size))
    deepest = _deepest(placed)
    last = ARCH_SCALES[-1][1]
    if rects is None and steps_down and steps_down != last and (fewer := smaller(views, last)):
        report(_LOG, "note", title, f"drawn smaller than {steps_down}",
               "%s %s: drawn smaller than %s, the least it reads well at", number, title,
               steps_down)
        return write_view_sheet(pdf, model, number, title, views=fewer, continues=continues,
                                blocks=blocks, tables=tables, steps_down=last)
    if rects is None:
        raise PrintLayoutError(_too_big(number, placed, area, size))
    fig = plt.figure(figsize=size)
    for item, rect in zip(placed, rects, strict=True):
        w, h = item.frame.viewport[2:]
        # Beside tables a drawing hangs from its caption's left edge.
        inset = 0.0 if pieces else (rect[2] - rect[0] - w) / 2.0
        window = (rect[0] + inset, rect[3] - h, w, h)
        with on_view(item.view.id):
            draw_cell(fig, item.scene, item.frame, window, size, number)
            report_clipped(fig, item.scene)
        draw_caption(fig, item.caption, rect[0],
                     rect[1] + (deepest if pieces else item.caption.size(rect[2] - rect[0])[1]),
                     rect[2] - rect[0], size, number, over=rect[3])
        record_scale(SimpleNamespace(number=number), item.view, item.caption.scale_label)
    if any(item.view.north_arrow for item in placed):  # one serves the sheet
        _draw_north_arrow(fig, model, (area[0], area[1], area[2] - area[0], area[3] - area[1]),
                          size, max((item.scene.plan_turn for item in placed), key=abs))
    draw_pieces(fig, pieces)
    general = dedupe_notes([(item.view.bubble, tuple(item.scene.notes))
                            for item in placed if item.scene.notes])
    draw_notes(fig, [*([([], keyed)] if keyed else []), *general],
               area[2] + PAD_IN, area[3] - PAD_IN, size, noun="VIEW")
    if continues:
        draw_plan_continues(fig, size, continues)
    _draw_chrome(fig, model, number, title, sheet_scale(item.caption for item in placed), size)
    save_sheet(pdf, fig, number)


def _area(size: Size, notes: bool, lane: bool) -> Rect:
    """The sheet, less the notes' column and the lane that says where tables go on."""
    x0, y0, x1, y1 = content_box(size)
    return (x0, y0 + (BAR_LANE_IN if lane else 0.0),
            x1 - (NOTES_W_IN + PAD_IN if notes else 0.0), y1)


def _own_blocks(placed: Sequence[PlacedView], model) -> list[ScheduleBlock]:
    return shared_blocks(model, [(item.view.bubble, item.view.scene, item.frame.scale)
                                 for item in placed])


def flowed_tables(views: Sequence[SheetView], model, number: str,
                  blocks: Sequence[ScheduleBlock], size: Size,
                  ) -> tuple[list[ScheduleBlock], list[list[Piece]]]:
    """The tables of a sheet the house shares between drawings and tables, the drawings' own
    first, and their pages from that sheet on."""
    placed = _placed(views, model, size, number)
    scenes, keyed = one_numbering([item.scene for item in placed])
    tables = [*_own_blocks(placed, model), *blocks]
    lettered = bool(keyed) or any(scene.notes for scene in scenes)
    return tables, _flowed(placed, tables, _area(size, lettered, True), size)[1]


def _flowed(placed: Sequence[PlacedView], tables: Sequence[ScheduleBlock], area: Rect,
            size: Size) -> tuple[list[Rect] | None, list[list[Piece]]]:
    found = flow(_cells(placed), tables, area, size, _level_drops(placed))
    if found is not None:
        return found
    return pack([item.cell for item in placed], area, keep_out(size)), [
        [], *paginate(tables, size)]


def _placed(views: Sequence[SheetView], model, size: Size, number: str) -> list[PlacedView]:
    placed = [_measured(view, model, size, number) for view in views]
    if len({item.caption.scale_label for item in placed}) == 1:  # one bar serves the sheet
        placed = [item if i == 0 else _without_bar(item) for i, item in enumerate(placed)]
    return _levelled(placed)


def schedules_fit(views: Sequence[SheetView], model, number: str,
                  blocks: Sequence[ScheduleBlock], size: Size) -> bool:
    """Whether the ``views`` leave room on their sheet for all of ``blocks``."""
    placed = _placed(views, model, size, number)
    return not any(item.scene.notes for item in placed) and _with_tables(
        placed, blocks, content_box(size), size) is not None


def views_fit(views: Sequence[SheetView], model, number: str, size: Size) -> bool:
    """Whether ``views`` fit their sheet with the tables that go with them, if any, as tables."""
    return _all_in(_placed(views, model, size, number), model, size)


def smaller(views: Sequence[SheetView], least: str) -> tuple[SheetView, ...] | None:
    """``views`` with each one held to a scale a step down; ``None`` where one is at ``least``."""
    labels = [label for _scale, label in ARCH_SCALES]
    if any(view.scale in labels[labels.index(least):] for view in views):
        return None
    return tuple(replace(view, scale=labels[labels.index(view.scale) + 1])
                 if view.scale in labels else view for view in views)


def _all_in(placed: list[PlacedView], model, size: Size) -> bool:
    scenes, keyed = one_numbering([item.scene for item in placed])
    area = _area(size, bool(keyed) or any(scene.notes for scene in scenes), False)
    own = _own_blocks(placed, model)
    if own:
        return _with_tables(placed, own, area, size) is not None
    return pack([item.cell for item in placed], area, keep_out(size)) is not None


def _deepest(placed: Sequence[PlacedView]) -> float:
    return max(item.caption.size(item.cell[0])[1] for item in placed)


def _with_tables(placed: list[PlacedView], blocks: Sequence[ScheduleBlock], area: Rect,
                 size: Size) -> tuple[list[PlacedView], list[Rect], list[Piece]] | None:
    """The views' places and every table. Captions of a row stand on one line, so all take the
    deepest one's room."""
    if not blocks:
        return None
    found = place(_cells(placed), blocks, area, size, _level_drops(placed))
    return (placed, *found) if found else None


def _cells(placed: Sequence[PlacedView]) -> list[tuple[float, float]]:
    deepest = _deepest(placed)
    return [(item.cell[0], item.frame.viewport[3] + PAD_IN + deepest) for item in placed]


def _levelled(placed: list[PlacedView]) -> list[PlacedView]:
    """Plans at one scale stand at one height, so their walls and captions line up. Enlarged
    ones are cut from different parts of the house and have no wall in common."""
    if len({item.frame.scale for item in placed}) > 1 or not all(
            item.view.north_arrow and not item.view.id.startswith("enlarged.")
            for item in placed):
        return placed
    per = 12.0 / placed[0].frame.scale
    spans = [(f.center[1] - f.viewport[3] * per / 2.0, f.center[1] + f.viewport[3] * per / 2.0)
             for f in (item.frame for item in placed)]
    low, high = min(s[0] for s in spans), max(s[1] for s in spans)
    return [replace(item, frame=item.frame.model_copy(update={
        "viewport": (*item.frame.viewport[:3], (high - low) / per),
        "center": (item.frame.center[0], (low + high) / 2.0)})) for item in placed]


def _level_drops(placed: Sequence[PlacedView]) -> list[float] | None:
    """How far each upright view hangs below the top for their levels to line up."""
    # A derived detail is cut in its own frame; an authored one stands at the house's levels.
    if len({item.frame.scale for item in placed}) > 1 or not all(
            item.view.id.startswith(("elevation.", "section.", "detail."))
            and item.view.detail is None for item in placed):
        return None
    per = placed[0].frame.scale / 12.0
    tops = [item.frame.center[1] * per + item.frame.viewport[3] / 2.0 for item in placed]
    drops = [max(tops) - top for top in tops]
    return drops if max(drops) <= _MAX_DROP_IN else None


def sheet_scale(captions) -> str:
    """The title block's scale: the views' own when they agree, else AS NOTED."""
    labels = {caption.scale_label for caption in captions}
    return labels.pop() if len(labels) == 1 else AS_NOTED


def _without_bar(item: PlacedView) -> PlacedView:
    return replace(item, caption=replace(item.caption, bar_scale=None))


def _measured(view: SheetView, model, size: Size, number: str) -> PlacedView:
    """``view`` built at its scale, on no more paper than it needs."""
    label = view.scale or _own_scale(view, model, size)
    if label == NTS_LABEL:
        raise PrintLayoutError(f"{number}: {view.id} fits no standard scale on its own sheet; "
                               "give it a scale")
    assert view.scene is not None
    with set_view_scale(label):
        built = built_scene(view.scene, model)
        scene = without_titles(built, view.scene_titles)
        frame = scene.frame if len(scene.nodes) == len(built.nodes) else None
        if frame is None:
            scale = scale_for_label(label)
            frame = frame_for_scene(scene, size, reserve=dimension_reserve(
                scene, scale[0]) if scale else None)
    if frame is None:
        raise PrintLayoutError(f"{number}: {view.id} draws nothing in this house")
    if frame.scale_label != label:
        raise PrintLayoutError(f"{number}: {view.id} is drawn at {frame.scale_label} only, "
                               f"not {label}")
    scene, frame = _annotated(scene, frame)
    called = ""
    if view.id.startswith("detail."):
        from typehaus.emit.draw.section_callouts import called_from

        called = called_from(model).get(view.id, "")
    return PlacedView(view, scene, frame, Caption(view.bubble, view.title, label, frame.scale,
                                                  called))


def _own_scale(view: SheetView, model, size: Size) -> str:
    assert view.scene is not None
    scene = built_scene(view.scene, model)   # only measured: its issues go with it
    frame = scene.frame or frame_for_scene(scene, size)
    return frame.scale_label if frame is not None else NTS_LABEL


def _annotated(scene: Scene, frame: Frame) -> tuple[Scene, Frame]:
    """The scene's annotation laid out at its frame, which grows to hold it."""
    scene = scene.model_copy(update={"frame": frame})
    if not scene.annotation_requests:
        return scene, frame
    from typehaus.emit.draw.annotation_scene import resolve_scene_annotations

    before = {id(node) for node in scene.nodes}
    x, y, w, h = frame.viewport
    loose = frame.model_copy(update={"viewport": (x, y, w + _LABEL_ROOM_IN, h + _LABEL_ROOM_IN)})
    scene = resolve_scene_annotations(scene, loose)
    added = _scene_bounds(scene.model_copy(update={"nodes": tuple(
        n for n in scene.nodes if id(n) not in before
        and getattr(n, "space", "model") == "model")}))
    if added is None:
        return scene, frame
    per = frame.scale / 12.0
    cu, cz = frame.center
    u0, z0 = min(added[0], cu - w / per / 2), min(added[1], cz - h / per / 2)
    u1, z1 = max(added[2], cu + w / per / 2), max(added[3], cz + h / per / 2)
    frame = frame.model_copy(update={
        "viewport": (0.0, 0.0, (u1 - u0) * per, (z1 - z0) * per),
        "center": ((u0 + u1) / 2.0, (z0 + z1) / 2.0)})
    return scene.model_copy(update={"frame": frame}), frame


def _too_big(number: str, placed: list[PlacedView], area: Rect, size: Size) -> str:
    sizes = "; ".join(f"{item.view.id} at {item.caption.scale_label} needs "
                      f"{item.cell[0]:.1f} x {item.cell[1]:.1f} in" for item in placed)
    stamp = keep_out(size)
    less = (f", less {stamp[2] - stamp[0]:.1f} x {stamp[3] - stamp[1]:.1f} in kept for the "
            "review stamp" if stamp is not None else "")
    return (f"preferences.toml [[print.sheets]] {number}: its views do not fit: {sizes}; the "
            f"sheet has {area[2] - area[0]:.1f} x {area[3] - area[1]:.1f} in{less}, and "
            f"{GAP_IN:g} in goes between views. Move a view or give it a smaller scale")


def draw_cell(fig, scene: Scene, frame: Frame | None, rect, size: Size,
              number: str) -> None:
    """One drawing into its own clipped axes at its frame's true scale."""
    x, y, w, h = rect
    ax = fig.add_axes([x / size[0], y / size[1], w / size[0], h / size[1]])
    ax.axis("off")
    scene = scene.model_copy(update={"nodes": tuple(
        n for n in scene.nodes if getattr(n, "space", "model") == "model")})
    stamp = keep_out(size)
    if frame is not None and stamp is not None:
        placed, clear = clear_of(scene, frame.model_copy(update={"viewport": tuple(rect)}), stamp)
        if not clear:
            report(_LOG, "note", "the drawing", "covers the review-stamp space",
                   "view %s covers the review-stamp space", scene.name, crop=stamp)
        frame = placed
    report_scene(_LOG, number, scene, frame and frame.model_copy(update={
        "viewport": tuple(rect)}))
    scaled = _render_nodes(ax, scene)
    if frame is None:
        ax.set_aspect("equal")
        ax.autoscale_view()
    else:
        per_paper_in = 12.0 / frame.scale
        cu, cz = frame.center
        ax.set_xlim(cu - w * per_paper_in / 2.0, cu + w * per_paper_in / 2.0)
        ax.set_ylim(cz - h * per_paper_in / 2.0, cz + h * per_paper_in / 2.0)
        ax.set_aspect("equal", adjustable="box")
        link_callouts(number, scene.nodes, frame, rect)
    for artist in ax.texts:
        artist.set_clip_on(True)
    _apply_text_scale(fig, ax, scaled)
