"""G-001, the cover: whose house, what it looks like, where to look, what is still open.

The left half is the project: its name, what it is, and its street face standing on the ground
line. The right half is the sheets to open first beside the sheet index, then code and design
criteria, then the open items in three lists by who closes them, then how the issue and the
survey stand, side by side, beside the review-stamp space. ``cover_sheets`` plans the page while
the sheet list is built, ``cover_data`` says what the data blocks hold, and this module letters.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import TYPE_CHECKING

from typehaus.emit.draw.cover_elevation import draw_elevation
from typehaus.emit.draw.issue_status import OpenItems
from typehaus.emit.draw.open_item_register import count_line
from typehaus.emit.draw.open_items import item_number, register
from typehaus.emit.draw.pdf_navigation import add_link
from typehaus.emit.draw.reading_route import START_HERE
from typehaus.emit.draw.schedules.cover_data import UNDER_NAME, Row
from typehaus.emit.draw.schedules.cover_index import ROUTE_HEAD_PT, draw_index, draw_route
from typehaus.emit.draw.sheet_furniture import draw_foot_bar
from typehaus.emit.draw.sheet_geometry import Rect, content_box, keep_out
from typehaus.emit.draw.sheet_style import (
    BODY,
    BODY_HEAD,
    HEADING,
    INK,
    MUTED,
    OBJECT_PEN,
    PROJECT_NAME,
    VIEW_TITLE,
    WARNING,
    text_kw,
    text_width,
)
from typehaus.emit.draw.sheet_writer import schedule_sheet
from typehaus.emit.draw.title_block import Stack, issue_lines, print_date
from typehaus.emit.draw.typography import and_list

if TYPE_CHECKING:  # pragma: no cover — annotations only
    from typehaus.emit.draw.cover_sheets import CoverPlan
    from typehaus.resolve.model import ResolvedModel

NAME_PT = 84.0
INSET_IN = 0.20         #: the cover's own margin inside the content box
CAPTION_IN = 0.55       #: under the elevation: its caption and graphic scale
LEFT_SHARE = 0.57       #: the elevation's half
GUTTER_IN = 0.60
LEAD_SCALE = 1.2        #: the data under the name, over body lettering
LEAD_SHARES = (0.36, 0.38, 0.26)   #: its columns: project, building, floor area
BLOCK_AIR_IN = 0.40     #: least air between stacked blocks
HEADING_IN = 0.38       #: a block's rule and heading, to its first line
ROUTE_IN = 3.50         #: the START HERE column
ROUTE_GAP_IN = 0.45
LABEL_IN = 1.25         #: label column of a data block
MARK_IN = 0.30          #: a numbered item's hanging indent


@dataclass(frozen=True)
class CoverLayout:
    """The cover's blocks, paper inches."""

    lead: tuple[Rect, ...]    #: the data under the project's name
    elevation: Rect
    route: Rect
    index: Rect               #: all the index may use; the blocks under it rise to meet it
    data: tuple[Rect, ...]
    lists: tuple[Rect, ...]
    status: Rect
    survey: Rect

    def risen(self, index_in: float) -> CoverLayout:
        """The layout once the index is known to take ``index_in``: slack shared as air."""
        slack = max(0.0, self.index[3] - self.index[1] - index_in) / 3.0

        def up(rects: tuple[Rect, ...], by: float) -> tuple[Rect, ...]:
            return tuple((x0, y0 + by, x1, y1 + by) for x0, y0, x1, y1 in rects)

        return replace(self, data=up(self.data, slack * 2.0), lists=up(self.lists, slack))


def _letter_rows(ax, box: Rect, rows: list[Row], scale: float = 1.0) -> float:
    column = Stack(ax, box[0], box[3], box[2] - box[0], scale)
    for row in rows:
        if ax is not None:
            ax.text(box[0], column.y, row.label, va="top",
                    **text_kw(BODY, fontsize=BODY.pt * scale, color=MUTED))
        column.put(BODY, row.value, hanging=LABEL_IN * scale)
    return column.y


def numbered_items(names: tuple[str, ...], first: int | None) -> list[tuple[str, str]]:
    """``(mark, names)`` under the register's numbers, else counted from ``first``; those of
    one number run on in one entry. A name with neither has no mark."""
    listed: dict[tuple[str, int], list[str]] = {}
    for offset, name in enumerate(sorted(names, key=lambda name: item_number(name) or 0)):
        number = item_number(name) or (first and first + offset)
        listed.setdefault((f"{number}.", 0) if number else ("", offset), []).append(name)
    return [(mark, "; ".join(said)) for (mark, _), said in listed.items()]


