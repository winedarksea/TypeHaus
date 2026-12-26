"""Two stair rules with no home anywhere else, both about a surface no element models.

R312.1.1 at the open side of a *flight*, and R311.7.1 at a head that lands on a **wall
top**. Both exist because the walking surface in question belongs to no ``FloorSystem``,
no ``FloorOpening`` and no landing element, so every rule keyed to one of those looked
straight past it.

``code.R312_1_guard`` grades the four edges of a stair well against the deck that hosts it,
and ``code.R312_1_guard_height`` grades the ring of every floor deck. A flight's own side is
neither: it is a sloped walking surface that climbs out of one floor without belonging to
any deck ring. A straight flight can stand 30"-120" over the room it climbs out of, open on one
side for its whole length.

The flight-side rule reads actual walking footprints. A floor opening may be much wider
than its flight, and the void strip beside it still needs a guard at the nosing line.
The switchback's inner side faces the other
lane across the well partition, which ``code.R312_1_guard`` never sees, so this rule grades
it (``_stair_partition``). ST-M2S's arriving lane stood 7 1/2"-30" under a flush partition
top over a 60"-98" fall into the departing lane, at a clean report.

``code.R311_7_1_wall_top_landing`` is the other half of the same idea, one storey up: a
flight springing from the top of a concrete wall crosses a threshold that no element models
and that ``code.R311_7_6_landing_depth`` therefore cannot see.

Every input is resolved output: the nosing stations of
:mod:`typehaus.resolve.stairs.walkline`, the same derivation the R311.7 rules and the
railing resolver measure against.
"""

from __future__ import annotations

import math
from typing import Any

from typehaus.checks.code.residential._common import (
    _fail,
    _na,
    _pass,
    _unknown,
    arrival_nosing,
    spiral_na,
)
from typehaus.checks.code.residential._stair_partition import (
    closure_top,
    crossed,
    lane_surface,
    partition_solids,
)
from typehaus.checks.code.residential.fall_protection import _GUARD_TRIGGER_DROP
from typehaus.checks.code.residential.inner_decks import without_voids
from typehaus.checks.code.residential.stairless import no_stairs
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding
from typehaus.quantities import inch
from typehaus.resolve.slab_clip import floor_outline
from typehaus.resolve.solid_categories import in_slab_family

#: R312.1.2 exception 1: a guard on the open side of a stair is measured from the line
#: joining the nosings and may stand 34", where every other guard owes 36". Those two inches
#: are why this rule cannot borrow ``fall_protection``'s height constant.
_STAIR_GUARD_MIN_HEIGHT = inch(34)
#: A railing whose plan line runs within this of a nosing end stands on that side.
#: ``fall_protection``'s number for the same question asked at a floor edge.
_RAIL_PLANE_TOL_M = 0.20
#: How far a wall's own face may miss a nosing end and still be the wall it lands on.
_WALL_FACE_TOL_M = 0.05
#: A nosing end sits *on* the well line, so containment there is a coin toss. Step an inch
#: outboard and ask what is on the other side of it instead.
_OUTBOARD_STEP_M = inch(1).meters
#: ...and a foot past it. A switchback lane faces its other lane across the partition
#: reservation, so the shaft still covers that; a flight narrower than its well faces a void
#: strip running down to the floor below, whose deck-edge guard stands a storey up.
_SHAFT_REACH_M = inch(12).meters
#: R312.1.3's sphere: the band a deck-edge guard leaves between the nosing and the underside
#: of the deck framing it stands on may be no taller than this.
_SPHERE_M = inch(4).meters


