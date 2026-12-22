"""A derived detail series packed onto shared sheets: a 3 x 2 grid beside one notes column.

Each cell is framed for its own rect (``build_detail(cell=...)``), so it takes the largest
architectural scale that fits it, and is drawn into its own clipped axes. Under it, the
NCS title bubble: cell number, title, its own scale, and the section that calls it. The
sheet's scale is AS NOTED. Identical note blocks print once, under every cell they serve.

Print path only: ``haus render --view details`` and the UI keep the letter cards.
"""

from __future__ import annotations

import logging
import textwrap

from typehaus.emit.draw.callouts import DetailPage, bubble_radius_in, title_bubble_nodes
from typehaus.emit.draw.pdf_writer import _apply_text_scale, _close, _render_nodes
from typehaus.emit.draw.scene import Scene
from typehaus.emit.draw.sheet_geometry import (
    NOTES_W_IN,
    column_floor,
    keep_out,
    viewport_box,
)
from typehaus.emit.draw.stamp_clear import clear_of
from typehaus.emit.draw.title_block import _draw_chrome
from typehaus.emit.draw.typography import CHAR_ASPECT, NOTES_PT, ROOM_NAME_PT, wrap_columns_for
from typehaus.model.enums import ConditionKind

COLS, ROWS = 3, 2
AS_NOTED = "AS NOTED"
_GAP_IN = 0.25        #: air between neighbouring cells
_BUBBLE_IN = 0.75     #: the title-bubble lane under each cell
#: A bubble drawn in paper-inch axes: at 12" = 1'-0" a model inch IS a paper inch.
_PAPER_SCALE = 12.0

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
    from the top left, paper inches. The bubble lane sits under each rect."""
    view = viewport_box(size, notes_panel=True)
    x0, y0, w, h = view
    cw = (w - (COLS - 1) * _GAP_IN) / COLS
    ch = (h - (ROWS - 1) * _GAP_IN) / ROWS
    rects = [(x0 + col * (cw + _GAP_IN), y0 + (ROWS - 1 - row) * (ch + _GAP_IN) + _BUBBLE_IN,
              cw, ch - _BUBBLE_IN)
             for row in range(ROWS) for col in range(COLS)]
    return view, rects


def cell_size(size: tuple[float, float]) -> tuple[float, float]:
    """One cell's drawing ``(w, h)`` on ``size`` paper."""
    _view, rects = _grid(size)
    return rects[0][2], rects[0][3]


def write_detail_sheet(pdf, model, number: str, title: str, *, detail_page: DetailPage,
                       ) -> None:
    """Compose one shared detail sheet (a ``SheetSpec.page``)."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from typehaus.emit.draw.details import build_detail
    from typehaus.emit.draw.section_callouts import called_from
    from typehaus.emit.draw.sheet_spec import _derived_detail_title
    from typehaus.emit.draw.sheet_writer import current_paper

    size = current_paper()
    view, rects = _grid(size)
    cell = (rects[0][2], rects[0][3])
    calls = called_from(model)
    fig = plt.figure(figsize=size)
    notes: list[tuple[str, tuple[str, ...]]] = []
    bubbles: list = []
    for (cell_number, derived), rect in zip(detail_page.cells, rects, strict=False):
        scene, _findings = build_detail(model, derived, cell=cell)
        _draw_cell(fig, scene, rect, size)
        index = cell_number.rpartition(".")[2]
        label = _derived_detail_title(derived, model)
        scale = scene.frame.scale_label if scene.frame is not None else "N.T.S."
        radius = bubble_radius_in(_PAPER_SCALE)
        bubbles += title_bubble_nodes((rect[0] + radius, rect[1] - _BUBBLE_IN / 2.0), index,
                                      _fit(label, rect[2]), scale,
                                      sheet=calls.get(derived.key, ""), scale=_PAPER_SCALE)
        if scene.notes:
            notes.append((index, tuple(scene.notes)))
    _draw_paper_nodes(fig, bubbles, size)
    _draw_notes(fig, _dedupe(notes), view, size)
    _draw_chrome(fig, model, number, title, AS_NOTED, size)
    pdf.savefig(fig)
    _close(fig)


def _fit(label: str, width_in: float) -> str:
    """The title cut to its cell (``title_bubble_nodes`` letters it at ``ROOM_NAME_PT``)."""
    columns = max(12, int((width_in - 0.4) / (ROOM_NAME_PT * CHAR_ASPECT / 72.0)))
    return label if len(label) <= columns else label[:columns - 1] + "…"


def _draw_cell(fig, scene: Scene, rect, size) -> None:
    """One detail into its own clipped axes at its frame's true scale."""
    x, y, w, h = rect
    ax = fig.add_axes([x / size[0], y / size[1], w / size[0], h / size[1]])
    ax.axis("off")
    frame = scene.frame
    if frame is not None and scene.annotation_requests:
        from typehaus.emit.draw.annotation_scene import resolve_scene_annotations

        scene = resolve_scene_annotations(scene, frame)
    scene = scene.model_copy(update={"nodes": tuple(
        n for n in scene.nodes if getattr(n, "space", "model") == "model")})
    stamp = keep_out(size)
    if frame is not None and stamp is not None:
        placed, clear = clear_of(scene, frame.model_copy(update={"viewport": tuple(rect)}), stamp)
        if not clear:
            logging.getLogger(__name__).warning("detail %s covers the review-stamp space",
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
    for artist in ax.texts:
        artist.set_clip_on(True)
    _apply_text_scale(fig, ax, scaled)


def _draw_paper_nodes(fig, nodes: list, size) -> None:
    """Model-space nodes drawn in one full-sheet axes whose unit is the paper inch."""
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0], zorder=4)
    ax.axis("off")
    ax.patch.set_visible(False)
    scaled = _render_nodes(ax, Scene(name="detail-sheet-bubbles", nodes=tuple(nodes)))
    ax.set_xlim(0.0, size[0])
    ax.set_ylim(0.0, size[1])
    _apply_text_scale(fig, ax, scaled)


