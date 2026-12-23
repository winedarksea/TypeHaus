"""What frames a field page: the title strip along its foot, its key plan, its match lines."""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from itertools import pairwise

from typehaus.emit.draw.field.drawing import Drawing
from typehaus.emit.draw.field.tiles import LANE_IN, OVERLAP_IN, Tile
from typehaus.emit.draw.key_plan import SHADE
from typehaus.emit.draw.lineweights import CUT, PROFILE
from typehaus.emit.draw.paper import NTS_LABEL
from typehaus.emit.draw.pdf_navigation import add_link
from typehaus.emit.draw.related_sheets import RelatedRow, related_rows
from typehaus.emit.draw.scene import Hatch, Polyline
from typehaus.emit.draw.sheet_furniture import (
    _draw_north_arrow,
    bar_length,
    paper_axes,
    scale_bar,
)
from typehaus.emit.draw.sheet_geometry import Rect, Size, border_box, title_box
from typehaus.emit.draw.sheet_style import (
    BODY,
    BODY_FLOOR,
    BODY_HEAD,
    CAPTION,
    CUT_PEN,
    DIMENSION_PEN,
    HATCH_PEN,
    HEADING,
    INK,
    MARK,
    OBJECT_PEN,
    PROFILE_PEN,
    SCREEN,
    SHEET_NUMBER,
    SHEET_TITLE,
    TextRole,
    clip_text,
    text_kw,
    text_width,
    wrap_text,
)
from typehaus.emit.draw.title_cells import RELATED_GID

STRIP_IN = 1.20
_PAD_IN = 0.10
_NUMBER_PT = 36.0
_KEY_IN = (1.75, STRIP_IN - 0.16)
_NORTH_IN = 0.79                      #: the arrow with its air
_CORNER_IN, _ISSUE_IN, _DATE_IN, _SCALE_IN = 3.30, 2.40, 2.05, 2.55
_BAR_IN = 2.3
_FIGURE_IN = 0.15                      #: half the bar's end figure
_LEAD = 1.28 / 72.0
_OUTLINE = 3.0                        #: of a drawing's width and height, its shape in lines


@dataclass(frozen=True)
class Strip:
    """The facts one page's strip letters."""

    project: str
    label: str              #: ``A-102 - 2 of 4``, the page's name in the PDF
    number: str
    also: str               #: continuation sheets whose content is here too
    at: str                 #: ``PAGE 2 OF 4``
    title: str
    under: tuple[str, ...]  #: the view drawn, where its notes are
    scale_label: str
    bar_scale: float | None
    scale_note: str = ""
    key: tuple[Drawing, tuple[Tile, ...], tuple[int, ...], int] | None = None
    north: bool = False


def draw_strip(fig, model, strip: Strip, size: Size, home: str = "") -> None:
    """Border and strip. Cells from the right corner: title, sheet and page; dates, issue,
    scale, key plan; the related sheets take what is left. ``home`` is the page
    the sheet number opens."""
    from matplotlib.patches import Rectangle

    ax = paper_axes(fig, size)
    x0, y0, x1, y1 = border_box(size)
    left, foot, right, top = title_box(size)
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, edgecolor=INK,
                           linewidth=CUT_PEN))
    ax.plot([left, right], [top, top], color=INK, linewidth=PROFILE_PEN)

    def cell(width: float) -> tuple[float, float]:
        """The next cell to the left, ruled off: its text's left edge and measure."""
        nonlocal right
        right -= width
        ax.plot([right, right], [foot, top], color=INK, linewidth=OBJECT_PEN)
        return right + _PAD_IN, width - 2 * _PAD_IN

    _corner(ax, *cell(_CORNER_IN), foot, top, strip, home)
    _dates(ax, *cell(_DATE_IN), top)
    x, measure = cell(_ISSUE_IN)
    _issue(ax, x, measure, top, strip.number)
    ax.text(x, foot + 0.14, clip_text(strip.project, measure, BODY_HEAD), va="baseline",
            **text_kw(BODY_HEAD))
    bar = bar_length(strip.bar_scale, _BAR_IN / strip.bar_scale) if strip.bar_scale else 0.0
    if strip.scale_label:
        _scale(ax, *cell(max(_SCALE_IN, bar + 2 * (_PAD_IN + _FIGURE_IN))), top, strip)
    if strip.key is not None or strip.north:
        wide = (_KEY_IN[0] if strip.key else 0.0) + (_NORTH_IN if strip.north else 0.0)
        x, _m = cell(wide + 0.1)
        if strip.key is not None:
            _key_plan(ax, (x - 0.02, foot + 0.08, x - 0.02 + _KEY_IN[0], top - 0.08), *strip.key)
        if strip.north:
            _draw_north_arrow(fig, model, (right + wide - _NORTH_IN + 0.12, foot + 0.12,
                                           _NORTH_IN - 0.02, _NORTH_IN + 0.02), size)
    x, measure = left + _PAD_IN, right - left - 2 * _PAD_IN
    y = _lines(ax, x, top - 0.09, measure, [(BODY, line) for line in (*strip.under, strip.also)])
    # Four lines fit, so this sheet's own other parts give way to the sheets that explain it.
    base = strip.number.partition(".")[0]
    rows = sorted(related_rows(model, strip.number), key=lambda row: all(
        number.partition(".")[0] == base for number in row.sheets))
    _related(ax, x, measure, y, foot, strip.label, rows)
    ax.set_xlim(0.0, size[0])
    ax.set_ylim(0.0, size[1])


