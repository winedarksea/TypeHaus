"""The part of each duct one storey's plan shows, and where each end of it goes on.

A storey's height is its own floor up to the next, so a duct in the joists over the basement is
on the basement's plan and one in the joists over the main floor on the main floor's. A stretch
is whole on one plan (``duct_stretches``); wherever it goes on to another, both plans mark it.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from shapely.geometry import LineString, MultiPoint, Point, Polygon

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.duct_stretches import (
    FLAT_M,
    RISE_M,
    Rise,
    Stretch,
    duct_stretches,
    floors,
    level_at,
)
from typehaus.emit.draw.elevation_project import solid_vertices
from typehaus.emit.draw.hvacplan import _ducts_on
from typehaus.emit.draw.model_memo import memo
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedDuct, ResolvedModel

_NEAR_M = 0.1

Pt = tuple[float, float]


@dataclass(frozen=True)
class Riser:
    at: Pt                      #: metres
    shape: Polygon              #: its section, model inches
    up: bool = False            #: goes on to a plan over this one
    down: bool = False

    @property
    def ways(self) -> tuple[str, ...]:
        return (*(("UP",) if self.up else ()), *(("DOWN",) if self.down else ()))


@dataclass
class Shown:
    """One duct on one plan."""

    duct: ResolvedDuct
    home: bool                                  #: this plan schedules it
    runs: list[list[Pt]] = field(default_factory=list)   #: polylines, metres
    heights: list[float] = field(default_factory=list)   #: a mean height a run
    risers: list[Riser] = field(default_factory=list)

    def passes(self, at: Pt) -> bool:
        """Whether a run comes over ``at`` on this plan."""
        return any(LineString(run).distance(Point(at)) < _NEAR_M for run in self.runs)

    def pieces(self) -> list[list[int]]:
        """The runs by number, those that meet at a riser together: each group is lettered."""
        out: list[list[int]] = []
        for i, run in enumerate(self.runs):
            if out and math.dist(self.runs[out[-1][-1]][-1], run[0]) < FLAT_M:
                out[-1].append(i)
            else:
                out.append([i])
        return out


def level_of(house: ResolvedModel, storey: str) -> int:
    return next(i for i, (primary, here) in enumerate(house.plan.levels())
                if storey in {s.tag for s in here} | {primary.tag})


def shown_ducts(house: ResolvedModel, storey: str) -> list[Shown]:
    """Every duct with something on ``storey``'s plan. ``house`` is the whole model."""
    return memo(house, ("ducts shown", storey), lambda: _shown(house, storey))


def _shown(house: ResolvedModel, storey: str) -> list[Shown]:
    level = level_of(house, storey)
    home = {d.uid for tag in house.plan.level_of(storey) for d in _ducts_on(house, tag)}
    out = []
    for duct in house.ducts:
        if len(duct.z_m) != len(duct.path):      # no heights: whole, on its own plan
            if duct.uid in home:
                out.append(Shown(duct, True, [list(duct.path)], [0.0]))
            continue
        found = _part(house, duct, level, duct.uid in home)
        if found.runs or found.risers or found.home:
            out.append(found)
    return out


def _part(house: ResolvedModel, duct: ResolvedDuct, level: int, home: bool) -> Shown:
    found = Shown(duct, home)
    for part, before, after in _route(house, duct):
        if isinstance(part, Stretch):
            if part.level != level:
                continue
            found.runs.append(list(part.path))
            found.heights.append(part.z)
            for at, there in ((part.path[0], before), (part.path[-1], after)):
                if there not in (None, level):      # a register in the floor over its run
                    found.risers.append(Riser(at, _section(house, duct, at), there > level,
                                              there < level))
            continue
        low, high = sorted((before, after))
        if low <= level <= high and (part.tall > RISE_M if low == high
                                     else not _named_here(house, duct, part, level)):
            found.risers.append(Riser(part.at, _section(house, duct, part.at), level < high,
                                      level > low))
    return found


def _route(house: ResolvedModel, duct: ResolvedDuct) -> list[tuple]:
    """``(part, before, after)`` in path order, the last two the plans that what it meets is
    on. A stretch has them at its duct's own ends only: a riser marks itself."""
    return memo(house, ("duct route", duct.uid), lambda: _read_route(house, duct))


def _read_route(house: ResolvedModel, duct: ResolvedDuct) -> list[tuple]:
    ladder = floors(house)
    parts = duct_stretches(ladder, duct)
    out = []
    for i, part in enumerate(parts):
        sides = []
        for near, end in ((i - 1, 0), (i + 1, 1)):
            beside = parts[near] if 0 <= near < len(parts) else None
            if isinstance(part, Stretch):
                sides.append(None if beside is not None
                             else _end_level(house, duct, end, part.level))
            elif isinstance(beside, Stretch):
                sides.append(beside.level)
            else:
                here = level_at(ladder, part.last if end else part.first)
                sides.append(here if beside is not None else _end_level(house, duct, end, here))
        out.append((part, *sides))
    return out


