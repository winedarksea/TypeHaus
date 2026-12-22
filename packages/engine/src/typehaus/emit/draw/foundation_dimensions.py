"""S-100's dimension strings: outside wall faces and strip centerlines, pads, the overall."""

from __future__ import annotations

from shapely.geometry import Point

from typehaus.emit.draw.foundation_geometry import concrete_polygon, foundation_runs, structures
from typehaus.emit.draw.foundation_marks import (
    bearing_solids,
    cast_columns,
    foundation_marks,
    foundation_walls,
)
from typehaus.emit.draw.foundation_views import Part
from typehaus.emit.draw.structural_common import outline_center
from typehaus.emit.draw.structural_dimensions import Tier
from typehaus.resolve.model import ResolvedModel

_JOG_M = 0.9


def foundation_tiers(model: ResolvedModel, part: Part) -> list[Tier | None]:
    """Inner to outer: pads, columns and strip ends; wall faces; overall. Every string starts
    at the same southwest wall face."""
    boxes = [shape.bounds for shape in structures(model)
             if part.holds((shape.bounds[1] + shape.bounds[3]) / 2.0)]
    if not boxes:
        return []
    faces_x = [v for box in boxes for v in (box[0], box[2])]
    faces_y = [v for box in boxes for v in (box[1], box[3])]
    ends = (min(faces_x), max(faces_x)), (min(faces_y), max(faces_y))
    if part.beyond is not None:  # tie the part to the nearest wall across the match line
        faces_y.append(max((shape.bounds[3] for shape in structures(model)
                            if shape.bounds[3] < part.lo), default=min(faces_y)))
    _add_corners(model, part, faces_x, faces_y)
    marks = foundation_marks(model)
    free_x, free_y = _free_ends(model, part)
    strip_x, strip_y = [], []
    points_x, points_y = [], []
    for run in foundation_runs(model, marks):
        if run.is_wall or not part.holds(run.at(0.5)[1]):
            continue
        (strip_y if run.along == 0 else strip_x).append(run.start[1 - run.along])
        if run.parts[0].startswith("F"):  # a strip's ends are formed
            (points_x if run.along == 0 else points_y).extend(
                (run.start[run.along], run.end[run.along]))
    pads = [outline_center(s.outline) for s in bearing_solids(model) if s.category == "pad"]
    walls = {w.tag for w in foundation_walls(model)}
    columns = [post.position.xy_m for post in cast_columns(model) if post.supported_by in walls]
    for x, y in (*pads, *columns):
        if part.holds(y):
            points_x.append(x)
            points_y.append(y)
    inside_x = [x for x in points_x if ends[0][0] < x < ends[0][1]]
    inside_y = [y for y in points_y if ends[1][0] < y < ends[1][1] or part.beyond is not None]
    base_y = min(faces_y)
    return [Tier("PADS, COLUMNS, STRIPS", (*ends[0], *inside_x) if inside_x else (),
                 (base_y, ends[1][1], *inside_y) if inside_y else ()),
            Tier("OUTSIDE FACE OF WALLS", (*faces_x, *strip_x, *free_x),
                 (*faces_y, *strip_y, *free_y)),
            Tier("OVERALL", ends[0], ends[1] if part.beyond is None else ())]


def _add_corners(model: ResolvedModel, part: Part, xs: list[float], ys: list[float]) -> None:
    """The jogs of each structure's outline a wall's length or more from any face already there."""
    for shape in structures(model):
        if not part.holds((shape.bounds[1] + shape.bounds[3]) / 2.0):
            continue
        for axis, faces in enumerate((xs, ys)):
            middle = (shape.bounds[axis] + shape.bounds[axis + 2]) / 2.0
            for at in sorted({round(p[axis], 4) for p in shape.exterior.coords},
                             key=lambda v: -abs(v - middle)):
                if all(abs(at - face) > _JOG_M for face in faces):
                    faces.append(at)


def _free_ends(model: ResolvedModel, part: Part) -> tuple[list[float], list[float]]:
    """Where a wall stops on its own, beside a door the foundation breaks for."""
    walls = [w for w in foundation_walls(model) if part.holds((w.axis[0][1] + w.axis[1][1]) / 2)]
    out: tuple[list[float], list[float]] = ([], [])
    for wall in walls:
        others = [concrete_polygon(w) for w in walls if w.tag != wall.tag]
        along = 0 if abs(wall.axis[1][0] - wall.axis[0][0]) > abs(
            wall.axis[1][1] - wall.axis[0][1]) else 1
        for end in wall.axis:
            if all(other.distance(Point(end)) > 0.3 for other in others):
                out[along].append(end[along])
    return out
