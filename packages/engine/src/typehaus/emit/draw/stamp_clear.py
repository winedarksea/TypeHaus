"""Slide a drawing on its sheet, at its own scale, clear of the review-stamp space."""

from __future__ import annotations

import math

from typehaus.emit.draw.annotate import text_extent
from typehaus.emit.draw.scene import (
    ArchDimension,
    Frame,
    Hatch,
    IRNode,
    Leader,
    Polyline,
    Scene,
    Symbol,
    Text,
)
from typehaus.emit.draw.scene_bounds import _LEADER_TEXT_H, _leader_align
from typehaus.emit.draw.sheet_geometry import Rect

_STEP_IN = 0.25          #: spacing of the positions tried, paper inches
_SYMBOL_IN = 0.10        #: least half-width a marker symbol is given, paper inches
_EDGE_TOL_IN = 0.30       #: a label estimated this far past the viewport still counts as in it


def clear_of(scene: Scene, frame: Frame, keep: Rect) -> tuple[Frame, bool]:
    """``frame`` recentred so nothing in ``scene`` enters ``keep`` (paper inches).

    The nearest position wins, and what fitted the viewport still fits it. A closed outline
    counts as solid first, so the stamp lands beside the building; if no such position exists
    only the ink counts, which lets the space sit inside a lot line. ``False`` when even that
    fails: the frame comes back unmoved, for the caller to report.
    """
    from shapely import STRtree, box

    vx, vy, vw, vh = frame.viewport
    view = box(vx, vy, vx + vw, vy + vh)
    target = box(*keep)
    if not view.intersects(target):
        return frame, True
    for solid in (True, False):
        shapes = [shape for node in scene.nodes
                  for shape in _shapes(node, frame, solid) if shape.intersects(view)]
        tree = STRtree(shapes)
        if not len(tree.query(target, predicate="intersects")):
            return frame, True
        # Ghost work already cut by the viewport does not limit the slide.
        room = view.buffer(_EDGE_TOL_IN)
        inside = [shape.bounds for shape in shapes if room.covers(shape)]
        if not inside:
            continue
        west = min(b[0] for b in inside) - vx
        south = min(b[1] for b in inside) - vy
        east = vx + vw - max(b[2] for b in inside)
        north = vy + vh - max(b[3] for b in inside)
        for dx, dy in _shifts(west, east, south, north):
            moved = box(keep[0] - dx, keep[1] - dy, keep[2] - dx, keep[3] - dy)
            if not len(tree.query(moved, predicate="intersects")):
                per = 12.0 / frame.scale
                center = (frame.center[0] - dx * per, frame.center[1] - dy * per)
                return frame.model_copy(update={"center": center}), True
    return frame, False


def _shifts(west: float, east: float, south: float, north: float) -> list[tuple[float, float]]:
    def steps(low: float, high: float) -> list[float]:
        low, high = min(0.0, -low), max(0.0, high)
        count = math.floor
        grid = [i * _STEP_IN for i in range(-count(-low / _STEP_IN), count(high / _STEP_IN) + 1)]
        return sorted({low, high, *grid})

    pairs = [(dx, dy) for dx in steps(west, east) for dy in steps(south, north)]
    return sorted(pairs, key=lambda d: (round(math.hypot(*d), 6), d))


def _shapes(node: IRNode, frame: Frame, solid: bool) -> list:
    """What ``node`` inks, as shapely geometry in paper inches."""
    from shapely import LineString, Polygon, box

    if getattr(node, "space", "model") != "model":
        return []
    per = frame.scale / 12.0
    ox = frame.viewport[0] + frame.viewport[2] / 2.0 - frame.center[0] * per
    oy = frame.viewport[1] + frame.viewport[3] / 2.0 - frame.center[1] * per

    def at(point) -> tuple[float, float]:
        return ox + point[0] * per, oy + point[1] * per

    def lettering(text: str, anchor, align: str, pt: float, rotation: float = 0.0,
                  above: bool = False):
        width, height = (value / 72.0 for value in text_extent(text, pt))
        x0 = {"left": 0.0, "center": -width / 2.0, "right": -width}[align]
        y0 = 0.0 if above else -height / 2.0
        a, (x, y) = math.radians(rotation), at(anchor)
        corners = [(x0, y0), (x0 + width, y0), (x0 + width, y0 + height), (x0, y0 + height)]
        return Polygon([(x + u * math.cos(a) - v * math.sin(a),
                         y + u * math.sin(a) + v * math.cos(a)) for u, v in corners])

    def size_pt(height_pt: float | None, height: float) -> float:
        return height_pt if height_pt is not None else height * per * 72.0

    if isinstance(node, Hatch):
        return [Polygon([at(p) for p in node.boundary])] if len(node.boundary) > 2 else []
    if isinstance(node, Polyline):
        points = [at(p) for p in node.points]
        if node.closed and len(points) > 2:
            return [Polygon(points) if solid else LineString([*points, points[0]])]
        return [LineString(points)] if len(points) > 1 else []
    if isinstance(node, Text):
        return [lettering(node.content, node.anchor, node.align,
                          size_pt(node.height_pt, node.height), node.rotation)]
    if isinstance(node, Leader):
        return [LineString([at(node.at), at(node.to)]),
                lettering(node.text, node.at, _leader_align(node),
                          size_pt(node.height_pt, node.height or _LEADER_TEXT_H))]
    if isinstance(node, ArchDimension):
        (x0, y0), (x1, y1) = node.p0, node.p1
        label = node.text or "00'-00 0/0\""
        if abs(x1 - x0) >= abs(y1 - y0):
            y = y0 + node.offset
            line, mid, turn = [(x0, y), (x1, y)], ((x0 + x1) / 2 + node.text_along, y), 0.0
        else:
            x = x0 + node.offset
            line, mid, turn = [(x, y0), (x, y1)], (x, (y0 + y1) / 2 + node.text_along), 90.0
        return [LineString([at(p) for p in line]),
                lettering(label, mid, "center", node.height_pt, turn, above=True)]
    if isinstance(node, Symbol):
        half = max((node.params.get("width_in", node.scale) or node.scale) * per, _SYMBOL_IN)
        x, y = at(node.insert)
        return [box(x - half, y - half, x + half, y + half)]
    return []
