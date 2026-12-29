"""Where a beam bears along its own length, and the spans between.

One derivation from the authored beam, its ``bearing_refs`` and the resolved walls, read by the
framer (studs under a beam's landing), ``structural.point_load_on_plate`` and
``structural.floor_beam_span``. Stations are metres along the beam from its start node. Runs
at framing time, before beams are solids.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from shapely.geometry import Polygon

from typehaus.model.floors import FloorOpening, FloorSystem
from typehaus.model.structure import Beam, Post
from typehaus.resolve.floor_openings import edge_setbacks
from typehaus.resolve.framing.profiles import cross_section, post_outline

_IN = 0.0254
_JOIN_M = 1.0 * _IN  # bearings this close are one support
_TOUCH_M = 0.25 * _IN
_PLY_M = 1.5 * _IN  # the least a trimmer ply is thick
_MIN_SPAN_M = 12.0 * _IN  # shorter is a gap between two walls, not a span


@dataclass(frozen=True)
class BeamBearing:
    """One support: ``lo``..``hi`` of the beam lies on ``refs``."""

    refs: tuple[str, ...]
    lo: float
    hi: float
    kind: str  # "wall" | "post" | "beam" | "trimmer" (hung in an opening's trimmer pack)

    @property
    def length_m(self) -> float:
        return self.hi - self.lo


@dataclass(frozen=True)
class BeamSpan:
    left: BeamBearing
    right: BeamBearing
    #: Centres of bearing; a lap longer than the beam's depth counts one depth of it.
    lo: float
    hi: float

    @property
    def length_m(self) -> float:
        return self.hi - self.lo


class BeamLine:
    """A beam's axis, section and supports."""

    def __init__(self, plan, model, beam: Beam, top_z: float) -> None:
        self.beam = beam
        self.section = cross_section(beam.size)
        nodes = [plan.by_tag(n) for n in (beam.start_node, beam.end_node)]
        points = [getattr(n, "position", None) for n in nodes]
        self.ok = None not in points and points[0].xy_m != points[1].xy_m
        if not self.ok:
            return
        (x0, y0), (x1, y1) = (p.xy_m for p in points)
        self.axis = ((x0, y0), (x1, y1))
        self.length_m = math.hypot(x1 - x0, y1 - y0)
        self.direction = ((x1 - x0) / self.length_m, (y1 - y0) / self.length_m)
        self.top_z = top_z
        self.soffit_z = self.top_z - self.section.depth_m
        self.bearings = self._bearings(plan, model)

    def station(self, point) -> float:
        (x0, y0), (dx, dy) = self.axis[0], self.direction
        return (point[0] - x0) * dx + (point[1] - y0) * dy

    def point(self, station: float) -> tuple[float, float]:
        (x0, y0), (dx, dy) = self.axis[0], self.direction
        return x0 + dx * station, y0 + dy * station

    def ring(self, lo: float, hi: float) -> tuple[tuple[float, float], ...]:
        """The beam's plan rectangle between two stations."""
        dx, dy = self.direction
        half = self.section.width_m / 2
        (ax, ay), (bx, by) = self.point(lo), self.point(hi)
        return ((ax - dy * half, ay + dx * half), (bx - dy * half, by + dx * half),
                (bx + dy * half, by - dx * half), (ax + dy * half, ay - dx * half))

    def _bearings(self, plan, model) -> tuple[BeamBearing, ...]:
        body = Polygon(self.ring(0.0, self.length_m))
        walls = {wall.tag: wall for wall in model.walls}
        found: list[BeamBearing] = []
        for ref in self.beam.bearing_refs:
            wall, element = walls.get(ref), plan.by_tag(ref)
            if wall is not None:
                kind, rings = "wall", [structure_ring(wall)]
            elif isinstance(element, Post):
                kind = "post"
                rings = [post_outline(element.position.xy_m, cross_section(element.size))]
            elif isinstance(element, Beam) and element.tag != self.beam.tag:
                kind, rings = "beam", [_beam_ring(plan, element)]
            elif isinstance(element, FloorOpening):
                kind, rings = "trimmer", _trimmer_rings(plan, element)
            else:
                continue
            for ring in rings:
                if len(ring) < 3:
                    continue
                land = body.buffer(_TOUCH_M).intersection(Polygon(ring))
                for part in getattr(land, "geoms", [land]):
                    if part.is_empty or part.area <= 0.0:
                        continue
                    s = [self.station(p) for p in part.exterior.coords]
                    found.append(BeamBearing((ref,), max(0.0, min(s)),
                                             min(self.length_m, max(s)), kind))
        merged: list[BeamBearing] = []
        for item in sorted(found, key=lambda b: b.lo):
            if merged and item.lo - merged[-1].hi <= _JOIN_M:
                last = merged[-1]
                merged[-1] = BeamBearing(
                    tuple(dict.fromkeys((*last.refs, *item.refs))), last.lo,
                    max(last.hi, item.hi), last.kind if last.kind == item.kind else "wall")
            else:
                merged.append(item)
        return tuple(merged)

    def spans(self) -> tuple[BeamSpan, ...]:
        """Support to support. A beam lying on its bearings throughout has none."""
        depth = self.section.depth_m
        return tuple(
            BeamSpan(a, b, a.hi - min(a.length_m, depth) / 2, b.lo + min(b.length_m, depth) / 2)
            for a, b in zip(self.bearings, self.bearings[1:], strict=False)
            if b.lo - a.hi > _MIN_SPAN_M)

    def landings(self) -> tuple[tuple[BeamBearing, float, float], ...]:
        """(support, lo, hi) of each stretch a span delivers its reaction on: the support, or
        the depth of it nearest the span."""
        depth = self.section.depth_m
        out: dict[tuple[float, float], tuple[BeamBearing, float, float]] = {}
        for span in self.spans():
            for b, lo, hi in ((span.left, span.left.hi - min(span.left.length_m, depth),
                               span.left.hi),
                              (span.right, span.right.lo,
                               span.right.lo + min(span.right.length_m, depth))):
                out[(lo, hi)] = (b, lo, hi)
        return tuple(out.values())


