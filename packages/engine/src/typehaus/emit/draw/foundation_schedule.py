"""S-100's keyed schedules, in a crew's words.

Every row is read off the resolved model and named by its mark; a value the model does not
carry cites its open item, which is listed on the sheet (``foundation_open_items``).
"""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from shapely.geometry import Point, Polygon

from typehaus.emit.draw.foundation_anchorage import (
    _anchor_bolt_rows,
    anchorage_schedule,
)
from typehaus.emit.draw.foundation_geometry import origin_structures, structure_box
from typehaus.emit.draw.foundation_holds import holds_schedules
from typehaus.emit.draw.foundation_locations import (
    corner_words,
    locations_schedule,
    offset_words,
)
from typehaus.emit.draw.foundation_marks import (
    FoundationMarks,
    bearing_solids,
    cast_sleeves,
    drain_kind,
    footing_steps,
    foundation_marks,
    grade_beams,
    mark_list,
    mark_order,
)
from typehaus.emit.draw.foundation_reinforcement import (
    CONCRETE,
    DRAIN_OUTLET,
    FIBER_ONLY,
    SLAB_BASE,
    SLAB_STEEL,
    column_reinforcement_schedule,
    fiber_only_slabs,
    is_stone_footing,
    reinforcement_schedule,
)
from typehaus.emit.draw.foundation_stone import stone_notes
from typehaus.emit.draw.foundation_views import WHOLE, Part
from typehaus.emit.draw.open_items import item_ref, open_cell
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.structural_common import (
    elevation_text,
    outline_bbox,
    outline_center,
    wall_length_m,
)
from typehaus.emit.draw.typography import inches_16th, inches_16th_m, made_ft_in_m
from typehaus.model.assembly import Layer
from typehaus.model.enums import ControlLayer, LayerFunction
from typehaus.quantities import FT_PER_M, M_PER_IN, SF_PER_M2
from typehaus.resolve.assembly_material import structure_is_concrete
from typehaus.resolve.concrete import concrete_spec_of
from typehaus.resolve.foundation_walls import foundation_walls
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.geometry import polygon_area
from typehaus.resolve.ground_slabs import slabs_on_grade
from typehaus.resolve.model import ResolvedModel, ResolvedSolid, ResolvedWall
from typehaus.resolve.overlay import difference, union_all

__all__ = [
    "FoundationMarks", "_anchor_bolt_rows", "anchorage_schedule",
    "bearing_solids", "build_foundation_schedules", "column_reinforcement_schedule",
    "footing_steps", "foundation_marks", "foundation_walls", "reinforcement_schedule",
    "slab_use",
]



def build_foundation_schedules(model: ResolvedModel, part: Part = WHOLE) -> list[ScheduleTable]:
    """Footings, walls, beds, slabs, steel, columns, anchors, sleeves; empty ones dropped.
    ``part``'s sheet gets the hold-downs of its own pour."""
    marks = foundation_marks(model)
    tables = [_bearing_schedule(model, marks), locations_schedule(model, marks),
              _wall_schedule(model, marks), _bed_schedule(model, marks),
              _slab_schedule(model, marks), reinforcement_schedule(model),
              column_reinforcement_schedule(model), anchorage_schedule(model),
              *holds_schedules(model, marks, part), _sleeve_schedule(model, marks)]
    return [table for table in tables if table.rows]


def mix_text(model: ResolvedModel, assembly: str | None) -> str:
    spec = concrete_spec_of(model.plan, assembly) if assembly else None
    if spec is None:
        return open_cell(CONCRETE)
    fiber = f", fiber {spec.fiber.dose_pcy:g} lb/cy" if spec.fiber is not None else ""
    return f"{spec.fc_psi:,.0f} psi{fiber}"


# --- footings, pads, grade beams --------------------------------------------------------


