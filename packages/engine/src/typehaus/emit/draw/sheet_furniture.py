"""The scale bar, north arrow and notes panel a composed sheet carries."""

from __future__ import annotations

import logging
import math
import re
from typing import TYPE_CHECKING

from typehaus.emit.draw.print_report import report
from typehaus.emit.draw.scene import Scene
from typehaus.emit.draw.sheet_geometry import (
    BAR_LANE_IN,
    NOTES_W_IN,
    PAD_IN,
    column_floor,
    keep_out,
)
from typehaus.emit.draw.sheet_style import BODY, CAPTION, HEADING, INK, text_kw, wrap_text
from typehaus.resolve.compass import plan_vector_for_true_bearing

if TYPE_CHECKING:  # pragma: no cover
    from typehaus.resolve.model import ResolvedModel

_LOG = logging.getLogger(__name__)


# --- graphic scale bar --------------------------------------------------------

# Candidate segment lengths in feet; a bar is 4 alternating segments.
_SEGMENT_FT = (50.0, 20.0, 10.0, 5.0, 4.0, 2.0, 1.0, 0.5, 0.25)
_BAR_SEGMENTS = 4
_BAR_H_IN = 0.08
_BAR_LABEL_IN = 2.5  #: room for the scale's name after the bar


def _draw_scale_bar(fig, scale_in_per_ft: float, scale_label: str,
                    view: tuple[float, float, float, float],
                    size: tuple[float, float]) -> None:
    """Alternating filled/open graphic scale in the reserved lane below the viewport.

    Drawn in paper inches, so a segment of ``f`` feet is exactly ``f * scale`` sheet
    inches long — a reader with a ruler can check the sheet against the bar directly.
    Living in the chrome lane (not the viewport) means it can never sit on top of scene
    content.
    """
    # Budget ~30% of the viewport width for the whole bar.
    width = view[2]
    stamp = keep_out(size)
    if stamp and stamp[1] < view[1]:  # the lane runs under it: stop the bar and its label short
        width = min(width, max(1.0, stamp[0] - view[0] - _BAR_LABEL_IN))
    budget_ft = min(view[2] * 0.30, width) / scale_in_per_ft
    bx = view[0]
    by = view[1] - BAR_LANE_IN + 0.14                   # inside the reserved lane
    ax = paper_axes(fig, size)
    end = scale_bar(ax, bx, by, scale_in_per_ft, budget_ft)
    ax.text(end + 0.15, by + _BAR_H_IN / 2.0,
            f"SCALE {scale_label}", ha="left", va="center",
            **text_kw(CAPTION, color=INK))


def paper_axes(fig, size: tuple[float, float]):
    """A clear full-sheet axes whose unit is the paper inch."""
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0], zorder=4)
    ax.set_xlim(0.0, size[0])
    ax.set_ylim(0.0, size[1])
    ax.axis("off")
    ax.patch.set_visible(False)
    return ax


def _segment_ft(budget_ft: float) -> float:
    return next((s for s in _SEGMENT_FT if s * _BAR_SEGMENTS <= budget_ft), _SEGMENT_FT[-1])


def bar_length(scale_in_per_ft: float, budget_ft: float) -> float:
    """Paper inches :func:`scale_bar` takes for the same budget."""
    return _BAR_SEGMENTS * _segment_ft(budget_ft) * scale_in_per_ft


def scale_bar(ax, bx: float, by: float, scale_in_per_ft: float, budget_ft: float) -> float:
    """The bar and its figures at ``(bx, by)`` in :func:`paper_axes`; returns its right end."""
    from matplotlib.patches import Rectangle

    segment_ft = _segment_ft(budget_ft)
    seg_w = segment_ft * scale_in_per_ft              # paper inches per segment
    for i in range(_BAR_SEGMENTS):
        ax.add_patch(Rectangle((bx + i * seg_w, by), seg_w, _BAR_H_IN,
                               facecolor=INK if i % 2 == 0 else "white",
                               edgecolor=INK, linewidth=0.6))
    for i in range(_BAR_SEGMENTS + 1):
        ax.text(bx + i * seg_w, by - 0.04, _ft_label(i * segment_ft),
                ha="center", va="top", **text_kw(CAPTION, color=INK))
    return bx + _BAR_SEGMENTS * seg_w


