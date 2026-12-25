"""Small measures more than one takeoff takes."""

from __future__ import annotations

import math
from collections.abc import Sequence


def path_length_m(points: Sequence[Sequence[float]]) -> float:
    """Length walked vertex to vertex: plan for ``(x, y)`` points, true for ``(x, y, z)``."""
    return sum(math.dist(a, b) for a, b in zip(points, points[1:], strict=False))
