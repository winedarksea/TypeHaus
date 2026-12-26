"""What hangs in a finished room's air: the measure behind ``mep.run_in_finished_volume``.

:class:`RoomAir` holds the rooms' ceiling planes and what covers a run in them (walls,
soffits, casework), and measures any set of runs against them: the model's own for the check,
or one run slid somewhere else when a finding is asked where the run could go
(``run_moves``). Which rooms are graded, and why the numbers are what they are, is the
check's own docstring.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field, replace
from typing import Any

from shapely.geometry import LineString, MultiLineString, Point, Polygon

from typehaus.checks.mep.routing import VOID_BUFFER_M
from typehaus.checks.mep.routing_geometry import M_TO_FT, wall_cover
from typehaus.checks.mep.routing_terminals import (
    casework_bodies,
    casework_cover,
    fixture_trim,
    terminal_leg,
    terminals_in,
)
from typehaus.checks.registry import CheckContext
from typehaus.model.enums import EXPOSED_SERVICE_OCCUPANCIES, Occupancy
from typehaus.quantities import M_PER_IN
from typehaus.resolve.riser_cover import riser_row, soffit_cover
from typehaus.resolve.sloped_ceiling import SlopedPlane, sloped_plane


@dataclass(frozen=True)
class Row:
    """One stretch of a run in a room's air, and its deepest place."""

    exposure_ft: float
    intrusion_in: float
    point: tuple[float, float]
    #: The centreline at ``point``, and where it would have to be for the run's bottom to
    #: meet the plane; None for a riser, which no lift takes out of the room.
    z_m: float
    needs_m: float | None
    leg: int = 0


@dataclass
class Hangs:
    """``(run, room) -> Row``, by the plane the room is held to."""

    #: Under a finished ceiling.
    worst: dict[tuple[str, str], Row] = field(default_factory=dict)
    #: Under a rake too low to stand under: named, not graded.
    eaves: dict[tuple[str, str], Row] = field(default_factory=dict)
    #: In a DECLARED room, measured against its headroom line instead.
    low: dict[tuple[str, str], Row] = field(default_factory=dict)
    #: What each declared room's PASS gets to say it actually saw.
    crossings: dict[str, set[str]] = field(default_factory=dict)
    eave_seen: dict[str, set[str]] = field(default_factory=dict)
    ungraded: list[str] = field(default_factory=list)


def _record(rows: dict[tuple[str, str], Row], key: tuple[str, str], row: Row) -> None:
    """Keep one row per (run, room), ranked by DEPTH — see the check's module note.

    A run crossing a room in three segments is one defect with one fix, and reporting it
    three times teaches the reader to skim. The exposure accumulates; the intrusion is the
    worst of them, because that is the number the message leads with.
    """
    held = rows.get(key)
    if held is not None:
        deeper = row if row.intrusion_in > held.intrusion_in else held
        row = replace(deeper, exposure_ft=held.exposure_ft + row.exposure_ft)
    rows[key] = row


