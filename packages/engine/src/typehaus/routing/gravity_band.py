"""A falling run's obstacles as forbidden START intervals, not as one plane it is tested in.

A drain searches in plan at its tie's elevation while its real invert stands
``slope x remaining`` above it, so a duct over the bay at the drain's true height was never
seen and a prism at the tie's height blocked a run that would pass over it. Here each hard
prism that spans only part of the run's possible band ``[tie, ceiling]`` leaves the plan
obstacle set and becomes, per lattice edge, the interval of start elevations that would put
the centreline inside it. ``gravity_search`` subtracts that interval from a label's band of
legal starts; a forbidden interval in the middle splits one label into an "under" and an
"over" label, and the Pareto frontier keeps both.

Prisms are already inflated by radius + clearance, so the test is on the centreline. A
prism covering the whole band stays a plan obstacle: no start passes it.
``houses/catlin/notes/mep_drain_routing_basis.md`` §8a is the hand-worked oracle.
"""

from __future__ import annotations

from bisect import bisect_left, bisect_right
from collections.abc import Callable
from typing import TYPE_CHECKING, Any

from typehaus.routing.floor_bars import bar_prisms
from typehaus.routing.grid import GRID_M

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.resolve.model import ResolvedModel
    from typehaus.routing.graph import Graph
    from typehaus.routing.space import RoutingSpace

#: ``(t0, t1, z0, z1, tag)``: over fractions ``[t0, t1]`` of an edge, centreline may not
#: be inside ``[z0, z1]``. A riser reports ``(0, 1, ...)`` for every prism at its point.
Obstacle = tuple[float, float, float, float, str]
Obstacles = Callable[[int, int], "list[Obstacle]"]
#: ``(fraction along the edge, low, high)``: the band a member gives the run's centreline.
Window = tuple[float, float, float]
#: ``(from, to) -> the windows on that edge``. Lazily consulted, once per edge relaxed.
Constraints = Callable[[int, int], "list[Window]"]

#: A run riding exactly on an inflated prism's boundary is at its clearance, not inside it.
_ERODE_M = GRID_M


def prepare_falling(space: RoutingSpace, band: tuple[float, float],
                    model: ResolvedModel | None = None) -> None:
    """Add the walls' stud and plate zones, the rails and (with ``model``) the outside."""
    if space.members is not None:
        space.hard.extend(space.members.wall_prisms())
    space.hard.extend(rail_prisms(space))
    space.hard.extend(bar_prisms(space))
    if model is not None:
        space.hard.extend(outside_prisms(model, space))
        space.hard.extend(exterior_prisms(model, space))
    split_banded(space, band)


def exterior_prisms(model: ResolvedModel, space: RoutingSpace) -> list:
    """An exterior insulated wall's stud cavity, at its own height, is no lane for a drain.

    Its soft price is read at the lattice's plane, which a falling run never shares: the
    main tree ran FX-M-BATH2-SH 92" along x = 4" at -7.6..-9.6", inside W-M-W3's cavity
    (-13.44" up, it drops to the foundation) against a -16" plane (§13).
    """
    from shapely.geometry import Polygon

    from typehaus.routing.obstacles import HardPrism, exterior_cavities

    grow = space.radius_m + space.clearance_m
    return [HardPrism(tag=tag, kind="exterior", footprint=Polygon(ring).buffer(grow),
                      z0_m=z0 - grow, z1_m=z1 + grow)
            for tag, ring, z0, z1 in exterior_cavities(model)]


