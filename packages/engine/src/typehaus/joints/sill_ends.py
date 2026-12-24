"""How far the anchors of each sill plate stand from its ends and from each other, as laid.

``sill_spots`` lays them; ``sills`` then moves some clear of a strap and adds some at the
blocking. The sheet prints what came of that, not the rule it started from.
"""

from __future__ import annotations

from dataclasses import dataclass

from typehaus.hardware.config import SillPlateAnchorRules
from typehaus.hardware.plan_geometry import centerline_endpoints
from typehaus.joints.sill_spots import LEAST_TWO_ANCHOR_M, board_span
from typehaus.joints.sills import anchored_sill_returns, mudsill_anchor_stations
from typehaus.resolve.model import ResolvedModel

_BAND_M = 0.15     #: an anchor this far off a plate's centreline is another plate's
_LEVEL_M = 0.02
_END_M = 1e-4


@dataclass(frozen=True)
class PlateAnchors:
    """One plate piece's anchors, by distance from its first end."""

    storey: str
    role: str
    pour_tag: str
    length_m: float
    at_m: tuple[float, ...]

    @property
    def single(self) -> bool:
        return self.length_m < LEAST_TWO_ANCHOR_M

    @property
    def ends_m(self) -> tuple[float, float]:
        return min(self.at_m), self.length_m - max(self.at_m)

    @property
    def widest_m(self) -> float:
        return max((b - a for a, b in zip(self.at_m, self.at_m[1:], strict=False)), default=0.0)


def plate_anchors(model: ResolvedModel, rules: SillPlateAnchorRules,
                  category: str) -> list[PlateAnchors]:
    stations = mudsill_anchor_stations(model, rules, category)
    returns = anchored_sill_returns(model, category)
    out = []
    for ret in returns:
        (x, y), end = centerline_endpoints(list(ret.outline))
        ux, uy = (end[0] - x) / ret.length_m, (end[1] - y) / ret.length_m
        lo, hi = board_span(model, ret, returns)
        pour = ret.element_tags[0] if ret.element_tags else ""
        here = []
        for s in stations:
            if s.pour_tag != pour or abs(s.z_m - ret.z0_m) > _LEVEL_M:
                continue
            dx, dy = s.point_m[0] - x, s.point_m[1] - y
            along, off = dx * ux + dy * uy, dx * uy - dy * ux
            if abs(off) <= _BAND_M and lo - _END_M <= along <= hi + _END_M:
                here.append((along - lo, s.role))
        if here:
            out.append(PlateAnchors(ret.storey, here[0][1], pour, hi - lo,
                                    tuple(sorted(at for at, _role in here))))
    return out