def _letter_items(ax, column: Stack, names: tuple[str, ...], first: int | None,
                  red: tuple[str, ...] = ()) -> None:
    for mark, said in numbered_items(names, first):
        ink = WARNING if any(name in said for name in red) else INK
        if ax is not None:
            ax.text(column.x, column.y, mark or "–", va="top", **text_kw(BODY, color=ink))
        column.put(BODY, said, hanging=MARK_IN if first or register() else 0.16, gap=0.2, ink=ink)


def unresolved_line(names: tuple[str, ...]) -> str:
    """Over the code items with no passing answer: which of the numbers below they are."""
    numbers = sorted({n for name in names if (n := item_number(name))})
    return "Code items with no passing answer" + (f": {_runs(numbers)}" if numbers else "")


def _runs(numbers: list[int]) -> str:
    """``4 to 9, 12 and 14``."""
    spans: list[list[int]] = []
    for n in numbers:
        if spans and n == spans[-1][-1] + 1:
            spans[-1].append(n)
        else:
            spans.append([n])
    said = [part for span in spans for part in
            ([f"{span[0]} to {span[-1]}"] if len(span) > 2 else map(str, span))]
    return and_list(said)


def _seal_lines(plan: CoverPlan) -> list[str]:
    """The title block's engineering line, said in full where there is room for it."""
    waiting = len(plan.items.to_seal) + len(plan.items.maker)
    held = register()
    others = (sum(hold.permit for hold in held.holds) - waiting if held is not None
              else len(plan.items.unresolved) + len(plan.items.other))
    if not plan.engineering.startswith("ENGINEERING NOT SEALED"):
        return [plan.engineering.removesuffix("SEE G-001").rstrip(" ,-")]
    count = f"{waiting} ENGINEERING ITEM{'' if waiting == 1 else 'S'} OPEN"
    if others:
        count += f", {others} OTHER ITEM{'' if others == 1 else 'S'} OPEN"
    return ["NOT SEALED - ENGINEERING REVIEW PENDING", count]


def _status_block(ax, box: Rect, _items: OpenItems, plan: CoverPlan) -> float:
    column = Stack(ax, box[0], box[3], box[2] - box[0])
    purpose, notes = issue_lines()
    column.put(VIEW_TITLE, purpose, gap=0.2)
    for line in (*_seal_lines(plan), *(n for n in notes if n != plan.engineering)):
        column.put(HEADING, line, gap=0.2)
    column.y -= 0.06
    column.put(BODY, print_date(), gap=0.6)
    if plan.items.to_seal:
        column.put(BODY, seal_note(plan))
    return column.y


def _survey_block(ax, box: Rect, plan: CoverPlan) -> float:
    column = Stack(ax, box[0], box[3], box[2] - box[0])
    headline, note = plan.survey
    column.put(VIEW_TITLE, headline, gap=0.4)
    column.put(BODY, note)
    return column.y


def seal_note(plan: CoverPlan) -> str:
    where = f" Calculation results are on {plan.register}." if plan.register else ""
    return ("The engineering items listed above wait on a licensed engineer's seal. "
            f"{plan.items.seal_note}".rstrip() + where)


def _seal_list(ax, box: Rect, items: OpenItems, _plan: CoverPlan) -> float:
    column = Stack(ax, box[0], box[3], box[2] - box[0])
    if items.to_seal:
        _letter_items(ax, column, items.to_seal, 1, items.set_aside)
    else:
        column.put(BODY, "None.")
    return column.y


def _maker_list(ax, box: Rect, items: OpenItems, plan: CoverPlan) -> float:
    column = Stack(ax, box[0], box[3], box[2] - box[0])
    if not (items.maker or plan.trusses):
        column.put(BODY, "None.")
        return column.y
    for line in plan.trusses or ("Roof trusses",):
        column.put(BODY_HEAD, line)
    _letter_items(ax, column, items.maker, len(items.to_seal) + 1, items.set_aside)
    column.y -= 0.04
    column.put(BODY, maker_note(plan))
    return column.y


