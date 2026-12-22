"""The caption under every view: bubble, title over a rule, and its scale below the rule.

One form for a sheet of one drawing, a sheet of several and a cell of a detail sheet. NCS puts
the scale with the drawing because a sheet may hold several; the graphic bar is there for the
reader of a reduced print.
"""

from __future__ import annotations

from dataclasses import dataclass

from typehaus.emit.draw.pdf_navigation import add_link
from typehaus.emit.draw.sheet_furniture import bar_length, paper_axes, scale_bar
from typehaus.emit.draw.sheet_geometry import BAR_LANE_IN, PAD_IN, Rect, Size, content_box, keep_out
from typehaus.emit.draw.sheet_style import (
    CAPTION,
    HEADING,
    INK,
    OBJECT_PEN,
    VIEW_TITLE,
    clip_text,
    text_kw,
    text_width,
    wrap_text,
)

_RADIUS_IN = 0.21
_TEXT_X_IN = 2 * _RADIUS_IN + 0.10
_LINE_IN = 0.21          #: title line pitch
_UNDER_IN = 0.18         #: below the rule: the scale and where it is called from
_BAR_IN = 0.36           #: below the rule when the bar and its figures join them
_SUB_IN = 0.15           #: a second line below the rule
_MIN_RULE_IN = 2.0
_BAR_BUDGETS_IN = (4.0, 3.0, 2.0, 1.2)   #: the longest that leaves room for the scale's name
_BAR_GAP_IN = 0.15
#: The room a caption takes under a view whose title fits one line.
CAPTION_IN = _LINE_IN + 0.06 + _BAR_IN


@dataclass(frozen=True)
class Caption:
    bubble: str
    title: str
    scale_label: str
    #: Sheet inches per foot, for the graphic bar; ``None`` draws no bar.
    bar_scale: float | None = None
    called_from: str = ""

    def lines(self, width_in: float) -> list[str]:
        return wrap_text(self.title.upper(), width_in - _TEXT_X_IN, VIEW_TITLE)

    @property
    def scale_text(self) -> str:
        return f"SCALE {self.scale_label}"

    @property
    def called(self) -> str:
        return f"CALLED FROM {self.called_from}" if self.called_from else ""

    def under(self, width_in: float) -> tuple[float, list[str]]:
        """What goes below the rule in ``width_in``: the bar's budget (0 draws none) and the
        lines beside it. The bar gives way before a line wraps past two."""
        both = "      ".join(part for part in (self.scale_text, self.called) if part)
        split = [part for part in (self.scale_text, self.called) if part]
        bars = _BAR_BUDGETS_IN if self.bar_scale is not None else ()
        for budget, lines in ((bars[0], [both]) if bars else (0.0, [both]),
                              *((bar, split) for bar in bars), (0.0, split)):
            if self._bar(budget) + max(text_width(t, CAPTION) for t in lines) <= width_in:
                return budget, lines
        return 0.0, [line for text in split for line in wrap_text(text, width_in, CAPTION)]

    def _bar(self, budget: float) -> float:
        if not budget or self.bar_scale is None:
            return 0.0
        return bar_length(self.bar_scale, budget / self.bar_scale) + _BAR_GAP_IN

    def size(self, width_in: float) -> tuple[float, float]:
        """``(w, h)`` paper inches in a lane ``width_in`` wide."""
        lines = self.lines(width_in)
        budget, below = self.under(width_in - _TEXT_X_IN)
        text = max(max(text_width(line, VIEW_TITLE) for line in lines),
                   self._bar(budget) + max(text_width(t, CAPTION) for t in below), _MIN_RULE_IN)
        under = max(_BAR_IN if budget else 0.0, _UNDER_IN + _SUB_IN * (len(below) - 1))
        above = max(len(lines) * _LINE_IN + 0.06, _RADIUS_IN)
        return min(width_in, _TEXT_X_IN + text), above + max(under, _RADIUS_IN)


