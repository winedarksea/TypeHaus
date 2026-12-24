"""How the lot lies on the C-101 paper: plan metres to drawing inches, with a quarter turn where
that prints a deep lot larger. The north arrow turns with it (``Scene.plan_turn``).
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar

from shapely import affinity
from shapely.geometry import Polygon
from shapely.geometry.base import BaseGeometry

from typehaus.quantities import M_PER_IN

#: Quarter turns counterclockwise: -1, 0 or 1.
_TURN: ContextVar[int] = ContextVar("_TURN", default=0)


@contextmanager
def turned(quarters: int) -> Iterator[None]:
    token = _TURN.set(quarters)
    try:
        yield
    finally:
        _TURN.reset(token)


def to_in(at: tuple[float, float]) -> tuple[float, float]:
    x, y, quarters = at[0] / M_PER_IN, at[1] / M_PER_IN, _TURN.get()
    return (x, y) if not quarters else (-quarters * y, quarters * x)


def ring_in(points) -> Polygon:
    return Polygon([to_in(p) for p in points]).buffer(0)


def shape_in(shape: object) -> BaseGeometry:
    """A shapely shape in plan metres, as drawn."""
    quarters, k = _TURN.get(), 1.0 / M_PER_IN
    a, b, d, e = (k, 0.0, 0.0, k) if not quarters else (0.0, -quarters * k, quarters * k, 0.0)
    return affinity.affine_transform(shape, (a, b, d, e, 0.0, 0.0))
