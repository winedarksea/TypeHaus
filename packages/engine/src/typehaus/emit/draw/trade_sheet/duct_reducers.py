"""The reducers that stand between two ducts on a plan.

The model stops each duct at its own end of the piece (``resolve/duct_part_solids`` draws it in
3D across the same space), so without it two joined ducts print as if they never met. One whose
ducts butt has no length of its own here: the step in the outline shows it.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

from shapely.geometry import LineString, Polygon

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.trade_sheet.duct_runs import Shown
from typehaus.quantities import M_PER_IN
from typehaus.resolve.duct_branches import duct_ends
from typehaus.resolve.model import ResolvedModel

_BUTT_M = M_PER_IN


@dataclass(frozen=True)
class Reducer:
    duct: str                       #: the bigger duct's tag
    ends: tuple[tuple[float, float], tuple[float, float]]   #: model inches, the bigger first
    shape: Polygon
    height: float                   #: metres

    @property
    def half(self) -> float:
        return max(LineString(self.ends).hausdorff_distance(self.shape), 1.0)


def reducers(house: ResolvedModel, shown: Sequence[Shown]) -> list[Reducer]:
    """Those with either duct running up to them on this plan."""
    here = {part.duct.tag: part for part in shown}
    ducts, out = {d.tag: d for d in house.ducts}, []
    for part in house.duct_parts:
        pair = [ducts.get(tag) for tag in (part.run_tag, part.other)]
        if part.kind != "reducer" or None in pair:
            continue
        big, small = (min((end for _i, end, _axis in duct_ends(duct)), default=None,
                          key=lambda end: math.dist(end, part.point)) for duct in pair)
        run = math.hypot(*part.axis[:2])
        if big is None or small is None or run < 0.7 or math.dist(big[:2], small[:2]) < _BUTT_M:
            continue
        if not any(duct.tag in here and here[duct.tag].passes(end[:2])
                   for duct, end in zip(pair, (big, small), strict=True)):
            continue
        across = (-part.axis[1] / run, part.axis[0] / run)
        ring = [to_in((end[0] + across[0] * half * way, end[1] + across[1] * half * way))
                for end, half, ways in ((big, pair[0].width_m / 2.0, (1, -1)),
                                        (small, pair[1].width_m / 2.0, (-1, 1)))
                for way in ways]
        out.append(Reducer(part.run_tag, (to_in(big[:2]), to_in(small[:2])), Polygon(ring),
                           (big[2] + small[2]) / 2.0))
    return out
