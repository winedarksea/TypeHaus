"""Resolve pipeline: PlanModel -> ResolvedModel.

Whole-building: each storey resolves in the shared project-north frame, then storeys are
placed at derived elevations. Order: per-storey junction solve → openings → framing →
rooms → vertical stacking → derived boundary conditions.
"""

from __future__ import annotations

import math
import time
from contextlib import contextmanager
from functools import partial

from typehaus.findings import Finding, Result, Severity
from typehaus.model.enums import ConditionKind
from typehaus.model.plan import PlanModel
from typehaus.quantities import M_PER_IN
from typehaus.resolve.accessories import resolve_accessories
from typehaus.resolve.assembly_equivalence import drawn_assembly
from typehaus.resolve.ceilings import resolve_ceilings
from typehaus.resolve.clear_zones import resolve_clear_zones
from typehaus.resolve.compass import wall_outward_normal
from typehaus.resolve.construction import apply_construction_rules
from typehaus.resolve.drainage import resolve_drainage
from typehaus.resolve.envelope import resolve_columns_and_beams, resolve_envelope_geometry
from typehaus.resolve.floor_blocking import resolve_bearing_blocking
from typehaus.resolve.floor_heat import resolve_floor_heat
from typehaus.resolve.floor_opening_pockets import (
    drop_occupied_guard_pockets,
    resolve_floor_opening_pockets,
)
from typehaus.resolve.floors import resolve_floors
from typehaus.resolve.framing.furring import frame_furring
from typehaus.resolve.framing.roof import frame_roofs
from typehaus.resolve.framing.soffit import frame_soffits
from typehaus.resolve.framing.solver import frame_model
from typehaus.resolve.framing.truss_wall import frame_truss_walls
from typehaus.resolve.gable_walls import ridge_crossing_findings
from typehaus.resolve.geometry import length, pocket_centerline_offset, sub
from typehaus.resolve.layout_lines import lines_by_wall, resolve_layout_lines
from typehaus.resolve.mep import resolve_mep
from typehaus.resolve.millwork import resolve_millwork
from typehaus.resolve.model import BoundaryCondition, ResolvedModel, ResolvedOpening
from typehaus.resolve.named_refs import named_ref_findings
from typehaus.resolve.opening_fireblock import resolve_fireblocks
from typehaus.resolve.opening_hand import opening_hand, opening_operation
from typehaus.resolve.opening_refs import opening_reference_findings
from typehaus.resolve.paneling import resolve_paneling
from typehaus.resolve.partition_top import apply_partition_tops
from typehaus.resolve.placeables import resolve_placeables
from typehaus.resolve.plate_seat import apply_plate_seats, door_sill_m, door_skin_sill_m
from typehaus.resolve.platform import (
    extend_walls_to_foundation,
    extend_walls_to_platform,
)
from typehaus.resolve.roof_edge import resolve_roof_edges
from typehaus.resolve.roof_geometry import apply_to_roof_wall_tops, apply_truss_heel_lift
from typehaus.resolve.roof_intersection import apply_roof_planes
from typehaus.resolve.room_paint import RoomPaint
from typehaus.resolve.rooms import resolve_rooms
from typehaus.resolve.soffits import resolve_soffit_contacts, resolve_soffit_finishes
from typehaus.resolve.solar import resolve_solar
from typehaus.resolve.stacking import resolve_stacking
from typehaus.resolve.standards import duplicate_standard_findings
from typehaus.resolve.suspension import resolve_suspensions
from typehaus.resolve.topology import detect_gaps, resolve_storey_walls


