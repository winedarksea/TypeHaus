"""Project a resolved model onto compact review elements: diff identity + a plan footprint.

``diff.ifc_adapter.baseline_elems`` supplies the reconciliation vocabulary (walls, openings,
placeables, device boxes, light runs). Rooms, authored solids (slabs, footings, columns,
plants) and pipe/duct/conduit runs are added here, because a review must see them move even
though an IFC round trip does not. Each element keeps its old plan outline so a viewer can
draw a moved or deleted item where it was; the model itself (~130 MB for catlin) is never
copied.
"""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from shapely.geometry import Point, Polygon
from shapely.prepared import prep

from typehaus.diff.model import DiffElem
from typehaus.resolve.geometry import opening_center, wall_frame
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.room_lookup import axis_ring

_XYZ_DECIMALS = 5
_RING_DECIMALS = 4  # 0.1 mm: far below the diff's 2 cm move tolerance


def project_model(model: ResolvedModel) -> list[dict[str, Any]]:
    """Every reviewable element as a JSON-ready dict (see ``docs/review-baseline-format.md``)."""
    from typehaus.diff.ifc_adapter import baseline_elems

    elems = baseline_elems(model)
    elems += _extra_elems(model, {e.tag for e in elems})
    shapes = _shapes_by_tag(model)
    rooms = _RoomIndex(model)
    out = []
    for elem in elems:
        uid, ring, line = shapes.get(elem.tag, (None, None, None))
        footprint = _footprint(elem, ring, line)
        out.append({
            "uid": uid, "tag": elem.tag, "ifc_class": elem.ifc_class, "storey": elem.storey,
            "room": (elem.tag if elem.ifc_class == "IfcSpace"
                     else rooms.owner(elem.storey, elem.centroid[:2])),
            "global_id": elem.global_id,
            "centroid": [round(v, _XYZ_DECIMALS) for v in elem.centroid],
            "bbox": [round(v, _XYZ_DECIMALS) for v in elem.bbox],
            "axis_dir": [round(v, _XYZ_DECIMALS) for v in elem.axis_dir],
            "attrs": dict(elem.attrs),
            "footprint": footprint,
        })
    out.sort(key=lambda item: item["tag"])
    return out


def diff_elem(item: dict[str, Any]) -> DiffElem:
    """A stored review element back onto the matcher's vocabulary."""
    return DiffElem(
        global_id=item["global_id"], tag=item["tag"], ifc_class=item["ifc_class"],
        storey=item["storey"], centroid=tuple(item["centroid"]), bbox=tuple(item["bbox"]),
        axis_dir=tuple(item["axis_dir"]), attrs=dict(item["attrs"]))


def _extra_elems(model: ResolvedModel, seen: set[str]) -> list[DiffElem]:
    extras: list[DiffElem] = []
    for room in model.rooms:
        extras.append(_planar(room.uid, room.tag, "IfcSpace", room.storey, room.clear_face,
                              0.0, 0.0, {"occupancy": room.occupancy,
                                         "floor_finish": room.floor_finish or "",
                                         "area_m2": f"{room.area_m2:.2f}"}))
    for kind, runs in (("pipe", model.pipe_runs), ("duct", model.ducts),
                       ("conduit", model.conduits)):
        for run in runs:
            extras.append(_planar(run.uid, run.tag, f"run:{kind}", run.storey, run.path,
                                  0.0, 0.0, _run_attrs(run)))
    # Authored solids only: a derived piece (connector, trim, plate) follows its host, and
    # listing thousands of them would bury the authored change that moved them.
    by_tag: dict[str, list] = defaultdict(list)
    for solid in model.solids:
        if solid.tag not in seen and model.plan.by_tag(solid.tag) is not None:
            by_tag[solid.tag].append(solid)
    for tag, pieces in by_tag.items():
        source = model.plan.by_tag(tag)
        points = [point for piece in pieces for point in piece.outline]
        extras.append(_planar(source.uid, tag, f"solid:{pieces[0].category}",
                              pieces[0].storey, points, min(p.z0_m for p in pieces),
                              max(p.z1_m for p in pieces),
                              {"assembly": pieces[0].assembly or ""}))
    return [e for e in extras if e.tag not in seen]


def _planar(uid: str, tag: str, ifc_class: str, storey: str, points, z0: float, z1: float,
            attrs: dict[str, str]) -> DiffElem:
    from typehaus.diff.ifc_bounds import point_bounds

    centroid, bbox = point_bounds([(float(x), float(y)) for x, y in points], z0, z1)
    return DiffElem(global_id=uid, tag=tag, ifc_class=ifc_class, storey=storey,
                    centroid=centroid, bbox=bbox, axis_dir=(0.0, 0.0), attrs=attrs)


