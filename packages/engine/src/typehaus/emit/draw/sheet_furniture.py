"""The scale bar, north arrow and notes panel a composed sheet carries."""

from __future__ import annotations

import textwrap
from typing import TYPE_CHECKING

from typehaus.emit.draw.scene import Scene
from typehaus.emit.draw.sheet_geometry import (
    BAR_LANE_IN,
    NOTES_W_IN,
    PAD_IN,
    column_floor,
    keep_out,
)
from typehaus.emit.draw.title_block import _INK
from typehaus.emit.draw.typography import NOTES_PT, wrap_columns_for
from typehaus.resolve.compass import plan_vector_for_true_bearing

if TYPE_CHECKING:  # pragma: no cover
    from typehaus.resolve.model import ResolvedModel


# --- graphic scale bar --------------------------------------------------------

# Candidate segment lengths in feet; a bar is 4 alternating segments.
_SEGMENT_FT = (50.0, 20.0, 10.0, 5.0, 4.0, 2.0, 1.0, 0.5, 0.25)
_BAR_SEGMENTS = 4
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
    from matplotlib.patches import Rectangle

    # Budget ~30% of the viewport width for the whole bar.
    width = view[2]
    stamp = keep_out(size)
    if stamp and stamp[1] < view[1]:  # the lane runs under it: stop the bar and its label short
        width = min(width, max(1.0, stamp[0] - view[0] - _BAR_LABEL_IN))
    budget_ft = min(view[2] * 0.30, width) / scale_in_per_ft
    segment_ft = next((s for s in _SEGMENT_FT if s * _BAR_SEGMENTS <= budget_ft),
                      _SEGMENT_FT[-1])
    seg_w = segment_ft * scale_in_per_ft              # paper inches per segment
    bar_h = 0.10
    bx = view[0]
    by = view[1] - BAR_LANE_IN + 0.11                   # inside the reserved lane

    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0], zorder=4)
    ax.set_xlim(0.0, size[0])
    ax.set_ylim(0.0, size[1])
    ax.axis("off")
    ax.patch.set_visible(False)
    for i in range(_BAR_SEGMENTS):
        ax.add_patch(Rectangle((bx + i * seg_w, by), seg_w, bar_h,
                               facecolor=_INK if i % 2 == 0 else "white",
                               edgecolor=_INK, linewidth=0.6))
    for i in range(_BAR_SEGMENTS + 1):
        ax.text(bx + i * seg_w, by - 0.03, _ft_label(i * segment_ft), fontsize=5.5,
                family="monospace", ha="center", va="top", color=_INK)
    ax.text(bx + _BAR_SEGMENTS * seg_w + 0.15, by + bar_h / 2.0,
            f"SCALE {scale_label}", fontsize=6, family="monospace", ha="left",
            va="center", color=_INK)


def _ft_label(feet: float) -> str:
    if feet == 0:
        return "0"
    if feet < 1.0 or feet != int(feet):
        return f"{feet * 12:g}\""
    return f"{int(feet)}'"


# --- north arrow --------------------------------------------------------------


def _draw_north_arrow(fig, model: ResolvedModel, view, size) -> None:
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
    from matplotlib.patches import Circle

    ax.add_patch(Circle((0.0, 0.0), 1.0, fill=False, edgecolor="#204070", linewidth=0.8))
    ax.annotate("", xy=(dx * 0.82, dy * 0.82), xytext=(-dx * 0.55, -dy * 0.55),
                arrowprops=dict(arrowstyle="-|>", color="#204070", lw=1.2))
    ax.text(dx * 1.30, dy * 1.30, "N", fontsize=8, family="monospace", ha="center",
            va="center", color="#204070", weight="bold")


def _scene_note_lines(scene: Scene) -> list[str]:
    """Wrapped lines for ``Scene.notes`` (str or iterable of str); [] when absent.

    Scene-level notes are optional sheet text authored beside the drawing; the composer
    reserves a right-hand panel for them at fixed lettering size rather than letting them
    inflate the drawing's model-space bounds.

    The wrap width is computed from ``NOTES_W_IN`` and ``NOTES_PT`` rather than being the
    hand-tuned 40 it was, so the panel's width and the column it wraps to cannot drift
    apart — the same ``wrap_columns_for`` the card path uses.
    """
    notes = getattr(scene, "notes", None)
    if not notes:
        return []
    columns = wrap_columns_for(NOTES_W_IN, NOTES_PT)
    blocks = [notes] if isinstance(notes, str) else list(notes)
    lines: list[str] = []
    for block in blocks:
        for raw in str(block).splitlines():
            stripped = raw.strip()
            if not stripped:
                lines.append("")
                continue
            indent = "  " if stripped.startswith("• ") else ""
            lines.extend(textwrap.wrap(stripped, width=columns,
                                       subsequent_indent=indent) or [stripped])
    return lines


def _draw_notes_panel(fig, lines: list[str], view, size) -> None:
    x_in = view[0] + view[2] + PAD_IN
    top_in = view[1] + view[3] - 0.10
    step_in = NOTES_PT * 1.5 / 72.0
    x = x_in / size[0]
    fig.text(x, top_in / size[1], "NOTES", fontsize=NOTES_PT, family="monospace",
             va="top", weight="bold", color=_INK)
    y_in = top_in - 2.0 * step_in
    floor = column_floor(size, x_in, x_in + NOTES_W_IN)
    for line in lines:
        if y_in <= floor:
            fig.text(x, y_in / size[1], "…", fontsize=NOTES_PT, family="monospace",
                     va="top", color=_INK)
            break
        fig.text(x, y_in / size[1], line, fontsize=NOTES_PT, family="monospace",
                 va="top", color=_INK)
        y_in -= step_in