def draw_caption(fig, caption: Caption, x: float, top: float, width_in: float,
                 size: Size, sheet: str) -> None:
    """``caption`` with its upper-left corner at ``(x, top)`` of ``sheet``."""
    from matplotlib.patches import Circle

    ax = paper_axes(fig, size)
    lines = caption.lines(width_in)
    wide, _high = caption.size(width_in)
    rule = top - max(len(lines) * _LINE_IN + 0.06, _RADIUS_IN)
    text_x = x + _TEXT_X_IN
    ax.add_patch(Circle((x + _RADIUS_IN, rule), _RADIUS_IN, facecolor="white", edgecolor=INK,
                        linewidth=OBJECT_PEN, zorder=3))
    ax.text(x + _RADIUS_IN, rule, caption.bubble, ha="center", va="center", zorder=4,
            **text_kw(HEADING))
    ax.plot([x + 2 * _RADIUS_IN, x + wide], [rule, rule], color=INK, linewidth=OBJECT_PEN)
    for i, line in enumerate(reversed(lines)):
        ax.text(text_x, rule + 0.06 + i * _LINE_IN, line, ha="left", va="baseline",
                **text_kw(VIEW_TITLE))
    at, middle = text_x, rule - 0.11
    budget, below = caption.under(width_in - _TEXT_X_IN)
    if budget:
        at = _BAR_GAP_IN + scale_bar(ax, at, middle - 0.04, caption.bar_scale,
                                     budget / caption.bar_scale)
    for i, line in enumerate(below):
        y = middle - i * _SUB_IN
        ax.text(at, y, line, ha="left", va="center", **text_kw(CAPTION, color=INK))
        if caption.called_from and line.endswith(caption.called_from):
            end = at + text_width(line, CAPTION)
            add_link(sheet, (end - text_width(caption.called_from, CAPTION), y - 0.07, end,
                             y + 0.07), caption.called_from.rpartition("/")[2])
    ax.set_xlim(0.0, size[0])
    ax.set_ylim(0.0, size[1])


def caption_places(caption: Caption, size: Size, right: float) -> list[Rect]:
    """Where a lone view's caption may stand, best first: lower left, lower right (left of the
    review-stamp space), upper left. ``right`` is the drawing's right edge."""
    x0, y0, _x1, y1 = content_box(size)
    stamp = keep_out(size)
    if stamp is not None and stamp[1] < y0 + 1.0:
        right = min(right, stamp[0])
    w, h = caption.size(right - x0 - PAD_IN)
    w, h = w + PAD_IN, h + PAD_IN
    return [(x0, y0, x0 + w, y0 + h), (right - w, y0, right, y0 + h), (x0, y1 - h, x0 + w, y1)]


def draw_caption_line(fig, caption: Caption, size: Size, right: float) -> None:
    """The caption on the one lane under a drawing that leaves room for nothing taller, ending
    before ``right`` and the review-stamp space: the bar shortens, then goes, then the title is
    cut with an ellipsis (the title block has it whole)."""
    x0, y0, _x1, _y1 = content_box(size)
    stamp = keep_out(size)
    if stamp is not None and stamp[1] < y0 + BAR_LANE_IN:
        right = min(right, stamp[0] - PAD_IN)
    ax = paper_axes(fig, size)
    tail = f"   {caption.scale_text}"
    text = f"{caption.bubble}  {caption.title.upper()}{tail}"
    budget = next((bar for bar in _BAR_BUDGETS_IN if caption.bar_scale is not None
                   and caption._bar(bar) + text_width(text, CAPTION) <= right - x0), 0.0)
    at, y = x0, y0 + BAR_LANE_IN / 2.0
    if budget:
        at = _BAR_GAP_IN + scale_bar(ax, at, y0 + 0.14, caption.bar_scale,
                                     budget / caption.bar_scale)
        y = y0 + 0.18
    elif text_width(text, CAPTION) > right - x0:
        text = clip_text(text.removesuffix(tail), right - x0 - text_width(tail, CAPTION),
                         CAPTION) + tail
    ax.text(at, y, text, ha="left", va="center", **text_kw(CAPTION, color=INK))
    ax.set_xlim(0.0, size[0])
    ax.set_ylim(0.0, size[1])
