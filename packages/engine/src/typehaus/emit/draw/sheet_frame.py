"""Where a drawing sits on its sheet: the viewport, the notes column, the scale chosen."""

from __future__ import annotations

import textwrap
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from contextvars import ContextVar

from typehaus.emit.draw.paper import (
    ARCH_SCALES,
    ENG_SCALES,
    FIT_LABEL,
    LEDGER,
    NTS_LABEL,
    fit_scale,
    scale_for_label,
)
from typehaus.emit.draw.scene import Frame, Scene
from typehaus.emit.draw.scene_bounds import _scene_bounds
from typehaus.emit.draw.title_block import _MARGIN, TITLE_W
from typehaus.emit.draw.typography import NOTES_PT, wrap_columns_for

_VIEW_PAD = 0.10     # air between chrome and the drawing viewport, inches
_BAR_LANE = 0.30     # reserved strip below the viewport for the graphic scale bar
_NOTES_W = 3.4       # reserved right-hand notes panel width, inches
_NOTES_PT = NOTES_PT  # fixed notes lettering size, points (monospace)
# Shrink applied when nothing on the ladder fits and the drawing is fitted to the page, so
# linework and its lettering clear the border instead of touching it.
_FIT_PAD = 1.04

#: Paper inches (west, east, south, north) outside a drawing, or a function of the scale.
Reserve = tuple[float, float, float, float] | Callable[[float], tuple[float, float, float, float]]

#: The paper the *set currently being written* is on. A schedule page composes its own
#: matplotlib figure inside ``schedules/`` and names a preset there, which is the right
#: place for "this sheet is portrait" and the wrong place for "this set is 24x36". The set
#: writer parks its paper here (``set_paper``) and ``schedule_sheet`` resolves the two: the
#: caller's size decides the *orientation*, this decides the *size*.
_SET_PAPER: ContextVar[tuple[float, float]] = ContextVar("_SET_PAPER", default=LEDGER)


@contextmanager
def set_paper(paper: tuple[float, float]) -> Iterator[None]:
    """Make ``paper`` the paper every ``schedule_sheet`` in this block composes onto."""
    token = _SET_PAPER.set(paper)
    try:
        yield
    finally:
        _SET_PAPER.reset(token)


def current_paper() -> tuple[float, float]:
    """The landscape paper the set being written is on (``LEDGER`` outside ``set_paper``)."""
    return _SET_PAPER.get()


def viewport_box(size: tuple[float, float], notes_panel: bool = False,
                 ) -> tuple[float, float, float, float]:
    """(x, y, w, h) of the drawing viewport in paper inches: sheet minus chrome.

    A ``_BAR_LANE`` strip below the viewport is reserved for the graphic scale bar, so
    the bar never sits on top of scene content (legends and dimension strings routinely
    occupy a drawing's bottom-left corner).
    """
    width, height = size
    x = _MARGIN + _VIEW_PAD
    # No title strip along the bottom on a scene sheet — the block is on the right edge
    # (``TITLE_W``), where this sheet has room to spare. Only the scale-bar lane is here.
    y = _MARGIN + _VIEW_PAD + _BAR_LANE
    w = width - _MARGIN - _VIEW_PAD - x - TITLE_W - _VIEW_PAD
    h = height - _MARGIN - _VIEW_PAD - y
    if notes_panel:
        w -= _NOTES_W + _VIEW_PAD
    return (x, y, w, h)


def frame_for_scene(scene: Scene, size: tuple[float, float] = LEDGER, *,
                    scale_label: str | None = None,
                    reserve: Reserve | None = None,
                    ) -> Frame | None:
    """The paper a plan/elevation/section lands on, decided before anything is drawn.

    ``compose_sheet`` already made this decision internally for the permit set. Pulling it
    out means a caller can ask *which* scale a sheet got without composing it, and can
    force one: ``scale_label`` takes an ``ARCH_SCALES``/``ENG_SCALES`` label, or ``"fit"``
    to fill the viewport under an honest N.T.S. A forced scale larger than fits is
    honoured and overflows — that is what asking for it means, and the alternative
    (silently substituting a smaller one) is the lie the truth rule exists to prevent.

    ``reserve`` is paper the annotation needs outside the drawing — fixed, or per scale for a
    plan that already overhangs its tiers' wall faces. The largest rung that fits wins.

    ``None`` when the scene has no measurable geometry: there is nothing to place, so the
    frameless fit stays the right answer and the caller keeps it.
    """
    bounds = _scene_bounds(scene)
    if bounds is None:
        return None
    view = viewport_box(size, notes_panel=bool(_scene_note_lines(scene)))
    reserve_at = reserve if callable(reserve) else lambda _s: reserve or (0.0, 0.0, 0.0, 0.0)
    u0, z0, u1, z1 = bounds
    span_u, span_z = max(u1 - u0, 1e-6), max(z1 - z0, 1e-6)

    def room(at_scale: float) -> tuple[float, float]:
        west, east, south, north = reserve_at(at_scale)
        return view[2] - west - east, view[3] - south - north

    def fits(at_scale: float) -> bool:
        width, height = room(at_scale)
        return span_u / 12.0 * at_scale <= width and span_z / 12.0 * at_scale <= height

    if scale_label is None:
        scale, label = next(((s, name) for s, name in (*ARCH_SCALES, *ENG_SCALES)
                             if fits(s)), (None, NTS_LABEL))
    elif "".join(scale_label.split()).lower() == FIT_LABEL:
        scale, label = None, NTS_LABEL
    else:
        entry = scale_for_label(scale_label)
        if entry is None:
            raise ValueError(f"unknown scale {scale_label!r} — expected one of "
                             f"{', '.join(name for _s, name in ARCH_SCALES)}, "
                             f"{', '.join(name for _s, name in ENG_SCALES)}, or "
                             f"{FIT_LABEL!r}")
        scale, label = entry
    if scale is None:
        scale, label = fit_scale(span_u, span_z, *room(ENG_SCALES[-1][0]), _FIT_PAD), NTS_LABEL
    west, east, south, north = reserve_at(scale)
    model_per_paper = 12.0 / scale
    center = ((u0 + u1 + (east - west) * model_per_paper) / 2.0,
              (z0 + z1 + (north - south) * model_per_paper) / 2.0)
    return Frame(paper=size, viewport=view, center=center, scale=scale, scale_label=label)


def _scene_note_lines(scene: Scene) -> list[str]:
    """Wrapped lines for ``Scene.notes`` (str or iterable of str); [] when absent.

    Scene-level notes are optional sheet text authored beside the drawing; the composer
    reserves a right-hand panel for them at fixed lettering size rather than letting them
    inflate the drawing's model-space bounds.

    The wrap width is computed from ``_NOTES_W`` and ``NOTES_PT`` rather than being the
    hand-tuned 40 it was, so the panel's width and the column it wraps to cannot drift
    apart — the same ``wrap_columns_for`` the card path uses.
    """
    notes = getattr(scene, "notes", None)
    if not notes:
        return []
    columns = wrap_columns_for(_NOTES_W, NOTES_PT)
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
