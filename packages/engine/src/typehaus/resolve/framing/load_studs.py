"""A stud derived under a point load that lands off the studs of the wall below.

A carrying header in a BEARING wall brings its load down its jack packs, and each pack is a
point on the lower wall's top plate; so is a post standing in a wall above
(``Post.within_wall``), which needs a stud under its footprint. IRC R602.3.2's exception
wants a member centred within 1" of the stud beneath; R602.3.3 lets it bear up to 5" off on
a double plate. Past that no row is published, so the framer stands a stud under the pack:
``frame_wall`` takes the station as a ``load_stations`` entry and frames ``stud-load-<i>``
at the nearest station within that reach that clears every opening's width, keepout and
existing vertical (tight to one is a sister); with none, ``structural.point_load_on_plate``
stays UNKNOWN. A pack over a lower header is that header's load. A beam's landing
(``resolve/beam_bearings``) takes a pack as wide as the beam, tight round whatever stands there.
Floor-opening trimmer packs are resolved after framing (``resolve/floors``), so they are graded,
not derived. """

from __future__ import annotations

import math
import re

from shapely.geometry import Point, Polygon

from typehaus.model.enums import StructuralRole
from typehaus.model.structure import Post
from typehaus.resolve.framing.footprint import member_footprint
from typehaus.resolve.framing.profiles import cross_section, post_outline
from typehaus.resolve.overlay import union_all

__all__ = ["CENTRED_IN", "DOUBLE_PLATE_IN", "FULL_HEIGHT", "SEAT_M", "allowed_gap_in",
           "beam_landings", "jack_landings", "place_load_studs", "post_landings", "posts_above",
           "studs_under"]

CENTRED_IN = 1.0  # R602.3.2 exception item 2
DOUBLE_PLATE_IN = 5.0  # R602.3.3
FULL_HEIGHT = frozenset({"stud", "king", "corner", "blocking"})
_JACK = re.compile(r"^jack-(?P<idx>\d+)-(?P<side>[lr])")
_IN = 0.0254
_MIN_AREA_M2 = 1e-6
_MERGE_M = 1.5 * _IN  # two packs this close share one stud
_STUD_M = 1.5 * _IN
_LAP_M = 0.125 * _IN  # the least of a stud's face under the beam to count
SEAT_M = 1.0 * _IN  # a beam's soffit sits on a plate top within this


def allowed_gap_in(plates: int) -> float:
    """How far a jack pack may stand off its stud on a plate of ``plates`` courses."""
    return DOUBLE_PLATE_IN if plates >= 2 else CENTRED_IN


def _station(point, origin, direction) -> float:
    return (point[0] - origin[0]) * direction[0] + (point[1] - origin[1]) * direction[1]


def _span(ring, origin, direction) -> tuple[float, float]:
    s = [_station(p, origin, direction) for p in ring]
    return min(s), max(s)


def _axis_frame(wall):
    (x0, y0), (x1, y1) = wall.axis
    run = math.hypot(x1 - x0, y1 - y0) or 1.0
    return (x0, y0), ((x1 - x0) / run, (y1 - y0) / run)


def _packs(plan, index, upper):
    """Jack-pack rings under each carrying header of a BEARING ``upper`` wall."""
    if getattr(plan.by_tag(upper.tag), "structural_role", None) is not StructuralRole.BEARING:
        return
    origin, direction = _axis_frame(upper)
    packs: dict[tuple[str, str], list] = {}
    for m in upper.members:
        match = _JACK.match(m.child_key) if m.category == "jack" else None
        if match is not None:
            packs.setdefault((match["idx"], match["side"]), []).append(m)
    for (idx, _side), jacks in packs.items():
        header = next((m for m in upper.members if m.category == "header"
                       and m.child_key.endswith(f"-{idx}")), None)
        if header is None or not header.opening_tag:
            continue
        lo, hi = _span(member_footprint(header)[0], origin, direction)
        if index.condition(upper, lo, hi).carries:
            yield [member_footprint(j)[0] for j in jacks]