def resolve(plan: PlanModel) -> tuple[ResolvedModel, list[Finding]]:
    """Resolve a validated plan into the IR. Returns (model, resolve-time findings)."""
    model = ResolvedModel(plan=plan)
    findings: list[Finding] = [*duplicate_standard_findings(plan), *named_ref_findings(plan)]

    @contextmanager
    def _stage(name: str):
        t0 = time.perf_counter()
        try:
            yield
        finally:
            model.timings[name] = (time.perf_counter() - t0) * 1000.0

    with _stage("layout_lines"):
        # Before anything is resolved, and derived from the authored plan alone: a wall's
        # line is what resolves its LINE_BASE/LINE_TOP bands and phases its stud module, so
        # it has to exist before ``resolve_storey_walls`` runs rather than twelve stages
        # later beside ``stack_edges`` (→ resolve/layout_lines.py).
        model.layout_lines = resolve_layout_lines(plan)
        lines_for_wall = lines_by_wall(model.layout_lines)

    with _stage("junctions"):
        room_paint = RoomPaint.of(plan)
        ordered = sorted(plan.storeys, key=lambda s: s.elevation.meters)
        for storey in ordered:
            z0 = storey.elevation.meters
            z1 = z0 + storey.default_ceiling_height.meters
            findings.extend(detect_gaps(plan, storey.tag))
            walls, junctions, junction_findings = resolve_storey_walls(
                plan, storey.tag, z0, z1, layout_lines=lines_for_wall, room_paint=room_paint
            )
            model.walls.extend(walls)
            model.junctions.extend(junctions)
            findings.extend(junction_findings)
        extend_walls_to_platform(model)
        # Walls stand on the subfloor (#110). Before openings: a floor-level door's RO
        # starts at the seat.
        apply_plate_seats(model)

    with _stage("openings"):
        _resolve_openings(plan, model, findings)
        # ...and the same band at the bottom of the lowest framed storey, where the pour
        # stops a mudsill + rim below the storey datum. Strictly after the lift: both
        # replace entries in ``model.walls``, and the down pass must read walls the up pass
        # has already finished with. And strictly after the openings, which it reads to tell
        # a rim band from a doorway — a stem is *gapped* under a door, to a grade beam, so
        # the pour's step down there is not a band the cladding chases (see
        # ``_foundation_below``). Safe in that order because ``_resolve_openings`` takes
        # nothing from a wall but its axis: no sill is measured off the ``z0_m`` this moves.
        extend_walls_to_foundation(model)
    with _stage("envelope"):
        findings.extend(resolve_envelope_geometry(model))
        # A truss roof's deck rises by its raised heel; establish that *before* anything
        # reads the plane, or every ToRoof wall rakes to a stale roof and stops a
        # heel-plus-chord short of it (a band of daylight at the gable).
        apply_truss_heel_lift(model)
        findings.extend(apply_roof_planes(model))  # planes + dormer junctions, off final z
        apply_to_roof_wall_tops(model)
        findings.extend(ridge_crossing_findings(model))
        from typehaus.resolve.wall_abutment import apply_abutment_junctions

        apply_abutment_junctions(model)  # a lower roof dying into a taller wall (#174)
        # An interior partition's framing stops 3/4" under whatever is over it — the
        # rafter soffit in the attic, the joist or SIP soffit everywhere else. Strictly
        # after the rake, which hands its partitions over rather than raking them, and
        # strictly before framing, which reads the plate elevation this writes.
        apply_partition_tops(model)
    with _stage("construction"):
        # Pre-framing (#45): apply authored ConstructionRule returns (sill/foam/liner/masonry
        # laps) as construction geometry + take-off + overlay data, before members are framed.
        findings.extend(apply_construction_rules(model))
    with _stage("framing"):
        from typehaus.resolve.rainscreen_closures import apply_girt_starter_rise

        apply_girt_starter_rise(model)
        findings.extend(frame_model(plan, model))
        from typehaus.resolve.framing.sill_plate import treat_pour_sole_plates

        treat_pour_sole_plates(model)  # a wall on a pour frames its treated sill
        from typehaus.resolve.jamb_fill import resolve_jamb_fills

        resolve_jamb_fills(model)
        # Strapping over whatever the wall turned out to be: a separate pass because a
        # FURRING layer frames its own grid in its own band even when the wall behind it
        # is a pour, and `frame_wall` returns early for those (→ framing/furring.py).
        findings.extend(frame_furring(plan, model))
        # The intermittent truss that carries an on-edge outrigger band: blocks, tabs, the
        # opening ladder and the outie-window buck. Strictly after `frame_furring`, which is
        # what frames the outriggers this pass hangs everything off (→ framing/truss_wall.py).
        findings.extend(frame_truss_walls(plan, model))
        # Soffit ladders hang off records the envelope stage already created.
        resolve_soffit_contacts(model)
        findings.extend(frame_soffits(model))
        findings.extend(frame_roofs(model))
        # After roof framing: the wall→roof closure and the eave/rake trim attach to the
        # roof's member list, which frame_roofs rebuilds.
        resolve_roof_edges(model)
        # After roof framing so authored ridge Beams are already emitted as roof members.
        findings.extend(resolve_columns_and_beams(model))
        from typehaus.resolve.framing.roof_diaphragm import frame_diaphragm_attachments

        findings.extend(frame_diaphragm_attachments(model))
    with _stage("floors"):
        findings.extend(resolve_floors(model))
    with _stage("mep"):
        findings.extend(resolve_mep(model))
        fireblock_solid_index = len(model.solids)
    with _stage("solar"):
        # After framing: panels ride the resolved roof planes.
        findings.extend(resolve_solar(model))
    with _stage("accessories"):
        # Dowels/connectors/railings/sumps/vents/edge-trim → solids. After floors+mep so
        # slabs a sump hosts into already exist in model.solids.
        findings.extend(resolve_accessories(model))
        # Authored site drainage, beside the accessories for the same reason: it reads the
        # slabs and footings the earlier stages produced and adds only solids.
        findings.extend(resolve_drainage(model))
        # Each slab's base course and under-slab board, drawn (derived: never billed).
        from typehaus.resolve.slab_layers import resolve_slab_layers

        resolve_slab_layers(model)
    with _stage("rooms"):
        findings.extend(resolve_rooms(plan, model))
        # Plants read the walk slabs their pockets are cut in, and stand on the finished-grade
        # surface, whose buildings are told from open courts by their rooms.
        from typehaus.resolve.landscape import resolve_landscape

        findings.extend(resolve_landscape(model))
        # After resolve_rooms: needs each room's clear face to hang a ceiling under.
        resolve_ceilings(plan, model)
        from typehaus.resolve.attic_accesses import resolve_attic_accesses

        resolve_attic_accesses(model)  # a hatch cuts the ceiling just hung (#173)
        from typehaus.resolve.passage_seat import mark_seated_passages

        mark_seated_passages(model)
    with _stage("stair_undersides"):
        # After ceilings (a board above one is concealed; the coat is the room's), before
        # placeables (a pendant under a flight hangs from its board).
        from typehaus.resolve.stair_undersides import resolve_stair_undersides

        resolve_stair_undersides(plan, model)
    with _stage("window_wells"):
        # After openings, walls and beds, before the dig whose fill a well displaces (#172).
        from typehaus.resolve.window_wells import resolve_window_wells

        findings.extend(resolve_window_wells(model))
    with _stage("earthwork"):
        # After every slab, base course and bed, and after rooms (a heated floor is
        # told from an open one by them): the dig is derived from all of them.
        from typehaus.resolve.excavation import resolve_excavations
        from typehaus.resolve.wall_column import resolve_wall_columns

        findings.extend(resolve_wall_columns(model))
        findings.extend(resolve_excavations(model))
    with _stage("doorways"):
        from typehaus.resolve.door_product_spec import resolve_door_products
        from typehaus.resolve.doorway import resolve_doorways

        resolve_door_products(model)
        resolve_doorways(model)
        from typehaus.resolve.exterior_door_approach import clear_exterior_door_approaches

        clear_exterior_door_approaches(model)
        from typehaus.resolve.doorway_floors import extend_doorway_finishes

        extend_doorway_finishes(model)
        from typehaus.resolve.doorway_fit import coordinate_doorway_pans
        from typehaus.resolve.doorway_framing import clear_doorway_sole_plates

        coordinate_doorway_pans(model)
        clear_doorway_sole_plates(model)
    with _stage("window_seats"):
        # Before clear zones, the stool and the returns: each reads the seated frame.
        from typehaus.resolve.opening_flashing import resolve_window_seats

        resolve_window_seats(model)
    with _stage("clear_zones"):
        findings.extend(resolve_clear_zones(model))
    with _stage("floor_opening_pockets"):
        # After floors, walls and rooms: a pocket must be physically bounded on the
        # adjacent deck and may not silently consume a room seed or stair arrival.
        findings.extend(resolve_floor_opening_pockets(plan, model))
    with _stage("placeables"):
        findings.extend(resolve_placeables(plan, model))
        from typehaus.resolve.fixture_accessories import resolve_fixture_accessories

        findings.extend(resolve_fixture_accessories(model))
        findings.extend(drop_occupied_guard_pockets(model))
        # After floors, roofs, soffits and ceilings: a hung fixture's cable runs to them.
        resolve_suspensions(model)
        from typehaus.resolve.terminal_necks import emit_terminal_necks

        emit_terminal_necks(model)  # a register's boot or spigot, behind its placed face
        from typehaus.resolve.terminal_geometry import resolve_terminal_faces

        resolve_terminal_faces(model)
        from typehaus.resolve.alarm_heads import resolve_alarm_heads

        findings.extend(resolve_alarm_heads(model))  # after ceilings and roofs
        from typehaus.resolve.ceiling_boxes import resolve_ceiling_boxes

        findings.extend(resolve_ceiling_boxes(model))  # after placeables and alarm heads (#140)
    with _stage("terminal_ducts"):
        # These endpoints depend on the resolved ceiling-mounted terminal, not a copied Z.
        from typehaus.model.mep import DuctRun
        from typehaus.resolve.mep import _resolve_duct_run
        from typehaus.resolve.terminal_drops import collar_fed_runs

        late = collar_fed_runs(plan)  # a ceiling valve's collar height is placed, too
        for storey in plan.storeys:
            for element in plan.storey_elements(storey.tag):
                if isinstance(element, DuctRun) and (element.end_terminal_ref is not None
                                                     or element.tag in late):
                    findings.extend(_resolve_duct_run(model, element, storey,
                                                      collar_fed=element.tag in late))
        # Both blocking passes must see ALL runs, including the terminal-anchored tails.
        resolve_bearing_blocking(model)
    with _stage("fireblocks"):
        first_new_solid = len(model.solids)
        resolve_fireblocks(model)
        # Keep section/export node order stable while resolving the holes after ALL ducts.
        sheets = model.solids[first_new_solid:]
        del model.solids[first_new_solid:]
        model.solids[fireblock_solid_index:fireblock_solid_index] = sheets
    with _stage("duct_parts"):
        # After every run's final z (terminal_ducts): parts and hangers off the house's
        # DuctStandard (decision #114); geometry draws them.
        from typehaus.resolve.duct_parts import resolve_duct_parts

        findings.extend(resolve_duct_parts(plan, model))
    with _stage("duct_fabrication"):
        # After the parts it trims at: each run split into stretches and elbows.
        from typehaus.resolve.duct_fabrication import fabricate_runs

        fabricate_runs(model)
    with _stage("equipment_hangers"):
        # A hung machine's trapeze off the framing above (resolve/equipment_hangers.py).
        from typehaus.resolve.equipment_hangers import resolve_equipment_hangers

        resolve_equipment_hangers(plan, model)
    # Apron cutouts use the resolved service leaves, including their final elevations.
    with _stage("paneling"):
        findings.extend(resolve_paneling(plan, model))
        from typehaus.resolve.shower_pockets import resolve_shower_pockets

        findings.extend(resolve_shower_pockets(plan, model))
    with _stage("tee_interruptions"):
        # Late, so earlier stages never meet the split pieces (resolve/tee_interrupt.py).
        from typehaus.resolve.tee_interrupt import resolve_tee_interruptions

        resolve_tee_interruptions(plan, model)
        from typehaus.resolve.lining_openings import lining_line_findings, resolve_lining_openings

        findings.extend(lining_line_findings(plan, model))
        resolve_lining_openings(plan, model)  # a garage's board, holed at the house door
    with _stage("tub_enclosures"):
        from typehaus.resolve.tub_enclosures import resolve_tub_enclosures

        findings.extend(resolve_tub_enclosures(model))
    with _stage("fixture_floor_finishes"):
        from typehaus.resolve.fixture_floor_finish import resolve_fixture_floor_finishes

        findings.extend(resolve_fixture_floor_finishes(model))
    with _stage("backing_datums"):
        # After every finished floor is known: a finished-floor band frames on the sill
        # datum and is lifted here (→ resolve/backing_datum.py).
        from typehaus.resolve.backing_datum import apply_backing_datums

        apply_backing_datums(plan, model)
    with _stage("box_cuts"):
        # After every box and band is final: bands and strapping stop at a box.
        from typehaus.resolve.box_cuts import resolve_box_cuts

        resolve_box_cuts(model)
    with _stage("millwork"):
        # After placeables and rooms: a shelf bank hosted on a carcass reads that
        # placeable's resolved type, and a stool's room scope reads the resolved rooms.
        findings.extend(resolve_millwork(plan, model))
    with _stage("window_returns"):
        from typehaus.resolve.window_returns import resolve_window_returns

        findings.extend(resolve_window_returns(model))
    with _stage("interior_trim"):
        # After millwork, placeables, paneling and rooms: base stops at casework and wood
        # bands, sits on the finished floor, and a casing leg scribes to a cabinet.
        from typehaus.resolve.interior_trim import resolve_interior_trim

        findings.extend(resolve_interior_trim(plan, model))
    with _stage("drywall_trims"):
        # After rooms, ceilings, paneling, window returns and trim scope; before geometry,
        # whose soffit boards take a shadow-gap run's reveal (decision #103).
        from typehaus.resolve.drywall_trims import resolve_drywall_trims

        findings.extend(resolve_drywall_trims(plan, model))
    with _stage("sheet_layout"):
        # After framing and openings are final; before geometry (decision #146).
        from typehaus.resolve.sheet_layout import resolve_sheet_layouts

        resolve_sheet_layouts(plan, model)
    with _stage("floor_heat"):
        findings.extend(resolve_floor_heat(model))
    with _stage("device_raceways"):
        # After placeables (the boxes) and the floors/ceilings overhead: the derived NM
        # sleeves and floor-heat leads (→ resolve/device_drops.py, floor_heat_leads.py).
        from typehaus.resolve.device_boxes import standard_findings
        from typehaus.resolve.device_drops import derive_sleeve_drops
        from typehaus.resolve.floor_heat_leads import derive_floor_heat_leads

        findings.extend(standard_findings(plan))
        derive_sleeve_drops(model)
        derive_floor_heat_leads(model)
        from typehaus.resolve.led_leads import derive_led_leads

        derive_led_leads(model)
    with _stage("stacking"):
        findings.extend(resolve_stacking(model))
    with _stage("connector_markers"):
        # After stacking (the tie-plate rule reads the stack edges) and before geometry
        # (which consumes the solids). Function-local import, as ``geometry_build`` below
        # is, because ``typehaus.joints`` reads ``resolve.model``.
        #
        # Its own stage rather than a few lines inside another, so its cost is visible in
        # `haus build --timing` instead of hiding inside resolve's total — see PERF.md.
        from typehaus.resolve.connector_markers import resolve_connector_markers

        findings.extend(resolve_connector_markers(model))
    with _stage("flashing"):
        from typehaus.resolve.opening_flashing import resolve_opening_flashing

        resolve_opening_flashing(model)
    with _stage("conditions"):
        _assembly_change_conditions(model)
    with _stage("rebar"):
        # After every host (walls, openings, solids) and before geometry, which ignores it.
        from typehaus.resolve.rebar.build import resolve_rebar

        model.rebar = resolve_rebar(model)
    with _stage("grounding"):
        # After rebar: a concrete-encased electrode's length is its footing's bars (#123).
        from typehaus.resolve.grounding import resolve_grounding

        findings.extend(resolve_grounding(model))
    with _stage("linesets"):
        # After placeables (ports) and every pipe run: records only (#139).
        from typehaus.resolve.linesets import derive_linesets

        derive_linesets(model)
    with _stage("appliance_vents"):
        # Beside linesets: a burner's flue and intake, port to terminal (#179).
        from typehaus.resolve.appliance_vents import derive_appliance_vents

        derive_appliance_vents(model)
    with _stage("wall_penetrations"):
        # After placeables, grounding and every run: metal-wall crossings and mounts (#142).
        from typehaus.resolve.wall_penetrations import derive_wall_penetrations

        derive_wall_penetrations(model)
    with _stage("electrical_labels"):
        # After conduits, solar and the service root: records only, no solids.
        from typehaus.resolve.electrical_labels import resolve_electrical_labels

        resolve_electrical_labels(model)
    with _stage("geometry"):
        # Last: every earlier stage's records are inputs to it. The emitters read this
        # instead of re-deriving solids from the records themselves.
        from typehaus.resolve.geometry_build import build_geometry

        findings.extend(resolve_soffit_finishes(model))
        from typehaus.resolve.board_batten import resolve_profiled_metal_surfaces
        from typehaus.resolve.roof_image_ii_eave import assign_wall_head_caps

        assign_wall_head_caps(model)
        from typehaus.resolve.layer_seat import (
            seat_layers_on_falling_pours,
            seat_layers_on_roof_planes,
        )

        seat_layers_on_falling_pours(model)
        seat_layers_on_roof_planes(model)
        from typehaus.resolve.wall_abutment import cut_abutted_cladding

        cut_abutted_cladding(model)  # before the siding's trim, which reads the cut face
        resolve_profiled_metal_surfaces(model)
        from typehaus.resolve.cladding_trim.edges import resolve_corrugated_corners
        from typehaus.resolve.cladding_trim.mixed_corners import resolve_mixed_corners

        resolve_corrugated_corners(model)
        resolve_mixed_corners(model)
        from typehaus.resolve.cladding_trim.bands import resolve_band_trim

        resolve_band_trim(model)
        from typehaus.resolve.cladding_trim.base import resolve_base_trim
        from typehaus.resolve.cladding_trim.ends import resolve_screen_ends

        resolve_base_trim(model)
        from typehaus.resolve.cladding_trim.wall_tops import resolve_wall_top_closures

        resolve_wall_top_closures(model)
        from typehaus.resolve.cladding_trim.opening_kit import resolve_kit_opening_trim
        from typehaus.resolve.cladding_trim.roof_line import resolve_roof_line_trim

        resolve_kit_opening_trim(model)
        resolve_roof_line_trim(model)
        from typehaus.resolve.roof_flashing_solids import resolve_wall_roof_flashings

        resolve_wall_roof_flashings(model)  # under the siding's hem, over the roofing
        from typehaus.resolve.cladding_trim.openings import resolve_small_opening_trim

        resolve_small_opening_trim(model)
        resolve_screen_ends(model)
        from typehaus.resolve.cladding_trim.joints import resolve_joint_battens

        # After the opening trims a batten stops at (decision #146's cladding layout).
        resolve_joint_battens(model)
        from typehaus.resolve.rainscreen_strips import resolve_panel_end_strips

        # After every trim a panel end lands on: the base, the window heads, the band.
        resolve_panel_end_strips(model)
        from typehaus.resolve.roof_panel_skin import resolve_profiled_roof_surfaces

        resolve_profiled_roof_surfaces(model)
        from typehaus.resolve.roof_eave_rib_ends import resolve_eave_rib_ends

        resolve_eave_rib_ends(model)
        # Last of all: a rafter roof's bay fill and sloped ceilings are display-only, and a
        # stage that reads solids as plan prisms (wall_ends) would take their bounding box.
        from typehaus.resolve.roof_linings import resolve_roof_linings

        resolve_roof_linings(model)
        model.geometry = build_geometry(model)

    model.index_by_tag()
    findings.extend(room_paint.findings)
    findings.extend(room_paint.envelope_findings(model))
    return model, findings