def _bearing_schedule(model: ResolvedModel, marks: FoundationMarks) -> ScheduleTable:
    grouped: dict[str, list[ResolvedSolid]] = defaultdict(list)
    for solid in bearing_solids(model):
        grouped[marks.footing.get(solid.tag) or marks.pad[solid.tag]].append(solid)
    rows: list[tuple[str, ...]] = []
    for mark, solids in sorted(grouped.items(), key=lambda item: mark_order(item[0])):
        sample = solids[0]
        authored = model.plan.by_tag(sample.tag)
        x0, y0, x1, y1 = outline_bbox(sample.outline)
        if sample.category == "footing" and authored is not None:
            kind = "Continuous footing" if _is_under_wall(model, authored) else "Spread footing"
            size = (f"{inches_16th(authored.width.inches)} wide × "
                    f"{inches_16th(authored.depth.inches)} deep")
        else:
            kind = "Pad"
            # The solid runs down to the authored bottom; the pad's own depth is authored.
            depth = (inches_16th(authored.thickness.inches) if authored is not None
                     else inches_16th_m(sample.z1_m - sample.z0_m))
            size = f"{made_ft_in_m(x1 - x0)} × {made_ft_in_m(y1 - y0)} × {depth} deep"
        rows.append((mark, kind, size, elevation_text(sample.z0_m),
                     " / ".join(sorted({_bearing_material(model, s) for s in solids})),
                     str(len(solids)), _carries(model, marks, solids)))
    for beam in grade_beams(model):
        element = model.plan.by_tag(beam.tag)
        section = cross_section(element.size)
        rows.append((marks.beam[beam.tag], "Grade beam",
                     f"{inches_16th(section.width_m / M_PER_IN)} wide × "
                     f"{inches_16th(section.depth_m / M_PER_IN)} deep",
                     elevation_text(beam.z0_m), mix_text(model, element.assembly), "1",
                     f"Top EL. {elevation_text(beam.z1_m)}"))
    return ScheduleTable(
        title="FOOTING AND PAD SCHEDULE",
        columns=("MARK", "TYPE", "SIZE", "BOTTOM EL.", "CONCRETE", "QTY", "CARRIES"),
        rows=tuple(rows), notes=stone_notes(model),
    )


def _bearing_material(model: ResolvedModel, solid: ResolvedSolid) -> str:
    """The pour's mix; a crushed-stone footing (IRC R403.5) has none to state."""
    if is_stone_footing(model, solid.tag):
        return "None; crushed stone, see note"
    authored = model.plan.by_tag(solid.tag)
    return mix_text(model, getattr(authored, "assembly", None) or solid.assembly)


def _carries(model: ResolvedModel, marks: FoundationMarks, solids: list[ResolvedSolid]) -> str:
    tags = {solid.tag for solid in solids}
    under = {getattr(model.plan.by_tag(tag), "under", None) for tag in tags} - {None}
    posts = [e for e in model.plan.all_elements()
             if e.element_kind == "Post" and getattr(e, "supported_by", None) in tags]
    out = [mark_list({marks.wall[tag] for tag in under if tag in marks.wall}),
           "Framed walls" if any(tag not in marks.wall for tag in under) else "",
           mark_list({marks.column[p.tag] for p in posts if p.tag in marks.column}),
           ", ".join(sorted({f"{p.size} post" for p in posts if p.tag not in marks.column}))]
    return ", ".join(part for part in out if part) or "—"


def _is_under_wall(model: ResolvedModel, authored) -> bool:
    hosted = model.plan.by_tag(getattr(authored, "under", "") or "")
    return hosted is not None and hosted.element_kind in ("Wall", "FoundationWall")


# --- walls ------------------------------------------------------------------------------


def _structural_thickness_m(wall: ResolvedWall) -> float:
    """The pour or the block, not the finished stack: what the crew forms or lays."""
    structural = [ly.thickness_m for ly in wall.layers
                  if ly.function == "structure" and not ly.is_cavity]
    return sum(structural) if structural else wall.thickness_m


def is_cast(model: ResolvedModel, wall: ResolvedWall) -> bool:
    return structure_is_concrete(model.plan, wall.assembly)


