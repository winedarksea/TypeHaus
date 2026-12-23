"""The sheet references a page is lettered with, read off its final figure and made links.

``A-602``, ``S-101.1 to S-101.4``, ``3/A-501``: a table's cell, a note, a leader and a caption
alike, each link just over its own characters; a mark's drawing number over its sheet is one
reference. ``save_sheet`` runs this last, so a link a drawing made itself is there already and
keeps its place.
"""

from __future__ import annotations

import math
import re
from typing import Any

from typehaus.emit.draw.pdf_navigation import Rect, SheetLink, collected_links

#: An optional drawing number, then a sheet's. Three digits: ``A-14`` is a circuit.
_REFERENCE = re.compile(r"(?:(?<![\w./-])(\d{1,2})/)?(?<![\w-])([A-Z]{1,3}-\d{3}(?:\.\d+)*)"
                        r"(?![\w-]|\.\d)")
_DRAWING = re.compile(r"\d{1,2}")
_STANDARD = re.compile(r"(?:ASTM|AWWA|ANSI|AAMA)\s*$")   #: ``ASTM A-325`` is a bolt

_DPI = 1440          #: text is measured this fine, for its printed width and not the screen's
_AIR_IN = 0.02
_SPLIT_IN = 0.30     #: the most a mark's drawing number stands above its sheet number


def references(text: str) -> list[tuple[int, int, str, str]]:
    """``(start, end, sheet, drawing number or "")`` of every reference in ``text``."""
    return [(m.start(), m.end(), m[2], m[1] or "") for m in _REFERENCE.finditer(text)
            if not _STANDARD.search(text[:m.start()])]


def link_references(number: str, fig: Any) -> None:
    """Link every reference lettered on ``fig``, the page ``number``."""
    links = collected_links()
    if links is None:
        return
    from matplotlib.text import Text

    shown = [text for text in fig.findobj(Text) if text.get_visible()]
    found = [(text, refs) for text in shown if (refs := references(text.get_text()))]
    if not found:
        return
    made = [link.rect for link in links if isinstance(link, SheetLink) and link.sheet == number]
    own = number.split(" - ")[0]   # a field page is ``A-102 - 2 of 4``
    for link in _measured(fig, number, found, [
            text for text in shown if _DRAWING.fullmatch(text.get_text()) and _centred(text)]):
        x, y = (link.rect[0] + link.rect[2]) / 2.0, (link.rect[1] + link.rect[3]) / 2.0
        if (link.target != own or link.bubble) and not any(
                r[0] <= x <= r[2] and r[1] <= y <= r[3] for r in made):
            links.append(link)


def _centred(text: Any) -> bool:
    return text.get_horizontalalignment() == "center" and not text.get_rotation()


def _measured(fig: Any, number: str, found: list, drawings: list) -> list[SheetLink]:
    from matplotlib.backends.backend_agg import RendererAgg

    renderer, dpi = RendererAgg(8, 8, _DPI), fig.dpi
    out = []
    try:
        fig.dpi = _DPI
        over = [(text.get_text(), box) for text in drawings
                if (box := _box(text, 0, len(text.get_text()), renderer)) is not None]
        for text, refs in found:
            for start, end, target, bubble in refs:
                box = _box(text, start, end, renderer)
                if box is None:
                    continue
                if text.get_text() == target and _centred(text):
                    bubble, box = _with_number(box, over)
                out.append(SheetLink(number, box, target, bubble))
    finally:
        fig.dpi = dpi
    return out


def _with_number(box: Rect, over: list[tuple[str, Rect]]) -> tuple[str, Rect]:
    """A split mark's lower half with the drawing number above it, if there is one."""
    for bubble, top in over:
        if (abs(top[0] + top[2] - box[0] - box[2]) < 0.04
                and 0.0 < (top[1] + top[3] - box[1] - box[3]) / 2.0 < _SPLIT_IN):
            return bubble, (box[0], box[1], box[2], top[3])
    return "", box


def _box(text: Any, start: int, end: int, renderer: Any) -> Rect | None:
    """Characters ``start`` to ``end`` of ``text`` in paper inches; ``None`` where its axes cut
    them off."""
    from matplotlib.text import Annotation, Text

    if isinstance(text, Annotation):
        text.update_positions(renderer)
    whole = Text.get_window_extent(text, renderer)   # an Annotation's own takes in its arrow
    lines, prop = text.get_text().split("\n"), text.get_fontproperties()

    def width(words: str) -> float:
        return renderer.get_text_width_height_descent(words, prop, False)[0] if words else 0.0

    before = text.get_text()[:start]
    row = before.count("\n")
    at = start - (before.rfind("\n") + 1)
    wide, own = max(width(line) for line in lines), width(lines[row])
    slack = {"left": 0.0, "center": 0.5, "right": 1.0}[text.get_horizontalalignment()]
    turn = math.radians(text.get_rotation())
    cos, sin = math.cos(turn), math.sin(turn)
    high = (whole.height if abs(sin) < 1e-3 else whole.width if abs(cos) < 1e-3
            else len(lines) * 1.2 * text.get_fontsize() * _DPI / 72.0)
    u0 = -wide / 2.0 + (wide - own) * slack + width(lines[row][:at])
    u1 = u0 + width(lines[row][at:at + end - start])
    step = high / len(lines)
    v1 = high / 2.0 - row * step
    mx, my = (whole.x0 + whole.x1) / 2.0, (whole.y0 + whole.y1) / 2.0
    points = [(mx + u * cos - v * sin, my + u * sin + v * cos)
              for u in (u0, u1) for v in (v1 - step, v1)]
    xs, ys = zip(*points, strict=True)
    axes = text.axes
    if text.get_clip_on() and axes is not None:
        clip = axes.get_window_extent()
        if not (clip.x0 <= (min(xs) + max(xs)) / 2.0 <= clip.x1
                and clip.y0 <= (min(ys) + max(ys)) / 2.0 <= clip.y1):
            return None
    return (min(xs) / _DPI - _AIR_IN, min(ys) / _DPI - _AIR_IN,
            max(xs) / _DPI + _AIR_IN, max(ys) / _DPI + _AIR_IN)