def resolve_preview(plan: PlanModel) -> ResolvedModel:
    """A reduced resolve for a live drag preview (→ responsiveness plan, Phase 4): junctions,
    openings, envelope, rooms and placeables — skips framing/floors/floor_heat/stacking/conditions,
    which a ghost preview during a drag doesn't render and which are the pipeline's costlier
    stages. Runs no checks and produces no findings; callers must not treat this as the
    authoritative resolved model, only as fast-turnaround geometry for the overlay."""
    model = ResolvedModel(plan=plan)
    findings: list[Finding] = []

    model.layout_lines = resolve_layout_lines(plan)
    lines_for_wall = lines_by_wall(model.layout_lines)
    room_paint = RoomPaint.of(plan)
    ordered = sorted(plan.storeys, key=lambda s: s.elevation.meters)
    for storey in ordered:
        z0 = storey.elevation.meters
        z1 = z0 + storey.default_ceiling_height.meters
        walls, junctions, _junction_findings = resolve_storey_walls(
            plan, storey.tag, z0, z1, layout_lines=lines_for_wall,
            room_paint=room_paint,
        )
        model.walls.extend(walls)
        model.junctions.extend(junctions)
    extend_walls_to_platform(model)
    apply_plate_seats(model)
    _resolve_openings(plan, model, findings)
    extend_walls_to_foundation(model)  # reads the openings — see the full pipeline above
    resolve_envelope_geometry(model)
    apply_truss_heel_lift(model)
    apply_roof_planes(model)
    apply_to_roof_wall_tops(model)
    # Both call sites, always: a preview that skipped this would draw a different building
    # from the one the build produces, which is the drag preview's whole contract.
    apply_partition_tops(model)
    resolve_rooms(plan, model)
    from typehaus.resolve.opening_flashing import resolve_window_seats

    resolve_window_seats(model)
    resolve_placeables(plan, model)
    return model