def _heading(line: str) -> bool:
    """``NOTES:`` / ``KEYED NOTES:`` — a card's own heads; the column prints its own."""
    return line.endswith(":") and line.upper() == line


def _dedupe(notes: list[tuple[str, tuple[str, ...]]]) -> list[tuple[list[str], list[str]]]:
    """Each note line once, under every cell that carries it.

    Six details in one family repeat most of a note file (the roof build-up on every
    partition-to-roof cut), so a block of six near-identical copies would not fit the
    column. Lines group by the cells they serve, in first-appearance order.
    """
    cells_of: dict[str, list[str]] = {}
    for index, block in notes:
        for raw in block:
            line = str(raw).strip()
            if line and not _heading(line) and index not in cells_of.setdefault(line, []):
                cells_of[line].append(index)
    groups: dict[tuple[str, ...], list[str]] = {}
    for line, cells in cells_of.items():
        groups.setdefault(tuple(cells), []).append(line)
    return [(list(cells), lines) for cells, lines in groups.items()]


def note_lines(blocks: list[tuple[list[str], list[str]]]) -> list[str]:
    """The notes column's lines: a ``DETAILS 1, 3`` head over each group."""
    columns = wrap_columns_for(NOTES_W_IN, NOTES_PT)
    lines: list[str] = []
    for cells, block in blocks:
        if lines:
            lines.append("")
        lines.append(("DETAIL " if len(cells) == 1 else "DETAILS ") + ", ".join(cells))
        for line in block:
            indent = "  " if line.startswith("• ") else "    " if line[:1] == "K" else ""
            lines.extend(textwrap.wrap(line, width=columns, subsequent_indent=indent))
    return lines


def _draw_notes(fig, blocks, view, size) -> None:
    """The sheet's notes column; raises rather than drop a line off the sheet."""
    lines = note_lines(blocks)
    if not lines:
        return
    x = (view[0] + view[2] + 0.10) / size[0]
    top = view[1] + view[3] - 0.10
    step = NOTES_PT * 1.5 / 72.0
    floor = column_floor(size, x * size[0], x * size[0] + NOTES_W_IN)
    if top - (len(lines) + 2) * step < floor:
        raise ValueError(f"detail sheet notes overflow: {len(lines)} lines in a column of "
                         f"{int((top - floor) / step) - 2}")
    fig.text(x, top / size[1], "NOTES", fontsize=NOTES_PT, family="monospace", va="top",
             weight="bold")
    y = top - 2.0 * step
    for line in lines:
        fig.text(x, y / size[1], line, fontsize=NOTES_PT, family="monospace", va="top")
        y -= step
