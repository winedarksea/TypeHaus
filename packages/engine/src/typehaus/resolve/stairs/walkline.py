"""The sloped walking line of a resolved stair, per flight.

Extracted from ``checks/code/mn_residential/stairs.py`` so the resolver can rake a
``Railing`` with ``serves_stair`` along the same nosing line the R311.7 checks measure
against — one derivation, two consumers, no drift. The checks keep importing
:func:`flight_stations` (their ``_flight_stations``) from here unchanged.

Everything reads the *resolved* stair members (measure-the-output doctrine): tread riser
lines, winder fan lines and landing edges, never the authored inputs.
"""

from __future__ import annotations

import math

from shapely.geometry import Polygon

from typehaus.resolve.framing.profiles import cross_section

#: How far a plan point may sit from every flight centreline before it is judged *off* the
#: stair. 2 m clears a rail path at the far edge of a code-width flight plus a landing's
#: depth without ever reaching the next lane's flight one storey away in plan. Lives here,
#: beside the derivation it qualifies, because both the resolver that rakes a rail and the
#: check that measures one have to mean the same thing by "beside this flight".
RAIL_LATERAL_REACH_M = 2.0

#: Categories whose top face is a surface a foot lands on, ascending order aside.
WALKING_CATEGORIES = frozenset({"tread", "winder", "landing"})

#: How far off the flight to step, as fractions of a going. One probe is not enough in
#: either direction: a short step lands on a narrow threshold and a long one clears it. The
#: outermost reach is bounded by the code rather than by taste — R311.7.6 puts a landing at
#: least 36" deep in the direction of travel at both ends of a flight, so anything found
#: within that of the nosing IS this flight's landing and not some other floor. Two goings
#: is 20"-22" here, comfortably inside it, and the elevation band below is what actually
#: keeps a surface at the wrong level out.
#:
#: ST-SG-PORCH is why the long reaches exist: it heads onto 12" of W-SG-E1's wall top,
#: decked flush with the porch plank beside it and deliberately NOT MODELLED (3 sf of trim
#: over concrete with nothing to frame — params/sunken_garden.py). Probing only one going
#: out lands in that gap and reports UNKNOWN about a surface that is continuous underfoot.
_PROBE_FRACTIONS = (0.35, 0.6, 1.0, 1.5, 2.0)


def ascent_probes(members, going_m: float, at_top: bool) -> list[tuple[float, float]]:
    """Plan points stepping off the flight at the foot or the head.

    The floor a flight springs from and the floor it arrives at are both beyond the
    flight's own footprint, and neither can be found by probing a tread. The head is inside
    the flight's own well, a hole in the very deck being looked for; the foot of an upper
    flight in a stacked well (catlin's ST-M2S) stands over the well of the flight below it.
    """
    walking = sorted((member for member in members if member.category in WALKING_CATEGORIES),
                     key=lambda member: member.z1_m)
    if len(walking) < 2:
        return []

    def centre(member):
        if member.plan_outline:
            middle = Polygon(member.plan_outline).centroid
            return middle.x, middle.y
        return ((member.p0[0] + member.p1[0]) / 2.0, (member.p0[1] + member.p1[1]) / 2.0)

    near, inboard = (walking[-1], walking[-2]) if at_top else (walking[0], walking[1])
    x0, y0 = centre(near)
    x1, y1 = centre(inboard)
    # ``inboard`` is the neighbour INSIDE the run at either end, so ``near - inboard``
    # always points off the flight — up-and-out at the head, down-and-out at the foot.
    dx, dy = x0 - x1, y0 - y1
    span = math.hypot(dx, dy)
    if span < 1e-9:
        return []
    step = max(span, going_m)
    return [(x0 + dx / span * step * f, y0 + dy / span * step * f)
            for f in _PROBE_FRACTIONS]


def finished_step_elevation(stair, member) -> float:
    """Top of a walking member's separate finish, or its own top when bare."""
    # Small synthetic stairs in railing tests predate the resolved finish field.
    return member.z1_m + getattr(stair, "finish_thickness_m", 0.0)


def level_landing_is_complete(stair) -> bool:
    """A level turn has exactly its two named decks at the same finished height."""
    if stair.layout != "u_level_landing":
        return True
    landings = [member for member in stair.members if member.category == "landing"]
    return ({member.child_key for member in landings}
            == {"landing-lower", "landing-upper"}
            and len(landings) == 2
            and abs(landings[0].z1_m - landings[1].z1_m) <= 1e-6)


