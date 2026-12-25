"""R807.1 under a truss roof, on any storey: each attic region over a ceiling, and its hatch.

The geometry is derived once (``resolve/attic_regions.py``, ``resolve/attic_accesses.py``);
this grades it. A truss roof with no ceiling under it has no attic, and is N/A.
"""

from __future__ import annotations

from shapely.geometry import Polygon

from typehaus.checks.code.residential._common import (
    SF_PER_M2,
    _fail,
    _na,
    _pass,
    _unknown,
)
from typehaus.checks.placeable_bodies import placeable_bodies
from typehaus.findings import Finding
from typehaus.quantities import M_PER_IN as _IN
from typehaus.quantities import inch
from typehaus.resolve.attic_regions import attic_regions, region_area_at_height_m2
from typehaus.resolve.model import ResolvedModel, ResolvedRoof
from typehaus.resolve.model_attic_access import ResolvedAtticAccess

_CID, _CODE = "code.R807_1_attic_access", "R807.1"
_MIN_HEIGHT = inch(30).meters  # R807.1 applicability, and the headroom above the opening
_MIN_SHORT, _MIN_LONG = inch(22).meters, inch(30).meters  # R807.1 rough opening
_MIN_BODY_M = inch(6).meters  # a fixture lower than this (a floor drain) holds no ladder off
_OVERLAP_M2 = 1e-4


def trussed_attic_access(model: ResolvedModel, storey: str,
                         roofs: list[ResolvedRoof]) -> list[Finding]:
    regions = attic_regions(model, storey)
    out: list[Finding] = []
    covered = {tag for region in regions for tag in region.roofs}
    for roof in roofs:
        if roof.tag not in covered:
            out.append(_na(_CID, f"{roof.tag} hangs no ceiling on {storey}: its trusses are "
                           "open to the space below, so there is no attic to reach",
                           (roof.tag,), _CODE))
    records = [r for r in model.attic_accesses if r.storey == storey]
    graded: set[str] = set()
    for region in regions:
        area_m2 = region_area_at_height_m2(model, region, _MIN_HEIGHT)
        names = ", ".join(region.roofs)
        if area_m2 is None:
            out.append(_unknown(_CID, f"{names} has no resolved bearing to set its truss "
                                "attic's floor on", region.roofs, _CODE))
            continue
        area_sf = area_m2 * SF_PER_M2
        if area_sf < 30.0:
            out.append(_pass(_CID, f"the truss attic under {names} has {area_sf:.0f} sf at "
                             "30\" of height — under the 30 sf R807.1 threshold, so no "
                             "access is required", _CODE))
            continue
        cover = region.polygon.buffer(1e-6)
        inside = [r for r in records if cover.contains(Polygon(r.ring).centroid)]
        if not inside:
            out.append(_fail(_CID, f"the truss attic under {names} has {area_sf:.0f} sf at "
                             f"30\" of height and no ceiling access; a stair to {storey} "
                             "stops at the ceiling, and R807.1 requires a 22\" x 30\" "
                             "opening", (storey, *region.roofs), _CODE))
            continue
        for record in inside:
            graded.add(record.tag)
            out.append(_grade(model, record, f"truss attic under {names} ({area_sf:.0f} sf "
                              "at 30\")"))
    out += [_grade(model, r, "truss attic") for r in records if r.tag not in graded]
    return out


def _grade(model: ResolvedModel, record: ResolvedAtticAccess, attic: str) -> Finding:
    tags = (record.tag,)
    size = f"{record.short_m / _IN:g}\" x {record.long_m / _IN:g}\""
    if record.short_m + 1e-9 < _MIN_SHORT or record.long_m + 1e-9 < _MIN_LONG:
        return _fail(_CID, f"{record.tag} is {size}; R807.1 requires 22\" x 30\"", tags, _CODE)
    if record.roof_ref is None:
        return _fail(_CID, f"{record.tag} is not under a truss roof", tags, _CODE)
    if record.ceiling_ref is None:
        return _fail(_CID, f"{record.tag} does not lie inside one room's ceiling on "
                     f"{record.storey}", tags, _CODE)
    if record.cut:
        return _fail(_CID, f"{record.tag} ({size}) cuts {', '.join(record.cut)}; a truss is "
                     "not cut in the field — set the opening between two chords",
                     (*tags, *record.cut), _CODE)
    head = record.headroom_m or 0.0
    if head + 1e-9 < _MIN_HEIGHT:
        return _fail(_CID, f"{record.tag} has {head / _IN:.0f}\" of headroom above it from "
                     "the bottom of the ceiling framing; R807.1 requires 30\"", tags, _CODE)
    blocked = obstructions(model, record)
    if blocked:
        return _fail(_CID, f"{record.tag} is over {', '.join(blocked)}; R807.1 asks a "
                     "readily accessible location, with floor under it for a ladder",
                     (*tags, *blocked), _CODE)
    return _pass(_CID, f"{attic} is reached by {record.tag} in {record.room_ref}'s ceiling: "
                 f"{size}, between two truss chords, {head / _IN:.0f}\" of headroom above "
                 "the ceiling framing, clear floor below", _CODE)


def obstructions(model: ResolvedModel, record: ResolvedAtticAccess) -> list[str]:
    """What stands under the ring: a stair flight, a fixture, casework or a body."""
    hole = Polygon(record.ring)
    storey = record.storey

    def under(ring) -> bool:
        return len(ring) >= 3 and Polygon(ring).intersection(hole).area > _OVERLAP_M2

    hits = [s.tag for s in model.stairs
            if storey in (s.storey, s.to_storey) and under(s.outline)]
    hits += [o.tag for o in model.canvas_objects
             if o.kind == "Fixture" and o.storey == storey and under(o.footprint)
             and (o.body_z0_m is None or o.body_z1_m is None
                  or o.body_z1_m - o.body_z0_m >= _MIN_BODY_M)]
    hits += [b.tag for b in placeable_bodies(model)
             if b.storey == storey and b.shape.intersection(hole).area > _OVERLAP_M2]
    hits += [c.tag for c in model.countertops if c.storey == storey and under(c.outline)]
    return sorted(set(hits))
