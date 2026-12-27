"""What fastens the stair boards lying along walls, and whether it holds.

A landing rim or end joist flat on a wall, and a stringer on its ledger, are not joist ends:
they take a row of fasteners. ``resolve/stairs/bearing.py`` names the board and its wall;
here each gets stations (the studs it crosses, or anchors into concrete), the load at each
(``stringer_loads.board_loads``) and the maker's row (``hardware/ledger_rows``). Read by the
take-off and by ``structural.stair_wall_fastening``.
Hand check: the house's ``notes/stair_wall_fastening.md``.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import ceil

from typehaus.hardware.catalog import (
    ROLE_LEDGER_ANCHOR,
    ROLE_STAIR_LEDGER_SCREW,
    StructuralHardware,
    hardware_for_role,
)
from typehaus.quantities import M_PER_FT, M_PER_IN
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.model import FramedMember, ResolvedModel, ResolvedStair
from typehaus.resolve.stairs.landing_joists import half_width, run_axis
from typehaus.resolve.stairs.stringer_loads import board_loads

FRAMED = "framed-wall-ledger:"
CONCRETE = "concrete-wall-hanger:"
_STUDS = frozenset({"stud", "king", "jack", "corner", "cripple"})
_DOUBLED_M = 3.0 * M_PER_IN  # studs this close are one station


@dataclass(frozen=True)
class Station:
    at_m: float          #: run coordinate
    demand_lb: float
    capacity_lb: float


@dataclass(frozen=True)
class Fastening:
    stair: str
    member: FramedMember
    host: str
    concrete: bool
    item: StructuralHardware
    per_station: int = 0
    stations: tuple[Station, ...] = ()
    problem: str | None = None  #: why no row grades it; nothing is billed then

    @property
    def count(self) -> int:
        return self.per_station * len(self.stations)

    @property
    def worst(self) -> Station:
        return max(self.stations, key=lambda s: s.demand_lb / s.capacity_lb)

    @property
    def holds(self) -> bool:
        return self.problem is None and all(s.demand_lb <= s.capacity_lb + 1e-6
                                            for s in self.stations)


def stair_fastenings(model: ResolvedModel) -> list[Fastening]:
    """One record for every stair board a wall carries flat."""
    studs = [m for m in model.all_members() if m.category in _STUDS and m.p0 == m.p1]
    out = []
    for stair in model.stairs:
        for member in stair.members:
            tag = member.connection or ""
            if (member.category not in ("stringer", "landing_framing")
                    or member.p0 == member.p1 or not tag.startswith((FRAMED, CONCRETE))):
                continue
            host = tag.split(":", 1)[1]
            if tag.startswith(CONCRETE):
                out.append(_on_concrete(model, stair, member, host))
            else:
                out.append(_on_studs(model, stair, member, host, studs))
    return out


def _ends(member: FramedMember) -> tuple[float, float]:
    axis = run_axis(member)
    lo, hi = sorted((member.p0[axis], member.p1[axis]))
    return lo, hi


def _board(stair: ResolvedStair, member: FramedMember, host: str) -> FramedMember:
    """The board fastened: the ledger drawn under a stringer, else the member itself."""
    return next((m for m in stair.members
                 if m.child_key == f"ledger-{host}-{member.child_key}"), member)


def _z_at(board: FramedMember, s: float) -> tuple[float, float]:
    axis = run_axis(board)
    s0, s1 = board.p0[axis], board.p1[axis]
    t = min(1.0, max(0.0, (s - s0) / (s1 - s0))) if abs(s1 - s0) > 1e-9 else 0.0
    z0_end = board.z0_m if board.z0_end_m is None else board.z0_end_m
    z1_end = board.z1_m if board.z1_end_m is None else board.z1_end_m
    return board.z0_m + (z0_end - board.z0_m) * t, board.z1_m + (z1_end - board.z1_m) * t


def _studs_behind(board: FramedMember, studs) -> list[tuple[float, float]]:
    """``(run station, gap to the stud face)`` of each stud under the board."""
    axis = run_axis(board)
    lo, hi = _ends(board)
    out = []
    for stud in studs:
        at = stud.p0[axis]
        depth = cross_section(stud.profile).depth_m
        gap = abs(stud.p0[1 - axis] - board.p0[1 - axis]) - half_width(board) - depth / 2.0
        if not (lo <= at <= hi and -0.25 * M_PER_IN <= gap <= 2.0 * M_PER_IN):
            continue
        z0, z1 = _z_at(board, at)
        if stud.z0_m < z1 - M_PER_IN and stud.z1_m > z0 + M_PER_IN:
            out.append((at, gap))
    return sorted(out)


def shares(at: list[float], lo: float, hi: float, per_m: float,
           points: list[tuple[float, float]]) -> list[float]:
    """Each station's load: a uniform ``per_m`` over ``lo..hi`` to the nearer station, point
    loads by the lever rule between the two either side, past the last to the last."""
    edges = [lo] + [(a + b) / 2.0 for a, b in zip(at, at[1:], strict=False)] + [hi]
    out = [per_m * max(0.0, right - left) for left, right in zip(edges, edges[1:], strict=False)]
    for s, load in points:
        right = next((i for i, a in enumerate(at) if a >= s), None)
        if right is None or right == 0:
            out[-1 if right is None else 0] += load
            continue
        t = (s - at[right - 1]) / (at[right] - at[right - 1])
        out[right - 1] += load * (1.0 - t)
        out[right] += load * t
    return out


def _on_studs(model, stair, member, host, studs) -> Fastening:
    item = hardware_for_role(ROLE_STAIR_LEDGER_SCREW, plan=model.plan)
    board = _board(stair, member, host)
    nominal = board.profile.split(":")[0].strip()
    base = Fastening(stair.tag, member, host, False, item)
    row = item.ledger.by_ledger.get(nominal) if item.ledger else None
    if row is None:
        return _no_row(base, f"{item.model} has no row for a {nominal} board")
    screws, capacity = row
    behind = _studs_behind(board, studs)
    if behind and min(g for _, g in behind) > item.ledger.max_gap_in * M_PER_IN:
        return _no_row(base, f"the board stands further off the studs than the "
                             f"{item.ledger.max_gap_in:g}\" its row allows")
    lo, hi = _ends(board)
    at, factors = [], []
    for s, _gap in behind:
        end_in = min(s - lo, hi - s) / M_PER_IN
        if end_in < item.ledger.end_half_in - 1e-6 or (at and s - at[-1] < _DOUBLED_M):
            continue
        at.append(s)
        factors.append(1.0 if end_in >= item.ledger.end_full_in - 1e-6 else 0.5)
    if not at:
        return _no_row(base, "no stud crosses it far enough from its ends for a screw")
    per_m, points = board_loads(stair, member)
    loads = shares(at, *_ends(member), per_m, points)
    return Fastening(stair.tag, member, host, False, item, screws, tuple(
        Station(s, load, capacity * f)
        for s, load, f in zip(at, loads, factors, strict=True)))


def _on_concrete(model, stair, member, host) -> Fastening:
    item = hardware_for_role(ROLE_LEDGER_ANCHOR, plan=model.plan)
    base = Fastening(stair.tag, member, host, True, item)
    row, wall = item.ledger, model.wall(host)
    if row is None or row.spacing_in is None:
        return _no_row(base, f"{item.model} has no ledger row into concrete")
    if member.category == "stringer":
        return _no_row(base, f"the {item.model} row is a level ledger's, not a raked "
                             f"stringer's")
    material = model.plan.library.material(member.material or "")
    if material is None or not material.preservative_treated:
        return _no_row(base, "the board against the concrete is not treated (IRC R317.1)")
    if cross_section(member.profile).depth_m < row.min_ledger_depth_in * M_PER_IN - 1e-6:
        return _no_row(base, f"the board is shallower than the row's "
                             f"{row.min_ledger_depth_in:g}\"")
    structure = sum(layer.thickness_m for layer in wall.layers if layer.function == "structure")
    if row.min_wall_in and structure < row.min_wall_in * M_PER_IN - 1e-6:
        return _no_row(base, f"{host} is thinner than the row's {row.min_wall_in:g}\"")
    if member.z1_m > wall.z1_m + 1e-6:
        return _no_row(base, f"the board stands above the top of {host}")
    lo, hi = _ends(member)
    end = min((row.end_min_in + row.end_max_in) / 2.0 * M_PER_IN, (hi - lo) / 3.0)
    span = hi - lo - 2 * end
    number = max(2, ceil(span / (row.spacing_in * M_PER_IN) - 1e-9) + 1)
    at = [lo + end + span * i / (number - 1) for i in range(number)]
    per_m, points = board_loads(stair, member)
    total = per_m * (hi - lo) + sum(load for _, load in points)
    line = total / ((hi - lo) / M_PER_FT)
    if line > row.line_lb_per_ft:
        return _no_row(base, f"{line:.0f} lb/ft is past the row's {row.line_lb_per_ft:g}")
    capacity = row.line_lb_per_ft * row.spacing_in / 12.0
    return Fastening(stair.tag, member, host, True, item, 1, tuple(
        Station(s, load, capacity)
        for s, load in zip(at, shares(at, lo, hi, per_m, points), strict=True)))


def _no_row(base: Fastening, problem: str) -> Fastening:
    return Fastening(base.stair, base.member, base.host, base.concrete, base.item,
                     problem=problem)
