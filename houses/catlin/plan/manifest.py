"""Catlin house manifest — the real house, four structures, one plan (WP3.1).

Structures (all in the shared project-north frame, house sheathing SW corner at 0,0):
- House: 36'x36' at sheathing; basement / main / second / attic storeys.
- Garage: 24'x24' frost-depth ICF, shifted 30in north; full-width 6ft south gable extrusion.
- Sunken garden / porch / balcony: freestanding arched concrete structure south of house.
- North entry: shared composite bridge landing and interior garage continuation, broad
  east tiers and an on-edge wood screen; roof structure is an explicit off-model package.

This file is NOT ``# haus: editable``: it is the plain-Python assembler. The engine
reads ``format_version``/``requires_engine`` via the dialect path (AST, no import).
"""

from __future__ import annotations

import uuid
from pathlib import Path

from typehaus import Building, Library, PlanModel, Project, Storey, ft, load_basemap_geojson
from typehaus.source.parameter_overrides import parameter

from library import (
    ALL_DUCT_PRODUCT_TYPES, ALL_ELECTRICAL_DEVICE_TYPES, ALL_RAILING_TYPES, RAILING_PRODUCTS,
    ELECTRIC_HOIST_PA200, JOIST_FLANGE_ALLOWANCES, JOIST_HOLE_CHARTS, STAIR_KIT_PRODUCTS,
    ALL_REGISTER_TYPES, ALL_VENTILATION_EQUIPMENT_TYPES,
    MICROWAVE_COUNTERTOP_NN_SN686S, OPT_IN_FURNITURE_TYPES, STANDARD_DOOR_TYPES, STARTER_APPLIANCE_TYPES,
    STARTER_CASEWORK_TYPES, STARTER_FIXTURE_TYPES, STARTER_FURNITURE_TYPES,
    WINDOW_TYPES_16_INCH_MODULE, with_house_rows, with_product_refs,
)

from params import (breezeway, driveway, entry_band_brace, foundations, hp1_north_pad,
                    landscape_gardens, landscape_walk, main_deck, porch_guards, raised_garden,
                    roof_trim, roof_wind_clamps, second_deck, solar, court_face,
                    study_gallery, study_landing, sunken_garden, sunken_garden_drainage)
from plan import (air_terminal_types, appliance_types, assemblies, attic_access, bath_finish, lav_types, products_bath_lavs, backing, backing_wet, bath1_storage,
                  decking_selection, flooring_selection, plant_liner_selection, handrail_types, mirrors, mirror_types,
                  bath_accessories, bath_accessory_types, backing_bath_accessories,
                  towel_accessories, towel_accessory_types, backing_towel_accessories,
                  bath1_storage_types, bath2_vanity_types, bedroom_wardrobe_types,
                  bed_desk, bed_desk_types, bed_frame_types, bed_reading_corner,
                  bed_reading_corner_types, window_covering_types, window_coverings,
                  study_bookcase_types, lamps, lamp_types,
                  bedroom_wardrobes, braced_walls,
                  circuits, closet, closet_types, countertops, court_daybed, court_ladder, garage_roofing, porch_stair_anchors,
                  court_ladder_types, court_stencil_types, panel_types,
                  veneer_materials, spray_foam_materials, dry_fire_lane, panel_working_space, device_boxes, led_construction, backup_gear, mep_linesets, pipe_insulation, penetrations, device_types, drywall, ducts, earthwork, framing_standards, electrical, electrical_attic, electrical_branches, electrical_grounding, electrical_labels, grounding_types, electrical_stair_ext, electrical_floor_types, equipment_types,
                  dining_types, door_types, interior_door_products, interior_door_types, fixture_types, fixtures, furniture_types, kitchen_casework, kitchen_deep_cabinets, kitchen_front_types,
                  landscape, lighting_basement, lighting_basement_stair, lighting_entry, lighting_garage,
                  lighting_living, lighting_main, lighting_second, living_east_run, living_east_run_types,
                  living_puzzle_table_types, media_types,
                  attic_south_flankers, lighting_attic, lighting_types, mep, mep_lavatories,
                  mep_supply_branches, millwork,
                  millwork_vanities, placeables,
                  plant_reservoir, plant_reservoir_types, plant_room, plant_room_types, plant_types, plate_ties, porch_lighting,
                  opening_products, paint, products, products_paint, smart_home, smart_home_types,
                  workshop_fume, workshop_fume_types,
                  sauna, sauna_control_types, sauna_types, site, study_bridge, titanium_types, transitions, views,
                  wind_clamps, window_stools, window_types)
from plan import framing_charts, french_door_installations, linings
from plan.storeys import attic, attic_studio, basement, garage, main, second

format_version = 1
requires_engine = ">=0.1,<0.2"

# Generated once by `haus new`; retained in source forever.
PROJECT_UUID = uuid.UUID("c471a000-93b5-4e6e-8f5a-000000000002")