def outside_prisms(model: ResolvedModel, space: RoutingSpace) -> list:
    """Within a floor's depth, past every deck there at that height is outside the house.

    A falling run searches a plan, and past the rim nothing stops it: the main tree laid a
    laundry drain at x = -1.44", outside W-B-W1 (§13). Each storey's decks are taken as
    their convex hull, so the bearing-line gaps between deck fields stay inside; a hull can
    only admit more, never refuse a lane a deck holds.
    """
    from shapely.geometry import MultiPoint, box

    from typehaus.resolve.overlay import difference, union_all
    from typehaus.routing.obstacles import HardPrism

    grow = space.radius_m + space.clearance_m
    minx, miny, maxx, maxy = space.bbox
    world = box(minx - 1.0, miny - 1.0, maxx + 1.0, maxy + 1.0)
    storeys: dict[str, tuple[list, float, float]] = {}
    for floor in model.floors:
        placed = [m.z0_m for m in floor.members if m.z0_m is not None]
        if len(floor.deck_outline) < 3 or not placed:
            continue
        points, z0, z1 = storeys.get(floor.storey, ([], float("inf"), float("-inf")))
        storeys[floor.storey] = (points + list(floor.deck_outline), min(z0, *placed),
                                 max(z1, floor.deck_z1_m))
    out = []
    for storey, (_points, z0, z1) in sorted(storeys.items()):
        inside = union_all(MultiPoint(p).convex_hull for p, a0, a1 in storeys.values()
                           if a0 <= z1 and a1 >= z0)
        outside = difference(world, inside).buffer(grow)
        if not outside.is_empty:
            out.append(HardPrism(tag=f"outside {storey}", kind="outside", footprint=outside,
                                 z0_m=z0 - grow, z1_m=z1 + grow))
    return out


def rail_prisms(space: RoutingSpace) -> list:
    """Floor rails at their real height: a falling run may cross a member, never ride it.

    ``RoutingSpace._rail_blocked`` reads the nominal plane, which a drain never shares
    with the rim it would ride; banded, each rail forbids the starts that put it inside.
    """
    from shapely.geometry import box

    from typehaus.routing.obstacles import HardPrism

    grow = space.radius_m + space.clearance_m
    out = []
    for axis, station, lo, hi, half, z0, z1, tag in space.rails:
        w = half + grow
        footprint = (box(lo, station - w, hi, station + w) if axis == "x"
                     else box(station - w, lo, station + w, hi))
        # Its own tag: a pardon names one member, never the whole floor's.
        out.append(HardPrism(tag=f"{tag} {axis}={station / 0.0254:.3f}in", kind="rail",
                             footprint=footprint, z0_m=z0 - grow, z1_m=z1 + grow,
                             applies=frozenset({axis})))
    return out


def split_banded(space: RoutingSpace, band: tuple[float, float]) -> None:
    """Move every hard prism spanning only part of ``band`` into ``space.banded``.

    Prisms wholly outside the band cannot touch the centreline and are dropped from the
    plan set; prisms covering it stay plan-hard. Indexes are reset.
    """
    low, high = band
    keep, banded = [], []
    for prism in space.hard:
        if prism.applies is None and prism.z0_m <= low and prism.z1_m >= high:
            keep.append(prism)
        elif prism.z1_m >= low and prism.z0_m <= high:
            banded.append(prism)
    space.hard = keep
    space.banded = banded
    space.plan_band = band
    space._hard_index = None
    space._exact = None
    space._blocked_memo.clear()


