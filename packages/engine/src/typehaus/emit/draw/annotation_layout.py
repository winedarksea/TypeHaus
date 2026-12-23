"""Deterministic, printed-space placement for annotations on framed drawings.

The solver intentionally stays small: callers supply a bounded set of meaningful candidate
positions and this module chooses among them.  That preserves association with the feature
being described while still providing collision avoidance, viewport containment, leaders,
and explicit diagnostics when a crowded drawing has no clean answer.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from shapely.geometry import LineString, Point, Polygon
from shapely.geometry import box as shapely_box
from shapely.strtree import STRtree

from typehaus.emit.draw.annotate import model_in_per_pt, text_extent
from typehaus.emit.draw.annotation_layout_config import (
    COLUMN_MARGIN_PT,
    COLUMN_PITCH_PT,
    COLUMN_SEARCH_STEPS,
    COLUMN_WIDTH_ALLOWANCE,
    LABEL_CLEARANCE_PT,
)
from typehaus.emit.draw.typography import TEXT_PT

Pt = tuple[float, float]
Bounds = tuple[float, float, float, float]


@dataclass(frozen=True)
class Candidate:
    at: Pt
    align: str = "left"
    rotation: float = 0.0
    leader: bool = False
    paper_offset: Pt = (0.0, 0.0)


@dataclass(frozen=True)
class AnnotationRequest:
    key: str
    text: str
    target: Pt | None
    candidates: tuple[Candidate, ...]
    height_pt: float = TEXT_PT
    priority: int = 0
    required: bool = True
    layer: str = "A-ANNO-TEXT"
    uid: str | None = None
    avoid_obstacles: bool = True
    clear_leaders: bool = False  #: no leader may run through its words, nor its leader others
    side_column: bool = True  #: whether it may be led to a column at the drawing's side
    #: ``(width, height)`` points for a block that is not lettering (a key bubble).
    extent_pt: tuple[float, float] | None = None


@dataclass(frozen=True)
class SegmentObstacle:
    start: Pt
    end: Pt
    clearance_pt: float = 0.0
    hard: bool = True


@dataclass(frozen=True)
class BoxObstacle:
    bounds: Bounds
    hard: bool = True


@dataclass(frozen=True)
class Viewport:
    bounds: Bounds


@dataclass(frozen=True)
class Placement:
    request: AnnotationRequest
    candidate: Candidate
    polygon: tuple[Pt, ...]
    box: Bounds


@dataclass(frozen=True)
class LayoutDiagnostic:
    key: str
    reason: str
    conflicts: tuple[str, ...] = ()
    text: str = ""
    box: Bounds | None = None


@dataclass(frozen=True)
class LayoutResult:
    placements: tuple[Placement, ...]
    diagnostics: tuple[LayoutDiagnostic, ...]


def annotation_polygon(candidate: Candidate, text: str, height_pt: float,
                       scale: float | None,
                       extent_pt: tuple[float, float] | None = None) -> Polygon:
    """Rotation-aware model-space polygon occupied by one rendered text block."""
    per_pt = model_in_per_pt(scale)
    width_pt, height_block_pt = extent_pt or text_extent(text, height_pt)
    width, height = width_pt * per_pt, height_block_pt * per_pt
    if candidate.align == "right":
        x0 = -width
    elif candidate.align == "center":
        x0 = -width / 2.0
    else:
        x0 = 0.0
    local = ((x0, -height / 2.0), (x0 + width, -height / 2.0),
             (x0 + width, height / 2.0), (x0, height / 2.0))
    angle = math.radians(candidate.rotation)
    cosine, sine = math.cos(angle), math.sin(angle)
    ax, ay = candidate.at
    return Polygon(tuple((ax + x * cosine - y * sine, ay + x * sine + y * cosine)
                         for x, y in local))


def _at_scale(candidate: Candidate, scale: float | None) -> Candidate:
    per_pt = model_in_per_pt(scale)
    return Candidate(at=(candidate.at[0] + candidate.paper_offset[0] * per_pt,
                         candidate.at[1] + candidate.paper_offset[1] * per_pt),
                     align=candidate.align, rotation=candidate.rotation,
                     leader=candidate.leader)


def point_candidates(target: Pt, *, offset_pt: float, scale: float | None,
                     preferred: Pt | None = None) -> tuple[Candidate, ...]:
    """Eight nearby positions in stable reading order, optionally led by ``preferred``."""
    offset = offset_pt * model_in_per_pt(scale)
    x, y = target
    out = []
    if preferred is not None:
        out.append(Candidate(preferred, "left" if preferred[0] >= x else "right"))
    out.extend((
        Candidate((x + offset, y + offset), "left"),
        Candidate((x + offset, y), "left"),
        Candidate((x + offset, y - offset), "left"),
        Candidate((x - offset, y + offset), "right"),
        Candidate((x - offset, y), "right"),
        Candidate((x - offset, y - offset), "right"),
        Candidate((x, y + offset), "center"),
        Candidate((x, y - offset), "center"),
    ))
    return tuple(dict.fromkeys(out))


def line_candidates(start: Pt, end: Pt, *, offset_pt: float, scale: float | None,
                    outward: int = 1) -> tuple[Candidate, ...]:
    """Positions along a line at three stations and on either normal side."""
    dx, dy = end[0] - start[0], end[1] - start[1]
    run = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / run, dx / run
    angle = math.degrees(math.atan2(dy, dx))
    if angle > 90.0 or angle <= -90.0:
        angle += 180.0
    offset = offset_pt * model_in_per_pt(scale)
    out = []
    for side in (outward, -outward):
        for fraction in (0.5, 0.3, 0.7):
            point = (start[0] + dx * fraction + nx * offset * side,
                     start[1] + dy * fraction + ny * offset * side)
            out.append(Candidate(point, "center", angle))
    return tuple(out)


def _overlap(a: Bounds, b: Bounds) -> bool:
    """Closed bounding boxes touch: necessary for any two shapes to intersect."""
    return a[0] <= b[2] and b[0] <= a[2] and a[1] <= b[3] and b[1] <= a[3]


def resolve_annotations(requests: tuple[AnnotationRequest, ...] | list[AnnotationRequest],
                        viewport: Viewport,
                        obstacles: tuple[SegmentObstacle | BoxObstacle, ...] = (),
                        scale: float | None = None) -> LayoutResult:
    """Choose one candidate per request and report every unavoidable collision.

    The ordering and every tie break are stable.  Required labels are always retained; if
    none of their candidates is clean, the least harmful candidate is selected and named in
    ``diagnostics`` instead of silently hiding or shrinking the annotation.
    """
    per_pt = model_in_per_pt(scale)
    viewport_shape = shapely_box(*viewport.bounds)
    obstacle_shapes = tuple((
        LineString((item.start, item.end)).buffer(
            (item.clearance_pt + LABEL_CLEARANCE_PT) * per_pt)
        if isinstance(item, SegmentObstacle) else shapely_box(*item.bounds), item)
        for item in obstacles)
    obstacle_index = STRtree([shape for shape, _ in obstacle_shapes])
    placed: list[Placement] = []
    # Each placed label's shapes, built once; bounds decide most pairs before GEOS does.
    labels: list[tuple[str, Polygon, Bounds]] = []
    leaders: list[tuple[LineString, Bounds]] = []  # side-column/leadered labels only
    inked: list[tuple[Polygon, Bounds, LineString | None, Bounds | None]] = []
    vx0, vy0, vx1, vy1 = viewport.bounds
    diagnostics: list[LayoutDiagnostic] = []
    targets = [item.target for item in requests if item.target is not None]
    target_x0 = min((item[0] for item in targets), default=viewport.bounds[0])
    target_x1 = max((item[0] for item in targets), default=viewport.bounds[2])

    ordered = sorted(requests, key=lambda item: (-item.priority, item.key))
    for request in ordered:
        candidates = list(request.candidates)
        # Point annotations may fall back to a leadered side column.  The column positions
        # are derived from the final viewport, so ledger and ARCH D resolve independently.
        if (request.side_column and request.target is not None
                and any(item.leader for item in candidates)):
            x0, y0, x1, y1 = viewport.bounds
            margin = COLUMN_MARGIN_PT * per_pt
            pitch = COLUMN_PITCH_PT * per_pt
            width = (text_extent(request.text, request.height_pt)[0]
                     * per_pt * COLUMN_WIDTH_ALLOWANCE)
            left_anchor = max(x0 + margin + width, target_x0 - margin)
            right_anchor = min(x1 - margin - width, target_x1 + margin)
            target_y = min(max(request.target[1], y0 + margin), y1 - margin)
            for step in range(COLUMN_SEARCH_STEPS + 1):
                signed_steps = (0,) if step == 0 else (step, -step)
                for signed_step in signed_steps:
                    y = min(max(target_y + signed_step * pitch, y0 + margin), y1 - margin)
                    candidates.extend((Candidate((left_anchor, y), "right", leader=True),
                                       Candidate((right_anchor, y), "left", leader=True)))
        if not candidates:
            diagnostics.append(LayoutDiagnostic(request.key, "no candidates",
                                                text=request.text))
            candidates.append(Candidate(request.target or viewport_shape.centroid.coords[0]))
        best = None
        near = (Point(request.target).buffer(1e-3)  # a leader's own marker does not count
                if request.clear_leaders and request.target is not None else None)
        for index, candidate in enumerate(candidates):
            candidate = _at_scale(candidate, scale)
            # Leader writers align lettering away from its target. Reserve exactly that
            # block, including vertical leaders, whose text is left-aligned, not centered.
            if candidate.leader and request.target is not None:
                candidate = Candidate(candidate.at,
                                      "right" if candidate.at[0] < request.target[0] else "left",
                                      leader=True)
            polygon = annotation_polygon(candidate, request.text, request.height_pt, scale,
                                         request.extent_pt)
            bounds = polygon.bounds
            bx0, by0, bx1, by1 = bounds
            # Only a label not wholly inside the viewport can have area outside it.
            outside = (not (bx0 >= vx0 and by0 >= vy0 and bx1 <= vx1 and by1 <= vy1)
                       and bool(polygon.difference(viewport_shape).area))
            label_conflicts = tuple(
                key for key, other, box in labels
                if _overlap(bounds, box) and polygon.intersects(other))
            # ``struck`` only adds to these two, so a candidate already behind them loses.
            if best is not None and (outside, len(label_conflicts)) > best[0][:2]:
                continue
            leader = (LineString((request.target, candidate.at))
                      if candidate.leader and request.target != candidate.at else None)
            reach = leader.bounds if leader is not None else None
            struck = sum(  # a leader through words, this one's or a placed one's
                (reach is not None and _overlap(reach, words_box) and leader.intersects(words))
                or (theirs is not None and _overlap(theirs_box, bounds)
                    and theirs.intersects(polygon))
                for words, words_box, theirs, theirs_box in inked
            ) if request.clear_leaders else 0
            if near is not None and leader is not None:
                struck += sum(isinstance(obstacle_shapes[i][1], BoxObstacle)
                              and not obstacle_shapes[i][0].intersects(near) for i in
                              obstacle_index.query(leader, predicate="intersects"))
            if best is not None and (outside, len(label_conflicts) + struck) > best[0][:2]:
                continue
            leader_crossings = sum(
                1 for other, box in leaders
                if _overlap(reach, box) and leader.crosses(other)
            ) if leader is not None else 0
            intersecting = (obstacle_index.query(polygon, predicate="intersects")
                            if request.avoid_obstacles else ())
            hard = sum(obstacle_shapes[i][1].hard for i in intersecting)
            soft = len(intersecting) - hard
            distance = math.dist(candidate.at, request.target) if request.target else 0.0
            score = (outside, len(label_conflicts) + struck, hard, leader_crossings,
                     soft, distance, index)
            if best is None or score < best[0]:
                best = (score, candidate, polygon, label_conflicts)
        score, candidate, polygon, conflicts = best
        placement = Placement(request, candidate,
                              tuple((float(x), float(y)) for x, y in polygon.exterior.coords[:-1]),
                              tuple(float(value) for value in polygon.bounds))
        placed.append(placement)
        outline = Polygon(placement.polygon)
        labels.append((request.key, outline, outline.bounds))
        at, to = candidate.at, request.target
        if candidate.leader and to is not None:
            line = LineString((to, at))
            leaders.append((line, line.bounds))
        words = polygon.buffer(LABEL_CLEARANCE_PT * per_pt)
        theirs = (LineString((to, at))
                  if candidate.leader and to is not None and to != at else None)
        inked.append((words, words.bounds, theirs,
                      theirs.bounds if theirs is not None else None))
        reasons = []
        if score[0]:
            reasons.append("outside viewport")
        if score[1]:
            reasons.append("label overlap")
        if score[2]:
            reasons.append("hard-obstacle overlap")
        if reasons:
            conflict_names = list(conflicts)
            if score[2]:
                conflict_names.append("hard obstacle")
            diagnostics.append(LayoutDiagnostic(request.key, ", ".join(reasons),
                                                tuple(conflict_names), request.text,
                                                placement.box))

    original_order = {request.key: index for index, request in enumerate(requests)}
    placed.sort(key=lambda item: original_order[item.request.key])
    return LayoutResult(tuple(placed), tuple(diagnostics))
