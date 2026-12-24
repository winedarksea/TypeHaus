"""Where each common rafter runs on the deck plane, foot to head, with its plumb cuts.

A gable lays two per station, eave to ridge. A shed lays one, from its low eave over the whole
span to its high edge (``roof_geometry.roof_plane_z``: a shed's low side is its low coordinate).

A zero-overhang end is plumb-cut at its bearing wall's stud face instead of running to the
footprint edge, which laps the wall's foam and cladding: a tail cut square there pokes out of
the side of the house. The box IR's end faces are vertical, so pulling the end in along the
roof plane *is* the plumb cut.
"""

from __future__ import annotations

from typing import NamedTuple

from typehaus.resolve.model import ResolvedRoof
from typehaus.resolve.roof_geometry import roof_ridge_coordinate, roof_slope_extent

Point = tuple[float, float]


class RafterRun(NamedTuple):
    foot: Point
    head: Point
    foot_z_m: float  # deck plane over the foot
    head_z_m: float


def runs_per_station(roof: ResolvedRoof) -> int:
    return 1 if roof.form == "shed" else 2


def rafter_runs(roof: ResolvedRoof, positions: list[float],
                cuts: tuple[float | None, float | None]) -> list[RafterRun]:
    """The runs at every station in ``positions``; ``cuts`` is the (low, high) cut plane."""
    low, high = roof_slope_extent(roof)
    ridge = roof_ridge_coordinate(roof)
    lines = ([(low, high, cuts[0], cuts[1])] if ridge is None
             else [(low, ridge, cuts[0], None), (high, ridge, cuts[1], None)])
    rise = roof.ridge_z_m - roof.eave_z_m

    def at(station: float, span: float) -> Point:
        return (station, span) if roof.ridge_direction == "x" else (span, station)

    runs: list[RafterRun] = []
    for station in positions:
        for foot, head, foot_cut, head_cut in lines:
            foot_in, head_in = _inset(foot, head, foot_cut), _inset(foot, head, head_cut, True)
            runs.append(RafterRun(
                at(station, foot if foot_in is None else foot_cut),
                at(station, head if head_in is None else head_cut),
                roof.eave_z_m + rise * (foot_in or 0.0),
                roof.ridge_z_m - rise * (head_in or 0.0)))
    return runs


def _inset(foot: float, head: float, cut: float | None, at_head: bool = False) -> float | None:
    """How far in a cut takes its end, as a share of the run; None where it does not apply."""
    run = abs(head - foot)
    if cut is None or run <= 1e-9:
        return None
    inset = abs(cut - (head if at_head else foot))
    return inset / run if 0.0 < inset < run / 2.0 else None
