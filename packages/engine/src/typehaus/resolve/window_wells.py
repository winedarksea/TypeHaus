"""Escape wells derived off the one ``WindowWellStandard`` (decision #172).

A ``WindowWell`` names its opening and drain; this finds the host's finish face, centres a
U-shaped liner on the opening, takes the rim off the highest finished grade against it (the
ground falls away from the wall, so that is at the house) and the floor off the sill,
and records the net clear, the casement's sweep and every quantity the takeoff bills. The
solids are built in ``window_well_solids.py``; a cast court is ``window_well_cast.py``.
"""

from __future__ import annotations

import math
from typing import Any

from typehaus.findings import Finding, Severity
from typehaus.quantities import inch
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.model_window_well import ResolvedWindowWell
from typehaus.resolve.opening_flashing import frame_axes
from typehaus.resolve.site_surface import GroundSurface, ground_surface

_MIN_CLEAR_M = inch(36).meters
_DEFAULT_FRAME_FACE_M = 0.075  # the schematic frame (WindowType.frame_face_width unset)
_CHECK = "integrity.window_well"


def window_well_standard(plan: Any) -> Any | None:
    from typehaus.model.window_well import WindowWellStandard

    return plan.standard(WindowWellStandard)


class WellFrame:
    """The host wall's frame at the opening: stations along, depths out from the axis."""

    def __init__(self, wall: Any) -> None:
        layers = [layer for layer in wall.depth_layers() if layer.polygon]
        _o, _a, _w, probe = frame_axes(wall, 1.0)
        outer = sum(probe(layers[-1])) / len(layers[-1].polygon)
        inner = sum(probe(layers[0])) / len(layers[0].polygon)
        self.sign = 1.0 if outer >= inner else -1.0
        self.origin, self.along, self.outward, extent = frame_axes(wall, self.sign)
        self.face = max(extent(layers[-1]))
        structures = [layer for layer in layers if layer.function == "structure"]
        self.structure_face = max(extent(structures[-1])) if structures else self.face

    def xy(self, station: float, depth: float) -> tuple[float, float]:
        return (self.origin[0] + self.along[0] * station + self.outward[0] * depth,
                self.origin[1] + self.along[1] * station + self.outward[1] * depth)

    def rect(self, s0: float, s1: float, d0: float, d1: float) -> list[tuple[float, float]]:
        return [self.xy(s0, d0), self.xy(s1, d0), self.xy(s1, d1), self.xy(s0, d1)]


def _bed_for_wall(model: ResolvedModel, wall_tag: str) -> Any | None:
    from typehaus.model.structure import Footing

    footings = {el.tag for el in model.plan.all_elements()
                if isinstance(el, Footing) and getattr(el, "under", None) == wall_tag}
    return next((b for b in model.footing_beddings
                 if b.host in footings or b.host == wall_tag), None)


def _excavated(model: ResolvedModel, bed: Any) -> bool:
    from typehaus.model.excavation import Excavation

    return bed is not None and any(isinstance(el, Excavation) and bed.tag in el.hosts
                                   for el in model.plan.all_elements())


def _width(well: Any, row: Any, ro_w: float, clearance: float) -> float:
    if well.width is not None:
        return well.width.meters
    width = max(ro_w + 2 * clearance, _MIN_CLEAR_M)
    if row.kind == "segmental_block" and row.unit_length is not None:
        module = row.unit_length.meters / 2
        width = math.ceil(width / module - 1e-6) * module
    return width


def _sash(model: ResolvedModel, opening: Any) -> tuple[float, float] | None:
    """``(frame width, sash width)`` of a casement, else None."""
    product = next((t for t in model.plan.library.window_types
                    if t.tag == opening.type_ref), None)
    operation = getattr(getattr(product, "operation", None), "value",
                        getattr(product, "operation", None))
    if product is None or operation != "casement":
        return None
    frame_w = min(product.width.meters, opening.width_m)
    face = product.frame_face_width.meters if product.frame_face_width is not None \
        else _DEFAULT_FRAME_FACE_M
    return frame_w, frame_w - 2 * face


def resolve_window_wells(model: ResolvedModel) -> list[Finding]:
    from typehaus.model.window_well import WindowWell

    wells = [(storey.tag, el) for storey in model.plan.storeys
             for el in model.plan.storey_elements(storey.tag) if isinstance(el, WindowWell)]
    if not wells:
        return []
    standard = window_well_standard(model.plan)
    ground = ground_surface(model)
    findings: list[Finding] = []
    openings = {o.tag: o for o in model.openings}
    for storey, well in wells:
        opening = openings.get(well.serves_opening)
        wall = model.wall(opening.host_wall) if opening is not None else None
        row = standard.row(well.construction) if standard is not None else None
        problem = ("no WindowWellStandard is authored" if standard is None
                   else f"the standard has no {well.construction or standard.default!r} row"
                   if row is None else f"{well.serves_opening} is not a resolved opening"
                   if wall is None else None)
        if problem:
            findings.append(Finding(severity=Severity.WARN, check_id=_CHECK,
                                    message=f"{well.tag} derives no geometry: {problem}",
                                    element_tags=(well.tag,),
                                    fix_hint=None if standard is not None else
                                    "list library BLOCK_WELL_STANDARD (a covered block well "
                                    "with its ladder), or author a WindowWellStandard"))
            continue
        record, why = _resolve(model, storey, well, standard, row, opening, wall, ground)
        if record is None:
            findings.append(Finding(severity=Severity.WARN, check_id=_CHECK,
                                    message=f"{well.tag} derives no geometry: {why}",
                                    element_tags=(well.tag,)))
            continue
        model.window_wells.append(record)
    return findings


