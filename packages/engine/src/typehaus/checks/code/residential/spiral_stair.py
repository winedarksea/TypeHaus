"""R311.7.10.1 spiral stairs: size, headroom, foot, platform, handrail and guards.

One id grades everything a straight-flight rule cannot: those rules return N/A for a spiral
and name this one. A dimension the maker does not publish is UNKNOWN, never a pass.
"""

from __future__ import annotations

import math
from typing import Any

from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient

from typehaus.checks.code.residential._common import (
    SPIRAL_CHECK,
    _fail,
    _na,
    _pass,
    _unknown,
)
from typehaus.checks.code.residential.edge_coverage import (
    _GUARD_TRIGGER_DROP,
    _closures_at,
    _uncovered_runs,
)
from typehaus.checks.code.residential.inner_decks import without_voids
from typehaus.checks.code.residential.spiral_foot import measure_foot, quarter_circle
from typehaus.checks.code.residential.spiral_headroom import measure_headroom, walking_platform
from typehaus.checks.code.residential.spiral_platform import clear_way
from typehaus.checks.code.residential.stair_arrival import _wall_polygon
from typehaus.checks.code.residential.stairless import no_stairs
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding
from typehaus.quantities import inch
from typehaus.resolve.guard_lines import guard_lines
from typehaus.resolve.overlay import difference
from typehaus.resolve.railings.wall_contact import nearest_wall_face
from typehaus.resolve.stairs.spiral_geometry import SPIRAL_HEADROOM_M
from typehaus.resolve.stairs.spiral_landing import SpiralLanding, spiral_landing
from typehaus.resolve.stairs.spiral_solids import RAIL
from typehaus.resolve.walking_surface import surfaces_at

_CODE = "R311.7.10.1"
MIN_WIDTH_M = inch(26).meters
MAX_WALKLINE_RADIUS_M = inch(24.5).meters
MIN_WALKLINE_DEPTH_M = inch(6.75).meters
MAX_RISER_M = inch(9.5).meters
_RAIL_HEIGHT_M = (inch(34).meters, inch(38).meters)  # R311.7.8.1
_RAIL_DIAMETER_M = (inch(1.25).meters, inch(2).meters)  # R311.7.8.5 type I
_RAIL_CLEARANCE_M = inch(1.5).meters  # R311.7.8.3
_STAIR_GUARD_M = inch(34).meters  # R312.1.2 exception 1
_GUARD_M = inch(36).meters
_STAIR_SPHERE_M = inch(4.375).meters  # R312.1.3 exception 2
_SPHERE_M = inch(4).meters
_GUARD_PLANE_M = inch(6).meters  # a guard this near the edge guards it
_TOL_M = 1e-6
_WAY_TOL_M = inch(0.02).meters  # clear_way's bisection and faceted arcs
_REACH_M = tuple(inch(v).meters for v in (3, 6, 9, 12))  # to a deck across a wall
_PROBES_M = tuple(inch(v).meters for v in (1, 2, 3, 4))
_SAMPLE_M = inch(1).meters
_GROUND_TOL_M = 1e-3


def _in(value_m: float) -> str:
    return f"{value_m / .0254:.2f}\""


@check(Tier.CODE, SPIRAL_CHECK)
def spiral_stair(ctx: CheckContext) -> list[Finding]:
    if not ctx.model.stairs:
        return [no_stairs(ctx, SPIRAL_CHECK, _CODE)]
    out: list[Finding] = []
    for stair in ctx.model.stairs:
        if stair.spiral is None:
            continue
        out += [_size(stair), _headroom(ctx, stair), _foot(ctx, stair),
                _platform(ctx, stair), *_handrail(ctx, stair), _guards(stair)]
    return out or [_na(SPIRAL_CHECK, f"all {len(ctx.model.stairs)} stairs are straight, U or "
                       "winder flights; none is a spiral", (), _CODE)]


