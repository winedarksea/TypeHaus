"""Where a run's leg meets a wall's framing members: the shapely half of the bore rules.

:mod:`typehaus.resolve.mep_bores` holds the scalar limits (R502.8.1, R602.6, R602.6.1);
this module measures what a run would cut — which members, at what station and z, and how
much of the diameter each gives up — so the check and the router read one geometry.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from typehaus.planmath import nearest_on_segment
from typehaus.quantities import M_PER_IN
from typehaus.resolve.geometry import wall_frame
from typehaus.resolve.mep_stud_crossing import StudCrossing, stud_crossing, within_framing

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.resolve.model import FramedMember, ResolvedWall


#: The member categories a run's leg can be measured against. A ``header`` is here and was
#: not until 2026-09-19: the list was the reason a run over a door met nothing at all, and
#: silence is the one verdict a member carrying an opening's whole tributary load may not
#: get. It is graded by ``mep_bores.header_bore``, which is NOT R602.6 — see that function.
_CUTTABLE_CATEGORIES = ("stud", "king", "jack", "cripple", "plate", "sill", "header")
#: A run resting ON a member's face cuts nothing: a joist-bay duct on the soffit over a
#: bearing wall's top plate, which meets that soffit exactly (decision #110).
_FACE_CONTACT_M = 1e-6


@dataclass(frozen=True)
class MemberCut:
    """One place a run's leg meets one wall member, and what it would have to cut.

    ``diameter_in`` is the hole the run's outside needs; ``through_in`` is how much of it
    the member gives up here — a 4" duct 0.25" above a header's top takes a 1.75" NOTCH, not
    a 4" bore. Equal wherever the run passes wholly inside the z band, the ordinary case.

    ``station`` is where the run MEETS the member, never the member's own centroid: a
    header's centroid is its midspan, and a hole's cost to a bending member is a question
    about where along the span it sits.
    """

    member_key: str
    category: str  # "stud" | "plate" | "king" | "jack" | "cripple" | "sill" | "header"
    profile: str
    station: tuple[float, float]
    z_m: float
    diameter_in: float
    through_in: float
    #: The authored opening this member was framed around, where it has one — a header
    #: naming its door, so a consumer can reach that opening's own hole chart.
    opening_tag: str | None = None
    #: Distance along a HORIZONTAL member from the crossing to its nearer END, metres. A
    #: hole chart is indexed on distance from the BEARING, which is this less the bearing
    #: inset; the inset belongs to whoever knows the opening's width, not to this reading.
    from_end_m: float = 0.0
    #: The member's own length, metres — the other half of that arithmetic.
    member_length_m: float = 0.0
    #: Clear wood between the hole's edge and the NEARER of the member's two z faces. The
    #: depth half of a chart's hole zone is stated against exactly this.
    edge_clear_in: float = 0.0
    #: The member's z band, metres: a VERTICAL member's own length (``member_length_m`` is
    #: plan length, 0 for a stud). What tells a 5 3/4" cripple from a stud.
    member_height_m: float = 0.0
    #: A HORIZONTAL member whose both long faces the run's envelope meets: it crosses the
    #: plate's whole width (``plate_remnant`` skips it: no edge is left to measure).
    spans_width: bool = False
    #: A plate's: the full-thickness width the whole crossing takes, every leg together
    #: (``mep_plate_loss``). ``None`` where only one leg was read.
    lost_in: float | None = None
    #: A STUD's: how the run passes through it and how far off its centre
    #: (``mep_stud_crossing``). ``None`` where it was not or could not be measured.
    crossing: StudCrossing | None = None


def leg_crossings(wall: ResolvedWall, a: tuple[float, float], b: tuple[float, float],
                  za: float, zb: float, radius_m: float,
                  half_height_m: float | None = None) -> list[MemberCut]:
    """Every stud and plate of ``wall`` this one leg of a run would have to cut.

    ``radius_m`` is the run's half-width across it in plan and ``half_height_m`` its
    vertical half-height, equal for a round run (the default). A rectangular duct is its
    real pair (``mep_envelopes.run_sections``), never its larger side both ways: a 10x18
    return read as 9" across reached a header 4" past its face. A riser has no run
    direction, so its plan footprint takes the larger of the two.

    **The actual stud positions, never "the wall is empty".** A staggered wall is the case
    this exists for: its studs alternate between two rows, so a run down the middle of a
    2x6 plate misses half of them and bores the other half, and a rule applied to "the
    wall" cannot express that. ``ResolvedWall.members`` already carries each stud's own
    plan point and its ``orient``, so the question is answered against the framing that
    resolved rather than against a spacing.

    A member is crossed when the run's inflated plan line meets the member's own plan
    rectangle AND the run's elevation there is inside the member's z band. Both, for the
    same reason ``mep_crossings.leg_crossings`` needs both: a run passing over a wall's
    plate is not boring it. **The station is the meeting, not the member** — the run's axis
    where it lies inside it. A stud's centroid IS that point, so nothing moved there; a
    header's is its midspan, which was a wrong z and a station no hole chart can be read at.
    """
    from shapely.geometry import LineString, Point

    from typehaus.resolve.framing.profiles import cross_section

    half_z = radius_m if half_height_m is None else half_height_m
    plan_half = max(radius_m, half_z) if a == b else radius_m
    axis = Point(a) if a == b else LineString([a, b])
    swept = axis.buffer(plan_half)
    if a == b and abs(radius_m - half_z) > 1e-6:
        # A rectangular riser in a wall is a stack laid in the cavity: its long side runs
        # along the wall, its short side is what each plate and stud gives up.
        swept = _riser_rect(wall, a, max(radius_m, half_z), min(radius_m, half_z))
        plan_half = min(radius_m, half_z)
    out: list[MemberCut] = []
    for member in wall.members:
        if member.category not in _CUTTABLE_CATEGORIES:
            continue
        section = cross_section(member.profile)
        shape = member_plan_shape(member, section)
        if shape is None:
            continue
        overlap = swept.intersection(shape)
        if overlap.is_empty:
            continue
        # The axis, falling back to the envelope where only the envelope grazes: an
        # envelope clipped by the member's END drags its own centroid inward.
        axis_in = axis.intersection(shape)
        centre = (overlap if axis_in.is_empty else axis_in).centroid
        top = member.z1_m if member.z1_m is not None else wall.z1_m
        if tuple(a) == tuple(b):
            # A riser occupies its whole z range at one plan point; its midpoint is not
            # where it meets anything (DU-ERV-RISER-EXH's fell 0.9" above W-M-MECH-S).
            low, high = min(za, zb), max(za, zb)
            if (high + half_z <= member.z0_m + _FACE_CONTACT_M
                    or low - half_z >= top - _FACE_CONTACT_M):
                continue
            z = min(max((member.z0_m + top) / 2.0, low), high)
            rise_m = min(high, top) - max(low, member.z0_m)
        else:
            z = _z_at(a, b, za, zb, (centre.x, centre.y))
            rise_m = zb - za
            if not (member.z0_m - half_z + _FACE_CONTACT_M < z
                    < top + half_z - _FACE_CONTACT_M):
                continue
        # The hole a stud gives up is the run's width across it; a plate or header gives
        # up its height; a riser its whole plan section.
        if tuple(a) == tuple(b):
            diameter_m = 2.0 * plan_half
        elif member.p0 == member.p1:
            diameter_m = 2.0 * radius_m
        else:
            diameter_m = 2.0 * half_z
        length_m = ((member.p1[0] - member.p0[0]) ** 2
                    + (member.p1[1] - member.p0[1]) ** 2) ** 0.5
        from_end_m = min(
            ((centre.x - member.p0[0]) ** 2 + (centre.y - member.p0[1]) ** 2) ** 0.5,
            ((centre.x - member.p1[0]) ** 2 + (centre.y - member.p1[1]) ** 2) ** 0.5)
        out.append(MemberCut(member_key=member.child_key, category=member.category,
                             profile=member.profile, station=(centre.x, centre.y),
                             z_m=z, diameter_in=diameter_m / M_PER_IN,
                             through_in=_through_in(a, b, za, zb, z, half_z, diameter_m,
                                                    member.z0_m, top),
                             opening_tag=member.opening_tag,
                             from_end_m=from_end_m, member_length_m=length_m,
                             edge_clear_in=max(0.0, min(z - half_z - member.z0_m,
                                                        top - z - half_z)) / M_PER_IN,
                             member_height_m=top - member.z0_m,
                             spans_width=_spans_width(swept, member, section),
                             crossing=_crossing(wall, member, section, a, b, rise_m, plan_half)))
    return out


def _crossing(wall: ResolvedWall, member: FramedMember, section: Any, a: tuple[float, float],
              b: tuple[float, float], rise_m: float, half_m: float) -> StudCrossing | None:
    """How the leg meets one upright member; None for a plate, or a stud with no direction."""
    from typehaus.resolve.framing.profiles import cross_section

    if member.p0 != member.p1:
        return None
    found = stud_crossing(member.p0, member.orient, section.width_m, section.depth_m,
                          a, b, rise_m, half_m)
    if found is None or found.manner != "bore" or member.orient is None:
        return found
    ux, uy = member.orient
    # The wall's own studs only: a deeper jack at one opening does not thicken the wall.
    alike = [(m.p0, sized.depth_m / 2) for m in wall.members
             if m.category == "stud" and m.p0 == m.p1 and m.orient is not None
             and abs(m.orient[0] * uy - m.orient[1] * ux) < 1e-3
             and (sized := cross_section(m.profile)) is not None]
    return within_framing(found, member.p0, member.orient, alike) if alike else found


def _riser_rect(wall: ResolvedWall, at: tuple[float, float], along: float,
                across: float) -> Any:
    from shapely.geometry import Polygon

    _origin, (tx, ty), _normal, _length = wall_frame(wall)
    return Polygon([(at[0] + s * along * tx - k * across * ty,
                     at[1] + s * along * ty + k * across * tx)
                    for s, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))])


def _spans_width(swept: Any, member: FramedMember, section: Any) -> bool:
    """Whether ``swept`` meets both long faces of a horizontal member's plan rectangle."""
    from shapely.geometry import LineString

    if member.p0 == member.p1:
        return False
    (x0, y0), (x1, y1) = member.p0, member.p1
    length = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
    half = max(section.width_m, section.depth_m) / 2.0
    nx, ny = -(y1 - y0) / length * half, (x1 - x0) / length * half
    return all(swept.intersects(LineString([(x0 + s * nx, y0 + s * ny),
                                            (x1 + s * nx, y1 + s * ny)]))
               for s in (1.0, -1.0))


