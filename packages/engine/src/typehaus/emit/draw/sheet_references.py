"""The sheet references a page is lettered with, read off its final figure and made links.

``A-602``, ``S-101.1 to S-101.4``, ``3/A-501``: a table's cell, a note, a leader and a caption
alike, each link just over its own characters. ``save_sheet`` runs this last, so a link a
drawing made itself is there already and keeps its place.
"""

from __future__ import annotations

import math
import re
from typing import Any

from typehaus.emit.draw.pdf_navigation import Rect, SheetLink, collected_links

#: An optional drawing number, then a sheet's. Three digits: ``A-14`` is a circuit.
_REFERENCE = re.compile(r"(?:(?<![\w./-])(\d{1,2})/)?(?<![\w-])([A-Z]{1,3}-\d{3}(?:\.\d+)*)"
                        r"(?![\w-]|\.\d)")
_STANDARD = re.compile(r"(?:ASTM|AWWA|ANSI|AAMA)\s*$")   #: ``ASTM A-325`` is a bolt

_DPI = 1440          #: text is measured this fine, for its printed width and not the screen's
_AIR_IN = 0.02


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

    found = [(text, refs) for text in fig.findobj(Text)
             if text.get_visible() and (refs := references(text.get_text()))]
    if not found:
        return
    made = [link.rect for link in links if isinstance(link, SheetLink) and link.sheet == number]
    own = number.split(" - ")[0]   # a field page is ``A-102 - 2 of 4``
    for (_text, refs), boxes in zip(found, _measured(fig, found), strict=True):
        for (_start, _end, target, bubble), box in zip(refs, boxes, strict=True):
            if box is None or (target == own and not bubble):
                continue
            x, y = (box[0] + box[2]) / 2.0, (box[1] + box[3]) / 2.0
            if not any(r[0] <= x <= r[2] and r[1] <= y <= r[3] for r in made):
                links.append(SheetLink(number, box, target, bubble))


def _measured(fig: Any, found: list) -> list[list[Rect | None]]:
    from matplotlib.backends.backend_agg import RendererAgg

    renderer, dpi = RendererAgg(8, 8, _DPI), fig.dpi
    try:
        fig.dpi = _DPI
        return [[_box(text, start, end, renderer) for start, end, *_ in refs]
                for text, refs in found]
    finally:
        fig.dpi = dpi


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
