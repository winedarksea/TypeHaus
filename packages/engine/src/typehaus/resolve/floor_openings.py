"""Floor-opening edge framing: headers, trimmer packs, and the joist lines they displace.

Split out of ``resolve/floors.py``. Two rules the old inline block got wrong:

* **A trimmer runs bearing to bearing.** At an edge closed by a generated header, the
  trimmer pack carries that header's end, so it must reach the bearing line beyond it —
  a pack that stopped at the opening edge bore on nothing but the header it was carrying.
  At an edge a declared wall carries, the pack stops on that wall's line — but only where
  the wall runs under the PACK, not merely under the edge beside it.
* **Framing stands behind the opening line.** The outline is the finished hole, so a
  header or trimmer ply 0 has its inner face on it — never half a ply into the well. An
  authored ``FloorOpening.lining`` pushes that line out by its own thickness.
* **Trimmer stock matches the band.** An I-joist deck trims in 1.75" LVL plies (a 2x12 is
  11 1/4" and would sit 5/8" low); a sawn or truss deck trims in its own joist stock.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, replace

from typehaus.findings import Finding, Result, Severity
from typehaus.model.floors import FloorOpening, FloorSystem
from typehaus.quantities import inch, m
from typehaus.resolve.coatings import layer_depth_m
from typehaus.resolve.floor_opening_packs import sill_borne_run
from typehaus.resolve.floor_opening_support import OpeningHeaderRun, edge_header_runs
from typehaus.resolve.framing.profiles import cross_section, is_sawn_lumber
from typehaus.resolve.framing.tables import ENGINEERED_LVL, header_size
from typehaus.resolve.intervals import cut, subtract
from typehaus.resolve.model import FramedMember, ResolvedModel

# One LVL ply. A floor-opening header hangs *inside* the joist band, so the deck fixes its
# depth and the ply count is the only free variable — which the prescriptive table names.
_LVL_PLY_WIDTH_IN = 1.75
# Past the prescriptive table's 8 ft ceiling the header is a designed beam;
# ``structural.floor_opening_header`` says so.
_ENGINEERED_HEADER_PLIES = 3
# Doubled trimmers: the prescriptive answer (IRC R502.10) for an edge carrying a header end.
_TRIMMER_PLIES = 2
# IRC R502.10.1: a header spanning 4 ft or less may be a single joist-size member, with
# single trimmers. Doubling (R502.10.2) starts past that line.
_SINGLE_MEMBER_SPAN_M = inch(4.0 * 12.0).meters
# A declared flush beam this far behind the opening line still carries that edge: the deck
# oversails it, and no header fits the gap. (A 3 1/2" beam centred under a 5 1/2" wall line.)
_BEAM_GAP_M = inch(1.0).meters
_IJOIST = re.compile(r"\bI-joist$|\bTJI\s+\d+$")


def _prescriptive_short_opening(span_m: float, member: str) -> bool:
    """Whether R502.10.1's short-opening allowance governs this edge.

    Sawn lumber only, on purpose: R502.10 is a sawn-lumber table, and "a single member the
    same size as the floor joist" on an I-joist or truss deck is a manufacturer's hung-
    I-joist detail the engine has no table to grade. Those decks keep the engineered header.
    """
    return span_m <= _SINGLE_MEMBER_SPAN_M + 1e-9 and is_sawn_lumber(member)


def _trimmer_plies(span_m: float, member: str) -> int:
    """Plies in an opening's trimmer pack — single under R502.10.1, doubled past it."""
    return 1 if _prescriptive_short_opening(span_m, member) else _TRIMMER_PLIES


def opening_header_profile(span_m: float, band_depth_m: float, member: str = "") -> str:
    """Header profile for a floor opening of ``span_m`` in a deck framed of ``member``.

    The prescriptive table sizes the ply count; the deck's joist depth sizes the member so
    the header sits flush in the band. R502.10.1's short opening names the joist itself.
    """
    if _prescriptive_short_opening(span_m, member):
        return member
    prescriptive = header_size(m(span_m))
    plies = (_ENGINEERED_HEADER_PLIES if prescriptive == ENGINEERED_LVL
             else int(prescriptive.split("-", 1)[0]))
    return f"{plies}-{_LVL_PLY_WIDTH_IN:g}x{band_depth_m / inch(1).meters:g} LVL"