def _through_in(a: tuple[float, float], b: tuple[float, float], za: float, zb: float,
                z: float, half_z: float, diameter_m: float, z0_m: float,
                top_m: float) -> float:
    """How deep into the member's z band the run's own envelope reaches (→ ``MemberCut``).

    A RISER — a leg whose rise beats its plan travel — crosses the member the long way and
    takes its whole diameter out of it. A level leg takes only the part of its OD band
    inside the member, which clipped at the top is a notch off the top face.
    """
    diameter_in = diameter_m / M_PER_IN
    plan_m = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
    if abs(zb - za) > plan_m:
        return diameter_in
    inside = min(z + half_z, top_m) - max(z - half_z, z0_m)
    if inside >= 2.0 * half_z - 1e-9:  # contained: snap, or ulps read as a notch
        return diameter_in
    return max(0.0, inside) / M_PER_IN


def member_plan_shape(member: FramedMember, section: Any) -> Any:
    """A framing member's own plan rectangle, from its axis and its section.

    A stud is a vertical: ``p0 == p1``, and its ``orient`` is the wall direction, so the
    rectangle is its 1 1/2" thickness ALONG the wall by its 5 1/2" depth ACROSS it. A plate
    is horizontal and its axis is the wall run, so the rectangle is its length by its width.
    """
    from shapely.geometry import LineString, Polygon

    if section is None:
        return None
    if member.p0 == member.p1:
        orient = member.orient or (1.0, 0.0)
        norm = (orient[0] ** 2 + orient[1] ** 2) ** 0.5 or 1.0
        ux, uy = orient[0] / norm, orient[1] / norm
        nx, ny = -uy, ux
        # `width_m` is the member's 1 1/2" face and `depth_m` its 5 1/2" — the convention
        # `cross_section` documents — so along the wall is the width and across is the depth.
        half_along, half_across = section.width_m / 2.0, section.depth_m / 2.0
        cx, cy = member.p0
        corners = [(cx + ux * sa * half_along + nx * sc * half_across,
                    cy + uy * sa * half_along + ny * sc * half_across)
                   for sa, sc in ((1, 1), (1, -1), (-1, -1), (-1, 1))]
        return Polygon(corners)
    return LineString([member.p0, member.p1]).buffer(
        max(section.width_m, section.depth_m) / 2.0, cap_style=2)


def _z_at(a: tuple[float, float], b: tuple[float, float], za: float, zb: float,
          point: tuple[float, float]) -> float:
    if tuple(a) == tuple(b):
        return (za + zb) / 2.0
    _distance, t = nearest_on_segment(point, a, b)
    return za + t * (zb - za)
