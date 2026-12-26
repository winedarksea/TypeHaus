"""UPC 707.4 sanitary cleanout locations — shared by ``mep.drain_cleanouts`` and the router.

Where a drain needs a cleanout: its upper terminal, every 100 ft, and past 135 degrees of
cumulative horizontal change, after 707.4's four exceptions. ``mep.drain_cleanouts``
grades what is authored against these; ``routing/drive/route_cleanouts`` places them on a proposal
(``resolve/cleanouts`` resolves an authored one).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from shapely.geometry import Point, Polygon

from typehaus.model.fixture_class import SINKS, FixtureClass
from typehaus.model.placeable_symbols.symbol_classes import classes_by_tag
from typehaus.quantities import M_PER_FT, M_PER_IN
from typehaus.resolve.mep_tie_ins import drain_tie_in_records, drain_tie_ins
from typehaus.resolve.overlay import union_all

_SHORT_LINE_M = 5 * M_PER_FT
_SPACING_M = 100 * M_PER_FT
_TURN_LIMIT_DEG = 135.0
_LOCATION_TOLERANCE_M = 1 * M_PER_FT
_TERMINAL_TOLERANCE_M = 4 * M_PER_FT
# And on the leg that needs it, not on one above or below it.
_LEVEL_TOLERANCE_M = 6 * M_PER_IN
# The building drain's authored end stands outside the wall; an inside cleanout is "near"
# the connection within this reach of it.
_INSIDE_WALL_REACH_M = 4 * M_PER_FT
# A room's finish face plus this is outside its wall.
_WALL_M = 1 * M_PER_FT
# A one-fifth bend is within 72 degrees of vertical, or at least tan(18) rise/run.
_MIN_VERTICAL_SLOPE = math.tan(math.radians(18))


@dataclass(frozen=True)
class CleanoutRequirement:
    pipe_ref: str
    point: tuple[float, float]
    reason: str
    z_m: float | None = None


def _horizontal_segments(run):
    if run.z_m is None:
        return []
    segments = []
    for index, (a, b) in enumerate(zip(run.path, run.path[1:], strict=False)):
        plan = math.dist(a, b)
        rise = abs(run.z_m[index + 1] - run.z_m[index])
        if plan > 1e-6 and rise / plan < _MIN_VERTICAL_SLOPE:
            segments.append((index, a, b, plan))
    return segments


def _segment_lengths(run):
    return [math.hypot(math.dist(a, b), run.z_m[i + 1] - run.z_m[i])
            for i, (a, b) in enumerate(zip(run.path, run.path[1:], strict=False))]


def _tie_station(parent, child):
    """Developed distance to a child's arrival on its downstream parent."""
    point = child.path[-1]
    candidates = []
    walked = 0.0
    lengths = _segment_lengths(parent)
    for index, (a, b) in enumerate(zip(parent.path, parent.path[1:], strict=False)):
        segment = lengths[index]
        vx, vy = b[0] - a[0], b[1] - a[1]
        plan_sq = vx * vx + vy * vy
        if plan_sq > 1e-12:
            fraction = max(0.0, min(1.0, ((point[0] - a[0]) * vx
                                              + (point[1] - a[1]) * vy) / plan_sq))
            projected = (a[0] + vx * fraction, a[1] + vy * fraction)
            if math.dist(point, projected) < 1e-5:
                z = parent.z_m[index] + (parent.z_m[index + 1] - parent.z_m[index]) * fraction
                candidates.append((abs(z - child.z_m[-1]), walked + segment * fraction))
        elif segment > 1e-9 and math.dist(point, a) < 1e-5:  # arriving on a plumb stack
            low, high = sorted((parent.z_m[index], parent.z_m[index + 1]))
            z = max(low, min(high, child.z_m[-1]))
            candidates.append((abs(z - child.z_m[-1]),
                               walked + abs(z - parent.z_m[index])))
        walked += segment
    return min(candidates)[1] if candidates else None


def _point_at_station(run, station):
    walked = 0.0
    for index, segment in enumerate(_segment_lengths(run)):
        if walked + segment >= station - 1e-7 and segment > 1e-9:
            fraction = max(0.0, min(1.0, (station - walked) / segment))
            a, b = run.path[index:index + 2]
            return ((a[0] + (b[0] - a[0]) * fraction,
                     a[1] + (b[1] - a[1]) * fraction),
                    run.z_m[index] + (run.z_m[index + 1] - run.z_m[index]) * fraction)
        walked += segment
    return run.path[-1], run.z_m[-1]