def _run_attrs(run) -> dict[str, str]:
    attrs = {"system": str(getattr(run, "system", ""))}
    for name in ("diameter_m", "width_m", "depth_m", "trade_size_m"):
        value = getattr(run, name, None)
        if value:
            attrs[name] = f"{value:.4f}"
    return attrs


def _shapes_by_tag(model: ResolvedModel) -> dict[str, tuple[str, Any, Any]]:
    """tag -> (uid, closed ring | None, polyline | None) in plan."""
    shapes: dict[str, tuple[str, Any, Any]] = {}
    wall_rects = {}
    for wall in model.walls:
        rect = _wall_rect(wall)
        wall_rects[wall.tag] = rect
        shapes[wall.tag] = (wall.uid, rect and rect[0], None)
    for opening in model.openings:
        host = model.wall(opening.host_wall)
        ring = _opening_ring(host, opening, wall_rects.get(opening.host_wall))
        shapes[opening.tag] = (opening.uid, ring, None)
    for item in model.canvas_objects:
        shapes[item.tag] = (item.uid, item.footprint or None, None)
    for box in model.device_boxes:
        shapes[f"{box.device_tag}-BOX"] = (box.uid, box.footprint or None, None)
    for run in model.light_runs:
        shapes[run.tag] = (run.uid, None, run.path)
    for runs in (model.pipe_runs, model.ducts, model.conduits):
        for run in runs:
            shapes[run.tag] = (run.uid, None, run.path)
    for room in model.rooms:
        shapes[room.tag] = (room.uid, room.clear_face, None)
    for solid in model.solids:
        source = model.plan.by_tag(solid.tag)
        if source is not None and solid.tag not in shapes:
            shapes[solid.tag] = (source.uid, solid.outline, None)
    return shapes


def _wall_rect(wall):
    """(ring, tangent-extent, normal-extent) of the wall body in its own frame, or None."""
    origin, tangent, normal, length = wall_frame(wall)
    points = [p for layer in wall.layers if not layer.coating for p in layer.polygon]
    if length <= 1e-9 or not points:
        return None
    along = [(p[0] - origin[0]) * tangent[0] + (p[1] - origin[1]) * tangent[1] for p in points]
    across = [(p[0] - origin[0]) * normal[0] + (p[1] - origin[1]) * normal[1] for p in points]
    lo, hi = min(across), max(across)
    return (_frame_ring(origin, tangent, normal, min(along), max(along), lo, hi), (lo, hi))


def _opening_ring(host, opening, rect):
    if host is None or rect is None:
        return None
    center = opening_center(host, opening)
    if center is None:
        return None
    _origin, tangent, normal, _length = wall_frame(host)
    lo, hi = rect[1]
    half = opening.width_m / 2
    return _frame_ring(center, tangent, normal, -half, half, lo, hi)


def _frame_ring(origin, tangent, normal, a0: float, a1: float, n0: float, n1: float):
    return [(origin[0] + a * tangent[0] + n * normal[0], origin[1] + a * tangent[1] + n * normal[1])
            for a, n in ((a0, n0), (a1, n0), (a1, n1), (a0, n1))]


def _footprint(elem: DiffElem, ring, line) -> dict[str, Any]:
    points = list(ring or line or ())
    if points:
        xs, ys = [p[0] for p in points], [p[1] for p in points]
        bbox = [min(xs), min(ys), max(xs), max(ys)]
    else:
        (cx, cy, _cz), (dx, dy, _dz) = elem.centroid, elem.bbox
        bbox = [cx - dx / 2, cy - dy / 2, cx + dx / 2, cy + dy / 2]
    return {"bbox": _round_list(bbox),
            "ring": [_round_list(p) for p in ring] if ring else None,
            "line": [_round_list(p) for p in line] if line else None}


def _round_list(values) -> list[float]:
    return [round(float(v), _RING_DECIMALS) for v in values]


class _RoomIndex:
    """Which room owns a plan point, per storey (``room_lookup.room_owning``'s rule, prepared)."""

    def __init__(self, model: ResolvedModel) -> None:
        self._by_storey: dict[str, list[tuple[str, Any]]] = defaultdict(list)
        for room in model.rooms:
            ring = axis_ring(room)
            if len(ring) >= 3:
                self._by_storey[room.storey].append((room.tag, prep(Polygon(ring))))

    def owner(self, storey: str, xy) -> str | None:
        point = Point(xy[0], xy[1])
        return next((tag for tag, poly in self._by_storey.get(storey, ())
                     if poly.covers(point)), None)
