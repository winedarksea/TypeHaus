"""An I-joist roof's end line, where a framed gable's raked plates run up to the deck.

A joist in that line would stand in the studs' own space. At a flush corner none is framed:
the deck is nailed into the wall's double raked plate and spans from it to the next joist.
Where the rake or an eave runs on past the wall no plate reaches out, so the end joist stands
against the inner face of the gable's framing.
"""

from __future__ import annotations

from dataclasses import replace
from typing import NamedTuple

from typehaus.findings import Finding, Result, Severity
from typehaus.model.spatial import Roof
from typehaus.quantities import M_PER_IN
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.framing.rafter_runs import rafter_runs
from typehaus.resolve.framing.roof_gable import _FLUSH_RAKE_TOLERANCE_M
from typehaus.resolve.model import FramedMember, ResolvedModel, ResolvedRoof, ResolvedWall
from typehaus.resolve.roof_geometry import (
    roof_bearing_footprint,
    roof_bearing_walls,
    roof_height_at,
    roof_structure_framing,
)

_ON_DECK_M = 0.003
_TOUCH_M = 0.001
_POST_M = 0.2


class GableEdge(NamedTuple):
    """One rake end: the gable's framing band along the ridge, and the slope runs it covers."""

    end: float  # the bearing walls' end there
    lo: float
    hi: float
    runs: tuple[tuple[float, float], ...]  # across the ridge, one per unbroken stretch of plate
    walls: tuple[str, ...]
    flush: bool  # the rake does not run on past the wall

    def carries(self, *across: float) -> bool:
        """Does one unbroken stretch of the gable reach every one of these points?"""
        return any(a - _TOUCH_M <= min(across) and max(across) <= b + _TOUCH_M
                   for a, b in self.runs)


def set_end_lines(gables, roof: ResolvedRoof, positions: list[float], half_width_m: float,
                  cuts) -> tuple[frozenset[int], list[Finding]]:
    """Move or drop the end lines in ``positions``; returns the dropped indexes. Both slopes
    go together, so the ridge pairs stay pairs."""
    across = 1 if roof.ridge_direction == "x" else 0
    dropped, findings = set(), []
    for gable in gables:
        low = abs(gable.end - positions[0]) < abs(gable.end - positions[-1])
        index = 0 if low else len(positions) - 1
        runs = rafter_runs(roof, [positions[index]], cuts)
        if gable.flush and all(gable.carries(r.foot[across], r.head[across]) for r in runs):
            dropped.add(index)
            continue
        positions[index] = gable.hi + half_width_m if low else gable.lo - half_width_m
        beside = positions[1 if low else -2]
        if abs(beside - positions[index]) < 2 * half_width_m or (beside > positions[index]) != low:
            findings.append(Finding(
                severity=Severity.ERROR, check_id="integrity.roof_end_line", result=Result.FAIL,
                message=f"roof {roof.tag}: its end I-joist has no place to stand at gable "
                        f"{', '.join(gable.walls)}. The studs and raked plates run up to the "
                        "deck there, so the joist goes against their inner face, and the joist "
                        f"line at {beside / M_PER_IN:.1f}\" is already there. Widen the roof's "
                        "joist spacing, or set the rake and eave overhangs to 0 so the wall "
                        "carries the edge", element_tags=(roof.tag, *gable.walls)))
    return frozenset(dropped), findings


def gable_edges(model: ResolvedModel, roof: ResolvedRoof) -> tuple[GableEdge, ...]:
    """The rake ends of an I-joist roof whose gable's raked plates reach the deck."""
    across = 1 if roof.ridge_direction == "x" else 0
    edges: list[GableEdge] = []
    for end, walls, flush in _rake_gables(model, roof):
        runs = [tuple(sorted((m.p0[across], m.p1[across]))) for wall in walls
                for m in wall.members if m.category == "raked_plate" and _on_deck(roof, m)]
        bands = [_band(wall, 1 - across) for wall in walls]
        if runs:
            edges.append(GableEdge(end, min(b[0] for b in bands), max(b[1] for b in bands),
                                   _joined(runs), tuple(wall.tag for wall in walls), flush))
    return tuple(edges)


def lap_rake_toes(model: ResolvedModel) -> None:
    """Run each such gable's raked plates out over the eave wall's plates, on a toe stud.

    Where the eave wall runs through the corner the gable's framing stops at its inner face,
    and with no end rafter nothing would hold the deck over the last wall thickness.
    """
    changed: dict[str, tuple[FramedMember, ...]] = {}
    for roof in model.roofs:
        across = 1 if roof.ridge_direction == "x" else 0
        bearings = [b.wall for b in roof_bearing_walls(model, roof) if b.wall is not None]
        for end, walls, _flush in _rake_gables(model, roof):
            eaves = [b for b in bearings
                     if any(abs(p[1 - across] - end) < _TOUCH_M for p in b.axis)]
            for wall in walls:
                members = changed.get(wall.tag, wall.members)
                for eave in eaves:
                    members = _lapped(wall, members, eave, across)
                changed[wall.tag] = members
    if changed:
        model.walls = [replace(w, members=changed.get(w.tag, w.members)) for w in model.walls]


