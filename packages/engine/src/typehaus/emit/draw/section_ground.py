"""The finished grade a section draws: a heavy line with ticks under it, outdoors only."""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from typing import TYPE_CHECKING

from shapely.affinity import translate
from shapely.geometry import LineString
from shapely.geometry.base import BaseGeometry

from typehaus.emit.draw.lineweights import CUT_HEAVY, REFERENCE
from typehaus.emit.draw.scene import IRNode, Polyline, Pt
from typehaus.resolve.geometry_slice import CutPlane, ring_intervals
from typehaus.resolve.overlay import difference

if TYPE_CHECKING:
    from typehaus.emit.draw.section_poche import Cut
    from typehaus.resolve.model import ResolvedModel

_ON_IN = 1.0      #: what stands this close over the ground covers it
_LEAST_IN = 2.0   #: a scrap of ground between two things


def stone_foot(model: ResolvedModel, plane: CutPlane, span: tuple[float, float]) -> float | None:
    """The bottom of the deepest stone bed or drain the cut meets between ``span``, metres."""
    stone = [(bed.drawn_outline, bed.stone_z0_m) for bed in model.footing_beddings]
    stone += [(s.outline, s.z0_m) for s in model.solids if s.category == "french_drain"]
    return min((low for outline, low in stone if any(
        u1 > span[0] and u0 < span[1]
        for u0, u1 in ring_intervals(tuple(map(tuple, outline)), plane))), default=None)


def open_runs(runs: Iterable[Sequence[Pt]], solid: BaseGeometry) -> list[list[Pt]]:
    """``runs`` of grade less what is cut through ``solid``: a wall, or a bed or walk on it."""
    out: list[list[Pt]] = []
    for run in runs:
        clear = difference(translate(LineString(run), 0.0, _ON_IN), solid)
        out += [[(u, z - _ON_IN) for u, z in part.coords]
                for part in getattr(clear, "geoms", (clear,)) if part.length > _LEAST_IN]
    return sorted(out)


def ground_nodes(cut: Cut) -> Iterable[IRNode]:
    """The finished grade, heavy, with the ground ticks under it."""
    for run in cut.ground:
        yield Polyline(points=tuple(run), layer="L-SITE-GRAD", lineweight=CUT_HEAVY)
        length = run[-1][0] - run[0][0]
        # A strip between a wall and a walk has its tick too, or it is a black bar.
        for k in range(max(1, int(length // 12.0))):
            u = run[0][0] + min(8.0, 0.8 * length) + 12.0 * k
            z = _z_on(run, u)
            yield Polyline(points=((u, z), (u - 5.0, z - 5.0)), layer="L-SITE-GRAD",
                           lineweight=REFERENCE)


def _z_on(run: Sequence[Pt], u: float) -> float:
    for (u0, z0), (u1, z1) in zip(run, run[1:], strict=False):
        if u0 <= u <= u1:
            return z0 + (z1 - z0) * (u - u0) / ((u1 - u0) or 1.0)
    return run[-1][1]
