"""Where members **hang** — the joints developed inside a carrier's depth.

The hanging condition is geometric, never nominal: a member is *hung* when one of its ends
lands inside the depth of a carrying beam instead of on top of it. That is what
distinguishes the rafters framing into the ridge beam (hung — the rafter tails sit in the
beam's depth) from the floor joists crossing the interior bearing wall (bearing — they sit
on the plate, and :mod:`typehaus.joints.bearing` has them). No member is located because of
what it is called.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from typehaus.hardware.catalog import ROLE_RIDGE_PLATE_STRAP, ROLE_RIDGE_TIE_STRAP
from typehaus.hardware.config import HangerDetectionRules
from typehaus.joints.bearing import is_treated
from typehaus.joints.model import axis_of
from typehaus.joints.ridge_plate import ridge_plate_of
from typehaus.planmath import centerline_endpoints, distance_point_to_segment
from typehaus.quantities import M_PER_FT, M_PER_IN
from typehaus.resolve.framing.profiles import cross_section, is_sawn_lumber
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.sweep import interpolate_along, straight_sweep_band


@dataclass(frozen=True)
class CarryingElement:
    """A beam (framed member or standalone solid) other members can hang off."""

    tag: str
    p0: tuple
    p1: tuple
    z0_m: float
    z1_m: float
    category: str = "beam"
    #: Preservative-treated carrier wood — decides the hanger's COATING (IRC R317.3.1).
    treated: bool = False
    #: Soffit and top at ``p1``, for a carrier that is not level — a TILTED beam
    #: (``Beam.top_rise_end``). ``None`` is a level carrier and the flat pair above answers
    #: for the whole run. Without this the run's bounding box stands in for its section, and
    #: a 2" drainage tilt makes an 11 7/8" beam look 14 1/2" deep — deep enough for every
    #: joist BEARING on it to read as hung inside it.
    z0_end_m: float | None = None
    z1_end_m: float | None = None
    #: The ``FloorSystem`` tag of a floor-opening header/trimmer carrier, else ``""``.
    floor: str = ""
    #: A deck joist or rim: it carries stringer heads only.
    stair_head: bool = False
    #: The uid of the stair whose own stringer heads this board carries, or ``""``.
    stair: str = ""
    #: A floor-opening carrier's storey; half the carrier's plan thickness; an open web.
    storey: str = ""
    half_m: float = 0.0
    open_web: bool = False

    def band_at(self, point) -> tuple[float, float]:
        """``(soffit, top)`` at plan ``point`` along this carrier."""
        if self.z0_end_m is None:
            return self.z0_m, self.z1_m
        seg = (self.p0, self.p1)
        return (interpolate_along(seg, point, self.z0_m, self.z0_end_m),
                interpolate_along(seg, point, self.z1_m, self.z1_end_m))


@dataclass(frozen=True)
class HungConnection:
    """One detected hung end: which member, onto which carrier, sloped or level."""

    member_key: str
    member_profile: str
    carrier_tag: str
    sloped: bool
    # What the carrier IS, not what it is called. A ridge beam takes a strap across it that
    # a girder does not, and reading that off the tag string would be reading a uid.
    carrier_category: str = "beam"
    #: The carrier is preservative-treated wood, so the hanger is ZMAX (IRC R317.3.1).
    carrier_treated: bool = False
    #: The carrier's plan thickness: what the hanger's face nails have to stop in.
    carrier_width_m: float = 0.0
    # Where along the carrier the hung end lands. Two rafters meeting over a ridge share this
    # station, which is what lets a per-PAIR part be counted without dividing by two and
    # hoping.
    station_m: float = 0.0
    #: Plan point of the hung end, in project-frame metres.
    point_m: tuple = (0.0, 0.0)
    #: The carrier's SOFFIT under this end — a hanger seats off the carrier's underside and
    #: carries the member's depth up from there, so the soffit is the face to anchor to.
    carrier_soffit_m: float = 0.0
    #: The hung member's own depth at this end, for a marker sized like the hanger.
    member_depth_m: float = 0.0
    #: The carrier line, snapped to ``"x"``/``"y"``. A hanger straddles the carrier, so the
    #: carrier's direction is what orients it.
    axis: str = "x"
    #: Tag of the ``FloorSystem`` the hung member belongs to, or ``""``. With the carrier it
    #: keys an authored hanger spec (:func:`typehaus.joints.authored.hanger_specs`).
    member_floor: str = ""
    #: The hung member's own category — a ``stringer`` takes a stair-stringer connector.
    member_category: str = ""
    #: The actual carried-member frame, so the seat cannot point back into the carrier.
    outward_xy: tuple[float, float] | None = None
    member_width_m: float | None = None
    seat_z_m: float | None = None
    slope_radians: float = 0.0


def _member_carriers(model: ResolvedModel, rules: HangerDetectionRules) -> list:
    carriers = [
        CarryingElement(tag=f"{member.parent_uid}:{member.child_key}", p0=member.p0,
                        p1=member.p1, z0_m=member.z0_m, z1_m=member.z1_m,
                        category=member.category, half_m=_width_m(member) / 2.0)
        for member in model.all_members()
        if member.category in rules.carrier_member_categories
    ]
    carriers.extend(
        CarryingElement(tag=f"{member.parent_uid}:{member.child_key}", p0=member.p0,
                        p1=member.p1, z0_m=member.z0_m, z1_m=member.z1_m,
                        category=member.category, floor=floor.tag, storey=floor.storey,
                        half_m=_width_m(member) / 2.0,
                        open_web=cross_section(member.profile).shape == "floor_truss")
        for floor in model.floors for member in floor.members
        if member.category in rules.floor_opening_carrier_categories
    )
    carriers.extend(
        CarryingElement(tag=f"{member.parent_uid}:{member.child_key}", p0=member.p0,
                        p1=member.p1, z0_m=member.z0_m, z1_m=member.z1_m,
                        category=member.category, stair_head=True)
        for floor in model.floors for member in floor.members
        if member.category in rules.stair_head_carrier_categories
    )
    carriers.extend(
        CarryingElement(tag=f"{member.parent_uid}:{member.child_key}", p0=member.p0,
                        p1=member.p1, z0_m=member.z0_m, z1_m=member.z1_m,
                        category=member.category, stair=stair.uid, half_m=_width_m(member) / 2.0)
        for stair in model.stairs for member in stair.members
        if (member.connection or "").startswith(rules.stair_head_connection)
    )
    for solid in model.solids:
        if solid.category not in rules.carrier_solid_categories:
            continue
        band = straight_sweep_band(solid)
        treated = is_treated(model, solid.assembly, material_ref=solid.material)
        half = _outline_width_m(solid.outline) / 2.0
        if band is not None:
            (start, end), depth, soffit0, soffit1 = band
            carriers.append(CarryingElement(
                tag=solid.tag, p0=start, p1=end, z0_m=soffit0, z1_m=soffit0 + depth,
                z0_end_m=soffit1, z1_end_m=soffit1 + depth, treated=treated, half_m=half))
            continue
        start, end = centerline_endpoints(list(solid.outline))
        carriers.append(CarryingElement(tag=solid.tag, p0=start, p1=end,
                                        z0_m=solid.z0_m, z1_m=solid.z1_m, treated=treated,
                                        half_m=half))
    return carriers


#: A stringer's plumb cut stands on its carrier's face, not near it.
_TOUCHING_M = M_PER_IN / 8.0


def _member_ends(member) -> list:
    """Both ends as ``(point, bottom_z, top_z)``; a raked member carries its own end
    elevations, which is exactly what tells a ridge connection from an eave one."""
    return [
        (member.p0, member.z0_m, member.z1_m),
        (member.p1,
         member.z0_m if member.z0_end_m is None else member.z0_end_m,
         member.z1_m if member.z1_end_m is None else member.z1_end_m),
    ]


def hung_connections(model: ResolvedModel, rules: HangerDetectionRules) -> list:
    """Every framed member end that hangs in a carrier's depth."""
    carriers = _member_carriers(model, rules)
    if not carriers:
        return []
    gap_tolerance_m = rules.end_gap_tolerance_in * M_PER_IN
    seat_tolerance_m = rules.bearing_seat_tolerance_in * M_PER_IN

    floor_of = {id(member): floor.tag for floor in model.floors for member in floor.members}
    # A floor-opening header hangs; a wall-opening header of the same category does not.
    opening_hangable = {id(member) for floor in model.floors for member in floor.members
                        if member.category in rules.floor_opening_hangable_categories}
    through_opening = _stairs_through_openings(model)
    arrives = {stair.uid: stair.to_storey for stair in model.stairs
               if stair.uid in through_opening}
    found: list = []
    # Each carrier's plan box grown by the end gap: outside it, it is too far to hang from.
    grow = gap_tolerance_m + 1e-9
    boxed = [(c, min(c.p0[0], c.p1[0]) - grow, max(c.p0[0], c.p1[0]) + grow,
              min(c.p0[1], c.p1[1]) - grow, max(c.p0[1], c.p1[1]) + grow) for c in carriers]
    for member in model.all_members():
        if (member.category not in rules.hangable_member_categories
                and id(member) not in opening_hangable):
            continue
        member_key = f"{member.parent_uid}:{member.child_key}"
        member_floor = floor_of.get(id(member), "")
        sloped = member.z0_end_m is not None or member.z1_end_m is not None
        for end_index, (point, bottom_z, top_z) in enumerate(_member_ends(member)):
            best = None
            x, y = point[0], point[1]
            for carrier, x0, x1, y0, y1 in boxed:
                if not (x0 <= x <= x1 and y0 <= y <= y1) or carrier.tag == member_key:
                    continue
                # A deck joist or rim carries a stringer head, and only for a flight landing
                # on a deck edge: one arriving through a floor opening is the stair's detail.
                if carrier.stair_head and (
                        member.category not in rules.stair_head_hung_categories
                        or member.parent_uid in through_opening):
                    continue
                distance = distance_point_to_segment(point, carrier.p0, carrier.p1)
                if distance > gap_tolerance_m:
                    continue
                if ((carrier.stair or (carrier.floor and member.category == "stringer"))
                        and (end_index != _head_end(member)
                             or distance > carrier.half_m + _TOUCHING_M
                             or not _takes_stringer(carrier, member, arrives))):
                    continue
                # A member running alongside a carrier is blocked or nailed to it, never hung.
                if _parallel(member, carrier, rules.parallel_reject_deg):
                    continue
                # Near the carrier's END is not against its face: the member's own width
                # must overlap the carrier's run, or it passes beside it.
                if _past_carrier_end(point, carrier, _width_m(member)):
                    continue
                # A floor-opening carrier takes only its own deck's joists and headers framing
                # INTO it (and a stringer, above): a joist or rim running
                # beside a trimmer pack bears on a plate.
                if carrier.floor and member.category != "stringer" and (
                        member_floor != carrier.floor
                        or member.category not in rules.floor_opening_hung_categories
                        or _end_nailed(member, rules)):
                    continue
                # Bearing on top of the carrier is not a hanger; hanging means the member's
                # depth is developed inside the carrier's depth. Measured AT THE HUNG END's
                # plan point, because a tilted carrier's depth is somewhere different at
                # every station along it.
                carrier_z0, carrier_z1 = carrier.band_at(point)
                if bottom_z >= carrier_z1 - seat_tolerance_m:
                    continue
                if top_z <= carrier_z0 or bottom_z >= carrier_z1:
                    continue
                # One hanger per end, even where carriers overlap in plan: the nearest wins
                # (a header end sits on its own trimmer, not a neighbouring chase's).
                if best is None or distance < best[0] - 1e-9:
                    best = (distance, carrier, carrier_z0)
            if best is None:
                continue
            _distance, carrier, carrier_z0 = best
            other_point, other_bottom_z, _ = _member_ends(member)[1 - end_index]
            dx, dy = other_point[0] - point[0], other_point[1] - point[1]
            run = math.hypot(dx, dy)
            found.append(HungConnection(
                member_key=member_key,
                member_profile=member.profile, carrier_tag=carrier.tag, sloped=sloped,
                carrier_category=carrier.category, carrier_treated=carrier.treated,
                carrier_width_m=2.0 * carrier.half_m,
                station_m=_station_along(point, carrier),
                point_m=(point[0], point[1]), carrier_soffit_m=carrier_z0,
                member_depth_m=max(top_z - bottom_z, 0.0),
                axis=axis_of(carrier.p0, carrier.p1),
                member_floor=member_floor, member_category=member.category,
                outward_xy=(dx / run, dy / run) if run else None,
                member_width_m=_width_m(member),
                seat_z_m=bottom_z,
                slope_radians=math.atan2(other_bottom_z - bottom_z, run)))
    from typehaus.joints.column_hung import column_hung_connections
    from typehaus.joints.landing_hung import landing_hung_connections
    from typehaus.joints.roof_opening import roof_opening_hung_connections

    return (found + column_hung_connections(model, rules) + landing_hung_connections(model)
            + roof_opening_hung_connections(model, rules))


