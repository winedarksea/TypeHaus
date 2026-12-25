"""A lining wall takes the holes of the wall it lines (decision #171).

A ``role="lining"`` assembly (an attached garage's R302.6 board) is drawn as its own wall on
its own storey, so the openings of the wall behind it are hosted elsewhere. Each through
opening of a parallel wall the board lies against is cut out of the board and its coats, to
the rough opening: the frame's exterior return passes through and the casing laps the edge.
That board is then the door's outside face (``lining_face``), and no weather reaches it.
"""

from __future__ import annotations

import math
from dataclasses import replace

from shapely.geometry import LineString, Polygon

from typehaus.findings import Finding, Result, Severity
from typehaus.model.enums import LayerFunction
from typehaus.quantities import inch
from typehaus.resolve.geometry import wall_frame
from typehaus.resolve.geometry_walls import wall_top_at
from typehaus.resolve.layer_pockets import subtract_layer_region

_EPS = 1e-6
_TOUCH_M = 0.006  # board to the body behind it
_CUT_NAME = "lined"
_SIDING = (LayerFunction.CLADDING.value, LayerFunction.AIRGAP.value)
_NEAR_M = inch(12).meters  # a board drawn this close to a wall is meant to line it


def lining_assemblies(plan) -> frozenset[str]:
    """Tags of the assemblies that are a board on another wall's face."""
    return frozenset(a.tag for a in plan.library.assemblies if a.role == "lining")


def lining_line_findings(plan, model) -> list[Finding]:
    """A lining drawn inside, or clear of, the face it should lie on, with the move to make."""
    linings = lining_assemblies(plan)
    findings = []
    for wall in model.walls:
        if wall.assembly not in linings:
            continue
        side = _room_side(model, wall)
        gaps = [(gap, host.tag) for host in model.walls if side and host.assembly not in linings
                for gap in (_gap(wall, host, side),) if gap is not None]
        if not gaps or any(abs(gap) <= _TOUCH_M for gap, _tag in gaps):
            continue
        gap, host = min(gaps, key=lambda item: (abs(item[0]), item[1]))
        normal = wall_frame(wall)[2]
        axis = 0 if abs(normal[0]) >= abs(normal[1]) else 1
        shift = -gap * side * normal[axis] / inch(1).meters
        findings.append(Finding(
            severity=Severity.ERROR, check_id="integrity.lining_line", result=Result.FAIL,
            message=(f"{wall.tag} lines {host} but is drawn {abs(gap) / inch(1).meters:.4g} in "
                     + ("inside its face" if gap < 0.0 else "clear of its face")),
            element_tags=(wall.tag, host),
            fix_hint=f"move {wall.tag}'s nodes {shift:+.4f} in along {'xy'[axis]}, so the board's "
                     f"back lies on {host}'s outer face"))
    return findings


def _room_side(model, lining) -> float:
    """Which side of the lining its own storey's other walls stand on: +1, -1, or 0 unknown."""
    origin, _tangent, normal, _run = wall_frame(lining)
    offsets = [(x - origin[0]) * normal[0] + (y - origin[1]) * normal[1]
               for wall in model.walls if wall.storey == lining.storey and wall.tag != lining.tag
               and any(math.dist(p, q) <= _TOUCH_M for p in wall.axis for q in lining.axis)
               for x, y in wall.axis]
    reach = max(offsets, key=abs, default=0.0)
    return math.copysign(1.0, reach) if abs(reach) > _NEAR_M else 0.0


def _gap(lining, host, side) -> float | None:
    """From ``host``'s face to the board's back, positive when clear; None if not alongside."""
    origin, tangent, normal, run = wall_frame(lining)
    if host.is_foundation or min(lining.z1_m, host.z1_m) <= max(lining.z0_m, host.z0_m):
        return None
    if abs(sum(a * b for a, b in zip(wall_frame(host)[1], normal, strict=True))) > 1e-3:
        return None
    stations = [sum((p[i] - origin[i]) * tangent[i] for i in (0, 1)) for p in host.axis]
    if min(run, max(stations)) - max(0.0, min(stations)) <= _NEAR_M:
        return None

    def offsets(wall):  # the siding stops at the garage (resolve/wall_abutment.py)
        return [side * sum((p[i] - origin[i]) * normal[i] for i in (0, 1))
                for ly in wall.layers if not ly.coating and ly.function not in _SIDING
                for p in ly.polygon]
    board, body = offsets(lining), offsets(host)
    if not board or not body:
        return None
    gap = min(board) - max(body)
    return gap if min(board) >= min(body) - _TOUCH_M and gap <= _NEAR_M else None


def resolve_lining_openings(plan, model) -> None:
    """Cut every lining wall's layers at the openings of the walls it lines."""
    linings = lining_assemblies(plan)
    for index, wall in enumerate(model.walls):
        if wall.assembly not in linings or wall_frame(wall)[3] <= 0.0:
            continue
        layers = wall.layers
        for _tag, s0, s1, z0, z1 in _holes(model, wall, linings):
            layers = tuple(piece for layer in layers for piece in _cut(wall, layer, s0, s1, z0, z1))
        if layers is not wall.layers:
            model.walls[index] = replace(wall, layers=layers)