def opening_trimmer_profile(member: str, depth_m: float) -> str:
    """One trimmer ply: band-deep LVL on an I-joist deck, the deck's own joist otherwise."""
    if _IJOIST.search(member.strip()):
        return f"{_LVL_PLY_WIDTH_IN:g}x{depth_m / inch(1).meters:g} LVL"
    return member


def _shift(p0: tuple[float, float], p1: tuple[float, float],
           normal: tuple[float, float], distance: float):
    """``p0``/``p1`` translated ``distance`` along the unit ``normal``."""
    return ((p0[0] + normal[0] * distance, p0[1] + normal[1] * distance),
            (p1[0] + normal[0] * distance, p1[1] + normal[1] * distance))


@dataclass(frozen=True)
class OpeningFrame:
    """One rectangular opening, in deck coordinates (``axis`` = along the joists)."""

    opening: FloorOpening
    #: The authored (finished) hole. ``perp*``/``axis*`` are the FRAMED lines: this box
    #: grown by the lining's thickness.
    minx: float
    maxx: float
    miny: float
    maxy: float
    perp0: float
    perp1: float
    axis0: float
    axis1: float
    #: Which axis edges (lo, hi) get a generated header — no declared bearing under them.
    headers: tuple[bool, bool]
    #: Each pack's run, (lo-perp pack, hi-perp pack), as (axis lo, axis hi).
    runs: tuple[tuple[float, float], tuple[float, float]]
    #: Per axis edge, the declared bearings under it (:func:`_edge_carriers`).
    carriers: tuple[tuple, tuple]
    #: Each pack's perpendicular extent, lo side then hi side, inside the deck.
    packs: tuple[tuple[float, float], tuple[float, float]]
    #: 0 when the opening sits inside one bay: no framing, see :func:`within_one_bay`.
    plies: int
    trimmer_profile: str
    #: How far the trimmer pack reaches outboard of each parallel edge.
    trim_band: float
    #: Local headers, including their seats; empty on an entirely wall-borne edge.
    header_runs: tuple[tuple[OpeningHeaderRun, ...], tuple[OpeningHeaderRun, ...]] = ((), ())
    #: Half the deck's own joist width: a line closer than this to the pack would lap it.
    line_half_width: float = 0.0

    def framed_ring(self, along_x: bool):
        """The rough opening in plan: what the framing stops at."""
        (x0, x1), (y0, y1) = ((self.axis0, self.axis1), (self.perp0, self.perp1)) if along_x \
            else ((self.perp0, self.perp1), (self.axis0, self.axis1))
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

    def clip(self, segments: list[tuple[float, float]], perp: float):
        """A regular joist line's segments with this opening's framing taken out.

        A line strictly inside the opening keeps its tails. A line on an edge or inside the
        trim band is absorbed into the trimmer pack over the pack's whole run — subtracting
        only the opening's own interval left a stub beside the extended trimmer.
        """
        if self.perp0 + 1e-9 < perp < self.perp1 - 1e-9:
            reaches = [max((run.width_m for run in runs
                            if run.start_m - self.line_half_width - 1e-9 <= perp
                            <= run.end_m + self.line_half_width + 1e-9), default=0.0)
                       if self.plies else 0.0 for runs in self.header_runs]
            # A joist hung on a beam ends at its axis, as at any bearing: the framed line of
            # a lined well may be the beam's far face.
            lines = [[c[0] for c in found if c[5] and c[3] - 1e-9 <= perp <= c[4] + 1e-9]
                     for found in self.carriers]
            return cut(segments, min(self.axis0 - reaches[0], *lines[0], math.inf),
                       max(self.axis1 + reaches[1], *lines[1], -math.inf))
        if not self.plies:
            return segments
        reach = self.trim_band + self.line_half_width
        if self.perp0 - reach - 1e-9 < perp < self.perp1 + reach + 1e-9:
            run = self.runs[0 if perp < (self.perp0 + self.perp1) / 2.0 else 1]
            return cut(segments, *run)
        return segments



