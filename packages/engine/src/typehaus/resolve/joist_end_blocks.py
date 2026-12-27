"""A joist end over a wall that nothing keeps from rolling over gets a block beside it.

IRC R502.7 wants every joist end held upright by full-depth blocking, a rim, a header or a
hanger (an I-joist's or truss's maker wants the same). The bearing course
(``floor_blocking.py``) blocks a line only where a wall stands above it; this pass, last, closes
what is left: a line two decks share with no wall over it, and joists cut at an opening's edge.
One block holds the joist either side. A bay a run fills gets nothing, and its ends stay loose.
"""

from __future__ import annotations

import dataclasses
import math

from shapely.geometry import LineString, Point

from typehaus.quantities import inch
from typehaus.resolve.blocking_parts import (
    BASE_TOL_M,
    BAY_EDGES,
    LINE_TOL_M,
    RAIL_W_M,
    RunBand,
    bay_edges_at,
    block_member,
    carrier_spans,
    clip,
    crossing_runs,
    pass_through_box,
    riser_cuts,
    solid_block_profile,
)
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.model import FramedMember, ResolvedFloor, ResolvedModel

END_BLOCK_PREFIX = "bearing-block-end-"
_PLIES = ("joist", "sister_joist")
_HOLDS = frozenset({"rim", "header", "ledger", "blocking"})
#: A pass-through box's 5 1/2" rail inside a joist's tip is centred this far from it.
_REACH_M = inch(3.5).meters
#: How far short of a joist's top or bottom a holder may stop: a 2x flange.
_FLANGE_M = inch(1.5).meters
_TIGHT_M = inch(0.25).meters
_BESIDE_M = inch(2).meters
_CONTACT_M = inch(0.125).meters

End = tuple[FramedMember, tuple[float, float]]


def end_key(member_key: str, point) -> tuple[str, float, float]:
    return member_key, round(point[0], 3), round(point[1], 3)


def loose_ends(model: ResolvedModel, floor: ResolvedFloor, hung: set) -> list[End]:
    """``(joist, plan point)`` of each end nothing holds; ``hung`` are :func:`end_key` s."""
    loose = _unheld(model, floor, hung)
    if not loose:
        return []
    beside: list[End] = []  # held ends on this level: a seam between two decks is a double joist
    for other in model.floors:
        if other.storey == floor.storey:
            bare = {end_key(m.child_key, p) for m, p in _unheld(model, other, hung, _PLIES)}
            beside += [(m, p) for m, p in _ends(other, _PLIES)
                       if end_key(m.child_key, p) not in bare]
    return [(joist, p) for joist, p in loose
            if not any(_tight(joist, p, m, q) for m, q in beside)]


def _ends(floor: ResolvedFloor, kinds=("joist",)) -> list[End]:
    return [(m, tuple(p[:2])) for m in floor.members if m.category in kinds
            for p in (m.p0, m.p1)]


def _direction(member: FramedMember) -> tuple[float, float]:
    dx, dy = member.p1[0] - member.p0[0], member.p1[1] - member.p0[1]
    run = math.hypot(dx, dy) or 1.0
    return dx / run, dy / run


def _z_at(member: FramedMember, p) -> tuple[float, float]:
    run = math.dist(member.p0[:2], member.p1[:2])
    ux, uy = _direction(member)
    along = (p[0] - member.p0[0]) * ux + (p[1] - member.p0[1]) * uy
    t = min(1.0, max(0.0, along / run)) if run > 1e-9 else 0.0
    ends = ((member.z0_m, member.z0_end_m), (member.z1_m, member.z1_end_m))
    z0, z1 = (a if b is None else a + (b - a) * t for a, b in ends)
    return z0, z1


def _unheld(model: ResolvedModel, floor: ResolvedFloor, hung: set,
            kinds=("joist",)) -> list[End]:
    across = [(m, LineString([m.p0[:2], m.p1[:2]])) for m in floor.members
              if m.category in _HOLDS and math.dist(m.p0[:2], m.p1[:2]) > 1e-6]
    ends = _ends(floor, kinds)
    lines = [abs(_direction(j)[0]) * p[1] + abs(_direction(j)[1]) * p[0] for j, p in ends]
    out = []
    for (joist, p), line in zip(ends, lines, strict=True):
        if end_key(f"{joist.parent_uid}:{joist.child_key}", p) in hung:
            continue
        ux, uy = _direction(joist)
        point = Point(p)
        met = [_z_at(m, p) for m, run in across if run.distance(point) <= _REACH_M
               and abs(ux * _direction(m)[0] + uy * _direction(m)[1]) < 0.7]
        z0, z1 = _z_at(joist, p)
        if met and (min(z for z, _ in met) <= z0 + _FLANGE_M
                    and max(z for _, z in met) >= z1 - _FLANGE_M):
            continue
        if line in (min(lines), max(lines)) and _along_a_wall(model, joist, p, z0):
            continue
        out.append((joist, p))
    return out


def _along_a_wall(model: ResolvedModel, joist: FramedMember, p, z0: float) -> bool:
    """The deck's outside joist lying on a wall's sill or plate: it is the edge's own rim."""
    ux, uy = _direction(joist)
    sign = 1.0 if math.dist(p, joist.p0[:2]) < 1e-6 else -1.0
    inside = (p[0] + sign * ux * inch(12).meters, p[1] + sign * uy * inch(12).meters)
    return any(z0 - top <= (BASE_TOL_M if wall.is_foundation else _CONTACT_M)
               and abs((wall.axis[1][0] - wall.axis[0][0]) * uy
                       - (wall.axis[1][1] - wall.axis[0][1]) * ux) < 1e-6
               for wall, top in _walls_under(model, inside, z0))


