"""Three-component vector arithmetic: a leaf (stdlib only) that model, resolve, routing,
solids3d and library all share. The plan's two-component helpers are ``resolve/geometry``.
"""

from __future__ import annotations

import math
from collections.abc import Sequence

Vec3 = tuple[float, float, float]
ZERO3: Vec3 = (0.0, 0.0, 0.0)


def add3(a: Sequence[float], b: Sequence[float], k: float = 1.0) -> Vec3:
    """``a + k*b``."""
    return (a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k)


def sub3(a: Sequence[float], b: Sequence[float]) -> Vec3:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def dot3(a: Sequence[float], b: Sequence[float]) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross3(a: Sequence[float], b: Sequence[float]) -> Vec3:
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def length3(a: Sequence[float]) -> float:
    return math.sqrt(dot3(a, a))


def unit3(a: Sequence[float]) -> Vec3:
    """``a`` over its length; ``ZeroDivisionError`` for a zero vector."""
    n = length3(a)
    return (a[0] / n, a[1] / n, a[2] / n)


def direction3(a: Sequence[float], least: float = 1e-9) -> Vec3 | None:
    """``a`` over its length, or ``None`` where it is no longer than ``least``: a point has no
    direction. A caller that wants a zero vector instead says ``or ZERO3``."""
    return unit3(a) if length3(a) > least else None
