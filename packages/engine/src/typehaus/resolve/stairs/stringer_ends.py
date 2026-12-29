"""What a U-stair's free stringers bear on and hang from, at the foot and at the head.

A wall-carried stringer needs nothing here. A free one (no ``connection``) gets, per flight:

- **head on a landing** — the landing's edge joist becomes an 11 7/8" LVL, deep enough for a
  stringer connector's upper leg (a 2x8 stands wholly above the stringer's plumb cut);
- **head at an arrival floor** — the opening's own LVL trimmer, or on a floor-truss trimmer an
  LVL offcut nailed to the truss face under the last tread;
- **foot on a landing** — a 2x4 ledger on the edge joist, the stringer notched over it;
- **foot at the edge of the well below** — the stringer runs down that opening's trimmer to a
  2x4 ledger (its floor stops at the well, so it had nothing under it);
- **foot on a floor** — the floor, as cut.

``connection`` names the job (``stringer-head:`` / ``stringer-foot:`` + flight): the hung
joints, ``structural.stair_stringer`` and A-605 all read it. Hand check:
houses/catlin/notes/stair_stringer_ends.md.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace

from shapely.geometry import Polygon, box

from typehaus.model.floors import FloorOpening, FloorSystem
from typehaus.model.spatial import Stair
from typehaus.quantities import inch
from typehaus.resolve.floor_openings import (
    edge_setbacks,
    opening_header_profile,
    opening_trimmer_profile,
)
from typehaus.resolve.framing.footprint import member_footprint
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.model import FramedMember, ResolvedModel
from typehaus.resolve.overlay import difference, intersection, union_all
from typehaus.resolve.stairs.common import plumb_depth

HEAD, FOOT = "stringer-head:", "stringer-foot:"
CARRIER_PROFILE = "1.75x11.875 LVL"
LEDGER_PROFILE = "2x4"
#: IRC Table R602.3(1) item 28, a ledger strip supporting joists: the nails at each stringer.
LEDGER_NAILS = "3-16d common"
#: ER-280 Table 2 fn. 5: connector tab to the end of the board it is nailed to.
TAB_END_M = inch(3.5).meters
_STRIP_PAST_M = inch(6).meters  # the strip runs this far past its outer stringer
_LAP_M = inch(0.5).meters       # end pieces lap the cut profile to weld with it
_WELD_M = inch(0.1).meters
_EPS = 1e-6


@dataclass(frozen=True)
class _Edge:
    """The framed edge of a floor opening across a flight's run."""

    at: float       # its face, on the run axis
    lo: float       # its run, on the cross axis
    hi: float
    z0_m: float
    z1_m: float
    open_web: bool


def is_free(member: FramedMember) -> bool:
    return member.category == "stringer" and member.connection is None


def opening_edge(model: ResolvedModel, storey: str, point: tuple[float, float], axis: int,
                 toward: float) -> _Edge | None:
    """The trimmer or header closing the ``toward`` (+1/-1) edge of the framed opening on
    ``storey`` that holds ``point``. Stairs resolve before floors, so it is read off the plan."""
    level = model.plan.storey(storey)
    for system in model.plan.storey_elements(storey):
        if not isinstance(system, FloorSystem):
            continue
        for opening in map(model.plan.by_tag, system.openings):
            if not isinstance(opening, FloorOpening):
                continue
            xs, ys = zip(*(p.xy_m for p in opening.outline), strict=True)
            if not (min(xs) <= point[0] <= max(xs) and min(ys) <= point[1] <= max(ys)):
                continue
            backs = edge_setbacks(model.plan.library, opening)
            setback = backs[("west", "east")[toward > 0] if axis == 0 else
                            ("south", "north")[toward > 0]]
            along, cross = (xs, ys) if axis == 0 else (ys, xs)
            member = system.joists.member
            depth = cross_section(member).depth_m
            beside = (system.joists.direction == "y") == (axis == 0)
            profile = (opening_trimmer_profile(member, depth) if beside else
                       opening_header_profile(max(cross) - min(cross), depth, member))
            top = (system.top_elevation.meters if system.top_elevation is not None
                   else level.elevation.meters)
            return _Edge(max(along) + setback if toward > 0 else min(along) - setback,
                         min(cross), max(cross), top - depth, top,
                         cross_section(profile).shape == "floor_truss")
    return None


