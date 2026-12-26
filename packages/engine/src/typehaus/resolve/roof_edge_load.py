"""The strip of a roof's deck along a gable, as a load on the wall under it (``header_loads``)."""

from __future__ import annotations

import math
from dataclasses import dataclass

_TOUCH_M = 0.0254  # runs that overlap by less meet end to end


@dataclass(frozen=True)
class RoofEdge:
    """The strip of a roof's deck along a gable, borne by the gable wall's raked plates."""

    roof: str
    #: None until the roof's joists are framed: a load, its amount not known.
    width_m: float | None

    def describe(self) -> str:
        width = "" if self.width_m is None else f"{self.width_m / 0.3048:.2f}' "
        return f"a {width}strip of {self.roof}'s deck edge"


def heaviest_together(runs) -> tuple[RoofEdge, ...]:
    """Of ``(edge, one end, other end)`` along a wall, the edges over the point under the most:
    two gables end to end load different feet of the wall, two stacked ones the same."""
    spans = [(edge, *sorted(ends)) for edge, *ends in runs]
    sets = [tuple(dict.fromkeys(edge for edge, lo, hi in spans if lo <= at and hi > at + _TOUCH_M))
            for _edge, at, _end in spans]
    return max(sets, default=(), key=lambda edges: sum(
        math.inf if edge.width_m is None else edge.width_m for edge in edges))
