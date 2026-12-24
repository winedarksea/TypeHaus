"""The cover, the legend and a packet's heading on 11x17: what is no flow of views."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from typing import TYPE_CHECKING

from typehaus.emit.draw.open_item_register import count_line
from typehaus.emit.draw.paper import LEDGER
from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleBlock, ScheduleTable
from typehaus.emit.draw.schedules.cover import (
    _seal_lines,
    maker_note,
    numbered_items,
    seal_note,
    unresolved_line,
)
from typehaus.emit.draw.schedules.cover_data import Row
from typehaus.emit.draw.sheet_geometry import content_box
from typehaus.emit.draw.sheet_style import BODY, PROJECT_NAME, text_width
from typehaus.emit.draw.title_cells import Stack

if TYPE_CHECKING:
    from typehaus.emit.draw.cover_sheets import CoverPlan
    from typehaus.emit.draw.field.pages import FieldSheet
    from typehaus.resolve.model import ResolvedModel

INDEX_TITLE = "Sheet index"
PACKET_TITLE = "Sheets in this packet"
TASK_TITLE = "By task"
INDEX_TITLES = (INDEX_TITLE, PACKET_TITLE, TASK_TITLE)
_NAME_PT = 30.0
_COLUMNS = 2
_GUTTER_IN = 0.45
_BLOCK_IN = 0.40


def index_block(rows: Sequence[tuple[str, str, str]], title: str = INDEX_TITLE,
                pages: str = "PDF page") -> ScheduleTable:
    """``(sheet, title, page of this PDF)``."""
    return ScheduleTable(title, ("Sheet", "Title", pages), tuple(rows))


def task_block(tasks: Sequence[FieldSheet], first: int, pages: str) -> list[ScheduleTable]:
    """Each task, the marks it answers for and its page or pages; the first is on ``first``."""
    rows, at = [], first
    for task in tasks:
        last = at + len(task.pages) - 1
        rows.append((task.number, task.title, task.covers,
                     f"{at} to {last}" if last > at else str(at)))
        at = last + 1
    return [ScheduleTable(TASK_TITLE, ("Page", "What it covers", "Marks", pages), tuple(rows),
                          notes=("Cut from the numbered sheets, which govern.",))] if rows else []


def head_lines(ax, lines: Sequence[str], x: float, top: float, measure: float) -> float:
    """A packet front's heading, its first line the crew's name; how deep it is. Without
    ``ax`` it is only measured."""
    name, *rest = lines
    column = Stack(ax, x, top, measure)
    fits = measure / (text_width(name, PROJECT_NAME, 1.0) or 1.0)
    column.scale = min(_NAME_PT, max(PROJECT_NAME.pt, fits)) / PROJECT_NAME.pt
    column.put(PROJECT_NAME, name, gap=0.1)
    column.scale = 1.0
    for line in rest:
        column.put(BODY, line, gap=0.15)
    return top - column.y


def cover_blocks(plan: CoverPlan) -> list[ScheduleBlock]:
    """The cover's data and open items. Its elevation is on the elevation sheets."""
    out: list[ScheduleBlock] = [
        ScheduleTable(title, ("", ""), tuple(
            (row.label, row.value) for row in rows))
        for title, rows in plan.blocks if rows]
    items = plan.items

    def listed(names: tuple[str, ...], first: int | None) -> list[str]:
        return [f"{mark or '•'} {said}" for mark, said in numbered_items(names, first)]

    seal = listed(items.to_seal, 1)
    if seal:
        seal.append(seal_note(plan))
    out.append(NoteBlock("Engineering not yet sealed", tuple(seal or ["None."]),
                         numbered=False))
    if items.maker or plan.trusses:
        maker = [*(plan.trusses or ("Roof trusses",)),
                 *listed(items.maker, len(items.to_seal) + 1), maker_note(plan)]
        out.append(NoteBlock("Truss maker's design, not yet submitted", tuple(maker),
                             numbered=False))
    other = [*([unresolved_line(items.unresolved)] if items.unresolved else []),
             *listed((*items.unresolved, *items.other), None)] or ["None."]
    if line := count_line():
        other.append(line)
    out.append(NoteBlock("Selected open items", tuple(other), numbered=False))
    out.append(NoteBlock("Issue status", tuple(_seal_lines(plan)), numbered=False))
    out.append(NoteBlock("Survey status", plan.survey, numbered=False))
    return out


def legend_columns(model: ResolvedModel) -> list[list[tuple[Callable, float]]]:
    """G-003's drawn marks as columns, two to a page: ``(draw(page, x, top, width), height)``."""
    from matplotlib.figure import Figure

    from typehaus.emit.draw.schedules.legend import (
        MATERIALS,
        _foundation,
        _marks,
        _materials,
        _Page,
    )
    from typehaus.emit.draw.view_index import view_index

    x0, y0, x1, y1 = content_box(LEDGER)
    width = (x1 - x0 - _GUTTER_IN * (_COLUMNS - 1)) / _COLUMNS

    def deep_of(draw: Callable) -> float:
        return -draw(_Page(Figure(figsize=LEDGER), model, LEDGER), 0.0, 0.0, width)

    def of(title: str, marks: list) -> list[Callable]:
        """The group as one block, or as many as a page's height makes it."""
        def draw(page, x, top, wide):
            return page.block(title, marks, x, top, wide)

        if len(marks) < 2 or deep_of(draw) <= y1 - y0:
            return [draw]
        cut = next(n for n in range(len(marks) - 1, 0, -1) if n == 1 or deep_of(
            lambda page, x, top, wide, n=n: page.block(title, marks[:n], x, top, wide)) <= y1 - y0)
        more = title if title.endswith("(CONTINUED)") else f"{title} (CONTINUED)"
        return [*of(title, marks[:cut]), *of(more, marks[cut:])]

    groups = [draw for title, marks in _marks(model) for draw in of(title, marks)]
    groups.append(lambda page, x, top, _wide: page.plan_key(x, top))
    if view_index(model).cite("foundation.plan"):
        groups += of("FOUNDATION PLAN MARKS", _foundation(model))
    groups += of(MATERIALS, _materials(model))
    groups.append(lambda page, x, top, wide: page.lines(x, top, wide))
    columns: list[list[tuple[Callable, float]]] = []
    left = 0.0
    for draw in groups:
        deep = deep_of(draw)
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


__all__ = ["Row", "cover_blocks", "draw_legend", "head_lines", "index_block", "legend_columns",
           "task_block"]