def _head_end(member) -> int:
    """Which end of a raked member is the upper one."""
    return int(member.z1_end_m is not None and member.z1_end_m > member.z1_m)


def _takes_stringer(carrier: CarryingElement, member, arrives: dict[str, str]) -> bool:
    """A free stringer hangs on its stair's own board, or on the trimmer of the opening it
    arrives through (``stairs/stringer_ends.py``). An open-web truss takes no connector: the
    stair nails a board to it."""
    if member.category != "stringer" or member.connection is not None or carrier.open_web:
        return False
    if carrier.stair:
        return member.parent_uid == carrier.stair
    return arrives.get(member.parent_uid) == carrier.storey


def _stairs_through_openings(model: ResolvedModel) -> set[str]:
    """Uids of the stairs authored through a ``FloorOpening``."""
    if model.plan is None:
        return set()
    return {stair.uid for stair in model.stairs
            if getattr(model.plan.by_tag(stair.tag), "floor_opening", None)}


def _parallel(member, carrier: CarryingElement, reject_deg: float) -> bool:
    """The two plan lines within ``reject_deg`` of each other. A zero-length line has no
    direction and is never parallel."""
    mx, my = member.p1[0] - member.p0[0], member.p1[1] - member.p0[1]
    cx, cy = carrier.p1[0] - carrier.p0[0], carrier.p1[1] - carrier.p0[1]
    lengths = math.hypot(mx, my) * math.hypot(cx, cy)
    if lengths < 1e-12:
        return False
    cos_angle = min(abs(mx * cx + my * cy) / lengths, 1.0)
    return math.degrees(math.acos(cos_angle)) < reject_deg