def _lapped(wall: ResolvedWall, members, eave: ResolvedWall, across: int):
    """``members`` with the raked plates that butt ``eave`` carried to its outer face."""
    lo, hi = _band(eave, across)
    top = max((m.z1_m for m in eave.members if m.category == "plate"), default=None)
    # Which face the gable butts, from the side its own middle is on.
    low_side = (wall.axis[0][across] + wall.axis[1][across]) / 2 > (lo + hi) / 2
    inner, outer = (hi, lo) if low_side else (lo, hi)
    out, under, stud = [], None, next((m for m in members if m.category == "stud"), None)
    for m in members:
        ends = (m.p0, m.p1)
        near = next((i for i in (0, 1) if abs(ends[i][across] - inner) < _TOUCH_M), None)
        if m.category != "raked_plate" or near is None or top is None or stud is None:
            out.append(m)
            continue
        share = (outer - ends[1 - near][across]) / (inner - ends[1 - near][across])
        z_near, z_far = ((m.z0_m, m.z0_end_m) if near == 0 else (m.z0_end_m, m.z0_m))
        z = z_far + (z_near - z_far) * share
        if z < top:  # the eave wall is as high as the rake here: no lap to make
            return members
        thick = m.z1_m - m.z0_m
        point = tuple(outer if i == across else c for i, c in enumerate(ends[near]))
        moved = {"p0": point, "z0_m": z, "z1_m": z + thick} if near == 0 else \
            {"p1": point, "z0_end_m": z, "z1_end_m": z + thick}
        out.append(replace(m, **moved, length_m=m.length_m * share))
        slope = (z_near - z_far) / abs(inner - ends[1 - near][across])
        if under is None or z < under[0]:
            under = (z, slope, point)
    if under is None:
        return members
    width = cross_section(stud.profile).width_m
    inward = 1.0 if outer < inner else -1.0
    at = tuple(outer + inward * width / 2 if i == across else c for i, c in enumerate(under[2]))
    head = under[0] - under[1] * width / 2
    out.append(replace(stud, child_key=f"corner-toe-{'lo' if low_side else 'hi'}",
                       category="corner", p0=at, p1=at, z0_m=top, z1_m=head, length_m=head - top))
    return tuple(out)


def _rake_gables(model: ResolvedModel, roof: ResolvedRoof) -> list:
    """(bearing end, framed gable walls on it, is the rake flush) at an I-joist roof's ends."""
    from typehaus.resolve.framing.solver import frames_as_members, structure_layer

    spec, element = roof_structure_framing(model, roof), model.plan.by_tag(roof.tag)
    bearing = roof_bearing_footprint(model, roof)
    if spec is None or spec.roof_frame == "truss" or bearing is None \
            or not isinstance(element, Roof) \
            or cross_section(spec.member).shape != "i_joist":
        return []
    along = 0 if roof.ridge_direction == "x" else 1
    out = []
    for name, pick in zip(("west", "east") if along == 0 else ("south", "north"), (min, max),
                          strict=True):
        end = pick(p[along] for p in bearing)
        walls = [w for w in model.walls
                 if all(abs(p[along] - end) < _TOUCH_M for p in w.axis)
                 and w.top_z0_m is not None and w.top_z1_m is not None
                 and abs(w.top_z0_m - roof_height_at(roof, w.axis[0])) < _ON_DECK_M
                 and abs(w.top_z1_m - roof_height_at(roof, w.axis[1])) < _ON_DECK_M
                 and frames_as_members(structure_layer(model.plan, w.assembly))]
        if walls:
            out.append((end, walls, edge_overhang_m(element, name) <= _FLUSH_RAKE_TOLERANCE_M))
    return out


def _band(wall: ResolvedWall, axis: int) -> tuple[float, float]:
    faces = [p[axis] for layer in wall.layers if layer.function == "structure"
             for p in layer.polygon]
    return min(faces), max(faces)


def _on_deck(roof: ResolvedRoof, plate: FramedMember) -> bool:
    """Is this the top course, its upper edge in the deck plane at both ends?"""
    return all(abs(z - roof_height_at(roof, p)) < _ON_DECK_M
               for z, p in ((plate.z1_m, plate.p0), (plate.z1_end_m, plate.p1)))


def bay_faces(rafters, ridge_ax: int, gables) -> list[tuple[float, float]]:
    """What bounds the bays along the ridge, as (near face, far face), in order."""
    faces = [(g.lo, g.hi) for g in gables]
    for rafter in rafters:
        half = cross_section(rafter.profile).width_m / 2.0
        faces.append((rafter.p0[ridge_ax] - half, rafter.p0[ridge_ax] + half))
    return sorted(faces)


def edge_strips_m(model: ResolvedModel, roof: ResolvedRoof) -> dict[str, float]:
    """Gable wall -> the width of deck it carries: half the end bay, and all past it."""
    along = 0 if roof.ridge_direction == "x" else 1
    edge = [p[along] for p in roof.footprint]
    rafters = [m for m in roof.members if m.category == "rafter"]
    out: dict[str, float] = {}
    for gable in gable_edges(model, roof) if rafters else ():
        faces = bay_faces(rafters, along, ())
        width = ((gable.hi + faces[0][0]) / 2 - min(edge)
                 if abs(gable.end - faces[0][0]) < abs(gable.end - faces[-1][1])
                 else max(edge) - (gable.lo + faces[-1][1]) / 2)
        out.update(dict.fromkeys(gable.walls, width))
    return out


def edge_overhang_m(element: Roof, edge: str) -> float:
    """The overhang the plan states at one compass edge of a roof."""
    stated = {name.lower(): value.meters for name, value in element.edge_overhangs}
    default = element.overhang.meters if element.overhang is not None else 0.0
    return stated.get(edge, default)


def _joined(runs: list[tuple[float, float]]) -> tuple[tuple[float, float], ...]:
    out: list[tuple[float, float]] = []
    for a, b in sorted(runs):
        if out and a <= out[-1][1] + _POST_M:  # a post up through the plates is no break
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return tuple(out)