_library = Library(
    materials=(*flooring_selection.with_selected_flooring(
                   plant_liner_selection.with_selected_liner(
                       with_product_refs(
                           decking_selection.with_selected_decking(assemblies.MATERIALS),
                           {"waterproofing": products.GCP_BITUTHENE_3000.tag}))),
               *plant_types.FOLIAGE_MATERIALS, *bath_finish.FAUCET_MATERIALS,
               *drywall.DRYWALL_MATERIALS, *products_paint.PAINT_MATERIALS,
               *french_door_installations.DOOR_INSTALLATION_MATERIALS,
               *penetrations.PENETRATION_MATERIALS, *veneer_materials.VENEER_MATERIALS,
               *spray_foam_materials.SPRAY_FOAM_MATERIALS),
    assemblies=tuple(assemblies.ASSEMBLIES),
    linings=linings.LININGS,
    # Sill packages and header hole charts, by opening tag.
    opening_data=(*french_door_installations.OPENING_DATA, *framing_charts.OPENING_DATA),
    # Brand and model for the products this house has actually chosen — identity only,
    # never a price (#28). The types above point at these by ``product_ref``.
    products=(*products.PRODUCTS, *STAIR_KIT_PRODUCTS, *mirror_types.MIRROR_PRODUCTS, *bed_frame_types.BED_FRAME_PRODUCTS,
              *opening_products.OPENING_PRODUCTS, *interior_door_products.INTERIOR_DOOR_PRODUCTS, *bath_accessory_types.BATH_ACCESSORY_PRODUCTS,
              *towel_accessory_types.TOWEL_PRODUCTS, *handrail_types.HANDRAIL_PRODUCTS, *products_bath_lavs.BATH_LAV_PRODUCTS,
              *device_types.DEVICE_PRODUCTS, *grounding_types.GROUNDING_PRODUCTS, *panel_types.PANEL_PRODUCTS, *device_boxes.BOX_PRODUCTS, *ducts.DUCT_PRODUCTS, *drywall.DRYWALL_PRODUCTS, *led_construction.LED_PRODUCTS, *mep_linesets.LINESET_PRODUCTS, *penetrations.PENETRATION_PRODUCTS, *products_paint.PAINT_PRODUCTS,
              *window_covering_types.WINDOW_COVERING_PRODUCTS, *smart_home_types.SMART_HOME_PRODUCTS,
              *workshop_fume_types.WORKSHOP_FUME_PRODUCTS,
              *media_types.MEDIA_PRODUCTS, *plant_reservoir_types.PLANT_RESERVOIR_PRODUCTS,
              *lamp_types.LAMP_PRODUCTS, *RAILING_PRODUCTS,
              *court_ladder_types.COURT_LADDER_PRODUCTS, *attic_access.ATTIC_HATCH_PRODUCTS),
    # The catalog carries what the house hangs, not the whole library ladder (2026-09-12).
    # The 36" pocket is bought as an Eclisse steel cassette (notes/pocket_frame_eclisse.md).
    # Interior types (function, core, seals) since 2026-11-03: plan/interior_door_types.py,
    # which also carries the Eclisse 36" pocket in both functions.
    door_types=with_house_rows(STANDARD_DOOR_TYPES, (
        *door_types.DOOR_TYPES, *interior_door_types.INTERIOR_DOOR_TYPES,
        *main.LOCAL_DOOR_TYPES)),
    # The house's chosen window products replace the library preset of the same tag; the
    # presets stay as they are for other houses, and catalog-only sizes stay presets.
    window_types=with_house_rows(WINDOW_TYPES_16_INCH_MODULE, window_types.WINDOW_TYPES),
    # The shared catalogs ride beside the house's own types. Where a house type takes a
    # library tag, `with_house_rows` drops the library row; `integrity.duplicate_catalog_tag`
    # proves no tag is left doubled.
    furniture_types=(*with_house_rows((*STARTER_FURNITURE_TYPES, *OPT_IN_FURNITURE_TYPES), (
                         living_puzzle_table_types.PUZZLE_COFFEE_TABLE_ELM_PREVIEW,)),
                     *STARTER_CASEWORK_TYPES,
                     *kitchen_front_types.KITCHEN_SEKTION_TYPES,
                     *kitchen_front_types.LIVING_DOOR_TYPES, *kitchen_front_types.WASTE_TYPES,
                     *kitchen_front_types.PANTRY_BASKET_TYPES,
                     *furniture_types.FURNITURE_TYPES, *mirror_types.MIRROR_FURNITURE_TYPES,
                     *dining_types.DINING_TYPES, *media_types.MEDIA_TYPES,
                     *closet_types.CLOSET_FURNITURE_TYPES,
                     *bedroom_wardrobe_types.BEDROOM_WARDROBE_TYPES,
                     *bath1_storage_types.BATH1_STORAGE_TYPES,
                     bath2_vanity_types.BATH2_VANITY_END_PANEL,
                     *court_ladder_types.COURT_LADDER_TYPES,
                     *court_stencil_types.COURT_STENCIL_TYPES,
                     *study_bookcase_types.STUDY_BOOKCASE_TYPES,
                     *study_bridge.STUDY_BRIDGE_TYPES,
                     *bed_reading_corner_types.BED_READING_CORNER_TYPES, *lamp_types.LAMP_TYPES,
                     *window_covering_types.WINDOW_COVERING_TYPES,
                     *bed_desk_types.BED_DESK_TYPES,
                     *bed_frame_types.BED_FRAME_TYPES,
                     *sauna_types.SAUNA_FURNITURE_TYPES,
                     *living_east_run_types.LIVING_EAST_RUN_TYPES,
                     *kitchen_deep_cabinets.KITCHEN_DEEP_CABINET_TYPES,
                     *plant_room_types.PLANT_ROOM_FURNITURE_TYPES,
                     *bath_accessory_types.BATH_ACCESSORY_TYPES, *towel_accessory_types.TOWEL_TYPES),
    # The library's Williams guards — fascia, surface and interior stair — and the ADA
    # handrail, beside the house's own handrails. Tags are disjoint.
    railing_types=(*ALL_RAILING_TYPES, *titanium_types.RAILING_TYPES,
                   *handrail_types.RAILING_TYPES),
    # The library's plumbing catalog is a planning ALLOWANCE (its own header says final
    # selection is the owner's). `plan/fixture_types.py` is that selection where one has
    # been made (baths, shower, water closets, lavatories) and rides beside the
    # allowances rather than replacing them, the same split `appliance_types` uses.
    # The house's laundry tub replaces the library preset of its tag (`lav_types.LAUNDRY_TUB`).
    fixture_types=with_house_rows(STARTER_FIXTURE_TYPES, (
        *fixture_types.FIXTURE_TYPES, *lav_types.LAV_TYPES)),
    # The library's appliance catalog is a planning ALLOWANCE — its own header says final
    # selection is the owner's. `plan/appliance_types.py` is that selection, and rides
    # beside the allowances rather than replacing them. Tags are disjoint (APPL-LG-*
    # vs APPL-*), which `integrity.duplicate_catalog_tag` proves rather than assumes.
    appliance_types=(*STARTER_APPLIANCE_TYPES, ELECTRIC_HOIST_PA200, MICROWAVE_COUNTERTOP_NN_SN686S,
                     *appliance_types.APPLIANCE_TYPES, *smart_home_types.APPLIANCE_TYPES,
                     *workshop_fume_types.WORKSHOP_FUME_APPLIANCE_TYPES,
                     *plant_reservoir_types.PLANT_RESERVOIR_TYPES),
    register_types=(*ALL_REGISTER_TYPES, *mep.REGISTER_TYPES,
                    *equipment_types.STALL_FAN_REGISTER_TYPES,
                    *air_terminal_types.AIR_REGISTER_TYPES),
    duct_product_types=ALL_DUCT_PRODUCT_TYPES,
    # ESR-1153's TJI 230 hole ladder; graded on every TJI deck (decision #117).
    joist_hole_charts=JOIST_HOLE_CHARTS,
    # TB-808's bottom-flange hanging load, graded by structural.equipment_hangers.
    joist_flange_allowances=JOIST_FLANGE_ALLOWANCES,
    equipment_types=(*ALL_VENTILATION_EQUIPMENT_TYPES, *mep.EQUIPMENT_TYPES,
                     *equipment_types.EQUIPMENT_TYPES, *air_terminal_types.AIR_HOOD_TYPES),
    electrical_device_types=(*ALL_ELECTRICAL_DEVICE_TYPES, *panel_types.PANEL_TYPES,
                             *mep.ELECTRICAL_DEVICE_TYPES,
                             *electrical.DEVICE_TYPES, *electrical_floor_types.DEVICE_TYPES,
                             *sauna_control_types.SAUNA_CONTROL_TYPES,
                             *device_types.DEVICE_TYPES, *grounding_types.GROUNDING_DEVICE_TYPES, *smart_home_types.DEVICE_TYPES,
                             *lighting_types.LIGHTING_TYPES, *mirror_types.MIRROR_LIGHT_TYPES),
    circuits=circuits.CIRCUITS,
    # No ``load_managements``: retired 2026-09-12 with the Class 320 service. See the
    # block at the foot of plan/circuits.py.
    transitions=(*transitions.TRANSITIONS, *court_face.TRANSITIONS),
    construction_rules=tuple(assemblies.CONSTRUCTION_RULES),
    # Illustrative planting — counted in the takeoff's `planting` table, never priced.
    plant_types=plant_types.PLANT_TYPES,
)

