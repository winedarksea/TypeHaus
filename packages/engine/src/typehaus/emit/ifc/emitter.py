"""IFC4 emitter over the ResolvedModel (WP1.7).

Core LOD = one IfcWall per wall with IfcMaterialLayerSetUsage + shared IfcWallType;
framed LOD additionally aggregates generated members. Parent GUIDs are identical across
LODs (diff stability). GUIDs are derived from (project_uuid, uid) so moved/renamed
elements keep their GlobalId. Determinism: sorted iteration + pinned OwnerHistory.

This file is the facade and the running order, nothing else: the discipline emitters live in
``architectural``/``structural``/``mep``/``site`` beside it (plus the older ``roof`` and
``electrical``), and the IfcOpenShell calls live in ``lowlevel``. ``emit_ifc`` stays here
because the *sequence* is the contract — spatial structure before the elements it contains,
elements before the systems that group them — and every caller outside this package imports
it (and only it) from this module.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from typehaus._meta import IFC_APP_NAME, PSET_SOURCE
from typehaus.emit.ifc import lowlevel as ll
from typehaus.emit.ifc.analytical import attach_orphan_sections, emit_analytical
from typehaus.emit.ifc.analytical_loads import emit_analytical_loads
from typehaus.emit.ifc.architectural import (
    _emit_furniture,
    _emit_opening,
    _emit_opening_types,
    _emit_resolved_placeables,
    _emit_space,
    _emit_wall,
    _emit_wall_types,
    is_external_wall,
)
from typehaus.emit.ifc.duct_segments import emit_duct_runs
from typehaus.emit.ifc.electrical import emit_conduits, emit_light_runs, emit_solar_panels
from typehaus.emit.ifc.engineering_pset import attach_engineering_psets
from typehaus.emit.ifc.lowlevel_guids import (
    pin_header_timestamp,
    pin_project_guid,
    pin_relation_member_order,
    pin_relationship_guids,
    pin_spatial_guids,
    pin_unit_order,
)
from typehaus.emit.ifc.lowlevel_units import assign_structural_units
from typehaus.emit.ifc.mep import (
    _ACCESSORY_IFC_CLASS,
    _PIPE_SYSTEM_OBJECT_TYPES,
    _PIPE_SYSTEM_TYPES,
    STORMWATER_PIPE_SYSTEM,
    _emit_data_system,
    _emit_pipe_accessories,
    _emit_pipe_run,
    _emit_pipe_system,
    _emit_registers_equipment_devices,
    _emit_sleeve,
    _emit_stormwater_system,
    _emit_sump_pumps,
)
from typehaus.emit.ifc.mep_fittings import emit_fittings
from typehaus.emit.ifc.millwork import (
    emit_board_and_batten,
    emit_countertops,
    emit_interior_trim,
    emit_window_stools,
)
from typehaus.emit.ifc.profiles import ProfileCollector, attach_profiles
from typehaus.emit.ifc.reinforcement import emit_reinforcement
from typehaus.emit.ifc.roof import emit_roof
from typehaus.emit.ifc.site import (
    _emit_footing_bedding,
    _emit_site_representation,
    _emit_utilities,
    _georef,
)
from typehaus.emit.ifc.structural import (
    _emit_brace,
    _emit_construction_return,
    _emit_floor,
    _emit_framed_member,
    _emit_solid,
    _emit_stair,
)
from typehaus.model.enums import Service
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.model_wall_skin import skin_of
from typehaus.resolve.solid_categories import solid_category
from typehaus.vocabulary.trades import (
    DRAINAGE_CATEGORIES,
    PIPE_ACCESSORY_CATEGORIES,
    ROUTED_RUN_CATEGORIES,
)

#: ``emit_ifc`` is the whole public surface; the private names are re-exported because the
#: IFC tests read the system/accessory tables through this module's historical import path.
__all__ = ["emit_ifc", "_ACCESSORY_IFC_CLASS", "_PIPE_SYSTEM_OBJECT_TYPES",
           "_PIPE_SYSTEM_TYPES"]


def emit_ifc(model: ResolvedModel, out_path: Path, lod: str = "framed",
             sequence: bool = False, house_dir: Path | None = None,
             engineering: Any = None, register: Any = None,
             analytical: Any = None) -> Path:
    """Emit the resolved model to an IFC4 file at ``out_path``. Returns the path.

    ``engineering`` and ``register`` are the engineering results and the seal register.
    Passed, every element an ``EngineeringRecord`` names carries that record as a
    ``Pset_TH_Engineering_<kind>`` property set — item id, status, governing limit state,
    demand, capacity, ratio, citation, fingerprint and seal freshness. That is what makes
    the IFC something a reviewing engineer can check against rather than only look at, and
    it is why ``haus handoff`` ships one. Omitted (the ordinary ``haus build``), nothing
    changes: the permit IFC goes to a plan reviewer who wants geometry.

    ``analytical`` is an ``analytical.graph.AnalyticalModel``. Passed, the file additionally
    carries the IFC4 structural analysis view — the analysis model, its curve members and
    point connections, the boundary conditions and the load cases (``emit/ifc/analytical.py``
    and ``analytical_loads.py``) — so an engineer loads the frame into SAP2000/ETABS/Bonsai
    instead of re-modelling it from the drawings. Each curve member shares its physical
    element's ``IfcMaterialProfileSet``: two section definitions for one member is how the
    two views drift apart. Omitted, not one entity of it is written.

    ``sequence=True`` additionally writes the derived work packages as
    ``IfcWorkPlan``/``IfcWorkSchedule``/``IfcTask`` plus ``IfcCostSchedule``/``IfcCostItem``
    (``emit/ifc/sequence.py``). Off by default: the permit IFC goes to a plan reviewer who
    wants geometry, and a construction schedule in that file is noise they have to page
    past. ``house_dir`` supplies ``prices.toml`` so the cost items carry numbers; without
    it the tasks still emit, priceless.
    """
    f = ll.new_file(IFC_APP_NAME)
    project_uuid = model.plan.project.project_uuid
    ifc_project = ll.create_entity(f, "IfcProject", name=model.plan.project.name)
    # Length/area/volume/plane-angle units, explicit and metric (→ lowlevel.assign_project_units):
    # left unset, Revit/SketchUp import against the IFC4 Reference View MVD's assumed default
    # rather than this file's actual (metre) coordinates.
    ll.assign_project_units(f)
    if analytical is not None:
        # Force, pressure and the derived line-load units: an IfcLinearForceMeasure against
        # a project that declares no linear-force unit is a number the importer guesses.
        assign_structural_units(f)
    # IfcOpenShell attaches representation contexts to IfcProject; creating this first is
    # required by current 0.8.x APIs and keeps the output portable to Blender/Bonsai.
    body = ll.add_context(f, model.plan.project.site)
    _georef(f, ifc_project, model, body.ParentContext)
    site = ll.create_entity(f, "IfcSite", name="Site")
    building = ll.create_entity(f, "IfcBuilding", name=model.plan.project.building.name)
    ll.aggregate(f, ifc_project, [site])
    ll.aggregate(f, site, [building])
    _emit_site_representation(f, body, site, model)

    storeys: dict[str, Any] = {}
    for storey in sorted(model.plan.storeys, key=lambda s: s.elevation.meters):
        ifc_storey = ll.create_entity(f, "IfcBuildingStorey", name=storey.tag)
        ll.set_storey_elevation(f, ifc_storey, storey.elevation.meters)
        ll.ensure_pset(f, ifc_storey, PSET_SOURCE,
                       {"uid": storey.uid, "tag": storey.tag})
        storeys[storey.tag] = ifc_storey
    ll.aggregate(f, building, list(storeys.values()))

    wall_types = _emit_wall_types(f, model, project_uuid)
    # Grouped once. A banded layer's parts are cut around the openings in their own wall
    # (``_emit_banded_layer_parts``), and re-scanning model.openings per wall would make
    # that quadratic on a house with hundreds of each.
    openings_by_wall: dict[str, list[Any]] = {}
    for opening in model.openings:
        openings_by_wall.setdefault(opening.host_wall, []).append(opening)
    wall_entities: dict[str, Any] = {}
    for rw in sorted(model.walls, key=lambda w: w.uid):
        wall_entities[rw.tag] = _emit_wall(
            f, body, rw, storeys, project_uuid, lod, wall_types,
            openings_by_wall.get(rw.tag, ()), is_external=is_external_wall(model, rw),
            skins=skin_of(model, rw),
        )

    opening_types = _emit_opening_types(f, model, project_uuid)

    for opening in sorted(model.openings, key=lambda o: o.uid):
        _emit_opening(f, body, opening, model, wall_entities, storeys, project_uuid, opening_types)

    # tag -> emitted entity, for the schedule emitter at the bottom of this function: an
    # IfcTask is assigned to the products it covers, and it can only be assigned to entities
    # that already exist. Collected as they are emitted rather than looked up afterwards —
    # ifcopenshell has no tag index, and building one would re-walk the whole file.
    element_entities: dict[str, Any] = dict(wall_entities)
    element_entities.update(emit_window_stools(f, body, model, storeys, project_uuid))
    element_entities.update(emit_countertops(f, body, model, storeys, project_uuid))
    element_entities.update(emit_interior_trim(f, body, model, storeys, project_uuid))
    element_entities.update(emit_board_and_batten(f, body, model, storeys, project_uuid))

    drainage_elements = []
    cleanout_entities = []
    cleanouts_by_tag = {cleanout.tag: cleanout for cleanout in model.drain_cleanouts}
    for solid in sorted(model.solids, key=lambda item: item.uid):
        # Pipe accessories have a dedicated emitter (``_emit_pipe_accessories``) that knows
        # which IfcValve PredefinedType each kind is. Emitting the solid too would put a
        # second, untyped copy of every shutoff in the file — and, since none of these
        # categories has an IFC class in the registry, that copy would raise.
        if (solid.category or "").lower() in PIPE_ACCESSORY_CATEGORIES:
            continue
        # And a routed run's own tube, for the same reason: ``_emit_pipe_run`` and
        # ``emit_conduits`` already export it as the segments it is. The solid is how glTF
        # and the viewer draw a run; in IFC it would be a duplicate.
        if (solid.category or "").lower() in ROUTED_RUN_CATEGORIES:
            continue
        # A derived connector marker stands for a part billed by part number elsewhere. It
        # is deliberately NOT in the IFC: every sha256 in the `haus handoff` manifest is
        # taken over this file, and 500 markers would be 500 IfcBuildingElementProxies a
        # structural reviewer has to read past. Emitting them as IfcMechanicalFastener is a
        # real and useful deliverable: body_mesh parts have that dimensioned shape and
        # export as mechanical fasteners; generic marker envelopes still stay out.
        # A drawn sill exports as its construction return's IfcCovering, below.
        if solid.category in ("sill_plate", "sill_gasket"):
            continue
        enclosure_part = (solid.category == "tub_mortar_bed"
                          or solid_category(solid.category).layer_group == "insulation")
        if enclosure_part and lod != "framed":
            continue
        # A derived device box or plate is a dimensioned purchased part, not a marker: it exports.
        if (solid.derived and solid.body_mesh is None and not enclosure_part
                and solid.category not in ("electrical_box", "wall_plate")):
            continue
        element = _emit_solid(f, body, solid, storeys, project_uuid, model)
        element_entities.setdefault(solid.tag, element)
        if solid.category.startswith("cleanout_"):
            cleanout = next(c for tag, c in cleanouts_by_tag.items()
                            if solid.tag == tag or solid.tag.startswith(tag + "-"))
            (drainage_elements if cleanout.system == "storm" else cleanout_entities).append(element)
            ll.ensure_pset(f, element, "TypeHaus_DrainCleanout", {
                "pipe_ref": cleanout.pipe_ref, "direction": cleanout.direction,
                "access": cleanout.access, "component": solid.category,
                "wall_ref": cleanout.wall_ref or "",
                "accessible": cleanout.accessible,
            })
        if (solid.category or "").lower() in DRAINAGE_CATEGORIES:
            drainage_elements.append(element)
    drainage_elements.extend(_emit_sump_pumps(f, model, storeys, project_uuid))
    stormwater = _emit_stormwater_system(f, building, drainage_elements)

    for ret in sorted(model.construction_returns, key=lambda item: item.uid):
        _emit_construction_return(f, body, ret, storeys, project_uuid)

    if lod == "framed":
        for soffit in model.soffits:
            for member in soffit.members:
                child = _emit_framed_member(f, body, soffit.tag, soffit.uid,
                                             member, project_uuid)
                ll.assign_container(f, child, storeys[soffit.storey])

    for roof in sorted(model.roofs, key=lambda item: item.uid):
        emit_roof(f, body, roof, storeys, project_uuid, lod, model)

    for floor in sorted(model.floors, key=lambda item: item.uid):
        _emit_floor(f, body, floor, storeys, project_uuid, model)

    for stair in sorted(model.stairs, key=lambda item: item.uid):
        _emit_stair(f, body, stair, storeys, project_uuid, lod)

    for brace in sorted(model.braces, key=lambda item: item.uid):
        _emit_brace(f, body, brace, storeys, project_uuid)

    for room in sorted(model.rooms, key=lambda r: r.uid):
        _emit_space(f, body, room, storeys, project_uuid, model)

    _emit_furniture(f, body, model, storeys, project_uuid)
    _emit_resolved_placeables(f, body, model, storeys, project_uuid)

    # The piped distribution systems, built the way the stormwater one above is: the
    # segments and the devices on them are collected as they are emitted, then grouped, one
    # ``IfcDistributionSystem`` per authored ``PipeSystem``. Separate systems on purpose —
    # hot and cold are two systems in every tool that reads this (a recirculation loop, an
    # insulation requirement and a mixing valve belong to one and not the other), and the
    # waste side splits the same way (a cleanout schedule is sanitary; an air-admittance
    # question is vent). Every authored run lands in a system: ``system_elements`` covers
    # the whole ``PipeSystem`` enum via ``_PIPE_SYSTEM_TYPES``, so a ``.get(run.system, [])``
    # lookup cannot silently discard a system the dict lacks and leave a run unsystemed.
    # An accessory without a host
    # system (``accessory.system`` empty) stays ungrouped deliberately: inventing a system
    # for it would file a device under plumbing that nobody authored onto a run.
    system_elements: dict[str, list] = {key: [] for key in _PIPE_SYSTEM_TYPES}
    # A pumped sump's discharge is stormwater: it joins that system, never a second one.
    system_elements[STORMWATER_PIPE_SYSTEM] = []
    for run in sorted(model.pipe_runs, key=lambda item: item.uid):
        segments = _emit_pipe_run(f, body, run, storeys, project_uuid)
        system_elements[run.system].extend(segments)
    system_elements["drain"].extend(cleanout_entities)
    # The parts at the corners, filed into the same systems as the segments they sit
    # between. Ducts come back in the same call and are grouped by their own emitter below.
    fittings_by_system = emit_fittings(f, body, model, storeys, project_uuid)
    for system_key, entities in fittings_by_system.items():
        if system_key in system_elements:
            system_elements[system_key].extend(entities)
    for accessory, entity in _emit_pipe_accessories(f, body, model, storeys, project_uuid):
        if (accessory.system or "") in system_elements:
            system_elements[accessory.system].append(entity)
    for system_key in _PIPE_SYSTEM_TYPES:
        _emit_pipe_system(f, building, system_key, system_elements[system_key])
    pumped = system_elements[STORMWATER_PIPE_SYSTEM]
    if pumped and stormwater is not None:
        ll.assign_to_group(f, stormwater, pumped)
    elif pumped:
        _emit_stormwater_system(f, building, pumped)

    for sleeve in sorted(model.sleeves, key=lambda item: item.uid):
        _emit_sleeve(f, body, sleeve, storeys, project_uuid)

    emit_duct_runs(f, body, model, storeys, project_uuid)

    raceways_by_service = emit_conduits(f, body, model, storeys, project_uuid,
                                        ll.assign_representation)
    emit_light_runs(f, body, model, storeys, project_uuid, ll.assign_representation)
    emit_solar_panels(f, body, model, storeys, project_uuid, ll.assign_representation)

    data_devices = _emit_registers_equipment_devices(f, body, model, storeys, project_uuid)
    from typehaus.emit.ifc.alarms import emit_alarms

    emit_alarms(f, body, model, storeys, project_uuid)
    # Structured cabling as one ``IfcDistributionSystem``, for the same reason the piped
    # systems above are: without it the raceway, the patch enclosure and the access point on
    # the end of it are unrelated elements that happen to be near each other, and a BIM
    # tool's system browser shows nothing under communications. Power raceways stay
    # ungrouped — a branch-circuit topology is the panel schedule's job, not the raceway's,
    # and inventing a system per circuit would claim a routing nobody authored.
    _emit_data_system(f, building, raceways_by_service.get(Service.DATA.value, []),
                      data_devices)
    _emit_utilities(f, body, model, project_uuid)

    for bedding in sorted(model.footing_beddings, key=lambda item: item.uid):
        _emit_footing_bedding(f, body, bedding, storeys, project_uuid)

    # Last, and that ordering is the contract stated in this module's docstring: cost and
    # task entities *reference* elements, so every product they assign has to exist first.
    if sequence:
        _emit_work_schedule(f, ifc_project, model, house_dir, element_entities)

    # Containment was collected rather than written as it went (→ ll.assign_container);
    # this is where it becomes entities, and it must happen before the file is serialized.
    # The reinforcing steel, as a bar schedule under each pour. Before the profile pass:
    # a bar is an IfcReinforcingBar and takes no section profile of its own.
    if engineering is not None:
        emit_reinforcement(f, model, element_entities)

    # The analytical view, BEFORE the profile pass: each curve member registers as a
    # companion of its physical element on the collector below, so the two share one
    # IfcMaterialProfileSet rather than defining the same section twice.
    collector = ProfileCollector() if analytical is not None else None
    analytical_entities = None
    if analytical is not None:
        analytical_entities = emit_analytical(f, ifc_project, building, analytical,
                                              project_uuid, element_entities,
                                              profiles=collector, body_context=body)

    # Section profiles and material grades on every structural member — the thing that
    # makes this file checkable against the calculation package rather than only viewable.
    attach_profiles(f, model, engineering, collector=collector)
    if analytical_entities is not None:
        # Whatever the shared pass could not reach — a physical element carrying a layer
        # set, or none at all — falls back to the graph's own section.
        attach_orphan_sections(f, analytical, analytical_entities)

    if engineering is not None:
        # After every element exists and before the GUIDs are pinned: the property sets
        # this writes are themselves machine-minted and must be pinned with the rest.
        attach_engineering_psets(f, model, element_entities, engineering, register)

    if analytical_entities is not None:
        # After the members exist: every action reaches its member or node through an
        # IfcRelConnectsStructuralActivity, which is the only way SAP2000 imports a load.
        emit_analytical_loads(f, analytical, analytical_entities, project_uuid)

    ll.flush_containers(f)

    # Everything ifcopenshell minted for us on the way past — relationships, property sets,
    # the header timestamp — is a fresh uuid4 or a wall-clock reading, which made two
    # identical builds differ by a few thousand bytes. `haus handoff` ships a manifest of
    # sha256s to a PE, and a manifest over a file that changes on every run proves nothing.
    # This must be the LAST thing before the write: it rewrites GUIDs on entities the
    # emitters above are still creating.
    pin_project_guid(ifc_project, project_uuid)
    pin_spatial_guids(f, project_uuid)
    pin_relation_member_order(f)
    pin_relationship_guids(f, project_uuid)
    pin_unit_order(f)
    pin_header_timestamp(f)

    f.write(str(out_path))
    return out_path


def _emit_work_schedule(f: Any, ifc_project: Any, model: ResolvedModel,
                        house_dir: Any, element_entities: dict[str, Any]) -> None:
    """Derive the work packages and hand them to the sequence emitter.

    ``house_dir`` supplies the settings and ``prices.toml``: without it the packages still
    emit, carrying their elements and their order but no cost — which is the correct behaviour under
    decision #28, where dollars are opt-in and user-supplied.
    """
    from typehaus.emit.ifc.sequence import emit_sequence
    from typehaus.takeoff.bom import bill_of_materials, house_bill
    from typehaus.takeoff.tasks import build_work_items

    estimate = None
    bom = bill_of_materials(model) if house_dir is None else house_bill(model, Path(house_dir))
    if house_dir is not None:
        from typehaus.pricing.prices import estimate_costs, load_prices

        try:
            prices = load_prices(Path(house_dir))
        except ValueError:
            prices = None  # a malformed prices.toml must not stop the IFC export
        if prices is not None:
            from typehaus.takeoff.space_summary import estimate_areas

            estimate = estimate_costs(bom, prices, estimate_areas(model))
    emit_sequence(f, ifc_project, model, build_work_items(model, bom, estimate),
                  element_entities)
