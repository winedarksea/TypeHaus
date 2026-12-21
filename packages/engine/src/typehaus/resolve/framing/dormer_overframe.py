"""An overframed dormer: built on its host's deck, the host framing unbroken under it.

No R802.9 opening is framed. ``roof_intersection`` cuts the host's roofing and underlayment
at the dormer; here the deck takes back that hole but for one vent cut between two top
chords, joining the dormer's void to the vented attic. The cheek walls' sole plates rake on
the deck and their studs are cut to it; the front wall's plate stands on a bevel sill ripped
to the slope. Every layer of those walls but the siding (``layer_seat`` stops it over the
roofing) seats on the deck's top plane. ``OverframedDormer`` is the truss order's input:
which members carry the dormer, and over how much plan.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace

from shapely.geometry import Polygon, box

from typehaus.resolve.floor_tilt import DeckPlane
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.model import FramedMember, ResolvedModel, ResolvedRoof, ResolvedWall
from typehaus.resolve.overlay import intersection

_PLATE_H = 0.0381
_VENT_MARGIN_M = 0.051  # deck kept 2" past the wall face and the back of the opening
_MIN_VENT_M = 0.1
_SKIN = ("cladding", "airgap")  # these stop over the roofing (layer_seat), not on the deck


@dataclass(frozen=True)
class OverframedDormer:
    dormer: str
    host_roof: str
    members: tuple[str, ...]  # host trusses/rafters under the dormer's plan, by child key
    vent: tuple[tuple[float, float], ...]  # the deck's vent cut (empty: no bay found)
    plan_area_m2: float  # the dormer's roof in plan
    wall_length_m: float  # cheek and front walls, along their axes
    deck_top: tuple[float, float, float]  # z = a*x + b*y + c, the host deck's top


def overframe(model: ResolvedModel, host: ResolvedRoof, dormer_roof: ResolvedRoof,
              dormer, plane, ring) -> tuple[ResolvedRoof, OverframedDormer]:
    """Keep the host deck over ``ring`` but for a vent cut; seat the dormer's walls on it."""
    from typehaus.resolve.framing.roof_opening import _deck_m
    from typehaus.resolve.roof_planes import plan_shape

    a, b, c = plane.equation
    rise = math.hypot(1.0, a, b)
    top = (a, b, c + _deck_m(model, host.tag, rise))
    vent = _vent(model, host, dormer, ring)
    planes = tuple(replace(p, deck_holes=tuple(h for h in p.holes if h != ring)
                           + ((vent,) if vent else ())) if ring in p.holes else p
                   for p in host.planes)
    kept = Polygon(ring).area - (Polygon(vent).area if vent else 0.0)
    host = replace(host, planes=planes, deck_area_m2=host.surface_area_m2 + kept * rise)
    shape = plan_shape(dormer_roof)
    under = tuple(m.child_key for m in host.members if m.category in ("roof_truss", "rafter")
                  and _segment(m).intersects(shape))
    walls = [w for w in (model.wall(t) for t in (*dormer.cheek_walls, *dormer.front_wall))
             if w is not None]
    cheeks = Polygon([p for w in walls if w.tag in dormer.cheek_walls
                      for p in _structure(w)]).convex_hull
    for wall in walls:
        _seat(model, wall, top, cheeks, cheek=wall.tag in dormer.cheek_walls)
    return host, OverframedDormer(dormer.tag, host.tag, under, vent or (), shape.area,
                                  sum(math.dist(*w.axis) for w in walls), top)


def _segment(member: FramedMember):
    from shapely.geometry import LineString

    return LineString([member.p0, member.p1])


def _vent(model, host, dormer, ring) -> tuple[tuple[float, float], ...] | None:
    """The clear bay between two top chords inside the dormer, front face to the back."""
    from typehaus.resolve.roof_geometry import roof_structure_framing

    station_ax = 0 if host.ridge_direction == "x" else 1
    span_ax = 1 - station_ax
    spec = roof_structure_framing(model, host)
    chord = cross_section((spec.chord_member or spec.member) if spec else "2x4").width_m
    stations = sorted({m.p0[station_ax] for m in host.members
                       if m.category in ("roof_truss", "rafter")})
    cheeks = [w for w in (model.wall(t) for t in dormer.cheek_walls) if w is not None]
    fronts = [w for w in (model.wall(t) for t in dormer.front_wall) if w is not None]
    if len(cheeks) != 2 or not fronts:
        return None
    faces = sorted(cheeks, key=lambda w: w.axis[0][station_ax])
    lo = max(p[station_ax] for p in _structure(faces[0]))
    hi = min(p[station_ax] for p in _structure(faces[1]))
    hole = Polygon(ring)
    a_lo, a_hi = hole.bounds[span_ax], hole.bounds[span_ax + 2]
    front = [p[span_ax] for w in fronts for p in _structure(w)]
    # the front face is the hole's edge nearer the eave; its inner face is the other side
    near_lo = abs(min(front) - a_lo) < abs(max(front) - a_hi)
    a0, a1 = (max(front), a_hi) if near_lo else (a_lo, min(front))
    centre = (lo + hi) / 2.0
    best = None
    for s0, s1 in zip(stations, stations[1:], strict=False):
        c0, c1 = max(s0 + chord / 2.0, lo), min(s1 - chord / 2.0, hi)
        if c1 - c0 < _MIN_VENT_M:
            continue
        key = (-(c1 - c0), abs((c0 + c1) / 2.0 - centre))
        if best is None or key < best[0]:
            best = (key, c0, c1)
    if best is None:
        return None
    _, c0, c1 = best
    rect = (box(c0, a0, c1, a1) if station_ax == 0 else box(a0, c0, a1, c1))
    cut = intersection(hole, rect)
    if cut.is_empty or cut.geom_type != "Polygon":
        return None
    b = cut.bounds
    s_lo, s_hi = b[station_ax], b[station_ax + 2]
    t_lo, t_hi = b[span_ax] + _VENT_MARGIN_M, b[span_ax + 2] - _VENT_MARGIN_M
    if t_hi - t_lo < _MIN_VENT_M:
        return None
    corners = ((s_lo, t_lo), (s_hi, t_lo), (s_hi, t_hi), (s_lo, t_hi))
    return tuple(p if station_ax == 0 else (p[1], p[0]) for p in corners)