def structure_ring(wall) -> tuple:
    """A wall's structure layer in plan (its studs' band, or its pour)."""
    layer = next((la for la in wall.layers if la.function == "structure"), None)
    return tuple(layer.polygon) if layer is not None and layer.polygon else ()


def _beam_ring(plan, beam: Beam) -> tuple:
    nodes = [plan.by_tag(n) for n in (beam.start_node, beam.end_node)]
    if any(getattr(n, "position", None) is None for n in nodes):
        return ()
    (x0, y0), (x1, y1) = (n.position.xy_m for n in nodes)
    run = math.hypot(x1 - x0, y1 - y0) or 1.0
    half = cross_section(beam.size).width_m / 2
    nx, ny = -(y1 - y0) / run * half, (x1 - x0) / run * half
    return ((x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny))


def _trimmer_rings(plan, opening: FloorOpening) -> list[tuple]:
    """The first ply outside each framed edge (behind any lining) along the joists: the pack
    is framed after this runs."""
    floor = next((e for e in plan.all_elements() if isinstance(e, FloorSystem)
                  and e.joists is not None and opening.tag in e.openings), None)
    if floor is None:
        return []
    along = 0 if floor.joists.direction == "x" else 1
    points = [p.xy_m for p in opening.outline]
    (a0, a1), (b0, b1) = ((min(p[i] for p in points), max(p[i] for p in points))
                          for i in (along, 1 - along))
    backs = edge_setbacks(plan.library, opening)
    b0 -= backs["south" if along == 0 else "west"]
    b1 += backs["north" if along == 0 else "east"]
    rings = []
    for lo, hi in ((b0 - _PLY_M, b0), (b1, b1 + _PLY_M)):
        ring = ((a0, lo), (a1, lo), (a1, hi), (a0, hi))
        rings.append(ring if along == 0 else tuple((y, x) for x, y in ring))
    return rings


def beam_lines(plan, model) -> tuple[BeamLine, ...]:
    """Every level beam with a readable axis; a ledger (bolted flat to a wall) is none."""
    from typehaus.resolve.envelope import _bearing_stack_drops

    drops = _bearing_stack_drops(model)[0]
    lines = []
    for storey in plan.storeys:
        for e in plan.storey_elements(storey.tag):
            if isinstance(e, Beam) and e.ledger_on is None and not e.top_rise_end:
                top_z = (e.top_elevation.meters if e.top_elevation is not None
                         else storey.elevation.meters - drops.get(e.tag, 0.0))
                if (line := BeamLine(plan, model, e, top_z)).ok:
                    lines.append(line)
    return tuple(lines)