def _corner(ax, x: float, measure: float, foot: float, top: float, strip: Strip,
            home: str) -> None:
    """The title over the sheet number, as on 24x36, and which page of the sheet this is."""
    page = text_width(strip.at, HEADING)
    pt = min(_NUMBER_PT, (measure - page - 0.15) / text_width(strip.number, SHEET_NUMBER, 1.0))
    ax.text(x, foot + 0.14, strip.number, va="baseline", **text_kw(SHEET_NUMBER, fontsize=pt))
    if home:
        add_link(strip.label, (x, foot + 0.10, x + text_width(strip.number, SHEET_NUMBER, pt),
                               foot + 0.14 + pt / 72.0), home)
    ax.text(x + measure, foot + 0.14, strip.at, va="baseline", ha="right", **text_kw(HEADING))
    size = SHEET_TITLE.pt
    while size > BODY.pt and len(wrap_text(strip.title, measure, SHEET_TITLE, size)) > 2:
        size -= 0.5
    y = top - 0.09
    for line in wrap_text(strip.title, measure, SHEET_TITLE, size):
        ax.text(x, y, line, va="top", **text_kw(SHEET_TITLE, fontsize=size))
        y -= size * 1.2 / 72.0


def _related(ax, x: float, measure: float, y: float, foot: float, label: str,
             rows: Sequence[RelatedRow]) -> None:
    """RELATED SHEETS, a line each, as many as the strip has room for; every number a link."""
    step = BODY_FLOOR.pt * _LEAD
    room = int((y - foot - 0.06) / step)
    if not rows or room < 2:
        return
    ax.text(x, y, "RELATED SHEETS", va="top", **text_kw(BODY_HEAD, fontsize=BODY_FLOOR.pt))
    for row in rows[:room - 1]:
        y -= step
        at = x
        for number in row.sheets:
            wide = text_width(number, BODY_HEAD, BODY_FLOOR.pt)
            if at + wide > x + measure:
                break
            ax.text(at, y, number, va="top", gid=RELATED_GID,
                    **text_kw(BODY_HEAD, fontsize=BODY_FLOOR.pt))
            add_link(label, (at, y - step, at + wide, y), number)
            at += wide + 0.07
        if x + measure - at > 0.5:
            ax.text(at + 0.03, y, clip_text(row.title, x + measure - at - 0.03, BODY_FLOOR),
                    va="top", **text_kw(BODY_FLOOR))


def _lines(ax, x: float, y: float, measure: float,
           rows: Sequence[tuple[TextRole, str]]) -> float:
    """Lines down from ``y``; where they end."""
    for role, text in rows:
        for line in wrap_text(text, measure, role) if text else ():
            ax.text(x, y, line, va="top", **text_kw(role))
            y -= role.pt * _LEAD
    return y


def _dates(ax, x: float, measure: float, top: float) -> None:
    from typehaus.emit.draw.title_block import issue_id, print_date

    known = [("Date", print_date()), ("Issue ID", issue_id())]
    y, column = top - 0.21, text_width("Rev. date", CAPTION) + 0.10
    for name, value in (*((n, v) for n, v in known if v), ("Rev.", ""), ("Rev. date", "")):
        ax.text(x, y, name, va="baseline", **text_kw(CAPTION))
        if value:
            ax.text(x + column, y, clip_text(value, measure - column, BODY), va="baseline",
                    **text_kw(BODY))
        else:
            ax.plot([x + column, x + measure], [y - 0.02] * 2, color=SCREEN,
                    linewidth=DIMENSION_PEN)
        y -= 0.265


def _issue(ax, x: float, measure: float, top: float, number: str) -> None:
    from typehaus.emit.draw.title_block import _ISSUE, _issue_color, issue_lines

    purpose, notes = issue_lines(number)
    ax.text(x, top - 0.09, purpose, va="top",
            **text_kw(HEADING, color=_issue_color(_ISSUE.get())))
    _lines(ax, x, top - 0.31, measure, [(BODY, line) for line in notes])


def _scale(ax, x: float, measure: float, top: float, strip: Strip) -> None:
    said = "NO SCALE" if strip.scale_label == NTS_LABEL else f"SCALE {strip.scale_label}"
    ax.text(x, top - 0.09, said, va="top", **text_kw(HEADING))
    y = top - 0.31
    if strip.bar_scale is not None:
        scale_bar(ax, x + 0.06, y - 0.10, strip.bar_scale, _BAR_IN / strip.bar_scale)
        y -= 0.34
    _lines(ax, x, y, measure, ((BODY_FLOOR, strip.scale_note),))


