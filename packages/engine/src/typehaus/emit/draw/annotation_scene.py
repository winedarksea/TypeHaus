"""Apply scale-aware annotation requests to immutable drawing scenes."""

from __future__ import annotations

import math

from typehaus.emit.draw._shared import _dimension_label
from typehaus.emit.draw.annotate import DODGE_GAP_PT, model_in_per_pt, text_extent
from typehaus.emit.draw.annotation_ladders import resolve_ladders
from typehaus.emit.draw.annotation_layout import (
    AnnotationRequest,
    Bounds,
    BoxObstacle,
    Candidate,
    SegmentObstacle,
    Viewport,
    annotation_polygon,
    resolve_annotations,
)
from typehaus.emit.draw.annotation_layout_config import HARD_OBSTACLE_CLEARANCE_PT
from typehaus.emit.draw.scene import (
    ArchDimension,
    Frame,
    Leader,
    NamedPoint,
    Polyline,
    Scene,
    Symbol,
    Text,
)


def _model_viewport(frame: Frame) -> Viewport:
    width = frame.viewport[2] * 12.0 / frame.scale
    height = frame.viewport[3] * 12.0 / frame.scale
    cx, cy = frame.center
    return Viewport((cx - width / 2.0, cy - height / 2.0,
                     cx + width / 2.0, cy + height / 2.0))


def _obstacles(scene: Scene, request_uids: set[str], frame: Frame,
               ) -> tuple[SegmentObstacle | BoxObstacle, ...]:
    out: list[SegmentObstacle | BoxObstacle] = []
    table_bounds = []
    for node in scene.nodes:
        if getattr(node, "uid", None) in request_uids:
            continue
        if isinstance(node, Polyline):
            points = list(node.points)
            if node.closed and points:
                points.append(points[0])
            out.extend(SegmentObstacle(start, end, HARD_OBSTACLE_CLEARANCE_PT,
                                       hard=node.lineweight >= 0.35)
                       for start, end in zip(points, points[1:], strict=False))
        elif isinstance(node, Symbol) and node.params.get("avoid_pt"):
            # Opt-in: a marker a tag must not print over (``params["avoid_pt"]`` = its size).
            half = node.params["avoid_pt"] / 2.0 * model_in_per_pt(frame.scale)
            x, y = node.insert
            out.append(BoxObstacle((x - half, y - half, x + half, y + half), True))
        elif isinstance(node, ArchDimension):
            out.append(SegmentObstacle(node.p0, node.p1, HARD_OBSTACLE_CLEARANCE_PT, True))
            line, figure = _dimension_ink(node, frame.scale)
            out += [SegmentObstacle(*line, HARD_OBSTACLE_CLEARANCE_PT, True),
                    BoxObstacle(figure, True)]
        elif isinstance(node, Text) and node.space == "model":
            height_pt = node.height_pt or node.height / (12.0 / frame.scale / 72.0)
            bounds = annotation_polygon(Candidate(node.anchor, node.align, node.rotation),
                                        node.content, height_pt, frame.scale).bounds
            obstacle = BoxObstacle(tuple(float(value) for value in bounds), True)
            out.append(obstacle)
            if node.layer == "C-ANNO-TABL":
                table_bounds.append(bounds)
    if table_bounds:
        out.append(BoxObstacle((min(item[0] for item in table_bounds),
                                min(item[1] for item in table_bounds),
                                max(item[2] for item in table_bounds),
                                max(item[3] for item in table_bounds)), True))
    return tuple(out)


def _dimension_ink(node: ArchDimension, scale: float,
                   ) -> tuple[tuple[tuple[float, float], tuple[float, float]], Bounds]:
    """The dimension line where it prints, and the box of its figure above or left of it."""
    per_pt = model_in_per_pt(scale)
    (x0, y0), (x1, y1) = node.p0, node.p1
    label = node.text or _dimension_label(math.hypot(x1 - x0, y1 - y0))
    width, height = (v * per_pt for v in text_extent(label, node.height_pt))
    gap = DODGE_GAP_PT * per_pt
    if abs(x1 - x0) >= abs(y1 - y0):
        y, middle = y0 + node.offset, (x0 + x1) / 2.0 + node.text_along
        return ((x0, y), (x1, y)), (middle - width / 2, y, middle + width / 2, y + gap + height)
    x, middle = x0 + node.offset, (y0 + y1) / 2.0 + node.text_along
    return ((x, y0), (x, y1)), (x - gap - height, middle - width / 2, x, middle + width / 2)


def resolve_scene_annotations(scene: Scene, frame: Frame) -> Scene:
    """Resolve requests once at the chosen sheet scale and replace their seed text nodes."""
    from typehaus.emit.draw.annotation_layout_detail import DetailLayoutRequest, layout_detail

    scene = resolve_ladders(scene, _model_viewport(frame), frame.scale)
    scene = _resolve_points(scene, frame)
    if any(isinstance(item, DetailLayoutRequest) for item in scene.annotation_requests):
        scene = layout_detail(scene, frame)
    return scene


def _resolve_points(scene: Scene, frame: Frame) -> Scene:
    requests = tuple(item for item in scene.annotation_requests
                     if isinstance(item, AnnotationRequest))
    if not requests:
        return scene
    request_uids = {item.uid for item in requests if item.uid is not None}
    result = resolve_annotations(requests, _model_viewport(frame),
                                 _obstacles(scene, request_uids, frame), frame.scale)
    placements = {item.request.uid: item for item in result.placements
                  if item.request.uid is not None}
    nodes = []
    for node in scene.nodes:
        uid = getattr(node, "uid", None)
        placed = placements.get(uid)
        if placed is None:
            nodes.append(node)
            continue
        request, candidate = placed.request, placed.candidate
        if candidate.leader and request.target is not None:
            nodes.append(Leader(anchor=NamedPoint(xy=request.target, name=request.key),
                                at=candidate.at, to=request.target, text=request.text,
                                height_pt=request.height_pt, layer=request.layer, uid=request.uid))
        else:
            nodes.append(Text(anchor=candidate.at, content=request.text,
                              height_pt=request.height_pt, rotation=candidate.rotation,
                              layer=request.layer, align=candidate.align, uid=request.uid))
    return scene.model_copy(update={"nodes": tuple(nodes), "frame": frame,
                                    "annotation_diagnostics": scene.annotation_diagnostics
                                    + result.diagnostics})
