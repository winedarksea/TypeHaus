"""R807.1 and R402.2.4 under a truss roof: the attic sits on the top storey's ceiling.

A truss's bottom chord is the ceiling, so the attic floor is the plate top plus the chord,
no stair reaches it, and only an ``AtticAccess`` cut between two chords does.
"""

from __future__ import annotations

from shapely.geometry import LineString, Polygon

from typehaus.checks.code.mn_residential._common import SF_PER_M2, _fail, _pass, _unknown
from typehaus.findings import Finding
from typehaus.model.attic_access import AtticAccess
from typehaus.quantities import inch
from typehaus.resolve.framing.profiles import cross_section, truss_chord_depth_m
from typehaus.resolve.framing.roof_gable import ROOF_TRUSS_CATEGORY
from typehaus.resolve.model import ResolvedModel, ResolvedRoof
from typehaus.resolve.roof_geometry import (
    roof_headroom_areas,
    roof_structure_framing,
    roof_underside_at,
    roof_underside_depth_m,
)

_CID, _CODE = "code.R807_1_attic_access", "R807.1"
_MIN_HEIGHT = inch(30).meters  # R807.1 applicability, and the headroom above the opening
_MIN_SHORT, _MIN_LONG = inch(22).meters, inch(30).meters  # R807.1 rough opening
_IN = 0.0254


def attic_floor_z(model: ResolvedModel, roof: ResolvedRoof) -> float | None:
    """Top of the bottom chord: the plate the truss bears on plus the chord's depth."""
    spec = roof_structure_framing(model, roof)
    if spec is None or roof.bearing_z_m is None:
        return None
    return roof.bearing_z_m + truss_chord_depth_m(spec)


def accesses(model: ResolvedModel, storey: str) -> list[AtticAccess]:
    return [e for e in model.plan.storey_elements(storey) if isinstance(e, AtticAccess)]


def trussed_attic_access(model: ResolvedModel, storey: str,
                         roofs: list[ResolvedRoof]) -> list[Finding]:
    area_sf = 0.0
    for roof in roofs:
        floor_z, depth = attic_floor_z(model, roof), roof_underside_depth_m(model, roof)
        if floor_z is None or depth is None:
            return [_unknown(_CID, f"{roof.tag} has no resolved bearing to set its truss "
                             "attic's floor on", (roof.tag,), _CODE)]
        area_sf += roof_headroom_areas(roof.footprint, roof, floor_z,
                                       _MIN_HEIGHT + depth)[1] * SF_PER_M2
    if area_sf < 30.0:
        return [_pass(_CID, f"truss attic has {area_sf:.0f} sf at 30\" of height — under the "
                      "30 sf R807.1 threshold, so no access is required", _CODE)]
    hatches = accesses(model, storey)
    if not hatches:
        return [_fail(_CID, f"truss attic has {area_sf:.0f} sf at 30\" of height and no "
                      f"ceiling access; a stair to {storey} stops at the ceiling, and R807.1 "
                      "requires a 22\" x 30\" opening", (storey,), _CODE)]
    return [_grade(model, storey, roofs, hatch, area_sf) for hatch in hatches]


def _grade(model: ResolvedModel, storey: str, roofs: list[ResolvedRoof],
           hatch: AtticAccess, area_sf: float) -> Finding:
    ring = [p.xy_m for p in hatch.outline]
    hole = Polygon(ring)
    xs, ys = [v[0] for v in ring], [v[1] for v in ring]
    short, long = sorted((max(xs) - min(xs), max(ys) - min(ys)))
    size = f"{short / _IN:g}\" x {long / _IN:g}\""
    if short + 1e-9 < _MIN_SHORT or long + 1e-9 < _MIN_LONG:
        return _fail(_CID, f"{hatch.tag} is {size}; R807.1 requires 22\" x 30\"",
                     (hatch.tag,), _CODE)
    roof = next((r for r in roofs if Polygon(r.footprint).contains(hole)), None)
    if roof is None:
        return _fail(_CID, f"{hatch.tag} is not under a truss roof", (hatch.tag,), _CODE)
    ceiling = next((c for c in model.ceilings if c.storey == storey
                    and Polygon(c.outline).buffer(1e-6).contains(hole)), None)
    if ceiling is None:
        return _fail(_CID, f"{hatch.tag} does not lie inside one room's ceiling on {storey}",
                     (hatch.tag,), _CODE)
    spec = roof_structure_framing(model, roof)
    half = cross_section(spec.chord_member or spec.member).width_m / 2 if spec else 0.0
    cut = sorted(m.child_key for m in roof.members if m.category == ROOF_TRUSS_CATEGORY
                 and LineString([m.p0, m.p1]).buffer(half, cap_style="flat")
                 .intersection(hole).area > 1e-6)
    if cut:
        return _fail(_CID, f"{hatch.tag} ({size}) cuts {', '.join(cut)}; a truss is not "
                     "cut in the field — set the opening between two chords",
                     (hatch.tag, *cut), _CODE)
    floor_z = attic_floor_z(model, roof)
    assert floor_z is not None  # trussed_attic_access returned early otherwise
    head = min(roof_underside_at(model, roof, v) for v in ring) - floor_z
    if head + 1e-9 < _MIN_HEIGHT:
        return _fail(_CID, f"{hatch.tag} has {head / _IN:.0f}\" of attic headroom above it; "
                     "R807.1 requires 30\"", (hatch.tag,), _CODE)
    return _pass(_CID, f"truss attic ({area_sf:.0f} sf at 30\") is reached by {hatch.tag} "
                 f"in {ceiling.room_ref or ceiling.tag}'s ceiling: {size}, between two truss "
                 f"chords, {head / _IN:.0f}\" of headroom above", _CODE)