def _resolve_openings(plan: PlanModel, model: ResolvedModel, findings: list[Finding]) -> None:
    from typehaus.resolve.door_floor_finish import DoorFloorFinish, size_door
    from typehaus.resolve.door_product_spec import house_trim_standard

    standard = house_trim_standard(plan)
    finishes = DoorFloorFinish(plan)
    for storey in plan.storeys:
        for el in plan.storey_elements(storey.tag):
            if el.element_kind not in ("Door", "Window", "RoughOpening"):
                continue
            rw = model.wall(el.host)
            if rw is None:
                findings.append(
                    Finding(
                        severity=Severity.ERROR, check_id="integrity.orphan_opening",
                        message=f"opening {el.tag} hosts on missing wall {el.host}",
                        element_tags=(el.tag,), result=Result.FAIL,
                    )
                )
                continue
            findings.extend(opening_reference_findings(plan, el, storey.tag))
            width, height, is_door, type_ref = _opening_size(plan, el)
            kind = {"Door": "door", "Window": "window",
                    "RoughOpening": "rough_opening"}[el.element_kind]
            axis_len = length(sub(rw.axis[1], rw.axis[0]))
            datum_sill = _opening_sill(el)
            sill = door_sill_m(el, rw, datum_sill)
            sizing = size_door(plan, el, rw, standard, finishes, sill,
                               partial(_opening_center, plan, el, rw, axis_len))
            if sizing is not None:
                width, height = sizing.passage_w_m, sizing.rough_h_m
            center = _opening_center(plan, el, rw, axis_len, width)
            operation = opening_operation(plan, el)
            handed = opening_hand(el, operation, rw.axis, wall_outward_normal(rw))
            findings.extend(_unusable_hand_finding(el, rw, *bad) for bad in handed.unusable)
            swing_clearance = (_door_swing_clearance(rw, center, width, el, operation, sizing,
                                                     handed)
                               if is_door else ())
            pocket_run, pocket_sign = _door_pocket(el, operation, sizing, handed.flip_hinge)
            framing_bumper = _opening_framing_bumper(
                rw, center, width, normal_offset_m=(pocket_centerline_offset(rw)
                                                    if pocket_run else 0.0))
            arch = getattr(el, "arch", None)
            arch_rise = arch.rise.meters if arch is not None else 0.0
            model.openings.append(
                ResolvedOpening(
                    uid=el.uid, tag=el.tag, host_wall=el.host, type_ref=type_ref,
                    width_m=width, height_m=height, sill_m=sill,
                    skin_sill_m=door_skin_sill_m(plan, el, datum_sill, sill),
                    center_along_m=center, kind=kind, is_door=is_door,
                    framing_required=getattr(el, "framing_required", True),
                    swing_clearance=swing_clearance, framing_bumper=framing_bumper,
                    arch_rise_m=arch_rise,
                    penetration_for=tuple(getattr(el, "penetration_for", ()) or ()),
                    pocket_run_m=pocket_run, pocket_sign=pocket_sign,
                    depth_m=_blind_depth(el, rw, findings),
                    depth_from=str(getattr(el, "depth_from", "interior") or "interior"),
                    flip_hinge=handed.flip_hinge, flip_swing=handed.flip_swing,
                    hand=handed.hand,
                    sizing=sizing,
                    **_window_face_widths(plan, kind, type_ref),
                )
            )
            model.conditions.append(
                BoundaryCondition(
                    kind=ConditionKind.OPENING_PERIMETER, assemblies=(rw.assembly,),
                    detail=kind, element_tags=(el.tag,),
                    key=f"opening_perimeter:{drawn_assembly(model.plan, rw.assembly)}",
                )
            )