def jack_landings(plan, index, lower, uppers, p0, d) -> tuple[tuple[float, float], ...]:
    """(station, reach) on ``lower``'s framing axis (``p0``, ``d``) per pack needing a stud."""
    tops = [m for m in lower.members
            if m.category == "plate" and m.child_key.startswith("plate-top")]
    if not tops:
        return ()
    under_z = min(m.z0_m for m in tops)
    plates = len({round(m.z1_m, 3) for m in tops})
    shape = union_all([Polygon(member_footprint(m)[0]) for m in tops])
    supports = [_station(m.p0, p0, d) for m in lower.members
                if m.category in FULL_HEIGHT and m.p0 == m.p1 and m.z1_m >= under_z - 0.5 * _IN]
    headers = [Polygon(member_footprint(m)[0]).buffer(1e-6)
               for m in lower.members if m.category == "header"]
    limit = allowed_gap_in(plates) * _IN + 1e-6
    stations: list[tuple[float, float]] = []
    for upper in uppers:
        for rings in _packs(plan, index, upper):
            land = union_all([Polygon(r) for r in rings]).intersection(shape)
            for part in getattr(land, "geoms", [land]):
                if part.is_empty or part.area < _MIN_AREA_M2:
                    continue
                centre = part.centroid
                if any(h.contains(centre) for h in headers):
                    continue
                s = _station((centre.x, centre.y), p0, d)
                if supports and min(abs(s - t) for t in supports) <= limit:
                    continue
                if all(abs(s - t) > _MERGE_M for t, _ in stations):
                    stations.append((s, limit))
    return tuple(sorted(stations))


def posts_above(plan, storey_tag: str) -> tuple:
    """Within-wall posts on the next storey up from ``storey_tag`` in its building."""
    here = plan.storey(storey_tag).elevation.meters
    above = sorted((s for s in plan.storeys_of(plan.building_of(storey_tag))
                    if s.elevation.meters > here), key=lambda s: s.elevation.meters)
    if not above:
        return ()
    return tuple(e for e in plan.storey_elements(above[0].tag)
                 if isinstance(e, Post) and e.within_wall)


def post_landings(posts, lower, p0, d) -> tuple[tuple[float, float], ...]:
    """(station, reach) on ``lower``'s axis per post above with no stud under its footprint."""
    tops = [m for m in lower.members
            if m.category == "plate" and m.child_key.startswith("plate-top")]
    if not tops or not posts:
        return ()
    under_z = min(m.z0_m for m in tops)
    shape = union_all([Polygon(member_footprint(m)[0]) for m in tops])
    supports = [_station(m.p0, p0, d) for m in lower.members
                if m.category in FULL_HEIGHT and m.p0 == m.p1 and m.z1_m >= under_z - 0.5 * _IN]
    stations: list[tuple[float, float]] = []
    for post in posts:
        ring = post_outline(post.position.xy_m, cross_section(post.size))
        land = Polygon(ring).intersection(shape)
        # The post's centre must stand on these plates; an edge lapping a tee is not a landing.
        if (land.is_empty or land.area < _MIN_AREA_M2
                or not shape.buffer(1e-6).contains(Point(post.position.xy_m))):
            continue
        lo, hi = _span(list(land.convex_hull.exterior.coords), p0, d)
        if not any(lo - 1e-9 <= t <= hi + 1e-9 for t in supports):
            stations.append(((lo + hi) / 2.0, (hi - lo) / 2.0))
    return tuple(sorted(stations))