def _size(stair: Any) -> Finding:
    spiral = stair.spiral
    width = min(spiral.published_width_m, spiral.drawn_width_m)
    problems = []
    if width < MIN_WIDTH_M - _TOL_M:
        problems.append(f"clear width {_in(width)} < 26\"")
    if spiral.walkline_radius_m > MAX_WALKLINE_RADIUS_M + _TOL_M:
        problems.append(f"walkline radius {_in(spiral.walkline_radius_m)} > 24.5\"")
    if spiral.walkline_depth_m < MIN_WALKLINE_DEPTH_M - _TOL_M:
        problems.append(f"walkline depth {_in(spiral.walkline_depth_m)} < 6.75\"")
    if stair.riser_height_m > MAX_RISER_M + _TOL_M:
        problems.append(f"riser {_in(stair.riser_height_m)} > 9.5\"")
    treads = sorted((m for m in stair.members if m.category == "winder"), key=lambda m: m.z1_m)
    areas = [Polygon(m.plan_outline).area for m in treads]
    rises = [b.z1_m - a.z1_m for a, b in zip(treads, treads[1:], strict=False)]
    if (len(treads) != spiral.tread_count or max(areas) - min(areas) > 1e-6
            or any(abs(rise - stair.riser_height_m) > _TOL_M for rise in rises)):
        problems.append("the treads are not identical")
    known = spiral.hub_radius_m is not None
    hub = "hub" if known else "column"
    text = (f"{stair.tag}: {spiral.tread_count} treads, {stair.riser_count} risers at "
            f"{_in(stair.riser_height_m)} (max 9.5\"); clear width {_in(width)} (published "
            f"{_in(spiral.published_width_m)}, drawn {_in(spiral.drawn_width_m)}, min 26\"); "
            f"walkline radius {_in(spiral.walkline_radius_m)} (12\" off the {hub}, max 24.5\"); "
            f"depth there {_in(spiral.walkline_depth_m)} from nosing to nosing where they cross it "
            "(R311.7.5.2.1's method, R311.7.10.1 stating none), "
            f"{_in(spiral.walkline_square_depth_m)} square to the nosing (R311.7.5.2's), "
            "min 6.75\"")
    if not known:
        text += ("; the hub is unpublished and read as the column, which understates the depth "
                 "and overstates the drawn width, so the published width governs")
    if problems:
        return _fail(SPIRAL_CHECK, f"{text}; {'; '.join(problems)}", (stair.tag,), _CODE)
    if spiral.walkline_square_depth_m < MIN_WALKLINE_DEPTH_M - _TOL_M:
        return _unknown(SPIRAL_CHECK, f"{text}; the two methods disagree on 6.75\"",
                        (stair.tag,), _CODE)
    return _pass(SPIRAL_CHECK, text, _CODE)


def _headroom(ctx: CheckContext, stair: Any) -> Finding:
    measured = measure_headroom(ctx.model, stair)
    how = ("measured plumb from the nosing line (R311.7.2's method; R311.7.10.1 states none) "
           "to finished ceilings, structure, runs and the stair's own parts")
    if measured.excluded:
        how += f"; {', '.join(measured.excluded)} is off the platform's walking surface"

    def words(item) -> str:
        x, y = item.at
        return (f"{_in(item.height_m)} over the {item.over} under {item.under} at "
                f"({x / .0254:.1f}\", {y / .0254:.1f}\")")

    low = [c for c in measured.clearances if c.height_m < SPIRAL_HEADROOM_M - _TOL_M]
    if low:
        tags = tuple(dict.fromkeys((stair.tag, *(
            c.under for c in low if not c.under.startswith("its own")))))
        return _fail(SPIRAL_CHECK, f"{stair.tag} headroom under 78\": "
                     f"{'; '.join(words(c) for c in low)} — {how}", tags, _CODE)
    if measured.unknown_at is not None or not measured.clearances:
        x, y = measured.unknown_at or stair.spiral.center
        return _unknown(SPIRAL_CHECK, f"{stair.tag}: nothing modelled over the walk at "
                        f"({x / .0254:.1f}\", {y / .0254:.1f}\"), so its headroom is "
                        "unmeasured", (stair.tag,), _CODE)
    return _pass(SPIRAL_CHECK, f"{stair.tag} headroom (min 78\"): "
                 f"{'; '.join(words(c) for c in measured.clearances[:4])} — {how}", _CODE)


