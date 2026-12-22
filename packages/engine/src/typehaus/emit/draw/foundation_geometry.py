"""Plan geometry S-100 reads twice: concrete outlines, the structures they form, wall runs."""

from __future__ import annotations

from dataclasses import dataclass, replace

from shapely.geometry import Point, Polygon
from shapely.geometry.base import BaseGeometry

from typehaus.emit.draw.foundation_marks import (
    FoundationMarks,
    bearing_solids,
    foundation_walls,
    grade_beams,
)
from typehaus.emit.draw.structural_common import outline_bbox
from typehaus.resolve.model import ResolvedModel, ResolvedWall
from typehaus.resolve.overlay import union_all

Pt = tuple[float, float]
_JOIN_M = 0.05  #: two outlines this close are one pour


def concrete_polygon(wall: ResolvedWall) -> BaseGeometry:
    """The wall's STRUCTURE layers in plan: what the forms hold, or the block."""
    rings = [layer.polygon for layer in wall.layers
             if layer.function == "structure" and not layer.is_cavity and len(layer.polygon) > 2]
    if not rings:
        rings = [layer.polygon for layer in wall.layers if len(layer.polygon) > 2]
    return union_all([Polygon(ring) for ring in rings])


def polygons(shape: BaseGeometry) -> list[Polygon]:
    return [part for part in getattr(shape, "geoms", (shape,))
            if isinstance(part, Polygon) and not part.is_empty]


def merged(shapes: list[BaseGeometry]) -> list[Polygon]:
    """The outlines of ``shapes`` with the joints between touching ones gone."""
    return polygons(union_all([s.buffer(_JOIN_M, join_style="mitre") for s in shapes])
                    .buffer(-_JOIN_M, join_style="mitre").simplify(1e-3)) if shapes else []


def structures(model: ResolvedModel) -> list[Polygon]:
    """One polygon per connected set of foundation walls: a house, a garage, a court."""
    return merged([concrete_polygon(wall) for wall in foundation_walls(model)])


def structure_box(boxes: list[Polygon], at: Pt) -> tuple[float, float, float, float] | None:
    """The bounds of the smallest structure round ``at``, or of the one nearest it."""
    if not boxes:
        return None
    def rank(shape: Polygon) -> tuple[float, float]:
        x0, y0, x1, y1 = shape.bounds
        gap = max(x0 - at[0], at[0] - x1, y0 - at[1], at[1] - y1, 0.0)
        return round(gap, 3), (x1 - x0) * (y1 - y0)
    return min(boxes, key=rank).bounds


@dataclass(frozen=True)
class Run:
    """A straight length of foundation carrying one set of marks."""

    parts: tuple[str, ...]
    start: Pt
    end: Pt
    half_width: float
    is_wall: bool

    @property
    def along(self) -> int:
        return 0 if abs(self.end[0] - self.start[0]) >= abs(self.end[1] - self.start[1]) else 1

    def at(self, share: float) -> Pt:
        return (self.start[0] + (self.end[0] - self.start[0]) * share,
                self.start[1] + (self.end[1] - self.start[1]) * share)

    @property
    def length(self) -> float:
        return Point(self.start).distance(Point(self.end))


def _box_run(parts, outline, is_wall: bool, axis: tuple[Pt, Pt] | None = None) -> Run:
    x0, y0, x1, y1 = outline_bbox(outline)
    along = 0 if (abs(axis[1][0] - axis[0][0]) >= abs(axis[1][1] - axis[0][1]) if axis
                  else x1 - x0 >= y1 - y0) else 1
    if along == 0:
        y = axis[0][1] if axis and y0 < axis[0][1] < y1 else (y0 + y1) / 2.0
        return Run(parts, (x0, y), (x1, y), (y1 - y0) / 2.0, is_wall)
    x = axis[0][0] if axis and x0 < axis[0][0] < x1 else (x0 + x1) / 2.0
    return Run(parts, (x, y0), (x, y1), (x1 - x0) / 2.0, is_wall)


def foundation_runs(model: ResolvedModel, marks: FoundationMarks) -> list[Run]:
    """Every wall, strip and grade beam as runs of one ``FW / F / B`` set of marks."""
    beds = {bed.host: marks.bed[bed.tag] for bed in model.footing_beddings}
    walls = {wall.tag: wall for wall in model.walls}
    runs: list[Run] = []
    footed: set[str] = set()
    for solid in bearing_solids(model):
        if solid.category != "footing":
            continue
        under = getattr(model.plan.by_tag(solid.tag), "under", None) or ""
        wall = walls.get(under)
        footed.add(under)
        parts = (marks.wall.get(under), marks.footing[solid.tag], beds.get(solid.tag))
        runs.append(_box_run(tuple(p for p in parts if p), solid.outline, under in marks.wall,
                             wall.axis if wall is not None else None))
    for wall in foundation_walls(model):
        if wall.tag not in footed:
            shape = concrete_polygon(wall)
            parts = (marks.wall[wall.tag], beds.get(wall.tag))
            runs.append(_box_run(tuple(p for p in parts if p),
                                 list(polygons(shape.envelope)[0].exterior.coords), True,
                                 wall.axis))
    for beam in grade_beams(model):
        parts = (marks.beam[beam.tag], beds.get(beam.tag))
        runs.append(_box_run(tuple(p for p in parts if p), beam.outline, False))
    return _joined(runs)


def _joined(runs: list[Run]) -> list[Run]:
    out: list[Run] = []
    for run in sorted(runs, key=lambda r: (r.parts, r.along, round(r.start[1 - r.along], 2),
                                           r.start[r.along])):
        last = out[-1] if out else None
        if (last is not None and last.parts == run.parts and last.along == run.along
                and abs(last.start[1 - run.along] - run.start[1 - run.along]) < _JOIN_M
                and run.start[run.along] - last.end[run.along] < _JOIN_M * 4):
            out[-1] = replace(last, end=run.end,
                              half_width=max(last.half_width, run.half_width))
        else:
            out.append(run)
    return out
