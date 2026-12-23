"""A duct cut where it really changes storey: its level stretches and the risers between them.

A jog over a pipe is not a change of storey, so a duct in one floor's joists that steps over the
floor line and back stays one stretch, on the one plan that holds most of its run.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedDuct, ResolvedModel

FLAT_M = 1.0 * M_PER_IN     #: a leg shorter than this in plan is vertical
RISE_M = 0.45               #: a vertical leg this tall is a riser, a shorter one a jog

Pt = tuple[float, float]


@dataclass(frozen=True)
class Stretch:
    path: tuple[Pt, ...]        #: metres
    level: int                  #: the plan it is on, counted up from the lowest level
    z: float                    #: mean height
    length: float


@dataclass(frozen=True)
class Rise:
    at: Pt
    first: float                #: heights in path order
    last: float

    @property
    def tall(self) -> float:
        return abs(self.last - self.first)


def floors(model: ResolvedModel) -> list[float]:
    """Each level's floor, lowest first: a plan covers its own floor up to the next."""
    return [primary.elevation.meters for primary, _here in model.plan.levels()]


def level_at(ladder: list[float], z: float) -> int:
    return max((i for i, floor in enumerate(ladder) if z >= floor - 1e-6), default=0)


def duct_stretches(ladder: list[float], duct: ResolvedDuct) -> list[Stretch | Rise]:
    """``duct`` in path order. One that has no level run and no tall one is a single rise."""
    points = list(zip(duct.path, duct.z_m, strict=True))
    parts: list[list[tuple[Pt, float]]] = [[]]      # split at each tall riser
    rises: list[Rise] = []
    i = 0
    while i < len(points):
        j = i
        while j + 1 < len(points) and math.dist(points[i][0], points[j + 1][0]) < FLAT_M:
            j += 1
        rise = Rise(points[i][0], points[i][1], points[j][1])
        parts[-1].append(points[i])
        if rise.tall > RISE_M:
            rises.append(rise)
            parts.append([])
        if j > i:
            parts[-1].append(points[j])
        i = j + 1
    out: list[Stretch | Rise] = []
    for n, part in enumerate(parts):
        out += _stretch(ladder, part)
        out += rises[n:n + 1]
    return out or [Rise(points[0][0], points[0][1], points[-1][1])]


def _stretch(ladder: list[float], part: list[tuple[Pt, float]]) -> list[Stretch]:
    path: list[Pt] = []
    held: dict[int, float] = {}
    total = lifted = 0.0
    for (a, za), (b, zb) in zip(part, part[1:], strict=False):
        length = math.dist(a, b)
        if length < FLAT_M:
            continue
        path += [b] if path else [a, b]
        z = (za + zb) / 2.0
        held[level_at(ladder, z)] = held.get(level_at(ladder, z), 0.0) + length
        total, lifted = total + length, lifted + length * z
    if not path:
        return []
    return [Stretch(tuple(path), max(held, key=lambda k: held[k]), lifted / total, total)]


def duct_level(ladder: list[float], duct: ResolvedDuct) -> int | None:
    """The plan that schedules ``duct``: the one with most of its level run."""
    held: dict[int, float] = {}
    for part in duct_stretches(ladder, duct):
        if isinstance(part, Stretch):
            held[part.level] = held.get(part.level, 0.0) + part.length
    return max(held, key=lambda k: held[k]) if held else None
