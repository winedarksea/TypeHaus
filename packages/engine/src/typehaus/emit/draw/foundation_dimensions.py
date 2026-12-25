"""S-100's dimension strings: pads, columns and strips; outside wall faces; the overall.

A string shows no gap too short to set out: a face beside a pad's center, or across a narrow
joint from another foundation, is left to the string that gives it on its own.
"""

from __future__ import annotations

from shapely.geometry import Point

from typehaus.emit.draw.foundation_geometry import foundation_runs, narrow_joints, structures
from typehaus.emit.draw.foundation_marks import bearing_solids, cast_columns, foundation_marks
from typehaus.emit.draw.foundation_views import Part
from typehaus.emit.draw.structural_common import outline_center
from typehaus.emit.draw.structural_dimensions import Tier, outside_words
from typehaus.emit.draw.typography import and_list
from typehaus.quantities import M_PER_IN
from typehaus.resolve.foundation_walls import concrete_polygon, foundation_walls
from typehaus.resolve.model import ResolvedModel

_JOG_M = 0.9
_BESIDE_M = 6.0 * M_PER_IN   #: a wall face this near a pad's center is not on the pads' string


def foundation_tiers(model: ResolvedModel, part: Part) -> list[Tier | None]:
    """Inner to outer: pads, columns and strips; wall faces; overall. A string starts at
    the southwest wall face or, past a match line, at the tie point."""
    boxes = [shape.bounds for shape in structures(model)
             if part.holds((shape.bounds[1] + shape.bounds[3]) / 2.0)]
    if not boxes:
        return []
    faces_x = [v for box in boxes for v in (box[0], box[2])]
    joined = {round(joint.near_y, 4) for joint in narrow_joints(model)}
    faces_y = [v for box in boxes for v in (box[1], box[3]) if round(v, 4) not in joined]
    ends = (min(faces_x), max(faces_x)), (min(faces_y), max(faces_y))
    if part.beyond is not None:  # tie the part to the nearest wall across the match line
        faces_y.append(part.tie[1] if part.tie is not None else min(faces_y))
    if part.tie is not None:
        faces_x.append(part.tie[0])
    _add_corners(model, part, faces_x, faces_y)
    marks = foundation_marks(model)
    free_x, free_y = _free_ends(model, part)
    points_x, points_y = [], []
    for run in foundation_runs(model, marks):
        if run.is_wall or not part.holds(run.at(0.5)[1]):
            continue
        (points_y if run.along == 0 else points_x).append(run.start[1 - run.along])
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
    tie_x = part.tie[0] if part.tie is not None and part.beyond is not None else None
    held = [w for w in foundation_walls(model) if part.holds((w.axis[0][1] + w.axis[1][1]) / 2)]
    face = outside_words(model, held, 0, ends[0]), outside_words(model, held, 1, ends[1])
    return [Tier("PADS", _from_faces(ends[0], inside_x, tie_x),
                 (base_y, ends[1][1], *inside_y) if inside_y else (),
                 (_kinds(model, part),) * 2),
            Tier("WALLS", (*faces_x, *free_x), (*faces_y, *free_y),
                 (f"OUTSIDE OF\n{face[0]}", f"OUTSIDE OF\n{face[1]}")),
            Tier("OVERALL", ends[0], ends[1] if part.beyond is None else (),
                 (f"OVERALL, OUTSIDE\nOF {face[0]}", f"OVERALL, OUTSIDE\nOF {face[1]}"))]


def _kinds(model: ResolvedModel, part: Part) -> str:
    """What the inner string runs to: ``CENTERS OF PADS AND STRIPS, ENDS OF STRIPS``."""
    runs = [run for run in foundation_runs(model, foundation_marks(model))
            if not run.is_wall and part.holds(run.at(0.5)[1])]
    walls = {w.tag for w in foundation_walls(model)}
    kinds = [name for name, there in (
        ("PADS", any(s.category == "pad" and part.holds(outline_center(s.outline)[1])
                     for s in bearing_solids(model))),
        ("COLUMNS", any(p.supported_by in walls and part.holds(p.position.xy_m[1])
                        for p in cast_columns(model))),
        ("STRIPS", bool(runs))) if there] or ["STRIPS"]
    ends = any(run.parts[0].startswith("F") for run in runs)
    if kinds == ["STRIPS"]:
        return "CENTERS AND ENDS\nOF STRIPS" if ends else "CENTERS\nOF STRIPS"
    text = and_list(kinds, "AND")
    words = f"CENTERS OF {text}" + (", ENDS OF STRIPS" if ends else "")
    middle = min((i for i, c in enumerate(words) if c == " "),
                 key=lambda i: abs(2 * i - len(words)))
    return f"{words[:middle]}\n{words[middle + 1:]}"


def _from_faces(ends: tuple[float, float], inside: list[float],
                tie: float | None) -> tuple[float, ...]:
    """``inside`` set out from the first face and closed on the last, less a face too near a
    center to dimension from; the string then starts at the tie point."""
    if not inside:
        return ()
    first, last = (min(abs(end - at) for at in inside) >= _BESIDE_M for end in ends)
    start = ends[0] if first or tie is None else tie
    return (start, *inside, *((ends[1],) if last else ()))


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
