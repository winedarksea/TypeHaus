"""The part of each duct one storey's plan shows: its runs at that storey's height, and where it
goes through the floor above or below.

A storey's height is its own floor up to the next, so a duct in the joists over the basement is
on the basement's plan and one in the joists over the main floor on the main floor's.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from shapely.geometry import LineString, MultiPoint, Point, Polygon

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.elevation_project import solid_vertices
from typehaus.emit.draw.hvacplan import _ducts_on
from typehaus.emit.draw.model_memo import memo
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedDuct, ResolvedModel

_RISE_M = 0.45        #: a vertical leg this tall shows as a riser
_THROUGH_M = 0.9      #: and one from another plan's duct needs this much of the storey
_FLAT_M = 0.5 * M_PER_IN
_NEAR_M = 0.1
_BY_M = 0.6           #: a run that ends this close to its register is seen to serve it

Pt = tuple[float, float]


@dataclass(frozen=True)
class Riser:
    at: Pt                      #: metres
    shape: Polygon              #: its section, model inches
    up: bool = False            #: goes on through the floor over this storey
    down: bool = False

    @property
    def words(self) -> str:
        return "UP AND DOWN" if self.up and self.down else (
            "UP" if self.up else "DOWN" if self.down else "")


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


def band(model: ResolvedModel, storey: str) -> tuple[float, float]:
    """The heights ``storey``'s plan covers, metres: its level's floor to the next one's."""
    floors = [primary.elevation.meters for primary, _here in model.plan.levels()]
    here = next(primary.elevation.meters for primary, level in model.plan.levels()
                if storey in {s.tag for s in level} | {primary.tag})
    over = [z for z in floors if z > here + 1e-6]
    return (here if any(z < here - 1e-6 for z in floors) else -math.inf,
            min(over) if over else math.inf)


def shown_ducts(house: ResolvedModel, storey: str) -> list[Shown]:
    """Every duct with something on ``storey``'s plan. ``house`` is the whole model."""
    return memo(house, ("ducts shown", storey), lambda: _shown(house, storey))


def _shown(house: ResolvedModel, storey: str) -> list[Shown]:
    low, high = band(house, storey)
    home = {d.uid for tag in house.plan.level_of(storey) for d in _ducts_on(house, tag)}
    out = []
    for duct in house.ducts:
        if len(duct.z_m) != len(duct.path):      # no heights: whole, on its own plan
            if duct.uid in home:
                out.append(Shown(duct, True, [list(duct.path)], [0.0]))
            continue
        found = _part(house, duct, low, high, duct.uid in home)
        if found.runs or found.risers or found.home:
            out.append(found)
    return out


def _part(house: ResolvedModel, duct: ResolvedDuct, low: float, high: float,
          home: bool) -> Shown:
    found = Shown(duct, home)
    points = list(zip(duct.path, duct.z_m, strict=True))
    run: list[Pt] = []
    zs: list[float] = []

    def close() -> None:
        if len(run) > 1:
            found.runs.append(list(run))
            found.heights.append(sum(zs) / len(zs))
        run.clear()
        zs.clear()

    drops: list[tuple[Pt, float, float]] = []
    for (a, za), (b, zb) in zip(points, points[1:], strict=False):
        if math.dist(a, b) < _FLAT_M:
            if drops and math.dist(drops[-1][0], a) < _FLAT_M:
                at, z0, z1 = drops.pop()
                drops.append((at, min(z0, za, zb), max(z1, za, zb)))
            else:
                drops.append((a, min(za, zb), max(za, zb)))
            continue
        if low <= (za + zb) / 2.0 < high:
            if not run or math.dist(run[-1], a) > _FLAT_M:
                close()
                run.append(a)
            run.append(b)
            zs.append((za + zb) / 2.0)
        else:
            close()
    close()
    for at, z0, z1 in drops:
        held = min(z1, high) - max(z0, low)
        beside = any(math.dist(p, at) < _FLAT_M for r in found.runs for p in r)
        ends = _ends_on(house, duct, at, low, high)
        up, down = z1 > high or "up" in ends, z0 < low or "down" in ends
        if held > (_RISE_M if beside or home else _THROUGH_M) or (
                beside and (up or down) and z1 - z0 > _RISE_M):
            found.risers.append(Riser(at, _section(house, duct, at), up, down))
    for at in (duct.path[0], duct.path[-1]):     # a register in the floor right over a run
        ends = _ends_on(house, duct, at, low, high)
        if ends and all(math.dist(r.at, at) > _FLAT_M for r in found.risers):
            found.risers.append(Riser(at, _section(house, duct, at), "up" in ends,
                                      "down" in ends))
    return found


def _ends_on(house: ResolvedModel, duct: ResolvedDuct, at: Pt, low: float,
             high: float) -> set[str]:
    """Which way the duct goes on at ``at`` to a register or hood on another storey's plan."""
    from typehaus.emit.draw.trade_sheet.duct_flow import duct_flows

    floors = memo(house, "register floors", lambda: {
        e.tag: primary.elevation.meters for primary, here in house.plan.levels()
        for storey in here for e in house.plan.storey_elements(storey.tag)
        if e.element_kind in ("Register", "Equipment")})
    out = set()
    for index, meets in zip((0, -1), duct_flows(house)[duct.tag].ends, strict=True):
        floor = floors.get(meets.other or "")
        if (floor is None or meets.kind in (None, "cap", "joined")
                or math.dist(duct.path[index], at) > _FLAT_M
                or not low <= duct.z_m[index] < high):
            continue
        if floor >= high - 1e-6:
            out.add("up")
        elif floor < low - 1e-6:
            out.add("down")
    return out


def arrives(house: ResolvedModel, duct: ResolvedDuct, at: str, storey: str) -> str:
    """``above`` or ``below``: where ``duct`` comes from to the thing ``at`` on ``storey``'s
    plan; "" where the plan shows it running there."""
    from typehaus.emit.draw.trade_sheet.duct_flow import duct_flows

    index = next((i for i, meets in enumerate(duct_flows(house)[duct.tag].ends)
                  if meets.other == at and meets.kind != "cap"), None)
    if index is None or len(duct.z_m) != len(duct.path):
        return ""
    end = duct.path[-1 if index else 0]
    if any(math.dist(end, p) < _BY_M for part in shown_ducts(house, storey)
           if part.duct.uid == duct.uid for run in part.runs for p in (run[0], run[-1])):
        return ""
    low, high = band(house, storey)
    path, z = (list(duct.path), list(duct.z_m)) if index == 0 else (
        list(duct.path)[::-1], list(duct.z_m)[::-1])
    if z[0] < low:
        return "below"
    if z[0] >= high:
        return "above"
    for a, b, zb in zip(path, path[1:], z[1:], strict=False):
        if math.dist(a, b) >= _FLAT_M:
            return ""
        if zb < low:
            return "below"
        if zb >= high:
            return "above"
    return ""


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