def _distance_to_axis(point, axis):
    a, b = axis
    dx, dy = b[0] - a[0], b[1] - a[1]
    span_sq = dx * dx + dy * dy
    if span_sq <= 1e-12:
        return math.dist(point, a)
    fraction = max(0.0, min(1.0, ((point[0] - a[0]) * dx
                                      + (point[1] - a[1]) * dy) / span_sq))
    return math.dist(point, (a[0] + fraction * dx, a[1] + fraction * dy))


def _continuous_parts(start, first_segment, drains, ties):
    """Run intervals from a horizontal terminal through its downstream tie-ins."""
    parts = []
    current = start
    start_station = sum(_segment_lengths(start)[:first_segment])
    seen = set()
    while current.tag not in seen:
        seen.add(current.tag)
        total = sum(_segment_lengths(current))
        parts.append((current, start_station, total))
        parent = drains.get(ties.get(current.tag))
        if parent is None:
            break
        tie_station = _tie_station(parent, current)
        if tie_station is None:
            break
        current, start_station = parent, tie_station
    return parts


def _spacing_requirements(parts):
    requirements = []
    distance = 0.0
    next_station = _SPACING_M
    for run, start_at, end_at in parts:
        span = end_at - start_at
        while distance + span > next_station + 1e-6:
            point, z = _point_at_station(run, start_at + next_station - distance)
            requirements.append(CleanoutRequirement(run.tag, point, "100 ft spacing", z))
            next_station += _SPACING_M
        distance += span
    return requirements


def _turn_requirements(parts):
    requirements = []
    previous = None
    cumulative = 0.0
    for run, start_at, end_at in parts:
        walked = 0.0
        for index, segment in enumerate(_segment_lengths(run)):
            lower = max(start_at, walked)
            upper = min(end_at, walked + segment)
            if upper - lower > 1e-8 and segment > 1e-9:
                a, b = run.path[index:index + 2]
                first = (lower - walked) / segment
                last = (upper - walked) / segment
                dx, dy = (b[0] - a[0]) * (last - first), (b[1] - a[1]) * (last - first)
                horizontal_length = math.hypot(dx, dy)
                dz = (run.z_m[index + 1] - run.z_m[index]) * (last - first)
                if horizontal_length < 1e-6 or abs(dz) / horizontal_length >= _MIN_VERTICAL_SLOPE:
                    previous, cumulative = None, 0.0
                else:
                    vector = (dx / horizontal_length, dy / horizontal_length)
                    if previous is not None:
                        dot = max(-1.0, min(1.0, previous[0] * vector[0]
                                             + previous[1] * vector[1]))
                        cumulative += math.degrees(math.acos(dot))
                        if cumulative > _TURN_LIMIT_DEG + 1e-6:
                            point = (a[0] + (b[0] - a[0]) * first,
                                     a[1] + (b[1] - a[1]) * first)
                            z = (run.z_m[index]
                                 + (run.z_m[index + 1] - run.z_m[index]) * first)
                            requirements.append(CleanoutRequirement(
                                run.tag, point, "cumulative turns >135 deg", z))
                            cumulative = 0.0
                    previous = vector
            walked += segment
    return requirements


def building_drains(model, drains, ties) -> frozenset[str]:
    """Tags of the runs that carry the house's waste out: usually one, empty when none is found.

    ``drains`` maps tag to run, ``ties`` each branch to its receiver (``drain_tie_ins``). Every
    unconnected run that carries fixtures and ends outside the rooms is one. Where none is drawn
    that far, it is the unconnected run most fixtures drain to, then the most runs, then the
    lowest; a branch arriving below its collector is a defect, so it is taken last. A line into
    a sewage ejector is neither, however low it lies.
    """
    carried: dict[str, set[str]] = {tag: set() for tag in drains}
    tributaries = dict.fromkeys(drains, 0)
    for tag, run in drains.items():
        seen, at = {tag}, tag
        carried[at].update(run.serves)
        while (at := ties.get(at)) in drains and at not in seen:
            seen.add(at)
            carried[at].update(run.serves)
            tributaries[at] += 1
    roots = [r for tag, r in drains.items() if tag not in ties and r.z_m]
    rooms = [p for r in getattr(model, "rooms", ()) if len(r.clear_face) >= 3
             and (p := Polygon(r.clear_face)).is_valid]
    if rooms:
        inside = union_all(rooms).buffer(_WALL_M, join_style="mitre")
        out = frozenset(r.tag for r in roots if (carried[r.tag] or tributaries[r.tag])
                        and not inside.covers(Point(r.path[-1])))
        if out:
            return out
    rejected = {t.child for t in drain_tie_in_records(list(drains.values()))
                if t.parent is not None and not t.accepted}
    best = min(roots, default=None, key=lambda r: (
        r.tag in rejected, -len(carried[r.tag]), -tributaries[r.tag], min(r.z_m), r.tag))
    return frozenset() if best is None else frozenset({best.tag})