def edge_setbacks(library, opening: FloorOpening) -> dict[str, float]:
    """The lining's thickness between the authored and the framed line, per edge."""
    depth = sum(layer_depth_m(library, layer) for layer in opening.lining)
    return {edge: 0.0 if edge in opening.unlined_edges else depth
            for edge in ("south", "north", "west", "east")}


def opening_frames(model: ResolvedModel, system: FloorSystem, along_x: bool,
                   boundaries: list[float], ends, depth_m: float,
                   deck: tuple[float, float] = (-1e9, 1e9), seat_z: float | None = None):
    """``(frames, findings)`` for every opening of ``system``.

    An opening that is no axis-aligned rectangle is reported and left uncut: the floor stands
    without it. ``frames`` is None where a header has nothing to bear on."""
    member = system.joists.member
    trimmer_profile = opening_trimmer_profile(member, depth_m)
    ply_width = cross_section(trimmer_profile).width_m
    frames: list[OpeningFrame] = []
    findings: list[Finding] = []
    for opening_tag in system.openings:
        opening = model.plan.by_tag(opening_tag)
        if not isinstance(opening, FloorOpening):
            continue
        box = _rectangular_opening_box(opening)
        if box is None:
            findings.append(Finding(
                severity=Severity.ERROR, check_id="integrity.floor_opening_shape",
                message=f"floor {system.tag} frames only axis-aligned rectangular openings; "
                        f"{opening.tag} is not one, so it is not cut",
                element_tags=(system.tag, opening.tag), result=Result.FAIL,
            ))
            continue
        minx, maxx, miny, maxy = box
        south, north, west, east = edge_setbacks(model.plan.library, opening).values()
        perp_back, axis_back = ((south, north), (west, east)) if along_x \
            else ((west, east), (south, north))
        perp0, perp1 = (miny, maxy) if along_x else (minx, maxx)
        axis0, axis1 = (minx, maxx) if along_x else (miny, maxy)
        perp0, perp1 = perp0 - perp_back[0], perp1 + perp_back[1]
        axis0, axis1 = axis0 - axis_back[0], axis1 + axis_back[1]
        edges = _header_edges(box, along_x)
        carriers = tuple(_edge_carriers(model, opening, p0, p1, line)
                         for (p0, p1), line in zip(edges, (axis0, axis1), strict=True))
        finished_lo, finished_hi = (miny, maxy) if along_x else (minx, maxx)
        try:
            header_runs = tuple(edge_header_runs(
                model, opening, found, across=0 if along_x else 1, edge=edge,
                sign=sign, finished_lo=finished_lo, finished_hi=finished_hi,
                setbacks=perp_back,
                profile_for_span=lambda span: opening_header_profile(span, depth_m, member),
            ) for found, edge, sign in zip(carriers, (axis0, axis1), (-1, 1), strict=True))
        except ValueError as error:
            return None, [*findings, Finding(
                severity=Severity.ERROR, check_id="integrity.floor_opening_header_bearing",
                message=f"floor {system.tag} opening {opening.tag}: {error}",
                element_tags=(system.tag, opening.tag), result=Result.FAIL)]
        headers = tuple(bool(runs) for runs in header_runs)
        # Ply count is a property of the header span (across the joists), not trimmer length.
        plies = _trimmer_plies(perp1 - perp0, member)
        band = plies * ply_width
        # A ply past the deck's edge is never laid (opening_members), so it bears on nothing.
        packs = ((max(perp0 - band, deck[0]), perp0), (perp1, min(perp1 + band, deck[1])))
        runs = tuple(
            (_run_end(carriers[0], _header_meets_pack(header_runs[0], band_lo, band_hi),
                      axis0, band_lo, band_hi, boundaries, ends, lo=True),
             _run_end(carriers[1], _header_meets_pack(header_runs[1], band_lo, band_hi),
                      axis1, band_lo, band_hi, boundaries, ends,
                      lo=False))
            for band_lo, band_hi in packs)
        if seat_z is not None:
            runs = tuple(sill_borne_run(model, seat_z, along_x, pack, run, header_runs,
                                         (axis0, axis1)) for pack, run in zip(packs, runs,
                                                                              strict=True))
        frames.append(OpeningFrame(
            opening, minx, maxx, miny, maxy, perp0, perp1, axis0, axis1, headers, runs,
            carriers, packs, plies, trimmer_profile, band, header_runs,
            cross_section(member).width_m / 2.0))
    return [_stop_at_neighbour_bearing(frame, frames) for frame in frames], findings


