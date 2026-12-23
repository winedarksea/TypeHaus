"""The sheet's frame in paper inches: border, title block, content, review-stamp space.

One frame for every page, drawing or table: a border, a title block down the right edge, and
:func:`content_box` left of it. Rectangles are ``(x0, y0, x1, y1)`` from the lower-left corner
of the paper, except :func:`viewport_box`, which is ``(x, y, w, h)`` like ``Frame.viewport``.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from typing import Any

Rect = tuple[float, float, float, float]
Size = tuple[float, float]

#: At 24x36. A smaller sheet scales both down to the least that still letters.
MARGIN_IN = 0.50
TITLE_W_IN = 4.0
_FULL_LONG_EDGE_IN = 36.0
_MIN_MARGIN_IN = 0.25
_MIN_TITLE_W_IN = 2.60

PAD_IN = 0.10             #: air between the border and any content
STROKE_IN = 0.02         #: half the heaviest pen, kept off a viewport's clip
BAR_LANE_IN = 0.22        #: under a drawing, for its graphic scale
NOTES_W_IN = 3.4          #: the notes column beside a drawing
HEADING_LANE_IN = 0.50    #: over a table page's content, for the page heading
STAMP_CLEARANCE_IN = 0.10  #: air kept round the review-stamp space


def margin(size: Size) -> float:
    """Border inset from the paper edge."""
    return max(_MIN_MARGIN_IN, MARGIN_IN * max(size) / _FULL_LONG_EDGE_IN)


def title_width(size: Size) -> float:
    return max(_MIN_TITLE_W_IN, TITLE_W_IN * max(size) / _FULL_LONG_EDGE_IN)


def border_box(size: Size) -> Rect:
    m = margin(size)
    return m, m, size[0] - m, size[1] - m


_STRIP: ContextVar[float | None] = ContextVar("_STRIP", default=None)


@contextmanager
def set_title_strip(height_in: float | None) -> Iterator[None]:
    """Title every page of this block in a strip along its foot (the 11x17 field pages)."""
    token = _STRIP.set(height_in)
    try:
        yield
    finally:
        _STRIP.reset(token)


def title_box(size: Size) -> Rect:
    """The right-edge title block, or the strip of :func:`set_title_strip`."""
    x0, y0, x1, y1 = border_box(size)
    if (strip := _STRIP.get()) is not None:
        return x0, y0, x1, y0 + strip
    return x1 - title_width(size), y0, x1, y1


def content_box(size: Size) -> Rect:
    """Everything a drawing or table may use, heading included."""
    x0, y0, x1, y1 = border_box(size)
    if _STRIP.get() is not None:
        return x0 + PAD_IN, title_box(size)[3] + PAD_IN, x1 - PAD_IN, y1 - PAD_IN
    return x0 + PAD_IN, y0 + PAD_IN, title_box(size)[0] - PAD_IN, y1 - PAD_IN


def table_box(size: Size) -> Rect:
    """:func:`content_box` under a table page's heading."""
    x0, y0, x1, y1 = content_box(size)
    return x0, y0, x1, y1 - (HEADING_LANE_IN if _STRIP.get() is None else 0.0)


def viewport_box(size: Size, notes_panel: bool = False) -> Rect:
    """``(x, y, w, h)`` of the drawing: content over the scale-bar lane, left of any notes."""
    x0, y0, x1, y1 = content_box(size)
    if notes_panel:
        x1 -= NOTES_W_IN + PAD_IN
    return x0, y0 + BAR_LANE_IN, x1 - x0, y1 - y0 - BAR_LANE_IN


@dataclass(frozen=True)
class ReviewStamp:
    """Blank space a building department stamps, placed from the lower-right paper corner."""

    width_in: float
    height_in: float
    right_in: float
    bottom_in: float


_STAMP: ContextVar[ReviewStamp | None] = ContextVar("_STAMP", default=None)


@contextmanager
def set_review_stamp(stamp: ReviewStamp | None) -> Iterator[None]:
    """Keep ``stamp`` clear on every sheet laid out in this block."""
    token = _STAMP.set(stamp)
    try:
        yield
    finally:
        _STAMP.reset(token)


def review_stamp_for(preferences: Any) -> ReviewStamp | None:
    """The house's ``[print.review_stamp]``, if it states one."""
    stated = preferences.print_options.review_stamp if preferences is not None else None
    return ReviewStamp(*stated) if stated else None


def stamp_box(size: Size) -> Rect | None:
    """The review-stamp space on ``size`` paper, or ``None`` when the set keeps none."""
    stamp = _STAMP.get()
    if stamp is None:
        return None
    x1, y0 = size[0] - stamp.right_in, stamp.bottom_in
    return x1 - stamp.width_in, y0, x1, y0 + stamp.height_in


def keep_out(size: Size) -> Rect | None:
    """:func:`stamp_box` with its clearance: draw nothing that enters this."""
    box = stamp_box(size)
    if box is None:
        return None
    c = STAMP_CLEARANCE_IN
    return box[0] - c, box[1] - c, box[2] + c, box[3] + c


def overlaps(a: Rect, b: Rect) -> bool:
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def column_floor(size: Size, x0: float, x1: float) -> float:
    """The lowest y a text column between ``x0`` and ``x1`` may reach."""
    floor = content_box(size)[1]
    box = keep_out(size)
    return max(floor, box[3]) if box and x0 < box[2] and box[0] < x1 else floor