def _beam_pack(line, lower, lo, hi, p0, d):
    """(centre, reach, studs wanted, the full-depth studs there) under ``lo``..``hi`` of a beam
    on ``lower``'s plate; None where it does not lie on it, or a header takes it."""
    tops = [m for m in lower.members
            if m.category == "plate" and m.child_key.startswith("plate-top")]
    if not tops or abs(line.soffit_z - max(m.z1_m for m in tops)) > SEAT_M:
        return None
    land = Polygon(line.ring(lo, hi)).intersection(
        union_all([Polygon(member_footprint(m)[0]) for m in tops]))
    if land.is_empty or land.area < _MIN_AREA_M2:
        return None
    a, b = _span(list(land.convex_hull.exterior.coords), p0, d)
    mid, half = (a + b) / 2, (b - a) / 2
    if any(h0 <= mid <= h1 for h0, h1 in (_span(member_footprint(m)[0], p0, d)
                                          for m in lower.members if m.category == "header")):
        return None
    wanted = math.ceil(line.section.width_m / _STUD_M - 1e-6)
    if abs(line.direction[0] * d[0] + line.direction[1] * d[1]) > 0.7:
        wanted = min(wanted, max(1, int((b - a) / _STUD_M + 1e-6)))
    reach = half + _STUD_M / 2 - _LAP_M
    under_z = min(m.z0_m for m in tops)
    depth = max(cross_section(m.profile).depth_m for m in tops)
    studs = [m for m in lower.members
             if m.category in FULL_HEIGHT and m.p0 == m.p1 and m.z1_m >= under_z - 0.5 * _IN
             and cross_section(m.profile).depth_m >= depth - 1e-4
             and abs(_station(m.p0, p0, d) - mid) <= reach + 1e-6]
    return mid, reach, wanted, studs


def studs_under(line, lower, lo, hi) -> list:
    """The full-height, full-depth studs under ``lo``..``hi`` of a beam on ``lower``'s plate."""
    pack = _beam_pack(line, lower, lo, hi, *_axis_frame(lower))
    return pack[3] if pack is not None else []


def beam_landings(lines, lower, p0, d) -> tuple[tuple[float, float], ...]:
    """(station, reach) on ``lower``'s axis per stud missing from the pack under each beam
    landing: as wide as the beam, or what fits the lap where the beam runs along the wall."""
    out: list[tuple[float, float]] = []
    for line in lines:
        if lower.tag not in line.beam.bearing_refs:
            continue
        for _bearing, lo, hi in line.landings():
            if (pack := _beam_pack(line, lower, lo, hi, p0, d)) is not None:
                mid, reach, wanted, studs = pack
                out.extend([(mid, reach)] * max(0, wanted - len(studs)))
    return tuple(out)


def place_load_studs(requests, blocked, verticals, thickness) -> list[float]:
    """The nearest admissible station to each (station, reach) request.

    Admissible: inside the reach, outside every ``blocked`` (centre, half) band, and at least
    a stud's ``thickness`` off every vertical in ``verticals`` (tight to one is a sister).
    """
    placed: list[float] = []
    for s, reach in requests:
        taken = [*verticals, *placed]

        def ok(c: float, s=s, reach=reach, taken=taken) -> bool:
            return (abs(c - s) <= reach
                    and not any(abs(c - centre) <= half for centre, half in blocked)
                    and not any(abs(c - t) < thickness - 1e-6 for t in taken))

        edges = [c + sign * (half + 1e-4) for c, half in blocked for sign in (-1, 1)]
        candidates = sorted({s, *(t + sign * thickness for t in taken for sign in (-1, 1)),
                             *edges}, key=lambda c: abs(c - s))
        chosen = next((c for c in candidates if ok(c)), None)
        if chosen is None:
            continue
        # A sliver gap to a neighbour is no bay: close it, the stud nailed on as a sister.
        near = min(taken, key=lambda t: abs(t - chosen), default=None)
        if near is not None and 1e-6 < abs(chosen - near) - thickness < thickness:
            sister = near + math.copysign(thickness, chosen - near)
            chosen = sister if ok(sister) else chosen
        placed.append(chosen)
    return placed
