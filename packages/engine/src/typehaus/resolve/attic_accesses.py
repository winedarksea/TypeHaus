"""Ceiling hatches into a truss attic, derived once (decisions #169, #173).

Each ``AtticAccess`` is placed in the flat ceiling of its storey under a truss roof: the
record names that ceiling, roof, the chords either side and any chord it cuts, and the
heights R807.1 reads. The ring is cut out of the ceiling board and the fill over it; the kit
is an ``attic_access`` frame (its dam) and lid, and two chord-deep ``attic_access_block``s
close the ring's ends between the chords.
"""

from __future__ import annotations

import math
from dataclasses import replace

from shapely.geometry import LineString, Polygon

from typehaus.model.attic_access import AtticAccess
from typehaus.quantities import inch
from typehaus.resolve.attic_regions import attic_floor_z, trussed_roofs
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.framing.roof_gable import ROOF_TRUSS_CATEGORY
from typehaus.resolve.model import ResolvedModel, ResolvedRoof, ResolvedSolid
from typehaus.resolve.model_attic_access import Pt, ResolvedAtticAccess
from typehaus.resolve.roof_geometry import roof_structure_framing, roof_underside_at

_FRAME_M = inch(0.75).meters  # the kit's frame wall


def accesses(model: ResolvedModel, storey: str) -> list[AtticAccess]:
    return [e for e in model.plan.storey_elements(storey) if isinstance(e, AtticAccess)]


def resolve_attic_accesses(model: ResolvedModel) -> None:
    """Populate ``model.attic_accesses`` and cut/add their solids. Runs after the ceilings."""
    for storey in model.plan.storeys:
        roofs = trussed_roofs(model, storey.tag)
        for hatch in accesses(model, storey.tag):
            record = _record(model, storey.tag, roofs, hatch)
            model.attic_accesses.append(record)
            if record.ceiling_ref is not None:
                _cut_ceiling(model, record)
                model.solids.extend(_kit(model, hatch, record))


def _record(model: ResolvedModel, storey: str, roofs: list[ResolvedRoof],
            hatch: AtticAccess) -> ResolvedAtticAccess:
    ring = tuple((float(p.xy_m[0]), float(p.xy_m[1])) for p in hatch.outline)
    hole = Polygon(ring)
    xs, ys = [v[0] for v in ring], [v[1] for v in ring]
    short, long = sorted((max(xs) - min(xs), max(ys) - min(ys)))
    base = ResolvedAtticAccess(uid=hatch.uid, tag=hatch.tag, storey=storey, ring=ring,
                               short_m=short, long_m=long)
    ceiling = next((c for c in model.ceilings if c.storey == storey and c.z0_m is not None
                    and Polygon(c.outline).buffer(1e-6).contains(hole)), None)
    roof = next((r for r in roofs if Polygon(r.footprint).contains(hole)), None)
    if ceiling is not None:
        base = replace(base, ceiling_ref=ceiling.tag, room_ref=ceiling.room_ref,
                       ceiling_z_m=ceiling.z0_m)
    spec = roof_structure_framing(model, roof) if roof is not None else None
    top = attic_floor_z(model, roof) if roof is not None else None
    if roof is None or spec is None or top is None or roof.bearing_z_m is None:
        return base
    profile = spec.chord_member or spec.member
    half = cross_section(profile).width_m / 2
    trusses = [m for m in roof.members if m.category == ROOF_TRUSS_CATEGORY]
    cut = tuple(sorted(m.child_key for m in trusses
                       if LineString([m.p0, m.p1]).buffer(half, cap_style="flat")
                       .intersection(hole).area > 1e-6))
    # R807.1: "at some point above the access", from the bottom of the ceiling framing.
    centre = hole.centroid
    head = max(roof_underside_at(model, roof, v) for v in (*ring, (centre.x, centre.y)))
    record = replace(base, roof_ref=roof.tag, cut=cut, chord_bottom_z_m=roof.bearing_z_m,
                     chord_top_z_m=top, headroom_m=head - roof.bearing_z_m)
    return _blocked(record, trusses, (centre.x, centre.y), half, profile)