class RoomAir:
    """Every graded room's plane and cover; :meth:`hangs` measures runs against them."""

    def __init__(self, ctx: CheckContext) -> None:
        from typehaus.resolve.mep_envelopes import run_sections

        self.ctx = ctx
        self.rules = rules = ctx.preferences.mep
        self.tol = rules.ceiling_intrusion_in * M_PER_IN
        self.headroom_m = rules.exposed_service_headroom_ft / M_TO_FT
        occupancies = {room.tag: room.occupancy for room in ctx.model.rooms}
        closed = {room.tag for room in ctx.model.rooms if room.closed_to_services}
        self.declared = {room.tag: room.exposed_services for room in ctx.model.rooms
                         if room.exposed_services}
        storey_z = {storey.tag: storey.elevation.meters for storey in ctx.plan.storeys}
        # Ceiling and floor intrusion use vertical depth, not a rectangular duct's plan width.
        self.vertical_radii = {tag: section[1]
                               for tag, section in run_sections(ctx.model).items()}
        self._cabinets = casework_bodies(ctx.model, storey_z)
        self._covers: dict[str, tuple[Any, Any]] = {}

        #: ``(ceiling, floor, plane, terminals, outline, declared reason, is the low eave)``
        self.graded: list[tuple[Any, float, Any, dict, Any, str | None, bool]] = []
        self.follow_roof: set[str] = set()
        for ceiling in ctx.model.ceilings:
            plane: float | SlopedPlane | None = ceiling.z0_m
            if plane is None:
                plane = sloped_plane(ctx.model, ctx.plan, ceiling)
            if plane is None:
                self.follow_roof.add(ceiling.room_ref)
                continue
            occupancy = occupancies.get(ceiling.room_ref)
            if (occupancy is not None and Occupancy(occupancy) in EXPOSED_SERVICE_OCCUPANCIES
                    and ceiling.room_ref not in closed):
                continue
            if len(ceiling.outline) < 3:
                continue
            outline = Polygon(ceiling.outline)
            if not outline.is_valid or outline.is_empty:
                continue
            floor = storey_z.get(ceiling.storey, 0.0)
            zones = [(outline, False)]
            if isinstance(plane, SlopedPlane):
                standing = plane.standing_part(outline, floor)
                zones = [(standing, False), (outline.difference(standing), True)]
            terminals = terminals_in(ctx, ceiling.storey, outline)
            self.graded.extend(
                (ceiling, floor, plane, terminals, zone,
                 self.declared.get(ceiling.room_ref), eave)
                for zone, eave in zones if zone.area > 1e-6)

    def _cover(self, storey: str) -> tuple[Any, Any]:
        if storey not in self._covers:
            # A soffit is the authored answer to exactly this finding, so a run already boxed
            # by one is not reported. PER STOREY: a bulkhead does not cover the room below it.
            self._covers[storey] = (wall_cover(self.ctx, {storey}),
                                    soffit_cover(self.ctx.model, storey))
        return self._covers[storey]

    def hangs(self, runs: Iterable[tuple], room: str | None = None) -> Hangs:
        """What of ``runs`` hangs in the air of every graded room, or of ``room`` alone."""
        graded = [entry for entry in self.graded if room in (None, entry[0].room_ref)]
        found = Hangs(crossings={tag: set() for tag in self.declared},
                      eave_seen={tag: set() for tag in self.declared})
        for kind, tag, path, z in runs:
            if len(path) < 2:
                continue
            if len(z) != len(path):
                found.ungraded.append(tag)
                continue
            radius = self.vertical_radii.get(tag, 0.0)
            trim = fixture_trim(self.ctx, tag, path, z, radius) if kind == "pipe" else set()
            for index in range(len(path) - 1):
                if index not in trim:
                    for entry in graded:
                        self._leg(found, entry, kind, tag, path, z, index, radius)
        return found

    def _leg(self, found: Hangs, entry: tuple, kind: str, tag: str, path: tuple, z: tuple,
             index: int, radius: float) -> None:
        ceiling, floor, plane, terminals, outline, reason, eave = entry
        a, za, b, zb = path[index], z[index], path[index + 1], z[index + 1]
        riser = LineString([a, b]).length <= VOID_BUFFER_M
        clip = terminal_leg(path, z, index, terminals.get(kind, ()),
                            self.rules.terminal_grace_in * M_PER_IN)
        if clip is not None:  # only what lies past the grace is transit
            a, za, b, zb = clip
            if a == b:
                return
        segment = LineString([a, b])
        cover, soffits = self._cover(ceiling.storey)
        if kind == "pipe":
            cover = casework_cover(self._cabinets, ceiling.storey, cover, segment,
                                   max(za, zb) + radius)
        if isinstance(plane, SlopedPlane):
            # A riser has no length to cut, so it reads the plane at its own point.
            pieces = ([(a, za, zb, segment, plane.z_at(a), plane.z_at(a))] if riser
                      else plane.pieces(a, b, za, zb))
        else:
            pieces = [(a, za, zb, segment, plane, plane)]
        key = (tag, ceiling.room_ref)
        for start, pza, pzb, piece, pa, pb in pieces:
            args = (start, pza, pzb, radius, piece, riser, outline, cover, soffits, floor)
            rows = [replace(row, leg=index) for row in segment_rows(*args, (pa, pb), self.tol)]
            if eave and reason is not None:
                # A declared room's eave: the run is the design, and nobody stands under
                # 5'-0" for a headroom line to protect.
                if rows:
                    found.eave_seen[ceiling.room_ref].add(tag)
                continue
            if eave or reason is None:
                lining = (ceiling.z1_m - ceiling.z0_m
                          if None not in (ceiling.z0_m, ceiling.z1_m) else 0.0)
                for row in rows:  # to pass, a run stands over the lining, not in it
                    if row.needs_m is not None:
                        row = replace(row, needs_m=row.needs_m + lining)
                    _record(found.eaves if eave else found.worst, key, row)
                continue
            # Declared open. The crossing is the DESIGN, so it is evidence for the pass rather
            # than a finding — and the run is then measured again against the headroom line,
            # with no intrusion allowance, because a pipe somebody walks into is a different
            # defect and this is the only check that can see it. Over a flight the flat line
            # is the wrong datum: code.R311_7_2 grades the sloped nosing line there.
            if rows:
                found.crossings[ceiling.room_ref].add(tag)
            head = (min(pa, floor + self.headroom_m), min(pb, floor + self.headroom_m))
            for row in segment_rows(*args, head, 0.0):
                _record(found.low, key, replace(row, leg=index))

    def hidden(self, row: Row) -> bool:
        """Under the house's thresholds for a finished ceiling: grazing it, or a corner clip."""
        return (row.exposure_ft < self.rules.min_ceiling_exposure_ft
                or row.intrusion_in < self.rules.ceiling_intrusion_in)

    def fails(self, runs: Iterable[tuple], room: str | None = None) -> set[str]:
        """The rooms ``runs`` draw a FAIL in; ``room`` asks about that one alone."""
        from typehaus.checks.mep.routing_board import board_rows

        runs = list(runs)
        least = self.rules.min_ceiling_exposure_ft
        found = self.hangs(runs, room)
        return ({at for (_tag, at), row in found.worst.items() if not self.hidden(row)}
                | {at for (_tag, at), row in found.low.items() if row.exposure_ft >= least}
                | {at for _tag, at in board_rows(self.ctx, runs, self.vertical_radii, least,
                                                 room=room)})


