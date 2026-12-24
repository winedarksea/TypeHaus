"""A roof truss in section: chords, heel and webs, drawn from its ``TrussShape``.

The engine resolves ONE member per truss, an envelope from bearing to bearing and plate top
to ridge (``roof_gable.truss_member``). Cut, that envelope is a solid box filling the attic
with wood that is not there. This is the section twin of ``ui/src/three/roofTruss.ts``: the
chord depth, heel, tails and gable flag are model; the fink web pattern is the one drawing
convention, as it is in the viewer. The top chord's TOP edge lies on the roof plane
(``truss_heel_lift_m`` put the deck at plate + heel at the member's end, the outside face of
bearing — decision #108), so the deck sits on it.
"""

from __future__ import annotations

import math

from typehaus.emit.draw.lineweights import PROFILE
from typehaus.emit.draw.scene import Hatch, Polyline
from typehaus.emit.draw.section_clip import clip_polygon
from typehaus.quantities import M_PER_IN
from typehaus.resolve.framing.truss_sticks import truss_sticks

#: Ends the tag of each stick: the building section keeps its cut line off them.
STICK = "/truss"


def emit_truss_cut(b, member, section, plane, crop, uid, tag, pattern, material,
                   is_cut: bool, sticks=None) -> bool:
    """Draw ``member`` as its sticks; ``False`` hands an oblique truss back to the envelope.

    Along its span (the cut runs down the truss), every stick is drawn in elevation, tails
    included — but only when the envelope itself is cut (``is_cut``). Across it, each stick
    the station crosses is a cut face one truss thick. ``sticks`` replaces the roof truss's
    own (``section_floor_truss`` passes a floor truss's).
    """
    if sticks is None:
        sticks = truss_sticks(member, section)
    along = [member.p1[i] - member.p0[i] for i in (0, 1)]
    if abs(along[plane.perp_index]) < 1e-9:
        if not is_cut:
            return True
        start, sign = member.p0[plane.u_index], math.copysign(1.0, along[plane.u_index])
        for stick in sticks:
            _emit_polygon(b, [(start + sign * s, z) for (s, z) in stick], crop, uid, tag,
                          pattern, material)
        return True
    if abs(along[plane.u_index]) > 1e-9:
        return False
    station = (plane.station_m - member.p0[plane.perp_index]) * math.copysign(
        1.0, along[plane.perp_index])
    centre, width = member.p0[plane.u_index], section.width_m
    for stick in sticks:
        band = z_at(stick, station)
        if band is None:
            continue
        u0, u1 = centre - width / 2.0, centre + width / 2.0
        _emit_polygon(b, [(u0, band[0]), (u1, band[0]), (u1, band[1]), (u0, band[1])],
                      crop, uid, tag, pattern, material)
    return True


def z_at(polygon, s: float) -> tuple[float, float] | None:
    """The z range a convex polygon covers on the vertical line at ``s``."""
    zs = []
    for index, (s1, z1) in enumerate(polygon):
        s0, z0 = polygon[index - 1]
        if min(s0, s1) <= s <= max(s0, s1) and abs(s1 - s0) > 1e-12:
            zs.append(z0 + (z1 - z0) * (s - s0) / (s1 - s0))
    if len(zs) < 2 or max(zs) - min(zs) < 1e-9:
        return None
    return min(zs), max(zs)


def _emit_polygon(b, polygon, crop, uid, tag, pattern, material) -> None:
    clipped = clip_polygon(polygon, crop)
    if len(clipped) < 3:
        return
    points = tuple((u / M_PER_IN, z / M_PER_IN) for (u, z) in clipped)
    b.add(Polyline(points=points, layer="S-FRAM", closed=True, lineweight=PROFILE,
                   uid=uid, tag=f"{tag}{STICK}"))
    b.add(Hatch(boundary=points, pattern=pattern, layer="A-WALL-PATT",
                uid=uid, material=material or "spf"))
