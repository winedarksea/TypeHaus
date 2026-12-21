"""One ``ResolvedApplianceVent`` per burner pipe: its flue or its combustion-air intake (#179).

The pipe is every ``PipeRun`` of that system whose ``serves`` names the appliance, chained end
to end from the appliance's port (a run may be split, e.g. where the outdoor leg takes foam).
Read here: developed length, elbows (on the chained polyline, so a turn at a joint counts),
size, the slope of every level leg, low points, the outdoor length and the bare part of it,
how far each end lands from its port and its terminal, and the supports a level leg takes.
Graded by ``checks/mep/appliance_vents.py``.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

from typehaus.resolve.linesets import inside_interior, interior_sets
from typehaus.resolve.mep_envelopes import insulation_thickness_m

#: Burner pipe systems, and the terminal roles that end each.
VENT_SYSTEMS = {"flue": ("exhaust", "concentric"), "combustion_air": ("intake", "concentric")}
#: Two runs whose ends are this close are one pipe joined in line.
_JOIN_M = 0.0254
#: A segment rising more than this per unit plan run is a riser, not a level leg.
_VERTICAL_RATIO = 4.0
#: A plan leg shorter than this is a fitting's offset, not a slope.
_MIN_LEG_M = 0.15
_SAMPLE_M = 0.05


@dataclass(frozen=True)
class ResolvedApplianceVent:
    appliance_tag: str
    #: ``flue`` or ``combustion_air``.
    system: str
    runs: tuple[str, ...]
    #: Runs that name the appliance but do not chain from its port.
    loose_runs: tuple[str, ...]
    materials: tuple[str | None, ...]
    diameter_m: float
    developed_m: float
    #: Port to terminal, project frame.
    points: tuple[tuple[float, float, float], ...]
    elbows_90: int
    elbows_45: int
    #: The smallest rise toward the terminal on a level leg, in/ft; None with no level leg.
    min_slope_in_per_ft: float | None
    #: Vertices where the pipe runs downhill toward its terminal and then climbs again.
    low_points: tuple[tuple[float, float, float], ...]
    outdoor_m: float
    #: Outdoor length on runs lagged thinner than ``lagging_m`` asks (all of it when unasked).
    outdoor_lagging_m: tuple[tuple[str, float, float | None], ...]
    #: Outdoor sample points, for the terminal pair's spacing.
    outdoor_points: tuple[tuple[float, float, float], ...]
    radius_m: float
    port_offset_m: float | None
    port_exact: bool
    terminal_tag: str | None
    terminal_offset_m: float | None
    level_legs_m: tuple[float, ...]
    #: Other appliances a run of this pipe also names (a common vent).
    shared_with: tuple[str, ...]


def _pts(run: Any) -> list[tuple[float, float, float]]:
    return [(*p, z) for p, z in zip(run.path, run.z_m, strict=True)]


def _chain(start: tuple[float, float, float], runs: list) -> tuple[list, list, list]:
    """``(ordered runs, their points joined, loose runs)`` from the end nearest ``start``."""
    pool = [r for r in runs if r.z_m and len(r.z_m) == len(r.path)]
    loose = [r for r in runs if r not in pool]
    order, points = [], []
    at = start
    while pool:
        best = min(pool, key=lambda r: min(math.dist(at, _pts(r)[0]), math.dist(at, _pts(r)[-1])))
        pts = _pts(best)
        if math.dist(at, pts[-1]) < math.dist(at, pts[0]):
            pts = pts[::-1]
        if order and math.dist(at, pts[0]) > _JOIN_M:
            break
        order.append(best)
        pool.remove(best)
        points.extend(pts if not points else pts[1:])
        at = pts[-1]
    return order, points, loose + pool


def _box_distance(point, obj) -> float | None:
    from shapely.geometry import Point, Polygon

    if obj is None or len(obj.footprint) < 3:
        return None
    z0 = obj.body_z0_m if obj.body_z0_m is not None else obj.z_m
    z1 = obj.body_z1_m if obj.body_z1_m is not None else z0
    plan = Polygon(obj.footprint).distance(Point(point[:2]))
    dz = max(z0 - point[2], 0.0, point[2] - z1)
    return math.hypot(plan, dz)


def _legs(points: list) -> tuple[float | None, list, list]:
    """``(min slope in/ft, level leg lengths m, low points)`` walking port -> terminal."""
    slopes, legs, low = [], [], []
    for a, b in zip(points, points[1:], strict=False):
        plan = math.dist(a[:2], b[:2])
        rise = b[2] - a[2]
        if plan < _MIN_LEG_M or abs(rise) > _VERTICAL_RATIO * plan:
            continue
        slopes.append(rise / 0.0254 / (plan / 0.3048))
        if abs(rise) < plan / 2:  # a 45 offset is no level leg to hang
            legs.append(plan)
    # A low point: the pipe goes down toward the terminal and later climbs above it.
    for i in range(1, len(points) - 1):
        if points[i][2] < points[i - 1][2] - 1e-4 and any(
                p[2] > points[i][2] + 1e-4 for p in points[i + 1:]):
            low.append(points[i])
    return (min(slopes) if slopes else None), legs, low


def _outdoor(points: list, interior: list) -> list:
    out = []
    for a, b in zip(points, points[1:], strict=False):
        steps = max(1, math.ceil(math.dist(a, b) / _SAMPLE_M))
        for i in range(steps):
            t = (i + 0.5) / steps
            p = tuple(a[k] + (b[k] - a[k]) * t for k in range(3))
            if not inside_interior(p, interior):
                out.append(p)
    return out


def derive_appliance_vents(model: Any) -> None:
    from typehaus.resolve.linesets import exterior_length_m
    from typehaus.resolve.mep_fittings import FAMILY_PIPE, polyline_fittings
    from typehaus.resolve.mep_ports import placed_ports
    from typehaus.resolve.pipe_sections import pipe_outside_diameter_m

    runs = [r for r in model.pipe_runs if r.system in VENT_SYSTEMS]
    if not runs:
        return
    plan = model.plan
    equipment = {el.tag: el for el in plan.all_elements() if el.element_kind == "Equipment"}
    types = {t.tag: t for t in plan.library.equipment_types}
    objects = {obj.tag: obj for obj in model.canvas_objects}
    ports = placed_ports(model)
    interior = interior_sets(model)
    pairs = sorted({(tag, r.system) for r in runs for tag in r.serves if tag in equipment})
    for appliance_tag, system in pairs:
        mine = [r for r in runs if r.system == system and appliance_tag in r.serves]
        port = next((p for p in ports if p.equipment_tag == appliance_tag
                     and p.service == system), None)
        ends = [pt for r in mine if r.z_m for pt in (_pts(r)[0], _pts(r)[-1])]
        start = port.point if port is not None else (ends[0] if ends else None)
        if start is None:
            continue
        order, points, loose = _chain(start, mine)
        if len(points) < 2:
            continue
        diameter = min(r.diameter_m for r in order)
        roles = VENT_SYSTEMS[system]
        terminals = [el for el in equipment.values()
                     if getattr(el, "vent_of_ref", None) == appliance_tag
                     and getattr(el, "vent_role", None) in roles]
        reached = [(d, t.tag) for t in terminals
                   if (d := _box_distance(points[-1], objects.get(t.tag))) is not None]
        terminal = min(reached) if reached else None
        turns = polyline_fittings(f"{appliance_tag}-{system}", FAMILY_PIPE, system, points,
                                  diameter)
        n90 = sum(1 for t in turns if t.angle_deg >= 67.5)
        slope, legs, low = _legs(points)
        lagging = getattr(getattr(types.get(getattr(equipment[appliance_tag], "type_ref", "")),
                                  "vent_piping", None), "outdoor_insulation", None)
        need = lagging.meters if lagging is not None else None
        thin = []
        for run in order:
            outside = exterior_length_m(run, interior)
            have = insulation_thickness_m(run.insulation)
            if outside > 0 and (need is None or (have or 0.0) + 1e-6 < need):
                thin.append((run.tag, outside, have))
        model.appliance_vents.append(ResolvedApplianceVent(
            appliance_tag=appliance_tag, system=system,
            runs=tuple(r.tag for r in order), loose_runs=tuple(r.tag for r in loose),
            materials=tuple(r.material for r in order), diameter_m=diameter,
            developed_m=sum(math.dist(a, b) for a, b in zip(points, points[1:], strict=False)),
            points=tuple(points), elbows_90=n90, elbows_45=len(turns) - n90,
            min_slope_in_per_ft=slope, low_points=tuple(low),
            outdoor_m=sum(exterior_length_m(r, interior) for r in order),
            outdoor_lagging_m=tuple(thin), outdoor_points=tuple(_outdoor(points, interior)),
            radius_m=pipe_outside_diameter_m(diameter, order[0].material) / 2.0,
            port_offset_m=math.dist(points[0], port.point) if port is not None else None,
            port_exact=bool(port is not None and port.exact),
            terminal_tag=terminal[1] if terminal else None,
            terminal_offset_m=terminal[0] if terminal else None,
            level_legs_m=tuple(legs),
            shared_with=tuple(sorted({t for r in order for t in r.serves
                                      if t != appliance_tag and t in equipment}))))


def equivalent_elbows(vent: ResolvedApplianceVent, pair_of_45s_is_one_90: bool | None) -> int:
    """90s, with two 45s one 90 where the manual says so; else every 45 counts as a 90."""
    if pair_of_45s_is_one_90:
        return vent.elbows_90 + math.ceil(vent.elbows_45 / 2)
    return vent.elbows_90 + vent.elbows_45


def support_count(vent: ResolvedApplianceVent, spacing_m: float | None) -> int | None:
    if spacing_m is None or spacing_m <= 0:
        return None
    return sum(math.ceil(leg / spacing_m - 1e-6) for leg in vent.level_legs_m)