def _end_level(house: ResolvedModel, duct: ResolvedDuct, end: int, here: int) -> int:
    """The plan showing what the duct's end lands on; ``here`` where this one does."""
    meets = _meets(house, duct)[end]
    if meets.other is None or meets.kind == "cap":
        return here
    other = next((d for d in house.ducts if d.tag == meets.other), None)
    if other is None:
        things = memo(house, "element levels", lambda: {
            e.tag: i for i, (_primary, storeys) in enumerate(house.plan.levels())
            for storey in storeys for e in house.plan.storey_elements(storey.tag)})
        return things.get(meets.other, here)
    if len(other.z_m) != len(other.path):
        return here
    at, z = Point(duct.path[-1 if end else 0]), duct.z_m[-1 if end else 0]
    reach = max(other.width_m, _NEAR_M)
    on = set()
    for part in duct_stretches(floors(house), other):
        if isinstance(part, Stretch):
            on |= {part.level} if LineString(part.path).distance(at) <= reach else set()
        elif at.distance(Point(part.at)) <= reach and (
                min(part.first, part.last) - reach <= z <= max(part.first, part.last) + reach):
            on.add(here)                    # met on its way past, where its riser shows
    return min(on, key=lambda level: (abs(level - here), level)) if on else here


def _named_here(house: ResolvedModel, duct: ResolvedDuct, part: Rise, level: int) -> bool:
    """Whether a riser only pokes through a floor to a register or machine of ``level``'s plan,
    whose own label says where its duct comes from."""
    route = _route(house, duct)
    at_end = [end for end in (0, 1) if route[-1 if end else 0][0] is part
              and route[-1 if end else 0][1 + end] == level
              and _meets(house, duct)[end].other not in {d.tag for d in house.ducts}]
    ladder = floors(house)
    low = ladder[level] if level else -math.inf
    high = ladder[level + 1] if level + 1 < len(ladder) else math.inf
    held = min(max(part.first, part.last), high) - max(min(part.first, part.last), low)
    return bool(at_end) and held <= RISE_M


def _meets(house: ResolvedModel, duct: ResolvedDuct):
    from typehaus.emit.draw.trade_sheet.duct_flow import duct_flows

    return duct_flows(house)[duct.tag].ends


def arrives(house: ResolvedModel, duct: ResolvedDuct, at: str, storey: str) -> str:
    """``above`` or ``below``: where ``duct`` comes from to the thing ``at`` on ``storey``'s
    plan; "" where the plan shows it running there."""
    end = next((i for i, meets in enumerate(_meets(house, duct))
                if meets.other == at and meets.kind != "cap"), None)
    if end is None or len(duct.z_m) != len(duct.path):
        return ""
    part, before, after = _route(house, duct)[-1 if end else 0]
    far = part.level if isinstance(part, Stretch) else (before if end else after)
    here = level_of(house, storey)
    return "" if far == here else "above" if far > here else "below"


def _section(house: ResolvedModel, duct: ResolvedDuct, at: Pt) -> Polygon:
    """What a riser covers in plan, off its solid; a circle or square where none is drawn."""
    reach = math.hypot(duct.width_m, duct.depth_m) / 2.0 + M_PER_IN
    best = None
    for solid in _bodies(house).get(duct.uid, ()):
        near = [p for p in solid if math.dist(p[:2], at) <= reach]
        if len(near) < len(solid):
            continue
        tall = max(p[2] for p in solid) - min(p[2] for p in solid)
        if best is None or tall > best[0]:
            best = (tall, near)
    if best is not None and best[0] > M_PER_IN:
        shape = MultiPoint([to_in(p[:2]) for p in best[1]]).convex_hull
        if isinstance(shape, Polygon):
            return shape
    x, y = to_in(at)
    if duct.diameter_m is not None:
        return Point(x, y).buffer(duct.diameter_m / M_PER_IN / 2.0)
    w, d = duct.width_m / M_PER_IN / 2.0, duct.depth_m / M_PER_IN / 2.0
    return Polygon([(x - w, y - d), (x + w, y - d), (x + w, y + d), (x - w, y + d)])


def _bodies(house: ResolvedModel) -> dict[str, list]:
    def read() -> dict[str, list]:
        out: dict[str, list] = {}
        if house.geometry is None:
            return out
        uids = {d.uid for d in house.ducts}
        for element in house.geometry.elements:
            uid, _, what = element.uid.partition("-")
            if uid in uids and what.startswith("run"):
                out.setdefault(uid, []).extend(
                    list(solid_vertices(s)) for part in element.parts for s in part.solids)
        return out

    return memo(house, "duct bodies", read)
