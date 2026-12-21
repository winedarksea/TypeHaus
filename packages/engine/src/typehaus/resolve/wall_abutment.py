"""Where a lower roof dies into a taller wall's outboard face (decision #174).

An attached garage's gable stands against the house wall. Two things follow, both read off
resolved geometry, never authored:

* **Junctions.** The stretch of a roof edge lying on a wall's sheathing face becomes a
  ``sidewall`` line (a rake, or any edge the slope runs along) or a ``headwall`` (the high
  edge of a slope) on ``ResolvedRoof.junctions``, one piece per plane and wall, so step and
  apron flashing follow as at a dormer. ``eave_end`` marks a sidewall whose low end is the
  roof's own eave edge while the wall runs on past it: the one place R903.2.1 wants a kickout.
* **The bare face.** Between the walls that stand against it and under that roof, the taller
  wall is inside the attached building: its cladding and the hollow behind it are cut to the
  strip above the roofing (:func:`cut_abutted_cladding`), before any siding trim is laid.

``apply_abutment_junctions`` runs after the wall tops are final, the cut in the geometry
stage. A dormer keeps its own path (``roof_intersection``).
"""

from __future__ import annotations

from dataclasses import dataclass, replace

from shapely.geometry import LineString, Polygon

from typehaus.resolve.floor_tilt import DeckPlane
from typehaus.resolve.geometry import wall_frame
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.overlay import intersection
from typehaus.resolve.roof_planes import RoofJunction

_IN = 0.0254
_SKIN = ("cladding", "airgap")  # outboard of the WRB: what an attached building displaces
_ON_FACE_M = 2.0 * _IN  # a roof edge this near the sheathing face dies into it
_MIN_RUN_M = 6.0 * _IN
_EPS = 1e-6
CUT_NAME = "abut"


@dataclass(frozen=True)
class WallAbutment:
    """One wall's face covered by an attached building, in stations from its axis start."""

    wall: str
    roof: str
    s0: float
    s1: float


def _outboard(wall):
    """``(sheathing-face offset, outward sign)`` off the axis, or None on an unclad wall."""
    origin, _t, normal, run = wall_frame(wall)
    if run <= 0.0:
        return None

    def offsets(layer):
        return [(x - origin[0]) * normal[0] + (y - origin[1]) * normal[1]
                for x, y in layer.polygon]

    skin = [ly for ly in wall.layers if ly.function == "cladding" and len(ly.polygon) >= 3]
    body = [ly for ly in wall.layers if ly.function not in (*_SKIN, "furring")
            and not ly.coating and not ly.is_cavity and len(ly.polygon) >= 3]
    if not skin or not body:
        return None
    face = [v for ly in body for v in offsets(ly)]
    clad = offsets(skin[-1])
    if sum(clad) / len(clad) > sum(face) / len(face):
        return max(face), 1.0
    return min(face), -1.0


def _abutting_edge(roof, wall):
    """``(s0, s1)`` stations of the roof edge lying on ``wall``'s sheathing face, or None."""
    found = _outboard(wall)
    if found is None or len(roof.footprint) < 3:
        return None
    offset, sign = found
    origin, tangent, normal, run = wall_frame(wall)
    local = [((x - origin[0]) * tangent[0] + (y - origin[1]) * tangent[1],
              ((x - origin[0]) * normal[0] + (y - origin[1]) * normal[1] - offset) * sign)
             for x, y in roof.footprint]
    near = min(v for _s, v in local)
    edge = [s for s, v in local if v - near < _IN]
    if abs(near) > _ON_FACE_M or len(edge) < 2 or max(v for _s, v in local) < _MIN_RUN_M:
        return None
    s0, s1 = max(0.0, min(edge)), min(run, max(edge))
    return (s0, s1) if s1 - s0 > _MIN_RUN_M else None


