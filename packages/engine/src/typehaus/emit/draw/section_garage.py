"""The cut through a garage no other section of the set shows from footing to ridge.

A plan checker asks for a section of every building. A garage beside the house in one line with
it is in the long section; one that stands apart is in none, and takes a cut across its own
ridge, on a truss near its middle.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING

from typehaus.quantities import M_PER_FT
from typehaus.resolve.geometry_slice import CutPlane

if TYPE_CHECKING:
    from typehaus.resolve.model import ResolvedModel, ResolvedRoof, ResolvedRoom

Window = tuple[tuple[float, float], tuple[float, float]]

_BESIDE_M = 3.0 * M_PER_FT    #: ground shown past its walls
_UNDER_M = 1.0 * M_PER_FT
_OVER_M = 1.0 * M_PER_FT
_CLEAR_M = 3.0 * M_PER_FT     #: a cut stays this far off the gable ends


@dataclass(frozen=True)
class GarageCut:
    axis: str
    station: float
    crop: Window


def garage_cut(model: ResolvedModel,
               drawn: Sequence[tuple[CutPlane, Window | None]]) -> GarageCut | None:
    """The cut for the first garage ``drawn`` leaves out, ``None`` where every one is shown."""
    for room in model.rooms:
        roof = _roof_over(model, room) if str(room.occupancy) == "garage" else None
        if roof is None or any(_shown(room, roof, plane, crop) for plane, crop in drawn):
            continue
        axis = "y" if roof.ridge_direction == "x" else "x"
        plane = CutPlane(axis=axis, station_m=_station(roof, 1 if axis == "x" else 0))
        us = [point[plane.u_index] for point in roof.footprint]
        return GarageCut(axis, plane.station_m, (
            (min(us) - _BESIDE_M, _foot(model, room) - _UNDER_M),
            (max(us) + _BESIDE_M, roof.ridge_z_m + _OVER_M)))
    return None


def _span(ring, axis: int) -> tuple[float, float]:
    values = [point[axis] for point in ring]
    return min(values), max(values)


def _roof_over(model: ResolvedModel, room: ResolvedRoom) -> ResolvedRoof | None:
    """The roof of the garage's own storeys, the smallest that covers the room."""
    if len(room.clear_face) < 3:
        return None
    over = [roof for roof in model.roofs if roof.footprint and all(
        a <= c + 0.05 and d <= b + 0.05 for (a, b), (c, d) in (
            (_span(roof.footprint, i), _span(room.clear_face, i)) for i in (0, 1)))]
    return min(over, key=lambda roof: (roof.surface_area_m2, roof.tag), default=None)


def _shown(room: ResolvedRoom, roof: ResolvedRoof, plane: CutPlane,
           crop: Window | None) -> bool:
    """Whether a cut goes through the garage wall to wall, ground to ridge."""
    low, high = _span(room.clear_face, plane.perp_index)
    if not low < plane.station_m < high:
        return False
    if crop is None:
        return True
    (u0, z0), (u1, z1) = crop
    left, right = _span(room.clear_face, plane.u_index)
    return (min(u0, u1) < left and max(u0, u1) > right
            and max(z0, z1) > roof.ridge_z_m - 0.3)


def _station(roof: ResolvedRoof, perp: int) -> float:
    """A truss or rafter near the middle of the ridge, else the middle."""
    low, high = _span(roof.footprint, perp)
    middle = (low + high) / 2.0
    frames = {round((m.p0[perp] + m.p1[perp]) / 2.0, 4) for m in roof.members
              if m.category in ("roof_truss", "rafter") and abs(m.p0[perp] - m.p1[perp]) < 0.05}
    inside = [at for at in frames if low + _CLEAR_M < at < high - _CLEAR_M]
    return min(inside, key=lambda at: (round(abs(at - middle), 6), at), default=middle)


def _foot(model: ResolvedModel, room: ResolvedRoom) -> float:
    """The bottom of the lowest footing under the garage's walls."""
    (x0, x1), (y0, y1) = (_span(room.clear_face, i) for i in (0, 1))
    reach = 2.0 * M_PER_FT
    feet = [s.z0_m for s in model.solids if s.category == "footing" and s.outline and all(
        low - reach < sum(_span(s.outline, i)) / 2.0 < high + reach
        for i, (low, high) in enumerate(((x0, x1), (y0, y1))))]
    beds = [bed.stone_z0_m for bed in model.footing_beddings if all(
        low - reach < sum(_span(bed.outline, i)) / 2.0 < high + reach
        for i, (low, high) in enumerate(((x0, x1), (y0, y1))))]
    storey = model.plan.storey(room.storey)
    return min([*feet, *beds], default=storey.elevation.meters - 4.0 * M_PER_FT)