def _outline_width_m(outline) -> float:
    """A thin plan strip's extent across its centreline."""
    (x0, y0), (x1, y1) = centerline_endpoints(list(outline))
    run = math.hypot(x1 - x0, y1 - y0)
    across = [(p[0] * (y1 - y0) - p[1] * (x1 - x0)) / run for p in outline]
    return max(across) - min(across)


def _width_m(member) -> float:
    return member.plan_width_m or cross_section(member.profile).width_m


def _past_carrier_end(point, carrier: CarryingElement, width_m: float) -> bool:
    """The member's footprint lies wholly beyond either end of the carrier's run."""
    run = math.dist(carrier.p0, carrier.p1)
    if run < 1e-9:
        return False
    station = _station_along(point, carrier)
    return station < -width_m / 2.0 - 1e-6 or station > run + width_m / 2.0 + 1e-6


def _end_nailed(member, rules: HangerDetectionRules) -> bool:
    """A sawn opening joint short enough for R502.10 to allow nails instead of a hanger."""
    if not is_sawn_lumber(member.profile):
        return False
    if member.category == "header":
        return member.length_m <= rules.sawn_header_hanger_over_ft * M_PER_FT + 1e-9
    return member.length_m <= rules.sawn_tail_hanger_over_ft * M_PER_FT + 1e-9


