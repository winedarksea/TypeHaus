"""Roof planes for every roof, and the dormer junctions that cut them (decision #160).

Runs once the roof elevations are final (after the truss heel lift). Every roof takes its
``base_planes``. Then, per ``Dormer``:

* the dormer roof runs on along its ridge to where the ridge meets the host plane (the
  apex), so the valley set reaches its point;
* each dormer plane is clipped to where it stands above the host plane (``z_d >= z_h``,
  one half-plane); its edges on the cut line are the VALLEYS;
* the host plane loses the dormer's enclosure: the clipped dormer planes inside the cheek
  walls' and front wall's outer faces. That hole's edges on the cheek faces are the
  SIDEWALL lines (step flashing) and on the front face the HEADWALL (apron).

Any other two roofs that run through each other are refused (``integrity.roof_crossing``).
"""

from __future__ import annotations

import math
from dataclasses import replace
from itertools import combinations

from shapely.geometry import LineString, Polygon

from typehaus.findings import Finding, Result, Severity, element_error
from typehaus.model.dormer import Dormer
from typehaus.model.enums import RoofForm
from typehaus.resolve.model import ResolvedModel, ResolvedRoof
from typehaus.resolve.overlay import difference, intersection, union_all
from typehaus.resolve.roof_planes import RoofJunction, RoofPlane, base_planes, clip_halfplane

_EPS = 1e-6
_CROSS_M2 = 0.05  # less than this above and below each other is a touch, not a crossing


def dormers(plan) -> list[Dormer]:
    return list(plan.instances_of(Dormer))


def dormer_form_errors(plan, roof) -> list[Finding]:
    """A dormer's roof that is not a gable, refused before anything reads its bearings."""
    return [element_error(
        "integrity.dormer", f"{roof.tag} is a {roof.form.value} roof over {d.tag}: a dormer is "
        "framed as a gable only. Give it form=RoofForm.GABLE, bearing_refs on its two cheek "
        f"walls ({', '.join(d.cheek_walls)}) and a ridge that runs into {d.host_roof}'s slope",
        d.tag) for d in dormers(plan) if d.roof == roof.tag and roof.form is not RoofForm.GABLE]


def deck_walls(plan) -> frozenset[str]:
    """The walls an overframed dormer stands on its host's deck: they stack on no wall."""
    return frozenset(tag for d in dormers(plan) if d.framing == "overframed"
                     for tag in (*d.front_wall, *d.cheek_walls))


def apply_roof_planes(model: ResolvedModel) -> list[Finding]:
    """Give every roof its planes, then cut each dormer into its host."""
    model.roofs = [replace(roof, planes=base_planes(roof)) for roof in model.roofs]
    findings = _crossing_roofs(model)
    for dormer in dormers(model.plan):
        _apply_dormer(model, dormer)
    return findings


def _crossing_roofs(model: ResolvedModel) -> list[Finding]:
    """Two roofs, neither a dormer of the other, whose surfaces pass through each other."""
    joined = {frozenset((d.roof, d.host_roof)) for d in dormers(model.plan)}
    return [Finding(
        severity=Severity.ERROR, check_id="integrity.roof_crossing",
        message=f"roofs {a.tag} and {b.tag} run through each other: only a Dormer joins two "
                "roofs, so no valley is framed, flashed or counted here and both roofs are "
                "drawn whole. Stop one roof at a wall the other stands against, or put one "
                "roof over both parts",
        element_tags=(a.tag, b.tag), result=Result.FAIL)
        for a, b in combinations(model.roofs, 2)
        if frozenset((a.tag, b.tag)) not in joined and _surfaces_cross(a, b)]


def _surfaces_cross(a: ResolvedRoof, b: ResolvedRoof) -> bool:
    """Whether ``a`` stands above ``b`` over part of their overlap and below it over another."""
    above = below = 0.0
    for p in a.planes:
        for q in b.planes:
            shared = intersection(Polygon(p.outline), Polygon(q.outline))
            if shared.geom_type != "Polygon" or shared.area < _EPS:
                continue
            ring = list(shared.exterior.coords)[:-1]
            over = clip_halfplane(
                ring, lambda x, y, p=p, q=q: p.z_at(x, y) - q.z_at(x, y) - _EPS)
            under = clip_halfplane(
                ring, lambda x, y, p=p, q=q: q.z_at(x, y) - p.z_at(x, y) - _EPS)
            above += Polygon(over).area if len(over) > 2 else 0.0
            below += Polygon(under).area if len(under) > 2 else 0.0
    return min(above, below) > _CROSS_M2


