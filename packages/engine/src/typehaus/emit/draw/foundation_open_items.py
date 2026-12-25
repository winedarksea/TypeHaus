"""What S-100 cannot say: the findings behind it, and the open items the sheet prints.

A foundation sheet that prints bars nobody specified is worse than one that names the gap, so
every gap is a row with whoever closes it.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from typehaus.checks.soil import governing_frost_depth_in
from typehaus.emit.draw.braced_wall_portal_bolts import house_bolt_items
from typehaus.emit.draw.foundation_dig_order import dig_order_items
from typehaus.emit.draw.foundation_marks import (
    FoundationMarks,
    bearing_solids,
    drain_kind,
    foundation_marks,
    grade_beams,
    mark_list,
    walls_text,
)
from typehaus.emit.draw.foundation_reinforcement import (
    CONCRETE,
    COVER,
    DRAIN_OUTLET,
    LAP,
    SLAB_BASE,
    SLAB_STEEL,
    WALL_STEEL,
    _reinforced_elements,
    cover_text,
    fiber_only_slabs,
    plain_concrete_walls,
    stated_walls,
)
from typehaus.emit.draw.foundation_stone import stone_items
from typehaus.emit.draw.open_items import OpenItem
from typehaus.emit.draw.place import by_rule, drawn_place, house_preferences
from typehaus.findings import GATE_OK, Finding, Result, Severity
from typehaus.model.enums import ControlLayer, LayerFunction
from typehaus.resolve.assembly_material import (
    assembly_structure_material,
    structure_is_concrete,
)
from typehaus.resolve.concrete import concrete_spec_of
from typehaus.resolve.foundation_walls import foundation_walls
from typehaus.resolve.ground_slabs import slabs_on_grade
from typehaus.resolve.model import ResolvedModel, ResolvedSolid

if TYPE_CHECKING:
    from typing import Any

    from typehaus.jurisdictions import JurisdictionProfile


#: The permit checklist's own line for it.
WATERPROOFING = "Foundation drainage and waterproofing"


def _water_control_layers(assembly: Any) -> list[Any]:
    """Layers that waterproof the earth face, by ``code.MN_1309_0406_waterproofing``'s own
    criterion."""
    return [layer for layer in assembly.layers
            if ControlLayer.WATER in (layer.control or set())
            and layer.function in (LayerFunction.MEMBRANE, LayerFunction.SHEATHING,
                                   LayerFunction.CLADDING)]


def waterproofing_verdict(model: ResolvedModel) -> tuple[set[str] | None, set[str]]:
    """``(walls the rule reaches, those it does not pass)`` as
    ``code.MN_1309_0406_waterproofing`` concluded; ``None`` where the site states no grade."""
    from typehaus.checks.code.residential.foundation_protection import (
        foundation_waterproofing,
        retaining_walls,
    )
    from typehaus.checks.run import build_context_from_model

    if model.plan.project.site.grade is None:
        return None, set()
    ctx = build_context_from_model(model, [], preferences=house_preferences(model))
    return ({wall.tag for wall in retaining_walls(ctx)},
            {tag for finding in foundation_waterproofing(ctx)
             if finding.result not in GATE_OK for tag in finding.element_tags})


def _waterproofing_items(model: ResolvedModel, marks: FoundationMarks) -> list[OpenItem]:
    rule = drawn_place(model).rules.waterproofing
    needs, failing = waterproofing_verdict(model)
    if needs is None:
        return [OpenItem("The site's finished grade is not stated, so the walls that need "
                         f"waterproofing cannot be told{by_rule(rule)}.", "Designer")
                ] if marks.wall and rule else []
    bare = {tag for tag in failing if (a := model.plan.library.resolve_assembly(
        getattr(model.wall(tag), "assembly", ""))) is None or not _water_control_layers(a)}
    said = [f"w{walls_text({marks.wall[t] for t in tags})[1:]}: {what}"
            for tags, what in (
                (bare, "they hold earth back from an interior space below grade and no "
                       "waterproofing is specified"),
                (failing - bare if rule else set(),
                 "the waterproofing specified is not on the state's list, or stops short of "
                 "finished grade")) if tags]
    text = ". W".join(part[1:] for part in said)
    return [OpenItem(f"W{text}{by_rule(rule)}.", "Designer", key=WATERPROOFING)
            ] if said else []


def foundation_open_items(model: ResolvedModel, profile: JurisdictionProfile | None = None,
                          ) -> list[OpenItem]:
    """Every gap on this sheet and who closes it."""
    from typehaus.emit.draw.foundation_frost_notes import frost_notes

    marks = foundation_marks(model)
    depth = governing_frost_depth_in(model.plan, profile)
    replaced = frost_notes(model, depth, marks)[1] if depth is not None else []
    raised = {finding.check_id.rsplit(".", 1)[-1]: finding
              for finding in foundation_sheet_findings(model)}
    items: list[OpenItem] = []
    if "slab_reinforcement" in raised:
        plain = mark_list(marks.slab[t] for t in raised["slab_reinforcement"].element_tags)
        items.append(OpenItem(f"Slabs {plain}: no reinforcing steel is specified. Confirm, or "
                              "specify steel.", "Owner and engineer, before the pour",
                              key=SLAB_STEEL))
    if "vapour_retarder" in raised:
        tags = mark_list(marks.slab[t] for t in raised["vapour_retarder"].element_tags)
        items.append(OpenItem(f"Slabs {tags}: no vapor retarder is specified under the slab.",
                              "Designer"))
    if bare := bare_slabs(model):
        items.append(OpenItem(f"Slabs {mark_list(marks.slab[t] for t in bare)}: the base under "
                              "the slab is not specified.", "Designer, before the pour",
                              key=SLAB_BASE))
    if plain_walls := {marks.wall[tag] for tag in plain_concrete_walls(model)}:
        items.append(OpenItem(f"W{walls_text(plain_walls)[1:]}: no reinforcing steel is "
                              "specified. Confirm plain concrete, or specify steel.",
                              "Engineer, before the pour", key=WALL_STEEL))
    items += _missing_values(model, marks)
    items += _waterproofing_items(model, marks)
    if "sill_anchorage" in raised:
        items.append(OpenItem("Sill anchors: none are specified.", "Designer, before the pour",
                              key="Sill-plate anchorage"))
    items += house_bolt_items(model)
    if "footing_size" in raised:
        items.append(OpenItem(f"{len(raised['footing_size'].element_tags)} footings have no "
                              "stated size.", "Designer, before the pour"))
    if any(bed.drain_tile and not drain_kind(model, bed) for bed in model.footing_beddings):
        items.append(OpenItem("Footing drain tile: no outlet is stated.", "Designer",
                              key=DRAIN_OUTLET))
    if replaced:
        items.append(OpenItem(f"Footings {mark_list(replaced)}: frost protection by soil "
                              "replacement needs acceptance.",
                              "Building official and engineer"))
    return items + dig_order_items(model) + stone_items(model, profile)


def bare_slabs(model: ResolvedModel) -> list[str]:
    """Slabs on grade with nothing said about what they are poured on."""
    from typehaus.emit.draw.foundation_schedule import under_slab_text

    return [slab.tag for slab in slabs_on_grade(model) if not under_slab_text(model, slab)]


def _missing_values(model: ResolvedModel, marks: FoundationMarks) -> list[OpenItem]:
    """Strengths, covers and lap classes the schedules cite as open items."""
    pours = [(marks.concrete[item.tag], item.assembly or getattr(
                  model.plan.by_tag(item.tag), "assembly", None))
             for item in (*foundation_walls(model), *bearing_solids(model),
                          *slabs_on_grade(model), *grade_beams(model))]
    no_mix = {mark for mark, assembly in pours
              if (not assembly or concrete_spec_of(model.plan, assembly) is None)
              and (assembly_structure_material(model.plan, assembly) is None
                   or structure_is_concrete(model.plan, assembly))}
    steel = _reinforced_elements(model)
    in_words = {marks.wall[wall.tag] for wall, _bars in stated_walls(model)}
    no_lap = in_words | {marks.concrete[e.tag] for e in steel if e.reinforcement.lap_class is None}
    no_cover = in_words | {marks.concrete[e.tag] for e in steel if cover_text(
        e.reinforcement, concrete_spec_of(model.plan, e.assembly)) is None}
    return [OpenItem(f"{mark_list(tags)}: the {what} is not stated.", "Engineer, before the pour",
                     key=key)
            for tags, what, key in ((no_mix, "concrete strength", CONCRETE),
                                    (no_cover, "bar cover", COVER),
                                    (no_lap, "bar lap class", LAP)) if tags]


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
    # A plain slab is legal; one that states neither steel nor a mesh-replacing fiber dose is
    # a gap, so it is named here.
    fiber = set(fiber_only_slabs(model))
    unanswered = [slab.tag for slab in slabs if slab.tag not in fiber
                  and getattr(model.plan.by_tag(slab.tag), "reinforcement", None) is None]
    if unanswered:
        findings.append(Finding(
            severity=Severity.WARN, check_id="sheet.foundation.slab_reinforcement",
            message="slab on grade states neither a ReinforcementSpec nor a macro-synthetic or "
                    "steel fiber dose: " + ", ".join(unanswered),
            element_tags=tuple(unanswered), result=Result.UNKNOWN,
            fix_hint="author reinforcement=ReinforcementSpec(bars=(BarSpec(...),)) on the "
                     "Slab, or a FiberSpec with a dose on its mix",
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
                    "foundation plan shows no waterproofing callout"
                    + by_rule(drawn_place(model).rules.waterproofing),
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