def _landing_below(decks: list[tuple[Any, Any]], probe: Any, surface: float,
                   riser: float,
                   base: float | None) -> float | None:
    """What a fall from this nosing end would land on, or ``None`` if nothing is modeled.

    The highest floor datum under it, or the floor the flight springs from — which a placed
    stair always has, so the ``None`` here is the unplaced one, not a house with a bare
    site. Never PASS by absence: the caller turns it into an UNKNOWN naming the stair.

    A deck within one riser *above* the nosing counts too, and that is the arrival: a tread
    one riser under the floor beside it is a step across, not a drop. The riser is the
    stair's own number rather than a tolerance — it is the definition of the next level up.
    """
    under = [z for poly, floor in decks if poly.covers(probe)
             and (z := floor.deck_bottom_at(probe.x, probe.y)) <= surface + riser + 1e-9]
    # The foot's own level, unless the decks drawn here show the flight has left it behind: steps
    # off a landing stand over the floor below.
    if base is not None and (not under or max(under) >= base - _GUARD_TRIGGER_DROP.meters):
        under.append(base)
    return max(under) if under else None


@check(Tier.CODE, "code.R312_1_1_stair_open_side")
def stair_open_side_guard(ctx: CheckContext) -> list[Finding]:
    """R312.1.1 — the open side of a flight standing over 30" up carries a 34" guard.

    Every nosing's two ends are put to three questions, in the order a builder would ask
    them:

    * **Is another walking lane beside it?** Both outboard probes must reach the stair's
      actual walking footprint. An enlarged floor opening cannot exempt an empty strip
      beside the flight whose deck-edge guard stands a storey up. **If the step crosses the well
      partition**: then the fall is into the other lane, and the partition (with any wall
      stacked on it) closes the side only where it stands 34" over the nosing.
    * **How far is the fall?** :func:`_landing_below`. 30" or under and the rule does not
      reach, which is why a flight's low winders and a five-riser garage stair are silent
      here rather than exempted by a special case.
    * **Is the side closed?** A wall whose own band brackets the nosing — ``z0`` at or under
      it, ``z1`` above. Both halves matter: a partition standing on the deck *above* a
      flight passes over it without closing anything.

    What survives is an open side, and it wants a guard: a ``Railing`` in a guard role
    running that line, either raked with the flight (``serves_stair``) or level at the
    nosing's own elevation where a flight arrives beside a deck guard. A guard that runs the
    line under 34" fails on height instead — the same two-verdict shape as
    ``code.R312_1_guard``, so a short guard never reads as a missing one.
    """
    from shapely.geometry import LineString, Point, Polygon

    from typehaus.model.structure import Railing
    from typehaus.resolve.framing.footprint import member_footprint
    from typehaus.resolve.overlay import union_all
    from typehaus.resolve.stairs.walkline import flight_stations
    from typehaus.resolve.wall_faces import wall_body

    cid, code = "code.R312_1_1_stair_open_side", "R312.1.1"
    if not ctx.model.stairs:
        return [no_stairs(ctx, cid, code)]
    decks = [(without_voids(floor.deck_outline, floor.open_voids), floor)
             for floor in ctx.model.floors
             if floor.deck_outline and len(floor.deck_outline) >= 3]
    guards = [(LineString([p.xy_m for p in e.path]), e)
              for e in ctx.plan.all_elements()
              if isinstance(e, Railing) and len(e.path) >= 2
              and e.role in ("guard", "guard_and_handrail")]
    # The body, not axis +/- thickness/2: a face-aligned wall stands to one side of its axis.
    walls = [(wall_body(w, w.z0_m, w.z1_m), w) for w in ctx.model.walls]
    framed = [(Polygon(floor.deck_outline), floor.deck_top_range(),
               min(m.z0_m for m in floor.members))
              for floor in ctx.model.floors
              if floor.members and floor.deck_outline and len(floor.deck_outline) >= 3]
    out: list[Finding] = []
    for stair in ctx.model.stairs:
        if getattr(stair, "spiral", None) is not None:
            out.append(spiral_na(cid, stair, code))
            continue
        # A floor opening can be wider than the stair. An empty strip beside the flight
        # must not become exempt merely because both outboard probes fit inside that hole.
        shaft = union_all([Polygon(member_footprint(member)[0]) for member in stair.members
                           if member.category in {"tread", "winder", "landing"}])
        partition = partition_solids(stair)
        flights = flight_stations(stair)
        open_sides: list[tuple[float, tuple[float, float]]] = []  # (drop, plan point)
        short: set[str] = set()
        standing: set[str] = set()
        unmeasured = 0
        for key, stations in flights.items():
            # The synthetic arrival station a tread flight is extended by is the deck past
            # the top riser, not a tread — the same station ``_unserved_nosings`` drops for
            # the same reason. Measuring it would read the arrival floor as a 30" fall.
            used = (stations[:-1] if key.startswith("tread") and len(stations) >= 3
                    else stations)
            for a, b, z in used:
                for near, far in ((a, b), (b, a)):
                    probe = Point(near)
                    across = _outboard(near, far, _SHAFT_REACH_M)
                    bands = crossed(partition, near, across)
                    if not bands and shaft is not None and all(
                            shaft.covers(_outboard(near, far, step))
                            for step in (_OUTBOARD_STEP_M, _SHAFT_REACH_M)):
                        continue
                    landing = (lane_surface(flights, key, across, z, stair.riser_height_m)
                               if bands else None)
                    if landing is None:
                        # Just past the side: the nosing end itself lies on a deck's edge.
                        landing = _landing_below(decks, _outboard(near, far), z,
                                                 stair.riser_height_m,
                                                 stair.base_elevation_m)
                    if landing is None:
                        unmeasured += 1
                        continue
                    drop = z - landing
                    if drop <= _GUARD_TRIGGER_DROP.meters + 1e-9:
                        continue
                    closure = z
                    if bands:
                        # The partition and any wall stacked on it are one solid, and it
                        # closes the side only at a guard's height over the nosing.
                        bands += [(w.z0_m, w.z1_m) for body, w in walls
                                  if body.distance(probe) <= _WALL_FACE_TOL_M]
                        solid_top = closure_top(bands, z)
                        if solid_top is not None and (solid_top - z + 1e-9
                                                      >= _STAIR_GUARD_MIN_HEIGHT.meters):
                            continue
                        closure = max(z, solid_top or z)
                    elif any(body.distance(probe) <= _WALL_FACE_TOL_M
                             and wall.z0_m <= z + 0.05 < wall.z1_m
                             for body, wall in walls):
                        continue
                    near_guards = [(line, g) for line, g in guards
                                   if line.distance(probe) <= _RAIL_PLANE_TOL_M]
                    running = [(g, g.height.meters) for _line, g in near_guards
                               if g.serves_stair == stair.tag
                               or abs(g.base_elevation.meters - z) <= _RAIL_PLANE_TOL_M]
                    # A level guard on a deck edge above the flight stands over the nosing by
                    # its top, where the deck's framing — down to a raked skirt under it, if
                    # one runs this line — or the well partition it stands on closes the band
                    # beneath its base.
                    closed_to = max([closure, *(z + h for g, h in running if g.serves_stair)])
                    deck = [(g, g.base_elevation.meters + g.height.meters - z)
                            for line, g in near_guards
                            if not g.serves_stair
                            and g.base_elevation.meters - z > _RAIL_PLANE_TOL_M
                            and (_deck_closes_band(framed, line, g, closed_to)
                                 or (bands and g.base_elevation.meters - closure
                                     <= _SPHERE_M + 1e-9))]
                    if deck:
                        top = max(h for _g, h in deck)
                        running = deck + [(g, max(h, top)) for g, h in running]
                    if not running:
                        open_sides.append((drop, near))
                    # Short only where nothing at this nosing makes the height.
                    tall = [g.tag for g, h in running
                            if h + 1e-9 >= _STAIR_GUARD_MIN_HEIGHT.meters]
                    (standing if tall else short).update(
                        tall or [g.tag for g, _h in running])
        if open_sides:
            drop, point = max(open_sides)
            out.append(_fail(cid, f"{stair.tag}: {len(open_sides)} nosing end(s) stand on an "
                             f"open side with no guard — worst at ({point[0] / .3048:.1f}', "
                             f"{point[1] / .3048:.1f}') over a {drop / .0254:.0f}\" fall; "
                             "R312.1.1 guards the open sides of a stair more than 30\" up",
                             (stair.tag,), code))
        elif short:
            names = sorted(short)
            out.append(_fail(cid, f"{stair.tag}: guard(s) {', '.join(names)} run its open "
                             "side under the 34\" R312.1.2 minimum measured from the nosing "
                             "line", (stair.tag, *names), "R312.1.2"))
        elif unmeasured:
            out.append(_unknown(cid, f"{stair.tag}: {unmeasured} nosing end(s) have no "
                                "floor modeled beneath them and the flight states no base "
                                "elevation, so the 30\" trigger cannot be measured",
                                (stair.tag,), code))
        else:
            how = (f" — open side guarded by {', '.join(sorted(standing))}"
                   if standing else "")
            out.append(_pass(cid, f"{stair.tag}: every nosing end is inside its own well, "
                             f"walled, or under the 30\" trigger{how}", code))
    return out


