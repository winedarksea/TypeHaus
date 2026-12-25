"""Framing round a dormer's opening in its host roof (decision #161, IRC R802.9).

The host's rafters through the hole are cut: a stub stays at the eave (the lookout the front
wall carries) and a tail rafter runs from the header to the ridge. Each side takes trimmers
and the top a header, doubled past a 4 ft header span; one past 6 ft hangs
(``joints/roof_opening.py``). No tail anchor or ledger is derived, so the check FAILs a tail
past 12 ft. The dormer's own
rafters stop at the host plane (valley jacks), the valley set lies on the host deck along
each valley, and the dormer's ceiling joists bear on the cheek plates as its ties (decision
10). ``structural.roof_opening_framing`` grades the members framed here. An ``overframed``
dormer frames no opening: ``dormer_overframe.py`` keeps the host whole under it.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace

from typehaus.quantities import ft
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.framing.roof_gable import roof_framing_stock
from typehaus.resolve.intervals import subtract
from typehaus.resolve.model import FramedMember, ResolvedModel, ResolvedRoof
from typehaus.resolve.roof_intersection import dormers

_FOUR_FT = ft(4).meters
_MIN_HEEL_M = 0.038  # a cut end keeps 1 1/2" of depth on the valley plate (house standard)


@dataclass(frozen=True)
class RoofOpening:
    dormer: str
    host_roof: str
    header_span_m: float
    longest_tail_m: float


def frame_roof_openings(model: ResolvedModel, roofs: list[ResolvedRoof]) -> list[ResolvedRoof]:
    from typehaus.resolve.framing.dormer_overframe import overframe

    by_tag = {roof.tag: index for index, roof in enumerate(roofs)}
    for dormer in dormers(model.plan):
        hi, di = by_tag.get(dormer.host_roof), by_tag.get(dormer.roof)
        if hi is None or di is None:
            continue
        if dormer.framing == "overframed":  # the host runs unbroken under it
            plane, ring = _hole(roofs[hi], dormer.tag)
            if ring is not None:
                roofs[hi], kept = overframe(model, roofs[hi], roofs[di], dormer, plane, ring)
                model.overframed_dormers.append(kept)
            roofs[di] = _frame_dormer(model, roofs[di], dormer)
            continue
        host, record = _frame_host(roofs[hi], dormer.tag)
        roofs[hi] = host
        if record is not None:
            model.roof_openings.append(record)
        roofs[di] = _frame_dormer(model, roofs[di], dormer)
    return roofs


def _hole(roof: ResolvedRoof, dormer: str):
    """The hole this dormer cut: the one its own sidewall/headwall lines run along."""
    from shapely.geometry import Point, Polygon

    ends = [Point(p[:2]) for j in roof.junctions if j.dormer == dormer
            and j.kind != "valley" for p in (j.p0, j.p1)]
    for plane in roof.planes:
        for ring in plane.holes:
            edge = Polygon(ring).exterior
            if ends and all(edge.distance(pt) < 1e-3 for pt in ends):
                return plane, ring
    return None, None


def _frame_host(roof: ResolvedRoof, dormer: str) -> tuple[ResolvedRoof, RoofOpening | None]:
    plane, ring = _hole(roof, dormer)
    if ring is None:
        return roof, None
    station_ax = 0 if roof.ridge_direction == "x" else 1
    span_ax = 1 - station_ax
    s_lo, s_hi = min(p[station_ax] for p in ring), max(p[station_ax] for p in ring)
    a_lo, a_hi = min(p[span_ax] for p in ring), max(p[span_ax] for p in ring)
    rafters = [m for m in roof.members if m.category == "rafter"
               and min(m.p0[span_ax], m.p1[span_ax]) - 1e-6 <= a_lo
               and max(m.p0[span_ax], m.p1[span_ax]) + 1e-6 >= a_hi]
    if not rafters:
        return roof, None
    width = cross_section(rafters[0].profile).width_m
    plies = 2 if s_hi - s_lo > _FOUR_FT else 1
    zone = (s_lo - plies * width, s_hi + plies * width)
    # a common, not the gable-end rafter a rake ladder drops
    template = max(rafters, key=lambda m: (m.z1_m, -abs(m.p0[station_ax] - s_lo)))
    plumb = template.z1_m - template.z0_m
    # The header runs along the hole's upslope edge, its plies stepping toward the ridge.
    up = 1.0 if template.p1[span_ax] > template.p0[span_ax] else -1.0  # p0 is the eave
    low_edge, high_edge = (a_lo, a_hi) if up > 0 else (a_hi, a_lo)
    header_back = high_edge + up * plies * width
    under_hole = plane.z_at(*_point(station_ax, s_lo, low_edge)) - plumb
    kept, cut, tails = [], [], []
    for member in roof.members:
        station = member.p0[station_ax]
        if member.category == "joist" and s_lo - width < station < s_hi + width:
            if member.z1_m > under_hole:  # a joist wholly under the hole runs through
                member = _upslope_of(member, span_ax, header_back, up)
            if member is not None:
                kept.append(member)
            continue
        if member not in rafters or not (zone[0] - width / 2 < station < zone[1] + width / 2):
            if not (_inside(member, station_ax, span_ax, (s_lo, s_hi), (a_lo, a_hi))):
                member = _clear_trimmers(member, station_ax, ((zone[0], s_lo), (s_hi, zone[1])))
                if member is not None:
                    kept.append(member)
            continue
        if s_lo < station < s_hi:  # through the hole: an eave stub and a tail
            stub = _cut(member, span_ax, None, low_edge)
            tail = _cut(member, span_ax, header_back, None)
            if stub is not None:  # carried by the front wall: no ridge end
                stub = replace(stub, connection="roof-opening:lookout")
            if tail is not None:  # its own stick: the pick contract needs a unique uid
                tail = replace(tail, child_key=f"{member.child_key}-tail")
            cut += [m for m in (stub, tail) if m is not None]
            if tail is not None:
                tails.append(tail)
        # a common rafter in the trimmer zone gives way to the trimmers
    trimmers = []
    for side, base in (("lo", s_lo - width / 2), ("hi", s_hi + width / 2)):
        step = -width if side == "lo" else width
        for ply in range(plies):
            station = base + ply * step
            trimmers.append(replace(
                _at_station(template, station_ax, station),
                child_key=f"opening-{dormer}-trimmer-{side}-{ply}",
                connection="roof-opening:trimmer"))
    headers = []
    for ply in range(plies):
        a = high_edge + up * (width / 2 + ply * width)
        top = plane.z_at(*_point(station_ax, s_lo, a))
        headers.append(FramedMember(
            roof.uid, f"opening-{dormer}-header-{ply}", "header", template.profile,
            _point(station_ax, s_lo, a), _point(station_ax, s_hi, a), top - plumb, top,
            s_hi - s_lo, connection="roof-opening:header"))
    longest = max((m.length_m for m in tails), default=0.0)
    record = RoofOpening(dormer, roof.tag, s_hi - s_lo, longest_tail_m=longest)
    return replace(roof, members=tuple(kept + cut + trimmers + headers)), record


def _inside(member, station_ax, span_ax, s_range, a_range) -> bool:
    """A non-rafter member (eave block, outlooker) standing inside the opening."""
    if member.category not in ("blocking",):
        return False
    mid = [(member.p0[i] + member.p1[i]) / 2 for i in (0, 1)]
    return (s_range[0] < mid[station_ax] < s_range[1]
            and a_range[0] - 0.2 < mid[span_ax] < a_range[1])


def _clear_trimmers(member, station_ax: int, bands) -> FramedMember | None:
    """A block running along the stations, cut back to the longest piece clear of the trimmers."""
    if member.category != "blocking" or abs(member.p1[station_ax] - member.p0[station_ax]) < 1e-6:
        return member
    a0, a1 = member.p0[station_ax], member.p1[station_ax]
    lo, hi = min(a0, a1), max(a0, a1)
    pieces = subtract(lo, hi, bands, shortest=1e-6)
    if pieces == [(lo, hi)]:
        return member
    best = max(pieces, key=lambda q: q[1] - q[0], default=None)
    if best is None or best[1] - best[0] < 0.025:
        return None
    t0, t1 = sorted(((best[0] - a0) / (a1 - a0), (best[1] - a0) / (a1 - a0)))
    return _between(member, t0, t1)


def _point(station_ax: int, station: float, a: float) -> tuple[float, float]:
    return (station, a) if station_ax == 0 else (a, station)


def _at_station(member: FramedMember, station_ax: int, station: float) -> FramedMember:
    def move(p):
        return (station, p[1]) if station_ax == 0 else (p[0], station)
    return replace(member, p0=move(member.p0), p1=move(member.p1))


def _upslope_of(member: FramedMember, span_ax: int, a: float, up: float) -> FramedMember | None:
    """The piece of a joist on the ridge side of span coordinate ``a``, however it is drawn."""
    if up * (member.p0[span_ax] - a) >= 0 and up * (member.p1[span_ax] - a) >= 0:
        return member
    return (_cut(member, span_ax, a, None) if up * (member.p1[span_ax] - member.p0[span_ax]) > 0
            else _cut(member, span_ax, None, a))


def _cut(member: FramedMember, span_ax: int, start: float | None,
         end: float | None) -> FramedMember | None:
    """The member's piece between span coordinates ``start`` and ``end`` (None: its own end)."""
    a0, a1 = member.p0[span_ax], member.p1[span_ax]
    if abs(a1 - a0) < 1e-9:
        return None
    span_start = a0 if start is None else start
    span_end = a1 if end is None else end
    t0 = (span_start - a0) / (a1 - a0)
    t1 = (span_end - a0) / (a1 - a0)
    t0, t1 = max(0.0, min(1.0, t0)), max(0.0, min(1.0, t1))
    if t1 - t0 < 1e-3:
        return None
    return _between(member, t0, t1)