def _purpose(layer: Layer) -> str:
    """What a layer on a wall is for, ``""`` where that is another trade's work. A drainage
    layer moves water and is never called a membrane, whatever its product is."""
    if layer.function is LayerFunction.DRAINAGE:
        return "drainage board"
    if layer.function is LayerFunction.INSULATION:
        return "insulation"
    if layer.function is not LayerFunction.MEMBRANE:
        return ""
    return "waterproofing" if ControlLayer.WATER in (layer.control or ()) else "membrane"


def _layer_thickness(layer: Layer) -> str:
    """A sheet membrane is specified in mils; anything thicker in inches."""
    value: float = layer.thickness.inches
    if value < 0.25:
        return f"{value * 1000.0:.0f} mil"
    on_a_tape = abs(value * 16.0 - round(value * 16.0)) < 0.05
    return inches_16th(value) if on_a_tape else f'{value:.3g}"'


def _material_words(model: ResolvedModel, ref: str) -> str:
    """A material's plain name: its catalog name up to the first bracket, its spec left out."""
    material = model.plan.library.material(ref)
    name: str = material.name if material is not None else ref.replace("-", " ")
    return name.split(" (")[0].replace("vapour", "vapor")


def _named_for(model: ResolvedModel, layer: Layer, purposes: bool) -> str:
    """The material, and what it is for where its own name does not say."""
    words = _material_words(model, layer.material_ref)
    purpose = _purpose(layer) if purposes else ""
    if purpose == "drainage board":
        words = words.removesuffix(" membrane").removesuffix(" foundation")
        return words if "drainage" in words.lower() else f"{words} {purpose}"
    return words if purpose in words.lower() else f"{words} {purpose}"


def _layer_words(model: ResolvedModel, layers: list[Layer], faces: str = "",
                 purposes: bool = False) -> str:
    """``2 layers of 2" XPS rigid insulation, …``: each run of one product said once."""
    grouped: dict[tuple[str, str], int] = {}
    for layer in layers:
        key = (_layer_thickness(layer), _named_for(model, layer, purposes))
        grouped[key] = grouped.get(key, 0) + 1
    return ", ".join((f"{count} layers of " if count > 1 and not faces else "")
                     + f"{thickness} {name}" + (faces if count > 1 else "")
                     for (thickness, name), count in grouped.items())


def wall_construction(model: ResolvedModel, tag: str) -> str:
    assembly = model.plan.library.resolve_assembly(tag)
    if assembly is None:
        return "—"
    index = assembly.structure_index() or 0
    layers = [ly for ly in assembly.layers if _purpose(ly)]
    inside = {ly.material_ref for ly in assembly.layers[:index]}
    both = [ly for ly in layers if ly.function.value == "insulation"
            and ly.material_ref in inside
            and any(o.material_ref == ly.material_ref for o in assembly.layers[index + 1:])]
    rest = [ly for ly in layers if ly not in both]
    base = _material_words(model, assembly.layers[index].material_ref)
    parts = [base, _layer_words(model, both, ", each face", purposes=True),
             _layer_words(model, rest, purposes=True)]
    return ", ".join(part for part in parts if part)


def _wall_schedule(model: ResolvedModel, marks: FoundationMarks) -> ScheduleTable:
    grouped: dict[str, list[ResolvedWall]] = defaultdict(list)
    for wall in foundation_walls(model):
        grouped[marks.wall[wall.tag]].append(wall)
    rows: list[tuple[str, ...]] = []
    for mark, walls in sorted(grouped.items(), key=lambda item: mark_order(item[0])):
        sample = walls[0]
        run_ft = sum(wall_length_m(wall) for wall in walls) * FT_PER_M
        rows.append((mark, inches_16th_m(_structural_thickness_m(sample)),
                     wall_construction(model, sample.assembly),
                     mix_text(model, sample.assembly) if is_cast(model, sample) else "—",
                     f"{run_ft:,.0f} LF", elevation_text(sample.z1_m),
                     elevation_text(sample.z0_m)))
    return ScheduleTable(
        title="FOUNDATION WALL SCHEDULE",
        columns=("MARK", "THICK", "CONSTRUCTION, INSIDE FACE FIRST", "CONCRETE", "LENGTH",
                 "TOP EL.", "BOTTOM EL."),
        rows=tuple(rows),
    )