def _blocked(record: ResolvedAtticAccess, trusses: list, centre: Pt, half: float,
             profile: str) -> ResolvedAtticAccess:
    """The chord pair either side of the ring, and the two blocks between them at its ends."""
    if record.cut or not trusses:
        return record
    m = trusses[0]
    length = math.dist(m.p0, m.p1)
    if length <= 0:
        return record
    t = ((m.p1[0] - m.p0[0]) / length, (m.p1[1] - m.p0[1]) / length)
    n = (-t[1], t[0])
    sides: dict[int, tuple[float, str]] = {}
    for truss in trusses:
        rel = (centre[0] - truss.p0[0], centre[1] - truss.p0[1])
        along = rel[0] * t[0] + rel[1] * t[1]
        if not -1e-6 <= along <= math.dist(truss.p0, truss.p1) + 1e-6:
            continue
        offset = -(rel[0] * n[0] + rel[1] * n[1])  # the truss's offset from the centre
        side = 1 if offset > 0 else -1
        if side not in sides or abs(offset) < abs(sides[side][0]):
            sides[side] = (offset, truss.child_key)
    if len(sides) < 2:
        return record
    lo, hi = sides[-1][0] + half, sides[1][0] - half  # the chords' inner faces
    span = [((x - centre[0]) * t[0] + (y - centre[1]) * t[1]) for x, y in record.ring]
    blocks = []
    for station in (min(span) - half, max(span) + half):
        blocks.append(tuple(
            (centre[0] + t[0] * (station + a) + n[0] * b, centre[1] + t[1] * (station + a)
             + n[1] * b) for a, b in ((-half, lo), (half, lo), (half, hi), (-half, hi))))
    return replace(record, chords=(sides[-1][1], sides[1][1]), block_profile=profile,
                   blocks=tuple(blocks), block_lengths_m=(hi - lo, hi - lo))


def _cut_ceiling(model: ResolvedModel, record: ResolvedAtticAccess) -> None:
    """The ring out of the ceiling board; the ring and its end blocks out of the fill.

    A prism fill takes the cut as a void; a swept gable fill is split round it
    (``attic_fill_cut``), since a sweep carries none.
    """
    from typehaus.resolve.attic_fill_cut import split_swept_fill
    from typehaus.resolve.overlay import union_all

    ceiling = next(c for c in model.ceilings if c.tag == record.ceiling_ref)
    fill_prefix = f"{ceiling.uid}-insulation-"
    cut = union_all([Polygon(record.ring), *(Polygon(b) for b in record.blocks)])
    cut = cut if isinstance(cut, Polygon) else cut.convex_hull
    fill_ring = tuple((float(x), float(y)) for x, y in list(cut.exterior.coords)[:-1])
    out: list[ResolvedSolid] = []
    for solid in model.solids:
        if solid.category == "ceiling" and solid.uid == ceiling.uid:
            out.append(replace(solid, voids=(*solid.voids, record.ring)))
        elif solid.category == "insulation" and solid.uid.startswith(fill_prefix):
            if solid.sweep is not None:
                out.extend(split_swept_fill(solid, cut))
            else:
                out.append(replace(solid, voids=(*solid.voids, fill_ring)))
        else:
            out.append(solid)
    model.solids[:] = out


def _inset(ring: tuple[Pt, ...], by: float) -> list[Pt]:
    shrunk = Polygon(ring).buffer(-by, join_style=2)
    return [(float(x), float(y)) for x, y in list(shrunk.exterior.coords)[:-1]]


def _kit(model: ResolvedModel, hatch: AtticAccess,
         record: ResolvedAtticAccess) -> list[ResolvedSolid]:
    ceiling = next(c for c in model.ceilings if c.tag == record.ceiling_ref)
    z0, z1 = ceiling.z0_m, ceiling.z1_m
    assert z0 is not None and z1 is not None  # a flat ceiling, chosen in _record
    inner = _inset(record.ring, _FRAME_M)
    dam = hatch.dam_height.meters if hatch.dam_height is not None else None
    top = (z1 + dam if dam is not None else
           record.chord_top_z_m if record.chord_top_z_m is not None else z1 + inch(3.5).meters)
    tag = record.tag
    out = [
        ResolvedSolid(f"{record.uid}-frame", tag, record.storey, "attic_access",
                      list(record.ring), z0, top, voids=(tuple(inner),),
                      product=hatch.product_ref),
        ResolvedSolid(f"{record.uid}-lid", f"{tag}-lid", record.storey, "attic_access",
                      inner, z0, z1, product=hatch.product_ref),
    ]
    if record.chord_bottom_z_m is not None and record.chord_top_z_m is not None:
        out += [ResolvedSolid(f"{record.uid}-block-{i}", f"{tag}-block-{i}", record.storey,
                              "attic_access_block", list(ring), record.chord_bottom_z_m,
                              record.chord_top_z_m, material="spf")
                for i, ring in enumerate(record.blocks, start=1)]
    return out