def _between(member: FramedMember, t0: float, t1: float) -> FramedMember:
    z0e = member.z0_end_m if member.z0_end_m is not None else member.z0_m
    z1e = member.z1_end_m if member.z1_end_m is not None else member.z1_m

    def lerp(a, b, t):
        return a + (b - a) * t
    p0 = (lerp(member.p0[0], member.p1[0], t0), lerp(member.p0[1], member.p1[1], t0))
    p1 = (lerp(member.p0[0], member.p1[0], t1), lerp(member.p0[1], member.p1[1], t1))
    z0, z1 = lerp(member.z0_m, z0e, t0), lerp(member.z1_m, z1e, t0)
    z0b, z1b = lerp(member.z0_m, z0e, t1), lerp(member.z1_m, z1e, t1)
    length = math.hypot(p1[0] - p0[0], p1[1] - p0[1], z1b - z1)
    seat = member.seat if t0 <= 1e-9 and t1 >= 0.5 else None
    return replace(member, p0=p0, p1=p1, z0_m=z0, z1_m=z1, z0_end_m=z0b, z1_end_m=z1b,
                   length_m=length, seat=seat, cut_length_m=None, elevation_profile=None)


# --- the dormer -----------------------------------------------------------------------------

def _frame_dormer(model: ResolvedModel, roof: ResolvedRoof, dormer) -> ResolvedRoof:
    """Clip the dormer's members to its planes, add valley jacks, valley plates and ties."""
    if not roof.clip_planes:
        return roof
    a, b, c = roof.clip_planes[0]
    deck = _deck_m(model, dormer.host_roof, math.hypot(1.0, a, b))
    # the host deck's top, at the high edge of a dormer member's width
    width = cross_section(next((m.profile for m in roof.members if m.category == "rafter"),
                               "2x6")).width_m

    def host(x, y):
        return a * x + b * y + c + deck + (abs(a) + abs(b)) * width / 2

    seat = cross_section(roof_framing_stock(model.plan).valley_plate_member).width_m

    def on_set(x, y):  # the valley set's top: the host deck plus its plate
        return host(x, y) + seat

    out: list[FramedMember] = []
    for member in roof.members:
        clipped = _above(member, on_set)
        if clipped is not None:
            out.append(clipped)
    rafters = [m for m in out if m.category == "rafter"]
    if rafters:
        out += _valley_jacks(roof, rafters, on_set)
    jacks = [m for m in out if m.connection == "valley-set:jack"]
    out += _valley_plates(model, roof, dormer, jacks)
    out += _ceiling_ties(model, roof, dormer, rafters)
    return replace(roof, members=tuple(out))


