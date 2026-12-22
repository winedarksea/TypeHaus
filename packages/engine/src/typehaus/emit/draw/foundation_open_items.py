"""What S-100 cannot say: the findings behind it, and the open items the sheet prints.

A foundation sheet that prints bars nobody specified is worse than one that names the gap, so
every gap is a row with whoever closes it.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from typehaus.emit.draw.foundation_marks import (
    FoundationMarks,
    bearing_solids,
    drain_kind,
    foundation_marks,
    foundation_walls,
    grade_beams,
    mark_list,
    slabs_on_grade,
)
from typehaus.emit.draw.foundation_reinforcement import _cover_text, _reinforced_elements
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.findings import Finding, Result, Severity
from typehaus.model.enums import ControlLayer, LayerFunction
from typehaus.resolve.assembly_material import assembly_structure_material
from typehaus.resolve.concrete import concrete_spec_of
from typehaus.resolve.model import ResolvedModel, ResolvedSolid

if TYPE_CHECKING:
    from typing import Any


def _water_control_layers(assembly: Any) -> list[Any]:
    """Layers that waterproof the earth face, by ``code.MN_1309_0406_waterproofing``'s own
    criterion, so the sheet and the verdict cannot disagree about one wall."""
    return [layer for layer in assembly.layers
            if ControlLayer.WATER in (layer.control or set())
            and layer.function in (LayerFunction.MEMBRANE, LayerFunction.SHEATHING,
                                   LayerFunction.CLADDING)]


def open_items_schedule(model: ResolvedModel, replaced: list[str]) -> ScheduleTable:
    """Every gap on this sheet and who closes it. ``replaced``: footings on a frost section."""
    marks = foundation_marks(model)
    raised = {finding.check_id.rsplit(".", 1)[-1]: finding
              for finding in foundation_sheet_findings(model)}
    rows: list[tuple[str, str]] = []
    slabs = slabs_on_grade(model)
    if "slab_reinforcement" in raised:
        plain = mark_list(marks.slab[t] for t in raised["slab_reinforcement"].element_tags)
        fiber = mark_list(marks.slab[s.tag] for s in slabs if _has_fiber(model, s))
        rows.append((f"Slabs {plain}: no reinforcing steel is specified."
                     + (f" Fiber alone is in the mix of {fiber}." if fiber else "")
                     + " Confirm, or specify steel.", "Owner and engineer, before the pour"))
    if slabs:
        rows.append(("Slab control joints: no layout is drawn.",
                     "Concrete contractor proposes, owner accepts, before the pour"))
    if "vapour_retarder" in raised:
        tags = mark_list(marks.slab[t] for t in raised["vapour_retarder"].element_tags)
        rows.append((f"Slabs {tags}: no vapor retarder is specified under the slab.", "Designer"))
    rows.extend(_missing_values(model, marks))
    dry = {marks.wall[w.tag] for w in foundation_walls(model)
           if (a := model.plan.library.resolve_assembly(w.assembly)) is None
           or not _water_control_layers(a)}
    if dry:
        rows.append((f"Walls {mark_list(dry)}: no waterproofing is specified. Confirm that they "
                     "enclose no usable space below grade (Minn. R. 1309.0406).", "Designer"))
    if "sill_anchorage" in raised:
        rows.append(("Sill anchors: none are specified.", "Designer, before the pour"))
    if "footing_size" in raised:
        rows.append((f"{len(raised['footing_size'].element_tags)} footings have no stated size.",
                     "Designer, before the pour"))
    if any(bed.drain_tile and not drain_kind(model, bed) for bed in model.footing_beddings):
        rows.append(("Footing drain tile: no outlet is stated.", "Designer"))
    if replaced:
        rows.append((f"Footings {mark_list(replaced)}: frost protection by soil replacement needs "
                     "acceptance.", "Building official and engineer, before excavation"))
    return ScheduleTable(title="OPEN ITEMS", columns=("NO.", "ITEM", "CLOSED BY"),
                         rows=tuple((str(i), *row) for i, row in enumerate(rows, start=1)))


def _has_fiber(model: ResolvedModel, slab: ResolvedSolid) -> bool:
    spec = concrete_spec_of(model.plan, slab.assembly) if slab.assembly else None
    return spec is not None and spec.fiber is not None


def _missing_values(model: ResolvedModel, marks: FoundationMarks) -> list[tuple[str, str]]:
    """Strengths, covers and lap classes the schedules above print as "Not stated"."""
    pours = [(marks.concrete[item.tag], item.assembly or getattr(
                  model.plan.by_tag(item.tag), "assembly", None))
             for item in (*foundation_walls(model), *bearing_solids(model),
                          *slabs_on_grade(model), *grade_beams(model))]
    no_mix = {mark for mark, assembly in pours
              if (not assembly or concrete_spec_of(model.plan, assembly) is None)
              and assembly_structure_material(model.plan, assembly) in (None, "concrete")}
    steel = _reinforced_elements(model)
    no_lap = {marks.concrete[e.tag] for e in steel if e.reinforcement.lap_class is None}
    no_cover = {marks.concrete[e.tag] for e in steel if _cover_text(
        e.reinforcement, concrete_spec_of(model.plan, e.assembly)) == "Not stated"}
    rows = []
    for tags, what in ((no_mix, "concrete strength is"), (no_cover, "bar cover is"),
                       (no_lap, "bar lap class is")):
        if tags:
            rows.append((f"{mark_list(tags)}: {what} not stated.", "Engineer, before the pour"))
    return rows


def _sill_anchorage_findings(model: ResolvedModel) -> list[Finding]:
    """What S-100 cannot say about sill anchorage — which is now only the empty case.

    ``ConnectorKind.ANCHOR_BOLT`` lets a house author cast-in bolts, and the take-off
    separately derives strap anchors off the sill runs at a stated pitch. Either is real
    anchorage and both now SCHEDULE (``anchorage_schedule``); what used to be a WARN over a
    hundred and thirty-seven derived anchors was the sheet declining to print a number it
    was already holding. The finding survives for the house that models neither.
    """
    from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG
    from typehaus.model.enums import ConnectorKind
    from typehaus.takeoff.anchors import mudsill_anchor_rows

    walls = tuple(wall.tag for wall in foundation_walls(model))[:1]
    if [e for e in model.plan.all_elements()
            if e.element_kind == "Connector" and e.kind is ConnectorKind.ANCHOR_BOLT]:
        return []  # a modelled bolt carries its own diameter/embedment; the schedule reads it

    config = DEFAULT_HARDWARE_TAKEOFF_CONFIG
    rows = mudsill_anchor_rows(model, config.sill_plate_anchors,
                               config.sill_plate_takeoff_category)
    if rows:
        return []  # derived anchors, scheduled by mark on the sheet
    return [Finding(
        severity=Severity.WARN, check_id="sheet.foundation.sill_anchorage",
        message="sill-plate anchorage is not modelled — no sill-plate construction return "
                "reaches the anchor rule and no anchor-bolt Connector is authored, so the "
                "foundation plan shows no anchor spacing",
        element_tags=walls, result=Result.UNKNOWN,
        fix_hint="give the wall a sill-plate ConstructionRule, or author ANCHOR_BOLT "
                 "Connector elements with a diameter and an embedment")]


def foundation_sheet_findings(model: ResolvedModel) -> list[Finding]:
    """Permit-set datums the foundation plan must show that the model does not carry.

    Reported rather than drawn: a foundation sheet that prints "#4 @ 16" O.C. E.W." nobody
    authored is worse than one that says the input is missing.
    """
    findings: list[Finding] = []
    slabs = slabs_on_grade(model)
    # ``Slab.reinforcement`` exists now, so this reports the pours that state none rather
    # than the schema that could not hold one. A plain slab is legal; a plain slab the
    # sheet is silent about is not, which is why it is still named here.
    unreinforced = [slab.tag for slab in slabs
                    if getattr(model.plan.by_tag(slab.tag), "reinforcement", None) is None]
    if unreinforced:
        findings.append(Finding(
            severity=Severity.WARN, check_id="sheet.foundation.slab_reinforcement",
            message="no slab on grade carries a ReinforcementSpec, so the foundation plan "
                    "shows no slab reinforcement callout: " + ", ".join(unreinforced),
            element_tags=tuple(unreinforced), result=Result.UNKNOWN,
            fix_hint="author reinforcement=ReinforcementSpec(bars=(BarSpec(...),)) on the "
                     "Slab, or record the decision to pour it plain",
        ))
    unretarded = [slab.tag for slab in slabs
                  if _within_the_building(model, slab)
                  and not _has_vapour_retarder(model, slab)]
    if unretarded:
        findings.append(Finding(
            severity=Severity.WARN, check_id="sheet.foundation.vapour_retarder",
            message="no under-slab vapour retarder in the slab assembly — no layer declares "
                    "the VAPOR control layer below the slab structure",
            element_tags=tuple(unretarded), result=Result.UNKNOWN,
            fix_hint="add a MEMBRANE layer with control={VAPOR} below the slab's STRUCTURE "
                     "layer in the slab assembly",
        ))
    walls = foundation_walls(model)
    if walls:
        findings.extend(_sill_anchorage_findings(model))
    # Presence only. WHICH walls the rule reaches is
    # code.MN_1309_0406_waterproofing's question and
    # it asks a second one this sheet does not re-derive (does the wall enclose space below
    # grade); a house with no water-control layer anywhere has nothing for either to print.
    if walls and not any(
            _water_control_layers(assembly)
            for assembly in {model.plan.library.resolve_assembly(wall.assembly)
                             for wall in walls} if assembly is not None):
        findings.append(Finding(
            severity=Severity.WARN, check_id="sheet.foundation.waterproofing",
            message="no foundation-wall assembly carries a water-control layer, so the "
                    "foundation plan shows no waterproofing callout (Minn. R. 1309.0406)",
            element_tags=tuple(wall.tag for wall in walls)[:1], result=Result.UNKNOWN,
            fix_hint="add a MEMBRANE layer with control={WATER} outboard of the STRUCTURE "
                     "layer in the foundation wall assembly",
        ))
    unscheduled = [solid.tag for solid in bearing_solids(model)
                   if solid.category == "footing" and model.plan.by_tag(solid.tag) is None]
    if unscheduled:
        findings.append(Finding(
            severity=Severity.WARN, check_id="sheet.foundation.footing_size",
            message="footing solid has no authored Footing element, so its width/depth "
                    "cannot be scheduled", element_tags=tuple(unscheduled),
            result=Result.UNKNOWN))
    return findings


def _within_the_building(model: ResolvedModel, slab: ResolvedSolid) -> bool:
    """Is this a slab IRC R506.2.3 is talking about?

    R506.2.3 requires the retarder under a slab "in contact with the ground" *within the
    building*, and its exception names what is outside that: garages, utility buildings,
    unheated accessory structures, and flatwork not likely to be enclosed and heated later.
    Asked of every slab bearing on grade, this reported the garden's own floor and a garage
    step-down as missing a retarder they must not have — one under an exterior slab protects
    nothing, and traps water in a pour with weather on both sides of it.

    "Within the building" is read as "under a conditioned room", and deliberately NOT as "has
    a room over it": a garage slab has one, and R506.2.3 names garages in its exception.
    """
    from shapely.geometry import Polygon

    if len(slab.outline) < 3:
        return False
    footprint = Polygon(slab.outline)
    if not footprint.is_valid or footprint.area <= 0.0:
        return False
    covered = 0.0
    for room in model.rooms:
        if not room.conditioned or len(room.clear_face) < 3:
            continue
        face = Polygon(room.clear_face)
        if face.is_valid and face.area > 0.0:
            covered += footprint.intersection(face).area
    return bool(covered > 0.5 * footprint.area)


def _has_vapour_retarder(model: ResolvedModel, slab: ResolvedSolid) -> bool:
    assembly = model.plan.library.resolve_assembly(slab.assembly) if slab.assembly else None
    if assembly is None:
        return False
    structure_index = assembly.structure_index()
    below = assembly.layers[structure_index + 1:] if structure_index is not None else ()
    return any(ControlLayer.VAPOR in layer.control
               or layer.function is LayerFunction.MEMBRANE for layer in below)