def _deck_closes_band(framed, line, guard, closed_to: float) -> bool:
    """The deck ``guard`` stands on reaches down to within a sphere of ``closed_to``."""
    base = guard.base_elevation.meters
    return any(top[0] - _RAIL_PLANE_TOL_M <= base <= top[1] + _RAIL_PLANE_TOL_M
               and poly.distance(line) <= _RAIL_PLANE_TOL_M
               and bottom - closed_to <= _SPHERE_M + 1e-9
               for poly, top, bottom in framed)


def _outboard(near: tuple[float, float], far: tuple[float, float],
              distance: float = _OUTBOARD_STEP_M) -> Any:
    """``near`` stepped ``distance`` away from the flight — the point that asks what is beside it.

    Degenerate stations (a zero-width tread) step nowhere and stay on the nosing end, which
    reads as inside the shaft. That is the right way to be wrong: a stair with no width is
    a resolver problem, not a guard deficiency.
    """
    from shapely.geometry import Point

    run = ((near[0] - far[0]) ** 2 + (near[1] - far[1]) ** 2) ** 0.5
    if run < 1e-9:
        return Point(near)
    step = distance / run
    return Point(near[0] + (near[0] - far[0]) * step, near[1] + (near[1] - far[1]) * step)


# --- R311.7.1 at a stair head that lands on a WALL TOP ---------------------------------
#: R311.7.1's minimum stairway width, which the landing at the head of a flight owes too.
_WALL_TOP_LANDING_MIN_WIDTH = inch(36)
#: How far the arrival elevation may sit off the wall's own top and still be that top. A
#: threshold board's thickness: ``ST-SG-PORCH`` arrives 1" over ``W-SG-E1`` because 12" of
#: wall top is decked flush with the porch plank beside it.
_WALL_TOP_ARRIVAL_TOL_M = inch(3).meters
#: A guard is not an obstruction. R311.7.1 lets a handrail project into the required width
#: and ``code.R311_7_1_stair_width`` already grades that projection; what this rule asks is
#: what *else* stands on the wall top, which is a different question with a different answer.
_GUARD_SOLID_CATEGORIES = ("railing", "railing_infill", "railing_glass")
#: A solid must rise above the wall top to obstruct it — flashing let into the top does not.
_STANDS_PROUD_M = inch(1).meters


