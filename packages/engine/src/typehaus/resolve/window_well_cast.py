"""A cast well (decision #191): a small sunken court poured with the basement.

Three walls run from the house wall's concrete face, on the same footing plane and to the
same top. Stone fills the box from the footing top to a slab poured tight to all four walls,
which falls away from the house to its formed openings; those are filled with the same stone,
and a trench of it along the house footing carries the water down to the drain tile. The house
wall's membrane and drainage board are cut where the new walls join it, and above the slab.
"""

from __future__ import annotations

import math
from dataclasses import replace
from typing import Any

from shapely.geometry import Polygon, box

from typehaus.resolve.geometry_ir import GMesh
from typehaus.resolve.model import ResolvedModel, ResolvedSolid
from typehaus.resolve.model_window_well import ResolvedCastWell, ResolvedWindowWell
from typehaus.resolve.overlay import difference, intersection

_IN = 0.0254
_FT = 0.3048
_EPS = 1e-6
_CLEAR_M = 36 * _IN  # R310.2.3's projection and width
_LAP_M = 24 * _IN  # the takeoff's lap where the row states none
_TRENCH_CLEAR_M = 6 * _IN  # it is dug a little under the court's own footings
_RISER_M = 7.75 * _IN
_CUT_NAME = "court"


class _Box:
    """The court in the wall's frame: stations along, depths out from its concrete face."""

    def __init__(self, frame: Any, centre: float, width: float, projection: float,
                 thickness: float) -> None:
        self.frame, self.centre, self.t = frame, centre, thickness
        self.s0, self.s1 = centre - width / 2, centre + width / 2
        self.d0, self.d1 = frame.face, frame.face + projection
        self.inner = box(self.s0, self.d0, self.s1, self.d1)
        self.outer = box(self.s0 - thickness, self.d0, self.s1 + thickness, self.d1 + thickness)

    def local(self, xy: tuple[float, float]) -> tuple[float, float]:
        f = self.frame
        dx, dy = xy[0] - f.origin[0], xy[1] - f.origin[1]
        return dx * f.along[0] + dy * f.along[1], dx * f.outward[0] + dy * f.outward[1]

    def local_polygon(self, ring: Any) -> Polygon:
        return Polygon([self.local(p) for p in ring])

    def ring(self, polygon: Polygon) -> list[tuple[float, float]]:
        return [self.frame.xy(s, d) for s, d in list(polygon.exterior.coords)[:-1]]


def _pieces(geometry: Any) -> list[Polygon]:
    return [g for g in getattr(geometry, "geoms", (geometry,))
            if isinstance(g, Polygon) and g.area > _EPS]


def _notch(court: _Box, notch: Any) -> Polygon | None:
    """The notch through its wall, in the court's frame; None on the house's own side.

    ``side`` is the court wall facing nearest that way. ``start``/``end`` are the project
    coordinate read along that wall's inside face, whatever angle the house wall stands at.
    """
    word = {"east": (1, 0), "west": (-1, 0), "north": (0, 1), "south": (0, -1)}[notch.side]
    f = court.frame
    facing = [sum(a * b for a, b in zip(word, axis, strict=True)) for axis in (f.along, f.outward)]
    if -facing[1] > abs(facing[0]):
        return None
    front = facing[1] > abs(facing[0])
    face = court.d1 if front else court.s1 if facing[0] > 0 else court.s0
    read = 0 if word[0] == 0 else 1  # project x on a north or south wall, else y
    at_zero = f.xy(0.0, face)[read] if front else f.xy(face, 0.0)[read]
    per_m = (f.along if front else f.outward)[read]
    lo, hi = sorted((v.meters - at_zero) / per_m for v in (notch.start, notch.end))
    past = face + (1e3 if front or facing[0] > 0 else -1e3)
    ring = [(lo, face), (lo, past), (hi, past), (hi, face)]
    cut = Polygon(ring if front else [(s, d) for d, s in ring])
    return intersection(cut, difference(court.outer, court.inner))