def _top(member: FramedMember, t: float) -> float:
    z1e = member.z1_end_m if member.z1_end_m is not None else member.z1_m
    return member.z1_m + (z1e - member.z1_m) * t


def _above(member: FramedMember, host) -> FramedMember | None:
    """The part of a member standing a heel above the host (None when all is below)."""
    def f(t):
        x = member.p0[0] + (member.p1[0] - member.p0[0]) * t
        y = member.p0[1] + (member.p1[1] - member.p0[1]) * t
        return _top(member, t) - host(x, y) - _MIN_HEEL_M
    f0, f1 = f(0.0), f(1.0)
    if f0 >= -1e-6 and f1 >= -1e-6:
        return _seated(member, host)
    if f0 < -1e-6 and f1 < -1e-6:
        return None
    t = f0 / (f0 - f1)
    piece = _between(member, t, 1.0) if f0 < 0 else _between(member, 0.0, t)
    return _seated(piece, host)


def _seated(member: FramedMember, host) -> FramedMember:
    """Raise the member's underside to the host surface where it would pass below it."""
    z0e = member.z0_end_m if member.z0_end_m is not None else member.z0_m
    low0 = max(member.z0_m, min(host(*member.p0), member.z1_m))
    low1 = max(z0e, min(host(*member.p1), _top(member, 1.0)))
    if low0 == member.z0_m and low1 == z0e:
        return member
    return replace(member, z0_m=low0, z0_end_m=low1)


