"""A roof truss's chords, heel and webs as sticks in its own plane, off its ``TrussShape``.

The engine resolves ONE member per truss, an envelope from bearing to bearing. The chord depth,
heel, tails and gable flag are model; the web pattern is the drawing convention the viewer
shares (``ui/src/three/roofTruss.ts``). Read by the section cut and by the sheets over a gable.
"""

from __future__ import annotations

import math

from typehaus.quantities import M_PER_IN

# The viewer's constants (roofTruss.ts), so the two drawings agree on the pattern.
_DEFAULT_CHORD_M = 3.5 * M_PER_IN
_FINK_PANEL_FRACTION = 1 / 3
_TOP_CHORD_PANEL_FRACTION = 1 / 4
#: The order states it (S-001 truss criteria): it backs the gable's sheet joints (#183).
GABLE_STUD_SPACING_M = 16 * M_PER_IN
_MIN_GABLE_STUD_M = 1.5 * M_PER_IN


def top_chord_frame(member, section) -> tuple[float, float, float, float]:
    """``(chord, heel, slope, plumb_depth)``: the top chord's top edge stands ``heel`` over
    the plate at the member's ends (the outside faces of bearing) and rises at ``slope``.

    A heel that would not fit under the apex falls back to a chord's depth, as in the viewer.
    """
    chord = section.flange_thickness_m or _DEFAULT_CHORD_M
    rise = member.z1_m - member.z0_m
    heel = member.truss.heel_m if member.truss.heel_m < rise else chord
    slope = (rise - heel) / (math.dist(member.p0, member.p1) / 2.0)
    return chord, heel, slope, chord * math.sqrt(1.0 + slope * slope)


def truss_sticks(member, section) -> list[list[tuple[float, float]]]:
    """Each stick as a polygon in the truss plane: ``s`` from the p0 bearing, ``z`` absolute."""
    shape = member.truss
    span = math.dist(member.p0, member.p1)
    rise = member.z1_m - member.z0_m
    if shape is None or span < 1e-9 or rise < 1e-9:
        return []
    chord, heel, slope, plumb_depth = top_chord_frame(member, section)
    web = section.web_thickness_m or section.width_m
    half = span / 2.0
    z0 = member.z0_m

    def top(s: float) -> float:
        return z0 + heel + slope * min(s, span - s)

    def under(s: float) -> float:
        return top(s) - plumb_depth

    sticks = [[(0.0, z0), (span, z0), (span, z0 + chord), (0.0, z0 + chord)]]
    for (a, b_) in ((-shape.tail_lo_m, half), (half, span + shape.tail_hi_m)):
        sticks.append([(a, under(a)), (b_, under(b_)), (b_, top(b_)), (a, top(a))])
    floor = z0 + chord
    # The raised heel: the vertical the plant plates at each bearing under the top chord.
    if under(0.0) - floor > web:
        for (a, b_) in ((0.0, web), (span - web, span)):
            sticks.append([(a, floor), (b_, floor), (b_, under(b_)), (a, under(a))])
    if under(half) - floor < web:
        return sticks
    if shape.gable:
        s = GABLE_STUD_SPACING_M
        while s < span - 1e-9:
            if under(s) - floor >= _MIN_GABLE_STUD_M:
                sticks.append(bar((s, floor), (s, under(s)), web))
            s += GABLE_STUD_SPACING_M
        return sticks
    apex = (half, under(half))
    if under(span * _FINK_PANEL_FRACTION) - floor < web:
        sticks.append(bar((half, floor), apex, web, web / 2.0))
        return sticks
    for side in (-1.0, 1.0):
        foot = (half + side * span * (0.5 - _FINK_PANEL_FRACTION), floor)
        s_top = half + side * span * (0.5 - _TOP_CHORD_PANEL_FRACTION)
        sticks.append(bar(foot, apex, web, web / 2.0))
        sticks.append(bar(foot, (s_top, under(s_top)), web, web / 2.0))
    return sticks


def bar(a, b, thickness, overrun=0.0) -> list[tuple[float, float]]:
    """A stick of ``thickness`` between two plane points, grown ``overrun`` at each end."""
    ds, dz = b[0] - a[0], b[1] - a[1]
    length = math.hypot(ds, dz)
    ts, tz = ds / length, dz / length
    ns, nz = -tz * thickness / 2.0, ts * thickness / 2.0
    a = (a[0] - ts * overrun, a[1] - tz * overrun)
    b = (b[0] + ts * overrun, b[1] + tz * overrun)
    return [(a[0] - ns, a[1] - nz), (b[0] - ns, b[1] - nz),
            (b[0] + ns, b[1] + nz), (a[0] + ns, a[1] + nz)]
