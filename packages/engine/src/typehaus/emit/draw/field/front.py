"""The cover and the legend on 11x17: the two sheets that are no flow of views."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from typing import TYPE_CHECKING

from typehaus.emit.draw.paper import LEDGER
from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleBlock, ScheduleTable
from typehaus.emit.draw.schedules.cover import _seal_lines, maker_note, seal_note
from typehaus.emit.draw.schedules.cover_data import Row
from typehaus.emit.draw.sheet_geometry import content_box

if TYPE_CHECKING:
    from typehaus.emit.draw.cover_sheets import CoverPlan
    from typehaus.resolve.model import ResolvedModel

INDEX_TITLE = "Sheet index"
_COLUMNS = 2
_GUTTER_IN = 0.45
_BLOCK_IN = 0.40


def index_block(rows: Sequence[tuple[str, str, str]]) -> ScheduleTable:
    """``(sheet, title, page of this PDF)``."""
    return ScheduleTable(INDEX_TITLE, ("Sheet", "Title", "PDF page"), tuple(rows))


def cover_blocks(plan: CoverPlan) -> list[ScheduleBlock]:
    """The cover's data and open items. Its elevation is on the elevation sheets."""
    out: list[ScheduleBlock] = [
        ScheduleTable(title, ("", ""), tuple(
            (row.label, row.value) for row in rows))
        for title, rows in plan.blocks if rows]
    items = plan.items
    seal = [f"{i}. {name}" for i, name in enumerate(items.to_seal, start=1)]
    if seal:
        seal.append(seal_note(plan))
    out.append(NoteBlock("Engineering not yet sealed", tuple(seal or ["None."]),
                         numbered=False))
    first = len(items.to_seal) + 1
    if items.maker or plan.trusses:
        maker = [f"Roof trusses: {plan.trusses}" if plan.trusses else "Roof trusses",
                 *(f"{i}. {name}" for i, name in enumerate(items.maker, start=first)),
                 maker_note(plan)]
        out.append(NoteBlock("Truss maker's design, not yet submitted", tuple(maker),
                             numbered=False))
    other = [*(f"• Code item with no passing answer: {name}" for name in items.unresolved),
             *(f"• {name}" for name in items.other)]
    out.append(NoteBlock("Other open items", tuple(other or ["None."]), numbered=False))
    out.append(NoteBlock("Issue status", tuple(_seal_lines(plan)), numbered=False))
    out.append(NoteBlock("Survey status", plan.survey, numbered=False))
    return out


def legend_columns(model: ResolvedModel) -> list[list[tuple[Callable, float]]]:
    """G-003's drawn marks as columns, two to a page: ``(draw(page, x, top, width), height)``."""
    from matplotlib.figure import Figure

    from typehaus.emit.draw.schedules.legend import _foundation, _marks, _Page
    from typehaus.emit.draw.view_index import view_index

    x0, y0, x1, y1 = content_box(LEDGER)
    width = (x1 - x0 - _GUTTER_IN * (_COLUMNS - 1)) / _COLUMNS

    def of(title: str, marks: list) -> Callable:
        return lambda page, x, top, wide: page.block(title, marks, x, top, wide)

    groups = [of(title, marks) for title, marks in _marks(model)]
    groups.append(lambda page, x, top, _wide: page.plan_key(x, top))
    if view_index(model).cite("foundation.plan"):
        groups.append(of("FOUNDATION PLAN MARKS", _foundation(model)))
    groups.append(lambda page, x, top, wide: page.lines(x, top, wide))
    columns: list[list[tuple[Callable, float]]] = []
    left = 0.0
    for draw in groups:
        deep = -draw(_Page(Figure(figsize=LEDGER), model, LEDGER), 0.0, 0.0, width)
        if deep > left or not columns:
            columns.append([])
            left = y1 - y0
        columns[-1].append((draw, deep))
        left -= deep + _BLOCK_IN
    return columns


def draw_legend(fig, model: ResolvedModel, columns: Sequence[list[tuple[Callable, float]]],
                ) -> None:
    from typehaus.emit.draw.schedules.legend import _Page

    x0, _y0, x1, y1 = content_box(LEDGER)
    width = (x1 - x0 - _GUTTER_IN * (_COLUMNS - 1)) / _COLUMNS
    page = _Page(fig, model, LEDGER)
    for i, column in enumerate(columns):
        top = y1
        for draw, _deep in column:
            top = draw(page, x0 + i * (width + _GUTTER_IN), top, width) - _BLOCK_IN
    page.finish()


__all__ = ["Row", "cover_blocks", "draw_legend", "index_block", "legend_columns"]
