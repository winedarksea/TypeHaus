"""The cells of the title strip, each as tall as its text and measured before it is drawn.

Every cell takes ``(left, right)`` and a height to start from. Those along the foot grow up from
theirs and return their top; those at the head grow down and return their foot.
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from itertools import combinations, pairwise
from typing import TYPE_CHECKING

from typehaus.emit.draw.pdf_navigation import add_link
from typehaus.emit.draw.sheet_style import (
    BODY_HEAD,
    DIMENSION_PEN,
    HEADING,
    INK,
    SCREEN,
    SEAL,
    SHEET_NUMBER,
    STRIP_CAPTION,
    STRIP_TEXT,
    STRIP_TITLE,
    TextRole,
    clip_text,
    text_kw,
    text_width,
    wrap_text,
)

if TYPE_CHECKING:
    from typehaus.emit.draw.related_sheets import RelatedRow
    from typehaus.emit.draw.title_block import SealBlock

PAD_IN = 0.14        #: lettering off a cell's rules
FACT_ROW_IN = 0.27
REV_ROW_IN = 0.36    #: a revision row somebody can write in
RELATED_ROW_IN = 0.60
_RELATED_GAP_IN = 0.16   #: between two sheet numbers on a line
SEAL_BOX_IN = 2.0    #: height of the stamp area; a Minnesota seal is under 2" across
_RELATED_PT = 14.0
_TITLE_LEAST_PT = 14.0
_TITLE_LINES = 3
#: Artist gid of a related sheet's number: a signpost, not a reference the drawing makes.
RELATED_GID = "related-sheet"


class Stack:
    """Lettering down a column from ``y``: ``put`` wraps to the measure and moves on.

    With ``ax`` None it only moves, which measures the column.
    """

    def __init__(self, ax, x: float, y: float, measure: float, scale: float = 1.0) -> None:
        self.ax, self.x, self.y, self.measure, self.scale = ax, x, y, measure, scale

    def put(self, role: TextRole, text: str, *, ink: str | None = None,
            gap: float = 0.35, hanging: float = 0.0) -> None:
        """``hanging`` sets the text that far in; the caller letters the mark beside it."""
        pt = role.pt * self.scale
        for line in wrap_text(text, self.measure - hanging, role, pt):
            if self.ax is not None:
                self.ax.text(self.x + hanging, self.y, line, va="top",
                             **text_kw(role, fontsize=pt, color=ink or role.ink))
            self.y -= pt * 1.3 / 72.0
        self.y -= pt * gap / 72.0

    def height(self, role: TextRole, text: str, gap: float = 0.35) -> float:
        pt = role.pt * self.scale
        return pt * (1.3 * len(wrap_text(text, self.measure, role, pt)) + gap) / 72.0


def draw_identity(ax, cell, number: str, title: str, small: float, home: str) -> float:
    """The sheet's number in the corner a thumb turns, its title over it. The cell is one
    height on every sheet, so the cells above it keep their places."""
    left, right, bottom = cell
    pad = PAD_IN * small
    x, measure = left + pad, right - left - 2 * pad
    pt = min(SHEET_NUMBER.pt * small, measure / text_width(number, SHEET_NUMBER, 1.0))
    # Figures stand on the line va="bottom" hangs a descender under.
    ax.text(x, bottom + pad, number, va="baseline", **text_kw(SHEET_NUMBER, fontsize=pt))
    cap = SHEET_NUMBER.pt * small * 0.70 / 72.0
    if home:
        add_link(number, (x, bottom + pad, x + text_width(number, SHEET_NUMBER, pt),
                          bottom + pad + cap), home)
    size, lines = _title_lines(title, measure, small)
    step = size * 1.2 / 72.0
    y = bottom + pad + cap + pad * 1.5
    for line in reversed(lines):
        ax.text(x, y + size * 0.22 / 72.0, line, va="baseline",
                **text_kw(STRIP_TITLE, fontsize=size))
        y += step
    room = _TITLE_LINES * STRIP_TITLE.pt * small * 1.2 / 72.0
    return bottom + pad * 2.5 + cap + max(room, len(lines) * step) + pad


def _title_lines(title: str, measure: float, small: float) -> tuple[float, list[str]]:
    """The title at the largest size that keeps it to :data:`_TITLE_LINES`."""
    size = STRIP_TITLE.pt
    while size > _TITLE_LEAST_PT and len(
            wrap_text(title, measure, STRIP_TITLE, size * small)) > _TITLE_LINES:
        size -= 1.0
    return size * small, wrap_text(title, measure, STRIP_TITLE, size * small)


def draw_facts(ax, cell, facts: Sequence[tuple[str, str]], small: float) -> float:
    """One captioned fact a row, last at the foot."""
    left, right, y = cell
    pad, row = PAD_IN * small, FACT_ROW_IN * small
    facts = [(name, value) for name, value in facts if value]
    column = max((text_width(name, STRIP_CAPTION, STRIP_CAPTION.pt * small) for name, _v in facts),
                 default=0.0) + pad
    y += pad
    for name, value in reversed(facts):
        ax.text(left + pad, y, name, va="baseline",
                **text_kw(STRIP_CAPTION, fontsize=STRIP_CAPTION.pt * small))
        ax.text(left + pad + column, y, clip_text(
            value, right - left - 2 * pad - column, STRIP_TEXT, STRIP_TEXT.pt * small),
                va="baseline", **text_kw(STRIP_TEXT, fontsize=STRIP_TEXT.pt * small))
        y += row
    return y - row + STRIP_TEXT.pt * small / 72.0 + pad


def draw_seal_cell(ax, cell, seal: SealBlock | None, small: float) -> float:
    """The reserved stamp area over the ruled instrument a licensee signs; the cell's top.

    SIGNATURE stays ruled even under ``--sealed``: a recorded seal is a fact about a
    document somebody else signed.
    """
    from matplotlib.patches import Rectangle

    left, right, bottom = cell
    pad = PAD_IN * small
    x, measure = left + pad, right - left - 2 * pad
    kw = text_kw(SEAL, fontsize=SEAL.pt * small)
    step = kw["fontsize"] * 1.3 / 72.0
    y = bottom + pad
    if seal is not None:
        for line in reversed(wrap_text(seal.certification or "", measure, SEAL,
                                       kw["fontsize"]) if seal.certification else []):
            ax.text(x, y, line, va="bottom", **kw)
            y += step
        y += step * 0.5
        filled = {"NAME": seal.engineer, "LICENSE NO.": seal.license, "DATE": seal.sealed_on}
        for line in ("SIGNATURE", "DATE", "LICENSE NO.", "NAME"):
            ax.text(x, y, f"{line} {filled.get(line) or ''}".rstrip(), va="bottom", **kw)
            if not filled.get(line):
                ax.plot([x + text_width(line + " ", SEAL, kw["fontsize"]), x + measure],
                        [y, y], color=INK, linewidth=DIMENSION_PEN)
            y += step * 1.7
    box = SEAL_BOX_IN * small
    ax.add_patch(Rectangle((x, y), measure, box, fill=False, edgecolor=SCREEN,
                           linewidth=DIMENSION_PEN, linestyle=(0, (3, 2))))
    ax.text(x + measure / 2.0, y + box / 2.0, "SEAL", va="center", ha="center",
            **{**kw, "color": SCREEN})
    return y + box + pad


def seal_height(cell, seal: SealBlock | None, small: float) -> float:
    """What :func:`draw_seal_cell` takes of ``(left, right)``."""
    pad, pt = PAD_IN * small, SEAL.pt * small
    said = len(wrap_text(seal.certification, cell[1] - cell[0] - 2 * pad, SEAL, pt)
               ) if seal is not None and seal.certification else 0
    lines = said + 0.5 + 4 * 1.7 if seal is not None else 0.0
    return 2 * pad + lines * pt * 1.3 / 72.0 + SEAL_BOX_IN * small


def _number_lines(sheets: Sequence[str], measure: float, small: float) -> list[tuple[str, ...]]:
    """Every number of a related row, on the fewest lines that hold them: broken between runs of
    consecutive sheets where that can be, then as evenly as can be."""
    wide = [text_width(number, BODY_HEAD, _RELATED_PT * small) for number in sheets]
    gap, count = _RELATED_GAP_IN * small, len(sheets)

    def width(start: int, stop: int) -> float:
        return sum(wide[start:stop]) + gap * (stop - start - 1)

    least, start = 1, 0
    for stop in range(1, count + 1):
        if stop - start > 1 and width(start, stop) > measure:
            least, start = least + 1, stop - 1
    if least == 1:
        return [tuple(sheets)]
    best: tuple[int, float, tuple[int, ...]] | None = None
    for cuts in combinations(range(1, count), least - 1):
        ends = (0, *cuts, count)
        widest = max(width(a, b) for a, b in pairwise(ends))
        # A lone number wider than the measure has nowhere better to go.
        if any(b - a > 1 and width(a, b) > measure for a, b in pairwise(ends)):
            continue
        found = (sum(_consecutive(sheets[cut - 1], sheets[cut]) for cut in cuts), widest, ends)
        best = found if best is None else min(best, found)
    assert best is not None   # the greedy break above is one of them
    return [tuple(sheets[a:b]) for a, b in pairwise(best[2])]


def _consecutive(one: str, other: str) -> bool:
    (head, last), (after, following) = (re.split(r"(?=\d+$)", s, maxsplit=1) for s in (one, other))
    return head == after and int(following) == int(last) + 1


def _related_row(row: RelatedRow, measure: float,
                 small: float) -> tuple[list[tuple[str, ...]], list[str], float]:
    """A related row's numbers and its title, each on the lines it needs, and its height."""
    numbers = _number_lines(row.sheets, measure, small)
    lines = wrap_text(row.title, measure, STRIP_TEXT, STRIP_TEXT.pt * small)
    return numbers, lines, (RELATED_ROW_IN + ((len(numbers) - 1) * _RELATED_PT * 1.32
                            + (len(lines) - 1) * STRIP_TEXT.pt * 1.25) / 72.0) * small