def _window_face_widths(plan: PlanModel, kind: str, type_ref: str | None) -> dict:
    """A window type's authored frame and sash face widths, for the product geometry."""
    window_type = (next((t for t in plan.library.window_types if t.tag == type_ref), None)
                   if kind == "window" else None)
    if window_type is None:
        return {}
    frame, sash = window_type.frame_face_width, window_type.sash_face_width
    head, sill = window_type.frame_head_face_width, window_type.frame_sill_face_width
    return {"frame_face_width_m": frame.meters if frame is not None else None,
            "sash_face_width_m": sash.meters if sash is not None else 0.0,
            "frame_head_face_width_m": head.meters if head is not None else None,
            "frame_sill_face_width_m": sill.meters if sill is not None else None,
            "lites": window_type.lites,
            "mullion_face_width_m": (window_type.mullion_face_width.meters
                                     if window_type.mullion_face_width is not None else None)}


def _blind_depth(el, rw, findings: list[Finding]) -> float | None:
    """``RoughOpening.depth`` in metres, or ``None`` for a through hole.

    A depth at or past the wall's own thickness is not a blind hole — it is a through hole
    written the long way, and taking it at its word would leave the outermost layer uncut
    at the back of a recess nobody can build. Reported rather than clamped: the author
    meant one of the two, and the engine cannot tell which.
    """
    depth = getattr(el, "depth", None)
    if depth is None:
        return None
    thickness = sum(layer.thickness_m for layer in rw.depth_layers())
    if depth.meters <= 0.0 or (thickness > 0.0 and depth.meters >= thickness - 1e-6):
        findings.append(
            Finding(
                severity=Severity.ERROR, check_id="integrity.blind_opening_depth",
                message=(f"blind opening {el.tag} is {depth.meters / M_PER_IN:.2f}\" deep in "
                         f"a {thickness / M_PER_IN:.2f}\" wall — a blind recess must stop "
                         f"inside it; drop `depth=` for a through hole"),
                element_tags=(el.tag, rw.tag), result=Result.FAIL,
            )
        )
        return None
    return depth.meters