def _roof(model: ResolvedModel, tag: str) -> tuple[int, ResolvedRoof] | tuple[None, None]:
    for index, roof in enumerate(model.roofs):
        if roof.tag == tag:
            return index, roof
    return None, None


def _apply_dormer(model: ResolvedModel, dormer: Dormer) -> None:
    hi, host = _roof(model, dormer.host_roof)
    di, roof = _roof(model, dormer.roof)
    fronts = [model.wall(tag) for tag in dormer.front_wall]
    cheeks = [model.wall(tag) for tag in dormer.cheek_walls]
    if host is None or roof is None or not fronts or None in fronts or None in cheeks \
            or len(cheeks) != 2:
        return  # integrity.dormer reports it
    along = 1 if roof.ridge_direction == "y" else 0  # plan axis of the dormer ridge
    xs = [p[0] for p in roof.footprint]
    ys = [p[1] for p in roof.footprint]
    lo_hi = {0: (min(xs), max(xs)), 1: (min(ys), max(ys))}
    span_lo, span_hi = lo_hi[1 - along]
    mid = (span_lo + span_hi) / 2.0
    host_plane = _host_plane(host, fronts[0])
    if host_plane is None:
        return
    a, b, c = host_plane.equation
    slope_along = (a, b)[along]
    if abs(slope_along) < 1e-9:
        return  # the dormer ridge runs parallel to the host's: no valley to find
    # Where the dormer ridge meets the host plane; the far end is up the host's slope.
    fixed = (a, b)[1 - along] * mid + c
    apex = (roof.ridge_z_m - fixed) / slope_along
    near = lo_hi[along][0] if slope_along > 0 else lo_hi[along][1]
    footprint = _rect(along, span_lo, span_hi, near, apex)
    roof = replace(roof, footprint=footprint, host_roof=host.tag,
                   clip_planes=(host_plane.equation,))
    clipped: list[RoofPlane] = []
    valleys: list[RoofJunction] = []

    def above(x: float, y: float, p: RoofPlane) -> float:
        return p.z_at(x, y) - host_plane.z_at(x, y)

    for plane in base_planes(roof):
        ring = clip_halfplane(plane.outline, lambda x, y, p=plane: above(x, y, p))
        if len(ring) < 3 or abs(Polygon(ring).area) < 1e-9:
            continue
        clipped.append(RoofPlane(plane.key, tuple(ring), plane.equation, clipped=True))
        for p, q in zip(ring, ring[1:] + ring[:1], strict=True):
            if abs(above(*p, plane)) < _EPS and abs(above(*q, plane)) < _EPS \
                    and math.dist(p, q) > _EPS:
                valleys.append(RoofJunction("valley", _p3(p, host_plane), _p3(q, host_plane),
                                            dormer.tag))
    roof = replace(roof, planes=tuple(clipped),
                   surface_area_m2=_sloped_area(clipped))
    # The enclosure: inside the cheek walls' and front wall's outer faces.
    cheek_span = [pt[1 - along] for wall in cheeks for layer in wall.layers
                  for pt in layer.polygon]
    front_along = [pt[along] for front in fronts for layer in front.layers
                   for pt in layer.polygon]
    face = min(front_along) if slope_along > 0 else max(front_along)
    s0, s1 = min(cheek_span), max(cheek_span)
    dormer_area = union_all([Polygon(p.outline) for p in clipped])
    # The opening stops where the cheek faces meet the host plane: behind it the valley set
    # sits on the host deck (decision 10), which stays.
    inside = intersection(dormer_area, Polygon(_rect(along, s0, s1, face, apex)))
    if inside.geom_type != "Polygon" or inside.is_empty:
        return  # no single opening: the junction checks go UNKNOWN on this dormer
    far = max((pt[along] for pt in inside.exterior.coords
               if min(abs(pt[1 - along] - s0), abs(pt[1 - along] - s1)) < 1e-6),
              key=lambda value: abs(value - face), default=apex)
    hole = intersection(dormer_area, Polygon(_rect(along, s0, s1, face, far)))
    if hole.geom_type != "Polygon" or hole.is_empty:
        return
    host = _cut_host(host, hole)
    junctions = list(valleys)
    junctions += _hole_edges(hole, host_plane, along, s0, s1, face, cheeks, fronts, dormer.tag)
    host = replace(host, junctions=host.junctions + tuple(junctions))
    model.roofs[hi] = host
    model.roofs[di] = roof


