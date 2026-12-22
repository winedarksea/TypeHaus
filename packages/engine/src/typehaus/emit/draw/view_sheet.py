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

from typehaus.checks.print_layout import PrintLayoutError
from typehaus.emit.draw.callouts import link_callouts
from typehaus.emit.draw.paper import NTS_LABEL
from typehaus.emit.draw.pdf_writer import _apply_text_scale, _close, _render_nodes
from typehaus.emit.draw.scene import Frame, Scene
from typehaus.emit.draw.scene_bounds import _scene_bounds
from typehaus.emit.draw.schedule_block import ScheduleBlock
from typehaus.emit.draw.schedules.paged_tables import (
    Area,
    Piece,
    draw_pieces,
    draw_plan_continues,
    paginate,
)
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

if TYPE_CHECKING:
    from typehaus.emit.draw.sheet_spec import SheetView

AS_NOTED = "AS NOTED"
_LABEL_ROOM_IN = 3.0     #: paper the labels may use past the drawing, given back if unused
_MIN_SCHEDULE_IN = 2.0   #: a shallower or narrower strip holds no schedule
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
                     blocks: Sequence[ScheduleBlock] = ()) -> None:
    """Compose ``views`` onto one sheet (a ``SheetSpec.page``) with their schedules, the
    ``blocks`` that fit; ``continues`` is the sheet they are on instead."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    size = current_paper()
    placed = _placed(views, model, size, number)
    x0, y0, x1, y1 = content_box(size)
    y0 += BAR_LANE_IN if continues else 0.0
    noted = any(item.scene.notes for item in placed)
    area = (x0, y0, x1 - (NOTES_W_IN + PAD_IN if noted else 0.0), y1)
    beside = _beside(placed, blocks, size) if blocks else None
    if beside:
        placed, rects, _pieces = beside
    else:
        rects = pack([item.cell for item in placed], area, keep_out(size))
    if rects is None:
        raise PrintLayoutError(_too_big(number, placed, area, size))
    fig = plt.figure(figsize=size)
    for item, rect in zip(placed, rects, strict=True):
        w, h = item.frame.viewport[2:]
        window = (rect[0] + (rect[2] - rect[0] - w) / 2.0, rect[3] - h, w, h)
        draw_cell(fig, item.scene, item.frame, window, size, number)
        draw_caption(fig, item.caption, rect[0], window[1] - PAD_IN, rect[2] - rect[0], size,
                     number)
        if item.view.north_arrow:
            _draw_north_arrow(fig, model, window, size)
        record_scale(SimpleNamespace(number=number), item.view, item.caption.scale_label)
    draw_notes(fig, dedupe_notes([(item.view.bubble, tuple(item.scene.notes))
                                  for item in placed if item.scene.notes]),
               area[2] + PAD_IN, y1 - PAD_IN, size, noun="VIEW")
    if beside:
        draw_pieces(fig, beside[2])
    if continues:
        draw_plan_continues(fig, size, continues)
    _draw_chrome(fig, model, number, title, sheet_scale(item.caption for item in placed), size)
    pdf.savefig(fig)
    _close(fig)


def _placed(views: Sequence[SheetView], model, size: Size, number: str) -> list[PlacedView]:
    placed = [_measured(view, model, size, number) for view in views]
    if len({item.caption.scale_label for item in placed}) == 1:  # one bar serves the sheet
        placed = [item if i == 0 else _without_bar(item) for i, item in enumerate(placed)]
    return placed


def schedules_fit(views: Sequence[SheetView], model, number: str,
                  blocks: Sequence[ScheduleBlock], size: Size) -> bool:
    """Whether the ``views`` in one row leave room on their sheet for all of ``blocks``."""
    return _beside(_placed(views, model, size, number), blocks, size) is not None


def _beside(placed: list[PlacedView], blocks: Sequence[ScheduleBlock],
            size: Size) -> tuple[list[PlacedView], list[Rect], list[Piece]] | None:
    """The views in a row at the top, with their places, and every schedule under them or at
    their right."""
    if any(item.scene.notes for item in placed):
        return None
    placed = _levelled(placed)
    x0, y0, x1, y1 = content_box(size)
    cells, stamp = [item.cell for item in placed], keep_out(size)
    deep = max(h for _w, h in cells)
    wide = sum(w for w, _h in cells) + GAP_IN * (len(cells) - 1)
    avoid = (stamp,) if stamp else ()
    for right, area in ((x1, Area(x0, y0, x1, y1 - deep - GAP_IN, avoid)),
                        (x0 + wide, Area(x0 + wide + GAP_IN, y0, x1, y1, avoid))):
        if min(area.x1 - area.x0, area.y1 - area.y0) < _MIN_SCHEDULE_IN:
            continue
        rects = pack(cells, (x0, y1 - deep, right, y1), stamp)
        pages = paginate(blocks, size, [area])
        if rects is not None and len(pages) == 1:
            return placed, rects, pages[0]
    return None


def _levelled(placed: list[PlacedView]) -> list[PlacedView]:
    """Plans at one scale stand at one height, so their walls and captions line up."""
    if len({item.frame.scale for item in placed}) > 1 or not all(
            item.view.north_arrow for item in placed):
        return placed
    per = 12.0 / placed[0].frame.scale
    spans = [(f.center[1] - f.viewport[3] * per / 2.0, f.center[1] + f.viewport[3] * per / 2.0)
             for f in (item.frame for item in placed)]
    low, high = min(s[0] for s in spans), max(s[1] for s in spans)
    return [replace(item, frame=item.frame.model_copy(update={
        "viewport": (*item.frame.viewport[:3], (high - low) / per),
        "center": (item.frame.center[0], (low + high) / 2.0)})) for item in placed]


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
        built = view.scene(model)
        scene = without_titles(built, view.scene_titles)
        frame = scene.frame if len(scene.nodes) == len(built.nodes) else None
        if frame is None:
            frame = frame_for_scene(scene, size)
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
    scene = view.scene(model)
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
            logging.getLogger(__name__).warning("view %s covers the review-stamp space",
                                                scene.name)
        frame = placed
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
