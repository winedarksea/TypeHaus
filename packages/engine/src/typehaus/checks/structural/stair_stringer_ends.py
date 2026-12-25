"""What each free stringer end hangs from and bears on, graded as drawn: a U-stair's, and a
straight flight's whose house names its boards (``resolve/stairs/straight_ends.py``).

The half of ``structural.stair_stringer`` past the span: ``resolve/stairs/stringer_ends.py``
draws the carriers, ``joints/hung.py`` finds the heads on them, and this reads both against
Simpson's LSC pages, UES ER-280 and the IRC's nailing table. Hand check:
houses/catlin/notes/stair_stringer_ends.md.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from shapely.geometry import Polygon

from typehaus.checks.registry import CheckContext
from typehaus.quantities import M_PER_IN
from typehaus.resolve.framing.footprint import member_footprint
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.model import FramedMember, ResolvedStair
from typehaus.resolve.stairs.straight_ends import FLIGHT, head_seats
from typehaus.resolve.stairs.stringer_ends import FOOT, HEAD, LEDGER_NAILS, is_free

# C-C-2026 p. 321, LSC figures: carrier bottom to the top of the connector, and how far the
# connector may hang below the carrier.
_LSC_ON_CARRIER_IN = 4.125
_LSC_BELOW_IN = 2.625
# ER-280 Table 2 fn. 5: connector tab to the end of the board.
_TAB_END_IN = 3.5
_NAIL_IN = 1.5  # the LSC's nails: ER-280 3.2.2 wants a carrier no thinner than they are long
_BEARING_IN = 1.5  # IRC R502.6, wood on wood
LSC_CODE = "Simpson C-C-2026 p. 321; IAPMO UES ER-280 Table 2; IRC R502.6, Table R602.3(1) item 28"
_EPS = 1e-6


@dataclass(frozen=True)
class End:
    """One end's verdict in words: ``ok`` None where nothing the model holds decides it."""

    text: str
    ok: bool | None


def stringer_reactions_lb(stair: ResolvedStair, psf: float) -> dict[str, float]:
    """(D + L) at each end of every stringer, by child key: half its tributary strip."""
    from typehaus.checks.structural.landing_rim_support import stringer_tributaries

    return {m.child_key: psf * (width / 0.3048) * (math.dist(m.p0, m.p1) / 0.3048) / 2.0
            for rows in stringer_tributaries(stair).values() for m, width in rows}


def flight_ends(ctx: CheckContext, stair: ResolvedStair, flight: str,
                members: list[FramedMember], psf: float) -> tuple[End, End] | None:
    """``(head, foot)`` of a flight's free stringers, or None where nothing carries them."""
    free = [m for m in members if is_free(m)]
    if stair.layout == "straight" and free and any(m.category == "blocking" and m.connection in (
            HEAD + FLIGHT, FOOT + FLIGHT) for m in stair.members):
        loads = stringer_reactions_lb(stair, psf)
        seats = head_seats(ctx.model.plan, stair.tag)
        ledger = any(m.connection == HEAD + FLIGHT for m in stair.members)
        head = _head(ctx, stair, FLIGHT, free, loads) if ledger else End(
            f"{seats} of {len(free)} heads seat on the concrete wall on a stainless shim pack",
            True if seats == len(free) else None)
        return head, _foot(stair, FLIGHT, free, loads)
    if stair.layout not in ("u_split_landing", "u_level_landing") or not free:
        return None
    name = flight.removeprefix("stringer-")
    loads = stringer_reactions_lb(stair, psf)
    return (_head(ctx, stair, name, free, loads), _foot(stair, name, free, loads))


def _worst(ends: list[End]) -> End:
    return min(ends, key=lambda e: (e.ok is None) + 2 * (e.ok is True))


