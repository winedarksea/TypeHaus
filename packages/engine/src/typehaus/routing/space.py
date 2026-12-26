"""One run's routing world: obstacles inflated by its radius, corridors, and costs.

The terminal bounds plus margin and storey band limit the lattice. Exceeding candidate
line or node caps raises explicitly; silently coarsening would change the question.
Workflow and module map: docs/routing.md."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

from typehaus.routing.corridor_lanes import lane_corridors
from typehaus.routing.corridors import (
    Corridor,
    chase_corridors,
    floor_corridors,
    soffit_corridors,
    wall_corridors,
)
from typehaus.routing.cost import RouteCost
from typehaus.routing.grid import GRID_M
from typehaus.routing.members import Penetrations
from typehaus.routing.rails import floor_rails

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.resolve.model import ResolvedModel

from typehaus.routing.obstacles import (
    CLEARANCE_M,
    HardPrism,
    SoftPrism,
    hard_prisms,
    soft_prisms,
)

#: Default margin round the terminals' bounding box, in feet. Eight is about the width of
#: a room: enough for a route to step out of the direct line and back, and small enough
#: that a two-fixture branch does not build a lattice for the whole house.
DEFAULT_MARGIN_FT = 8.0

#: The grid the memos round onto: a sixteenth of an inch, which is what every coordinate in
#: this repo is authored on. Finer would memoise float noise; coarser would answer a
#: different question from the one asked.
_GRID_M = GRID_M


class RoutingSpaceTooLarge(RuntimeError):
    """The lattice would exceed the ``max_candidate_lines`` cap.

    Raised rather than handled, on purpose. The caller's options are to narrow the margin,
    split the problem, or raise the cap having looked at why — and all three are decisions
    a person makes, not a default a library picks.
    """


@dataclass
class RoutingSpace:
    """Everything one search needs, and nothing about the search itself."""

    radius_m: float
    clearance_m: float
    cost: RouteCost
    hard: list[HardPrism]
    soft: list[SoftPrism]
    corridors: list[Corridor]
    bbox: tuple[float, float, float, float]
    storeys: tuple[str, ...]
    #: ``--level``'s band: the z range of one storey, or None for the whole model.
    #: ``candidate_levels`` drops every level outside it, which is what makes the option
    #: *do* something — it used to validate the storey name and then change nothing, so a
    #: route asked to stay on one floor happily rode a bay on another.
    z_band: tuple[float, float] | None = None
    #: ``run`` tags that block a terminal bay (``terminal_block``); the CLI's ducts.
    blocking_runs: frozenset[str] = frozenset()
    #: Whether an end standing in another run is pardoned at its own level only, not up its
    #: column (``terminal_block.strict_block``).
    runs_solid: bool = False
    #: Plan indices over ``hard`` and ``soft``, built lazily on first query. A lattice asks
    #: "what is here" once per node and twice per edge, so a linear scan over a hundred
    #: prisms is the whole cost of building a graph. Measured on the catlin suite-bath
    #: problem, indexing is worth roughly an order of magnitude on the graph build.
    _hard_index: Any = field(default=None, repr=False, compare=False)
    _soft_index: Any = field(default=None, repr=False, compare=False)
    #: Corridors bucketed by ``(axis, station rounded to 1/16")``. ``corridor_at`` is called
    #: once per lattice EDGE, so a linear scan over a hundred-odd corridors is tens of
    #: millions of comparisons on a real problem and was the single largest cost in
    #: building a graph — larger than the shapely work it sits beside.
    _corridor_index: dict[tuple[str, int], list[Corridor]] | None = field(
        default=None, repr=False, compare=False)
    #: **Off by default, and measured.** A memo over ``blocked``/``soft_at`` keyed on the
    #: 1/16" grid costs about 45% of a single graph build and saves nothing in it: one build
    #: asks each node once, so every lookup is a miss plus a key. It pays only when one
    #: space is searched more than once — a campaign over a storey, where the prism edges
    #: are identical target to target and only the terminals' own lines differ. So the
    #: caller that knows it is reusing turns it on, and a one-shot route does not pay for a
    #: cache it will never read.
    reuse: bool = False
    #: The memo itself. Rounding onto the grid is safe because nothing in this package
    #: authors a coordinate finer than it; a point that rounds onto another is that point.
    _blocked_memo: dict[tuple[int, int, int], str | None] = field(
        default_factory=dict, repr=False, compare=False)
    _soft_memo: dict[tuple[int, int, int], list[SoftPrism]] = field(
        default_factory=dict, repr=False, compare=False)
    #: Floor members a run may CROSS but not ride: ``(axis, station, lo, hi, half breadth,
    #: z0, z1, tag)`` per level joist, rim, trimmer or header in the window — see
    #: :func:`floor_rails`. Not hard prisms, so they add no lattice lines.
    rails: list[tuple] = field(default_factory=list)
    _rail_index: Any = field(default=None, repr=False, compare=False)
    #: Per hard prism: its footprint eroded by a sixteenth, prepared, when the midpoint
    #: test cannot be trusted for it — see :meth:`edge_blocked`. None for a boxy prism.
    _exact: list[Any] | None = field(default=None, repr=False, compare=False)
    #: Hard prisms a FALLING run may pass over or under: ``gravity_band.split_banded`` moves
    #: them here and the gravity search grades each as a forbidden start interval.
    banded: list[HardPrism] = field(default_factory=list)
    #: Half what a WALL cavity must hold (a DWV hub); None means ``radius_m``.
    cavity_radius_m: float | None = None
    #: The framing members an edge cuts (``routing/members.Penetrations``); None prices no
    #: cuts, which is what a hand-built oracle world wants.
    members: Any = None
    #: A falling run's possible centreline band, set by ``gravity_band.split_banded``: its
    #: one search plane is nominal, so member tests read the band rather than the plane.
    plan_band: tuple[float, float] | None = None
    #: A bendable tube's minimum bend radius (``trades.pipe.bend_radius_m``); 0 is fitted at
    #: every turn. A turn whose arc clears pays ``pex_bend_in`` (``search.bend_price``).
    bend_radius_m: float = 0.0
    #: A flat rectangular duct's half-height, where it is not ``radius_m`` (see ``z_r``).
    z_radius_m: float | None = None

    @property
    def z_r(self) -> float:
        """The mover's reach in elevation: corridor z windows and levels read this, not the
        plan radius."""
        return self.radius_m if self.z_radius_m is None else self.z_radius_m

    def laid(self, prisms: Any) -> list[HardPrism]:
        """Runs laid in this pass (``campaign.proposal_prisms``, grown by their clearance) as
        this run's CENTRELINE meets them: its own reach more, less a sixteenth, because a
        rack lane lies on that edge and an edge is blocked."""
        return [p.grown(self.radius_m - GRID_M, self.z_r - GRID_M) for p in prisms]

    def admits(self, corridor: Corridor) -> bool:
        """Whether this run fits ``corridor`` — at its hub, when the corridor is a cavity."""
        if corridor.kind == "wall" and self.cavity_radius_m is not None:
            return corridor.admits(self.cavity_radius_m)
        return corridor.admits(self.radius_m)

    def _index(self, which: str) -> Any:
        from shapely import STRtree

        cached = self._hard_index if which == "hard" else self._soft_index
        if cached is None:
            prisms = self.hard if which == "hard" else self.soft
            cached = STRtree([p.footprint for p in prisms])
            if which == "hard":
                self._hard_index = cached
            else:
                self._soft_index = cached
        return cached

    def _grid_key(self, point: tuple[float, float], z: float) -> tuple[int, int, int]:
        return (round(point[0] / _GRID_M), round(point[1] / _GRID_M), round(z / _GRID_M))

    def blocked(self, point: tuple[float, float], z: float) -> str | None:
        """The tag of the first hard prism containing this point, or None.

        Returns the tag rather than a bool because every refusal in this package should be
        able to say what refused it — ``--explain`` prints it, and "no feasible route" with
        no reason is the output nobody can act on.
        """
        from shapely.geometry import Point

        if not self.hard:
            return None
        if not self.reuse:
            probe = Point(point)
            for index in self._index("hard").query(probe):
                prism = self.hard[int(index)]
                if prism.z0_m <= z <= prism.z1_m and prism.footprint.covers(probe):
                    return prism.tag
            return None
        key = self._grid_key(point, z)
        if key in self._blocked_memo:
            return self._blocked_memo[key]
        probe = Point(point)
        for index in self._index("hard").query(probe):
            prism = self.hard[int(index)]
            if prism.z0_m <= z <= prism.z1_m and prism.footprint.covers(probe):
                self._blocked_memo[key] = prism.tag
                return prism.tag
        self._blocked_memo[key] = None
        return None

    def blocked_all(self, point: tuple[float, float], z: float) -> frozenset[str]:
        """Every hard prism's tag containing this point — what a terminal stands in."""
        from shapely.geometry import Point

        if not self.hard:
            return frozenset()
        probe = Point(point)
        return frozenset(self.hard[int(i)].tag for i in self._index("hard").query(probe)
                         if self.hard[int(i)].z0_m <= z <= self.hard[int(i)].z1_m
                         and self.hard[int(i)].footprint.covers(probe))

    def edge_blocked(self, a: tuple[float, float], b: tuple[float, float], za: float,
                     zb: float, *, ignore: frozenset[str] = frozenset()) -> str | None:
        """The first hard prism a lattice edge passes through, or None.

        The midpoint is exact for a boxy prism on a horizontal edge: the lattice's lines are
        its offset edges, so a step cannot enter and leave it between two nodes. It is not
        exact for a RISER, whose midpoint misses a thin prism anywhere else on its rise, nor
        for an OBLIQUE or round footprint, which a step can clip at a corner. Those two are
        tested against the segment itself. ``ignore`` names what the step's own terminal
        stands in — see ``graph.build_graph`` — and nothing else is pardoned, nor any
        prism's ``core``.
        """
        from shapely.geometry import LineString, Point

        riser = abs(a[0] - b[0]) + abs(a[1] - b[1]) < _GRID_M
        if not self.hard:  # rails are not hard prisms: an empty hard set still has them
            return None if riser else self._rail_blocked(a, b, (za + zb) / 2.0)
        if not ignore:
            hit = self.blocked(((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0), (za + zb) / 2.0)
            if hit is not None:
                return hit
        low, high = sorted((za, zb))
        probe = Point(a) if riser else LineString([a, b])
        exact = self._exact_footprints()
        for index in self._index("hard").query(probe):
            prism = self.hard[int(index)]
            if prism.tag in ignore:
                if (core := prism.core) is None:
                    continue
                if (core.z0_m < high and core.z1_m > low if riser
                        else core.z0_m <= (za + zb) / 2.0 <= core.z1_m) and \
                        core.footprint.intersects(probe):
                    return prism.tag
                continue
            if riser:
                # Open on both ends: a riser standing ON a prism's top is not inside it.
                if (prism.z0_m < high - _GRID_M and prism.z1_m > low + _GRID_M
                        and prism.footprint.covers(probe)):
                    return prism.tag
                continue
            if not prism.z0_m <= (za + zb) / 2.0 <= prism.z1_m:
                continue
            shape = exact[int(index)]
            if ignore and shape is None:
                if prism.footprint.covers(Point(((a[0] + b[0]) / 2.0,
                                                 (a[1] + b[1]) / 2.0))):
                    return prism.tag
            elif shape is not None and shape.intersects(probe):
                return prism.tag
        return None if riser else self._rail_blocked(a, b, (za + zb) / 2.0)

    def _rail_blocked(self, a: tuple[float, float], b: tuple[float, float],
                      z: float) -> str | None:
        """A level step riding along inside a floor member: its removal, not a bore."""
        from shapely import STRtree
        from shapely.geometry import LineString, box

        if not self.rails:
            return None
        grow = self.radius_m + self.clearance_m  # the index boxes too: a bbox query
        zgrow = self.z_r + self.clearance_m
        if self._rail_index is None:
            self._rail_index = STRtree([
                box(lo, station - half - grow, hi, station + half + grow) if axis == "x"
                else box(station - half - grow, lo, station + half + grow, hi)
                for axis, station, lo, hi, half, _z0, _z1, _tag in self.rails])
        axis = "x" if abs(b[0] - a[0]) > abs(b[1] - a[1]) else "y"
        station = a[1] if axis == "x" else a[0]
        for i in self._rail_index.query(LineString([a, b])):
            rail_axis, rail_station, lo, hi, half, z0, z1, tag = self.rails[int(i)]
            if rail_axis != axis or abs(station - rail_station) >= half + grow - _GRID_M:
                continue
            if not z0 - zgrow < z < z1 + zgrow:
                continue
            start, end = sorted((a[0], b[0]) if axis == "x" else (a[1], b[1]))
            if min(end, hi) - max(start, lo) > _GRID_M:
                return tag
        return None

    def _exact_footprints(self) -> list[Any]:
        """See :attr:`_exact`. A footprint filling under 90% of its bounding box is one the
        midpoint can miss — a buffered riser is 79%, an oblique run far less — and a recessed can,
        whose edges nominate no lattice lines."""
        from shapely import prepared

        if self._exact is None:
            out: list[Any] = []
            for prism in self.hard:
                bounds = prism.footprint.envelope.area
                boxy = prism.kind != "can" and (bounds <= 0 or prism.footprint.area / bounds >= 0.9)
                out.append(None if boxy
                           else prepared.prep(prism.footprint.buffer(-_GRID_M)))
            self._exact = out
        return self._exact

    def soft_at(self, point: tuple[float, float], z: float) -> list[SoftPrism]:
        from shapely.geometry import Point

        if not self.soft:
            return []
        key = self._grid_key(point, z) if self.reuse else None
        if key is not None:
            hit = self._soft_memo.get(key)
            if hit is not None:
                return hit
        probe = Point(point)
        found = [self.soft[int(i)] for i in self._index("soft").query(probe)
                 if self.soft[int(i)].z0_m <= z <= self.soft[int(i)].z1_m
                 and self.soft[int(i)].footprint.covers(probe)]
        if key is not None:
            self._soft_memo[key] = found
        return found

    def corridor_at(self, axis: str, station: float, lo: float, hi: float,
                    z: float) -> Corridor | None:
        """The widest corridor a segment on this line and elevation rides, if any.

        Widest rather than first, because a segment lying in both a bay and the wall over
        it should be priced as the bay — the channel that actually carries it.
        """
        if self._corridor_index is None:
            index: dict[tuple[str, int], list[Corridor]] = {}
            tolerance = self.radius_m + self.clearance_m
            for corridor in self.corridors:
                if not self.admits(corridor):
                    continue
                # Bucket by the stations a query within `tolerance` could name, so a lookup
                # is one dict hit rather than a scan. The buckets are 1/16" wide, the same
                # grid every coordinate in this repo is authored on.
                low = int((corridor.station - tolerance) / GRID_M)
                high = int((corridor.station + tolerance) / GRID_M)
                for key in range(low, high + 1):
                    index.setdefault((corridor.axis, key), []).append(corridor)
            self._corridor_index = index
        bucket = self._corridor_index.get((axis, int(station / GRID_M)), ())

        best: Corridor | None = None
        for corridor in bucket:
            if abs(corridor.station - station) > self.radius_m + self.clearance_m:
                continue
            window = corridor.z_window(self.z_r)
            if window is None or not (window[0] <= z <= window[1]):
                continue
            if lo < corridor.lo_m - 1e-6 or hi > corridor.hi_m + 1e-6:
                continue
            if best is None or corridor.clear_width_m > best.clear_width_m:
                best = corridor
        return best


def build_space(model: ResolvedModel, *, radius_m: float,
                terminals: Any, cost: RouteCost | None = None,
                margin_ft: float = DEFAULT_MARGIN_FT,
                avoid: frozenset[str] = frozenset(),
                touch: frozenset[str] = frozenset(),
                z_band: tuple[float, float] | None = None,
                clearance_m: float = CLEARANCE_M,
                cavity_radius_m: float | None = None,
                panel_space: bool = True, laid: Any = (),
                z_radius_m: float | None = None) -> RoutingSpace:
    """Inflate the world once for a run of this radius, bounded around its terminals.

    ``terminals`` is any iterable of ``(x, y)`` or ``(x, y, z)`` — the points the route has
    to reach. They set the bounding box; the margin sets how far outside it the search may
    step to get round something.

    ``touch`` names the existing runs this proposal may occupy — the one it replaces and
    the one it ties into; ``panel_space`` is False for a raceway. See
    :func:`~typehaus.routing.obstacles.hard_prisms`. ``laid`` (``holes.laid_lines``) is a
    campaign's runs not yet in the model, whose holes ``Penetrations`` keeps clear of.
    """
    points = [(t[0], t[1]) for t in terminals]
    if not points:
        raise ValueError("a routing space needs at least one terminal")
    margin_m = margin_ft * 0.3048
    minx = min(p[0] for p in points) - margin_m
    maxx = max(p[0] for p in points) + margin_m
    miny = min(p[1] for p in points) - margin_m
    maxy = max(p[1] for p in points) + margin_m

    from shapely.geometry import box

    window = box(minx, miny, maxx, maxy)
    hard = [prism for prism in hard_prisms(model, radius_m, avoid=avoid, touch=touch,
                                           clearance_m=clearance_m, panel_space=panel_space,
                                           z_radius_m=z_radius_m)
            if prism.footprint.intersects(window)]
    cost = cost or RouteCost()
    soft = [prism for prism in soft_prisms(model, cost.indoor_f)
            if prism.footprint.intersects(window)]
    bays = floor_corridors(model)
    # **The free lane of an occupied bay, beside its centreline.** A 12 1/2" truss bay
    # holding one 4" duct has 8 1/2" left and none of it is on the centreline — the
    # occupant is sitting there. ``corridor_lanes`` derives where the width actually is
    # and offers it as a second corridor with ITS OWN width; the centreline one stays,
    # because a bay whose occupant sits off-centre still has its centreline free.
    bays = [*bays, *lane_corridors(model, bays, radius_m)]
    corridors = [corridor for corridor in
                 (*bays, *soffit_corridors(model),
                  *wall_corridors(model), *chase_corridors(model))
                 if corridor.admits(cavity_radius_m if corridor.kind == "wall"
                                    and cavity_radius_m is not None else radius_m)
                 and _corridor_in(corridor, minx, miny, maxx, maxy)]

    lines = len({(c.axis, round(c.station, 6)) for c in corridors}) + 2 * len(points)
    cap = (cost or RouteCost()).max_candidate_lines
    if lines > cap:
        raise RoutingSpaceTooLarge(
            f"{lines} candidate lines from {len(corridors)} corridors and "
            f"{len(points)} terminals exceeds "
            f"[mep.routing] max_candidate_lines={cap}. Narrow --margin, split the problem, "
            "or raise the key having looked at why")

    storeys = tuple(sorted({s.tag for s in model.plan.storeys}))
    return RoutingSpace(radius_m=radius_m, clearance_m=clearance_m,
                        cost=cost, hard=hard, soft=soft,
                        corridors=corridors, bbox=(minx, miny, maxx, maxy),
                        storeys=storeys, z_band=z_band,
                        rails=floor_rails(model, (minx, miny, maxx, maxy)),
                        cavity_radius_m=cavity_radius_m, z_radius_m=z_radius_m,
                        members=Penetrations(model, (minx, miny, maxx, maxy), radius_m,
                                             cavity_radius_m=cavity_radius_m, touch=touch,
                                             laid=laid, z_radius_m=z_radius_m))


def _corridor_in(corridor: Corridor, minx: float, miny: float,
                 maxx: float, maxy: float) -> bool:
    if corridor.axis == "x":
        return (miny <= corridor.station <= maxy
                and corridor.hi_m >= minx and corridor.lo_m <= maxx)
    return (minx <= corridor.station <= maxx
            and corridor.hi_m >= miny and corridor.lo_m <= maxy)
