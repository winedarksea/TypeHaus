"""The pan under a catalog door sill: where the model lays it, never the usual path over it."""

from __future__ import annotations

import math

from typehaus.quantities import M_PER_IN
from typehaus.resolve.geometry_slice import CutPlane, slice_part

Pt = tuple[float, float]

_BACK = "installation:pan-back-dam"
_REST = ("installation:stock-pan-coordination-envelope", "installation:impermeable-pan-apron",
         "installation:pan-outlet-drop")
_BEND_IN = 0.05


def has_installed_pan(model, opening) -> bool:
    element = model.geometry.by_uid(opening.uid) if model.geometry is not None else None
    return element is not None and any(part.key == _BACK for part in element.parts)


def installed_pan(model, opening, direction: str, station: float) -> list[Pt]:
    """The pan's middle line from its back dam out to its drip, model inches; ``[]`` for a
    door whose pan is not part of its sill."""
    if not has_installed_pan(model, opening):
        return []
    plane = CutPlane(axis=direction, station_m=station)
    found: dict[str, list[Pt]] = {}
    for part in model.geometry.by_uid(opening.uid).parts:
        if part.key == _BACK or part.key in _REST:
            for profile in slice_part(part, plane):
                found[part.key] = _middle([(u / M_PER_IN, z / M_PER_IN)
                                           for u, z in profile.outline])
    if _BACK not in found:
        return []
    path = sorted(found.pop(_BACK), key=lambda p: -p[1])
    while found:   # each next piece is the one that starts nearest where the last ends
        end = path[-1]
        _off, key = min((min(math.dist(end, line[0]), math.dist(end, line[-1])), key)
                        for key, line in found.items())
        line = sorted(found.pop(key), key=lambda p, end=end: math.dist(end, p))
        path += line if math.dist(end, line[0]) > _BEND_IN else line[1:]
    return path


def _middle(ring: list[Pt]) -> list[Pt]:
    """A folded sheet's middle line: a face out and the same face back, begun at an end."""
    count = len(ring)
    spans = [((ring[i][0] - ring[i - 1][0]) ** 2 + (ring[i][1] - ring[i - 1][1]) ** 2, i)
             for i in range(count)]
    start = min(spans)[1]
    ring = [*ring[start:], *ring[:start]]
    half = count // 2
    return [((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
            for a, b in zip(ring[:half], reversed(ring[half:]), strict=False)]