def _foot(ctx: CheckContext, stair: Any) -> Finding:
    flight = min(stair.spiral.published_width_m, stair.spiral.drawn_width_m)
    foot = measure_foot(ctx.model, stair, flight - _WAY_TOL_M)
    sq_in, need = foot.area_m2 / .0254 ** 2, quarter_circle(flight) / .0254 ** 2
    text = (f"{stair.tag}'s foot keeps a way {_in(foot.clear_m)} wide in to the first nosing "
            f"for a {_in(flight)} flight, and {sq_in:.0f} sq in of floor in the quarter turn "
            f"before it (min {need:.0f}, a quarter circle of the flight's width; R311.7.6, its "
            "36\" depth is for a straight run)")
    tags, by = (stair.tag, *foot.pinched_by), ", ".join(foot.pinched_by) or "the kit itself"
    if foot.clear_m < flight - _WAY_TOL_M:
        return _fail(SPIRAL_CHECK, f"{text}; narrower than the flight, by {by}", tags, "R311.7.6")
    if foot.area_m2 < quarter_circle(flight - _WAY_TOL_M):
        return _fail(SPIRAL_CHECK, f"{text}; too little floor, by {by}", tags, "R311.7.6")
    if foot.floor == "missing":
        return _fail(SPIRAL_CHECK, f"{text}; part of it has no floor at the stair's foot",
                     (stair.tag,), "R311.7.6")
    if foot.floor == "unmodelled":
        return _unknown(SPIRAL_CHECK, f"{text}; no floor is modelled at the stair's foot",
                        (stair.tag,), "R311.7.6")
    return _pass(SPIRAL_CHECK, text, "R311.7.6")


def _side_states(ctx: CheckContext, stair: Any) -> tuple[dict[str, str], list[Any]]:
    """Each platform side but the arrival (``rail``, ``floor``, ``wall`` or ``open``), and
    every stretch of floor to step off onto."""
    spiral, out, exits = stair.spiral, {}, []
    outward = {"south": (0.0, -1.0), "north": (0.0, 1.0), "east": (1.0, 0.0),
               "west": (-1.0, 0.0)}
    top = spiral.platform_z1_m
    walls = [hull for wall in ctx.model.walls if wall.z0_m < top + _GUARD_M / 2 < wall.z1_m
             and (hull := _wall_polygon(wall)) is not None]
    for side, (nx, ny) in outward.items():
        if side == spiral.arrival_side():
            continue
        if spiral.rail is not None and side in spiral.rail.platform_sides:
            out[side] = "rail"
            continue
        (ax, ay), (bx, by) = spiral.platform_edge(side)
        states = set()
        steps = max(2, math.ceil(math.hypot(bx - ax, by - ay) / _SAMPLE_M))
        for k in range(steps):
            t = (k + 0.5) / steps
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            # A wall across the way out, not one running alongside it.
            way = LineString([(x, y), (x + nx * _SPHERE_M, y + ny * _SPHERE_M)])
            if any(wall.intersects(way) for wall in walls):
                states.add("wall")
            elif any(abs((s.surface_m if s.surface_m is not None else s.deck_top_m) - top)
                     <= stair.riser_height_m / 4 for d in _PROBES_M
                     for s in surfaces_at(ctx.model, (x + nx * d, y + ny * d))):
                states.add("floor")
                ends = [(ax + (bx - ax) * s, ay + (by - ay) * s)
                        for s in (k / steps, (k + 1) / steps)]
                exits.append((*ends, (nx, ny)))
            else:
                states.add("open")
        out[side] = "open" if "open" in states else "floor" if "floor" in states else "wall"
    return out, exits


def _short_landing(stair: Any, landing: SpiralLanding) -> tuple[str, list[str]]:
    """The landing's size in words, and each onward flight it is too small for.

    R311.7.6: as wide as the flight it serves and 36" deep in a straight run's direction. The
    kit's column is the stair's newel, so it may stand in that area.
    """
    (x, y), r = stair.spiral.center, stair.spiral.inner_radius_m
    ground = landing.shape.union(Point(x, y).buffer(r + _GROUND_TOL_M)).buffer(_GROUND_TOL_M)
    x0, y0, x1, y1 = landing.shape.bounds
    text, short = f"{_in(x1 - x0)} x {_in(y1 - y0)} overall", []
    for flight in landing.onward:
        (a, b), (nx, ny) = flight.foot, flight.climbs
        back = Polygon([a, b, (b[0] - nx * _GUARD_M, b[1] - ny * _GUARD_M),
                        (a[0] - nx * _GUARD_M, a[1] - ny * _GUARD_M)])
        if difference(back, ground).area > _GROUND_TOL_M:
            short.append(f"under {_in(math.dist(a, b))} x 36\" at the foot of {flight.tag}")
        else:
            text += f", a clear {_in(math.dist(a, b))} x 36\" at the foot of {flight.tag}"
    return text, short