# Survey basemap (parcel + contour topo) loaded from GeoJSON. The parcel/setbacks the user
# edits still live in the editable ``plan/site.py``; the GeoJSON only supplies the site-plan
# contour lines, so a real survey drops in without touching the editable source.
_basemap = load_basemap_geojson(Path(__file__).with_name("basemap.geojson"))
# The sidewalk's and the driveway's surfaces carry their fall (params/landscape_walk.py,
# params/driveway.py); merged here so the editable site file never hand-copies an outline.
_site = site.SITE.model_copy(update={
    "contours": _basemap.contours,
    "impervious_surfaces": (*site.SITE.impervious_surfaces, *landscape_walk.IMPERVIOUS,
                            *driveway.IMPERVIOUS),
})

# ``plan/site.py`` is ``# haus: editable`` and may hold only literals, so finished grade is
# written there as a literal and again in ``params/foundations.py`` as the value everything
# pinned to soil derives from. This is the only place the two meet; if they ever disagree,
# the garage would float or bury itself relative to the ground it stands on.
assert _site.grade is not None and (
    abs(_site.grade.meters - foundations.SITE_GRADE.meters) < 1e-9
), (f"plan/site.py grade {_site.grade.meters}m disagrees with "
    f"params/foundations.py SITE_GRADE {foundations.SITE_GRADE.meters}m")

# ``params/sunken_garden.py`` transcribes the same number a THIRD time, as
# ``SPEC.site_grade_in``, and for the same reason: a params module cannot import the plan
# that imports it. That constant carried a comment claiming ``test_retaining_court``
# asserted the two agreed — **it never did**, and the claim had stood through two grade
# moves. This is that assertion, beside the one it always said it was beside.
assert abs(_site.grade.meters - sunken_garden.SPEC.site_grade_in * 0.0254) < 1e-9, (
    f"plan/site.py grade {_site.grade.meters}m disagrees with "
    f"params/sunken_garden.py SPEC.site_grade_in {sunken_garden.SPEC.site_grade_in}in")

