"""Which jamb a leaf hangs on and which way it works, from the authored words.

``Door.hinge`` / ``Window.hinge`` and ``Door.swing`` name plan sides (project north, like
``SlabFall.toward``), so they survive a host wall redrawn the other way. Everything
downstream reads the result on ``ResolvedOpening``: ``hand`` for the words, ``flip_hinge`` /
``flip_swing`` for the same facts as signs along the host axis.

An unauthored side takes the default: the END-node jamb, and the wall's left normal. A word
on an operation with no such side (a bifold's hinge) is inert, so trying a type and going
back loses nothing. A window's swing is never authored: its operation decides it.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from typehaus.model.enums import DoorOperation, WindowOperation

_VECTOR = {"north": (0.0, 1.0), "south": (0.0, -1.0), "east": (1.0, 0.0), "west": (-1.0, 0.0)}
_OPPOSITE = {"north": "south", "south": "north", "east": "west", "west": "east"}

#: A word this near square to the line it picks an end of (within ~6°) picks neither.
_MIN_COMPONENT = 0.1

#: Doors with one hinge jamb, or one jamb the leaf parks toward.
_HINGED_DOORS = {DoorOperation.SWING.value, DoorOperation.POCKET.value}
#: A pocket leaf stays in the wall; every other door works toward one side of it.
_SIDED_DOORS = {op.value for op in DoorOperation} - {DoorOperation.POCKET.value}
_HINGED_WINDOWS = {WindowOperation.CASEMENT.value, WindowOperation.TILT_TURN.value,
                   WindowOperation.SLIDER.value}
_OUT_WINDOWS = {WindowOperation.CASEMENT.value, WindowOperation.AWNING.value}


@dataclass(frozen=True)
class OpeningHand:
    """The sides in use, as plan words. ``None`` where the operation has no such side.

    ``*_opposite`` is the word that flips it; ``*_stated`` is False for a default in use.
    """

    hinge: str | None = None
    hinge_opposite: str | None = None
    hinge_stated: bool = False
    swing: str | None = None
    swing_opposite: str | None = None
    swing_stated: bool = False


@dataclass(frozen=True)
class HandResult:
    hand: OpeningHand
    flip_hinge: bool
    flip_swing: bool
    #: ``(field, word)`` for each word square to the line it should pick an end of.
    unusable: tuple[tuple[str, str], ...] = ()


def opening_operation(plan, el) -> str | None:  # noqa: ANN001
    """How ``el``'s leaf moves, off its type. An untyped door swings, as it always has."""
    is_door = el.element_kind == "Door"
    if not is_door and el.element_kind != "Window":
        return None
    types = plan.library.door_types if is_door else plan.library.window_types
    spec = next((t for t in types if t.tag == el.type_ref), None)
    operation = getattr(spec, "operation", None)
    value = getattr(operation, "value", operation)
    return str(value) if value else ("swing" if is_door else None)


def opening_hand(el, operation: str | None, axis, outward=None) -> HandResult:  # noqa: ANN001
    """Resolve ``el``'s words on a host ``axis``; ``outward`` is the wall's outward normal."""
    (sx, sy), (ex, ey) = axis
    run = math.hypot(ex - sx, ey - sy) or 1.0
    tangent = ((ex - sx) / run, (ey - sy) / run)
    left = (-tangent[1], tangent[0])
    is_door = el.element_kind == "Door"
    unusable: list[tuple[str, str]] = []

    def side(field: str, default: tuple[float, float]) -> tuple[str, bool, bool]:
        word = getattr(el, field, None)
        if word is not None:
            along = _dot(_VECTOR[word], default)
            if abs(along) >= _MIN_COMPONENT:
                return word, True, along < 0
            unusable.append((field, word))
        return _nearest_word(default), False, False

    facts: dict = {}
    flip_hinge = flip_swing = False
    if operation in (_HINGED_DOORS if is_door else _HINGED_WINDOWS):
        word, stated, flip_hinge = side("hinge", tangent)
        facts.update(hinge=word, hinge_opposite=_OPPOSITE[word], hinge_stated=stated)
    if is_door and operation in _SIDED_DOORS:
        word, stated, flip_swing = side("swing", left)
        facts.update(swing=word, swing_opposite=_OPPOSITE[word], swing_stated=stated)
    elif not is_door and outward is not None:
        out_is_left = _dot(outward, left) > 0
        if operation in _OUT_WINDOWS:
            flip_swing = not out_is_left
        elif operation == WindowOperation.TILT_TURN.value:
            flip_swing = out_is_left
    return HandResult(OpeningHand(**facts), flip_hinge, flip_swing, tuple(unusable))


def words_to_pin(plan, el, axis) -> dict[str, str]:  # noqa: ANN001
    """The sides ``el`` has on the default, as fields: what to author before its wall reverses."""
    hand = opening_hand(el, opening_operation(plan, el), axis).hand
    return {field: getattr(hand, field) for field in ("hinge", "swing")
            if getattr(hand, field) and not getattr(hand, f"{field}_stated")}


def words_unusable_on(plan, el, axis) -> tuple[str, ...]:  # noqa: ANN001
    """The authored fields of ``el`` that would pick neither end on a wall along ``axis``."""
    result = opening_hand(el, opening_operation(plan, el), axis)
    return tuple(field for field, _word in result.unusable)


def _dot(a: tuple[float, float], b: tuple[float, float]) -> float:
    return a[0] * b[0] + a[1] * b[1]


def _nearest_word(vector: tuple[float, float]) -> str:
    return max(_VECTOR, key=lambda word: round(_dot(_VECTOR[word], vector), 9))


__all__ = ["HandResult", "OpeningHand", "opening_hand", "opening_operation",
           "words_to_pin", "words_unusable_on"]