def related_height(rows: Sequence[RelatedRow], measure: float, small: float) -> float:
    return ((HEADING.pt * 1.7 / 72.0 + PAD_IN * 1.4) * small
            + sum(_related_row(row, measure, small)[2] for row in rows))


def draw_related(ax, cell, sheet: str, rows: Sequence[RelatedRow], small: float) -> float:
    """RELATED SHEETS: each relation's numbers, every one a link, over what they are."""
    left, right, top = cell
    pad, pt = PAD_IN * small, _RELATED_PT * small
    x, y, measure = left + pad, top - pad, right - left - 2 * pad
    ax.text(x, y, "RELATED SHEETS", va="top", **text_kw(HEADING, fontsize=HEADING.pt * small))
    y -= HEADING.pt * 1.7 * small / 72.0
    for row in rows:
        numbers, lines, high = _related_row(row, measure, small)
        base = y
        for line in numbers:
            at = x
            for number in line:
                wide = text_width(number, BODY_HEAD, pt)
                ax.text(at, base, number, va="top", gid=RELATED_GID,
                        **text_kw(BODY_HEAD, fontsize=pt))
                add_link(sheet, (at - 0.03, base - pt * 1.25 / 72.0, at + wide + 0.03,
                                 base + 0.03), number)
                at += wide + _RELATED_GAP_IN * small
            base -= pt * 1.32 / 72.0
        for index, text in enumerate(lines):
            ax.text(x, base - index * STRIP_TEXT.pt * 1.25 * small / 72.0, text,
                    va="top", **text_kw(STRIP_TEXT, fontsize=STRIP_TEXT.pt * small))
        y -= high
    return top - related_height(rows, measure, small)


def revisions_height(rows: int, small: float) -> float:
    return ((rows + 0.35) * REV_ROW_IN + HEADING.pt * 1.3 / 72.0 + 2 * PAD_IN) * small


def draw_revisions(ax, cell, rows: int, small: float) -> float:
    """Ruled rows, empty: a revision is an issue to somebody, which the engine cannot know."""
    left, right, top = cell
    pad, row = PAD_IN * small, REV_ROW_IN * small
    x, measure, y = left + pad, right - left - 2 * pad, top - pad
    for share, name in ((0.0, "Rev."), (0.14, "Date"), (0.40, "Description")):
        ax.text(x + share * measure, y, name, va="top",
                **text_kw(BODY_HEAD, fontsize=BODY_HEAD.pt * small))
    y -= BODY_HEAD.pt * 1.5 * small / 72.0
    ax.plot([x, x + measure], [y, y], color=INK, linewidth=DIMENSION_PEN)
    for index in range(1, rows + 1):
        ax.plot([x, x + measure], [y - index * row] * 2, color=SCREEN, linewidth=DIMENSION_PEN)
    return top - revisions_height(rows, small)
