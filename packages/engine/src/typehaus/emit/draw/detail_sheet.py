"""A derived detail series packed onto shared sheets: a 3 x 2 grid beside one notes column.

Each cell is framed for its own rect (``build_detail(cell=...)``), so it takes the largest
architectural scale that fits it, and is drawn into its own clipped axes over its caption
(``view_caption``). Identical note blocks print once, under every cell they serve. A cell's
number is its view's bubble, so one a set leaves out leaves its place empty.

Print path only: ``haus render --view details`` and the UI keep the letter cards.
"""

from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace

from typehaus.emit.draw.callouts import DetailPage
from typehaus.emit.draw.paper import NTS_LABEL
from typehaus.emit.draw.pdf_writer import _close
from typehaus.emit.draw.sheet_frame import current_paper
from typehaus.emit.draw.sheet_geometry import viewport_box
from typehaus.emit.draw.sheet_writer import record_scale, without_titles
from typehaus.emit.draw.title_block import _draw_chrome
from typehaus.emit.draw.view_caption import Caption, draw_caption
from typehaus.emit.draw.view_notes import dedupe_notes, draw_notes
from typehaus.emit.draw.view_sheet import draw_cell, sheet_scale
from typehaus.model.enums import ConditionKind

COLS, ROWS = 3, 2
_GAP_IN = 0.25        #: air between neighbouring cells
_CAPTION_IN = 0.75    #: the caption lane under each cell
_CAPTION_GAP_IN = 0.02

SERIES_TITLES = {
    ConditionKind.WALL_FOUNDATION: "Wall to foundation",
    ConditionKind.WALL_SLAB: "Wall at slab",
    ConditionKind.STOREY_STACK: "Storey stack",
    ConditionKind.STACK_WIDTH_CHANGE: "Stack width change",
    ConditionKind.ASSEMBLY_CHANGE: "Assembly jog",
    ConditionKind.OPENING_PERIMETER: "Opening perimeter",
    ConditionKind.WALL_ROOF: "Wall to roof",
    ConditionKind.ROOF_RIDGE: "Roof ridge",
}


def series_title(page: DetailPage, first: bool) -> str:
    """The sheet's title: its series, and ``(cont.)`` past the family's first sheet."""
    title = SERIES_TITLES.get(page.kind, page.kind.value.replace("_", " ").capitalize())
    return f"{title} details" + ("" if first else " (cont.)")


def _grid(size: tuple[float, float]) -> tuple[tuple, list[tuple[float, float, float, float]]]:
    """The sheet viewport (notes column carved off) and each cell's DRAWING rect, row-major
    from the top left, paper inches. The caption lane sits under each rect."""
    view = viewport_box(size, notes_panel=True)
    x0, y0, w, h = view
    cw = (w - (COLS - 1) * _GAP_IN) / COLS
    ch = (h - (ROWS - 1) * _GAP_IN) / ROWS
    rects = [(x0 + col * (cw + _GAP_IN), y0 + (ROWS - 1 - row) * (ch + _GAP_IN) + _CAPTION_IN,
              cw, ch - _CAPTION_IN)
             for row in range(ROWS) for col in range(COLS)]
    return view, rects


def cell_size(size: tuple[float, float]) -> tuple[float, float]:
    """One cell's drawing ``(w, h)`` on ``size`` paper."""
    _view, rects = _grid(size)
    return rects[0][2], rects[0][3]


def write_detail_sheet(pdf, model, number: str, title: str, *, views) -> None:
    """Compose one shared detail sheet (a ``SheetSpec.page``)."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from typehaus.emit.draw.details import build_detail
    from typehaus.emit.draw.section_callouts import called_from

    size = current_paper()
    view, rects = _grid(size)
    calls = called_from(model)
    fig = plt.figure(figsize=size)
    drawn = []
    for item in views:
        rect = rects[int(item.bubble) - 1]
        scene, _findings = build_detail(model, item.detail, cell=(rect[2], rect[3]))
        frame = scene.frame
        if frame is not None and scene.annotation_requests:
            from typehaus.emit.draw.annotation_scene import resolve_scene_annotations

            scene = resolve_scene_annotations(scene, frame)
        draw_cell(fig, without_titles(scene, item.scene_titles), frame, rect, size,
                  number)
        drawn.append((item, rect, scene, Caption(
            item.bubble, item.title, frame.scale_label if frame is not None else NTS_LABEL,
            frame.scale if frame is not None else None, calls.get(item.id, ""))))
    same = len({caption.scale_label for *_rest, caption in drawn}) == 1
    for i, (item, rect, _scene, caption) in enumerate(drawn):
        if same and i:
            caption = replace(caption, bar_scale=None)
        draw_caption(fig, caption, rect[0], rect[1] - _CAPTION_GAP_IN, rect[2], size, number)
        record_scale(SimpleNamespace(number=number), item, caption.scale_label)
    draw_notes(fig, dedupe_notes([(item.bubble, tuple(scene.notes))
                                  for item, _rect, scene, _caption in drawn if scene.notes]),
               view[0] + view[2] + 0.10, view[1] + view[3] - 0.10, size)
    _draw_chrome(fig, model, number, title, sheet_scale(c for *_rest, c in drawn), size)
    pdf.savefig(fig)
    _close(fig)
