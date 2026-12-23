"""The front page of a trade packet: whose it is, what is in it, what else its sheets refer
to, and the open items that concern this crew. In the cover's look, on the set's own paper.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING

from typehaus.emit.draw.callouts import sheet_sort_key
from typehaus.emit.draw.issue_status import COVER, OpenItems
from typehaus.emit.draw.packet import FRONT, Citation, LeftOut
from typehaus.emit.draw.pdf_navigation import DISCIPLINES
from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleBlock, ScheduleTable
from typehaus.emit.draw.schedules.cover import GUTTER_IN, HEADING_IN, cover_box
from typehaus.emit.draw.schedules.cover_index import draw_index
from typehaus.emit.draw.schedules.cover_index import paginate as paginate_index
from typehaus.emit.draw.schedules.paged_tables import (
    Area,
    continuation_number,
    draw_continues,
    draw_pieces,
    paginate,
)
from typehaus.emit.draw.sheet_geometry import keep_out
from typehaus.emit.draw.sheet_style import (
    BODY,
    HEADING,
    INK,
    OBJECT_PEN,
    PROJECT_NAME,
    VIEW_TITLE,
    text_kw,
    text_width,
)
from typehaus.emit.draw.table_page import schedule_sheet
from typehaus.emit.draw.title_block import Stack, issue_lines, print_date

if TYPE_CHECKING:
    from typehaus.resolve.model import ResolvedModel
    from typehaus.takeoff.crews import Crew

_NAME_PT = 60.0
_NAME_LEAST_PT = 30.0
_LEFT_SHARE = 0.5
_CITED_ON = 4   #: sheets named in full before "and 3 more"


@dataclass(frozen=True)
class FrontPage:
    crew: Crew
    scope: tuple[str, ...]                 #: the trades in it, in words
    sheets: tuple[tuple[str, str], ...]
    cited: tuple[Citation, ...]
    indexes: tuple[str, ...]               #: numbers of the sheets that index the set
    items: OpenItems
    open_on: tuple[str, ...] = ()          #: sheets here that list open items of their own
    left_out: tuple[LeftOut, ...] = ()     #: drawings of the crew's own kind it goes without


def cited_block(page: FrontPage) -> ScheduleBlock:
    title = "REFERRED TO, NOT IN THIS PACKET"
    named = [(c, tuple(n for n in c.cited_on if n not in page.indexes)) for c in page.cited]
    out: dict[str, tuple[str, list[str]]] = {c.number: (c.title, [_some(on)])
                                             for c, on in named if on}
    for left in page.left_out:
        some = f"Drawing{'s' * (len(left.bubbles) > 1)} {', '.join(left.bubbles)}: "
        why = some + left.why[0].lower() + left.why[1:] if left.bubbles else left.why
        out.setdefault(left.number, (left.title, []))[1].append(why)
    rows = [(number, name, ". ".join(said))
            for number, (name, said) in sorted(out.items(), key=lambda row: _order(row[0]))]
    rest = [c.number for c, on in named if not on and c.number not in out]
    notes = ["Ask for these sheets from the full set before you rely on a reference to them."]
    if rest:
        notes.append(f"{' and '.join(page.indexes)} also names {', '.join(rest)}.")
    if not rows:
        return NoteBlock(title, ("The drawings in this packet refer to no other sheet.",
                                 *notes[1:]), numbered=False)
    heads = ("SHEET", "TITLE", "REFERRED TO ON" + (", OR WHY LEFT OUT" if page.left_out else ""))
    return ScheduleTable(title, heads, tuple(rows), tuple(notes))


def _order(number: str) -> tuple:
    """The set's: general, site, architectural, structure, then the trades."""
    return list(DISCIPLINES).index(number.partition("-")[0]), sheet_sort_key(number)


def _some(numbers: Sequence[str]) -> str:
    shown = ", ".join(numbers[:_CITED_ON])
    more = len(numbers) - _CITED_ON
    return f"{shown} and {more} more" if more > 0 else shown