def intermediate_step_elevations(stair) -> list[float]:
    """Finished step levels, counting a level U landing's two decks once.

    Only the specifically paired landing decks may share a step. A missing or uneven
    half remains visible to the built-stair checks rather than being silently deduped.
    """
    walking = [member for member in stair.members
               if member.category in {"tread", "winder", "landing"}]
    if not level_landing_is_complete(stair) or stair.layout != "u_level_landing":
        return sorted(finished_step_elevation(stair, member) for member in walking)
    landings = [member for member in walking if member.category == "landing"]
    return sorted([finished_step_elevation(stair, member) for member in walking
                   if member.category != "landing"]
                  + [finished_step_elevation(stair, landings[0])])


def flight_stations(stair) -> dict[str, list[tuple[tuple[float, float],
                                                   tuple[float, float], float]]]:
    """Per flight, the nosing stations of the sloped walking line, in climb order.

    A station is ``(a, b, z)``: the finished nosing segment at its
    tread's finished walking elevation. R311.7.2 measures plumb from the sloped line
    adjoining the nosings, so the line to sample is the interpolation between
    consecutive stations of one flight — never across flights, whose runs occupy
    different lanes.
    """
    flights: dict[str, list] = {}
    for member in stair.members:
        if member.category == "winder":
            flights.setdefault("winder", []).append((
                *(member.nosing_line or (member.p0, member.p1)),
                finished_step_elevation(stair, member)))
        elif member.category == "tread" and member.riser_line is not None:
            a, b = member.nosing_line or member.riser_line
            key = member.child_key.rsplit("-", 1)[0]
            flights.setdefault(key, []).append((a, b,
                                                finished_step_elevation(stair, member)))
        elif member.category == "landing":
            # A landing's walking surface: its two end edges at the deck face, swept from
            # the member axis by the profile's true half-width.
            (x0, y0), (x1, y1) = member.p0, member.p1
            run = math.hypot(x1 - x0, y1 - y0)
            if run < 1e-9:
                continue
            ux, uy = (x1 - x0) / run, (y1 - y0) / run
            half = cross_section(member.profile).width_m / 2.0
            px, py = -uy * half, ux * half
            stations = [
                ((x0 - px, y0 - py), (x0 + px, y0 + py),
                 finished_step_elevation(stair, member)),
                ((x1 - px, y1 - py), (x1 + px, y1 + py),
                 finished_step_elevation(stair, member)),
            ]
            nose = next((part for part in getattr(stair, "finish_parts", ())
                         if part.key == f"{member.child_key}:nosing"), None)
            if nose is not None:
                # The landing lip closes the interval between the flight's finished
                # arrival nose and its structural deck. Leaving that gap sends a rail
                # point into the neighbouring U flight's elevation instead.
                a, b = nose.outline[-2:]
                midpoint = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                edge_index = min(range(2), key=lambda i: math.dist(
                    midpoint, tuple((x + y) / 2 for x, y in zip(
                        stations[i][0], stations[i][1], strict=True))))
                edge_a, edge_b, _ = stations[edge_index]
                cross = ((b[0] - a[0]) * (edge_b[1] - edge_a[1])
                         - (b[1] - a[1]) * (edge_b[0] - edge_a[0]))
                # A split landing's side lip joins its other half across the partition;
                # it is not an end of this landing's longitudinal walking route.
                if abs(cross) < 1e-7:
                    if ((b[0] - a[0]) * (edge_b[0] - edge_a[0])
                            + (b[1] - a[1]) * (edge_b[1] - edge_a[1])) < 0:
                        a, b = b, a
                    stations[edge_index] = (a, b, nose.z1_m)
            flights[member.child_key] = stations
    for key, stations in flights.items():
        stations.sort(key=lambda station: station[2])
        # Extend a straight flight one station past its top riser: the sloped line runs
        # to the edge it arrives at (the landing zone or the arrival deck), one going
        # beyond and one riser above the last nosing. Only tread flights extend — a
        # landing's stations already are its edges, and a winder fan's continuation is
        # the straight flight itself (its first riser line lies on the turn's departing
        # edge).
        if key.startswith("tread") and len(stations) >= 2:
            (a0, b0, z0), (a1, b1, z1) = stations[-2], stations[-1]
            stations.append(((2 * a1[0] - a0[0], 2 * a1[1] - a0[1]),
                             (2 * b1[0] - b0[0], 2 * b1[1] - b0[1]), 2 * z1 - z0))
    if "winder" in flights:
        departing = min((stations[0] for key, stations in flights.items()
                         if key.startswith("tread") and stations), key=lambda s: s[2], default=None)
        if departing is not None:
            flights["winder"].append(departing)
        spiral = getattr(stair, "spiral", None)
        if spiral is not None:  # the platform's edge is the arrival nosing
            flights["winder"].append((*spiral.arrival_line(), stair.arrival_elevation_m))
    return flights