def _structure(wall: ResolvedWall):
    return [p for layer in wall.layers if layer.function == "structure" for p in layer.polygon]


def deck_top_at(top, x: float, y: float) -> float:
    a, b, c = top
    return a * x + b * y + c


def _seat(model: ResolvedModel, wall: ResolvedWall, top, cheeks, *, cheek: bool) -> None:
    plane = DeckPlane(origin=(0.0, 0.0), lift_at_origin_m=top[2], gradient=(top[0], top[1]))
    layers = tuple(_seated(wall, layer, plane)
                   if layer.function not in _SKIN and not layer.coating
                   and len(layer.polygon) >= 3 else layer for layer in wall.layers)
    members = (_rake(wall, top) if cheek else wall.members + _bevel_sill(wall, top, cheeks))
    index = next(i for i, w in enumerate(model.walls) if w.tag == wall.tag)
    model.walls[index] = replace(wall, layers=layers, members=members)


def _seated(wall: ResolvedWall, layer, plane: DeckPlane):
    """``layer`` on the deck. A sheet laps down past the wall's base over the bevel sill."""
    low = min(plane.lift(x, y) for x, y in layer.polygon)
    if layer.function != "structure" and low < layer.band(wall)[0]:
        return replace(layer, bottom_plane=plane, z0_m=low)
    return replace(layer, bottom_plane=plane)


def _rake(wall: ResolvedWall, top) -> tuple[FramedMember, ...]:
    """A cheek's sole plate laid on the deck, and everything standing on it cut to it."""
    out = []
    for m in wall.members:
        if m.category == "plate" and m.child_key.startswith("plate-bottom"):
            z0, z1 = deck_top_at(top, *m.p0), deck_top_at(top, *m.p1)
            out.append(replace(m, z0_m=z0, z1_m=z0 + _PLATE_H, z0_end_m=z1,
                               z1_end_m=z1 + _PLATE_H,
                               length_m=math.hypot(math.dist(m.p0, m.p1), z1 - z0)))
            continue
        if math.dist(m.p0, m.p1) < 1e-9 and m.z1_m > m.z0_m:  # a vertical member
            stands = m.category not in ("strapping",)
            base = deck_top_at(top, *m.p0) + (_PLATE_H if stands else 0.0)
            if base >= m.z1_m - 0.02:
                continue  # past where the cheek dies into the deck
            if base > m.z0_m:
                m = replace(m, z0_m=base, length_m=m.z1_m - base)
        out.append(m)
    return tuple(out)


def _bevel_sill(wall: ResolvedWall, top, cheeks) -> tuple[FramedMember, ...]:
    """A wedge under the front wall's plate, ripped from the deck's slope across the wall,
    cut off at the ``cheeks``' framing so its end stays behind their sheathing."""
    plate = next((m for m in wall.members if m.category == "plate"
                  and m.child_key.startswith("plate-bottom")), None)
    if plate is None:
        return ()
    (x0, y0), (x1, y1) = plate.p0, plate.p1
    run = math.hypot(x1 - x0, y1 - y0)
    if run < 1e-9:
        return ()
    d = ((x1 - x0) / run, (y1 - y0) / run)
    reach = [(x - x0) * d[0] + (y - y0) * d[1] for x, y in cheeks.exterior.coords]
    s0, s1 = max(0.0, min(reach)), min(run, max(reach))
    (x0, y0), (x1, y1), run = ((x0 + d[0] * s0, y0 + d[1] * s0),
                               (x0 + d[0] * s1, y0 + d[1] * s1), s1 - s0)
    n = (-d[1], d[0])  # left normal, the ring's first axis
    half = cross_section(plate.profile).depth_m / 2.0
    mid = ((x0 + x1) / 2.0, (y0 + y1) / 2.0)
    tilt = top[0] * n[0] + top[1] * n[1]
    deck = deck_top_at(top, *mid)
    lows = (deck - tilt * half, deck + tilt * half)  # the deck at -half, +half
    bottom, sole = min(lows), plate.z0_m
    if sole - bottom < 0.003:
        return ()
    ring = tuple(p for p in ((-half, lows[0] - bottom), (half, lows[1] - bottom),
                             (half, sole - bottom), (-half, sole - bottom)))
    ring = tuple(p for i, p in enumerate(ring) if math.dist(p, ring[i - 1]) > 1e-6)
    return (FramedMember(wall.uid, "plate-bevel-sill", "plate", plate.profile, (x0, y0),
                         (x1, y1), bottom, sole, run, connection="dormer:bevel-sill",
                         section_ring=ring, plan_width_m=2.0 * half),)