def _slab_mesh(court: _Box, plan: Polygon, low_top: float, thickness: float,
               rise_per_m: float) -> GMesh:
    """The slab less its rectangular openings, on one plane: a grid cut at every edge, so
    neighbouring triangles share whole sides."""
    rings = [list(r.coords)[:-1] for r in (plan.exterior, *plan.interiors)]
    xs = sorted({round(s, 6) for r in rings for s, _d in r})
    ds = sorted({round(d, 6) for r in rings for _s, d in r})
    flip = _signed(court.ring(box(0, 0, 1, 1))) < 0
    points: list[tuple[float, float, float]] = []
    index: dict[tuple[float, float, bool], int] = {}

    def at(s: float, d: float, top: bool) -> int:
        key = (s, d, top)
        if key not in index:
            z = low_top + (court.d1 - d) * rise_per_m - (0.0 if top else thickness)
            index[key] = len(points)
            points.append((*court.frame.xy(s, d), z))
        return index[key]

    triangles: list[tuple[int, int, int]] = []

    def quad(a: int, b: int, c: int, d: int) -> None:
        triangles.extend([(a, c, b), (a, d, c)] if flip else [(a, b, c), (a, c, d)])

    filled = {(i, j) for i in range(len(xs) - 1) for j in range(len(ds) - 1)
              if plan.contains(box(xs[i], ds[j], xs[i + 1], ds[j + 1]).centroid)}
    for i, j in sorted(filled):
        a, b, c, d = xs[i], xs[i + 1], ds[j], ds[j + 1]
        quad(at(a, c, True), at(b, c, True), at(b, d, True), at(a, d, True))
        quad(at(a, d, False), at(b, d, False), at(b, c, False), at(a, c, False))
        for step, (p, q) in {(0, -1): ((a, c), (b, c)), (1, 0): ((b, c), (b, d)),
                             (0, 1): ((b, d), (a, d)), (-1, 0): ((a, d), (a, c))}.items():
            if (i + step[0], j + step[1]) not in filled:
                quad(at(*p, False), at(*q, False), at(*q, True), at(*p, True))
    return GMesh(positions=tuple(points), triangles=tuple(triangles))


def _signed(ring: list[tuple[float, float]]) -> float:
    return sum(a[0] * b[1] - b[0] * a[1]
               for a, b in zip(ring, ring[1:] + ring[:1], strict=True))


def _cut_host(model: ResolvedModel, wall: Any, court: _Box, base_z: float, slab_z: float,
              top_z: float) -> None:
    """Membrane and board stop at the new walls, and at the slab between them."""
    from typehaus.resolve.layer_pockets import subtract_layer_region

    frame, layers = court.frame, list(wall.layers)
    reach = frame.face + wall.thickness_m
    regions = [(box(court.s0 - court.t, frame.face, court.s0, reach), base_z),
               (box(court.s1, frame.face, court.s1 + court.t, reach), base_z),
               (box(court.s0, frame.face, court.s1, reach), slab_z)]
    for region, bottom in regions:
        cutter = Polygon(court.ring(region))
        layers = [piece for layer in layers for piece in (
            subtract_layer_region(wall, layer, cutter, bottom, top_z + _EPS, _CUT_NAME)
            if len(layer.polygon) >= 3 and layer.function != "structure"
            and not layer.is_cavity and not layer.coating
            and min(court.local(p)[1] for p in layer.polygon) >= frame.face - _EPS
            else (layer,))]
    count: dict[str, int] = {}
    named = []
    for layer in layers:
        source = layer.source_layer_name or layer.name
        if f"-{_CUT_NAME}-" in layer.name:
            k = count[source] = count.get(source, -1) + 1
            layer = replace(layer, name=f"{source}-{_CUT_NAME}-{k}")
        named.append(layer)
    model.walls[model.walls.index(wall)] = replace(wall, layers=tuple(named))