# ``LOCAL_YARD_GRADE_IN`` is the SOUTH YARD, and it is a fourth transcription of a plane —
# the one the sunken-garden retaining walls actually stand in, which is **not** the -2'-10"
# global bench above. It is a hard literal in ``params/sunken_garden.py``
# (``-RETAINING_EXPOSURE_ABOVE_LOCAL_GRADE_IN``) bound to ``plan/site.py``'s spot elevations
# by nothing but ``test_retaining_court``, while its two siblings above are asserted here.
#
# ** IT NOW CARRIES REAL ENGINEERING. ** Since 2026-09-14 the court study derives its
# ordinary retained height from these same spot elevations
# (``engineering/sunken_garden/model_inputs.py``), so a spot that moves without this
# constant moving makes the study and the params file describe two different yards — which
# is precisely the split that pass was written to close. Asserted at load, beside the
# others, so it is loud rather than a test somebody runs.
_yard_spots = [spot.elevation.meters for spot in _site.spot_elevations
               if spot.kind == "grade"]
assert _yard_spots, "plan/site.py authors no grade spot elevations"
assert abs(min(_yard_spots) - sunken_garden.LOCAL_YARD_GRADE_IN * 0.0254) < 1e-9, (
    f"plan/site.py's lowest grade spot {min(_yard_spots)}m disagrees with "
    f"params/sunken_garden.py LOCAL_YARD_GRADE_IN "
    f"{sunken_garden.LOCAL_YARD_GRADE_IN}in")

# --- The structures on this site ---------------------------------------------------------
#
# A STOREY IS A DATUM PLANE; THE CONTAINER IS THE BUILDING. Revit's Level, IFC's
# ``IfcBuildingStorey`` and SketchUp's absence of levels all agree on this, and this file spent
# its life disagreeing: ``garage`` was a storey, which made one key carry both "which level"
# and "which of the four structures". Nothing downstream could ask "how big is this building"
# without re-deriving the answer — ``resolve/orientation.py``, ``server/space_summary.py`` and
# ``checks/code/mn_energy.py`` each derived it their own way, three times.
#
# Order is SHEET order: the A-1xx block, the storey tabs and the ``(building_order, elevation)``
# sort all read it, so the dwelling comes first and the sitework last.
#
# NOT ``Project.building``, which stays exactly what it was — the title-block name. Conflating
# the two would re-create the overload this pair exists to undo.
_buildings = (
    Building(uid="ABN42C8JSD", tag="house", name="House", kind="dwelling"),
    # Its own structure, four feet of outdoor air from the dwelling, on its own frost-depth
    # ICF: no common wall, no common roof plane, no opening between the two. MN classifies a
    # garage as IRC-4 accessory occupancy rather than part of the IRC-1 dwelling.
    Building(uid="8JB41G4FNP", tag="garage", name="Garage", kind="accessory"),
    Building(uid="4RASW24NKX", tag="court", name="Sunken garden, porch and balcony",
             kind="accessory"),
    # The north bridge landing and its screen. Strapped to the GARAGE (six LSTA24s) and
    # bearing nothing at the house end, which is a movement joint. Its own building precisely
    # because it is physically continuous with both and belongs to neither — which is also why
    # membership here is AUTHORED and then verified, never derived from the wall graph.
    Building(uid="EX66NZS4P1", tag="entry", name="North entry", kind="accessory"),
    # Heat-pump pads and the raised garden bed. ``sitework`` is not an occupancy: it is how a
    # check that only reaches dwellings knows to stop here.
    Building(uid="BXG6W3G5W8", tag="yard", name="Yard structures", kind="sitework"),
)

_project = Project(
    name="Catlin House",
    project_uuid=PROJECT_UUID,
    site=_site,
    building=Building(name="Catlin House"),
    # The structure axis (above). ``building`` on the line before is the title block; these
    # are the buildings storeys belong to. Two different facts, deliberately two fields.
    buildings=_buildings,
    format_version=format_version,
    requires_engine=requires_engine,
    # Title-block identity, printed on every sheet. No firm or architect row: Minn. Stat.
    # 326.03 exempts a one- or two-family dwelling from needing a design professional, and
    # this set is drawn by the owner. ``preparer`` is whoever drew it, licensed or not — the
    # PE seal, when it comes, covers the S-sheets and lives in ``engineering.toml``.
    number="CAT-2026-001",
    owner="Colin Catlin",
    preparer="Colin Catlin (owner-drawn, Type:Haus)",
    # Every derived window/door head flashing is brake-formed from the cladding maker's
    # trim kit in the house's one exterior dark, and bills inside the panel's $/SF
    # (owner, 2026-10-16; notes/opening_flashing_spec.md §4). Steel, so it may bear on the
    # KDAT head course across the membrane; aluminium may not (AWC DCA6).
    opening_flashing_material="metal-dark-exterior",
    # 304 stainless at every KDAT joint (owner, 2026-09-10; notes/north_entry_structure.md
    # §6). pt-syp sills take the library's HDG A153 default (owner, 2026-10-30).
    treated_framing_fasteners={"kdat": "S10ACN", "glulam-treated": "S10ACN"},
    # Required: any ClearanceZone carrying a ``code_profile`` (in this catalog, only the
    # water-closet envelope) is silently dropped by
    # ``resolve/placeables.py::_resolved_clearance_zones`` without it, and every water closet
    # grades against no clear space at all. Blast radius is that one zone family —
    # ``grep -rn 'code_profile=' library/ houses/`` returns a single hit.
    active_code_profile="MN/IRC",
)

