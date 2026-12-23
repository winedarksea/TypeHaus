"""One field page onto the PDF, as ``pages`` laid it out."""

from __future__ import annotations

import logging
from collections.abc import Sequence

from typehaus.emit.draw.field.clear import corner, under_cell
from typehaus.emit.draw.field.drawing import Drawing
from typehaus.emit.draw.field.front import head_lines
from typehaus.emit.draw.field.overview import draw_tags, link_zones, whole_plan
from typehaus.emit.draw.field.pages import COLUMN_ROWS, FieldPage, FieldSheet
from typehaus.emit.draw.field.signs import SignRoom
from typehaus.emit.draw.field.strip import Strip, draw_match_lines, draw_strip
from typehaus.emit.draw.field.tiles import Tile
from typehaus.emit.draw.paper import LEDGER, NTS_LABEL
from typehaus.emit.draw.pdf_navigation import add_link, add_place
from typehaus.emit.draw.print_report import on_sheet, report_scene
from typehaus.emit.draw.save_sheet import save_sheet
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.schedules.paged_tables import Piece, draw_pieces
from typehaus.emit.draw.schedules.tables import head_height
from typehaus.emit.draw.sheet_furniture import NOTE_STEP_IN, paper_axes
from typehaus.emit.draw.sheet_geometry import NOTES_W_IN, PAD_IN, Rect, content_box
from typehaus.emit.draw.sheet_style import BODY, HEADING, text_kw
from typehaus.emit.draw.view_caption import Caption, draw_caption
from typehaus.emit.draw.view_sheet import draw_cell, sheet_scale

_LOG = logging.getLogger(__name__)