def maker_note(plan: CoverPlan) -> str:
    rule = f" ({plan.deferral_rule})" if plan.deferral_rule else ""
    return ("The truss maker's engineer is to design and seal these, with permanent bracing. "
            "They are not in this set. Submitting them after the permit needs the building "
            f"official's prior approval{rule}.")


def _other_list(ax, box: Rect, items: OpenItems, _plan: CoverPlan) -> float:
    column = Stack(ax, box[0], box[3], box[2] - box[0])
    if items.unresolved:   # one run of numbers: which are code items is said over it
        column.put(BODY_HEAD, unresolved_line(items.unresolved), ink=WARNING)
    _letter_items(ax, column, (*items.unresolved, *items.other), None, items.set_aside)
    if not (items.unresolved or items.other):
        column.put(BODY, "None.")
    if line := count_line():
        column.y -= 0.04
        column.put(BODY_HEAD, line)
    return column.y


#: (heading, lettering)
OPEN_LISTS = (("ENGINEERING NOT YET SEALED", _seal_list),
              ("TRUSS MAKER'S DESIGN, NOT YET SUBMITTED", _maker_list),
              ("SELECTED OPEN ITEMS", _other_list))


def cover_box(size: tuple[float, float]) -> Rect:
    x0, y0, x1, y1 = content_box(size)
    return x0 + INSET_IN, y0 + INSET_IN, x1 - INSET_IN, y1 - INSET_IN


def lay_out(size: tuple[float, float], blocks, plan: CoverPlan) -> CoverLayout:
    """Every block's box: the status, lists and data take their content, the index the rest."""
    x0, y0, x1, y1 = cover_box(size)
    split = x0 + (x1 - x0) * LEFT_SHARE
    right = split + GUTTER_IN

    def columns(left: float, end: float, shares: tuple[float, ...]) -> list[tuple[float, float]]:
        out, wide = [], end - left - GUTTER_IN * (len(shares) - 1)
        for share in shares:
            out.append((left, left + wide * share))
            left += wide * share + GUTTER_IN
        return out

    stamp = keep_out(size)
    status_x1 = stamp[0] - GUTTER_IN / 2 if stamp and stamp[0] - right > 4.0 else x1
    pair = columns(right, status_x1, (0.52, 0.48))
    depth = max(-_status_block(None, (pair[0][0], 0.0, pair[0][1], 0.0), plan.items, plan),
                -_survey_block(None, (pair[1][0], 0.0, pair[1][1], 0.0), plan))
    top = max(y0 + depth + HEADING_IN, stamp[3] if stamp else 0.0)
    status, survey = ((a, y0, b, top) for a, b in pair)

    def row(floor: float, where, depths: list[float]) -> tuple[Rect, ...]:
        return tuple((a, floor, b, floor + max(depths) + HEADING_IN) for a, b in where)

    thirds = columns(right, x1, (1 / 3, 1 / 3, 1 / 3))
    lists = row(top + BLOCK_AIR_IN, thirds, [
        -letter(None, (a, 0.0, b, 0.0), plan.items, plan)
        for (a, b), (_heading, letter) in zip(thirds, OPEN_LISTS, strict=True)])
    halves = columns(right, x1, (0.5, 0.5))
    data = row(lists[0][3] + BLOCK_AIR_IN, halves, [
        -_letter_rows(None, (a, 0.0, b, 0.0), rows)
        for (a, b), (_heading, rows) in zip(halves, blocks[UNDER_NAME:], strict=True)])
    floor = data[0][3] + BLOCK_AIR_IN
    middle = right + (ROUTE_IN if plan.route else -ROUTE_GAP_IN)
    under = y1 - _header(None, plan, (x0, y0, split, y1)) - BLOCK_AIR_IN
    leads = columns(x0, split, LEAD_SHARES)
    deep = max(-_letter_rows(None, (a, 0.0, b, 0.0), rows, LEAD_SCALE)
               for (a, b), (_heading, rows) in zip(leads, blocks[:UNDER_NAME], strict=True))
    lead = tuple((a, under - deep - HEADING_IN, b, under) for a, b in leads)
    return CoverLayout(
        lead=lead, elevation=(x0, y0 + CAPTION_IN, split, lead[0][1] - BLOCK_AIR_IN),
        route=(right, floor, middle, y1), index=(middle + ROUTE_GAP_IN, floor, x1, y1),
        data=data, lists=lists, status=status, survey=survey)