class _Flight:
    """One flight's free stringers in its own frame: ``s`` from the foot, up the run."""

    def __init__(self, name: str, stringers: list[FramedMember], members, stair: Stair,
                 lane: tuple[float, float], slope: float) -> None:
        self.name, self.uid = name, stair.uid
        first = stringers[0]
        self.axis = 1 if abs(first.p1[0] - first.p0[0]) < _EPS else 0
        self.sign = 1.0 if first.p1[self.axis] > first.p0[self.axis] else -1.0
        self.origin = first.p0[self.axis]
        self.run = math.dist(first.p0, first.p1)
        self.slope = slope
        self.depth = plumb_depth(first.profile, slope, 1.0)
        self.top0 = first.z1_m
        self.half = cross_section(first.profile).width_m / 2.0
        self.free = [m for m in stringers if is_free(m)]
        self.lo, self.hi = lane
        self.members = members
        for held in (m for m in stringers if not is_free(m)):  # its board has the lane there
            at = held.p0[1 - self.axis]
            if at < min(self._crosses()):
                self.lo = max(self.lo, at + self.half)
            else:
                self.hi = min(self.hi, at - self.half)

    def _crosses(self) -> list[float]:
        return [m.p0[1 - self.axis] for m in self.free]

    def under(self, s: float) -> float:
        return self.top0 - self.depth + self.slope * s

    def s_of(self, at: float) -> float:
        return (at - self.origin) * self.sign

    def point(self, s: float, cross: float) -> tuple[float, float]:
        at = self.origin + self.sign * s
        return (at, cross) if self.axis == 0 else (cross, at)

    def treads(self) -> list[FramedMember]:
        return sorted((m for m in self.members if m.category == "tread"
                       and m.child_key.startswith(f"tread-{self.name}-")), key=lambda m: m.z0_m)

    def board(self, key: str, profile: str, s_face: float, away: float, lo: float, hi: float,
              z0: float, z1: float, connection: str, stock: str | None = None) -> FramedMember:
        """A board standing on the face at ``s_face``, on its ``away`` (+1/-1) side."""
        s = s_face + away * cross_section(profile).width_m / 2.0
        return FramedMember(self.uid, key, "blocking", profile, self.point(s, lo),
                            self.point(s, hi), z0, z1, hi - lo, connection=connection,
                            stock_profile=stock)


def _reshape(flight: _Flight, member: FramedMember, *, foot: float, head: float,
             add: list[Polygon], cut: list[Polygon], shift: float) -> FramedMember:
    """``member`` run from ``foot`` to ``head``, its cut profile joined to ``add`` less ``cut``."""
    shape = union_all([Polygon(member.elevation_profile), *add])
    shape = difference(intersection(shape, box(foot, -1e3, head, 1e3)), union_all(cut)) if cut \
        else intersection(shape, box(foot, -1e3, head, 1e3))
    shape = shape.simplify(1e-6)  # one rake edge, not two in line
    if not isinstance(shape, Polygon) or shape.is_empty or shape.interiors:
        raise ValueError(f"{member.child_key}: its end cuts leave a disconnected stringer")
    cross = member.p0[1 - flight.axis] + shift
    top = flight.top0
    return replace(
        member, p0=flight.point(foot, cross), p1=flight.point(head, cross),
        z0_m=member.z0_m if foot == 0.0 else flight.under(foot),
        z1_m=top + flight.slope * foot,
        length_m=member.length_m * (head - foot) / flight.run,
        z0_end_m=flight.under(head), z1_end_m=top + flight.slope * head,
        elevation_profile=tuple((s - foot, z) for s, z in shape.exterior.coords[:-1]))


