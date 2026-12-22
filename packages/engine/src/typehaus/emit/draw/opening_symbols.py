"""How an opening operates, in lines: one source for the schedules and the elevations."""

from __future__ import annotations

from dataclasses import dataclass

from typehaus.model.enums import WindowOperation


def swing_line(x0: float, y0: float, x1: float, y1: float,
                hinge: str) -> tuple[tuple[float, float], ...]:
    """Two lines from the far corners that meet at the hinge."""
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    return {"left": ((x1, y0), (x0, my), (x1, y1)), "right": ((x0, y0), (x1, my), (x0, y1)),
            "bottom": ((x0, y1), (mx, y0), (x1, y1)),
            "top": ((x0, y0), (mx, y1), (x1, y0))}[hinge]


@dataclass(frozen=True)
class OperationLine:
    points: tuple[tuple[float, float], ...]
    dashed: bool = False   #: opens inward
    rail: bool = False     #: a meeting rail or stile, not a swing line


def window_operation(operation: WindowOperation, hinge: str | None, x0: float, y0: float,
                     x1: float, y1: float) -> tuple[OperationLine, ...]:
    """How a window opens, for the type elevations and the building elevations alike.

    ``hinge`` is ``"left"``/``"right"`` as drawn; ``None`` where it is not stated, and then no
    side-hung line is drawn. A tilt-turn is also hung at the sill."""
    box, mx, my = (x0, y0, x1, y1), (x0 + x1) / 2, (y0 + y1) / 2
    tilt_turn = operation == WindowOperation.TILT_TURN
    lines = []
    if (tilt_turn or operation == WindowOperation.CASEMENT) and hinge:
        lines.append(OperationLine(swing_line(*box, hinge), tilt_turn))
    if tilt_turn:
        lines.append(OperationLine(swing_line(*box, "bottom"), True))
    if operation == WindowOperation.AWNING:
        lines.append(OperationLine(swing_line(*box, "top")))
    if operation == WindowOperation.DOUBLE_HUNG:
        lines.append(OperationLine(((x0, my), (x1, my)), rail=True))
    if operation == WindowOperation.SLIDER:
        lines.append(OperationLine(((mx, y0), (mx, y1)), rail=True))
    return tuple(lines)
