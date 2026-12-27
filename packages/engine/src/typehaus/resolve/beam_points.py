"""What stands on a floor beam as a point, and the floor beside one that runs with the joists.

* A post it supports brings the reactions of the beams naming that post in ``bearing_refs``; a
  stub lying wholly on the post hands down all of its load. The beam takes the whole post, though
  a block may share it.
* A spiral stair's column over it brings the kit's stated weight and 40 psf on every tread and the
  platform.
* A stair whose stringer heads hang on its face brings half its run (``beam_stairs``).
* A flush beam with a floor's joists alongside, where that floor does not name it: the deck over
  it, out to half the clear gap to the next joist each side, or to the deck's edge where there is
  none.

Oracle: ``houses/catlin/notes/spiral_column_load.md``.
"""

from __future__ import annotations

import math
from typing import Any

from shapely.geometry import Point, Polygon

from typehaus.loads import FLOOR_DEAD_LOAD_PSF, FLOOR_LIVE_LOAD_PSF
from typehaus.model.floors import FloorSystem
from typehaus.model.spatial import Stair
from typehaus.model.structure import Post
from typehaus.quantities import M_PER_FT
from typehaus.resolve.beam_stairs import stair_loads
from typehaus.resolve.framing.profiles import cross_section, post_outline
from typehaus.resolve.geometry import circle_outline
from typehaus.resolve.overlay import intersection

_IN = 0.0254
_TAIL_M = 6.0 * _IN  # a stub past its post by more is a cantilever
_LEVEL_M = 0.25 * _IN
_LONE_EDGE_M = 24.0 * _IN  # deck running on further than this with no joist is not told
#: Subfloor and finish between the beam's top and what is lagged down over it.
_SHEET_M = 2.25 * _IN
_MIN_M = 1.0 * _IN

Parts = tuple[float, float, float]


def posts_on(plan: Any, tag: str) -> list[Post]:
    return [e for e in plan.all_elements() if isinstance(e, Post) and e.supported_by == tag]


def post_load(takedown: Any, post: Post) -> Parts | str:
    """(D, L, S) in lb that ``post`` hands down, or why it cannot be walked."""
    total = [0.0, 0.0, 0.0]
    met = False
    for e in takedown.plan.all_elements():
        joists = getattr(e, "joists", None)
        refs = (*(getattr(e, "bearing_refs", None) or ()),
                *(getattr(joists, "bearing_refs", None) or ()))
        if post.tag not in refs and getattr(e, "supported_by", None) != post.tag:
            continue
        other = takedown.lines.get(e.tag)
        if other is None:
            return f"{e.tag} bears on it and is no beam this reads"
        parts = _beam_on_post(takedown, other, post.tag)
        if isinstance(parts, str):
            return parts
        met = True
        total = [a + b for a, b in zip(total, parts, strict=True)]
    return (total[0], total[1], total[2]) if met else "no beam names it in bearing_refs"


def _beam_on_post(takedown: Any, other: Any, post: str) -> Parts | str:
    tag = other.beam.tag
    spans = other.spans()
    if not spans:
        on = other.bearings
        if (len(on) != 1 or on[0].refs != (post,)
                or max(on[0].lo, other.length_m - on[0].hi) > _TAIL_M):
            return f"{tag} neither spans to it nor lies on it"
        loads = takedown.loads(other)
        if isinstance(loads, str):
            return loads
        runs = [(x, 1.0 if x.point else (x.hi - x.lo) / M_PER_FT) for x in loads]
        return (sum(x.dead * n for x, n in runs), sum(x.live * n for x, n in runs),
                sum(x.snow * n for x, n in runs))
    for i, span in enumerate(spans):
        for end, bearing in enumerate((span.left, span.right)):
            if post in bearing.refs:
                parts = takedown.reaction_parts(other, i)
                return parts if isinstance(parts, str) else parts[end]
    return f"{tag} names it and no span of its own ends there"