def sanitary_drains(model) -> dict:
    return {r.tag: r for r in model.pipe_runs if r.system == "drain" and r.sanitary}


def required_cleanout_locations(model) -> list[CleanoutRequirement]:
    """Requirements on connected fixture waste, after UPC 707.4's four exceptions.

    Exception 3 as Minn. R. 4714.0707 prints it (read), which keeps a cleanout on every kitchen
    sink line. That is Minnesota's adopted text, not checked against the model code: Washington's
    707.4 names no kitchen sink there, and the 2018 UPC's own was not read.

    Runs above the lowest floor are exempt except the building drain, its direct
    horizontal branches, and kitchen sink lines. Unconnected indirect waste and relief
    discharges are excluded by the authored ``sanitary`` flag.
    """
    if not sanitary_drains(model):
        return []
    network = _network(model)
    return list(dict.fromkeys(requirement for run in network[0].values()
                              for requirement in run_requirements(run, *network)))


def unclassed_drain_lines(model) -> dict[str, tuple[str, ...]]:
    """Run -> its fixtures of no known class, where a sink there would need a cleanout."""
    drains, ties, building, lowest_floor, classes = _network(model)
    out = {}
    for run in drains.values():
        unclassed = tuple(t for t in run.serves if t in classes and classes[t] is None)
        served = {classes.get(tag) for tag in run.serves}
        if unclassed and not _in_scope(run, ties, building, lowest_floor, served) and _in_scope(
                run, ties, building, lowest_floor, served | {FixtureClass.KITCHEN_SINK}):
            out[run.tag] = unclassed
    return out


def _network(model) -> tuple:
    """``run_requirements``' arguments after the run, read off the whole model."""
    drains = sanitary_drains(model)
    ties = drain_tie_ins(list(drains.values()))
    return (drains, ties, building_drains(model, drains, ties),
            min(s.elevation.meters for s in model.plan.storeys), classes_by_tag(model.plan))


def _in_scope(run, ties, building: frozenset[str], lowest_floor: float, served: set) -> bool:
    """Whether 707.4 asks this run for cleanouts at all, serving fixtures of these classes."""
    segments = _horizontal_segments(run)
    if not segments:
        return False  # exception 2: vertical or one-fifth-bend piping
    if not (run.tag in building or ties.get(run.tag) in building
            or FixtureClass.KITCHEN_SINK in served
            or min(run.z_m or ()) <= lowest_floor + M_PER_IN):
        return False  # exception 3: piping above the lowest floor
    # exception 1: short non-sink lines
    return sum(segment[3] for segment in segments) >= _SHORT_LINE_M or bool(served & SINKS)


def run_requirements(run, drains, ties, building: frozenset[str], lowest_floor: float,
                     classes: dict[str, FixtureClass | None]) -> list[CleanoutRequirement]:
    """One run's requirements, walked through its downstream tie-ins in ``drains``.

    ``building`` is ``building_drains``; ``classes`` every placed fixture's class by tag
    (``classes_by_tag``)."""
    if not _in_scope(run, ties, building, lowest_floor, {classes.get(t) for t in run.serves}):
        return []
    segments = _horizontal_segments(run)
    out = [CleanoutRequirement(run.tag, segments[0][1], "upper terminal",
                               run.z_m[segments[0][0]])]
    parts = _continuous_parts(run, segments[0][0], drains, ties)
    return out + _spacing_requirements(parts) + _turn_requirements(parts)
