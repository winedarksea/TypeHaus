"""The paper the set is on, and the scale and centre a drawing takes on it."""

from __future__ import annotations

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
from typehaus.emit.draw.sheet_geometry import viewport_box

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


#: The scale one view of a several-view sheet is drawn at (``view_sheet``). Under it a frame is
#: only as big as its drawing, so views can be placed side by side.
_VIEW_SCALE: ContextVar[tuple[float, str] | None] = ContextVar("_VIEW_SCALE", default=None)


@contextmanager
def set_view_scale(label: str) -> Iterator[None]:
    """Frame every scene built in this block at ``label``, on no more paper than it needs."""
    entry = scale_for_label(label)
    if entry is None:
        raise ValueError(f"unknown scale {label!r}")
    token = _VIEW_SCALE.set(entry)
    try:
        yield
    finally:
        _VIEW_SCALE.reset(token)


def view_scale() -> tuple[float, str] | None:
    """``(sheet inches per foot, label)`` the view being placed is held to, if any."""
    return _VIEW_SCALE.get()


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
    view = viewport_box(size, notes_panel=bool(scene.notes))
    reserve_at = reserve if callable(reserve) else lambda _s: reserve or (0.0, 0.0, 0.0, 0.0)
    u0, z0, u1, z1 = bounds
    span_u, span_z = max(u1 - u0, 1e-6), max(z1 - z0, 1e-6)

    def room(at_scale: float) -> tuple[float, float]:
        west, east, south, north = reserve_at(at_scale)
        return view[2] - west - east, view[3] - south - north

    def fits(at_scale: float) -> bool:
        width, height = room(at_scale)
        return span_u / 12.0 * at_scale <= width and span_z / 12.0 * at_scale <= height

    held = view_scale()
    if held is not None:
        scale, label = held
        west, east, south, north = reserve_at(scale)
        view = (0.0, 0.0, span_u / 12.0 * scale + west + east,
                span_z / 12.0 * scale + south + north)
    elif scale_label is None:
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