def _shift_for_tab(flight: _Flight, member: FramedMember, lo: float, hi: float) -> float:
    """How far a stringer moves across the flight so one of its faces, where the connector's
    tab turns onto the board, stands ``TAB_END_M`` from both ends of that board."""
    cross = member.p0[1 - flight.axis]
    room = [min(face - lo, hi - face) for face in (cross - flight.half, cross + flight.half)]
    short = TAB_END_M - max(room)
    if short <= _EPS:
        return 0.0
    return short if cross - lo < hi - cross else -short


def carry_stringer_ends(model: ResolvedModel, stair: Stair, members: tuple[FramedMember, ...],
                        riser: float, going: float) -> tuple[FramedMember, ...]:
    """``members`` with every free stringer end of a U-stair carried (see the module note)."""
    if stair.layout not in ("u_split_landing", "u_level_landing") or stair.carriage != "stringer":
        return members
    out = {m.child_key: m for m in members}
    for name, below, above in (("lower", None, "lower"), ("upper", "upper", None)):
        stringers = [m for m in members if m.child_key.startswith(f"stringer-{name}-")]
        if not any(is_free(m) for m in stringers):
            continue
        flight = _Flight(name, stringers, members, stair, _lane(members, name), riser / going)
        foot, foot_add, foot_cut = _foot(model, stair, flight, below, out)
        head, ends = _head(model, stair, flight, above, out)
        if head is None:
            head = flight.run
        seat = flight.treads()[-1].z0_m
        reach = flight.run - _LAP_M
        add = [*foot_add, Polygon([(reach, flight.under(reach)), (head, flight.under(head)),
                                   (head, seat), (reach, seat)])] if head > reach else foot_add
        for member in flight.free:
            shift = _shift_for_tab(flight, member, *ends) if ends else 0.0
            out[member.child_key] = _reshape(flight, member, foot=foot, head=head, add=add,
                                             cut=foot_cut, shift=shift)
    return tuple(out.values())


def _lane(members, name: str) -> tuple[float, float]:
    tread = next(m for m in members if m.child_key == f"tread-{name}-000")
    axis = 0 if abs(tread.p1[0] - tread.p0[0]) > _EPS else 1
    lo, hi = sorted((tread.p0[axis], tread.p1[axis]))
    return lo, hi


def _foot(model, stair: Stair, flight: _Flight, landing: str | None, out: dict):
    """``(foot station, pieces to add, pieces to cut)``, the ledger entered in ``out``."""
    ledger = cross_section(LEDGER_PROFILE)
    if landing is not None:
        joist = out[f"landing-joist-{landing}-000"]
        face = flight.s_of(joist.p0[flight.axis]) + cross_section(joist.profile).width_m / 2.0
        z0 = flight.under(face + ledger.width_m)
        out[f"foot-ledger-{flight.name}"] = flight.board(
            f"foot-ledger-{flight.name}", LEDGER_PROFILE, face, 1.0, flight.lo, flight.hi,
            z0, z0 + ledger.depth_m, FOOT + flight.name)
        return face, [], [box(face - 1.0, -1e3, face + ledger.width_m, z0 + ledger.depth_m)]
    start = flight.point(_LAP_M, (flight.lo + flight.hi) / 2.0)
    edge = opening_edge(model, stair.from_storey, start, flight.axis, -flight.sign)
    if edge is None or edge.open_web:
        return 0.0, [], []
    face = flight.s_of(edge.at)
    if not -inch(6).meters < face <= 0.0:
        return 0.0, [], []
    seat = flight.under(face + ledger.width_m)
    out[f"foot-ledger-{flight.name}"] = flight.board(
        f"foot-ledger-{flight.name}", LEDGER_PROFILE, face, 1.0, flight.lo, flight.hi,
        seat - ledger.depth_m, seat, FOOT + flight.name)
    # The leg: under the deck sheet to the edge of the hole, under the first riser past it.
    profile = flight.free[0].elevation_profile
    floor = min(z for _, z in profile)
    first = out.get(f"riser-{flight.name}-000")
    top = floor + _WELD_M if first is None else min(floor + _WELD_M, first.z0_m)
    back = max(s for s, z in profile if z < floor + _EPS)
    start = max(0.0, min(s for s, _ in profile))
    leg = Polygon([(face, seat), (face + ledger.width_m, seat), (back, flight.under(back)),
                   (back, floor + _WELD_M), (start, floor + _WELD_M), (start, top), (0.0, top),
                   (0.0, edge.z1_m), (face, edge.z1_m)])
    return face, [leg.buffer(0)], []


