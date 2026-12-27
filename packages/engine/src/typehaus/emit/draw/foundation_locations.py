"""S-100's setting-out table: every strip, pad, column, wall run, sump, area drain and slab
that no wall face gives, east and north from the outside southwest corner of its foundation."""

from __future__ import annotations

from collections.abc import Iterable

from shapely.geometry import Polygon

from typehaus.emit.draw.foundation_geometry import (
    Pt,
    Run,
    foundation_runs,
    origin_structures,
    structure_box,
    structures,
)
from typehaus.emit.draw.foundation_marks import FoundationMarks, bearing_solids, cast_columns
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.structural_dimensions import core_words
from typehaus.emit.draw.typography import made_ft_in_m
from typehaus.resolve.foundation_walls import concrete_polygon, foundation_walls
from typehaus.resolve.ground_slabs import slabs_on_grade
from typehaus.resolve.model import ResolvedModel, ResolvedSolid, ResolvedWall

_FLUSH_M = 0.02   #: collinear walls, and a change of wall where two meet
Box = tuple[float, float, float, float]
Span = tuple[float, float]  #: both the same where a center is given
Item = tuple[str, str, Span, Span]  #: mark, what, east, north


def locations_schedule(model: ResolvedModel, marks: FoundationMarks) -> ScheduleTable:
    boxes = origin_structures(model)
    found: dict[tuple, list[tuple]] = {}
    for mark, what, xs, ys in _items(model, marks):
        box = structure_box(boxes, ((xs[0] + xs[1]) / 2.0, (ys[0] + ys[1]) / 2.0))
        if box is None:
            continue
        row = (mark, what, offset_words(xs, box[0], "west"), offset_words(ys, box[1], "south"))
        rows = found.setdefault(box, [])
        if row not in rows:
            rows.append(row)
    rows: list = []
    for box in sorted(found, key=lambda b: ((b[0] - b[2]) * (b[3] - b[1]), b)):
        if len(found) > 1:
            rows.append(f"From the corner of {marks.wall[_corner_wall(model, box).tag]}")
        rows += found[box]
    corner = corner_words(model, [(box[0], box[1]) for box in found])
    return ScheduleTable(
        title="FOUNDATION LOCATIONS", columns=("MARK", "WHAT", "EAST", "NORTH"),
        rows=tuple(rows),
        notes=(f"From {corner}. One figure is to the center; two are to the ends or edges.",))


def corner_words(model: ResolvedModel, spots: Iterable[Pt]) -> str:
    """Where the east and north of ``spots`` start: concrete, never the foam or form on it."""
    boxes = origin_structures(model)
    cores = {core_words(model, _corner_wall(model, found)).lower() for at in spots
             if (found := structure_box(boxes, at)) is not None} or {"concrete"}
    return f"the outside southwest {' or '.join(sorted(cores))} corner of the foundation"


def _corner_wall(model: ResolvedModel, box) -> ResolvedWall:
    """The wall at a structure's southwest corner."""
    return min(foundation_walls(model), key=lambda w: (
        round(abs(concrete_polygon(w).bounds[0] - box[0])
              + abs(concrete_polygon(w).bounds[1] - box[1]), 3), w.tag))


def _items(model: ResolvedModel, marks: FoundationMarks) -> list[Item]:
    from typehaus.emit.draw.foundation_schedule import slab_use

    out: list[Item] = []
    for run in foundation_runs(model, marks):
        if not run.is_wall:
            what = "Strip footing" if run.parts[0].startswith("F") else "Grade beam"
            out.append((run.parts[0], what, *_run_spans(run)))
    for solid in bearing_solids(model):
        if solid.category == "pad":
            x0, y0, x1, y1 = Polygon(solid.outline).bounds
            x, y = (x0 + x1) / 2.0, (y0 + y1) / 2.0
            out.append((marks.pad[solid.tag], "Pad", (x, x), (y, y)))
    walls = {w.tag for w in foundation_walls(model)}
    for post in cast_columns(model):
        if post.supported_by in walls:
            x, y = post.position.xy_m
            out.append((marks.column[post.tag], "Column on wall", (x, x), (y, y)))
    out += _changes(model, marks)
    boxes = structures(model)  # courts too: a slab inside one is placed by its walls
    for slab in slabs_on_grade(model):
        shape = Polygon(slab.outline)
        if any(shape.representative_point().within(box.envelope) for box in boxes):
            continue
        x0, y0, x1, y1 = shape.bounds
        if (use := slab_use(model, slab)) != "Step":
            out.append((marks.slab[slab.tag], use, (x0, x1), (y0, y1)))
    order = {"Strip footing": 0, "Grade beam": 1, "Pad": 2, "Column on wall": 3, "Wall": 4}
    return sorted(out, key=lambda item: order.get(item[1], 5)) + _drains(model)