# --- footing beds -----------------------------------------------------------------------


def _bed_schedule(model: ResolvedModel, marks: FoundationMarks) -> ScheduleTable:
    grouped: dict[str, list[Any]] = defaultdict(list)
    for bed in model.footing_beddings:
        grouped[marks.bed[bed.tag]].append(bed)
    rows: list[tuple[str, ...]] = []
    for mark, beds in sorted(grouped.items(), key=lambda item: mark_order(item[0])):
        bed = beds[0]
        under = {marks.concrete[b.host] for b in beds if b.host in marks.concrete}
        course, liner, *rest = bed_extras(bed)
        text = ", ".join(filter(None, (liner, course, *rest)))
        rows.append((mark, inches_16th_m(bed.z1_m - bed.z0_m), bed.aggregate, mark_list(under),
                     _bed_drain(model, marks, beds), (text[:1].upper() + text[1:]) or "—"))
    return ScheduleTable(
        title="FOOTING BED SCHEDULE",
        columns=("MARK", "DEPTH", "COMPACTED FILL", "UNDER", "DRAIN", "ALSO"),
        rows=tuple(rows),
    )


def bed_extras(bed: Any) -> tuple[str, str, str, str]:
    """What a bed has besides its drained stone, ``""`` for each it has not: the soakaway
    course under it, the liner, the edge foam, foam cast in."""
    return (
        f"{inches_16th_m(bed.z0_m - bed.stone_z0_m)} soakaway course below, not counted for frost"
        if bed.stone_z0_m < bed.z0_m else "",
        "nonwoven geotextile liner" if bed.geotextile else "",
        f"{inches_16th_m(bed.perimeter_insulation_m)} rigid foam at the perimeter"
        if bed.perimeter_insulation_m is not None else "",
        "foam cast in the stone" if bed.cast_foam_in_aggregate else "")


def _bed_drain(model: ResolvedModel, marks: FoundationMarks, beds: list[Any]) -> str:
    bed = beds[0]
    kind = drain_kind(model, bed)
    if kind == "bed":
        to = [b.discharge_ref or (b.drain_tile_spec.discharge if b.drain_tile_spec else "")
              for b in beds]
        where = f"to bed {mark_list({marks.bed[t] for t in to if t in marks.bed})}"
    else:
        where = {"sump": "to the sump", "soakaway": "to its soakaway course",
                 "daylight": "to daylight"}.get(kind, "")
    if not bed.drain_tile:
        return f"No pipe; stone drains {where}" if bed.in_drainage else "None"
    size = (f"{inches_16th_m(bed.drain_tile_spec.diameter_m)} drain tile"
            if bed.drain_tile_spec is not None else "Drain tile")
    return f"{size} {where}".strip() if where else f"{size}, outlet is {item_ref(DRAIN_OUTLET)}"


# --- slabs ------------------------------------------------------------------------------


def _poured_area_m2(slab: ResolvedSolid) -> float:
    """The concrete's own plan area: the outline less its voids."""
    if not slab.voids:
        return abs(polygon_area(slab.outline))
    return float(difference(Polygon(slab.outline),
                            union_all([Polygon(ring) for ring in slab.voids])).area)


def under_slab_text(model: ResolvedModel, slab: ResolvedSolid) -> str:
    """Everything the slab assembly stacks below its structural layer, top first."""
    assembly = model.plan.library.resolve_assembly(slab.assembly) if slab.assembly else None
    index = assembly.structure_index() if assembly is not None else None
    if assembly is None or index is None:
        return ""
    return _layer_words(model, list(assembly.layers[index + 1:]))


def slab_use(model: ResolvedModel, slab: ResolvedSolid) -> str:
    """What the slab is, from what stands on it: a floor, a pad, a step."""
    shape = Polygon(slab.outline)
    for room in model.rooms:
        if len(room.clear_face) > 2 and shape.contains(Point(outline_center(room.clear_face))) \
                and _bears(model, room, slab):
            garage = str(room.occupancy).endswith("garage")
            return f"{'Garage' if garage else room.storey.replace('-', ' ').capitalize()} floor"
    machines = {e.tag for e in model.plan.all_elements() if e.element_kind == "Equipment"}
    if any(item.tag in machines and shape.contains(Point(item.position))
           for item in model.canvas_objects):
        return "Equipment pad"
    if any(other.tag != slab.tag and abs(other.z1_m - slab.z1_m) > 0.05
           and Polygon(other.outline).intersection(shape).area > 0.3 * min(
               shape.area, Polygon(other.outline).area)
           for other in slabs_on_grade(model)):
        return "Step"
    return "Exterior slab"