def _open_edges(ctx: CheckContext, stair: Any, landing: SpiralLanding) -> list[str]:
    """Each stretch of the landing's edge, off the kit's plate, that a 4" sphere passes."""
    top = stair.spiral.platform_z1_m
    closures = _closures_at(ctx, top)
    guards = [(g, g.height.meters >= _GUARD_M - _TOL_M) for g in guard_lines(ctx.plan)
              if abs(g.base_elevation.meters - top) < _GUARD_PLANE_M
              and getattr(g.source, "role", "guard") != "handrail"]
    # The plate's own sides are graded above; a flight closes the edge it climbs from.
    ways = [Polygon(stair.spiral.platform).buffer(_GROUND_TOL_M)]
    for flight in landing.onward:
        (a, b), (nx, ny) = flight.foot, flight.climbs
        dx, dy = nx * _GUARD_M, ny * _GUARD_M
        ways.append(Polygon([a, b, (b[0] + dx, b[1] + dy), (a[0] + dx, a[1] + dy)]).buffer(
            _GROUND_TOL_M))
    decks = [without_voids(f.deck_outline, f.open_voids) for f in ctx.model.floors
             if len(f.deck_outline) >= 3 and f.tag not in landing.tags
             and f.deck_z1_m >= top - _GUARD_TRIGGER_DROP.meters]
    ring = list(orient(landing.shape.simplify(_GROUND_TOL_M), 1.0).exterior.coords)
    out = []
    for a, b in zip(ring, ring[1:], strict=False):
        runs, _short, _used = _uncovered_runs(
            a, b, closures, guards, ways, gap_tol_m=_SPHERE_M, plane_tol_m=_GUARD_PLANE_M,
            wall_face_tol_m=inch(2).meters)
        edge, run = LineString([a, b]), math.dist(a, b)
        nx, ny = (b[1] - a[1]) / run, -(b[0] - a[0]) / run  # outward: the ring is counterclockwise

        def falls(s: float, edge=edge, nx=nx, ny=ny) -> bool:
            at = edge.interpolate(s)
            return not any(deck.covers(Point(at.x + nx * d, at.y + ny * d)) for d in _REACH_M
                           for deck in decks)

        for lo, hi in runs:
            steps = max(1, math.ceil((hi - lo) / _SAMPLE_M))
            if not any(falls(lo + (hi - lo) * (k + 0.5) / steps) for k in range(steps)):
                continue
            p, q = edge.interpolate(lo), edge.interpolate(hi)
            out.append(f"{_in(hi - lo)} from ({p.x / .0254:.1f}\", {p.y / .0254:.1f}\") to "
                       f"({q.x / .0254:.1f}\", {q.y / .0254:.1f}\")")
    return out


def _platform(ctx: CheckContext, stair: Any) -> Finding:
    walking, _ = walking_platform(ctx.model, stair)
    landing = spiral_landing(ctx.model, stair)
    flight = min(stair.spiral.published_width_m, stair.spiral.drawn_width_m)
    states, exits = _side_states(ctx, stair)
    if landing is not None:  # the way out is the next flight, not the seam round the plate
        exits = [(*flight.foot, flight.climbs) for flight in landing.onward]
    clear = clear_way(stair, walking, exits)
    text = (f"{stair.tag}'s platform keeps a way {_in(clear)} wide from the last tread to the "
            f"floor for a {_in(flight)} flight (R311.7.6; its 36\" depth is for a "
            "straight run); sides: "
            + ", ".join(f"{side} {state}" for side, state in sorted(states.items())))
    if landing is not None:
        size, short = _short_landing(stair, landing)
        text += f"; it is part of a landing with {', '.join(landing.tags)}, {size}"
        if not landing.onward:
            return _fail(SPIRAL_CHECK, f"{text}; no flight goes on from it to a floor",
                         (stair.tag, *landing.tags), "R311.7.6")
        if short:
            return _fail(SPIRAL_CHECK, f"{text}; {'; '.join(short)}",
                         (stair.tag, *landing.tags), "R311.7.6")
        if edges := _open_edges(ctx, stair, landing):
            return _fail(SPIRAL_CHECK, f"{text}; the landing is open over a fall with no 36\" "
                         f"guard: {'; '.join(edges)}", (stair.tag, *landing.tags), "R312.1.1")
    open_ = sorted(side for side, state in states.items() if state == "open")
    if open_:
        return _fail(SPIRAL_CHECK, f"{text}; open over a fall with no guard on the "
                     f"{', '.join(open_)}", (stair.tag,), "R312.1.1")
    if "floor" not in states.values():
        return _fail(SPIRAL_CHECK, f"{text}; no side steps off onto a floor at its level",
                     (stair.tag,), "R311.7.6")
    if clear < flight - _WAY_TOL_M:
        return _fail(SPIRAL_CHECK, f"{text}; narrower than the flight", (stair.tag,), "R311.7.6")
    return _pass(SPIRAL_CHECK, text, "R311.7.6")