def _head(model, stair: Stair, flight: _Flight, landing: str | None, out: dict):
    """``(head station, the carrier's ends across the flight)``, the carrier in ``out``."""
    if landing is not None:
        joist = out[f"landing-joist-{landing}-000"]
        if joist.connection is not None:
            return None, None
        old, new = cross_section(joist.profile).width_m, cross_section(CARRIER_PROFILE)
        face = flight.s_of(joist.p0[flight.axis]) - old / 2.0
        centre = face + new.width_m / 2.0
        cross = 1 - flight.axis
        joist = replace(joist, profile=CARRIER_PROFILE, z0_m=joist.z1_m - new.depth_m,
                        p0=flight.point(centre, joist.p0[cross]),
                        p1=flight.point(centre, joist.p1[cross]), connection=HEAD + flight.name)
        out[joist.child_key] = joist
        _slot_posts(joist, out)
        return face, tuple(sorted((joist.p0[cross], joist.p1[cross])))
    inside = flight.point(flight.run - _LAP_M, (flight.lo + flight.hi) / 2.0)
    edge = opening_edge(model, stair.to_storey, inside, flight.axis, flight.sign)
    if edge is None:
        return None, None
    face = flight.s_of(edge.at)
    if not -inch(3).meters < face - flight.run < inch(6).meters:
        return None, None
    if not edge.open_web:
        return face, (edge.lo, edge.hi)
    # An open-web truss takes no connector: nail an offcut to it, under the last tread.
    crosses = [m.p0[1 - flight.axis] for m in flight.free]
    lo = max(flight.lo, min(crosses) - flight.half - _STRIP_PAST_M)
    hi = min(flight.hi, max(crosses) + flight.half + _STRIP_PAST_M)
    top = min(edge.z1_m, flight.treads()[-1].z0_m)
    width = cross_section(CARRIER_PROFILE).width_m
    key = f"head-strip-{flight.name}"
    out[key] = flight.board(key, f"{width / 0.0254:g}x{(top - edge.z0_m) / 0.0254:.3f} LVL",
                            face, -1.0, lo, hi, edge.z0_m, top, HEAD + flight.name,
                            CARRIER_PROFILE)
    return face - width, (lo, hi)


def _slot_posts(carrier: FramedMember, out: dict) -> None:
    """A landing corner post under the old joist is slotted for the deeper one, which then
    bears in the slot. The horns beside it stay up under the rest of the landing's framing."""
    footprint = Polygon(member_footprint(carrier)[0])
    for post in list(out.values()):
        if not post.child_key.startswith("landing-post-") or post.z1_m <= carrier.z0_m + _EPS:
            continue
        plan = Polygon(member_footprint(post)[0])
        horns = difference(plan, footprint)
        if horns.area >= plan.area - 1e-8 or not isinstance(horns, Polygon):
            continue
        out[post.child_key] = replace(post, z1_m=carrier.z0_m, cut_length_m=post.length_m,
                                      length_m=carrier.z0_m - post.z0_m)
        key = f"slot-{post.child_key}"
        out[key] = replace(post, child_key=key, z0_m=carrier.z0_m,
                           length_m=post.z1_m - carrier.z0_m, supplied_by=post.child_key,
                           plan_outline=tuple(horns.exterior.coords)[:-1])