def band_obstacles(space: RoutingSpace, graph: Graph,
                   pardon: dict[int, frozenset[str]] | None = None,
                   start: int | None = None, laid: Any = ()) -> Obstacles:
    """Per-edge banded obstacles, cached per undirected edge and reversed on the way back.

    ``pardon`` names, per terminal node, the prisms the terminal stands in at its own
    height — the step off it may pass through those, as ``graph.build_graph`` pardons a
    plan-hard terminal. Across such a prism (never along it), a step heading for a tie, or
    away from ``start``, is excused all the way through (§13).

    An open-web crossing's own heights (``gravity_webs``) ride along, never pardoned: a
    terminal may stand in a prism, but no pipe passes a web. ``laid`` (``holes.laid_lines``):
    its pockets and its I-joist holes, read per search (§13, §14).
    """
    from shapely import STRtree
    from shapely.geometry import LineString, Point

    from typehaus.routing.gravity_webs import spacing_obstacles, web_obstacles

    webs = web_obstacles(space, graph, laid)
    spacing = spacing_obstacles(space, graph, laid)
    prisms = list(space.banded)
    tree = STRtree([p.footprint for p in prisms]) if prisms else None
    bounds = [p.footprint.bounds for p in prisms]
    world = (*(min((b[k] for b in bounds), default=0.0) - 1.0 for k in (0, 1)),
             *(max((b[k] for b in bounds), default=0.0) + 1.0 for k in (2, 3)))
    solid = len(prisms)
    # What a pardon never covers (``HardPrism.core``), kept behind the prisms the tree reads.
    cores = {i: solid + n for n, i in enumerate(
        i for i, p in enumerate(prisms) if p.core is not None)}
    prisms += [prisms[i].core for i in cores]
    eroded: dict[int, object] = {}
    excused = pardon or {}
    cache: dict[tuple[int, int], tuple[list[Obstacle], list, bool]] = {}
    # §13: the step INTO a tie crosses its own run, a wye's last inches. Pardoned nodes by
    # lattice line, so a crossing edge can find the tie it is heading for.
    ties_on: dict[tuple[bool, int], list[tuple[float, frozenset[str]]]] = {}
    for n, tags in excused.items():
        if n == start:
            continue  # the start is left, never approached
        node = graph.nodes[n]
        ties_on.setdefault((True, round(node.y / _ERODE_M)), []).append((node.x, tags))
        ties_on.setdefault((False, round(node.x / _ERODE_M)), []).append((node.y, tags))
    origin = graph.nodes[start] if start is not None else None
    leaving = excused.get(start, frozenset()) if start is not None else frozenset()
    # Every edge on one lattice line meets the same prisms in the same spans: clip it once.
    lines: dict[tuple[bool, int], list[tuple]] = {}

    def shape(index: int):
        if index not in eroded:
            eroded[index] = prisms[index].footprint.buffer(-_ERODE_M)
        return eroded[index]

    def line_spans(along_x: bool, across: float) -> list[tuple]:
        """``(from, to, z0, z1, tag, is a run, widest an approach, is a core)`` on one line."""
        key = (along_x, round(across / _ERODE_M))
        if key not in lines:
            out = lines[key] = []
            x0, y0, x1, y1 = world
            whole = LineString([(x0, across), (x1, across)] if along_x
                               else [(across, y0), (across, y1)])
            for index in sorted(int(i) for i in tree.query(whole)):
                prism = prisms[index]
                if prism.applies is not None and ("x" if along_x else "y") not in prism.applies:
                    continue
                x0, y0, x1, y1 = prism.footprint.bounds
                # A cored prism is never an approach.
                width = -1.0 if index in cores else min(x1 - x0, y1 - y0) + _ERODE_M
                for i in (index, *([cores[index]] if index in cores else ())):
                    out.extend((s0, s1, prisms[i].z0_m, prisms[i].z1_m, prism.tag,
                                prism.kind == "run", width, i >= solid) for s0, s1 in
                               _spans(whole.intersection(shape(i)), along_x))
        return lines[key]

    def obstacles(a: int, b: int) -> list[Obstacle]:
        key = (a, b) if a < b else (b, a)
        cached = cache.get(key)
        if cached is None:
            found: list[Obstacle] = []
            approach: list[tuple[int, tuple[float, ...], tuple[float, ...]]] = []
            along_x = False
            if tree is not None:
                first, second = graph.nodes[key[0]], graph.nodes[key[1]]
                riser = abs(first.x - second.x) + abs(first.y - second.y) < _ERODE_M
                ex0, ex1 = excused.get(key[0], frozenset()), excused.get(key[1], frozenset())
                # A pardon excuses the step OFF a terminal; a level edge between two pardoned
                # nodes rides inside the very thing they stand in, so it excuses nothing.
                skip = (ex0 | ex1) if riser else (ex0 ^ ex1)
                along_x = abs(first.x - second.x) > abs(first.y - second.y)
                if riser:
                    probe = Point(first.plan)
                    for index in map(int, tree.query(probe)):
                        prism = prisms[index]
                        if prism.applies is not None and "z" not in prism.applies:
                            continue
                        if prism.tag in skip:
                            if index not in cores:
                                continue
                            index = cores[index]
                            prism = prisms[index]
                        if shape(index).intersects(probe):
                            found.append((0.0, 1.0, prism.z0_m, prism.z1_m, prism.tag))
                else:
                    begin, end, across = ((first.x, second.x, first.y) if along_x
                                          else (first.y, second.y, first.x))
                    low, high, run = min(begin, end), max(begin, end), end - begin
                    for s0, s1, z0, z1, tag, is_run, width, core in line_spans(along_x, across):
                        lo, hi = max(low, s0), min(high, s1)
                        if hi <= lo or (tag in skip) != core:
                            continue
                        t0, t1 = sorted(((lo - begin) / run, (hi - begin) / run))
                        found.append((t0, t1, z0, z1, tag))
                        if s1 - s0 > width:
                            continue  # riding along a prism is never an approach
                        at = tuple(c for c, tags in ties_on.get(
                            (along_x, round(across / _ERODE_M)), ())
                            if tag in tags and s0 <= c <= s1) if is_run else ()
                        away: tuple[float, ...] = ()
                        if tag in leaving and origin is not None:
                            c, off = ((origin.x, origin.y) if along_x
                                      else (origin.y, origin.x))
                            if abs(off - across) < _ERODE_M and s0 <= c <= s1:
                                away = (c,)
                        if at or away:
                            approach.append((len(found) - 1, at, away))
            cached = cache[key] = (found, approach, along_x)
        found, approach, along_x = cached
        if approach:  # into a tie, or out of the start; never the other way
            ca, cb = ((graph.nodes[a].x, graph.nodes[b].x) if along_x
                      else (graph.nodes[a].y, graph.nodes[b].y))
            drop = {i for i, at, away in approach
                    if any(abs(cb - c) < abs(ca - c) for c in at)
                    or any(abs(cb - c) > abs(ca - c) for c in away)}
            found = [e for i, e in enumerate(found) if i not in drop]
        if a < b:
            return found
        return [(1.0 - t1, 1.0 - t0, z0, z1, tag) for t0, t1, z0, z1, tag in found]

    def with_webs(a: int, b: int) -> list[Obstacle]:
        found = obstacles(a, b)
        for more in (webs(a, b), spacing(a, b)):
            if more:
                found = found + more
        return found

    return with_webs


