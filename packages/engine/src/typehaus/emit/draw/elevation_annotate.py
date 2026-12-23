"""The ground line and the level datums that elevations and building sections share."""

from __future__ import annotations

from dataclasses import dataclass

from typehaus.emit.draw.elevation_project import ElevationView
from typehaus.emit.draw.lineweights import LIGHT
from typehaus.emit.draw.scene import Polyline, SceneBuilder
from typehaus.emit.draw.typography import level_feet_inches
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.roof_finished import finished_roof_elevations

#: The symmetric band a **section** captures spot elevations in, either side of the cut
#: line. A cut has soil on both sides of it, so 10' each way is the right reach there.
_CAPTURE_BAND_M = 3.048  # 10'

#: How far *outboard* of a facade a spot elevation still describes that facade's ground
#: line. R401.3 authors a second ring ~9' out, perpendicular to the wall and 6" lower — a
#: station about the fall away from the building, not a station along it. Projected onto the
#: wall line it drew a 4" V in the middle of the south elevation. 4' keeps the near ring and
#: drops the far one.
_FACADE_GRADE_BAND_M = 1.2192  # 4'

#: ...and how far *inboard* (behind the facade plane, into the building). Only the slop
#: between the cladding face and a station authored a foot or two off the wall, never
#: enough to reach a courtyard floor or the far side of the house.
_INBOARD_SLACK_M = 0.3048  # 12"

#: How far past the building the ground line runs on, and the air before the first
#: annotation column.
_EXTEND_M = 0.6096  # 24"

def grade_datum(model: ResolvedModel) -> float:
    """The flat ``Site.grade`` datum — what "below grade" is measured against."""
    site = model.plan.project.site
    return site.grade.meters if site.grade is not None else 0.0


def grade_profile_points(model: ResolvedModel, view: ElevationView, plane_depth: float,
                         lo_u: float, hi_u: float, *,
                         band_m: float = _CAPTURE_BAND_M,
                         inboard_slack_m: float = _CAPTURE_BAND_M,
                         ) -> list[tuple[float, float]]:
    """The (u, z) ground profile in **metres**, sampled for one viewing direction.

    ``plane_depth`` is the depth of the plane the ground is being drawn against — a
    facade's dominant cladding plane, or a section's cut station. A spot elevation counts
    when it lies between ``band_m`` *outboard* of that plane and ``inboard_slack_m``
    *behind* it, and when it reads ``kind == "grade"``: the top of a sunken-court floor is
    an elevation of a structure, not of the soil, and a ground line drawn through it dives
    into a courtyard that is nowhere near the wall.

    The two reaches are separate because the two callers are. A **section** cuts earth on
    both sides of the line and takes the symmetric default. An **elevation** looks at a
    wall: ground outboard of it is the ground being drawn, ground far behind it is the far
    side of the house, so :func:`emit_grade_profile` passes the tighter facade pair.

    Fewer than two captured spots is not a failure — it is a flat ground line, at the one
    spot's own elevation, or at ``Site.grade`` when there is none at all (decision 2).
    Extended flat 24" past the building either way.
    """
    site = model.plan.project.site

    captured: list[tuple[float, float, float]] = []
    for spot in site.spot_elevations:
        if spot.kind != "grade":
            continue
        x, y = spot.position.xy_m
        offset = view.depth_of(x, y) - plane_depth
        if -band_m <= offset <= inboard_slack_m:
            captured.append((view.u_of(x, y), spot.elevation.meters, abs(offset)))
    # Two stations at the same u is a tie the drawing has to break, and it must not break it
    # by authoring order: sorting on |offset| makes the one nearest the plane win, which is
    # the one describing this ground.
    captured.sort(key=lambda item: (item[0], item[2]))
    deduped: list[tuple[float, float]] = []
    for u, z, _offset in captured:
        if deduped and abs(u - deduped[-1][0]) < 1e-6:
            continue
        deduped.append((u, z))

    if len(deduped) < 2:
        grade_z = deduped[0][1] if deduped else grade_datum(model)
        points = [(lo_u - _EXTEND_M, grade_z), (hi_u + _EXTEND_M, grade_z)]
    else:
        sample_us = sorted({lo_u - _EXTEND_M, hi_u + _EXTEND_M,
                            *(u for u, _ in deduped if lo_u - _EXTEND_M <= u <= hi_u + _EXTEND_M)})
        points = [(u, interpolate_profile(deduped, u)) for u in sample_us]
    return points


def facade_grade_points(model: ResolvedModel, view: ElevationView, facade_depth: float,
                        lo_u: float, hi_u: float) -> list[tuple[float, float]]:
    """The ground line along one facade: a station 9' out or 20' behind is other ground."""
    return grade_profile_points(model, view, facade_depth, lo_u, hi_u,
                                band_m=_FACADE_GRADE_BAND_M, inboard_slack_m=_INBOARD_SLACK_M)


