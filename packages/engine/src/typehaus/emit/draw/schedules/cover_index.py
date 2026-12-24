"""The cover's sheet index as pages: discipline groups, lettering steps, columns, pagination.

Layout only. ``cover_sheets`` decides the page count while the sheet list is built (the
continuation sheets G-001.1, G-001.2 … are index entries themselves), and :func:`draw_index`
letters exactly the :class:`IndexPage` it was planned with.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from typehaus.emit.draw.pdf_navigation import add_link, discipline
from typehaus.emit.draw.reading_route import Stop
from typehaus.emit.draw.sheet_style import (
    BODY,
    BODY_HEAD,
    CONTEXT_PEN,
    INK,
    MUTED,
    SCREEN,
    text_kw,
    text_width,
    wrap_text,
)

Entry = tuple[str, str]

#: (point size, line pitch in inches), largest first; the first that fits its page wins.
STEPS = ((12.0, 0.265), (11.0, 0.24), (10.0, 0.21), (9.0, 0.18))
MAX_COLUMNS = 2
COLUMN_GAP_IN = 0.45
NUMBER_GAP_IN = 0.18
#: START HERE: larger than the index beside it.
ROUTE_HEAD_PT, ROUTE_NUMBER_PT, ROUTE_TITLE_PT = 17.0, 14.0, 13.0
ROUTE_PITCH_IN, ROUTE_GROUP_IN, ROUTE_GROUP_AIR_IN = 0.29, 0.29, 0.15
ROUTE_TOP_IN = 0.08     #: under the larger START HERE heading
#: Air over a discipline heading that does not open a column, in lines.
GROUP_AIR = 0.7


@dataclass(frozen=True)
class IndexRow:
    """A discipline heading (``number`` empty) or one sheet, placed on its page."""

    number: str
    lines: tuple[str, ...]
    column: int
    line: float     #: lines below the page's first


@dataclass(frozen=True)
class IndexPage:
    """One page's slice of the index and the grid it letters in."""

    entries: tuple[Entry, ...]
    rows: tuple[IndexRow, ...]
    columns: int
    size_pt: float
    pitch: float
    field: float    #: width of the number field, inches

    @property
    def height_in(self) -> float:
        return max(row.line + len(row.lines) for row in self.rows) * self.pitch


def _place(entries: list[Entry], *, height_in: float, width_in: float, columns: int,
           size_pt: float, pitch: float, resumes: bool) -> IndexPage:
    """The leading ``entries`` that ``columns`` columns of ``height_in`` hold."""
    field = max(text_width(n, BODY_HEAD, size_pt) for n, _ in entries) + NUMBER_GAP_IN
    measure = (width_in - COLUMN_GAP_IN * (columns - 1)) / columns - field
    room = height_in / pitch
    rows: list[IndexRow] = []
    column, line, group, held = 0, 0.0, "", 0
    for number, title in entries:
        name = discipline(number)
        lines = tuple(wrap_text(title, measure, BODY, size_pt))
        heading = name != group
        air = GROUP_AIR if heading and line else 0.0
        if line + air + heading * 1.25 + len(lines) > room + 1e-6:
            column, line, air = column + 1, 0.0, 0.0
            if column == columns:
                break
            heading = True
        if heading:
            again = name == group or (resumes and not rows and held == 0)
            rows.append(IndexRow("", (name.upper() + (" (CONT.)" if again else ""),),
                                 column, line + air))
            line += air + 1.25
            group = name
        rows.append(IndexRow(number, lines, column, line))
        line += len(lines)
        held += 1
    return IndexPage(tuple(entries[:held]), tuple(rows), columns, size_pt, pitch, field)


def _balanced(entries: list[Entry], page: IndexPage, **grid) -> IndexPage:
    """``page`` re-laid on the shortest columns that still hold everything it holds."""
    low, high = page.pitch, grid["height_in"]
    while high - low > page.pitch / 2.0:
        middle = (low + high) / 2.0
        trial = _place(entries, **{**grid, "height_in": middle})
        low, high, page = ((low, middle, trial) if len(trial.entries) == len(entries)
                           else (middle, high, page))
    return page