def _header_meets_pack(runs, band_lo: float, band_hi: float) -> bool:
    return any(run.start_m <= band_hi + 1e-9 and run.end_m >= band_lo - 1e-9 for run in runs)


def _run_end(carriers, headed: bool, edge: float, band_lo: float, band_hi: float,
             boundaries: list[float], ends, *, lo: bool) -> float:
    """Where a pack ends past one axis edge: on the wall under it, else bearing to bearing."""
    if not headed and _covers(carriers, band_lo, band_hi, reach=True):
        line = carriers[0][0]
        if abs(line - boundaries[0]) < 1e-6:
            line = ends.tip_lo
        elif abs(line - boundaries[-1]) < 1e-6:
            line = ends.tip_hi
        return min(line, edge) if lo else max(line, edge)
    tip = ends.tip_lo if lo else ends.tip_hi
    return _bearing_beyond(edge, boundaries, tip, lo=lo)


def _stop_at_neighbour_bearing(frame: OpeningFrame, frames: list[OpeningFrame]) -> OpeningFrame:
    """Stop an extended pack on a neighbouring opening's declared wall, where that wall
    runs under the pack: the joists that opening cuts bear on it, and running on to the
    deck's own boundary crossed the other well."""
    runs = []
    for (run0, run1), (band_lo, band_hi) in zip(frame.runs, frame.packs, strict=True):
        for other in frames:
            if other is frame:
                continue
            if not _header_meets_pack(other.header_runs[0], band_lo, band_hi) \
                    and _covers(other.carriers[0], band_lo, band_hi, reach=True):
                line = other.carriers[0][0][0]
                if frame.axis1 - 1e-9 <= line < run1:
                    run1 = line
            if not _header_meets_pack(other.header_runs[1], band_lo, band_hi) \
                    and _covers(other.carriers[1], band_lo, band_hi, reach=True):
                line = other.carriers[1][0][0]
                if run0 < line <= frame.axis0 + 1e-9:
                    run0 = line
        runs.append((run0, run1))
    return replace(frame, runs=tuple(runs))


def within_one_bay(frames: list[OpeningFrame], lines: list[float]) -> list[OpeningFrame]:
    """Frames with no framing at all where the opening cuts no joist line.

    A hole between two neighbouring joists interrupts nothing: the joists either side are
    whole and are its trimmers, and the sheet either side of it still spans joist to joist
    in its strong axis, so a header would carry neither a tail nor a sheet edge. R502.10's
    doubled trimmer is for an edge carrying a header's cut joists; here a pack only stepped a
    second ply into the next bay, and a header blocked the bay a riser turns along.
    """
    return [replace(frame, plies=0, trim_band=0.0)
            if not any(frame.perp0 + 1e-6 < line < frame.perp1 - 1e-6 for line in lines)
            else frame for frame in frames]


def _header_edges(box, along_x: bool):
    minx, maxx, miny, maxy = box
    if along_x:
        return (((minx, miny), (minx, maxy)), ((maxx, miny), (maxx, maxy)))
    return (((minx, miny), (maxx, miny)), ((minx, maxy), (maxx, maxy)))