def _at(wall, station: float) -> tuple[float, float]:
    origin, tangent, _n, _run = wall_frame(wall)
    return origin[0] + tangent[0] * station, origin[1] + tangent[1] * station


def _plane_spans(roof, wall, s0: float, s1: float):
    """``(plane, a, b)`` stations of each roof plane along the wall between ``s0`` and ``s1``.

    The planes are read a hair inside the roof, on the axis shifted onto its edge."""
    origin, tangent, normal, _run = wall_frame(wall)
    offset, sign = _outboard(wall)
    shift = offset + sign * (_ON_FACE_M + _IN)
    line = LineString([(origin[0] + tangent[0] * s + normal[0] * shift,
                        origin[1] + tangent[1] * s + normal[1] * shift) for s in (s0, s1)])
    for plane in roof.planes:
        piece = intersection(line, Polygon(plane.outline))
        for part in getattr(piece, "geoms", [piece]):
            if isinstance(part, LineString) and part.length > _EPS:
                along = [(x - origin[0]) * tangent[0] + (y - origin[1]) * tangent[1]
                         for x, y in part.coords]
                yield plane, min(along), max(along)


def _line_z(plane, wall, station: float) -> float:
    origin, tangent, normal, _run = wall_frame(wall)
    offset, _sign = _outboard(wall)
    x, y = _at(wall, station)
    return plane.z_at(x + normal[0] * offset, y + normal[1] * offset)


def _between(plane, wall, a: float, b: float, low: float, high: float):
    """The part of ``[a, b]`` where the plane stands between ``low`` and ``high``."""
    za, zb = _line_z(plane, wall, a), _line_z(plane, wall, b)
    if abs(zb - za) < _EPS:
        return (a, b) if low < za < high else None

    def station(z: float) -> float:
        return a + (b - a) * min(max((z - za) / (zb - za), 0.0), 1.0)

    lo, hi = sorted((station(low), station(high)))
    return (lo, hi) if hi - lo > _EPS else None


def _candidates(model: ResolvedModel):
    """``(roof index, roof, wall, s0, s1)`` for every lower roof edge on a taller clad wall."""
    from typehaus.resolve.roof_intersection import deck_walls, dormers

    skip = {d.roof for d in dormers(model.plan)}
    on_deck = deck_walls(model.plan)
    for index, roof in enumerate(model.roofs):
        if roof.tag in skip or not roof.planes:
            continue
        element = model.plan.by_tag(roof.tag)
        carries = set(getattr(element, "bearing_refs", ()) or ())
        for wall in model.walls:
            if wall.tag in carries or wall.tag in on_deck:
                continue
            span = _abutting_edge(roof, wall)
            if span is not None:
                yield index, roof, wall, *span


def apply_abutment_junctions(model: ResolvedModel) -> None:
    """Give each abutting roof its sidewall and headwall lines; record the covered faces."""
    lines: dict[int, list[RoofJunction]] = {}
    covered: list[WallAbutment] = []
    for index, roof, wall, s0, s1 in _candidates(model):
        _o, tangent, normal, _run = wall_frame(wall)
        offset, sign = _outboard(wall)
        top = max(wall.z1_m, wall.top_z0_m or wall.z1_m, wall.top_z1_m or wall.z1_m)
        found = []
        for plane, a, b in _plane_spans(roof, wall, s0, s1):
            part = _between(plane, wall, a, b, wall.z0_m, top)
            if part is None:
                continue
            fall = -(plane.equation[0] * normal[0] + plane.equation[1] * normal[1]) * sign
            along = plane.equation[0] * tangent[0] + plane.equation[1] * tangent[1]
            if abs(along) < _EPS and fall < _EPS:
                continue  # an eave draining at the wall is a gutter's business, not a flashing's
            ends = []
            for s in part:
                x, y = _at(wall, s)
                ends.append((x + normal[0] * offset, y + normal[1] * offset,
                             _line_z(plane, wall, s)))
            kind = "headwall" if abs(along) < _EPS else "sidewall"
            low = min(ends, key=lambda p: p[2])
            found.append(RoofJunction(kind, ends[0], ends[1], None, wall=wall.tag,
                                      eave_end=kind == "sidewall" and _is_eave_end(
                                          roof, wall, low, part)))
        lines.setdefault(index, []).extend(found)
        inside = _attached_span(model, roof, wall)
        if inside is not None:
            covered.append(WallAbutment(wall.tag, roof.tag, *inside))
    for index, found in lines.items():
        roof = model.roofs[index]
        model.roofs[index] = replace(roof, junctions=roof.junctions + tuple(found))
    model.wall_abutments = covered


