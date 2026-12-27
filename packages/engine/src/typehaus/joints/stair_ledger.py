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
from typehaus.hardware.ledger_rows import LedgerTable
from typehaus.quantities import M_PER_FT, M_PER_IN
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.model import FramedMember, ResolvedModel, ResolvedStair
from typehaus.resolve.stairs.landing_joists import half_width, run_axis
from typehaus.resolve.stairs.stringer_loads import board_loads

FRAMED = "framed-wall-ledger:"
CONCRETE = "concrete-wall-hanger:"
_STUDS = frozenset({"stud", "king", "jack", "corner", "cripple"})
_DOUBLED_M = 3.0 * M_PER_IN  # a stud closer than this to the last takes no screws of its own
_PAIR_M = 4.0 * M_PER_IN  # two screwed studs this close share as one station
_TIGHT_M = 0.25 * M_PER_IN  # a board this near the concrete bears flat on it


@dataclass(frozen=True)
class Station:
    at_m: float          #: run coordinate
    demand_lb: float     #: down
    capacity_lb: float
    uplift_lb: float = 0.0  #: a load past the next stud, prying this one up
    uplift_capacity_lb: float = 0.0
    studs: int = 1

    @property
    def ratio(self) -> float:
        up = self.uplift_lb / self.uplift_capacity_lb if self.uplift_capacity_lb else 0.0
        return max(self.demand_lb / self.capacity_lb, up)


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
    raked: bool = False  #: a sloping ledger read on a level ledger's row

    @property
    def count(self) -> int:
        return self.per_station * self.studs

    @property
    def studs(self) -> int:
        return sum(s.studs for s in self.stations)

    @property
    def worst(self) -> Station:
        return max(self.stations, key=lambda s: s.ratio)

    @property
    def holds(self) -> bool:
        return self.problem is None and all(s.ratio <= 1.0 + 1e-6 for s in self.stations)


def stair_fastenings(model: ResolvedModel) -> list[Fastening]:
    """One record for every stair board a wall carries flat."""
    studs = _studs(model)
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


@dataclass(frozen=True)
class _Stud:
    at: tuple[float, float]
    half_m: tuple[float, float]  #: half its depth, read across x and across y
    z0_m: float
    z1_m: float


def _studs(model: ResolvedModel) -> list[_Stud]:
    """Every upright 2x a ledger can be screwed to: the framed studs, and a single 2x authored
    as a post inside a wall (``Post.within_wall``)."""
    out = []
    for m in model.all_members():
        if m.category in _STUDS and m.p0 == m.p1:
            half = cross_section(m.profile).depth_m / 2.0
            out.append(_Stud(m.p0, (half, half), m.z0_m, m.z1_m))
    inside = {p.tag for p in model.plan.elements_of_kind("Post") if p.within_wall}
    for solid in model.solids:
        if solid.category != "column" or solid.tag not in inside:
            continue
        xs, ys = zip(*solid.outline, strict=True)
        halves = ((max(xs) - min(xs)) / 2.0, (max(ys) - min(ys)) / 2.0)
        if abs(min(halves) - 0.75 * M_PER_IN) < 1e-4:
            out.append(_Stud(((max(xs) + min(xs)) / 2.0, (max(ys) + min(ys)) / 2.0), halves,
                             solid.z0_m, solid.z1_m))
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


def _studs_behind(board: FramedMember, studs, row: LedgerTable) -> tuple[list[float], bool]:
    """``(run stations, whether any stood too far off)`` of the studs the row can screw into:
    within its gap, and long enough for the whole screw group inside its stud end distance."""
    axis = run_axis(board)
    lo, hi = _ends(board)
    out, far = [], False
    for stud in studs:
        at = stud.at[axis]
        gap = (abs(stud.at[1 - axis] - board.p0[1 - axis]) - half_width(board)
               - stud.half_m[1 - axis])
        if not (lo <= at <= hi and -0.25 * M_PER_IN <= gap <= 2.0 * M_PER_IN):
            continue
        z0, z1 = _z_at(board, at)
        end = row.stud_end_in * M_PER_IN
        if (stud.z0_m + end > z0 + row.edge_bottom_in * M_PER_IN + 1e-6
                or stud.z1_m - end < z1 - row.edge_top_in * M_PER_IN - 1e-6):
            continue
        if gap > row.max_gap_in * M_PER_IN + 1e-6:
            far = True
            continue
        out.append(at)
    return sorted(out), far