#: R311.7.6's minimum landing dimension in the direction of travel.
LANDING_MIN_DEPTH_M = 0.9144


def headroom_stations(stair) -> dict[str, list[tuple[tuple[float, float],
                                                     tuple[float, float], float]]]:
    """:func:`flight_stations` with each landing cut to R311.7.6's 36" from its flight edge.

    U-turn half-landings (``u_split.py``) are entered and left
    across the edge their flight meets (the deck's ``p0``); depth past 36" from it is a
    dead end the walk never crosses. R311.7.2 keeps the stairway's REQUIRED parts clear, so
    a pipe over that excess does not shrink the landing below code — it just is not
    counted. ``code.R311_7_2_stair_headroom`` and the router's headroom prism both read this.
    """
    flights = flight_stations(stair)
    for key, stations in flights.items():
        if not key.startswith("landing") or len(stations) != 2:
            continue
        (a0, b0, z0), (a1, b1, z1) = stations
        depth = math.hypot(a1[0] - a0[0], a1[1] - a0[1])
        if depth <= LANDING_MIN_DEPTH_M:
            continue
        t = LANDING_MIN_DEPTH_M / depth
        stations[1] = ((a0[0] + (a1[0] - a0[0]) * t, a0[1] + (a1[1] - a0[1]) * t),
                       (b0[0] + (b1[0] - b0[0]) * t, b0[1] + (b1[1] - b0[1]) * t), z1)
    return flights


