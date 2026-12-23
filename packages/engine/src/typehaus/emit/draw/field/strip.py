"""What frames a field page: the title strip along its foot, its key plan, its match lines."""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from itertools import pairwise

from typehaus.emit.draw.field.drawing import Drawing
from typehaus.emit.draw.field.signs import SignRoom, draw_signs
from typehaus.emit.draw.field.tiles import FOOT, LANE_IN, LEFT, OVERLAP_IN, RIGHT, TOP, Tile, beside
from typehaus.emit.draw.key_plan import SHADE
from typehaus.emit.draw.lineweights import CUT, PROFILE
from typehaus.emit.draw.paper import NTS_LABEL
from typehaus.emit.draw.pdf_navigation import add_link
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

STRIP_IN = 1.20
_PAD_IN = 0.10
_NUMBER_PT = 36.0
_KEY_IN = (1.75, STRIP_IN - 0.16)
_NORTH_IN = 0.79                      #: the arrow with its air
_PLACE = "Packet page 888 of 888"
_CORNER_IN, _ISSUE_IN, _DATE_IN, _SCALE_IN = 3.30, 2.40, 2.05, 2.55
_BAR_IN = 2.3
_FIGURE_IN = 0.15                      #: half the bar's end figure
_NO_MORE = "NOTHING MORE FOR THIS SHEET PAST THIS EDGE"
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
    #: The whole drawing, its parts, their names and which is here, ``None`` for all.
    key: tuple[Drawing, Sequence[Tile], Sequence[int | str], int | None] | None = None
    north: bool = False
    whole: tuple[str, str] = ("", "")   #: of the whole plan: words, a page


def draw_strip(fig, model, strip: Strip, size: Size, home: str = "", *,
               signs: bool = True) -> SignRoom:
    """Border and strip. Cells from the right corner: title, sheet and page; dates, issue,
    scale, key plan; the related sheets take what is left, or not ``signs``, nothing: their
    room is returned. ``home`` is the page the sheet number opens."""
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

    _corner(ax, *cell(_CORNER_IN), foot, top, strip, home,
            beside="" if signs else _PLACE)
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
            small = (x - 0.02, foot + 0.08, x - 0.02 + _KEY_IN[0], top - 0.08)
            _key_plan(ax, small, *strip.key)
            if strip.whole[1]:
                add_link(strip.label, small, strip.whole[1])
        if strip.north:
            _draw_north_arrow(fig, model, (right + wide - _NORTH_IN + 0.12, foot + 0.12,
                                           _NORTH_IN - 0.02, _NORTH_IN + 0.02), size)
    x, measure = left + _PAD_IN, right - left - 2 * _PAD_IN
    y = _lines(ax, x, top - 0.09, measure, [(BODY_HEAD, strip.whole[0])])
    if strip.whole[1]:
        add_link(strip.label, (x, y, x + text_width(strip.whole[0], BODY_HEAD), top - 0.07),
                 strip.whole[1])
    y = _lines(ax, x, y, measure, [(BODY, line) for line in (*strip.under, strip.also)])
    beside = SignRoom(x, y, measure, foot, (title_box(size)[2] - _PAD_IN, foot + 0.33))
    if signs:
        draw_signs(ax, model, beside, strip.number, strip.label)
    ax.set_xlim(0.0, size[0])
    ax.set_ylim(0.0, size[1])
    return beside


def _corner(ax, x: float, measure: float, foot: float, top: float, strip: Strip,
            home: str, beside: str = "") -> None:
    """The title over the sheet number, as on 24x36, and which page of the sheet this is.
    The number leaves ``beside`` room for the longest line a packet lays over ``strip.at``."""
    page = max(text_width(strip.at, HEADING), text_width(beside, BODY))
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


def _key_plan(ax, rect: Rect, drawing: Drawing, tiles: Sequence[Tile],
              pages: Sequence[int | str], here: int | None) -> None:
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
        ax.add_patch(Rectangle((a, b), c - a, d - b, edgecolor="none", zorder=1,
                               facecolor=SHADE if here in (i, None) else "none"))
    m, edge = drawing.per * k, to(ink)
    segments = [[(ox + u * m, oy + v * m) for u, v in line] for line in _outline(drawing)]
    drawn = LineCollection(segments, colors=SCREEN, linewidths=HATCH_PEN, zorder=2)
    ax.add_collection(drawn)
    drawn.set_clip_path(Rectangle((edge[0], edge[1]), edge[2] - edge[0], edge[3] - edge[1],
                                  transform=ax.transData))
    for i, tile in enumerate(tiles):
        a, b, c, d = to(tile.core)
        ax.add_patch(Rectangle((a, b), c - a, d - b, fill=False, edgecolor=INK, zorder=3,
                               linewidth=PROFILE_PEN if here in (i, None) else DIMENSION_PEN))
        ax.text((a + c) / 2.0, (b + d) / 2.0, str(pages[i]), ha="center", va="center", zorder=4,
                bbox=dict(facecolor="white", edgecolor="none", pad=0.6),
                **text_kw(BODY_HEAD if here in (i, None) else BODY))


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
    past the drawing the pages it goes on to: ``name(index) -> (its words, its link)``. An edge
    whose other side has no page says so."""
    x, y = at[0] - tile.window[0], at[1] - tile.window[1]
    shift, off = (x, y, x, y), OVERLAP_IN + LANE_IN / 2.0
    window = [v + d for v, d in zip(tile.window, shift, strict=True)]
    for side, out in ((LEFT, -1.0), (RIGHT, 1.0), (FOOT, -1.0), (TOP, 1.0)):
        if abs(tile.core[side] - tile.window[side]) < OVERLAP_IN / 2.0:
            continue
        upright, along = side in (LEFT, RIGHT), 1 - side % 2
        line, ends = tile.core[side] + shift[side], (window[along], window[along + 2])
        there = beside(tile, tiles, side)
        if there:
            ax.plot(*([line, line], ends) if upright else (ends, [line, line]), color=INK,
                    linewidth=CUT_PEN, dashes=(12, 3, 3, 3, 3, 3), zorder=5)
        said = _named(tile, tiles, there, along, shift[along], name) if there else [
            (_NO_MORE, "", sum(ends) / 2.0)]
        for text, target, middle in said:
            mid = (line + out * off, middle) if upright else (middle, line + out * off)
            ax.text(*mid, text, rotation=90.0 if upright else 0.0, ha="center", va="center",
                    **text_kw(MARK))
            if target:
                half = (text_width(text, MARK) / 2.0, 0.08)
                u, v = half[::-1] if upright else half
                add_link(label, (mid[0] - u, mid[1] - v, mid[0] + u, mid[1] + v), target)


def _named(tile: Tile, tiles: Sequence[Tile], there: Sequence[int], along: int, shift: float,
           name) -> list[tuple[str, str, float]]:
    """``(words, link, middle)`` for each page across one match line that shares enough of it to
    letter; at least the one that shares most."""
    out = []
    for i in there:
        words, target = name(i)
        text = f"MATCH LINE: SEE {words}"
        a = max(tile.core[along], tiles[i].core[along]) + shift
        b = min(tile.core[along + 2], tiles[i].core[along + 2]) + shift
        if not out or b - a > text_width(text, MARK):
            out.append((text, target, (a + b) / 2.0))
    return out