def _handrail(ctx: CheckContext, stair: Any) -> list[Finding]:
    rail, code = stair.spiral.rail, "R311.7.8"
    if rail is None:
        return [_unknown(SPIRAL_CHECK, f"{stair.tag} states no kit rail (SpiralSpec.rail), so "
                         "its handrail is unmeasured", (stair.tag,), code)]
    helix = next(s for s in ctx.model.solids
                 if s.host_ref == stair.tag and s.category == RAIL and s.sweep is not None)
    near = None
    for x, y, z in helix.sweep.path:
        contact = nearest_wall_face(ctx.model, (x, y), z)
        if contact is not None and (near is None or contact.distance_m < near[0]):
            near = (contact.distance_m, contact.wall_tag)
    problems = []
    low, high = _RAIL_HEIGHT_M
    if not low - _TOL_M <= rail.height_m <= high + _TOL_M:
        problems.append("outside 34\"-38\"")
    low, high = _RAIL_DIAMETER_M
    if not low - _TOL_M <= rail.diameter_m <= high + _TOL_M:
        problems.append("a round rail grips at 1.25\"-2\"")
    text = (f"{stair.tag}'s kit handrail tops out {_in(rail.height_m)} over the nosings, "
            f"{_in(rail.diameter_m)} round, continuous from the first nosing to the platform")
    if near is not None:
        clear = near[0] - rail.diameter_m / 2
        text += f", {_in(clear)} off {near[1]} (min 1.5\")"
        if clear < _RAIL_CLEARANCE_M - _TOL_M:
            problems.append("too close to the wall (R311.7.8.3)")
    if problems:
        return [_fail(SPIRAL_CHECK, f"{text}; {'; '.join(problems)}", (stair.tag,), code)]
    if rail.ends is None:
        return [_unknown(SPIRAL_CHECK, f"{text}; how its ends finish is unread "
                         "(SpiralRailSpec.ends, R311.7.8.4)", (stair.tag,), code)]
    return [_pass(SPIRAL_CHECK, f"{text}; ends: {rail.ends.replace('_', ' ')}", code)]


def _guards(stair: Any) -> Finding:
    rail, code = stair.spiral.rail, "R312.1"
    if rail is None:
        return _unknown(SPIRAL_CHECK, f"{stair.tag} states no kit rail (SpiralSpec.rail), so "
                        "its open side is ungraded", (stair.tag,), code)
    problems = []
    if rail.height_m < _STAIR_GUARD_M - _TOL_M:
        problems.append(f"the open side's guard is {_in(rail.height_m)} < 34\" (R312.1.2)")
    if rail.platform_sides and rail.platform_height_m < _GUARD_M - _TOL_M:
        problems.append(f"the platform's guard is {_in(rail.platform_height_m)} < 36\" "
                        "(R312.1.2)")
    gap = rail.baluster_gap_m
    plate_gap = (rail.platform_baluster_gap_m if rail.platform_baluster_gap_m is not None
                 else gap)  # unset: the platform's pickets are spaced as the stair's
    if gap is not None and gap >= _STAIR_SPHERE_M - _TOL_M:
        problems.append(f"baluster gap {_in(gap)} passes the 4 3/8\" sphere (R312.1.3)")
    if rail.platform_sides and plate_gap is not None and plate_gap >= _SPHERE_M + _TOL_M:
        problems.append(f"baluster gap {_in(plate_gap)} passes the 4\" sphere on the platform "
                        "(R312.1.3)")
    text = (f"{stair.tag}'s kit guard is {_in(rail.height_m)} over the nosings"
            + (f" and {_in(rail.platform_height_m)} on the platform's "
               f"{', '.join(rail.platform_sides)}" if rail.platform_sides else ""))
    if problems:
        return _fail(SPIRAL_CHECK, f"{text}; {'; '.join(problems)}", (stair.tag,), code)
    if gap is None:
        return _unknown(SPIRAL_CHECK, f"{text}; its baluster gap is unread "
                        "(SpiralRailSpec.baluster_gap, R312.1.3)", (stair.tag,), code)
    return _pass(SPIRAL_CHECK, f"{text}; balusters {_in(gap)} clear"
                 + (f", {_in(plate_gap)} on the platform" if rail.platform_sides else ""), code)