def _bears(model: ResolvedModel, room, slab: ResolvedSolid) -> bool:
    storey = next((s for s in model.plan.storeys if s.tag == room.storey), None)
    return storey is not None and abs(storey.elevation.meters - slab.z1_m) < 1.0


def _slab_schedule(model: ResolvedModel, marks: FoundationMarks) -> ScheduleTable:
    fiber = set(fiber_only_slabs(model))
    rows: list[tuple[str, ...]] = []
    for slab in slabs_on_grade(model):
        spec = getattr(model.plan.by_tag(slab.tag), "reinforcement", None)
        rows.append((
            marks.slab[slab.tag], slab_use(model, slab), inches_16th_m(slab.z1_m - slab.z0_m),
            f"{_poured_area_m2(slab) * SF_PER_M2:,.0f} SF", elevation_text(slab.z1_m),
            mix_text(model, slab.assembly), "See schedule" if spec is not None else
            FIBER_ONLY if slab.tag in fiber else open_cell(SLAB_STEEL),
            under_slab_text(model, slab) or open_cell(SLAB_BASE),
        ))
    return ScheduleTable(
        title="SLAB-ON-GRADE SCHEDULE",
        columns=("MARK", "USE", "THICK", "AREA", "TOP EL.", "CONCRETE", "STEEL",
                 "UNDER THE SLAB, TOP FIRST"),
        rows=tuple(rows),
    )


# --- sleeves ----------------------------------------------------------------------------

_SERVES = {"water_cold": "Cold water", "water_hot": "Hot water", "power_240": "Power",
           "power_120": "Power", "data": "Data"}


def _sleeve_in(model: ResolvedModel, sleeve, marks: FoundationMarks) -> str:
    """The pour a sleeve is cast in, or the footing it passes beneath."""
    mark = marks.concrete.get(sleeve.host_slab, "—")
    host = next((s for s in bearing_solids(model) if s.tag == sleeve.host_slab), None)
    below = (host is not None and sleeve.axis == "horizontal" and sleeve.center_z_m is not None
             and sleeve.center_z_m + sleeve.sleeve_d_m / 2.0 <= host.z0_m + 0.01)
    return f"Under {mark}" if below else mark


def _sleeve_schedule(model: ResolvedModel, marks: FoundationMarks) -> ScheduleTable:
    boxes = origin_structures(model)
    rows: list[tuple[str, ...]] = []
    for sleeve in cast_sleeves(model):
        box = structure_box(boxes, sleeve.center)
        x0, y0 = box[:2] if box is not None else (0.0, 0.0)
        level = (elevation_text(sleeve.center_z_m)
                 if sleeve.axis == "horizontal" and sleeve.center_z_m is not None else "Vertical")
        rows.append((marks.sleeve[sleeve.tag],
                     _SERVES.get(sleeve.purpose, sleeve.purpose.replace("_", " ").capitalize()),
                     inches_16th_m(sleeve.sleeve_d_m), _sleeve_in(model, sleeve, marks),
                     level,
                     offset_words((sleeve.center[0], sleeve.center[0]), x0, "west"),
                     offset_words((sleeve.center[1], sleeve.center[1]), y0, "south")))
    where = corner_words(model, [sleeve.center for sleeve in cast_sleeves(model)])
    return ScheduleTable(
        title="CAST-IN SLEEVE SCHEDULE",
        columns=("NO.", "FOR", "SLEEVE", "IN", "CENTER EL.", "EAST", "NORTH"),
        rows=tuple(rows),
        notes=(f"East and north are to the sleeve's center, from {where} it is in.",),
    )
