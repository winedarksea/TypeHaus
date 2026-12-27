"""Finding ids no registered check owns, so ``[checks] suppress`` can name them.

``tests/test_check_runner_only.py`` reads the resolver's source and fails on an id missing here.
"""

from __future__ import annotations

#: Raised while the model resolves, before any check runs.
RESOLVE_IDS = frozenset("""
    electrical.ceiling_box_decoupling integrity.arch_host integrity.area_drain_geometry
    integrity.area_drain_host
    integrity.backup_standard
    integrity.beam_nodes integrity.blind_opening_depth integrity.box_standard
    integrity.ceiling_mount integrity.conduit_run_path integrity.connector_roof_mount
    integrity.construction_rule integrity.countertop_cutout integrity.countertop_ref
    integrity.countertop_run integrity.device_plate integrity.diaphragm_joint
    integrity.door_swing_conflict
    integrity.drain_cleanout integrity.drain_column integrity.drywall_standard
    integrity.drywell_dimensions integrity.duct_adjustable_elbows integrity.duct_run_elevations
    integrity.duct_run_path integrity.duct_run_section integrity.duct_run_slope
    integrity.duct_standard integrity.duct_terminal_ref integrity.fixture_floor_finish
    integrity.floor_bearing integrity.floor_extra_line integrity.floor_heat_zone
    integrity.floor_line_move integrity.floor_opening_header_bearing integrity.floor_opening_shape
    integrity.floor_outline
    integrity.floor_plane integrity.floor_strongback integrity.footing_bedding_host
    integrity.footing_bedding_soakaway integrity.footing_support integrity.frame_end_support
    integrity.french_drain_path integrity.gable_wall_ridge integrity.glazing_panel_base
    integrity.glazing_panel_height integrity.glazing_panel_outline integrity.glazing_panel_run
    integrity.bearing_panel integrity.point_cripple
    integrity.grounding_standard integrity.header_in_band integrity.header_standard
    integrity.inline_damper
    integrity.invalid_wall_attachment integrity.junction_fallback integrity.junction_polygon
    integrity.label_standard integrity.led_standard integrity.lineset_standard
    integrity.light_run_host integrity.light_run_path integrity.light_run_type
    integrity.lining_line
    integrity.member_shorter_than_minimum integrity.millwork_board_ref
    integrity.millwork_board_stock integrity.millwork_standard integrity.opening_hand
    integrity.opening_node integrity.orphan_opening integrity.orphan_wall_attachment
    integrity.pad_outline integrity.paint_standard integrity.paneling_ref
    integrity.panel_profile_depth
    integrity.penetration_standard
    integrity.pipe_accessory_attachment integrity.pipe_accessory_elevation
    integrity.pipe_accessory_host integrity.pipe_accessory_placement integrity.pipe_run_elevations
    integrity.pipe_run_path integrity.pipe_run_slope integrity.pipe_run_wall_refs
    integrity.placeable_mount integrity.placeable_recommended_clearance_conflict
    integrity.placeable_required_clearance_conflict integrity.placeable_room_mismatch
    integrity.post_within_wall_short integrity.rain_garden_geometry integrity.roof_assembly
    integrity.roof_framing_standard integrity.roofing_standard integrity.veneer_tie_standard
    integrity.roof_bearing integrity.roof_crossing integrity.roof_direction
    integrity.roof_extra_line
    integrity.roof_footprint integrity.roof_seam_clamp integrity.roof_truss_form
    integrity.room_paint_conflict integrity.room_paint_envelope integrity.room_seed_in_wall
    integrity.room_seed_shared integrity.room_unclaimed integrity.sheet_layout_standard
    integrity.shelf_bank_procurement integrity.shelf_bank_ref integrity.shower_pocket_wall
    integrity.slab_clip
    integrity.slab_drain_dish integrity.slab_outline integrity.slat_brace integrity.slat_screen
    integrity.sleeve_host integrity.sleeve_in_opening integrity.snow_retention_layout
    integrity.soffit_channel integrity.soffit_elevation integrity.soffit_outline
    integrity.soffit_width integrity.solar_roof_ref integrity.stack_ambiguous
    integrity.stair_bearing integrity.stair_finish integrity.stair_framing_standard
    integrity.stair_geometry integrity.stair_layout
    integrity.stair_nosing integrity.stair_opening integrity.stair_rise integrity.stair_skirt
    integrity.stair_spiral integrity.stair_storey integrity.stair_turn integrity.stair_width
    integrity.stair_winder_framing integrity.stair_winders integrity.strap_brace_unresolved
    integrity.suspension_anchor_line integrity.trim_standard integrity.tub_enclosure
    integrity.unknown_floor_opening integrity.unknown_node integrity.unknown_opening_type
    integrity.unknown_placeable_type integrity.unknown_railing_type integrity.unknown_roof
    integrity.unknown_room integrity.vent_increaser_roof
    integrity.vent_termination_unresolved integrity.wall_alignment integrity.wall_assembly
    integrity.wall_elevation integrity.wall_lining_conflict integrity.wall_lining_unlined
    integrity.wall_loop_open integrity.wall_shorter_than_plates integrity.window_stool_ref
    integrity.window_well integrity.window_well_standard
    resolve.clear_zone resolve.connector_markers
    resolve.floor_opening_pocket_closure resolve.window_returns
    structural.corner_style_not_an_l_corner structural.furring_direction
    structural.junction_framing_conflict structural.ridge_support structural.truss_girt_bands
    structural.truss_wall_unpacked_outrigger
""".split())  # noqa: SIM905 - a literal set is 140 lines

#: A second id a registered check emits beside its own.
SECONDARY_IDS = frozenset({"building_science.condensation.cold_snap"})

UNREGISTERED_IDS = RESOLVE_IDS | SECONDARY_IDS