def _valley_jacks(roof: ResolvedRoof, rafters, host) -> list[FramedMember]:
    """Jack rafters past the last common, on the rafter spacing, valley to ridge."""
    station_ax = 0 if roof.ridge_direction == "x" else 1
    spacing = _spacing(rafters, station_ax)
    far = max(p[station_ax] for p in roof.footprint)
    near = min(p[station_ax] for p in roof.footprint)
    upslope = host(*_tip(roof, far)) < host(*_tip(roof, near))
    last = (min if upslope else max)(m.p0[station_ax] for m in rafters)
    templates = {}
    for member in rafters:
        templates.setdefault(member.p0[1 - station_ax] < member.p1[1 - station_ax], member)
    out = []
    step = -spacing if upslope else spacing
    station, index = last + step, 0
    while (station > near if upslope else station < far) and index < 50:
        for template in templates.values():
            jack = _above(_at_station(template, station_ax, station), host)
            if jack is not None and jack.length_m > 0.05:
                out.append(replace(jack, child_key=f"valley-jack-{index:03d}",
                                   connection="valley-set:jack", seat=None))
                index += 1
        station += step
    return out


def _tip(roof: ResolvedRoof, station: float):
    xs = [p[0] for p in roof.footprint]
    ys = [p[1] for p in roof.footprint]
    if roof.ridge_direction == "x":
        return (station, (min(ys) + max(ys)) / 2)
    return ((min(xs) + max(xs)) / 2, station)