def _head(ctx, stair, name: str, free, loads) -> End:
    from typehaus.hardware.catalog import allowable_for_model
    from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG
    from typehaus.joints.authored import hanger_part
    from typehaus.joints.hung import hung_connections

    hung = {c.member_key: c for c in hung_connections(
        ctx.model, DEFAULT_HARDWARE_TAKEOFF_CONFIG.hanger_detection)
        if c.member_category == "stringer"}
    framing = {f"{m.parent_uid}:{m.child_key}": m for m in
               (*stair.members, *(x for f in ctx.model.floors for x in f.members))}
    ends = []
    for member in free:
        joint = hung.get(f"{stair.uid}:{member.child_key}")
        if joint is None or joint.carrier_tag not in framing:
            ends.append(End(f"{member.child_key}'s head meets no carrier it can hang on", None))
            continue
        carrier = framing[joint.carrier_tag]
        _role, item, part = hanger_part(joint, {}, ctx.model.plan)
        allowable = allowable_for_model(part, ctx.plan) or item.allowable
        load = loads[member.child_key]
        run = math.dist(member.p0, member.p1)
        cut_top = max(z for s, z in member.elevation_profile if s > run - 1e-3)
        lap = (min(cut_top, carrier.z1_m) - carrier.z0_m) / M_PER_IN
        below = (carrier.z0_m - (member.z0_end_m or member.z0_m)) / M_PER_IN
        tab = _tab_in(member, carrier)
        thick = cross_section(carrier.profile).width_m / M_PER_IN
        if allowable is None or allowable.download_lb is None:
            ends.append(End(f"{part} publishes no download", None))
            continue
        faults = [text for bad, text in (
            (load > allowable.download_lb, f"{load:.0f} lb is over {allowable.download_lb:.0f}"),
            (lap < _LSC_ON_CARRIER_IN - _EPS,
             f"only {lap:.2f}\" of the carrier is behind it (4 1/8\" min.)"),
            (below > _LSC_BELOW_IN + _EPS, f"it hangs {below:.2f}\" below (2 5/8\" max.)"),
            (tab < _TAB_END_IN - 1e-3, f"its tab is {tab:.2f}\" from the board's end "
                                       "(3 1/2\" min.)"),
            (thick < _NAIL_IN - _EPS, f"the carrier is {thick:.2f}\" thick, thinner than its "
                                      "nails")) if bad]
        where = f"{member.child_key} on {carrier.child_key} ({carrier.profile}, {part})"
        ends.append(End(f"{where}: " + "; ".join(faults), False) if faults else End(
            f"{where} {load:.0f} lb <= {allowable.download_lb:.0f} lb, {lap:.2f}\" of carrier "
            f"behind it, {below:.2f}\" below, tab {tab:.2f}\" from the end"
            + (f"; {LEDGER_NAILS} through it into the truss at each stringer, for the truss "
               "maker to accept" if carrier.category == "blocking" and name != FLIGHT
               else ""), True))
    worst = _worst(ends)
    if worst.ok:  # say the one closest to its limit
        worst = max(zip(ends, free, strict=True), key=lambda e: loads[e[1].child_key])[0]
    return worst


def _tab_in(member: FramedMember, carrier: FramedMember) -> float:
    """The better of the stringer's two faces, to the nearer end of its carrier."""
    axis = 0 if abs(carrier.p1[0] - carrier.p0[0]) > _EPS else 1
    lo, hi = sorted((carrier.p0[axis], carrier.p1[axis]))
    half = cross_section(member.profile).width_m / 2.0
    faces = (member.p0[axis] - half, member.p0[axis] + half)
    return max(min(f - lo, hi - f) for f in faces) / M_PER_IN


def _foot(stair, name: str, free, loads) -> End:
    board = next((m for m in stair.members if m.connection == FOOT + name), None)
    cleat, board = (board, None) if name == FLIGHT else (None, board)
    held = f"; the {cleat.profile} cleat keeps it from sliding" if cleat is not None else ""
    ends = []
    for member in free:
        load = loads[member.child_key]
        if board is not None:
            seat = Polygon(member_footprint(member)[0]).intersection(
                Polygon(member_footprint(board)[0]))
            width = cross_section(member.profile).width_m
            bearing = seat.area / width / M_PER_IN
            where = f"{member.child_key} on {board.child_key} ({board.profile})"
        else:
            low = min(z for _, z in member.elevation_profile)
            seat = [s for s, z in member.elevation_profile if z < low + 1e-4]
            bearing = (max(seat) - min(seat)) / M_PER_IN
            if bearing < _EPS or abs(low - member.z0_m) >= M_PER_IN / 8.0:
                ends.append(End(f"{member.child_key}'s foot meets nothing", None))
                continue
            where = f"{member.child_key} on the floor"
        ok = bearing >= _BEARING_IN - 1e-3
        nails = (f", {LEDGER_NAILS} through the board at each stringer" if board is not None
                 else "")
        ends.append(End(f"{where}: {bearing:.2f}\" of bearing under {load:.0f} lb "
                        f"({'>=' if ok else '<'} 1 1/2\"){nails}{held}", ok))
    return _worst(ends)


__all__ = ["End", "LSC_CODE", "flight_ends", "stringer_reactions_lb"]