def air_interval(za: float, zb: float, radius: float, floor: float, pa: float, pb: float,
                  tol: float) -> tuple[float, float] | None:
    """The ``t`` sub-interval of a segment where the pipe's OUTSIDE is in the room's air.

    ``bottom(t) = z(t) - radius`` must be under the ceiling plane (``pa`` to ``pb`` along the
    segment; equal for a flat ceiling) by more than ``tol``, and ``top(t) = z(t) + radius``
    must be over the storey's floor. Both are linear in ``t``, so each is a half-line and the
    answer is their intersection with ``[0, 1]``.
    """
    lo, hi = 0.0, 1.0
    for coefficient, offset, want_below in (
            (zb - za - (pb - pa), pa - tol + radius - za, True),   # z(t) < plane(t) - tol + r
            (zb - za, floor - radius - za, False)):                # z(t) > floor - r
        if abs(coefficient) < 1e-12:
            if (offset > 0.0) != want_below:
                return None
            continue
        bound = offset / coefficient
        # A negative coefficient flips the inequality, which is why the sense is recomputed
        # rather than assumed: a segment that falls and one that rises cross the same plane
        # from opposite ends of their own parameter.
        below = (coefficient > 0) == want_below
        if below:
            hi = min(hi, bound)
        else:
            lo = max(lo, bound)
    return (lo, hi) if hi - lo > 1e-9 else None


def segment_rows(a: tuple[float, float], za: float, zb: float, radius: float,
                 segment: LineString, riser: bool, outline: Any, cover: Any,
                 soffits: Any, floor: float, plane: float | tuple[float, float],
                 tol: float) -> list[Row]:
    """Each stretch of one segment that hangs in the air, graded against one ``plane``.

    ``plane`` is a height, or the ``(start, end)`` heights of a ceiling that slopes along
    this segment (:mod:`~typehaus.resolve.sloped_ceiling`).

    Lifted out of the grading loop so the plane is an ARGUMENT: a room whose ceiling is
    closed is graded against the ceiling, and a room whose ``exposed_services`` says it is
    open is graded against its headroom line by the same arithmetic. Two planes, one
    measurement — a second copy of this would be two things to keep agreeing.
    """
    pa, pb = plane if isinstance(plane, tuple) else (plane, plane)
    if riser:  # shared with the router: resolve/riser_cover
        return [Row(exposure, depth, a, max(za, zb), None) for exposure, depth in
                riser_row(a, za, zb, radius, outline, cover, soffits, floor, pa, tol)]

    piece = outline.intersection(segment)
    if piece.is_empty or piece.length <= 0:
        return []
    if cover is not None:
        piece = piece.difference(cover)
    if soffits is not None:
        piece = piece.difference(soffits)
    if piece.is_empty or piece.length <= 0:
        return []
    span = segment.length
    rows: list[Row] = []
    for part in (piece.geoms if isinstance(piece, MultiLineString) else [piece]):
        if part.length <= 0:
            continue
        ts = sorted(segment.project(Point(xy)) / span for xy in part.coords)
        air = air_interval(za, zb, radius, floor, pa, pb, tol)
        if air is None:
            continue
        lo, hi = max(ts[0], air[0]), min(ts[-1], air[1])
        if hi <= lo:
            continue
        # Clamped to the band: the pipe's bottom can be below the storey datum (a drop on
        # its way through the floor), and "116 inches below the ceiling" of a 107-inch room
        # is not a number anybody can use. What is true is that it occupies the whole height.
        deepest, t = max((pa + (pb - pa) * t - max(za + (zb - za) * t - radius, floor), t)
                         for t in (lo, hi))
        spot = segment.interpolate(t, normalized=True)
        rows.append(Row((hi - lo) * span * M_TO_FT, deepest / M_PER_IN, (spot.x, spot.y),
                        za + (zb - za) * t, pa + (pb - pa) * t + radius))
    return rows