def flight_walklines(stair, include_arrival: bool = True, flights_only: bool = False
                     ) -> list[list[tuple[float, float, float]]]:
    """Each flight's walking line as a 3D centreline: station midpoints, climb order.

    The reduction a railing rake needs: a rail authored *alongside* a flight projects onto
    the flight's centreline, and the projection parameter carries the elevation because the
    rail runs parallel to the flight axis. Degenerate flights (fewer than two stations)
    contribute nothing.

    ``include_arrival=False`` drops the synthetic station :func:`flight_stations` extends a
    tread flight by — the arrival edge, one going past the top nosing. That extension is
    right for *raking* a rail, which runs out onto the deck it arrives at, and wrong for
    asking how long the flight is: R311.7.8.2 wants a handrail continuous from a point above
    the lowest riser to a point above the top riser, and the deck beyond the top riser is
    not part of that measurement.

    ``flights_only=True`` drops the *landings* as well. They are stations of the walking
    line — a rail rakes across one — but they are not flights, and R311.7.8.2 asks its
    question about a flight: a handrail is expressly permitted to be interrupted at a turn
    or a landing, which is where the newel goes.
    """
    lines: list[list[tuple[float, float, float]]] = []
    for key, stations in flight_stations(stair).items():
        if flights_only and not (key.startswith("tread") or key == "winder"):
            continue
        used = stations
        if not include_arrival and key.startswith("tread") and len(stations) >= 3:
            used = stations[:-1]
        line = [((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, z) for a, b, z in used]
        if len(line) >= 2:
            lines.append(line)
    return lines


def walkline_z_at(lines: list[list[tuple[float, float, float]]],
                  point: tuple[float, float],
                  max_lateral_m: float, *,
                  extrapolate_ends: bool = False) -> float | None:
    """Walking-surface elevation under plan ``point``, off the nearest flight centreline.

    The point is projected onto every centreline segment; the closest one in plan wins and
    its interpolated ``z`` is returned. ``None`` when every flight is farther than
    ``max_lateral_m`` away — the caller's cue that the point is off the stair (a rail run
    continuing past the flight onto a floor edge).

    **A segment the point projects *inside* always beats one it projects past the end of**,
    however much nearer that end happens to be. Ranking on clamped distance alone let a
    *neighbouring* flight's endpoint win over the flight the point actually runs beside:
    on a winder stair, the first band of the wall rail can sit 0.40 m from the straight flight
    it rakes along and 0.28 m from the last nosing of the fan below it, and would take the
    fan's elevation, 0.416 m out of step with its neighbours. Clamping is what a
    *lateral* reach test is for; it is not a way to decide which flight a point belongs to.
    """
    interior: tuple[float, float] | None = None  # (plan distance, z), projection in [0,1]
    beyond: tuple[float, float] | None = None    # (plan distance, z), projection clamped
    px, py = point
    for line in lines:
        # Pairwise along the polyline: ``line[1:]`` is one shorter on purpose.
        for index, ((x0, y0, z0), (x1, y1, z1)) in enumerate(
                zip(line, line[1:], strict=False)):
            dx, dy = x1 - x0, y1 - y0
            run2 = dx * dx + dy * dy
            raw = 0.0 if run2 < 1e-18 else ((px - x0) * dx + (py - y0) * dy) / run2
            t = max(0.0, min(1.0, raw))
            dist = math.hypot(px - (x0 + dx * t), py - (y0 + dy * t))
            height_t = (raw if extrapolate_ends and (
                (index == 0 and raw < 0) or (index == len(line)-2 and raw > 1)) else t)
            candidate = (dist, z0 + (z1 - z0) * height_t)
            if -1e-9 <= raw <= 1.0 + 1e-9:
                if interior is None or dist < interior[0]:
                    interior = candidate
            elif beyond is None or dist < beyond[0]:
                beyond = candidate
    best = interior if interior is not None else beyond
    if best is None or best[0] > max_lateral_m:
        return None
    return best[1]


#: Two stations whose elevations agree within this are on one flat surface — a landing,
#: whose two edges are its two stations. A riser is never this small.
_FLAT_Z_TOLERANCE_M = 1e-6


def stair_walk_stations(stair) -> list[tuple[tuple[float, float],
                                             tuple[float, float], float]]:
    """The whole stair's walking route as ONE ordered list of stations, bottom to top.

    :func:`flight_stations` answers "where are this flight's nosings"; the plan symbol asks
    a different question — "where does a person walking this stair actually go" — and the
    answer has to cross flights: it is what the travel line follows, and interpolating it in
    ``z`` is what locates the plan cut's break line on a tread, a landing edge or a winder
    fan alike.

    Stations, not midpoints, because the drawing needs the ``(a, b)`` segment itself: at the
    break it gives the flight's width *and* its orientation, and on a winder that segment is
    the fan line, which is exactly perpendicular to travel where a bounding box is not.

    Flights are ordered by their first station's elevation. One wrinkle: a **landing**'s two
    stations sit at equal ``z``, so their order is whichever way its deck member happens to
    be drawn, and naive chaining zig-zags a U. Each successive *flat* line is oriented so it
    starts at the end nearer where the previous line left off. A sloped flight is never
    reversed — its climb order is meaning, not convention.

    :func:`flight_walklines` is untouched, so the R311.7 checks and the railing rake go on
    measuring per flight, which is the question they ask.
    """
    def _mid(station) -> tuple[float, float]:
        (ax, ay), (bx, by), _ = station
        return ((ax + bx) / 2.0, (ay + by) / 2.0)

    flights = [(key, stations) for key, stations in flight_stations(stair).items()
               if len(stations) >= 2]
    flights.sort(key=lambda item: (item[1][0][2], item[0]))
    route: list[tuple[tuple[float, float], tuple[float, float], float]] = []
    for _key, stations in flights:
        used = list(stations)
        flat = abs(used[-1][2] - used[0][2]) <= _FLAT_Z_TOLERANCE_M
        if route and flat:
            tail = _mid(route[-1])
            if (math.dist(tail, _mid(used[-1])) < math.dist(tail, _mid(used[0]))):
                used.reverse()
        for station in used:
            if (route and math.dist(_mid(route[-1]), _mid(station)) < 1e-7
                    and abs(route[-1][2] - station[2]) <= _FLAT_Z_TOLERANCE_M):
                continue
            route.append(station)
    return route


def winder_surface_z_at(stair, point: tuple[float, float]) -> float | None:
    """The ruled nosing surface at a turn point, including its wide wall-rail edge.

    Projecting an outside handrail onto fan midpoints can select a different tread.
    Signed distance between adjacent finished nosing planes preserves the elevation at
    every point along each nose, across the complete clear stair width.
    """
    layout = getattr(stair, "winder_turn", None)
    if layout is None:
        return None
    from shapely.geometry import Point, Polygon

    if not Polygon(layout.footprint).buffer(stair.nosing_depth_m + 1e-7).covers(Point(point)):
        return None
    winders = sorted((m for m in stair.members if m.category == "winder"), key=lambda m: m.z1_m)
    departing = min((m for m in stair.members if m.category == "tread"),
                    key=lambda m: m.z1_m, default=None)
    if departing is None or departing.nosing_line is None:
        return None
    noses = [m.nosing_line for m in winders] + [departing.nosing_line]
    for index, member in enumerate(winders):
        normal0, normal1 = layout.normals[index:index + 2]
        a, b = noses[index][0], noses[index + 1][0]
        before = (point[0] - a[0]) * normal0[0] + (point[1] - a[1]) * normal0[1]
        after = (point[0] - b[0]) * normal1[0] + (point[1] - b[1]) * normal1[1]
        if before >= -1e-7 and after <= 1e-7 and before - after > 1e-7:
            fraction = max(0.0, min(1.0, before / (before - after)))
            return finished_step_elevation(stair, member) + fraction * stair.riser_height_m
    return None