def emit_grade_hatch(b: SceneBuilder, points: list[tuple[float, float]]) -> None:
    """45° tick hatching below the grade line (the standard grade-hatch convention)."""
    if len(points) < 2:
        return
    tick_spacing_m = 0.6096  # 24"
    u = points[0][0]
    while u <= points[-1][0]:
        z = interpolate_profile(points, u)
        b.add(Polyline(points=((u / M_PER_IN, z / M_PER_IN),
                               ((u - 0.15) / M_PER_IN, (z - 0.15) / M_PER_IN)),
                       layer="L-SITE-GRAD", lineweight=LIGHT))
        u += tick_spacing_m


def interpolate_profile(points: list[tuple[float, float]], u: float) -> float:
    """Linear interpolation along a (u, z) profile, flat outside its ends."""
    if u <= points[0][0]:
        return points[0][1]
    for (u0, z0), (u1, z1) in zip(points, points[1:], strict=False):
        if u0 <= u <= u1:
            t = 0.0 if abs(u1 - u0) < 1e-9 else (u - u0) / (u1 - u0)
            return z0 + t * (z1 - z0)
    return points[-1][1]


@dataclass(frozen=True)
class Level:
    """One horizontal datum, after coincident lines have been merged into one marker."""

    z_m: float
    labels: tuple[str, ...]
    #: Sub-captions printed under the elevation (the ridge's "T.O. RAFTER", a FIN. FLR tier).
    notes: tuple[str, ...] = ()


def merged_levels(model: ResolvedModel) -> list[Level]:
    """Grade, each storey's floor and top-of-plate, and the ridge — coincident lines merged."""
    named: list[tuple[str, float, tuple[str, ...]]] = [("GRADE", grade_datum(model), ())]
    # One caption per LEVEL, not per storey. A storey is a datum within one building, so four
    # of catlin's stand on the basement's: naming each produced the caption "BASEMENT FLOOR /
    # G-FOUNDATION FLOOR / COURT-LOW FLOOR / YARD-LOW FLOOR", which says four times over what
    # a datum line exists to say once. The level is named for the floor a reader knows.
    #
    # The plate is the PRIMARY storey's: an accessory building's own plate is a real datum,
    # but one a section CUT THROUGH THAT BUILDING should caption (court walls topped at grade
    # printed "BASEMENT T.O. PLATE 0'-1"").
    for primary, _here in model.plan.levels():
        named.append((f"{primary.tag.upper()} FLOOR", primary.elevation.meters, ()))
        own = [wall for wall in model.walls if wall.storey == primary.tag]
        platform = [w.plate_top_z_m for w in own if w.plate_top_z_m is not None]
        # Under a pitched roof no wall is platform-framed; the eave plate is then the LOWEST
        # flat top (the ridge-bearing wall's soffit is not the level's plate).
        # A wall that tops out at the floor is the floor's foundation: it has no plate here.
        flat = [w.z1_m for w in own if w.top_z0_m is None and w.top_z1_m is None
                and w.z1_m > primary.elevation.meters + M_PER_IN]
        # A basement's joists bear on the foundation sill, not on its partitions' plates.
        hosts = {wall.tag for wall in own}
        sills = [s.z1_m for s in model.solids if s.category == "sill_plate"
                 and s.host_ref in hosts and s.z0_m > primary.elevation.meters]
        plate = (max(sills) if sills else max(platform) if platform
                 else min(flat) if flat else None)
        if plate is not None:
            name = "SILL PLATE" if sills else "PLATE"
            named.append((f"{primary.tag.upper()} T.O. {name}", plate, ()))
    if model.roofs:
        # The finished roof surface at the peak (F4-104), the rafter-top plane under it.
        peaks = [(finished_roof_elevations(model, roof)[1], roof.ridge_z_m)
                 for roof in model.roofs]
        surface, rafter = max(peaks)
        named.append(("RIDGE", surface, (f"T.O. RAFTER {feet_inches_signed(rafter)}",)))

    out: list[Level] = []
    for label, z, notes in sorted(named, key=lambda item: item[1]):
        # Merge only what prints as one elevation. Two datums an inch apart *are* two datums,
        # and folding them under one "EL." would state a number that is wrong for one of
        # them; the dodge below is what keeps their labels off each other.
        if out and feet_inches_signed(z) == feet_inches_signed(out[-1].z_m):
            previous = out.pop()
            out.append(Level(z_m=previous.z_m, labels=previous.labels + (label,),
                             notes=previous.notes + notes))
            continue
        out.append(Level(z_m=z, labels=(label,), notes=notes))
    return out


def feet_inches_signed(z_m: float) -> str:
    """A level to 1/16" (F3-106): the 108 1/8" plate prints 9'-0 1/8", the slab -9'-1 7/16"."""
    return level_feet_inches(z_m / M_PER_IN)
