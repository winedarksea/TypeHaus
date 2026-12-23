"""A derived detail series packed onto shared sheets: a grid of cells beside one notes column.

Each cell is framed for its own rect (``build_detail(cell=...)``), so it takes the largest
architectural scale that fits it, and is drawn into its own clipped axes over its caption
(``view_caption``). Identical note blocks print once, under every cell they serve; where the
column will not hold them all, each detail's own notes print under its caption. A cell's
number is its view's bubble, so one a set leaves out leaves its place empty.

Print path only: ``haus render --view details`` and the UI keep the letter cards.
"""

from __future__ import annotations

import logging
from dataclasses import replace
from types import SimpleNamespace

from typehaus.emit.draw.detail_clipped import report_clipped
from typehaus.emit.draw.detail_components.opening_cover import cover_faults, with_cover_key
from typehaus.emit.draw.detail_grid import (
    CAPTION_LANE_IN,
    draw_own_notes,
    grid,
    need_of,
    notes_tall,
    own_notes,
    shape_for,
)
from typehaus.emit.draw.detail_lines import KEY as LINE_KEY
from typehaus.emit.draw.keyed_notes import one_numbering
from typehaus.emit.draw.paper import NTS_LABEL
from typehaus.emit.draw.print_report import hold_issues, on_view, report, with_issues
from typehaus.emit.draw.save_sheet import save_sheet
from typehaus.emit.draw.sheet_frame import current_paper
from typehaus.emit.draw.sheet_furniture import NOTE_STEP_IN
from typehaus.emit.draw.sheet_geometry import keep_out, overlaps
from typehaus.emit.draw.sheet_writer import record_scale, without_titles
from typehaus.emit.draw.title_block import _draw_chrome
from typehaus.emit.draw.view_caption import Caption, draw_caption
from typehaus.emit.draw.view_notes import (
    dedupe_notes,
    draw_notes,
    draw_notes_band,
    notes_band,
)
from typehaus.emit.draw.view_sheet import draw_cell, sheet_scale

_LOG = logging.getLogger(__name__)

_CAPTION_GAP_IN = 0.02


def _grid(size: tuple[float, float]) -> tuple[tuple, list[tuple[float, float, float, float]]]:
    """The full grid, whatever is on the page: a detail drawn off its sheet."""
    return grid(size)


def cell_size(size: tuple[float, float]) -> tuple[float, float]:
    """One cell's drawing ``(w, h)`` on ``size`` paper."""
    _view, rects = grid(size)
    return rects[0][2], rects[0][3]