def terminal_pardons(space: RoutingSpace, graph: Graph, at: dict[int, float],
                     start: int | None = None, tie_runs: frozenset[str] | None = None
                     ) -> dict[int, frozenset[str]]:
    """Per terminal node, the banded prisms it stands in at the given height.

    The ``start`` (a fixture in its wall) is pardoned whatever it stands in; a TIE only
    the run it lies on (``tie_runs``, when the caller knows it). A tie inside a rim, a wall
    or a neighbour's pipe is a line laid close to it, not a licence for every edge off it
    to pass through (§13).
    """
    from shapely.geometry import Point

    out: dict[int, frozenset[str]] = {}
    for index, z in at.items():
        node = graph.nodes[index]
        probe = Point(node.plan)
        tags = frozenset(p.tag for p in space.banded
                         if (start is None or index == start
                             or (p.kind == "run" and (tie_runs is None or p.tag in tie_runs)))
                         and p.z0_m <= z <= p.z1_m and p.footprint.covers(probe))
        if tags:
            out[index] = tags
    return out


def _spans(inside, along_x: bool) -> list[tuple[float, float]]:
    """The ``(lo, hi)`` ordinate ranges along the line of each piece of ``inside``."""
    k = 0 if along_x else 1
    out = []
    for piece in getattr(inside, "geoms", [inside]):
        if piece.is_empty or piece.length <= 0:
            continue
        ends = sorted((piece.coords[0][k], piece.coords[-1][k]))
        out.append((ends[0], ends[1]))
    return out