def _open_block(ax, box: Rect, heading: str, pt: float = HEADING.pt) -> Rect:
    """Rule and heading; what is left of ``box``."""
    x0, y0, x1, y1 = box
    ax.plot([x0, x1], [y1, y1], color=INK, linewidth=OBJECT_PEN)
    ax.text(x0, y1 - 0.09, heading, va="top", **text_kw(HEADING, fontsize=pt))
    return x0, y0, x1, y1 - HEADING_IN


def _write_cover(pdf, model: ResolvedModel, number: str, title: str, *,
                 plan: CoverPlan, page: int) -> None:
    """G-001 (``page`` 0) or a continuation G-001.n, which carries index alone.

    ``cover_sheets.plan_cover`` made every layout decision, so the index this letters is the
    one the page count was computed from.
    """
    with schedule_sheet(pdf, model, number, title, heading="") as fig:
        size = tuple(fig.get_size_inches())
        ax = fig.add_axes([0.0, 0.0, 1.0, 1.0], zorder=3)
        ax.set_xlim(0.0, size[0])
        ax.set_ylim(0.0, size[1])
        ax.axis("off")
        ax.patch.set_visible(False)
        box = cover_box(size)
        if page:
            inner = _open_block(ax, box, "SHEET INDEX, CONTINUED")
            draw_index(ax, number, plan.pages[page], x0=inner[0],
                       x1=inner[0] + plan.layout.index[2] - plan.layout.index[0], top=inner[3])
            return
        at = plan.layout
        _header(ax, plan, (box[0], box[1], at.elevation[2], box[3]))
        for rect, (heading, rows) in zip(at.lead, plan.blocks[:UNDER_NAME], strict=True):
            _letter_rows(ax, _open_block(ax, rect, heading), rows, LEAD_SCALE)
        if plan.facing:
            _elevation(fig, ax, model, number, at.elevation, plan)
        if plan.route:
            inner = _open_block(ax, at.route, START_HERE, ROUTE_HEAD_PT)
            draw_route(ax, number, plan.route, x0=inner[0], x1=inner[2], top=inner[3])
        inner = _open_block(ax, at.index, "SHEET INDEX")
        draw_index(ax, number, plan.pages[0], x0=inner[0], x1=inner[2], top=inner[3])
        for rect, (heading, rows) in zip(at.data, plan.blocks[UNDER_NAME:], strict=True):
            _letter_rows(ax, _open_block(ax, rect, heading), rows)
        for rect, (heading, letter) in zip(at.lists, OPEN_LISTS, strict=True):
            letter(ax, _open_block(ax, rect, heading), plan.items, plan)
        _status_block(ax, _open_block(ax, at.status, "ISSUE STATUS"), plan.items, plan)
        _survey_block(ax, _open_block(ax, at.survey, "SURVEY STATUS"), plan)


def _header(ax, plan: CoverPlan, box: Rect) -> float:
    """The project's name as large as the half allows, its address under it; how deep both go."""
    x0, _y0, x1, top = box
    pt = min(NAME_PT, (x1 - x0) / (text_width(plan.name, PROJECT_NAME, 1.0) or 1.0))
    deep = pt * 1.3 / 72.0
    if ax is not None:
        ax.text(x0, top, plan.name, va="top", **text_kw(PROJECT_NAME, fontsize=pt))
        ax.text(x0, top - deep, plan.address, va="top", **text_kw(VIEW_TITLE))
    return deep + (VIEW_TITLE.pt * 1.3 / 72.0 if plan.address else 0.0)


def _elevation(fig, ax, model: ResolvedModel, sheet: str, box: Rect, plan: CoverPlan) -> None:
    drawn = draw_elevation(fig, model, plan.facing, box)
    if drawn is None:
        return
    scale, ground = drawn
    y = ground - 0.22
    ax.text(box[0], y, plan.caption, va="top", **text_kw(BODY_HEAD))
    if plan.elevation_sheet:
        x = box[0] + text_width(plan.caption, BODY_HEAD) + 0.15
        see = f"See {plan.elevation_sheet}"
        ax.text(x, y, see, va="top", **text_kw(BODY))
        add_link(sheet, (x, y - 0.16, x + text_width(see, BODY), y),
                 plan.elevation_sheet.rpartition("/")[2])
    draw_foot_bar(ax, scale, right=box[2], y=y - 0.05)