def _arrival_of(stair) -> tuple[tuple[float, float], tuple[float, float],
                                tuple[float, float], float] | None:
    """``(a, b, travel, z)`` for the top flight's arrival station, or ``None``.

    ``travel`` is the unit plan direction the flight is going when it arrives — the
    direction the landing extends in, which is the whole point of deriving it here rather
    than from ``run_direction``: a winder or a switchback arrives on a lane of its own.
    """
    from typehaus.resolve.stairs.walkline import flight_stations

    best = None
    for stations in flight_stations(stair).values():
        if len(stations) < 2:
            continue
        if best is None or stations[-1][2] > best[-1][2]:
            best = stations
    if best is None:
        return None
    a, b, travel, z = arrival_nosing(best)
    if travel is None:
        return None
    return a, b, travel, (stair.arrival_elevation_m
                          if stair.arrival_elevation_m is not None else z)


#: Cross-sections taken along the landing when measuring its clear width. A dozen over a
#: foot of threshold resolves a round column's waist without pretending to sub-millimetre
#: precision on a hand-poured wall top.
_LANDING_SECTIONS = 12


def _clear_across(region, a, b, travel) -> float:
    """The narrowest clear width the landing offers **across** the direction of travel.

    Not ``_min_clear_width``: that erosion returns the narrowest corridor in *any*
    direction, which on a 12"-deep threshold is the 12" depth — R311.7.6's dimension, not
    R311.7.1's. Width is measured square to travel, section by section, and the answer at
    each section is the WIDEST contiguous run across it: a column standing mid-landing
    leaves two passages and you walk through one of them, not through their sum.
    """
    from shapely.geometry import LineString

    if region.is_empty:
        return 0.0
    minx, miny, maxx, maxy = region.bounds
    reach = math.hypot(maxx - minx, maxy - miny) + 1.0
    across = (b[0] - a[0], b[1] - a[1])
    run = math.hypot(*across)
    if run < 1e-9:
        return 0.0
    across = (across[0] / run, across[1] / run)
    parts = [piece for piece in getattr(region, "geoms", [region])
             if getattr(piece, "geom_type", "") == "Polygon" and not piece.is_empty]
    if not parts:
        return 0.0
    corners = [point for piece in parts for point in piece.exterior.coords]
    depth = max(travel[0] * (x - a[0]) + travel[1] * (y - a[1]) for x, y in corners)
    widest_per_section = []
    for index in range(1, _LANDING_SECTIONS + 1):
        station = depth * index / (_LANDING_SECTIONS + 1)
        centre = ((a[0] + b[0]) / 2.0 + travel[0] * station,
                  (a[1] + b[1]) / 2.0 + travel[1] * station)
        cut = LineString([(centre[0] - across[0] * reach, centre[1] - across[1] * reach),
                          (centre[0] + across[0] * reach, centre[1] + across[1] * reach)])
        sliced = region.intersection(cut)
        if sliced.is_empty:
            return 0.0
        widest_per_section.append(max((part.length
                                       for part in getattr(sliced, "geoms", [sliced])),
                                      default=0.0))
    return min(widest_per_section, default=0.0)