def subtract(band: tuple[float, float], forbidden: tuple[float, float],
             tol: float) -> list[tuple[float, float]]:
    """``band`` less ``forbidden``: zero, one or two intervals ("under", "over")."""
    low, high = band
    f0, f1 = forbidden
    if f1 < low - tol or f0 > high + tol:
        return [band]
    out = []
    if f0 > low + tol:
        out.append((low, f0))
    if f1 < high - tol:
        out.append((f1, high))
    return out


def member_constraints(model, graph: Graph,
                       band: tuple[float, float] | None = None) -> Constraints:
    """The crossing windows every lattice edge meets, as a lazily-cached lookup.

    One entry per member the edge crosses: where along the edge, and the band that member's
    section gives the run's centreline. The band is ``resolve/mep_crossings.member_window``
    — the same three readings ``mep.run_member_crossing`` grades against — so a route this
    search accepts is a route that check will pass, which is the whole point of putting the
    constraint in the search rather than after it.

    ``band`` is the elevations this run can possibly occupy — its tie at the bottom, its
    ceiling at the top — and **it is not an optimisation.** A floor whose window lies wholly
    outside that band cannot constrain this run, and including it is not conservative, it is
    wrong: ``leg_crossings`` is probed at each floor's OWN window middle (the run's real z
    being exactly what is not yet known), so every floor in the model answers "yes, a run in
    me would meet this member" and a second-floor branch comes back refused by 112 inches
    against a basement joist. Omitting the band is only safe when the model has one floor.

    **Cached per undirected edge and reversed on the way back.** The same edge is relaxed
    from both ends and the geometry does not change between them, but the *fraction* does:
    a crossing a quarter of the way along A→B is three quarters of the way along B→A, and
    the developed length at it differs by half the edge. Getting that backwards would test
    the invert at the wrong station.
    """
    from typehaus.resolve.mep_crossings import is_member_line, member_window

    floors = []
    for floor in model.floors:
        window = member_window(floor)
        if window is None or (band is not None and not (
                window.z0_m <= band[1] and window.z1_m >= band[0])):
            continue
        # ``leg_crossings``, its member lines sorted once: a member running with the floor,
        # met inside its own extent, probed at the window's middle. That also asks whether
        # the run is INSIDE the floor rather than over or under it, and its real z is
        # exactly what is not yet known: "would a run in this floor meet this member".
        middle, across = (window.z0_m + window.z1_m) / 2.0, 1 if floor.direction == "x" else 0
        lines = sorted(
            (m.p0[across], min(m.p0[1 - across], m.p1[1 - across]) - 1e-6,
             max(m.p0[1 - across], m.p1[1 - across]) + 1e-6)
            for m in floor.members
            if m.z0_m is not None and abs(m.p1[across] - m.p0[across]) <= 1e-6
            and is_member_line(m)
            and m.z0_m <= middle <= (getattr(m, "z1_m", None) or floor.deck_z0_m))
        floors.append((across, [line[0] for line in lines], lines, window))
    cache: dict[tuple[int, int], list[Window]] = {}

    def constraints(a: int, b: int) -> list[Window]:
        key = (a, b) if a < b else (b, a)
        found = cache.get(key)
        if found is None:
            p, q = graph.nodes[key[0]].plan, graph.nodes[key[1]].plan
            found = []
            for across, stations, lines, window in floors:
                begin, end = p[across], q[across]
                if abs(end - begin) < 1e-9:
                    continue
                for i in range(bisect_right(stations, min(begin, end)),
                               bisect_left(stations, max(begin, end))):
                    t = (stations[i] - begin) / (end - begin)
                    along = p[1 - across] + t * (q[1 - across] - p[1 - across])
                    if lines[i][1] <= along <= lines[i][2]:
                        found.append((t, window.z0_m, window.z1_m))
            cache[key] = found
        if a < b:
            return found
        return [(1.0 - t, low, high) for t, low, high in found]

    return constraints