def _station_along(point, carrier: CarryingElement) -> float:
    """How far along the carrier's own axis a hung end lands, in meters from its start."""
    (ax, ay), (bx, by) = carrier.p0, carrier.p1
    dx, dy = bx - ax, by - ay
    run = math.hypot(dx, dy)
    if run < 1e-9:
        return 0.0
    return ((point[0] - ax) * dx + (point[1] - ay) * dy) / run


#: Two rafter ends this close along the ridge are the same station — one opposing pair, one
#: strap. They are trimmed to opposite faces of the beam, so they never share a plan point;
#: what they share is the station, and half an inch is far tighter than the 16" that separates
#: one station from the next.
_PAIR_STATION_TOL_M = 0.5 * M_PER_IN


@dataclass(frozen=True)
class RidgeStraps:
    """The straps over one ridge carrier, and the rafter ends that got none."""

    carrier_tag: str
    #: One station per PAIR, in metres along the carrier from its start. Counted by station
    #: rather than as ``hangers // 2``, so a rafter that has lost its opposite number shows
    #: up as an uncounted end rather than half a strap.
    stations_m: tuple[float, ...]
    unpaired: int
    p0: tuple
    p1: tuple
    #: The carrier's TOP: a strap crosses over the peak, not through the beam.
    z_m: float
    axis: str
    #: Which strap: LSTA24 over a hung ridge, LSTA18 over a beveled plate.
    role: str = ROLE_RIDGE_TIE_STRAP