def _spacing(rafters, station_ax: int) -> float:
    stations = sorted({round(m.p0[station_ax], 6) for m in rafters})
    gaps = sorted(b - a for a, b in zip(stations, stations[1:], strict=False) if b - a > 0.05)
    return gaps[len(gaps) // 2] if gaps else 0.4064


def _deck_m(model: ResolvedModel, roof_tag: str, rise: float) -> float:
    """The host's sheathing, plumb: the valley set lies on the deck, not the rafters."""
    from typehaus.resolve.roof_layer_setbacks import above_structure_layers

    roof = next((r for r in model.roofs if r.tag == roof_tag), None)
    assembly = (model.plan.library.resolve_assembly(roof.assembly)
                if roof is not None and roof.assembly else None)
    layers = above_structure_layers(assembly)
    return layers[0].thickness.meters * rise if layers else 0.0


def _valley_plates(model: ResolvedModel, roof: ResolvedRoof, dormer, jacks) -> list[FramedMember]:
    """A flat plate under each valley's jack feet, its outer edge on their foot line.

    Centred on the valley line, half the plate stood outside the dormer roof, through the
    host's roofing, and the jacks (cut a heel above it) landed clear of it.
    """
    host = next((r for r in model.roofs if r.tag == dormer.host_roof), None)
    if host is None or not roof.clip_planes:
        return []
    a, b, c = roof.clip_planes[0]
    deck = _deck_m(model, dormer.host_roof, math.hypot(1.0, a, b))
    profile = roof_framing_stock(model.plan).valley_plate_member
    section = cross_section(profile)
    thick, half = section.width_m, section.depth_m / 2
    station_ax = 0 if roof.ridge_direction == "x" else 1
    span_ax = 1 - station_ax
    centre = sum(p[span_ax] for p in roof.footprint) / len(roof.footprint)
    out = []
    for index, junction in enumerate(j for j in host.junctions
                                     if j.kind == "valley" and j.dormer == dormer.tag):
        p0, p1 = junction.p0[:2], junction.p1[:2]
        run = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        if run < 1e-9 or abs(p1[station_ax] - p0[station_ax]) < 1e-9:
            continue
        inward = 1.0 if centre > (p0[span_ax] + p1[span_ax]) / 2 else -1.0

        def valley_at(station, p0=p0, p1=p1):
            t = (station - p0[station_ax]) / (p1[station_ax] - p0[station_ax])
            return p0[span_ax] + (p1[span_ax] - p0[span_ax]) * t
        # each jack's foot: its end nearer this valley, measured along the jack (span axis)
        feet = []
        for jack in jacks:
            gaps = [inward * (end[span_ax] - valley_at(end[station_ax]))
                    for end in (jack.p0, jack.p1)]
            if -1e-6 < min(gaps) < 0.6:
                feet.append(min(gaps))
        # the plate's centre line: the foot line plus half its width, both read along the jack
        sin = abs(p1[station_ax] - p0[station_ax]) / run
        shift = inward * ((sorted(feet)[len(feet) // 2] if feet else 0.0) + half / sin)
        ends = []
        for p in (p0, p1):
            q = list(p)
            q[span_ax] = p[span_ax] + shift
            if inward * (q[span_ax] - centre) > 0:  # past the ridge line: stop on it
                q[span_ax] = centre
                q[station_ax] = p0[station_ax] + (p1[station_ax] - p0[station_ax]) * (
                    (centre - shift - p0[span_ax]) / (p1[span_ax] - p0[span_ax]))
            ends.append((q[0], q[1]))
        (x0, y0), (x1, y1) = ends
        length = math.hypot(x1 - x0, y1 - y0)
        z0, z1 = a * x0 + b * y0 + c, a * x1 + b * y1 + c
        # flat on the host deck: the plank tilts across its width with the host plane
        tilt = (-a * (y1 - y0) + b * (x1 - x0)) / length if length > 1e-9 else 0.0
        drop = abs(tilt) * half
        ring = ((-half, drop - tilt * half), (half, drop + tilt * half),
                (half, drop + tilt * half + thick), (-half, drop - tilt * half + thick))
        out.append(FramedMember(
            roof.uid, f"valley-plate-{index}", "plate", profile, (x0, y0), (x1, y1),
            z0 + deck - drop, z0 + deck + drop + thick, length,
            z0_end_m=z1 + deck - drop, z1_end_m=z1 + deck + drop + thick,
            connection="valley-set:plate", section_ring=ring))
    return out


def _ceiling_ties(model: ResolvedModel, roof: ResolvedRoof, dormer,
                  rafters) -> list[FramedMember]:
    """A ceiling joist beside each common rafter pair, on the cheek plates, cheek to cheek."""
    cheeks = [model.wall(tag) for tag in dormer.cheek_walls]
    if None in cheeks or not rafters:
        return []
    station_ax = 0 if roof.ridge_direction == "x" else 1
    span_ax = 1 - station_ax
    faces = [pt[span_ax] for wall in cheeks for layer in wall.layers
             if layer.function == "structure"
             for pt in layer.polygon]
    if not faces:
        return []
    lo, hi = min(faces), max(faces)
    fronts = [w for w in (model.wall(t) for t in dormer.front_wall) if w is not None]
    blocked = [(min(p[station_ax] for ly in w.layers if ly.function == "structure"
                    for p in ly.polygon),
                max(p[station_ax] for ly in w.layers if ly.function == "structure"
                    for p in ly.polygon)) for w in fronts]
    # the rake outlookers over the gable end: a tie at plate height would cross their tails
    blocked += [(min(m.p0[station_ax], m.p1[station_ax]), max(m.p0[station_ax], m.p1[station_ax]))
                for m in roof.members if m.category == "outlooker"]
    profile = roof_framing_stock(model.plan).dormer_tie_member
    tie = cross_section(profile)
    tie_half = tie.width_m / 2
    ends = [(min(w.axis[0][station_ax], w.axis[1][station_ax]),
             max(w.axis[0][station_ax], w.axis[1][station_ax])) for w in cheeks]
    plate = min(w.plate_top_z_m if w.plate_top_z_m is not None else w.z1_m for w in cheeks)
    depth = tie.depth_m
    offset = (cross_section(rafters[0].profile).width_m + tie.width_m) / 2
    out = []
    for station in sorted({round(m.p0[station_ax], 6) for m in rafters if m.seat is not None}):
        value = station + offset
        def fits(v):
            return (all(e0 <= v <= e1 for e0, e1 in ends)
                    and not any(b0 < v + tie_half and v - tie_half < b1 for b0, b1 in blocked))
        if not fits(value):
            value = station - offset
            if not fits(value):
                continue
        p0, p1 = _point(station_ax, value, lo), _point(station_ax, value, hi)
        out.append(FramedMember(roof.uid, f"ceiling-tie-{len(out):03d}", "joist",
                                profile, p0, p1, plate, plate + depth, hi - lo,
                                connection="dormer:ceiling-tie"))
    return out