# --- The levels, per building -------------------------------------------------------------
#
# ** EVERY NEW STOREY TAKES ITS ELEVATION FROM THE SAME CONSTANT OBJECT THE OLD ONE READ. **
# That rule is what makes the re-filing below a pure re-grouping: ``g-deck`` reads
# ``main_deck.MAIN_DATUM``, never a re-derived ``ft(0)``; ``court-low`` reads
# ``main_deck.BASEMENT_DATUM``. Delta zero — and ``tests/test_elevation_goldens.py`` proves it
# over every resolved z in the house rather than by a per-element audit.
#
# Two buildings holding a level at one elevation is the whole point, and is exactly what a flat
# storey list could not say: ``main``, ``g-deck``, ``court-main``, ``entry`` and ``yard-grade``
# are all at 0'-0". Any rationalization of the datums themselves — collapsing the garage's
# three planes, re-basing the entry — is a separate commit with its own delta analysis.
_storeys = (
    # -9'-1 7/16": the bearing seat less an exactly 8'-0" pour. Reads from
    # ``params/main_deck.py``, the way ``main`` already reads MAIN_DATUM from the same
    # module — a literal here would let the basement floor and its walls drift apart.
    Storey(uid="STBASEAAAA", tag="basement", building="house", elevation=main_deck.BASEMENT_DATUM,
           # 8'-0 15/16", derived — NOT the 9'-0" nominal the other storeys carry. This
           # basement's ceiling is the deck's soffit, and it is 11" under a nominal 9'-0".
           default_ceiling_height=main_deck.BASEMENT_CEILING_HEIGHT),
    # The datum every other elevation in the house is measured from, and the plane
    # SL-M-DECK pins its cap to — so it lives beside that arithmetic in params/main_deck.py
    # rather than as a second literal here. Note it is the TOP OF JOISTS, not the walking
    # surface: the subfloor rides 3/4" above it.
    Storey(uid="STMAINAAAA", tag="main", building="house", elevation=main_deck.MAIN_DATUM,
           default_ceiling_height=ft(9)),
    # The garage storey *is* the stem top: its wood walls bear there. The stem tops out
    # GARAGE_STEM_REVEAL above *grade*, not above the house datum, because the garage is
    # driven into off the ground and the ground is 2'-6" below the main floor. The slab it
    # floors stays down at grade, one GARAGE_STEM_REVEAL below this storey — which is why
    # the overhead door carries a negative sill (plan/storeys/garage.py). Plates are 8'-4"
    # so the garage roof stays put as grade takes the storey down; see the note on WALLS
    # there.
    # DRAWN WITH THE MAIN FLOOR. The garage bears its wood walls on the ICF stem top a foot
    # below the house's deck, and a foot is a step, not a storey: the garage is attached to
    # the house, a door connects them, and a reader holding the main floor plan needs to see
    # both. `level=` groups the sheet and the work package without moving the datum, which
    # stays the real bearing elevation every wall and sleeve here is resolved against.
    Storey(uid="STGARAAAAA", tag="garage", building="garage", level="main",
           elevation=ft(foundations.SITE_GRADE.feet + garage.GARAGE_STEM_REVEAL.feet),
           default_ceiling_height=ft(8, 4)),
    # Platform framing: 9' stud wall plus the nominal 12" floor system above it.
    Storey(uid="STSECDAAAA", tag="second", building="house", elevation=ft(10),
           default_ceiling_height=ft(9)),
    Storey(uid="STATTCAAAA", tag="attic", building="house", elevation=ft(20),
           default_ceiling_height=ft(11)),
    # --- garage ---------------------------------------------------------------------------
    # The frost-depth ICF stems, their footings and the hydrant drywell. These rode `basement`
    # because that is the level they are poured at; they are the GARAGE's foundation and never
    # the house's, and `foundations.BASEMENT_ELEMENTS` bundled them with the house footings.
    Storey(uid="9Q2NHMYFBC", tag="g-foundation", building="garage",
           elevation=main_deck.BASEMENT_DATUM,
           default_ceiling_height=main_deck.BASEMENT_CEILING_HEIGHT),
    # The garage's level AT THE MAIN DATUM — the plane the service-door threshold and the entry
    # landing share, and where the garage's own sleeves and supply devices sit. It is not
    # `garage` (-1'-0", the stem top where the wood walls bear) and not the slab (-2'-10", the
    # surface you park on): three distinct planes the one `garage` key stood in for. See
    # plan/mep.py's GARAGE_DECK_ELEMENTS for what a naive re-file onto `garage` would cost.
    Storey(uid="32KZP05FCA", tag="g-deck", building="garage",
           elevation=main_deck.MAIN_DATUM, default_ceiling_height=ft(9)),
    # --- court (sunken garden / porch / balcony) ------------------------------------------
    # The freestanding arched concrete structure south of the house: one building, three
    # levels, and the `sunken_garden.BASEMENT_/MAIN_/SECOND_ELEMENTS` split already named them.
    Storey(uid="PVEZTJYS9Z", tag="court-low", building="court",
           elevation=main_deck.BASEMENT_DATUM,
           default_ceiling_height=main_deck.BASEMENT_CEILING_HEIGHT),
    Storey(uid="NNYT3PHSZM", tag="court-main", building="court",
           elevation=main_deck.MAIN_DATUM, default_ceiling_height=ft(9)),
    # The balcony's own datum, 3" under `second` (2026-09-23, R311.3 at D-S-BALCONY); drawn
    # on the second-floor sheets.
    Storey(uid="XX5J0ZSNDQ", tag="court-upper", building="court", level="second",
           elevation=ft(sunken_garden.SPEC.balcony_level_ft), default_ceiling_height=ft(9)),
    # --- entry (north bridge) --------------------------------------------------------------
    # TWO levels, because the entry really does have two. `entry-low` is the shear panel's
    # own level: `W-BW-SCREEN` and `W-BW-SCREEN-SKIRT` were filed on the `garage` STOREY
    # (params/breezeway.py:279 explains why — on `main` the panel joined the HOUSE's braced
    # wall lines and stretched its dimension chain to 43'-2 5/8"). That workaround is exactly
    # what the building axis replaces: the panel is the ENTRY's west lateral system, so it
    # says so, and nothing about the house's braced-wall derivation can reach it either way.
    #
    # ** THE ELEVATION IS THE GARAGE STOREY'S OWN EXPRESSION, CHARACTER FOR CHARACTER. ** Not
    # a literal -1'-0": the stem tops out GARAGE_STEM_REVEAL above GRADE, and a literal here
    # would drift the panel off the stem the first time grade moved. Delta zero.
    # Same floor, same reason — and this is the split the whole exercise was aimed at: the
    # screen wall stands on the garage's datum while the landing it encloses is at 0'-0", so
    # without this the north entry appears on two sheets and on neither of them whole.
    Storey(uid="E1V1RZ6S8B", tag="entry-low", building="entry", level="main",
           elevation=ft(foundations.SITE_GRADE.feet + garage.GARAGE_STEM_REVEAL.feet),
           default_ceiling_height=ft(8, 4)),
    # The landing level: the bridge deck, its beams, piers, tiers and guards, at the main
    # datum the service-door threshold shares.
    Storey(uid="3FYD4882GK", tag="entry", building="entry",
           elevation=main_deck.MAIN_DATUM, default_ceiling_height=ft(9)),
    # --- yard -----------------------------------------------------------------------------
    Storey(uid="XRMKTA1PNF", tag="yard-grade", building="yard",
           elevation=main_deck.MAIN_DATUM, default_ceiling_height=ft(9)),
    Storey(uid="4C808V8ER0", tag="yard-low", building="yard",
           elevation=main_deck.BASEMENT_DATUM,
           default_ceiling_height=main_deck.BASEMENT_CEILING_HEIGHT),
)