def _is_eave_end(roof, wall, low, part) -> bool:
    """The line's low end is the roof's eave edge, with wall still beyond it."""
    origin, tangent, _normal, run = wall_frame(wall)
    s = (low[0] - origin[0]) * tangent[0] + (low[1] - origin[1]) * tangent[1]
    beyond = s if abs(s - min(part)) < abs(s - max(part)) else run - s
    return abs(low[2] - roof.eave_z_m) <= _IN and beyond > _MIN_RUN_M


def _attached_span(model: ResolvedModel, roof, wall):
    """Stations between the outer sheathing faces of the walls carrying ``roof`` that stand
    against ``wall``: the face inside the attached building. None for a free canopy."""
    element = model.plan.by_tag(roof.tag)
    origin, tangent, normal, run = wall_frame(wall)
    offset, sign = _outboard(wall)
    spans = []
    for tag in getattr(element, "bearing_refs", ()) or ():
        bearing = model.wall(tag)
        if bearing is None:
            continue
        body = [p for ly in bearing.layers if ly.function not in (*_SKIN, "furring")
                and not ly.coating for p in ly.polygon]
        reach = [((x - origin[0]) * normal[0] + (y - origin[1]) * normal[1] - offset) * sign
                 for x, y in body]
        if reach and -_ON_FACE_M <= min(reach) <= _ON_FACE_M:
            along = [(x - origin[0]) * tangent[0] + (y - origin[1]) * tangent[1]
                     for x, y in body]
            spans.append((min(along), max(along)))
    if len(spans) < 2:
        return None
    lo, hi = min(s[0] for s in spans), max(s[1] for s in spans)
    return (lo, hi) if hi > 0.0 and lo < run else None


def cut_abutted_cladding(model: ResolvedModel) -> None:
    """Cut each covered face's cladding and hollow to the strip above the roofing."""
    from typehaus.resolve.cladding_trim.roof_line import ROOF_LINE_CLEARANCE_IN, roofing_top_at

    faces: dict[str, list] = {}
    for record in model.wall_abutments:
        wall = model.wall(record.wall)
        roof = next(r for r in model.roofs if r.tag == record.roof)
        tops = []
        for plane, a, b in _plane_spans(roof, wall, record.s0, record.s1):
            mid = _at(wall, (a + b) / 2.0)
            lift = (roofing_top_at(model, roof, mid) - plane.z_at(*mid)
                    + ROOF_LINE_CLEARANCE_IN * _IN)
            tops.append((plane, lift, a, b))
        if tops:
            faces.setdefault(wall.tag, []).append((record, tops))
    # One pass per wall, so a second roof on it never re-cuts the first one's pieces.
    for index, wall in enumerate(model.walls):
        if wall.tag not in faces:
            continue
        layers = []
        for layer in wall.layers:
            if layer.function in _SKIN and len(layer.polygon) >= 3:
                layers.extend(_strips(wall, layer, faces[wall.tag]))
            else:
                layers.append(layer)
        model.walls[index] = replace(wall, layers=tuple(layers))


