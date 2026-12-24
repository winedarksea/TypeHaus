"""A lining wall takes the holes of the wall it lines (decision #171).

A ``role="lining"`` assembly (an attached garage's R302.6 board) is drawn as its own wall on
its own storey, so the openings of the wall behind it are hosted elsewhere. Each through
opening of a parallel wall the board lies against is cut out of the board and its coats, to
the rough opening: the frame's exterior return passes through and the casing laps the edge.
That board is then the door's outside face (``lining_face``), and no weather reaches it.
"""

from __future__ import annotations

from dataclasses import replace

from shapely.geometry import LineString, Polygon

from typehaus.resolve.geometry import wall_frame
from typehaus.resolve.geometry_walls import wall_top_at
from typehaus.resolve.layer_pockets import subtract_layer_region

_EPS = 1e-6
_TOUCH_M = 0.006  # board to the body behind it
_CUT_NAME = "lined"


def resolve_lining_openings(plan, model) -> None:
    """Cut every lining wall's layers at the openings of the walls it lines."""
    linings = {a.tag for a in plan.library.assemblies if a.role == "lining"}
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
    linings = {a.tag for a in model.plan.library.assemblies if a.role == "lining"}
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
