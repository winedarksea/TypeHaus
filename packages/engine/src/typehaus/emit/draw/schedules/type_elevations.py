"""Every window and door type drawn to one scale, under its schedule mark."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field

from typehaus.emit.draw.schedule_block import DrawnBlock, DrawnCell, Stroke
from typehaus.emit.draw.sheet_style import DIMENSION_PEN, OBJECT_PEN, PROFILE_PEN
from typehaus.model.enums import DoorOperation, WindowOperation
from typehaus.quantities import M_PER_FT

WINDOW_SCALE = (0.75, "3/4\" = 1'-0\"")
DOOR_SCALE = WINDOW_SCALE
ELEVATIONS_IN = 14.0        #: half a 24x36 sheet, to stand beside the schedule
_SCHEMATIC_FACE_M = 0.075   #: ``WindowType.frame_face_width`` unset
_ARROW_IN = 0.07
_LETTER_IN = 0.16           #: from an edge to lettering set inside it
_FLOOR_PAST_IN = 0.12


@dataclass
class _Pen:
    """Strokes in metres off one lower-left corner, kept in paper inches."""

    per_m: float
    strokes: list[Stroke] = field(default_factory=list)

    def line(self, *points: tuple[float, float], pen: float = DIMENSION_PEN,
             closed: bool = False, dashed: bool = False) -> None:
        self.strokes.append(Stroke(tuple((x * self.per_m, y * self.per_m) for x, y in points),
                                   pen, closed, dashed))

    def rect(self, x0: float, y0: float, x1: float, y1: float, pen: float = OBJECT_PEN,
             dashed: bool = False) -> None:
        self.line((x0, y0), (x1, y0), (x1, y1), (x0, y1), pen=pen, closed=True, dashed=dashed)

    def arrow(self, x0: float, y0: float, x1: float, y1: float) -> None:
        """An arrow along x or y, its head at the second point."""
        a = _ARROW_IN / self.per_m
        back = a if x0 + y0 > x1 + y1 else -a
        self.line((x0, y0), (x1, y1))
        wings = ((x1 + back, y1 + a / 2), (x1 + back, y1 - a / 2)) if y0 == y1 else (
            (x1 + a / 2, y1 + back), (x1 - a / 2, y1 + back))
        self.line(wings[0], (x1, y1), wings[1])

    def swing(self, x0: float, y0: float, x1: float, y1: float, hinge: str,
              dashed: bool = True) -> None:
        """Two lines from the far corners that meet at the hinge."""
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        far = {"left": ((x1, y0), (x0, my), (x1, y1)), "right": ((x0, y0), (x1, my), (x0, y1)),
               "bottom": ((x0, y1), (mx, y0), (x1, y1)), "top": ((x0, y0), (mx, y1), (x1, y0))}
        self.line(*far[hinge], dashed=dashed)


def _face(spec, name: str) -> float:
    found = getattr(spec, name, None) or getattr(spec, "frame_face_width", None)
    return found.meters if found is not None else _SCHEMATIC_FACE_M


def window_cell(spec, frame: tuple[float, float], caption: Sequence[str],
                hinge: str | None) -> DrawnCell:
    """One unit from outdoors. ``hinge`` is ``"left"``/``"right"``, ``None`` where its windows
    differ or state none: then no side-hung lines are drawn."""
    width, height = frame
    pen = _Pen(WINDOW_SCALE[0] / M_PER_FT)
    operation = getattr(spec, "operation", WindowOperation.FIXED)
    jamb, head, sill = (_face(spec, f) for f in
                        ("frame_face_width", "frame_head_face_width", "frame_sill_face_width"))
    pen.rect(0.0, 0.0, width, height, PROFILE_PEN)
    x0, y0, x1, y1 = jamb, sill, width - jamb, height - head
    lites = max(getattr(spec, "lites", 1), 1)
    bar = getattr(spec, "mullion_face_width", None)
    bar_m = bar.meters if bar is not None else 2.0 * jamb
    lite = (x1 - x0 - (lites - 1) * bar_m) / lites
    for k in range(lites):
        left = x0 + k * (lite + bar_m)
        pen.rect(left, y0, left + lite, y1)
    sash = getattr(spec, "sash_face_width", None)
    if sash is not None and sash.meters > 0 and operation != WindowOperation.FIXED:
        s = sash.meters
        pen.rect(x0 + s, y0 + s, x1 - s, y1 - s, DIMENSION_PEN)
    inward = operation == WindowOperation.TILT_TURN
    if operation in (WindowOperation.CASEMENT, WindowOperation.TILT_TURN) and hinge:
        pen.swing(x0, y0, x1, y1, hinge, dashed=inward)
    if operation == WindowOperation.TILT_TURN:
        pen.swing(x0, y0, x1, y1, "bottom")
    if operation == WindowOperation.AWNING:
        pen.swing(x0, y0, x1, y1, "top", dashed=False)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    if operation == WindowOperation.DOUBLE_HUNG:
        pen.line((x0, my), (x1, my), pen=OBJECT_PEN)
        pen.arrow(mx, y0 + (my - y0) * 0.3, mx, y0 + (my - y0) * 0.7)
        pen.arrow(mx, y1 - (y1 - my) * 0.3, mx, y1 - (y1 - my) * 0.7)
    if operation == WindowOperation.SLIDER:
        pen.line((mx, y0), (mx, y1), pen=OBJECT_PEN)
        pen.arrow(x0 + (mx - x0) * 0.3, my, x0 + (mx - x0) * 0.7, my)
    inside = ()
    if getattr(spec, "tempered", False):
        inside = ((mx * pen.per_m, my * pen.per_m, "T"),)
    return DrawnCell(width * pen.per_m, height * pen.per_m, tuple(pen.strokes), tuple(caption),
                     inside)


def door_cell(spec, size: tuple[float, float], caption: Sequence[str],
              hand: str | None) -> DrawnCell:
    """One door's leaf from its secure side; ``hand`` is ``None`` where its doors differ."""
    width, height = size
    pen = _Pen(DOOR_SCALE[0] / M_PER_FT)
    past = _FLOOR_PAST_IN / pen.per_m
    operation = getattr(spec, "operation", DoorOperation.SWING)
    pen.line((-past, 0.0), (width + past, 0.0), pen=PROFILE_PEN)
    mid, high = width / 2, height * 0.45
    leaves = {DoorOperation.DOUBLE_SWING: 2, DoorOperation.SLIDE: 2, DoorOperation.BIFOLD: 4}
    count = leaves.get(operation, 1)
    for k in range(count):
        pen.rect(width * k / count, 0.0, width * (k + 1) / count, height,
                 PROFILE_PEN if count == 1 else OBJECT_PEN)
    away = hand is not None and not hand.endswith("R")
    if operation == DoorOperation.SWING and hand:
        pen.swing(0.0, 0.0, width, height, "left" if hand.startswith("L") else "right", away)
    elif operation == DoorOperation.DOUBLE_SWING and hand:
        pen.swing(0.0, 0.0, mid, height, "left", hand == "PAIR")
        pen.swing(mid, 0.0, width, height, "right", hand == "PAIR")
    elif operation == DoorOperation.SLIDE:
        pen.arrow(mid * 0.3, high, mid * 0.7, high)
        pen.arrow(width - mid * 0.3, high, width - mid * 0.7, high)
    elif operation == DoorOperation.POCKET:
        pen.arrow(width * 0.7, high, width * 0.3, high)
    elif operation == DoorOperation.BIFOLD:
        pen.arrow(width * 0.45, high, width * 0.3, high)
        pen.arrow(width * 0.55, high, width * 0.7, high)
    elif operation == DoorOperation.OVERHEAD:
        pen.arrow(mid, height * 0.3, mid, height * 0.6)
    words = []
    if getattr(spec, "glazed", False):
        words = ["GLASS", "T"] if getattr(spec, "tempered", False) else ["GLASS"]
    centres = [width * (k + 0.5) / count for k in range(count)] if count == 2 else [mid]
    inside = tuple((x * pen.per_m, height * pen.per_m - _LETTER_IN * (1.3 + k), word)
                   for x in centres for k, word in enumerate(words))
    return DrawnCell(width * pen.per_m, height * pen.per_m, tuple(pen.strokes), tuple(caption),
                     inside)


def elevation_block(title: str, cells: Sequence[DrawnCell], scale: tuple[float, str],
                    notes: Sequence[str], measure: float | None = None) -> DrawnBlock:
    return DrawnBlock(title, tuple(cells), *scale, notes=tuple(notes), measure=measure)
