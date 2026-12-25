"""The trim a metal wall panel's kit leaves unnamed where the building needs it.

An unnamed part is drawn and billed nowhere (decision #214), so it is reported here, once a
material, as is a part the trim catalog does not hold. A door's head and jamb are advice: a
door may be flashed and cased off the kit.
"""

from __future__ import annotations

from collections import defaultdict

from typehaus.checks.integrity.cladding_trim_runs import metal_wall_openings
from typehaus.findings import recommendation, unknown
from typehaus.library.trim.catalog import kit_part, soffit_receiver, trim_profiles
from typehaus.model.cladding_trim import METAL_PANEL_FINISHES, TrimCondition
from typehaus.resolve.cladding_trim.openings import SMALL_PENETRATION_M
from typehaus.resolve.cladding_trim.runs import covered_below, metal_faces
from typehaus.resolve.cladding_trim.wall_tops import exposed_wall_top_edges

_LIBRARY_KITS = "PBR_KIT, BBD_KIT or CORRUGATED_KIT in typehaus.library.trim.kits"
_WINDOW = (TrimCondition.OPENING_HEAD, TrimCondition.OPENING_JAMB, TrimCondition.OPENING_SILL,
           TrimCondition.PANEL_END)


def needed_conditions(model) -> dict[str, dict[TrimCondition, set[str]]]:
    """``{material: {condition: wall tags}}`` for every metal wall panel."""
    needs = defaultdict(lambda: defaultdict(set))
    kits = {m.tag: m.trim_kit for m in model.plan.library.materials}
    faces = list(metal_faces(model, METAL_PANEL_FINISHES))
    clad = defaultdict(set)
    for face in faces:
        clad[face.wall.tag].add(face.layer.material_ref)
        if not face.on_roof() and not covered_below(face, faces):
            needs[face.layer.material_ref][TrimCondition.BASE].add(face.wall.tag)

    def on_wall(tag, *conditions):
        for ref in clad.get(tag, ()):
            for condition in conditions:
                needs[ref][condition].add(tag)

    for opening, wall in metal_wall_openings(model, ("window", "rough_opening")):
        if opening.kind == "window" or max(opening.width_m, opening.height_m) \
                >= SMALL_PENETRATION_M:
            on_wall(wall.tag, *_WINDOW)
    for junction in model.junctions:
        tags = [incident.wall_tag for incident in junction.incidents]
        if junction.kind == "l" and len(tags) == 2 and all(tag in clad for tag in tags):
            for tag in tags:
                on_wall(tag, TrimCondition.OUTSIDE_CORNER)
    for edge in exposed_wall_top_edges(model):
        ref = edge.face.layer.material_ref
        needs[ref][edge.condition].add(edge.wall.tag)
        if edge.condition is TrimCondition.EAVE_TOP and soffit_receiver(edge.product, model.plan):
            needs[ref][TrimCondition.PANEL_TOP].add(edge.wall.tag)
    for mount in model.mount_blocks:
        if mount.kind == "block":
            on_wall(mount.wall_tag, TrimCondition.PANEL_TOP)
    for ref, conditions in needs.items():
        base = trim_profiles(model.plan).get(kits[ref].get(TrimCondition.BASE, ""))
        if base is not None and base.ends_panel:
            conditions[TrimCondition.PANEL_END] |= conditions[TrimCondition.BASE]
    return needs


def kit_gaps(model, check_id: str) -> list:
    kits = {m.tag: m.trim_kit for m in model.plan.library.materials}
    findings = []
    for ref, conditions in sorted(needed_conditions(model).items()):
        lacks = [c for c in TrimCondition if conditions.get(c) and not kits[ref].get(c)]
        if lacks:
            walls = sorted(set().union(*(conditions[c] for c in lacks)))
            findings.append(unknown(
                check_id, f"{ref}'s trim_kit names no part for "
                f"{', '.join(c.value for c in lacks)}, so none is drawn or billed; name each "
                f"one, or take a library kit ({_LIBRARY_KITS})", tuple(walls)))
    return findings


def door_kit_gaps(model, check_id: str) -> list:
    """One recommendation for each panel whose kit leaves a door's head or jamb unnamed."""
    kits = {m.tag: m.trim_kit for m in model.plan.library.materials
            if m.finish in METAL_PANEL_FINISHES}
    doors = defaultdict(set)
    for opening, wall in metal_wall_openings(model, ("door",)):
        for ref in {layer.material_ref for layer in wall.layers
                    if layer.function == "cladding" and layer.material_ref in kits}:
            doors[ref].add(opening.tag)
    findings = []
    for ref, tags in sorted(doors.items()):
        lacks = [c.value for c in (TrimCondition.DOOR_HEAD, TrimCondition.DOOR_JAMB)
                 if not kits[ref].get(c)]
        if lacks:
            findings.append(recommendation(
                check_id, f"{ref}'s trim_kit names no part for {', '.join(lacks)}, so the "
                "panel's edge at a door is drawn and billed bare", tuple(sorted(tags)),
                fix="name each one in the kit, or order that trim with the door"))
    return findings


def unknown_parts(model, check_id: str) -> list:
    """One finding for each wall material whose kit names parts the catalog cannot supply."""
    walls = defaultdict(set)
    for wall in model.walls:
        for layer in wall.layers:
            walls[layer.material_ref].add(wall.tag)
    findings = []
    for material in model.plan.library.materials:
        bad = [f"{key} for {condition.value}" for condition, key in material.trim_kit.items()
               if key and kit_part(material, condition, model.plan) is None]
        if bad and material.tag in walls:
            findings.append(unknown(
                check_id, f"{material.tag}'s trim_kit names {', '.join(bad)}: the trim catalog "
                "(typehaus.library.trim.catalog) holds no such part for it, so none is drawn "
                "or billed", tuple(sorted(walls[material.tag]))))
    return findings