# Variant "attic-four-windows" (variants.toml): the small south attic windows and their girt blocks.
_attic_flankers = ((*attic_south_flankers.SOUTH_FLANKER_WINDOWS,
                    *attic_south_flankers.SOUTH_FLANKER_BACKING)
                   if parameter("attic.south_flankers", False) else ())

PLAN = (
    PlanModel(project=_project, library=_library, storeys=_storeys)
    # --- house -----------------------------------------------------------------------------
    #
    # The bulk of the model, and NONE of it moves: the four house storeys keep their tags,
    # their elevations and their element lists. What left each list below is named, so the
    # diff is readable as "these four groups became their own buildings" rather than as a
    # whole-house re-file.
    .with_elements(
        "basement",
        # `foundations.BASEMENT_ELEMENTS` was the house footings AND the garage's stems,
        # footings and hydrant drywell in one list; the four garage names are spread onto
        # `g-foundation` below instead. Spread by name rather than by editing params/, which
        # already named all four at module level.
        [*basement.ELEMENTS, *dry_fire_lane.DRY_FIRE_LANE, *panel_working_space.PANEL_WORKING_SPACE, *fixtures.BASEMENT_FIXTURES,
         *foundations.HOUSE_FOOTINGS, *foundations.HOUSE_FOOTING_BEDDING, *earthwork.EXCAVATION,
         *foundations.VENEER_PLINTH, *foundations.VENEER_PLINTH_BEDDING,
         *court_face.BASEMENT_ELEMENTS,
         *mep.BASEMENT_ELEMENTS, *mep_lavatories.BASEMENT_LAV_CONNECTIONS, *mep_supply_branches.BASEMENT_SUPPLY_BRANCHES, *electrical.BASEMENT_ELEMENTS, *device_boxes.BOX_STANDARD, *ducts.DUCT_STANDARD, *drywall.DRYWALL_STANDARD, *led_construction.LED_CONSTRUCTION, *backup_gear.BACKUP_GEAR, *mep_linesets.LINESET_STANDARD, *pipe_insulation.PIPE_INSULATION_STANDARD, *penetrations.PENETRATION_STANDARD, *paint.PAINT_STANDARD, *framing_standards.HEADER_STANDARD, *garage_roofing.GARAGE_ROOFING,
         *electrical_branches.BRANCH_PULL_BOXES, *electrical_branches.BRANCH_RACEWAYS,
         *electrical_branches.BRANCH_SLEEVES,
         *electrical_stair_ext.STAIR_BASEMENT,
         *electrical_grounding.GROUNDING_STANDARD, *electrical_grounding.HOUSE_GROUNDING,
         *electrical_labels.LABEL_STANDARD,
         *lighting_basement.BASEMENT_LIGHTING,
         *lighting_basement_stair.BASEMENT_STAIR_LIGHTING, *mirrors.BASEMENT_MIRRORS,
         *placeables.BASEMENT_PLACEABLES, *sauna.SAUNA_SEATING, *millwork.BASEMENT_SHELVES,
         *window_stools.BASEMENT_WINDOW_STOOLS,
         *millwork_vanities.BASEMENT_VANITY_SHELVES,
         *backing.BASEMENT_BACKING, *backing_wet.BASEMENT_WET_BACKING, *towel_accessories.BASEMENT_TOWEL_ACCESSORIES,
         *backing_towel_accessories.BASEMENT_TOWEL_BACKING,
         *bath_accessories.BASEMENT_BATH_ACCESSORIES,
         *backing_bath_accessories.BASEMENT_TP_BACKING, *smart_home.BASEMENT_ELEMENTS,
         *workshop_fume.WORKSHOP_FUME],
    )
    .with_elements(
        "main",
        # `fixtures.PORCH_HYDRANT` stays HOUSE, and the tag is the trap: it is bolted
        # through `W-M-S1`, the house's own south wall, and names `RM-M-BED` behind it. A
        # hydrant you reach from the porch still belongs to the wall it penetrates. Same for
        # `BALCONY_HYDRANT` on `second` (`W-S-S1`, `RM-S-PLANT`).
        [*main.ELEMENTS, *fixtures.MAIN_FIXTURES, *fixtures.PORCH_HYDRANT,
         *main_deck.MAIN_ELEMENTS, *mep.MAIN_ELEMENTS, *mep_lavatories.MAIN_LAV_CONNECTIONS, *mep_supply_branches.MAIN_SUPPLY_BRANCHES,
         # The four wall corners where the north/south board & batten meets the east/west
         # PBR. Filed on `main` (the run starts below the main datum) though the module
         # that derives them is the roof eave's — it owns the cladding-face constant.
         *roof_trim.MAIN_ELEMENTS,
         *electrical.MAIN_ELEMENTS, *electrical_stair_ext.STAIR_MAIN, *electrical_stair_ext.EXTERIOR_MAIN, *electrical_grounding.SERVICE_GROUNDING, *lighting_living.LIVING_LIGHTING, *lighting_main.MAIN_LIGHTING, *lighting_entry.ENTRY_LIGHTING, *mirrors.MAIN_MIRRORS, *porch_lighting.PORCH_LIGHTING,
         *closet.MAIN_CLOSET,
         *bed_reading_corner.BED_READING_CORNER, *bed_desk.BED_DESK, *lamps.MAIN_LAMPS,
         *window_coverings.MAIN_WINDOW_COVERINGS,
         *placeables.MAIN_PLACEABLES, *kitchen_casework.MAIN_KITCHEN_CASEWORK, *views.DETAIL_SLICES, *court_face.MAIN_ELEMENTS,
         *millwork.MILLWORK, *millwork.MAIN_SHELVES,
         *millwork_vanities.MAIN_VANITY_SHELVES,
         *countertops.MAIN_COUNTERTOPS,
         *countertops.KITCHEN_STOOLS,
         *living_east_run.LIVING_EAST_RUN, *living_east_run.LIVING_EAST_STOOLS,
         *window_stools.MAIN_WINDOW_STOOLS,
         *backing.MAIN_BACKING, *backing_wet.MAIN_WET_BACKING,
         *towel_accessories.MAIN_TOWEL_ACCESSORIES,
         *backing_towel_accessories.MAIN_TOWEL_BACKING,
         *bath_accessories.MAIN_BATH_ACCESSORIES, *backing_bath_accessories.MAIN_TP_BACKING,
         *braced_walls.MAIN_BRACED_WALLS, *braced_walls.MAIN_BRACED_CONNECTORS,
         *plate_ties.MAIN_PLATE_TIES,
         *smart_home.MAIN_ELEMENTS, *second_deck.MAIN_ELEMENTS],
    )
    .with_elements("second", [*second.ELEMENTS, *attic_studio.SECOND_ELEMENTS,
                                *fixtures.SECOND_FIXTURES,
                                *fixtures.BALCONY_HYDRANT,
                                *mep.SECOND_ELEMENTS,
                                *electrical.SECOND_ELEMENTS, *lighting_second.SECOND_LIGHTING, *mirrors.SECOND_MIRRORS,
                                *placeables.SECOND_PLACEABLES,
                                *window_coverings.SECOND_WINDOW_COVERINGS,
                                *plant_room.PLANT_ROOM_PLACEABLES, *plant_room.PLANT_ROOM_BACKING,
                                *plant_room.PLANT_ROOM_HEAT,
                                *plant_reservoir.PLANT_RESERVOIR_PLACED,
                                *bedroom_wardrobes.BEDROOM_WARDROBES,
                                *bath1_storage.BATH1_STORAGE,
                                *lamps.SECOND_LAMPS,
                                *second_deck.SECOND_ELEMENTS, *study_gallery.SECOND_ELEMENTS,
                                *study_landing.SECOND_ELEMENTS,
                                *millwork.SECOND_SHELVES,
                                *millwork_vanities.SECOND_VANITY_SHELVES,
                                *countertops.SECOND_COUNTERTOPS,
                                *countertops.PLANT_STOOLS,
                                *window_stools.SECOND_WINDOW_STOOLS,
                                *backing.SECOND_BACKING,
                                *backing_wet.SECOND_WET_BACKING,
                                *towel_accessories.SECOND_TOWEL_ACCESSORIES,
                                *backing_towel_accessories.SECOND_TOWEL_BACKING,
                                *bath_accessories.SECOND_BATH_ACCESSORIES,
                                *backing_bath_accessories.SECOND_TP_BACKING,
                                *braced_walls.SECOND_BRACED_WALLS,
                                *plate_ties.SECOND_PLATE_TIES, *smart_home.SECOND_ELEMENTS])
    .with_elements("attic", [*_attic_flankers,
                             *attic.ELEMENTS, *study_gallery.ATTIC_ELEMENTS, *study_landing.ATTIC_ELEMENTS, *attic_studio.ATTIC_ELEMENTS,
                             *fixtures.ATTIC_FIXTURES, *lamps.ATTIC_LAMPS,
                             *roof_trim.ATTIC_ELEMENTS,
                             *mep.ATTIC_ELEMENTS, *electrical.ATTIC_ELEMENTS,
                             *roof_wind_clamps.HOUSE_ROOF_WIND_CLAMPS,
                              *solar.ATTIC_ELEMENTS, *lighting_attic.ATTIC_LIGHTING, *mirrors.ATTIC_MIRRORS,
                             *electrical_attic.NEC_FILL_ATTIC, *electrical_stair_ext.STAIR_ATTIC, *electrical_grounding.PV_GROUNDING,
                             *placeables.ATTIC_PLACEABLES,
                             *window_coverings.ATTIC_WINDOW_COVERINGS,
                             *study_bridge.STUDY_BRIDGE,
                             *millwork.ATTIC_SHELVES,
                             *countertops.ATTIC_COUNTERTOPS,
                             *millwork_vanities.ATTIC_VANITY_SHELVES,
                             *backing.ATTIC_BACKING,
                             *backing_wet.ATTIC_WET_BACKING,
                             *towel_accessories.ATTIC_TOWEL_ACCESSORIES,
                             *backing_towel_accessories.ATTIC_TOWEL_BACKING,
                             *bath_accessories.ATTIC_BATH_ACCESSORIES])
    # --- garage ----------------------------------------------------------------------------
    .with_elements("g-foundation", [*foundations.GARAGE_STEM_NODES,
                                    *foundations.GARAGE_STEM_WALLS,
                                    *foundations.GARAGE_FOOTINGS,
                                    foundations.GARAGE_HYDRANT_DRYWELL])
    .with_elements("garage", [*garage.ELEMENTS, *foundations.GARAGE_ELEMENTS,
                              *backing.GARAGE_BACKING,
                              *electrical.GARAGE_ELEMENTS, *electrical_grounding.GARAGE_GROUNDING,
                              *fixtures.GARAGE_FIXTURES,
                              *lighting_garage.GARAGE_LIGHTING,
                              *placeables.GARAGE_PLACEABLES,
                              *wind_clamps.GARAGE_WALL_WIND_CLAMPS,
                              *wind_clamps.GARAGE_ROOF_WIND_CLAMPS,
                              *braced_walls.GARAGE_BRACED_WALLS,
                              *braced_walls.GARAGE_BRACED_CONNECTORS, *smart_home.GARAGE_ELEMENTS,
                              *attic_access.ATTIC_ACCESS])
    .with_elements("g-deck", [*mep.GARAGE_DECK_ELEMENTS])
    # --- court (sunken garden / porch / balcony) --------------------------------------------
    .with_elements("court-low", [*sunken_garden.BASEMENT_ELEMENTS,
                                 *sunken_garden_drainage.BASEMENT_ELEMENTS,
                                 *court_daybed.COURT_DAYBED, *porch_stair_anchors.PORCH_STAIR_ANCHORS, *court_ladder.COURT_LADDER])
    .with_elements("court-main", [*sunken_garden.MAIN_ELEMENTS, *porch_guards.MAIN_ELEMENTS])
    .with_elements("court-upper", [*sunken_garden.SECOND_ELEMENTS])
    # --- entry (north bridge) --------------------------------------------------------------
    #
    # What this buys at the seam, for free: `W-BW-SCREEN`/`-SKIRT` and
    # `SB-BW-BAND` now sit in one cell with the screen that supports
    # them, so a sheet can draw the entry whole. And the `params/breezeway.py:279` workaround —
    # keep the screen off the house's braced-wall lines by the storey it is filed on — is
    # satisfied BY THE MODEL rather than by the filing.
    # `GARAGE_STOREY_ELEMENTS` is the screen panel, its skirt and their four nodes — the list
    # is `[]` at line 288 and `.extend()`ed twice further down the module, so read it at
    # import time, not at its assignment.
    .with_elements("entry-low", [*breezeway.GARAGE_STOREY_ELEMENTS])
    .with_elements("entry", [*breezeway.MAIN_ELEMENTS, *entry_band_brace.ELEMENTS,
                             *smart_home.ENTRY_ELEMENTS])
    # --- yard (sitework) -------------------------------------------------------------------
    .with_elements("yard-grade", [*hp1_north_pad.MAIN_ELEMENTS,
                                  *landscape_gardens.MAIN_ELEMENTS, *landscape.APPLES,
                                  *landscape.SITE_FURNITURE,
                                  *landscape_walk.MAIN_ELEMENTS, *driveway.MAIN_ELEMENTS])
    .with_elements("yard-low", [*raised_garden.BASEMENT_ELEMENTS])
)