def _climbs(court: _Box, stair: Any, treads: list[Polygon], floor_z: float,
            way_out: float) -> bool:
    """Whether the stair stands in the court, on its floor, and climbs to the way out of it."""
    inside = sum(intersection(t, court.outer).area for t in treads)
    whole = sum(t.area for t in treads)
    base, top = stair.base_elevation_m, stair.arrival_elevation_m
    return (whole > 0 and inside > 0.9 * whole and base is not None and top is not None
            and abs(base - floor_z) <= _RISER_M and abs(way_out - top) <= _RISER_M)


def _steps(model: ResolvedModel, court: _Box, ref: str | None, floor_z: float,
           way_out: float) -> tuple[bool, float]:
    """``(a stair climbs out, how far it reaches into the clear square)`` off its treads."""
    from typehaus.resolve.framing.footprint import member_footprint

    stair = next((s for s in model.stairs if s.tag == ref), None)
    if stair is None or not _climbs(
            court, stair, [court.local_polygon(member_footprint(m)[0]) for m in stair.members
                           if m.category == "tread"], floor_z, way_out):
        return False, 0.0
    zone = box(court.centre - _CLEAR_M / 2, court.d0, court.centre + _CLEAR_M / 2,
               court.d0 + _CLEAR_M)
    reach = 0.0
    for member in stair.members:
        if member.category not in ("tread", "stringer"):
            continue
        for part in _pieces(intersection(court.local_polygon(member_footprint(member)[0]), zone)):
            s0, d0, s1, d1 = part.bounds
            # In from the side the stair stands on: the shorter way out of the square.
            reach = max(reach, min(zone.bounds[3] - d0, s1 - zone.bounds[0],
                                   zone.bounds[2] - s0))
    return True, reach


