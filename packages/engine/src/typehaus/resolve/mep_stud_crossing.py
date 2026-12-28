"""Where in a stud a run's leg really passes: the plan half of R602.6's 5/8" edge rule.

``mep_bore_geometry.leg_crossings`` says which studs a leg meets; this says how much wood is
left beside it. Worked by hand in ``houses/catlin/notes/framing_bore_limits.md`` §17.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace

from typehaus.quantities import M_PER_IN

#: Overlap up to this is a drawing tangency, not a cut (``framing_envelope.TOLERANCE_M``).
TOUCH_M = 0.125 * M_PER_IN
_EPS = 1e-9

Point = tuple[float, float]


@dataclass(frozen=True)
class StudCrossing:
    """How a leg meets one stud.

    ``manner``: ``"bore"`` a hole through the stud's thickness, ``"face"`` through its narrow
    face (a run across the wall), ``"length"`` a slot up it (a riser), ``"touch"`` a tangency.
    ``offset_in`` is the hole's effective offset from the stud's centre across its depth, so
    ``depth / 2 - offset - radius`` is the wood left at the nearer edge, at an angle too.
    ``reach_m`` is the run's extent across the stud's depth, from its centre; ``in_band`` says
    it stays between the faces of the wall's own studs, where a cut out of a staggered stud's inner
    edge is a notch with the pipe still inside the cavity.
    """

    manner: str
    offset_in: float
    reach_m: tuple[float, float] = (0.0, 0.0)
    in_band: bool = False
    #: How deep the cut goes from the edge it breaks out of; None where it stays inside.
    notch_in: float | None = None


def stud_crossing(centre: Point, orient: Point | None, thickness_m: float, depth_m: float,
                  a: Point, b: Point, rise_m: float, radius_m: float) -> StudCrossing | None:
    """The leg ``a``-``b`` against a stud; None where the stud's own direction is not known."""
    norm = math.hypot(*orient) if orient else 0.0
    if norm < _EPS or thickness_m <= 0 or depth_m <= 0:
        return None
    ux, uy = orient[0] / norm, orient[1] / norm  # type: ignore[index]
    half_t, half_d = thickness_m / 2, depth_m / 2

    def local(p: Point) -> Point:
        dx, dy = p[0] - centre[0], p[1] - centre[1]
        return dx * ux + dy * uy, dy * ux - dx * uy

    (s0, v0), (s1, v1) = local(a), local(b)
    travel = math.hypot(s1 - s0, v1 - v0)
    along = abs(s1 - s0) / travel if travel > _EPS else 1.0
    # The stretch of the axis beside the stud: over its thickness for a leg along the wall,
    # over its depth for one across it, each grown by the radius.
    first, last = _clip(s0, s1, half_t + radius_m)
    low, high = _clip(v0, v1, half_d + radius_m)
    first, last = max(first, low), min(last, high)
    if first > last:
        return StudCrossing("touch", 0.0)
    ends = [(s0 + t * (s1 - s0), v0 + t * (v1 - v0)) for t in (first, last)]
    into_t = min(half_t, max(s for s, _ in ends) + radius_m) \
        - max(-half_t, min(s for s, _ in ends) - radius_m)
    into_d = min(half_d, max(v for _, v in ends) + radius_m) \
        - max(-half_d, min(v for _, v in ends) - radius_m)
    if min(into_t, into_d) <= TOUCH_M + _EPS:
        return StudCrossing("touch", 0.0)
    if abs(rise_m) > travel and _climb(rise_m, travel, first, last) \
            > 2 * radius_m + thickness_m + _EPS:
        return StudCrossing("length", 0.0)
    if travel > _EPS and along < math.sqrt(0.5) and not min(s0, s1) <= -half_t < half_t \
            <= max(s0, s1):
        return StudCrossing("face", 0.0)
    if along < 0.1:  # through both side faces, but so nearly square that it runs the depth
        return StudCrossing("face", 0.0)
    near, far = _clip(s0, s1, half_t)
    if near > far:  # the leg stops short of the stud and only its end reaches in
        near = far = 0.0 if abs(s0) < abs(s1) else 1.0
    across = [v0 + t * (v1 - v0) for t in (near, far)]
    out, wide = max(map(abs, across)), radius_m / along
    reach = min(across) - wide, max(across) + wide
    # From the broken edge to the cut's far side, which at an angle is at the other face.
    cuts = [half_d + side * v for side, v, past in
            ((-1, reach[0], reach[1]), (1, reach[1], -reach[0])) if past > half_d]
    return StudCrossing("bore", (out + wide - radius_m) / M_PER_IN, reach,
                        notch_in=max(cuts) / M_PER_IN if cuts else None)


def within_framing(crossing: StudCrossing, centre: Point, orient: Point,
                   studs: list[tuple[Point, float]]) -> StudCrossing:
    """``crossing`` marked ``in_band`` when its run stays between the outermost faces of
    ``studs``, each a centre and a half depth, all facing the way this one does."""
    norm = math.hypot(*orient)
    ux, uy = orient[0] / norm, orient[1] / norm
    faces = [(p[1] - centre[1]) * ux - (p[0] - centre[0]) * uy + side * half
             for p, half in studs for side in (-1, 1)]
    low, high = crossing.reach_m
    return replace(crossing, in_band=low >= min(faces) - _EPS and high <= max(faces) + _EPS)


def _clip(p: float, q: float, half: float) -> tuple[float, float]:
    """The part of ``p..q``, as fractions of it, inside ``-half..half``."""
    if abs(q - p) < _EPS:
        return (0.0, 1.0) if abs(p) <= half else (1.0, 0.0)
    first, last = sorted(((-half - p) / (q - p), (half - p) / (q - p)))
    return max(0.0, first), min(1.0, last)


def _climb(rise_m: float, travel: float, first: float, last: float) -> float:
    return abs(rise_m) if travel < _EPS else abs(rise_m) * (last - first)