@check(Tier.CODE, "code.R311_7_1_wall_top_landing")
def wall_top_landing_width(ctx: CheckContext) -> list[Finding]:
    """R311.7.1 — a flight whose head lands on a WALL TOP gets 36" of clear landing there.

    The shape of the rule with nothing on either end of it. ``code.R311_7_1_stair_width``
    measures the flight; ``code.R311_7_6_landing_depth`` measures a landing that is an
    element. A stair that springs from the top of a concrete wall has neither: the wall top
    it crosses is a walking surface that no ``FloorSystem`` and no ``Slab`` models, and the
    board decking it may be trim with nothing to frame under it — ``ST-SG-PORCH``'s is 3 sf
    of composite plank, deliberately not an element, priced with the porch it matches.

    So the rule is driven off the **wall top**, never off a landing element. The head of the
    top flight is put inside a ``ResolvedWall`` footprint whose ``z1_m`` is the arrival
    elevation, with no floor deck or slab covering it; the landing is then that wall's own
    footprint, banded to the stair's width and swept the way the flight is travelling. Every
    solid standing proud of the wall top is cut out of it and what remains is measured with
    the same erosion R311.6 uses on a hallway.

    Drawn in the sunken garden's north strip, ``ST-SG-PORCH``'s threshold ran straight
    through ``PT-SG-BR3`` — a 12" ROUND column on a 12" wall, edge to edge, leaving 10" of
    passage one side and 14" the other — at zero findings, because the column's east face is
    exactly tangent to the stair's head and there was no threshold *element* to overlap.
    Guards are excused from the subtraction on purpose: R311.7.1 admits a handrail's
    projection and ``code.R311_7_1_stair_width`` is where that is graded.
    """
    from shapely.geometry import Point, Polygon

    from typehaus.resolve.overlay import union_all

    cid, code = "code.R311_7_1_wall_top_landing", "R311.7.1"
    if not ctx.model.stairs:
        return [no_stairs(ctx, cid, code)]
    modelled = [(Polygon(floor.deck_outline), floor.deck_top_at)
                for floor in ctx.model.floors
                if floor.deck_outline and len(floor.deck_outline) >= 3]
    modelled += [(Polygon(floor_outline(ctx.model, solid)), solid.top_at)
                 for solid in ctx.model.solids
                 if in_slab_family(solid.category) and len(solid.outline) >= 3]
    out: list[Finding] = []
    for stair in ctx.model.stairs:
        if getattr(stair, "spiral", None) is not None:
            out.append(spiral_na(cid, stair, code))
            continue
        arrival = _arrival_of(stair)
        if arrival is None:
            continue
        a, b, travel, z = arrival
        # A step forward of the arrival riser line, so a head sitting exactly on the wall's
        # own face is asked about the wall it is entering rather than about the boundary.
        step = ((a[0] + b[0]) / 2.0 + travel[0] * _STANDS_PROUD_M,
                (a[1] + b[1]) / 2.0 + travel[1] * _STANDS_PROUD_M)
        probe = Point(step)
        if any(poly.covers(probe) and abs(top_at(*step) - z) <= _WALL_TOP_ARRIVAL_TOL_M
               for poly, top_at in modelled):
            continue  # it arrives on a modeled walking surface; other rules measure that
        tops = ((w, union_all([Polygon(layer.polygon) for layer in w.layers]))
                for w in ctx.model.walls
                if abs(w.z1_m - z) <= _WALL_TOP_ARRIVAL_TOL_M and w.layers)
        found = next(((w, poly) for w, poly in tops if poly.covers(probe)), None)
        if found is None:
            continue
        wall, top = found
        reach = max(top.bounds[2] - top.bounds[0], top.bounds[3] - top.bounds[1]) + 1.0
        band = Polygon([a, b, (b[0] + travel[0] * reach, b[1] + travel[1] * reach),
                        (a[0] + travel[0] * reach, a[1] + travel[1] * reach)])
        landing = top.intersection(band)
        if landing.is_empty or landing.area <= 1e-9:
            continue
        blockers = [solid for solid in ctx.model.solids
                    if solid.category not in _GUARD_SOLID_CATEGORIES
                    and len(solid.outline) >= 3
                    and abs(solid.z0_m - wall.z1_m) <= _WALL_TOP_ARRIVAL_TOL_M
                    and solid.z1_m > wall.z1_m + _STANDS_PROUD_M
                    and Polygon(solid.outline).intersects(landing)]
        clear_of = landing
        for solid in blockers:
            clear_of = clear_of.difference(Polygon(solid.outline))
        clear = _clear_across(clear_of, a, b, travel)
        names = ", ".join(sorted(solid.tag for solid in blockers)) or "nothing"
        where = (f"{stair.tag}'s head lands on {wall.tag}'s top at "
                 f"{z / .3048:.2f}' with no floor or slab modeled there")
        if clear + 1e-9 < _WALL_TOP_LANDING_MIN_WIDTH.meters:
            out.append(_fail(cid, f"{where}; {names} leaves {clear / .0254:.1f}\" of "
                             "clear width across it, under R311.7.1's 36\"",
                             (stair.tag, wall.tag,
                              *(blocker.tag for blocker in blockers)), code))
        else:
            out.append(_pass(cid, f"{where}, and {names} standing on it leaves "
                             f"{clear / .0254:.1f}\" clear (>= 36\")", code))
    if not out:
        return [_na(cid, "N/A — no stair in the plan lands its head on a wall top; every "
                    "flight arrives on a floor deck or a slab, which "
                    "code.R311_7_6_landing_depth measures", (), code)]
    return out