def _opening_size(plan: PlanModel, el) -> tuple[float, float, bool, str | None]:
    if el.element_kind == "RoughOpening":
        return el.width.meters, el.height.meters, False, None
    is_door = el.element_kind == "Door"
    types = plan.library.door_types if is_door else plan.library.window_types
    t = next((x for x in types if x.tag == el.type_ref), None)
    if t is None:
        return 0.9, 2.0, is_door, el.type_ref
    return t.width.meters, t.height.meters, is_door, el.type_ref


def _unusable_hand_finding(el, rw, field: str, word: str) -> Finding:
    line = "along" if field == "hinge" else "across"
    return Finding(
        severity=Severity.ERROR, check_id="integrity.opening_hand",
        message=(f"{el.tag} {field}=\"{word}\" picks no side: {word} is square to the line "
                 f"{line} wall {rw.tag}; the default is used"),
        element_tags=(el.tag, rw.tag), result=Result.FAIL,
    )


def _door_pocket(el, operation, sizing, flip_hinge: bool) -> tuple[float, int]:
    """A pocket door's cavity run and its direction along the host wall axis.

    ``(0.0, 0)`` for every other operation, so nothing else in the model changes.

    A pocket door's ``hinge`` is the jamb its leaf parks toward; the default is the wall's
    end node.
    """
    from typehaus.model.enums import DoorOperation

    if (el.element_kind != "Door" or operation != DoorOperation.POCKET.value
            or sizing is None):
        return (0.0, 0)
    return (sizing.pocket_run_m, -1 if flip_hinge else +1)


