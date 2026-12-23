"""A well's solids and quantities: courses or liner, cap, stone, drain column, cover, ladder."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any

from shapely.geometry import Polygon

from typehaus.resolve.model import ResolvedSolid
from typehaus.resolve.sheet_geometry import extruded_quad
from typehaus.resolve.wall_column import footing_top
from typehaus.resolve.window_well_ladder import well_ladder

_LADDER_DEPTH_M = 44 * 0.0254  # R310.2.3.1
_PAD_MARGIN_M = 3 * 0.0254
_SASH_HEAD_CLEAR_M = 2 * 0.0254
_EPS = 1e-4


@dataclass
class Built:
    solids: list[ResolvedSolid] = field(default_factory=list)
    outer_ring: list = field(default_factory=list)
    units: int = 0
    caps: int = 0
    bed_m3: float = 0.0
    base_m3: float = 0.0
    drain_column_m3: float = 0.0
    fabric_m2: float = 0.0
    displaced_m3: float = 0.0
    cover_area_m2: float = 0.0
    ladder_rungs: int = 0
    cover: Any = None
    ladder: Any = None
    ladder_ring: list | None = None
    ladder_clear_m: float | None = None


def _u(frame, centre, width, projection, thickness, grow=0.0) -> Polygon:
    """The U in plan: returns butt the finish face, front parallel to it."""
    half = width / 2 + grow
    outer = Polygon(frame.rect(centre - half - thickness, centre + half + thickness,
                               frame.face, frame.face + projection + grow + thickness))
    inner = Polygon(frame.rect(centre - half, centre + half, frame.face - _EPS,
                               frame.face + projection + grow))
    return outer.difference(inner)


def _ring(polygon: Polygon) -> list[tuple[float, float]]:
    return [tuple(p) for p in list(polygon.exterior.coords)[:-1]]


def well_solids(model, frame, storey, well, standard, row, *, centre, width, projection,
                courses, rim_z, floor_z, bottom_z, liner_z0, bed, head_z, depth, grade) -> Built:
    out = Built()
    thickness = row.wall_thickness.meters
    base = f"{well.uid}-WW"

    def add(key: str, category: str, polygon: Polygon | list, z0: float, z1: float,
            material: str | None, product: str | None = None, mesh=None) -> None:
        ring = _ring(polygon) if isinstance(polygon, Polygon) else polygon
        voids = tuple(_ring(Polygon(h)) for h in polygon.interiors) \
            if isinstance(polygon, Polygon) else ()
        out.solids.append(ResolvedSolid(
            uid=f"{base}-{key}", tag=f"{well.tag}-{key.upper()}", storey=storey,
            category=category, outline=ring, z0_m=z0, z1_m=z1, voids=voids, material=material,
            product=product, body_mesh=mesh, host_ref=well.tag))

    top_grow = 0.0
    if row.kind == "segmental_block":
        height = row.unit_height.meters
        step = row.setback_per_course.meters
        length = row.unit_length.meters
        for k in range(courses):
            grow = k * step
            z0 = bottom_z + k * height
            add(f"c{k + 1:02d}", "window_well_wall", _u(frame, centre, width, projection,
                thickness, grow), z0, z0 + height, row.material_ref, row.product_ref)
            run = (width + 2 * grow + thickness) + 2 * (projection + grow + thickness / 2)
            out.units += math.ceil(run / length - 1e-6)
        top_grow = (courses - 1) * step
        if row.cap_height.meters > 0:
            add("cap", "window_well_cap", _u(frame, centre, width, projection, thickness,
                top_grow), rim_z - row.cap_height.meters, rim_z, row.material_ref,
                row.cap_product_ref)
            run = (width + 2 * top_grow + thickness) + 2 * (projection + top_grow + thickness / 2)
            out.caps = math.ceil(run / length - 1e-6)
        if row.base_depth.meters > 0:
            half = width / 2 + thickness + _PAD_MARGIN_M
            pad = Polygon(frame.rect(centre - half, centre + half, frame.face,
                                     frame.face + projection + thickness + _PAD_MARGIN_M))
            add("pad", "window_well_stone", pad, bottom_z - row.base_depth.meters, bottom_z,
                standard.bed_material_ref)
            out.base_m3 = pad.area * row.base_depth.meters
    else:
        add("liner", "window_well_wall", _u(frame, centre, width, projection, thickness),
            liner_z0, rim_z, row.material_ref, row.product_ref)
    inner = Polygon(frame.rect(centre - width / 2, centre + width / 2, frame.face,
                               frame.face + projection))
    add("bed", "window_well_stone", inner, bottom_z, floor_z, standard.bed_material_ref)
    out.bed_m3 = inner.area * (floor_z - bottom_z)
    half = width / 2 + top_grow + thickness
    reach = projection + top_grow + thickness
    outer = Polygon(frame.rect(centre - half, centre + half, frame.face, frame.face + reach))
    out.outer_ring = _ring(outer)
    low = min(bottom_z, liner_z0) - (row.base_depth.meters if courses else 0.0)
    out.displaced_m3 = outer.area * max(0.0, min(rim_z, grade) - low)
    soil_run = (width + 2 * thickness) + 2 * (projection + thickness)
    out.fabric_m2 = soil_run * (rim_z - low)
    if well.drain == "stone_to_footing_drain":
        top = footing_top(model, bed) if bed is not None else bottom_z
        column_w = standard.drain_column_width.meters
        strip = Polygon(frame.rect(centre - width / 2, centre + width / 2, frame.face,
                                   frame.face + column_w))
        if low - top > _EPS:
            add("drain", "window_well_drain_column", strip, top, low,
                standard.bed_material_ref)
            out.drain_column_m3 = strip.area * (low - top)
            out.fabric_m2 += (width + 2 * column_w) * (low - top)
    if well.cover and standard.cover is not None:
        cover = out.cover = standard.cover
        run = reach
        z_top = max(rim_z + cover.slope * run, head_z + _SASH_HEAD_CLEAR_M)
        lo, hi = centre - half, centre + half
        pts = [(*frame.xy(lo, frame.face), z_top), (*frame.xy(hi, frame.face), z_top),
               (*frame.xy(hi, frame.face + run), rim_z), (*frame.xy(lo, frame.face + run), rim_z)]
        mesh = extruded_quad(pts, (0.0, 0.0, cover.thickness.meters))
        add("cover", "window_well_cover", _ring(outer), rim_z, z_top + cover.thickness.meters,
            cover.material_ref, cover.product_ref, mesh)
        out.cover_area_m2 = (hi - lo) * math.hypot(run, z_top - rim_z)
    if depth > _LADDER_DEPTH_M + 1e-9 and standard.ladder is not None:
        ladder = out.ladder = standard.ladder
        built = well_ladder(frame, ladder, row, centre=centre, projection=projection,
                            courses=courses, bottom_z=bottom_z, floor_z=floor_z, depth=depth)
        add("ladder", "window_well_ladder", built.ring, built.z0_m, built.z1_m,
            ladder.material_ref, ladder.product_ref, built.mesh)
        out.ladder_rungs, out.ladder_ring = built.rungs, built.ring
        out.ladder_clear_m = built.clear_m
    return out
