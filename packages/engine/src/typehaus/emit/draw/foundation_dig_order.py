"""Footings that meet square at two depths: which is dug and poured first is open."""

from __future__ import annotations

import math

from shapely.geometry import Polygon

from typehaus.emit.draw.foundation_marks import footing_steps, foundation_marks
from typehaus.emit.draw.open_items import OpenItem
from typehaus.emit.draw.structural_common import inches_text
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel, ResolvedSolid

_IN_LINE = 0.9    #: cosine: a step along one run is that run's own stepped pour


def _way(solid: ResolvedSolid) -> tuple[float, float]:
    ring = list(Polygon(solid.outline).minimum_rotated_rectangle.exterior.coords)
    a, b = max(zip(ring, ring[1:], strict=False), key=lambda side: math.dist(*side))
    long = math.dist(a, b)
    return (b[0] - a[0]) / long, (b[1] - a[1]) / long


def dig_order_items(model: ResolvedModel) -> list[OpenItem]:
    marks = foundation_marks(model).concrete
    found: dict[str, None] = {}
    for lower, upper, _at in footing_steps(model):
        (ax, ay), (bx, by) = _way(lower), _way(upper)
        if abs(ax * bx + ay * by) > _IN_LINE:
            continue
        drop = round((upper.z0_m - lower.z0_m) / M_PER_IN * 8.0) / 8.0
        found[f"{marks[lower.tag]} is {inches_text(drop)} lower than {marks[upper.tag]}"] = None
    if not found:
        return []
    said = "; ".join(sorted(found))
    return [OpenItem(f"{said}, where they meet: which to dig and pour first is not stated.",
                     "Contractor, before the pour")]