def spirals_on(plan: Any, model: Any, line: Any) -> list[tuple[Any, Any, bool]]:
    """(authored stair, resolved stair, centred) for each spiral whose foot is on ``line``."""
    body = Polygon(line.ring(0.0, line.length_m))
    out = []
    for stair in model.stairs:
        spiral = getattr(stair, "spiral", None)
        if spiral is None or not -_LEVEL_M <= spiral.column_z0_m - line.top_z <= _SHEET_M:
            continue
        foot = Polygon(circle_outline(
            spiral.center, spiral.base_plate_radius_m or spiral.column_radius_m, 24))
        if intersection(body, foot).area > _MIN_M ** 2:
            authored = plan.by_tag(stair.tag)
            if isinstance(authored, Stair):
                out.append((authored, stair, body.covers(Point(spiral.center))))
    return out


def spiral_load(stair: Stair) -> Parts | str:
    """(D, L, S) in lb on the column, or why it is not known."""
    spec = stair.spiral
    assert spec is not None
    if spec.kit_weight_lb is None:
        return "its kit states no weight (SpiralSpec.kit_weight_lb)"
    treads = (math.pi * (spec.diameter.feet / 2) ** 2
              * spec.tread_count * spec.tread_angle.degrees / 360.0)
    platform = spec.platform_size[0].feet * spec.platform_size[1].feet
    return spec.kit_weight_lb, FLOOR_LIVE_LOAD_PSF * (treads + platform), 0.0


def _deck(floor: Any) -> Any:
    return Polygon(floor.deck_outline, [list(v) for v in floor.open_voids])


def flush_floors(model: Any, line: Any) -> list[tuple[Any, list[Any]]]:
    """(floor, its joists) with joists running along ``line`` at its own top, its deck over it or
    stopping at its face."""
    out = []
    near = Polygon(line.ring(0.0, line.length_m)).buffer(_MIN_M, join_style=2)
    for floor in model.floors:
        if len(floor.deck_outline) < 3:
            continue
        joists = [m for m in floor.members if m.category == "joist" and m.p0 != m.p1
                  and abs(m.z1_m - line.top_z) <= _LEVEL_M and _along(line, m)]
        if joists and intersection(_deck(floor), near).area > 12 * _MIN_M ** 2:
            out.append((floor, joists))
    return out


def beside(plan: Any, model: Any, line: Any) -> list[tuple[float, float, float, str]] | str:
    """(lo, hi, feet of deck, floor) carried by a beam in the joists' own direction."""
    half = line.section.width_m / 2
    out: list[tuple[float, float, float, str]] = []
    body = Polygon(line.ring(0.0, line.length_m))
    for floor, joists in flush_floors(model, line):
        authored = plan.by_tag(floor.tag)
        if isinstance(authored, FloorSystem):
            if authored.joists is not None and line.beam.tag in authored.joists.bearing_refs:
                continue  # counted across its joists
            if authored.service == "deck":
                return f"{floor.tag} is an outdoor deck, whose snow this does not size"
        sides = []
        for m in joists:
            s = sorted((line.station(m.p0), line.station(m.p1)))
            face = cross_section(m.profile).width_m / 2
            offset = _offset(line, m.p0)
            sides.append((math.copysign(max(0.0, abs(offset) - face - half), offset), s[0], s[1]))
        deck = _deck(floor)
        if intersection(deck, body).area <= _MIN_M ** 2:
            if min(abs(g) for g, *_ in sides) > _MIN_M:
                return f"{floor.tag}'s deck stops at its face, and what holds that edge is not told"
            continue  # its own joist stands there
        lo, hi = _extent(line, intersection(deck, body), 0)
        cuts = sorted({lo, hi, *(s for side in sides for s in side[1:] if lo < s < hi)})
        for a, b in zip(cuts, cuts[1:], strict=False):
            if b - a <= _MIN_M:
                continue
            mid, reach = (a + b) / 2, 2 * half
            here = _extent(line, intersection(deck, _band(line, a, b)), 1)
            for sign in (-1, 1):
                here_side = [(abs(g), s0, s1) for g, s0, s1 in sides
                             if math.copysign(1, g) == sign]
                # Past the joists' ends their last bay still hands on to whatever they bear on.
                gaps = ([g for g, s0, s1 in here_side if s0 <= mid <= s1]
                        or [g for g, s0, s1 in here_side
                            if max(s0 - mid, mid - s1) <= _LONE_EDGE_M])
                edge = max(0.0, max(sign * o for o in here) - half)
                if gaps and min(gaps) <= edge:
                    reach += min(gaps) / 2
                elif edge > _LONE_EDGE_M:
                    return (f"{floor.tag}'s deck runs {edge / M_PER_FT:.1f}' past it with no "
                            "joist alongside")
                else:
                    reach += edge
            feet = reach / M_PER_FT
            if out and out[-1][3] == floor.tag and abs(out[-1][2] - feet) < 1e-6:
                out[-1] = (out[-1][0], b, feet, floor.tag)
            else:
                out.append((a, b, feet, floor.tag))
    return out