def _bearing_beyond(coord: float, boundaries: list[float], tip: float, *, lo: bool) -> float:
    """The span boundary outboard of ``coord`` — the joist tip past the outermost bearing."""
    if lo:
        inner = [b for b in boundaries[1:] if b <= coord + 1e-9]
        return inner[-1] if inner else min(tip, coord)
    inner = [b for b in boundaries[:-1] if b >= coord - 1e-9]
    return inner[0] if inner else max(tip, coord)


def opening_members(system: FloorSystem, frames: list[OpeningFrame], along_x: bool,
                    z0: float, z1: float, depth_m: float,
                    deck: tuple[float, float] = (-1e9, 1e9)) -> list[FramedMember]:
    """Headers on the undeclared-bearing edges, then the trimmer packs.

    Each header stands outboard of its framed edge and the cut joists land on its far face.
    Trimmer ply 0 has its inner face on the parallel edge; later plies step outboard, face
    to face. A ply that would pass the deck's edge (``deck``, perpendicular extent) is not
    laid: the wall under that edge carries the line. A ply that would overlap one already
    laid — two chases in one span, or two a pack-width apart — is folded into it: bearing
    to bearing, one pack serves both openings.
    """
    headers: list[FramedMember] = []
    #: [key, profile, perp centre, width, run lo, run hi]
    plies: list[list] = []
    for frame in frames:
        if not frame.plies:
            continue
        for edge_index, (edge, sign) in enumerate(((frame.axis0, -1), (frame.axis1, 1))):
            runs = frame.header_runs[edge_index]
            for run_index, run in enumerate(runs):
                line = edge + sign * run.width_m / 2.0
                p0, p1 = (((line, run.start_m), (line, run.end_m)) if along_x
                          else ((run.start_m, line), (run.end_m, line)))
                suffix = f"-{run_index}" if len(runs) > 1 else ""
                headers.append(FramedMember(
                    system.uid, f"header-{frame.opening.tag}-{edge_index}{suffix}", "header",
                    run.profile, p0, p1, z0, z1, run.end_m - run.start_m,
                ))
        width = frame.trim_band / frame.plies
        for edge_index, (edge, sign) in enumerate(((frame.perp0, -1.0), (frame.perp1, 1.0))):
            run0, run1 = frame.runs[edge_index]
            for ply in range(frame.plies):
                centre = edge + sign * (ply + 0.5) * width
                if centre - width / 2.0 < deck[0] - 1e-6 or centre + width / 2.0 > deck[1] + 1e-6:
                    continue
                shared = next((laid for laid in plies
                               if abs(laid[2] - centre) < (laid[3] + width) / 2.0 - 1e-6
                               and laid[4] < run1 - 1e-9 and run0 < laid[5] - 1e-9), None)
                if shared is not None:
                    shared[4], shared[5] = min(shared[4], run0), max(shared[5], run1)
                    continue
                plies.append([f"trimmer-{frame.opening.tag}-{edge_index}-{ply}",
                              frame.trimmer_profile, centre, width, run0, run1])
    members = headers
    for key, profile, centre, _width, run0, run1 in plies:
        p0, p1 = ((run0, centre), (run1, centre)) if along_x else ((centre, run0), (centre, run1))
        members.append(FramedMember(system.uid, key, "trimmer", profile, p0, p1, z0, z1,
                                    run1 - run0))
    return members


def _rectangular_opening_box(opening: FloorOpening) -> tuple[float, float, float, float] | None:
    points = [point.xy_m for point in opening.outline]
    if len(points) != 4:
        return None
    xs, ys = {point[0] for point in points}, {point[1] for point in points}
    if len(xs) != 2 or len(ys) != 2:
        return None
    return min(xs), max(xs), min(ys), max(ys)