def _lined_by(model):
    """``opening tag -> its lining wall``."""
    linings = lining_assemblies(model.plan)
    return {hole[0]: wall for wall in model.walls
            if wall.assembly in linings and wall_frame(wall)[3] > 0.0
            for hole in _holes(model, wall, linings)}


def lined_openings(model) -> frozenset[str]:
    """The openings through a lining wall: indoors on both sides, or into a garage."""
    return frozenset(_lined_by(model))


def lining_face(model, wall, opening) -> tuple[float, float] | None:
    """``(offset, sign)`` of the lining's room face off ``wall``'s axis at ``opening``."""
    lining = _lined_by(model).get(opening.tag)
    if lining is None:
        return None
    origin, _tangent, normal, _run = wall_frame(wall)
    offsets = [(x - origin[0]) * normal[0] + (y - origin[1]) * normal[1]
               for layer in lining.layers if not layer.coating for x, y in layer.polygon]
    sign = 1.0 if sum(offsets) > 0.0 else -1.0
    return sign * max(sign * n for n in offsets), sign


def _holes(model, lining, linings):
    """``(opening, s0, s1, z0, z1)`` on the lining's stations, for each opening behind it."""
    origin, tangent, normal, run = wall_frame(lining)
    bodies = [Polygon(ly.polygon) for ly in lining.layers
              if not ly.coating and len(ly.polygon) >= 3]
    hosts = {}
    for wall in model.walls:
        if wall.assembly in linings or wall_frame(wall)[3] <= 0.0:
            continue
        _o, t, _n, _r = wall_frame(wall)
        if abs(t[0] * normal[0] + t[1] * normal[1]) > 1e-3:
            continue
        if any(Polygon(ly.polygon).distance(body) <= _TOUCH_M for body in bodies
               for ly in wall.layers if not ly.coating and len(ly.polygon) >= 3):
            hosts[wall.tag] = wall
    for opening in model.openings:
        host = hosts.get(opening.host_wall)
        if host is None or opening.depth_m is not None:
            continue
        o, t, _n, _r = wall_frame(host)
        ends = []
        for s in (opening.center_along_m - opening.width_m / 2,
                  opening.center_along_m + opening.width_m / 2):
            x, y = o[0] + t[0] * s, o[1] + t[1] * s
            ends.append((x - origin[0]) * tangent[0] + (y - origin[1]) * tangent[1])
        s0, s1 = max(0.0, min(ends)), min(run, max(ends))
        if s1 - s0 <= _EPS:
            continue
        sill = opening.sill_m if opening.skin_sill_m is None else opening.skin_sill_m
        bottom = host.base_ref_z_m + sill
        top = max(wall_top_at(lining, origin[0] + tangent[0] * s, origin[1] + tangent[1] * s)
                  for s in (s0, s1))
        if bottom >= top - _EPS:  # over the board's rake: an upper window
            continue
        yield (opening.tag, s0, s1, bottom,
               host.base_ref_z_m + opening.sill_m + opening.height_m)


def _cut(wall, layer, s0, s1, z0, z1):
    low, high = layer.band(wall)
    if len(layer.polygon) < 2 or z1 <= low + _EPS or z0 >= high - _EPS:
        return (layer,)
    if layer.coating:
        return _cut_coat(wall, layer, s0, s1, z0, z1)
    origin, tangent, normal, _run = wall_frame(wall)

    def at(u, v):
        return (origin[0] + tangent[0] * u + normal[0] * v,
                origin[1] + tangent[1] * u + normal[1] * v)
    cutter = Polygon([at(s0, -1.0), at(s1, -1.0), at(s1, 1.0), at(s0, 1.0)])
    return tuple(replace(piece, thickness_m=layer.thickness_m) for piece in
                 subtract_layer_region(wall, layer, cutter, z0, z1, _CUT_NAME))


def _cut_coat(wall, layer, s0, s1, z0, z1):
    """A coat is a zero-width ring no overlay can cut: beside, below and above the hole."""
    origin, tangent, _normal, _run = wall_frame(wall)
    line = LineString(layer.polygon[:2])
    stations = [(x - origin[0]) * tangent[0] + (y - origin[1]) * tangent[1]
                for x, y in layer.polygon]
    lo, hi = min(stations), max(stations)
    a, b = max(lo, s0), min(hi, s1)
    if b - a <= _EPS or line.length <= _EPS:
        return (layer,)
    base = layer.polygon[stations.index(lo)]

    def piece(name, u, v, **band):
        p, q = ((base[0] + tangent[0] * (s - lo), base[1] + tangent[1] * (s - lo))
                for s in (u, v))
        return replace(layer, name=f"{layer.name}-{_CUT_NAME}-{name}", polygon=[p, q, q, p],
                       run_span_m=(u, v), band_spec=None,
                       source_layer_name=layer.source_layer_name or layer.name,
                       slot=layer.slot or f"service-region:{layer.name}", **band)
    low, high = layer.band(wall)
    out = [piece(n, u, v) for n, (u, v) in enumerate(((lo, a), (b, hi))) if v - u > _EPS]
    if z0 > low + _EPS:
        out.append(piece("below", a, b, z1_m=z0))
    if z1 < high - _EPS:
        out.append(piece("above", a, b, z0_m=z1))
    return tuple(out)