def _walls_under(model: ResolvedModel, p, z0: float):
    """``(wall, plate top)`` of each wall whose structure stands under ``p`` up to ``z0``."""
    for wall in model.walls:
        top = wall.plate_top_z_m if wall.plate_top_z_m is not None else wall.z1_m
        if abs(top - z0) > BASE_TOL_M or LineString(wall.axis).distance(Point(p)) > inch(
                12).meters:
            continue
        ring = [q for layer in wall.layers if layer.function == "structure"
                for q in layer.polygon]
        if ring and (min(x for x, _ in ring) - LINE_TOL_M <= p[0]
                     <= max(x for x, _ in ring) + LINE_TOL_M
                     and min(y for _, y in ring) - LINE_TOL_M <= p[1]
                     <= max(y for _, y in ring) + LINE_TOL_M):
            yield wall, top


def _tight(a: FramedMember, p, b: FramedMember, q) -> bool:
    ux, uy = _direction(a)
    dx, dy = q[0] - p[0], q[1] - p[1]
    faces = (cross_section(a.profile).width_m + cross_section(b.profile).width_m) / 2.0
    return (abs(dx * ux + dy * uy) <= _BESIDE_M
            and 0.0 < abs(-dx * uy + dy * ux) <= faces + _TIGHT_M
            and abs(ux * _direction(b)[0] + uy * _direction(b)[1]) > 0.99)


def resolve_joist_end_blocks(model: ResolvedModel, runs: list[RunBand]) -> None:
    for index, floor in enumerate(model.floors):
        system = model.plan.by_tag(floor.tag)
        if system is None or floor.ends is None:
            continue
        loose = [(joist, p) for joist, p in loose_ends(model, floor, set())
                 if any(True for _ in _walls_under(model, p, joist.z0_m))]
        members = _blocks(model, floor, system.joists, loose, runs) if loose else []
        if members:
            model.floors[index] = dataclasses.replace(
                floor, members=(*floor.members, *members))


def _blocks(model: ResolvedModel, floor: ResolvedFloor, spec, loose: list[End],
            runs: list[RunBand]) -> list[FramedMember]:
    along_x = floor.direction == "x"
    axis, perp = (0, 1) if along_x else (1, 0)
    width = cross_section(solid_block_profile(spec.member)).width_m
    spacing = spec.spacing.meters if spec.spacing is not None else inch(16).meters
    edges = [m for m in floor.members if m.category in (*BAY_EDGES, "rim")
             and abs(m.p0[perp] - m.p1[perp]) <= 1e-6]
    laid = [m for m in floor.members if m.category == "blocking" and m.p0 != m.p1
            and abs(m.p0[axis] - m.p1[axis]) <= 1e-6]
    out: list[FramedMember] = []
    held: set[tuple[float, float]] = set()
    count = 0
    for joist, p in sorted(loose, key=lambda end: (end[1][axis], end[1][perp])):
        here = (round(p[axis], 3), round(p[perp], 3))
        if here in held:
            continue
        inward = math.copysign(1.0, (joist.p0[axis] + joist.p1[axis]) / 2.0 - p[axis])
        centre = p[axis] + inward * width / 2.0
        z0, z1 = joist.z0_m, joist.z1_m
        lines = bay_edges_at(edges, p[axis] + inward * RAIL_W_M / 2.0, axis, perp,
                             RAIL_W_M / 2.0)  # as deep as a box, the wider of the two
        at = next(i for i, (s, _w) in enumerate(lines) if abs(s - p[perp]) < 1e-5)
        cuts = carrier_spans(model, centre, z0, z1, axis, perp, block_width=width)
        for a, b in ((at, at + 1), (at - 1, at)):  # toward the next loose end first
            if a < 0 or b >= len(lines) or lines[b][0] - lines[a][0] > spacing + inch(1).meters:
                continue
            bay = (lines[a][0] + lines[a][1] / 2.0, lines[b][0] - lines[b][1] / 2.0)
            gap = clip(bay, cuts)
            if gap is None or gap != bay or any(
                    abs(m.p0[axis] - centre) <= RAIL_W_M and gap[0] < (m.p0[perp] + m.p1[perp]) / 2
                    < gap[1] for m in laid):
                continue  # too tight, a beam's, or blocked already
            block = _bay(floor, f"{END_BLOCK_PREFIX}{count:03d}", spec, along_x, centre,
                         p[axis] + inward * RAIL_W_M / 2.0, gap, z0, z1, width, runs)
            if block:
                count += 1
                out.extend(block)
                reach = [q[perp] for m in block for q in (m.p0, m.p1) if m.p0 != m.p1]
                held |= {(here[0], round(lines[i][0], 3))
                         for i, face in zip((a, b), gap, strict=True)
                         if any(abs(q - face) <= _TIGHT_M for q in reach)}
                if here in held:
                    break
    return out


def _bay(floor, key, spec, along_x, centre, box_centre, gap, z0, z1, width, runs):
    """The solid block, or the 2x6 box round what crosses it; ``[]`` where no box clears it."""
    crossing = crossing_runs(runs, along_x, centre, width, gap, z0, z1)
    if not crossing:
        return [block_member(floor, key, solid_block_profile(spec.member), along_x, centre,
                             gap, z0, z1)]
    box, conflicts = pass_through_box(
        floor, key, along_x, box_centre, gap, z0, z1, crossing,
        riser_cuts(runs, along_x, box_centre, gap, z0, z1), runs)
    return [] if conflicts else box