def draw_page(pdf, model, sheet: FieldSheet, index: int, home: str = "", *,
              signs: bool = True) -> SignRoom:
    """Page ``index`` of ``sheet`` onto ``pdf``; its number opens ``home``. Without ``signs``,
    their room is returned empty."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    page, label = sheet.pages[index], sheet.label(index)
    fig = plt.figure(figsize=LEDGER)
    strip = {"key": None, "scale_label": "", "bar_scale": None, "north": False}
    under: list[str] = []
    for drawing in ([d for d, _rect in page.drawings]
                    or ([page.part[0]] if page.part and page.part[2] == 0 else [])):
        with on_sheet(label, drawing.id):
            report_scene(_LOG, label, drawing.scene, drawing.frame, placed=False)
    for drawing, rect in page.drawings:
        at = under_cell(drawing, rect)
        _place(fig, drawing, drawing.ink, at, label)
        if drawing.caption is not None:
            draw_caption(fig, drawing.caption, rect[0], at[1] - PAD_IN, rect[2] - rect[0],
                         LEDGER, label)
            add_place(label, drawing.caption.bubble, rect, sheet.number)
        strip["north"] = strip["north"] or drawing.north
    if page.drawings:
        captions = [d.caption for d, _r in page.drawings if d.caption is not None]
        if page.named is not None:
            captions = [page.named]
            under += _names(page.named, sheet.title)
            add_place(label, page.named.bubble, content_box(LEDGER), sheet.number)
        scales = {d.frame.scale for d, _r in page.drawings}
        strip["scale_label"] = sheet_scale(captions) if captions else NTS_LABEL
        strip["bar_scale"] = scales.pop() if len(scales) == 1 else None
    if page.zones:
        link_zones(sheet, index)
        if signs:
            draw_tags(paper_axes(fig, LEDGER), sheet, index)
    if page.part is not None:
        drawing, tiles, here = page.part
        first = index - here
        _part(fig, page, drawing, tiles, here, label, lambda i: (
            f"{sheet.number}, PAGE {first + i + 1} OF {len(sheet.pages)}",
            sheet.label(first + i)))
        numbers = tuple(first + i + 1 for i in range(len(tiles)))
        strip.update(key=(drawing, tiles, numbers, here)
                     if len(tiles) > 1 or tiles[0].core != drawing.ink else None,
                     scale_label=drawing.frame.scale_label, bar_scale=drawing.frame.scale,
                     north=drawing.north)
        if drawing.caption is not None:
            under += _names(drawing.caption, sheet.title)
            add_place(label, drawing.caption.bubble, content_box(LEDGER), sheet.number)
    if page.key is not None:
        drawing, rects = page.key
        strip["key"] = (drawing, [Tile(r, r) for r in rects], "ABCDEFGH", None)
    if sheet.parents:
        under += [sheet.phase, "Site page. The numbered sheets govern: "
                  + ", ".join(sheet.parents)]
    for drawing, rect in page.keys:
        _place(fig, drawing, drawing.ink, (rect[0], rect[1]), label)
    if page.legend:
        from typehaus.emit.draw.field.front import draw_legend

        draw_legend(fig, model, page.legend)
    if page.heading:
        _heading(fig, page.heading)
    _tables(fig, page.pieces, label)
    if page.notes:
        _notes(fig, page.notes)
    if page.goes_on:
        under.append(f"Continues on page {index + 2} of {len(sheet.pages)}")
    where = sheet.table_pages
    keyed = next((i for i, p in enumerate(sheet.pages) if p.keys), index)
    if not where and keyed != index:
        under.append(f"Keys: page {keyed + 1} of {len(sheet.pages)}")
    if where and not (page.pieces or page.keys):
        under.append("Keys, notes and tables: page" + (
            f"s {where[0]} to {where[-1]}" if where[-1] > where[0] else f" {where[0]}")
            + f" of {len(sheet.pages)}")
    if sheet.tables_on:
        under.append(f"Schedules: {sheet.tables_on}")
    room = draw_strip(fig, model, Strip(
        project=str(getattr(model.plan.project, "name", "") or ""), label=label,
        number=sheet.number, also=f"with {', '.join(sheet.also)}" if sheet.also else "",
        at=f"PAGE {index + 1} OF {len(sheet.pages)}", title=sheet.title, under=tuple(under),
        whole=whole_plan(sheet, index),
        scale_note=f"Sheet {sheet.number} is at {page.scaled}" if page.scaled else "",
        **strip), LEDGER, home, signs=signs)   # type: ignore[arg-type]
    save_sheet(pdf, fig, label)
    return room


def _names(caption: Caption, title: str) -> list[str]:
    """What the strip says of a drawing with no caption under it."""
    named = [f"Drawing {caption.bubble}: {caption.title}"] if (
        caption.title.lower() != title.lower()) else []
    return named + ([f"Called from {caption.called_from}"] if caption.called_from else [])


def _part(fig, page: FieldPage, drawing: Drawing, tiles, here: int, label: str, name) -> None:
    """One tile and its match lines."""
    one = tiles[here]
    at = corner(one, bool(drawing.marks() and page.notes))
    _place(fig, drawing, one.window, at, label,
           [t.window for i, t in enumerate(tiles) if i != here])
    ax = paper_axes(fig, LEDGER)
    draw_match_lines(ax, one, tiles, at, label, name)
    ax.set_xlim(0.0, LEDGER[0])
    ax.set_ylim(0.0, LEDGER[1])


def _place(fig, drawing: Drawing, window: Rect, at: tuple[float, float], label: str,
           others: Sequence[Rect] = ()) -> None:
    """``window`` of ``drawing``'s plane with its lower left corner at ``at``."""
    from matplotlib.text import Annotation

    w, h = window[2] - window[0], window[3] - window[1]
    center = ((window[0] + window[2]) / 2.0 / drawing.per,
              (window[1] + window[3]) / 2.0 / drawing.per)
    draw_cell(fig, drawing.part(window, others), drawing.frame.model_copy(
        update={"center": center}), (*at, w, h), LEDGER, label)
    ax = fig.axes[-1]
    for text in ax.texts:   # an arrow with one end past the edge still shows the other
        if isinstance(text, Annotation) and text.arrow_patch is not None:
            text.set_annotation_clip(False)
            text.arrow_patch.set_clip_path(ax.patch)


def _tables(fig, pieces: Sequence[Piece], label: str) -> None:
    """The tables; a row of a sheet index opens its sheet."""
    from typehaus.emit.draw.field.front import INDEX_TITLES

    draw_pieces(fig, pieces)
    for piece in pieces:
        if not isinstance(piece.block, ScheduleTable) or piece.block.title not in INDEX_TITLES:
            continue
        y = piece.top - head_height(piece.laid)
        for row, laid in list(zip(piece.block.rows, piece.laid.rows,
                                  strict=False))[piece.start:piece.stop]:
            add_link(label, (piece.x, y - laid.height, piece.x + piece.laid.width, y),
                     row[0].split(",")[0])
            y -= laid.height


def _heading(fig, lines: Sequence[str]) -> None:
    x0, _y0, x1, y1 = content_box(LEDGER)
    head_lines(paper_axes(fig, LEDGER), lines, x0, y1, x1 - x0)


def _notes(fig, lines: Sequence[str]) -> None:
    _x0, _y0, x1, y1 = content_box(LEDGER)
    x, top = (x1 - NOTES_W_IN) / LEDGER[0], y1 - 0.05
    fig.text(x, top / LEDGER[1], "NOTES", va="top", **text_kw(HEADING))
    for row, line in enumerate(lines, start=COLUMN_ROWS):
        fig.text(x, (top - row * NOTE_STEP_IN) / LEDGER[1], line, va="top", **text_kw(BODY))