def _extent(line: Any, shape: Any, axis: int) -> tuple[float, float]:
    """Least and greatest station (0) or offset (1) of a plan shape."""
    points = [p for part in getattr(shape, "geoms", [shape]) if isinstance(part, Polygon)
              for p in part.exterior.coords]
    values = [_offset(line, p) if axis else line.station(p) for p in points]
    return min(values, default=0.0), max(values, default=0.0)


def _band(line: Any, lo: float, hi: float) -> Polygon:
    """Everything square to the beam between two stations."""
    dx, dy = line.direction
    (ax, ay), (bx, by) = line.point(lo), line.point(hi)
    far = 1000.0
    return Polygon([(ax - dy * far, ay + dx * far), (bx - dy * far, by + dx * far),
                    (bx + dy * far, by - dx * far), (ax + dy * far, ay - dx * far)])


def _offset(line: Any, p: Any) -> float:
    """Signed distance of a plan point off the beam's axis."""
    (x0, y0), (dx, dy) = line.axis[0], line.direction
    return float((p[1] - y0) * dx - (p[0] - x0) * dy)


def _along(line: Any, member: Any) -> bool:
    return bool(abs(_offset(line, member.p0) - _offset(line, member.p1)) <= _MIN_M
                and min(line.length_m, max(line.station(member.p0), line.station(member.p1)))
                - max(0.0, min(line.station(member.p0), line.station(member.p1))) > _MIN_M)


def post_seat_in2(line: Any, post: Post) -> float:
    """Square inches of ``post``'s end on the beam."""
    ring = Polygon(post_outline(post.position.xy_m, cross_section(post.size)))
    return float(intersection(ring, Polygon(line.ring(0.0, line.length_m))).area / _IN ** 2)


def beam_points(takedown: Any, line: Any) -> list[tuple[float, float, Parts, str]] | str:
    """Every load here as (lo, hi, (D, L, S), what): lb where ``lo == hi``, else plf."""
    out: list[tuple[float, float, Parts, str]] = []
    tag = line.beam.tag
    for post in posts_on(takedown.plan, tag):
        parts = post_load(takedown, post)
        if isinstance(parts, str):
            return f"{post.tag} stands on {tag}: {parts}"
        s = line.station(post.position.xy_m)
        if post_seat_in2(line, post) <= 0.0 or not 0.0 <= s <= line.length_m:
            return f"{post.tag} names {tag} and does not stand on it"
        out.append((s, s, parts, post.tag))
    for stair, resolved, centred in spirals_on(takedown.plan, takedown.model, line):
        parts = spiral_load(stair)
        if isinstance(parts, str):
            return f"{stair.tag}'s column stands on {tag}: {parts}"
        if not centred:
            return f"{stair.tag}'s column stands partly on {tag}"
        s = line.station(resolved.spiral.center)
        out.append((s, s, parts, stair.tag))
    out.extend(stair_loads(takedown.model, line, takedown.lines.values()))
    strips = beside(takedown.plan, takedown.model, line)
    if isinstance(strips, str):
        return strips
    out.extend((lo, hi, (feet * FLOOR_DEAD_LOAD_PSF, feet * FLOOR_LIVE_LOAD_PSF, 0.0),
                f"{floor} at {feet:.2f}'") for lo, hi, feet, floor in strips)
    return out