def _drains(model: ResolvedModel) -> list[Item]:
    """Sump pits and area drains, marked with the words their callouts use."""
    out: list[Item] = []
    for solid in model.solids:
        if solid.category not in ("sump", "area_drain"):
            continue
        at = Polygon(solid.outline).centroid
        if solid.category == "sump":
            radon = getattr(model.plan.by_tag(solid.tag), "radon_vent", False)
            mark, what = "SUMP", "Pit, radon vent" if radon else "Pit"
        else:
            mark, what = "AREA DRAIN", "Grate"
        out.append((mark, what, (at.x, at.x), (at.y, at.y)))
    return sorted(out, key=lambda item: (item[0], item[2], item[3]))


def _changes(model: ResolvedModel, marks: FoundationMarks) -> list[Item]:
    """The runs of a wall line that changes its mark along the way: a low sill at a door, a
    deeper wall at a stepped footing."""
    lines: dict[tuple[int, float], list[tuple[float, float, str, Span]]] = {}
    for wall in foundation_walls(model):
        x0, y0, x1, y1 = concrete_polygon(wall).bounds
        along = 0 if x1 - x0 >= y1 - y0 else 1
        faces = ((y0, y1), (x0, x1))[along]
        outer = wall.axis[0][1 - along]  # walls of a line share it, whatever they are thick
        lines.setdefault((along, round(outer / _FLUSH_M)), []).append(
            ((x0, y0)[along], (x1, y1)[along], marks.wall[wall.tag], faces))
    out: list[Item] = []
    for (along, _line), spans in lines.items():
        runs: list[list] = []
        for lo, hi, mark, faces in sorted(spans):
            if runs and runs[-1][2] == mark and lo - runs[-1][1] < _FLUSH_M:
                runs[-1][1] = hi
            else:
                runs.append([lo, hi, mark, faces])
        for before, run, after in zip([None, *runs], runs, [*runs[1:], None], strict=False):
            meets = [other for other, gap in (
                (before, run[0] - before[1] if before else 1.0),
                (after, after[0] - run[1] if after else 1.0)) if other and gap < _FLUSH_M]
            if meets:
                span = run[0], run[1]
                out.append((run[2], "Wall", *((span, run[3]) if along == 0
                                              else (run[3], span))))
    return out


def step_station(model: ResolvedModel, lower: ResolvedSolid, upper: ResolvedSolid) -> str:
    """``40'-10" EAST``: where the deeper footing ends, from the corner this table measures from."""
    deep, high = (Polygon(solid.outline).bounds for solid in (lower, upper))
    along = _step_axis(deep, high)
    if along is None:
        return ""
    at = min((deep[along], deep[2 + along]),
             key=lambda end: abs(end - (high[along] + high[2 + along]) / 2.0))
    middle = (deep[0] + deep[2]) / 2.0, (deep[1] + deep[3]) / 2.0
    box = structure_box(origin_structures(model), middle)
    if box is None:
        return ""
    away = at - box[along]
    ahead, behind = (("EAST", "WEST"), ("NORTH", "SOUTH"))[along]
    return f"{made_ft_in_m(abs(away))} {ahead if away > -1e-3 else behind}"


def _step_axis(deep: Box, high: Box) -> int | None:
    """Which way the step runs: 0 east-west, 1 north-south."""
    for axis in (0, 1):  # end to end, or a gap apart
        if min(deep[2 + axis], high[2 + axis]) - max(deep[axis], high[axis]) < _FLUSH_M:
            return axis
    # At a corner the strips overlap, and only one of their centerlines crosses the step.
    for strip, other in ((high, deep), (deep, high)):
        axis = 0 if strip[2] - strip[0] >= strip[3] - strip[1] else 1
        if other[1 - axis] <= (strip[1 - axis] + strip[3 - axis]) / 2.0 <= other[3 - axis]:
            return axis
    return None


def _run_spans(run: Run) -> tuple[Span, Span]:
    ends = run.start[run.along], run.end[run.along]
    at = run.start[1 - run.along]
    return (ends, (at, at)) if run.along == 0 else ((at, at), ends)


def offset_words(span: Span, origin: float, back: str) -> str:
    """``14'-4" to 25'-6"``, or on the far side of the corner ``1'-0" to 4'-2" west``."""
    lo, hi = span[0] - origin, span[1] - origin
    if hi <= 1e-4 and lo < -1e-3:
        lo, hi, tail = -hi, -lo, f" {back}"
    else:
        tail = ""
    if hi - lo < 1e-3:
        return made_ft_in_m(lo) + tail
    first = made_ft_in_m(lo) if lo >= 0 else f"{made_ft_in_m(-lo)} {back}"
    return f"{first} to {made_ft_in_m(hi)}{tail}"
