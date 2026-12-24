"""Landscape US Letter. Furniture uses paper inches, independent of each drawing's fit."""

from __future__ import annotations

from typing import Any

from typehaus.emit.draw.node_render import _apply_text_scale, _render_nodes
from typehaus.emit.draw.scene import Scene
from typehaus.emit.draw.scene_bounds import geometry_bounds
from typehaus.emit.draw.sheet_style import (
    BODY_HEAD,
    CAPTION,
    HEADING,
    STRIP_TITLE,
    TextRole,
    clip_text,
    text_kw,
)

LETTER = (11.0, 8.5)
LEFT, RIGHT = 0.40, 10.60
BOTTOM, TOP = 0.89, 7.16
INK, ACCENT, GRAY, RULE = "#172a31", "#16615d", "#465961", "#afbfbe"
NOTICE = "For reference only  /  Not for permit or construction  /  Do not scale"
# Small drawings retain the distinction between line weights without filling in the glass.
PEN_FACTOR = 0.54
PEN_MIN_PT = 0.32
EDGE_IN = 0.08
Box = tuple[float, float, float, float]


def text(ax: Any, x: float, y: float, words: str, role: TextRole = HEADING,
         *, color: str = INK, align: str = "left", **kw: Any) -> None:
    ax.text(x, y, words, va="center", ha=align, **text_kw(role, color=color, **kw))


def rule(ax: Any, x: float, end: float, y: float, color: str = RULE) -> None:
    ax.plot([x, end], [y, y], color=color, lw=0.7, solid_capstyle="butt")


def page(fig: Any, project: str, title: str, topic: str, number: int, total: int,
         date: str) -> Any:
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set(xlim=(0, LETTER[0]), ylim=(0, LETTER[1]))
    ax.axis("off")
    kicker = "HOUSE SUMMARY" if number == 1 else project.upper()
    text(ax, LEFT, 8.02, clip_text(kicker, 7.0, BODY_HEAD), BODY_HEAD, color=ACCENT)
    text(ax, RIGHT, 8.02, topic.upper(), BODY_HEAD, color=ACCENT, align="right")
    text(ax, LEFT, 7.61, clip_text(title, 9.0, STRIP_TITLE, 23), STRIP_TITLE, fontsize=23)
    rule(ax, LEFT, RIGHT, 7.30, INK)
    rule(ax, LEFT, RIGHT, 0.71, INK)
    text(ax, LEFT, 0.51, NOTICE, CAPTION, color=GRAY)
    text(ax, 9.1, 0.51, date, CAPTION, align="right", color=GRAY)
    text(ax, RIGHT, 0.51, f"{number:02}   /   {total:02}", BODY_HEAD, align="right")
    return ax


def small_pens(ax: Any) -> None:
    for stroke in (*ax.lines, *ax.patches):
        if stroke.get_linewidth():
            stroke.set_linewidth(max(PEN_MIN_PT, stroke.get_linewidth() * PEN_FACTOR))


def fit(scene: Scene, box: Box) -> tuple[float, float, float]:
    """Centre and model inches per paper inch. Boxes here are left, bottom, right, top."""
    bounds = geometry_bounds(scene)
    if bounds is None:
        raise ValueError(f"No geometry for {scene.name}")
    x0, y0, x1, y1 = bounds
    left, bottom, right, top = box
    per = max((x1 - x0) / (right - left - 2 * EDGE_IN),
              (y1 - y0) / (top - bottom - 2 * EDGE_IN))
    if per <= 0:
        raise ValueError(f"No extent for {scene.name}")
    return (x0 + x1) / 2, (y0 + y1) / 2, per


def drawing(fig: Any, scene: Scene, box: Box) -> Any:
    cx, cy, per = fit(scene, box)
    x, y, right, top = box
    width, height = right - x, top - y
    ax = fig.add_axes([x / LETTER[0], y / LETTER[1], width / LETTER[0], height / LETTER[1]])
    ax.axis("off")
    labels = _render_nodes(ax, scene)
    ax.set_xlim(cx - width * per / 2, cx + width * per / 2)
    ax.set_ylim(cy - height * per / 2, cy + height * per / 2)
    _apply_text_scale(fig, ax, labels)
    small_pens(ax)
    return ax


def marker(ax: Any, x: float, y: float, number: int) -> None:
    ax.scatter([x], [y], s=194, color=ACCENT, edgecolors="white", linewidths=0.9, zorder=50)
    text(ax, x, y, str(number), BODY_HEAD, color="white", align="center", zorder=51)