def items_block(page: FrontPage) -> ScheduleBlock:
    """What is on hold for the crew, and the sheets that list more."""
    title, items = "ON HOLD: OPEN ITEMS FOR THIS CREW", page.items
    more = (f"Read the open items printed on {_and(page.open_on)} too.",) if page.open_on else ()
    rows = [*((name, "Engineer's seal") for name in items.to_seal),
            *((name, "Truss maker's sealed design") for name in items.maker),
            *((name, "An answer that meets the code") for name in items.unresolved),
            *((name, "Confirmation") for name in items.other)]
    if not rows:
        return NoteBlock(title, ("None for the whole crew.", *more) if more else ("None.",),
                         numbered=False)
    return ScheduleTable(title, ("NO.", "ITEM", "WAITS ON"),
                         tuple((str(n), *row) for n, row in enumerate(rows, 1)),
                         (*more,
                          f"The cover, {COVER}, lists the open items of the whole project."))


def _and(numbers: Sequence[str]) -> str:
    return " and ".join((", ".join(numbers[:-1]), numbers[-1])) if len(numbers) > 1 else numbers[0]


def write_front(pdf, model: ResolvedModel, page: FrontPage,
                size: tuple[float, float]) -> int:
    """The front page, and a continuation for tables that outgrow it; how many pages."""
    x0, y0, x1, y1 = cover_box(size)
    split = x0 + (x1 - x0) * _LEFT_SHARE
    stamp = keep_out(size)
    beside = Area(split + GUTTER_IN, y0 + HEADING_IN, x1, y1, (stamp,) if stamp else ())
    pages = paginate([cited_block(page), items_block(page)], size, [beside], level=False)
    title = f"Trade packet: {page.crew.title}"
    for number, pieces in enumerate(pages):
        name = continuation_number(FRONT, number)
        with schedule_sheet(pdf, model, name, title, heading="" if number == 0 else None) as fig:
            draw_pieces(fig, pieces)
            if number < len(pages) - 1:
                draw_continues(fig, size, continuation_number(FRONT, number + 1))
            if number == 0:
                _left(fig, page, (x0, y0 + HEADING_IN, split, y1), size)
    return len(pages)


def _left(fig, page: FrontPage, box, size: tuple[float, float]) -> None:
    x0, y0, x1, y1 = box
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0], zorder=3)
    ax.set_xlim(0.0, size[0])
    ax.set_ylim(0.0, size[1])
    ax.axis("off")
    ax.patch.set_visible(False)

    column = Stack(ax, x0, y1, x1 - x0)
    column.put(VIEW_TITLE, "TRADE PACKET", gap=0.5)
    name = page.crew.title
    fits = (x1 - x0) / (text_width(name, PROJECT_NAME, 1.0) or 1.0)
    column.scale = min(_NAME_PT, max(_NAME_LEAST_PT, fits)) / PROJECT_NAME.pt
    column.put(PROJECT_NAME, name, gap=0.0)
    column.scale = 1.0
    if page.scope and " + ".join(page.scope) != name:
        column.put(BODY, f"Trades: {', '.join(page.scope)}")
    if page.crew.note:
        column.put(BODY, page.crew.note)
    column.y -= 0.2
    purpose, notes = issue_lines()
    column.put(VIEW_TITLE, purpose, gap=0.2)
    for line in notes:
        column.put(HEADING, line, gap=0.2)
    column.put(BODY, print_date(), gap=0.6)
    column.put(BODY, "These sheets come from the full drawing set with their own numbers, marks "
                     "and title blocks. Nothing is redrawn. The cover lists the full set.")

    top = column.y - 0.3
    ax.plot([x0, x1], [top, top], color=INK, linewidth=OBJECT_PEN)
    ax.text(x0, top - 0.09, "SHEETS IN THIS PACKET", va="top", **text_kw(HEADING))
    top -= HEADING_IN
    (index, *more) = paginate_index(list(page.sheets), first_height_in=top - y0,
                                    later_height_in=top - y0, width_in=x1 - x0)
    if more:
        raise RuntimeError(f"packet {page.crew.key}: its sheet list outgrows the front page")
    draw_index(ax, FRONT, index, x0=x0, x1=x1, top=top)