def _key_plan(ax, rect: Rect, drawing: Drawing, tiles: Sequence[Tile], pages: Sequence[int],
              here: int) -> None:
    """The whole view small, this page's part shaded, each part's page number in it."""
    from matplotlib.collections import LineCollection
    from matplotlib.patches import Rectangle

    ink = drawing.ink
    k = min((rect[2] - rect[0]) / drawing.size[0], (rect[3] - rect[1]) / drawing.size[1])
    ox = (rect[0] + rect[2]) / 2.0 - (ink[0] + ink[2]) / 2.0 * k
    oy = (rect[1] + rect[3]) / 2.0 - (ink[1] + ink[3]) / 2.0 * k

    def to(r: Rect) -> Rect:
        return ox + r[0] * k, oy + r[1] * k, ox + r[2] * k, oy + r[3] * k

    for i, tile in enumerate(tiles):
        a, b, c, d = to(tile.core)
        ax.add_patch(Rectangle((a, b), c - a, d - b, facecolor=SHADE if i == here else "none",
                               edgecolor="none", zorder=1))
    m, edge = drawing.per * k, to(ink)
    segments = [[(ox + u * m, oy + v * m) for u, v in line] for line in _outline(drawing)]
    drawn = LineCollection(segments, colors=SCREEN, linewidths=HATCH_PEN, zorder=2)
    ax.add_collection(drawn)
    drawn.set_clip_path(Rectangle((edge[0], edge[1]), edge[2] - edge[0], edge[3] - edge[1],
                                  transform=ax.transData))
    for i, tile in enumerate(tiles):
        a, b, c, d = to(tile.core)
        ax.add_patch(Rectangle((a, b), c - a, d - b, fill=False, edgecolor=INK, zorder=3,
                               linewidth=PROFILE_PEN if i == here else DIMENSION_PEN))
        ax.text((a + c) / 2.0, (b + d) / 2.0, str(pages[i]), ha="center", va="center", zorder=4,
                bbox=dict(facecolor="white", edgecolor="none", pad=0.6),
                **text_kw(BODY_HEAD if i == here else BODY))


def _outline(drawing: Drawing) -> list[list[tuple[float, float]]]:
    """The heaviest lines that are enough to show its shape, not its detail."""
    lines: list[tuple[float, list[tuple[float, float]]]] = []
    for node in drawing.scene.nodes:
        if "-ANNO" in node.layer:
            continue
        if isinstance(node, Polyline) and node.points:
            closing = node.points[:1] if node.closed else ()
            lines.append((node.lineweight, [*node.points, *closing]))
        elif isinstance(node, Hatch) and node.pattern == "SOLID" and node.boundary:
            lines.append((CUT, [*node.boundary, node.boundary[0]]))
    kept: list[list[tuple[float, float]]] = []
    for least in (CUT, PROFILE, 0.0):
        kept = [line for weight, line in lines if weight >= least - 1e-6]
        length = sum(math.dist(p, q) for line in kept for p, q in pairwise(line))
        if length * drawing.per >= _OUTLINE * sum(drawing.size):
            break
    return kept


def draw_match_lines(ax, tile: Tile, tiles: Sequence[Tile], at: tuple[float, float], label: str,
                     name) -> None:
    """The heavy line at each cut edge of ``tile``, whose window's corner stands at ``at``, and
    past the drawing the page it goes on to: ``name(index) -> (its words, its link)``."""
    beside = {(t.column, t.row): i for i, t in enumerate(tiles)}
    x, y = at[0] - tile.window[0], at[1] - tile.window[1]
    wx0, wy0, wx1, wy1 = (tile.window[0] + x, tile.window[1] + y,
                          tile.window[2] + x, tile.window[3] + y)
    off = OVERLAP_IN + LANE_IN / 2.0
    for step, turn in (((-1, 0), 90.0), ((1, 0), 90.0), ((0, -1), 0.0), ((0, 1), 0.0)):
        there = beside.get((tile.column + step[0], tile.row + step[1]))
        if there is None:
            continue
        words, target = name(there)
        if step[0]:
            line = (tile.core[0] if step[0] < 0 else tile.core[2]) + x
            ends, mid = ([line, line], [wy0, wy1]), (line + step[0] * off, (wy0 + wy1) / 2.0)
        else:
            line = (tile.core[3] if step[1] < 0 else tile.core[1]) + y
            ends, mid = ([wx0, wx1], [line, line]), ((wx0 + wx1) / 2.0, line - step[1] * off)
        ax.plot(*ends, color=INK, linewidth=CUT_PEN, dashes=(12, 3, 3, 3, 3, 3), zorder=5)
        text = f"MATCH LINE: SEE {words}"
        ax.text(*mid, text, rotation=turn, ha="center", va="center", **text_kw(MARK))
        half = (text_width(text, MARK) / 2.0, 0.08)
        u, v = half if not turn else half[::-1]
        add_link(label, (mid[0] - u, mid[1] - v, mid[0] + u, mid[1] + v), target)