def _opening_center(plan: PlanModel, el, rw, axis_len: float, width: float) -> float:
    pos = el.position
    if pos.mode == "centered":
        return axis_len / 2.0
    # from_node: offset measured from the named node along the axis to opening start
    wall = plan.by_tag(rw.tag)
    off = pos.offset.meters if pos.offset else 0.0
    if wall is not None and pos.node == wall.end_node:
        return axis_len - off - width / 2.0
    return off + width / 2.0


def _opening_sill(el) -> float:
    if el.element_kind == "Door":
        return el.sill_height.meters if el.sill_height else 0.0
    return el.sill_height.meters if getattr(el, "sill_height", None) else 0.0


def _opening_framing_bumper(
    wall, center_along_m: float, width_m: float, normal_offset_m: float = 0.0,
) -> list[tuple[float, float]]:
    """A thin resolved overlay around a rough opening for framing-aware placement preview."""
    (sx, sy), (ex, ey) = wall.axis
    length = math.hypot(ex - sx, ey - sy) or 1.0
    tangent = ((ex - sx) / length, (ey - sy) / length)
    normal = (-tangent[1], tangent[0])
    center = (sx + tangent[0] * center_along_m + normal[0] * normal_offset_m,
              sy + tangent[1] * center_along_m + normal[1] * normal_offset_m)
    half_width = width_m / 2 + .05
    half_depth = wall.thickness_m / 2 + .05
    return [(center[0] + sign_u * tangent[0] * half_width + sign_n * normal[0] * half_depth,
             center[1] + sign_u * tangent[1] * half_width + sign_n * normal[1] * half_depth)
            for sign_u, sign_n in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


# How much of a leaf's width actually sweeps into the room, by how the leaf moves. A slider,
# a pocket door and an overhead sectional sweep nothing at all — the leaf stays in the wall
# plane or runs up onto a ceiling track — and giving them the 90-degree quarter-circle every
# door used to get invented a clearance they do not have. Catlin's mudroom-closet bypass
# (D-M-MUDC) reported a permanent `integrity.door_swing_conflict` against the bench in front
# of it for exactly that reason, and the plan sheets drew an arc for a slider besides. A
# bifold's leaves do project, but folded, so roughly half the width rather than all of it.
_LEAF_SWEEP_FRACTION: dict[str, float] = {
    "swing": 1.0,
    "double_swing": 0.5,  # a French pair is two leaves, each half the rough opening
    "bifold": 0.5,
    "slide": 0.0,
    "pocket": 0.0,
    "overhead": 0.0,
}


def _door_swing_clearance(wall, center_along_m: float, width_m: float, door,
                          operation: str | None, sizing, handed) -> list[tuple[float, float]]:
    """Approximate the door leaf sweep as a true local-sector polygon in plan space.

    ``operation`` selects how much of the leaf sweeps (:data:`_LEAF_SWEEP_FRACTION`); a
    non-swinging door returns an empty ring, which every consumer already treats as "no
    clearance to draw or defend". With ``sizing`` the leaf hinges at the jamb face
    (``rough_w/2 - a`` off centre) and sweeps the leaf; without, the void's edge and width.
    """
    sweep = _LEAF_SWEEP_FRACTION.get(str(operation or "swing"), 1.0)
    if sweep <= 0.0:
        return []
    (sx, sy), (ex, ey) = wall.axis
    length = math.hypot(ex - sx, ey - sy) or 1.0
    tangent = ((ex - sx) / length, (ey - sy) / length)
    leaf_m = width_m
    if sizing is not None:
        width_m = sizing.rough_w_m - 2 * sizing.jamb_allowance_m
        leaf_m = sizing.leaf_w_m
    start = (sx + tangent[0] * (center_along_m - width_m / 2),
             sy + tangent[1] * (center_along_m - width_m / 2))
    # The hinge jamb and the swing side are independent: each flag picks one and only one.
    hinge_sign = -1.0 if handed.flip_hinge else 1.0
    swing_sign = -1.0 if handed.flip_swing else 1.0
    hinge = (start[0] + tangent[0] * width_m * (0.5 + hinge_sign / 2),
             start[1] + tangent[1] * width_m * (0.5 + hinge_sign / 2))
    # A leaf shuts *away* from its hinge, and it sweeps toward the side `flip_swing` names
    # regardless of which jamb it hangs on -- hence the product of the two signs.
    closed = (-hinge_sign * tangent[0], -hinge_sign * tangent[1])
    direction = -hinge_sign * swing_sign
    radius = leaf_m * sweep
    points = [hinge]
    for index in range(9):
        angle = (direction * math.radians(getattr(door, "maximum_opening_degrees", 90.0))
                 * index / 8)
        cos, sin = math.cos(angle), math.sin(angle)
        points.append((hinge[0] + radius * (closed[0] * cos - closed[1] * sin),
                       hinge[1] + radius * (closed[0] * sin + closed[1] * cos)))
    return points


# An assembly change is an in-plan face jog *along a wall run*. Three gates keep the
# derivation from firing on junctions that are not that:
_MIN_Z_OVERLAP_M = 0.025  # walls meeting only at a bearing plane are stacked, not jogged
_COLLINEAR_DOT = -0.9  # directions away from the node ~opposite → the run continues


def _assembly_change_conditions(model: ResolvedModel) -> None:
    """Nodes where a wall *run continues* in a different assembly become assembly-change
    conditions (#35). Face jogs quantified downstream by the coverage check.

    Sharing a node is not enough — three gates keep junction noise out of the set:

    * **collinearity** — the two walls must run through the node roughly end-to-end.
      A partition tee-ing into an exterior wall or two walls cornering is a *junction*
      (solved and documented elsewhere); the detail this condition scaffolds cuts
      perpendicular to a run and cannot show a corner or tee at all.
    * **z-overlap** — the walls must share more than ``_MIN_Z_OVERLAP_M`` of height.
      A masonry railing standing *on* the concrete wall below reuses its nodes but
      never coexists with it in any plan cut.
    * **layer equivalence** — assemblies whose layer sequences are the same materials
      (thickness aside) present no documentable junction; see ``_layers_equivalent``.
    """
    plan = model.plan
    seen: set[str] = set()
    for storey in plan.storeys:
        node_xy = {e.tag: (e.position.x.meters, e.position.y.meters)
                   for e in plan.storey_elements(storey.tag)
                   if e.element_kind == "Node"}
        by_node: dict[str, list] = {}
        for w in plan.storey_elements(storey.tag):
            if w.element_kind in ("Wall", "FoundationWall"):
                for nt in (w.start_node, w.end_node):
                    if nt in node_xy:
                        by_node.setdefault(nt, []).append(w)
        for node_tag, walls in by_node.items():
            changed = _assembly_change_walls(model, storey, node_tag, walls, node_xy)
            if not changed:
                continue
            asms = sorted({w.assembly for w in changed})
            k = f"assembly_change:{'|'.join(asms)}"
            if k in seen:
                continue
            seen.add(k)
            model.conditions.append(
                BoundaryCondition(
                    kind=ConditionKind.ASSEMBLY_CHANGE, assemblies=tuple(asms),
                    detail="node", element_tags=tuple(w.tag for w in changed), key=k,
                )
            )


def _assembly_change_walls(model: ResolvedModel, storey, node_tag: str, walls: list,
                           node_xy: dict) -> list:
    """The walls at this node that actually participate in an assembly change."""
    picked: list = []
    picked_tags: set[str] = set()
    for i, a in enumerate(walls):
        for b in walls[i + 1:]:
            if a.assembly == b.assembly:
                continue
            if _layers_equivalent(model.plan, a.assembly, b.assembly):
                continue
            if not _runs_through(a, b, node_tag, node_xy):
                continue
            if _z_overlap(model, storey, a, b) <= _MIN_Z_OVERLAP_M:
                continue
            for w in (a, b):
                if w.tag not in picked_tags:
                    picked_tags.add(w.tag)
                    picked.append(w)
    return picked


def _runs_through(a, b, node_tag: str, node_xy: dict) -> bool:
    """True when the two walls continue one run through the node (roughly end-to-end)."""
    da = _direction_away(a, node_tag, node_xy)
    db = _direction_away(b, node_tag, node_xy)
    if da is None or db is None:
        return False
    return da[0] * db[0] + da[1] * db[1] <= _COLLINEAR_DOT


def _direction_away(w, node_tag: str, node_xy: dict):
    """Unit vector from the shared node toward the wall's other end, if resolvable."""
    other = w.end_node if w.start_node == node_tag else w.start_node
    p, q = node_xy.get(node_tag), node_xy.get(other)
    if p is None or q is None:
        return None
    dx, dy = q[0] - p[0], q[1] - p[1]
    n = math.hypot(dx, dy)
    if n < 1e-9:
        return None
    return dx / n, dy / n


def _z_overlap(model: ResolvedModel, storey, a, b) -> float:
    """Shared wall height in metres (<= 0 when the walls never coexist vertically)."""
    a0, a1 = _wall_z_range(model, storey, a)
    b0, b1 = _wall_z_range(model, storey, b)
    return min(a1, b1) - max(a0, b0)


def _wall_z_range(model: ResolvedModel, storey, w) -> tuple[float, float]:
    """The wall's vertical extent — resolved when available, authored/storey defaults else."""
    rw = model.wall(w.tag)
    if rw is not None:
        return rw.z0_m, rw.z1_m
    z0 = storey.elevation.meters
    z1 = z0 + storey.default_ceiling_height.meters
    bottom = getattr(w, "bottom_elevation", None)
    top = getattr(w, "top_elevation", None)
    if bottom is not None:
        z0 = bottom.meters
    if top is not None:
        z1 = top.meters
    return z0, z1


def _layers_equivalent(plan: PlanModel, asm_tag_a: str, asm_tag_b: str) -> bool:
    """Assemblies whose layer sequences are the same materials in the same roles.

    A 12" and a 16" wall of one concrete layer differ only in thickness — there is no
    junction of dissimilar construction to document, so the pair does not constitute an
    assembly change. Same philosophy as ``diff/equivalence.py`` (semantic identity over
    literal identity), but deliberately not imported from there: that module compares
    emitted IFC, which is the wrong altitude for a resolve-time derivation gate.
    """
    from typehaus.resolve.assembly_equivalence import layer_signature

    a = plan.library.resolve_assembly(asm_tag_a)
    b = plan.library.resolve_assembly(asm_tag_b)
    if a is None or b is None:
        return False
    return layer_signature(a) == layer_signature(b)