def resolve_cast_well(model: ResolvedModel, storey: str, well: Any, standard: Any, row: Any,
                      opening: Any, wall: Any, ground: Any
                      ) -> tuple[ResolvedWindowWell | None, str | None]:
    from typehaus.resolve.wall_column import footing_top
    from typehaus.resolve.window_wells import WellFrame, _bed_for_wall, _excavated, _width

    spec = row.cast
    if spec is None:
        return None, "its cast_concrete row has no CastWellSpec"
    bed = _bed_for_wall(model, wall.tag)
    if bed is None:
        return None, f"{wall.tag} has no footing bed for the court's stone to drain to"
    frame = WellFrame(wall)
    frame.face = frame.structure_face
    t = row.wall_thickness.meters
    court = _Box(frame, opening.center_along_m,
                 _width(well, row, opening.width_m, standard.side_clearance.meters),
                 well.projection.meters, t)
    width, projection = court.s1 - court.s0, court.d1 - court.d0
    rim_z, base_z = wall.z1_m, footing_top(model, bed)
    sill_z = wall.base_ref_z_m + opening.sill_m
    slab_z = sill_z - standard.floor_below_sill.meters  # top, at the low (front) edge
    slab_t = spec.slab_thickness.meters
    if not base_z < slab_z - slab_t < rim_z or slab_t < 0:
        return None, "its slab does not fall between the footing and the wall top"
    rise = spec.slab_fall_in_per_ft * _IN / _FT
    outer_ring = court.ring(court.outer)
    grade = ground.highest_along(outer_ring)

    walls = difference(court.outer, court.inner)
    notch = _notch(court, well.notch) if well.notch is not None else None
    if well.notch is not None and (notch is None or notch.is_empty):
        return None, f"its notch misses the {well.notch.side} wall"
    if notch is not None and not slab_z < well.notch.sill_elevation.meters < rim_z:
        return None, "its notch's sill is not between the floor and the wall top"
    openings = [court.local_polygon([p.xy_m for p in ring]) for ring in well.slab_openings]
    if any(not court.inner.contains(o) for o in openings):
        return None, "a slab opening reaches past the slab"
    slab = court.inner
    for hole in openings:
        slab = difference(slab, hole)
    over = (spec.footing_width.meters - t) / 2
    front = frame.face + _footing_reach(model, frame, bed)
    footing = difference(
        box(court.s0 - t - over, front, court.s1 + t + over, court.d1 + t + over),
        box(court.s0 + over, front, court.s1 - over, court.d1 - over))
    foot_z = base_z - spec.footing_depth.meters

    solids: list[ResolvedSolid] = []

    def add(key: str, category: str, plan: Any, z0: float, z1: float, material: str,
            mesh: GMesh | None = None) -> None:
        for n, piece in enumerate(_pieces(plan)):
            solids.append(ResolvedSolid(
                uid=f"{well.uid}-WW-{key}{f'-{n}' if n else ''}",
                tag=f"{well.tag}-{key.upper()}{f'-{n + 1}' if n else ''}", storey=storey,
                category=category, outline=court.ring(piece), z0_m=z0, z1_m=z1,
                voids=tuple(court.ring(Polygon(h)) for h in piece.interiors),
                material=material, body_mesh=mesh, host_ref=well.tag))

    notch_sill = well.notch.sill_elevation.meters if notch is not None else rim_z
    add("wall", "window_well_wall", walls, base_z, notch_sill, row.material_ref)
    if notch is not None:
        add("rim", "window_well_wall", difference(walls, notch), notch_sill, rim_z,
            row.material_ref)
    add("footing", "window_well_footing", footing, foot_z, base_z, row.material_ref)
    stone = standard.bed_material_ref
    add("stone", "window_well_stone", court.inner, base_z, slab_z - slab_t, stone)
    trench = _trench(model, frame, court, bed, over, standard.drain_column_width.meters)
    trench_m3 = 0.0
    if well.drain == "stone_to_footing_drain" and trench is not None:
        add("drain", "window_well_drain_column", trench, bed.stone_z0_m, base_z, stone)
        trench_m3 = trench.area * (base_z - bed.stone_z0_m)
    for n, hole in enumerate(openings if slab_t > 0 else ()):
        lift = (court.d1 - hole.bounds[3]) * rise  # flush with the opening's low lip
        add(f"opening{n + 1}", "window_well_stone", hole, slab_z - slab_t, slab_z + lift, stone)
    if slab_t > 0:  # no slab: the stone is the floor, and the walls leave the table
        add("slab", "window_well_slab", slab, slab_z - slab_t, slab_z + projection * rise,
            row.material_ref, _slab_mesh(court, slab, slab_z, slab_t, rise))
    model.solids.extend(solids)
    _cut_host(model, wall, court, wall.z0_m, slab_z - slab_t, rim_z)

    height = rim_z - base_z
    notch_area = notch.area if notch is not None else 0.0
    inner_run, outer_run = width + 2 * projection, width + 2 * t + 2 * (projection + t)
    centre_run = width + t + 2 * (projection + t / 2)
    stone_m3 = court.inner.area * (slab_z - slab_t - base_z) + sum(
        (s.z1_m - s.z0_m) * Polygon(s.outline).area for s in solids if "-opening" in s.uid)
    bars = math.ceil(centre_run / spec.vertical_spacing.meters - _EPS) + 1
    found, encroachment = _steps(model, court, well.steps_ref, slab_z, notch_sill)
    lap = spec.bar_lap.meters if spec.bar_lap else _LAP_M
    cast = ResolvedCastWell(
        thickness_m=t, wall_height_m=rim_z - (slab_z - slab_t), backfill_m=grade - slab_z,
        wall_base_z_m=base_z, slab_top_z_m=slab_z, slab_thickness_m=slab_t,
        slab_fall_in_per_ft=spec.slab_fall_in_per_ft,
        slab_edge_m=min((court.inner.exterior.distance(o) for o in openings), default=None),
        footing_width_m=spec.footing_width.meters, footing_depth_m=spec.footing_depth.meters,
        footing_fc_psi=spec.footing_concrete.fc_psi, vertical_bar=spec.vertical_bar,
        vertical_spacing_m=spec.vertical_spacing.meters,
        bar_centre_from_soil_m=spec.bar_centre_from_soil.meters,
        bar_grade_ksi=spec.bar_grade_ksi,
        horizontal_bar=spec.horizontal_bar, horizontal_rows=spec.horizontal_rows,
        clear_lengths_m=(projection, width),
        wall_plan=tuple(tuple(court.ring(p)) for p in _pieces(walls)),
        footing_plan=tuple(tuple(court.ring(p)) for p in _pieces(footing)),
        footing_ring=court.ring(box(court.s0 - t - over, frame.face, court.s1 + t + over,
                                    court.d1 + t + over)),
        opening_rings=tuple(tuple(court.ring(o)) for o in openings),
        notch_ring=court.ring(_pieces(notch)[0]) if notch is not None else None,
        notch_sill_m=notch_sill if notch is not None else None,
        wall_m3=walls.area * height - notch_area * (rim_z - notch_sill),
        footing_m3=footing.area * spec.footing_depth.meters, slab_m3=slab.area * slab_t,
        form_m2=(inner_run + outer_run) * height,
        vertical_bar_m=bars * height,
        # A lap round each front corner and a leg into the house wall at each end.
        horizontal_bar_m=spec.horizontal_rows * (centre_run + 4 * lap),
        lintel_bars=spec.lintel_bars, jamb_bars=spec.jamb_bars,
        bar_lap_m=spec.bar_lap.meters if spec.bar_lap else None,
        lintel_cover_m=spec.lintel_cover.meters if spec.lintel_cover else None,
        lintel_bar_m=(spec.lintel_bars[0] * (opening.width_m + 2 * lap)
                      if spec.lintel_bars else 0.0),
        jamb_bar_m=2 * spec.jamb_bars[0] * height if spec.jamb_bars else 0.0,
        steps_ref=well.steps_ref, steps_found=found, steps_encroachment_m=encroachment)
    displaced = court.outer.area * (min(rim_z, grade) - base_z)
    record = ResolvedWindowWell(
        uid=well.uid, tag=well.tag, storey=storey, opening_tag=opening.tag, wall_tag=wall.tag,
        name=well.printed_name or "Sunken court",
        construction=row.kind, drain=well.drain, inner_ring=court.ring(court.inner),
        outer_ring=outer_ring, width_m=width, projection_m=projection,
        area_m2=width * projection, grade_m=grade, rim_z_m=rim_z, floor_z_m=slab_z,
        bottom_z_m=base_z, sill_z_m=sill_z, centre_offset_m=0.0, face_gap_m=0.0,
        covers_opening=opening.width_m <= width + 1e-9, bed_m3=stone_m3,
        drain_column_m3=trench_m3,
        over_dig_m3=0.0 if _excavated(model, bed) else displaced, displaced_m3=displaced,
        bed_tag=bed.tag, drain_tile=bool(getattr(bed, "drain_tile", False)),
        tile_discharge=getattr(getattr(bed, "drain_tile_spec", None), "discharge", None),
        cast=cast)
    return record, None


def _trench(model: ResolvedModel, frame: Any, court: _Box, bed: Any, over: float,
            width: float) -> Polygon | None:
    """The stone trench beside the house footing, over its tile, clear of the court's footings."""
    d0 = frame.face + _footing_reach(model, frame, bed)
    plan = box(court.s0 + over + _TRENCH_CLEAR_M, d0, court.s1 - over - _TRENCH_CLEAR_M,
               min(d0 + width, court.d1 - over))
    return plan if plan.is_valid and plan.area > _EPS and court.s1 - court.s0 > 2 * (
        over + _TRENCH_CLEAR_M) else None


def _footing_reach(model: ResolvedModel, frame: Any, bed: Any) -> float:
    """How far the house footing stands out past the wall's concrete: the court's starts there."""
    host = next((s for s in model.solids if s.tag == bed.host and s.category == "footing"), None)
    if host is None:
        return 0.0
    return max(0.0, max((x - frame.origin[0]) * frame.outward[0]
                        + (y - frame.origin[1]) * frame.outward[1]
                        for x, y in host.outline) - frame.face)