def _edge_carriers(model: ResolvedModel, opening: FloorOpening,
                   p0: tuple[float, float], p1: tuple[float, float], framed: float) -> tuple:
    """The declared bearings under an opening edge: ``(line, axis lo, axis hi, reach lo,
    reach hi, is a beam)`` — the axis extent says whether the EDGE is carried, the reach
    whether a trimmer pack beside it is. A beam's gap is measured from the ``framed`` line.

    Tested against each wall's plan *footprint*, not its centreline: an opening drawn to the
    finished well never coincides with a wall axis (plans/TODO.md D3).
    """
    from typehaus.resolve.floor_bearing_refs import (
        _bearing_axis,
        _bearing_footprint_span,
        _wall_footprint_span,
    )

    found = []
    vertical = abs(p0[0] - p1[0]) < 1e-9
    across, along = (0, 1) if vertical else (1, 0)
    centre = [sum(p.xy_m[i] for p in opening.outline) / len(opening.outline) for i in (0, 1)]
    for tag in opening.bearing_refs:
        axis = _bearing_axis(model, tag)
        if axis is None:
            continue
        a0, a1 = axis
        if abs(a0[across] - a1[across]) > 1e-9:
            continue  # runs across the edge, not along it — it cannot carry its length
        footprint = _bearing_footprint_span(model, tag, across)
        if footprint is None:
            continue
        wall = model.wall(tag)
        past = min(max(footprint[0] - at, at - footprint[1])
                   for at in ((p0[across], framed) if wall is None else (p0[across],)))
        behind = abs(a0[across] - centre[across]) > abs(p0[across] - centre[across])
        if past > (_BEAM_GAP_M if wall is None and behind else 1e-9) + 1e-9:
            continue
        # Its real reach along the edge: a wall's polygons carry its junctions, and a beam
        # runs onto its bearings by half its own width.
        lo, hi = min(a0[along], a1[along]), max(a0[along], a1[along])
        reach = _wall_footprint_span(wall, along) if wall is not None else None
        if reach is None:
            half = (footprint[1] - footprint[0]) / 2.0
            reach = (lo - half, hi + half)
        found.append((a0[across], lo, hi, min(lo, reach[0]), max(hi, reach[1]),
                      wall is None))
    return tuple(sorted(found, key=lambda entry: entry[1]))


def _covers(carriers, target0: float, target1: float, *, reach: bool = False) -> bool:
    """Do these walls, end to end, run under the whole of ``target0..target1``?"""
    cursor = target0
    spans = sorted((c[3], c[4]) if reach else (c[1], c[2]) for c in carriers)
    for start, end in spans:
        if start > cursor + 1e-9:
            return False
        cursor = max(cursor, end)
    return bool(carriers) and cursor >= target1 - 1e-9


def clip_blocks_at_trimmers(members: list, along_x: bool) -> list:
    """Cut each reinforcement block where a trimmer pack crosses it.

    Blocking is laid between the joist lines before the openings are framed, and a trimmer
    runs bearing to bearing, so a block across its line would run through it. The block
    becomes the pieces either side of the pack, in the same bay.
    """
    from dataclasses import replace

    from typehaus.resolve.framing.profiles import cross_section

    perp = 1 if along_x else 0  # the block's own direction
    packs = []
    for member in members:
        if member.category == "trimmer":
            half = cross_section(member.profile).width_m / 2.0
            lo, hi = sorted((member.p0[1 - perp], member.p1[1 - perp]))
            packs.append((member.p0[perp] - half, member.p0[perp] + half, lo, hi))
    if not packs:
        return members
    out = []
    for member in members:
        if member.category != "blocking" or not member.child_key.startswith("sister-"):
            out.append(member)
            continue
        a, b = sorted((member.p0[perp], member.p1[perp]))
        station = member.p0[1 - perp]
        pieces = subtract(a, b, [(c0, c1) for c0, c1, lo, hi in packs if lo <= station <= hi],
                          shortest=1e-3)
        for n, (x0, x1) in enumerate(pieces):
            p0 = (station, x0) if along_x else (x0, station)
            p1 = (station, x1) if along_x else (x1, station)
            key = member.child_key if len(pieces) == 1 else f"{member.child_key}-{n}"
            out.append(replace(member, child_key=key, p0=p0, p1=p1, length_m=x1 - x0))
    return out