def _unsnapped(point, ring, origin, normal):
    """``point`` back on the ring's own face depth, off the overlay's 1 um grid."""
    here = (point[0] - origin[0]) * normal[0] + (point[1] - origin[1]) * normal[1]
    off = min(((x - origin[0]) * normal[0] + (y - origin[1]) * normal[1] - here
               for x, y in ring), key=abs)
    off = off if abs(off) < 5e-6 else 0.0
    return (point[0] + normal[0] * off, point[1] + normal[1] * off)


def _strips(wall, layer, faces) -> list:
    """``layer`` as the pieces beside its covered ``faces`` and the pieces over their roofs."""
    origin, tangent, normal, run = wall_frame(wall)
    station = [(x - origin[0]) * tangent[0] + (y - origin[1]) * tangent[1]
               for x, y in layer.polygon]
    depth = [(x - origin[0]) * normal[0] + (y - origin[1]) * normal[1]
             for x, y in layer.polygon]
    lo, hi = min(station), max(station)
    z0, z1 = layer.band(wall)
    spans: list[tuple[float, float, DeckPlane | None]] = []
    pitched, done = [], lo
    for record, tops in sorted(faces, key=lambda f: f[0].s0):
        # A corner's mitre reaches past the axis: the covered face takes it whole.
        s0 = lo if record.s0 <= _EPS else record.s0
        s1 = hi if record.s1 >= run - _EPS else record.s1
        if s0 - done > _EPS:
            spans.append((done, s0, None))
        done = max(done, s1)
        pitched.extend((plane, lift, s0 if abs(a - record.s0) < _MIN_RUN_M else a,
                        s1 if abs(b - record.s1) < _MIN_RUN_M else b)
                       for plane, lift, a, b in tops)
    if hi - done > _EPS:
        spans.append((done, hi, None))
    for plane, lift, a, b in pitched:
        za, zb = (plane.z_at(*_at(wall, s)) + lift for s in (a, b))
        if min(za, zb) >= z1 - _EPS:
            continue
        # Stop where the roofing passes the layer's own top, so no piece is a zero-height sliver.
        if za > z1:
            a = b - (b - a) * (z1 - zb) / (za - zb)
            za = z1
        elif zb > z1:
            b = a + (b - a) * (z1 - za) / (zb - za)
            zb = z1
        # Where the roofing dives under the layer's own foot the siding stands full height.
        if min(za, zb) < z0 - _EPS:
            cross = a + (b - a) * min(max((z0 - za) / (zb - za), 0.0), 1.0) if za != zb else b
            if za < zb:
                spans.append((a, cross, None))
                a = cross
            else:
                spans.append((cross, b, None))
                b = cross
            if b - a < _EPS:
                continue
        at = _at(wall, a)
        spans.append((a, b, DeckPlane(origin=at, lift_at_origin_m=plane.z_at(*at) + lift,
                                      gradient=plane.equation[:2])))
    out = []
    whole = Polygon(layer.polygon)
    for n, (a, b, plane) in enumerate(sorted(spans, key=lambda s: s[0])):
        cell = Polygon([(origin[0] + tangent[0] * u + normal[0] * v,
                         origin[1] + tangent[1] * u + normal[1] * v)
                        for u, v in ((a, min(depth) - 1), (b, min(depth) - 1),
                                     (b, max(depth) + 1), (a, max(depth) + 1))])
        piece = intersection(whole, cell)
        if piece.geom_type != "Polygon" or b - a < _EPS:
            continue
        out.append(replace(
            layer, name=f"{layer.name}-{CUT_NAME}-{n}",
            polygon=[_unsnapped(p, layer.polygon, origin, normal)
                     for p in list(piece.exterior.coords)[:-1]],
            source_layer_name=layer.source_layer_name or layer.name, band_spec=None,
            slot=layer.slot or f"service-region:{layer.name}", run_span_m=(a, b),
            z0_m=None if abs(z0 - wall.z0_m) < _EPS else z0,
            z1_m=None if abs(z1 - wall.z1_m) < _EPS else z1, bottom_plane=plane))
    return out
