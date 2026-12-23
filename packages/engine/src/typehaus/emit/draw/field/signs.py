"""Where a field page leads: the strip's related sheets, and in a crew's packet the page's place
in it and what it refers to that the crew does not have."""

from __future__ import annotations

from collections.abc import Callable, Collection, Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING

from typehaus.emit.draw.paper import LEDGER
from typehaus.emit.draw.pdf_navigation import add_link
from typehaus.emit.draw.related_sheets import RelatedRow, related_rows
from typehaus.emit.draw.sheet_furniture import paper_axes
from typehaus.emit.draw.sheet_style import (
    BODY,
    BODY_FLOOR,
    BODY_HEAD,
    clip_text,
    text_kw,
    text_width,
)
from typehaus.emit.draw.title_cells import RELATED_GID

if TYPE_CHECKING:
    from typehaus.resolve.model import ResolvedModel

NOT_HERE = "Not in this packet:"
_STEP_IN = BODY_FLOOR.pt * 1.28 / 72.0


@dataclass(frozen=True)
class SignRoom:
    """What a page's own lines leave of the strip's first cell, and the end of its page line."""

    x: float
    top: float
    width: float
    foot: float
    page: tuple[float, float]   #: right end and base of the line over ``PAGE 2 OF 4``


@dataclass(frozen=True)
class InPacket:
    """One page of a crew's packet: ``sheets`` are those the crew has."""

    page: int
    pages: int
    sheets: Collection[str]
    absent: Sequence[str]       #: sheets the page's own lettering names that it does not have


def draw_signs(ax, model: ResolvedModel, room: SignRoom, number: str, label: str,
               packet: InPacket | None = None) -> None:
    """RELATED SHEETS, a line each, as many as there is room for; every number a link."""
    base = number.partition(".")[0]
    # The sheet's own other parts give way to the sheets that explain it.
    rows = sorted(related_rows(model, number), key=lambda row: all(
        other.partition(".")[0] == base for other in row.sheets))
    foot = room.foot + 0.06
    if packet is not None:
        right, y = room.page
        ax.text(right, y, f"Packet page {packet.page} of {packet.pages}", va="baseline",
                ha="right", **text_kw(BODY))
        rows = _held(rows, packet.sheets)
        if packet.absent:
            ax.text(room.x, foot, absent_line(packet.absent, room.width), va="baseline",
                    gid=RELATED_GID, **text_kw(BODY_FLOOR))
            foot += _STEP_IN
    _related(ax, room, foot, label, rows)


def _held(rows: Sequence[RelatedRow], sheets: Collection[str]) -> list[RelatedRow]:
    held = [RelatedRow(tuple(n for n in row.sheets if n in sheets), row.title) for row in rows]
    return [row for row in held if row.sheets]


def absent_line(numbers: Sequence[str], measure: float) -> str:
    """``Not in this packet: A-501, A-602 and 3 more``, as many as ``measure`` holds."""
    line = f"{NOT_HERE} {', '.join(numbers)}"
    shown = len(numbers)
    while shown > 1 and text_width(line, BODY_FLOOR) > measure:
        shown -= 1
        line = f"{NOT_HERE} {', '.join(numbers[:shown])} and {len(numbers) - shown} more"
    return line


def _related(ax, room: SignRoom, foot: float, label: str, rows: Sequence[RelatedRow]) -> None:
    y, measure = room.top, room.width
    lines = int((y - foot) / _STEP_IN)
    if not rows or lines < 2:
        return
    ax.text(room.x, y, "RELATED SHEETS", va="top", **text_kw(BODY_HEAD, fontsize=BODY_FLOOR.pt))
    for row in rows[:lines - 1]:
        y -= _STEP_IN
        at = room.x
        for number in row.sheets:
            wide = text_width(number, BODY_HEAD, BODY_FLOOR.pt)
            if at + wide > room.x + measure:
                break
            ax.text(at, y, number, va="top", gid=RELATED_GID,
                    **text_kw(BODY_HEAD, fontsize=BODY_FLOOR.pt))
            add_link(label, (at, y - _STEP_IN, at + wide, y), number)
            at += wide + 0.07
        if room.x + measure - at > 0.5:
            ax.text(at + 0.03, y, clip_text(row.title, room.x + measure - at - 0.03, BODY_FLOOR),
                    va="top", **text_kw(BODY_FLOOR))


def sign_page(pdf, model: ResolvedModel, room: SignRoom, number: str, label: str,
              packet: InPacket, more: Callable[..., None] | None = None) -> None:
    """The signs alone on a clear page, to lay over one drawn without them, and what
    ``more(axes)`` letters."""
    from matplotlib.figure import Figure

    fig = Figure(figsize=LEDGER)
    fig.patch.set_visible(False)
    ax = paper_axes(fig, LEDGER)
    draw_signs(ax, model, room, number, label, packet)
    if more is not None:
        more(ax)
    pdf.savefig(fig)