def _host_plane(host: ResolvedRoof, front) -> RoofPlane | None:
    """The host plane under the dormer: the one holding the front wall's midpoint."""
    from shapely.geometry import Point

    (x0, y0), (x1, y1) = front.axis
    probe = Point((x0 + x1) / 2.0, (y0 + y1) / 2.0)
    for plane in host.planes:
        if Polygon(plane.outline).buffer(0.5).contains(probe):
            return plane
    return None


def _rect(along: int, s0: float, s1: float, a0: float, a1: float):
    a0, a1 = sorted((a0, a1))
    if along == 1:
        return [(s0, a0), (s1, a0), (s1, a1), (s0, a1)]
    return [(a0, s0), (a1, s0), (a1, s1), (a0, s1)]


def _p3(point, plane: RoofPlane) -> tuple[float, float, float]:
    return (point[0], point[1], plane.z_at(*point))


def _sloped_area(planes) -> float:
    total = 0.0
    for plane in planes:
        a, b, _ = plane.equation
        shape = Polygon(plane.outline, [list(h) for h in plane.holes])
        total += shape.area * math.sqrt(1.0 + a * a + b * b)
    return total


def _cut_host(host: ResolvedRoof, hole) -> ResolvedRoof:
    if hole.is_empty:
        return host
    planes: list[RoofPlane] = []
    for plane in host.planes:
        shape = difference(Polygon(plane.outline, [list(h) for h in plane.holes]), hole)
        pieces = [g for g in getattr(shape, "geoms", [shape])
                  if g.geom_type == "Polygon" and g.area > 1e-9]
        if len(pieces) == 1 and pieces[0].equals(Polygon(plane.outline, [list(h) for h in
                                                                         plane.holes])):
            planes.append(plane)
            continue
        for index, piece in enumerate(pieces):
            key = plane.key if index == 0 else f"{plane.key}-{index}"
            planes.append(RoofPlane(
                key, tuple(piece.exterior.coords[:-1]), plane.equation,
                holes=tuple(tuple(ring.coords[:-1]) for ring in piece.interiors),
                clipped=not piece.interiors or plane.clipped))
    return replace(host, planes=tuple(planes), surface_area_m2=_sloped_area(planes))


def _hole_edges(hole, plane: RoofPlane, along: int, s0: float, s1: float, face: float,
                cheeks, fronts, dormer_tag: str) -> list[RoofJunction]:
    """The hole's edges on the cheek faces (sidewall) and on the front face (headwall),
    each front wall taking its own stretch (split where one front wall meets the next)."""
    out: list[RoofJunction] = []
    boundary = hole.boundary
    far = 1e4
    lines = [("sidewall", cheek.tag, s) for cheek, s in
             zip(sorted(cheeks, key=lambda w: w.axis[0][1 - along]), (s0, s1), strict=True)]
    for kind, tag, value in lines:
        line = _rect(along, value - 1e-5, value + 1e-5, -far, far)
        out += _segments(boundary, line, plane, kind, tag, dormer_tag)
    spans = sorted((min(p[1 - along] for p in w.axis), max(p[1 - along] for p in w.axis), w.tag)
                   for w in fronts)
    cuts = [-far] + [(a[1] + b[0]) / 2.0 for a, b in zip(spans, spans[1:], strict=False)] + [far]
    for (_lo, _hi, tag), c0, c1 in zip(spans, cuts, cuts[1:], strict=False):
        line = _rect(along, c0, c1, face - 1e-5, face + 1e-5)
        out += _segments(boundary, line, plane, "headwall", tag, dormer_tag)
    return out


def _segments(boundary, strip, plane, kind, wall, dormer) -> list[RoofJunction]:
    piece = intersection(boundary, Polygon(strip))
    out = []
    for line in getattr(piece, "geoms", [piece]):
        if not isinstance(line, LineString) or line.length < 1e-3:
            continue
        coords = list(line.coords)
        out.append(RoofJunction(kind, _p3(coords[0], plane), _p3(coords[-1], plane), dormer,
                                wall=wall))
    return out