def _resolve(model, storey, well, standard, row, opening, wall, ground: GroundSurface):
    from typehaus.resolve.window_well_solids import well_solids

    if row.kind == "cast_concrete":
        from typehaus.resolve.window_well_cast import resolve_cast_well

        return resolve_cast_well(model, storey, well, standard, row, opening, wall, ground)
    frame = WellFrame(wall)
    centre = opening.center_along_m
    ro_w = opening.width_m
    width = _width(well, row, ro_w, standard.side_clearance.meters)
    projection = well.projection.meters
    thickness = row.wall_thickness.meters
    sill_z = wall.base_ref_z_m + opening.sill_m
    floor_z = sill_z - standard.floor_below_sill.meters
    bottom_z = floor_z - standard.bed_depth.meters
    footprint = frame.rect(centre - width / 2 - thickness, centre + width / 2 + thickness,
                           frame.face, frame.face + projection + thickness)
    grade = ground.highest_along(footprint)
    target = grade + standard.rim_above_grade.meters
    steel = None
    if row.kind == "segmental_block":
        height, cap = row.unit_height.meters, row.cap_height.meters
        courses = max(1, math.ceil((target - cap - bottom_z) / height - 1e-6))
        rim_z = bottom_z + courses * height + cap
        liner_z0 = bottom_z
    else:
        need = target - floor_z
        sizes = sorted((s for s in row.catalog_sizes if s[0].meters >= width - 1e-6
                        and s[1].meters >= projection - 1e-6 and s[2].meters >= need - 1e-6),
                       key=lambda s: (s[0].meters, s[1].meters, s[2].meters))
        if not sizes:
            return None, (f"no catalog size holds {width / 0.0254:.0f} x "
                          f"{projection / 0.0254:.0f} in. at {need / 0.0254:.0f} in. deep")
        steel = tuple(v.meters for v in sizes[0])
        width, projection = steel[0], steel[1]
        courses, rim_z, liner_z0 = 0, target, target - steel[2]
    sash = _sash(model, opening)
    bed = _bed_for_wall(model, wall.tag)
    spec = getattr(bed, "drain_tile_spec", None)
    built = well_solids(model, frame, storey, well, standard, row, centre=centre, width=width,
                        projection=projection, courses=courses, rim_z=rim_z, floor_z=floor_z,
                        bottom_z=bottom_z, liner_z0=liner_z0, bed=bed,
                        head_z=sill_z + opening.height_m, depth=rim_z - floor_z, grade=grade)
    model.solids.extend(built.solids)
    inner = frame.rect(centre - width / 2, centre + width / 2, frame.face,
                       frame.face + projection)
    swing = None
    if sash is not None:
        swing = frame.rect(centre - sash[0] / 2, centre + sash[0] / 2, frame.face,
                           frame.face + sash[1])
    cover, ladder, ladder_clear = built.cover, built.ladder, built.ladder_clear_m
    sash_room = projection if ladder_clear is None else min(projection, ladder_clear)
    record = ResolvedWindowWell(
        uid=well.uid, tag=well.tag, storey=storey, opening_tag=opening.tag, wall_tag=wall.tag,
        name=well.printed_name or "Window well",
        construction=row.kind, drain=well.drain, inner_ring=inner, outer_ring=built.outer_ring,
        width_m=width, projection_m=projection, area_m2=width * projection, grade_m=grade,
        rim_z_m=rim_z, floor_z_m=floor_z, bottom_z_m=bottom_z, sill_z_m=sill_z,
        centre_offset_m=0.0, face_gap_m=0.0, covers_opening=ro_w <= width + 1e-9,
        swing_ring=swing, swing_clear=None if sash is None else (
            sash[1] <= sash_room + 1e-9 and sash[0] <= width + 1e-9),
        sash_m=sash[1] if sash else 0.0, product_ref=row.product_ref, courses=courses,
        units=built.units, cap_product_ref=row.cap_product_ref if courses else None,
        caps=built.caps, steel_size_m=steel, anchor_ref=row.flange_anchor_ref if steel else None,
        anchors=2 * row.anchors_per_flange if steel else 0, bed_m3=built.bed_m3,
        base_m3=built.base_m3, drain_column_m3=built.drain_column_m3, fabric_m2=built.fabric_m2,
        over_dig_m3=0.0 if _excavated(model, bed) else built.displaced_m3,
        displaced_m3=built.displaced_m3, bed_tag=getattr(bed, "tag", None),
        drain_tile=bool(getattr(bed, "drain_tile", False)),
        tile_discharge=getattr(spec, "discharge", None),
        cover_product_ref=cover.product_ref if cover else None,
        cover_releasable=cover.releasable_from_inside if cover else None,
        cover_area_m2=built.cover_area_m2,
        ladder_product_ref=ladder.product_ref if ladder else None,
        ladder_rungs=built.ladder_rungs,
        ladder_rung_width_m=ladder.rung_width.meters if ladder else 0.0,
        ladder_spacing_m=ladder.rung_spacing.meters if ladder else 0.0,
        ladder_projection_m=ladder.projection.meters if ladder else 0.0,
        ladder_ring=built.ladder_ring, ladder_clear_m=ladder_clear,
        ladder_encroachment_m=0.0 if ladder_clear is None else projection - ladder_clear)
    return record, None