def _pair_stations(values: list[float]) -> tuple[list[float], int]:
    """Opposing ends matched by station, and how many had no opposite number."""
    paired: list[float] = []
    unpaired, index = 0, 0
    while index < len(values):
        if (index + 1 < len(values)
                and values[index + 1] - values[index] <= _PAIR_STATION_TOL_M):
            # The two ends may be trimmed to opposite faces of the beam and never share a
            # plan point; the strap sits between them, which is their mean station.
            paired.append((values[index] + values[index + 1]) / 2.0)
            index += 2
        else:
            unpaired += 1
            index += 1
    return paired, unpaired


def _plate_straps(model: ResolvedModel) -> list:
    """One strap per opposing pair over a beveled ridge plate (TJ-4000 R14/R14W)."""
    found = []
    for roof in model.roofs:
        plate = ridge_plate_of(roof)
        if plate is None:
            continue
        rafters = [m for m in roof.members if m.category == "rafter"]
        paired, unpaired = _pair_stations(sorted(_station_along(m.p1, plate) for m in rafters))
        if paired:
            found.append(RidgeStraps(
                carrier_tag=f"{plate.parent_uid}:{plate.child_key}",
                stations_m=tuple(paired), unpaired=unpaired, p0=plate.p0, p1=plate.p1,
                z_m=roof.ridge_z_m, axis=axis_of(plate.p0, plate.p1),
                role=ROLE_RIDGE_PLATE_STRAP))
    return found


def ridge_strap_pairs(model: ResolvedModel, rules: HangerDetectionRules) -> list:
    """One entry per ridge carrier: where its straps go, and how many ends are unpaired.

    The sloped hanger holds a rafter up in the beam's depth and does nothing across the
    peak. Weyerhaeuser's H5S ridge detail adds an LSTA24 rafter-to-rafter over the top for
    any slope above 3:12 (catlin's 4:12 is squarely in it) and APA D710 10c calls for the
    same from 1/4:12.
    """
    carriers = {carrier.tag: carrier for carrier in _member_carriers(model, rules)}
    stations: dict[str, list[float]] = {}
    for connection in hung_connections(model, rules):
        if connection.carrier_category != "ridge_beam":
            continue
        stations.setdefault(connection.carrier_tag, []).append(connection.station_m)

    found = []
    for carrier_tag in sorted(stations):
        paired, unpaired = _pair_stations(sorted(stations[carrier_tag]))
        if not paired:
            continue
        carrier = carriers.get(carrier_tag)
        if carrier is None:
            continue
        found.append(RidgeStraps(
            carrier_tag=carrier_tag, stations_m=tuple(paired), unpaired=unpaired,
            p0=carrier.p0, p1=carrier.p1, z_m=carrier.z1_m,
            axis=axis_of(carrier.p0, carrier.p1)))
    return found + _plate_straps(model)


def point_along(carrier_p0: tuple, carrier_p1: tuple, station_m: float) -> tuple:
    """The plan point ``station_m`` along a carrier — the inverse of :func:`_station_along`."""
    (ax, ay), (bx, by) = carrier_p0, carrier_p1
    dx, dy = bx - ax, by - ay
    run = math.hypot(dx, dy)
    if run < 1e-9:
        return (ax, ay)
    return (ax + dx * station_m / run, ay + dy * station_m / run)