def write_detail_sheet(pdf, model, number: str, title: str, *, views) -> None:
    """Compose one shared detail sheet (a ``SheetSpec.page``)."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from typehaus.emit.draw.section_callouts import called_from

    size = current_paper()
    calls = called_from(model)
    needs = {int(item.bubble) - 1: need_of(model, item.detail) for item in views}
    shape = shape_for(size, needs)
    view, rects = grid(size, shape=shape, needs=needs)
    built = _build(model, views, rects, size)
    left, top = view[0] + view[2] + 0.10, view[1] + view[3] - 0.10
    stamp = keep_out(size)
    across = min(view[2], stamp[0] - view[0]) if stamp is not None else view[2]
    under: dict[str, list[list[str]]] = {}
    over = notes_band(_blocks(views, built), left, top, size, across)
    if over:   # each detail's own notes go under it, and only the shared ones stay here
        under = {cells[0]: own_notes(lines, rects[int(cells[0]) - 1][2])
                 for cells, lines in _blocks(views, built)
                 if len(cells) == 1 and cells != KEY_HEAD}
        lower = {int(cell) - 1: notes_tall(columns) for cell, columns in under.items()}
        view, rects = grid(size, shape=shape, needs=needs, under=lower)
        built = _build(model, views, rects, size)
        over = notes_band(_blocks(views, built, under), left, top, size, across)
    if over:
        band = (max(len(column) for column in over) + 3) * NOTE_STEP_IN
        view, rects = grid(size, band, shape, needs, lower)
        built = _build(model, views, rects, size)
    fig = plt.figure(figsize=size)
    drawn = []
    scenes, _keyed = one_numbering([scene for scene, _rect in built])
    for item, scene, (_scene, clear) in zip(views, scenes, built, strict=True):
        rect = rects[int(item.bubble) - 1]
        frame = scene.frame
        with on_view(item.id):
            for mark, why in cover_faults(model, item.detail, scene):
                report(_LOG, "lost", f"{mark} frame depth", why, dimension_kind="opening")
            draw_cell(fig, without_titles(scene, item.scene_titles), frame, clear, size,
                      number)
            report_clipped(fig, scene)
        drawn.append((item, rect, scene, Caption(
            item.bubble, item.title, frame.scale_label if frame is not None else NTS_LABEL,
            frame.scale if frame is not None else None, calls.get(item.id, ""))))
    same = len({caption.scale_label for *_rest, caption in drawn}) == 1
    for i, (item, rect, _scene, caption) in enumerate(drawn):
        if same and i:
            caption = replace(caption, bar_scale=None)
        draw_caption(fig, caption, rect[0], rect[1] - _CAPTION_GAP_IN, rect[2], size, number,
                     over=rect[1] + rect[3])
        if item.bubble in under:
            draw_own_notes(fig, under[item.bubble], rect[0],
                           rect[1] - _CAPTION_GAP_IN - CAPTION_LANE_IN, size)
        record_scale(SimpleNamespace(number=number), item, caption.scale_label)
    draw_notes(fig, _blocks(views, built, under), left, top, size, continued=bool(over))
    if over:
        draw_notes_band(fig, over, view[0], view[1] + band - 0.05, size)
    _draw_chrome(fig, model, number, title, sheet_scale(c for *_rest, c in drawn), size)
    save_sheet(pdf, fig, number)


#: The heading of what each heavy line is: with the column's "DETAIL", "DETAIL LINES".
KEY_HEAD = ["LINES"]


def _blocks(views, built, under=()) -> list:
    """The column's notes: the keyed list, those of two details or more, each one's own
    unless it is ``under`` its drawing, and what the heavy lines are."""
    scenes, keyed = one_numbering([scene for scene, _rect in built])
    lines = [words for _tag, words in LINE_KEY]
    general = dedupe_notes([(item.bubble, tuple(n for n in scene.notes if n not in lines))
                            for item, scene in zip(views, scenes, strict=True) if scene.notes])
    general = [(cells, block) for cells, block in general
               if len(cells) > 1 or cells[0] not in under]
    drawn = [words for words in lines if any(words in scene.notes for scene in scenes)]
    return [*([([], keyed)] if keyed else []), *general,
            *([(KEY_HEAD, drawn)] if drawn else [])]


def _build(model, views, rects, size) -> list[tuple]:
    """Each view's scene and the part of its cell it is drawn in: all of it, or above or
    beside the review stamp's space, whichever keeps the larger scale."""
    from typehaus.emit.draw.annotation_scene import resolve_scene_annotations
    from typehaus.emit.draw.details import build_detail

    built = []
    for item in views:
        tried = []
        for rect in _clear_rects(rects[int(item.bubble) - 1], keep_out(size)):
            with hold_issues() as held:
                scene, _findings = build_detail(model, item.detail, cell=(rect[2], rect[3]))
            scene = with_issues(scene, held)
            if scene.frame is not None and scene.annotation_requests:
                scene = resolve_scene_annotations(scene, scene.frame)
            tried.append((with_cover_key(model, item.detail, scene), rect))
        built.append(max(tried, key=lambda pair: pair[0].frame.scale if pair[0].frame else 0.0))
    return built


def _clear_rects(rect, stamp) -> list[tuple]:
    x, y, w, h = rect
    if stamp is None or not overlaps((x, y, x + w, y + h), stamp):
        return [rect]
    right, foot = stamp[0] - 0.05, stamp[3] + 0.05
    return [(x, foot, w, y + h - foot), (x, y, right - x, h)]