def shares(at: list[float], lo: float, hi: float, per_m: float,
           points: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Each station's ``(down, up)`` by statics: a load goes to the two stations either side by
    the lever rule, and one past the last station to the last two, over 1 on the last and
    prying the next one up. That relief is not credited: the live load behind it may be absent.
    A uniform ``per_m`` acts at the middle of each piece between stations."""
    cuts = [lo, *at, hi]
    loads = [((a + b) / 2.0, per_m * (b - a)) for a, b in zip(cuts, cuts[1:], strict=False)]
    down, up = [0.0] * len(at), [0.0] * len(at)
    for s, load in [*loads, *points]:
        right = min(max(1, sum(a < s for a in at)), len(at) - 1)
        t = (s - at[right - 1]) / (at[right] - at[right - 1])
        for i, part in ((right - 1, load * (1.0 - t)), (right, load * t)):
            if part > 0:
                down[i] += part
            else:
                up[i] -= part
    return list(zip(down, up, strict=True))


def _paired(at: list[float], factors: list[float]) -> list[tuple[float, float, int]]:
    """``(station, capacity factor, studs)``: two studs too close for a lever between them are
    one station worth twice the weaker."""
    out: list[tuple[float, float, int]] = []
    for s, factor in zip(at, factors, strict=True):
        if out and out[-1][2] == 1 and s - out[-1][0] <= _PAIR_M + 1e-6:
            first, other, _ = out.pop()
            out.append(((first + s) / 2.0, 2.0 * min(factor, other), 2))
        else:
            out.append((s, factor, 1))
    return out


def _on_studs(model, stair, member, host, studs) -> Fastening:
    item = hardware_for_role(ROLE_STAIR_LEDGER_SCREW, plan=model.plan)
    board = _board(stair, member, host)
    nominal = board.profile.split(":")[0].strip()
    base = Fastening(stair.tag, member, host, False, item)
    row = item.ledger.by_ledger.get(nominal) if item.ledger else None
    if row is None:
        return _no_row(base, f"{item.model} has no row for a {nominal} board")
    screws, capacity, uplift = row
    behind, far = _studs_behind(board, studs, item.ledger)
    if not behind and far:
        return _no_row(base, f"the board stands further off the studs than the "
                             f"{item.ledger.max_gap_in:g}\" its row allows")
    lo, hi = _ends(board)
    at, factors = [], []
    for s in behind:
        end_in = min(s - lo, hi - s) / M_PER_IN
        if end_in < item.ledger.end_half_in - 1e-6 or (
                at and s - at[-1] < _DOUBLED_M - 1e-6):
            continue
        at.append(s)
        factors.append(1.0 if end_in >= item.ledger.end_full_in - 1e-6 else 0.5)
    stations = _paired(at, factors)
    if len(stations) < 2:
        return _no_row(base, "fewer than two studs cross it far enough from its ends, and "
                             "theirs, for the row's screws")
    per_m, points = board_loads(stair, member)
    loads = shares([s for s, _, _ in stations], *_ends(member), per_m, points)
    return Fastening(
        stair.tag, member, host, False, item, screws,
        tuple(Station(s, down, capacity * f, up, uplift * f, n)
              for (s, f, n), (down, up) in zip(stations, loads, strict=True)),
        raked=abs(_z_at(board, lo)[1] - _z_at(board, hi)[1]) > M_PER_IN)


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
    pour = [layer for layer in wall.layers if layer.function == "structure"]
    structure = sum(layer.thickness_m for layer in pour)
    if row.min_wall_in and structure < row.min_wall_in * M_PER_IN - 1e-6:
        return _no_row(base, f"{host} is thinner than the row's {row.min_wall_in:g}\"")
    cross = 1 - run_axis(member)
    faces = [p[cross] for layer in pour for p in layer.polygon]
    here = member.p0[cross]
    if not faces or (max(min(faces) - here, here - max(faces)) - half_width(member)
                     > _TIGHT_M):
        return _no_row(base, f"the board does not stand against {host}'s concrete")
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
        Station(s, down, capacity, up, capacity)
        for s, (down, up) in zip(at, shares(at, lo, hi, per_m, points), strict=True)))


def _no_row(base: Fastening, problem: str) -> Fastening:
    return Fastening(base.stair, base.member, base.host, base.concrete, base.item,
                     problem=problem)