def draw_foot_bar(ax, scale_in_per_ft: float, *, right: float, y: float) -> None:
    """A small two-segment graphic scale ending at ``right``, on paper-inch axes."""
    from matplotlib.patches import Rectangle

    feet = next((s for s in _SEGMENT_FT if 0.7 <= s * scale_in_per_ft <= 2.0), 10.0)
    seg = feet * scale_in_per_ft
    for i in range(2):
        x = right - (2 - i) * seg
        ax.add_patch(Rectangle((x, y - 0.08), seg, 0.08, facecolor=INK if i == 0 else "white",
                               edgecolor=INK, linewidth=0.6))
    for i in range(3):
        ax.text(right - (2 - i) * seg, y - 0.12, _ft_label(i * feet), ha="center", va="top",
                **text_kw(CAPTION, color=INK))


def _ft_label(feet: float) -> str:
    if feet == 0:
        return "0"
    if feet < 1.0 or feet != int(feet):
        return f"{feet * 12:g}\""
    return f"{int(feet)}'"


# --- north arrow --------------------------------------------------------------


def _draw_north_arrow(fig, model: ResolvedModel, view, size, turn: float = 0.0) -> None:
    """A circled north arrow, top-right inside the viewport, rotated by true north.

    Direction comes from ``compass.plan_vector_for_true_bearing(0, site)``, so every plan
    sheet agrees on where true north points. Drawn as sheet furniture (its own small
    axes) rather than an IR Symbol — ``pdf_writer`` has no "north-arrow" glyph and an
    unknown symbol name falls through to the window-glass bar.
    """
    diameter = 0.55  # paper inches
    x = view[0] + view[2] - diameter - 0.12
    y = view[1] + view[3] - diameter - 0.12
    ax = fig.add_axes([x / size[0], y / size[1], diameter / size[0], diameter / size[1]],
                      zorder=6)
    ax.set_xlim(-1.6, 1.6)
    ax.set_ylim(-1.6, 1.6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.patch.set_visible(False)
    dx, dy = plan_vector_for_true_bearing(0.0, model.plan.project.site)
    cos, sin = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    dx, dy = dx * cos - dy * sin, dx * sin + dy * cos
    from matplotlib.patches import Circle

    ax.add_patch(Circle((0.0, 0.0), 1.0, fill=False, edgecolor=INK, linewidth=0.8))
    ax.annotate("", xy=(dx * 0.82, dy * 0.82), xytext=(-dx * 0.55, -dy * 0.55),
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.2))
    ax.text(dx * (1.30 + 0.25 * abs(dx)), dy * 1.30, "N", ha="center", va="center",
            **text_kw(HEADING))


def _scene_note_lines(scene: Scene) -> list[str]:
    """Wrapped lines for ``Scene.notes`` (str or iterable of str); [] when absent."""
    notes = getattr(scene, "notes", None)
    if not notes:
        return []
    lines: list[str] = []
    for block in [notes] if isinstance(notes, str) else notes:
        for raw in str(block).splitlines():
            lines += note_paragraph(raw)
    return lines


def note_paragraph(raw: str) -> list[str]:
    """One note wrapped to the notes column, a bullet or keyed note hanging under its text;
    a list's own lines (``Order:\\n1. ...``) each start afresh."""
    stripped = raw.strip()
    if "\n" in stripped:
        head, *rows = stripped.split("\n")
        return [*note_paragraph(head), *(line for row in rows for line in wrap_text(
            row, NOTES_W_IN, BODY, hanging="    "))]
    hanging = "   " if stripped.startswith("• ") else "      " if re.match(r"K\d", stripped) else ""
    return wrap_text(stripped, NOTES_W_IN, BODY, hanging=hanging)


#: Line pitch of a notes column, paper inches.
NOTE_STEP_IN = BODY.pt * 1.4 / 72.0


def _draw_notes_panel(fig, lines: list[str], view, size) -> None:
    left = view[0] + view[2] + PAD_IN
    top = view[1] + view[3] - 0.10
    x = left / size[0]
    fig.text(x, top / size[1], "NOTES", va="top", **text_kw(HEADING))
    y = top - 2.0 * NOTE_STEP_IN
    floor = column_floor(size, left, left + NOTES_W_IN) + NOTE_STEP_IN
    for index, line in enumerate(lines):
        if y <= floor:
            report(_LOG, "lost", f"{len(lines) - index} line(s) of notes",
                   "past the foot of the notes column",
                   "notes column: %d line(s) did not fit", len(lines) - index)
            fig.text(x, y / size[1], "…", va="top", **text_kw(BODY))
            break
        fig.text(x, y / size[1], line, va="top", **text_kw(BODY))
        y -= NOTE_STEP_IN