def paginate(index: list[Entry], *, first_height_in: float, later_height_in: float,
             width_in: float) -> list[IndexPage]:
    """Every entry of ``index``, on as few pages as hold it.

    One page takes the largest lettering that fits it; past that the smallest step fills
    G-001 and its continuations.
    """
    entries = list(index)
    for size_pt, pitch in STEPS:
        grid = dict(width_in=width_in, columns=MAX_COLUMNS, size_pt=size_pt, pitch=pitch,
                    height_in=first_height_in, resumes=False)
        page = _place(entries, **grid)
        if len(page.entries) == len(entries):
            return [_balanced(entries, page, **grid)]
    pages: list[IndexPage] = []
    size_pt, pitch = STEPS[-1]
    while entries:
        resumes = bool(pages) and discipline(pages[-1].entries[-1][0]) == discipline(
            entries[0][0])
        page = _place(entries, height_in=later_height_in if pages else first_height_in,
                      width_in=width_in, columns=MAX_COLUMNS, size_pt=size_pt, pitch=pitch,
                      resumes=resumes)
        if not page.entries:
            raise RuntimeError("sheet index: an entry fits no page")
        pages.append(page)
        entries = entries[len(page.entries):]
    return pages


def _route(stops: Sequence[Stop], width_in: float):
    """``(number field, rows, height)``; a row is ``(depth, stop, lines)``, a group's heading
    one without a stop."""
    field = max((text_width(stop.number, BODY_HEAD, ROUTE_NUMBER_PT) for stop in stops),
                default=0.0) + NUMBER_GAP_IN
    rows: list[tuple[float, Stop | None, tuple[str, ...]]] = []
    depth, group = ROUTE_TOP_IN, ""
    for stop in stops:
        if stop.group != group:
            group = stop.group
            depth += ROUTE_GROUP_AIR_IN if rows else 0.0
            rows.append((depth, None, (group.upper(),)))
            depth += ROUTE_GROUP_IN
        lines = tuple(wrap_text(stop.title, width_in - field, BODY, ROUTE_TITLE_PT))
        rows.append((depth, stop, lines))
        depth += len(lines) * ROUTE_PITCH_IN
    return field, rows, depth


def route_height(stops: Sequence[Stop], width_in: float) -> float:
    return _route(stops, width_in)[2]


def draw_route(ax, sheet: str, stops: Sequence[Stop], *, x0: float, x1: float,
               top: float) -> None:
    """The route in reading order under its groups; every row opens its drawing."""
    field, rows, _height = _route(stops, x1 - x0)
    for depth, stop, lines in rows:
        y = top - depth
        if stop is None:
            ax.text(x0, y, lines[0], va="top", **text_kw(BODY_HEAD, color=MUTED))
            under = y - ROUTE_GROUP_IN + 0.06
            ax.plot([x0, x1], [under, under], color=SCREEN, linewidth=CONTEXT_PEN)
            continue
        ax.text(x0, y, stop.number, va="top", **text_kw(BODY_HEAD, fontsize=ROUTE_NUMBER_PT))
        for k, line in enumerate(lines):
            ax.text(x0 + field, y - k * ROUTE_PITCH_IN, line, va="top",
                    **text_kw(BODY, fontsize=ROUTE_TITLE_PT, color=INK))
        add_link(sheet, (x0, y - len(lines) * ROUTE_PITCH_IN, x1, y), stop.number, stop.bubble)


def draw_index(ax, sheet: str, page: IndexPage, *, x0: float, x1: float, top: float) -> None:
    """Letter ``page`` on ``ax`` (paper inches) under ``top``; every row opens its sheet."""
    step = (x1 - x0 + COLUMN_GAP_IN) / page.columns
    for row in page.rows:
        x, y = x0 + row.column * step, top - row.line * page.pitch
        if not row.number:
            ax.text(x, y, row.lines[0], va="top", **text_kw(BODY_HEAD, fontsize=page.size_pt))
            under = y - page.pitch * 1.02
            ax.plot([x, x + step - COLUMN_GAP_IN], [under, under], color=SCREEN,
                    linewidth=CONTEXT_PEN)
            continue
        ax.text(x, y, row.number, va="top", **text_kw(BODY_HEAD, fontsize=page.size_pt))
        for k, line in enumerate(row.lines):
            ax.text(x + page.field, y - k * page.pitch, line, va="top",
                    **text_kw(BODY, fontsize=page.size_pt, color=INK))
        add_link(sheet, (x, y - len(row.lines) * page.pitch, x + step - COLUMN_GAP_IN, y),
                 row.number)


