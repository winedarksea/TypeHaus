"""Starter house manifest — assembles the Project from the editable modules.

This file is NOT ``# haus: editable``: it is the plain-Python assembler that wires the
declarative modules together. The engine reads ``format_version``/``requires_engine``
from here via the dialect path (AST, no import) before ever executing it (#31).
"""

from __future__ import annotations

import uuid

from typehaus import Building, Library, PlanModel, Project, Storey, ft, inch
from typehaus.source.parameter_overrides import parameter
from typehaus.library import (
    DT_EXT_OVERHEAD108,
    GARAGE_ASSEMBLIES,
    TREX_ENHANCE_BASICS_PRODUCT,
    ALL_DUCT_PRODUCT_TYPES,
    ALL_ELECTRICAL_DEVICE_TYPES,
    CHAISE_NAMMARO,
    GROUNDING_DEVICE_TYPES,
    GROUNDING_PRODUCTS,
    NAMMARO_CHAISE_PRODUCT,
    PLANT_MATERIALS,
    PLANT_TYPES,
    RAILING_EXT_STEEL_HANDRAIL_KIT,
    STANDARD_DOOR_TYPES,
    STARTER_FURNITURE_PRODUCTS,
    STARTER_FURNITURE_TYPES,
    WINDOW_TYPES_16_INCH_MODULE,
    WINDOW_WELL_PRODUCTS,
    with_updates,
)
from typehaus.library.transitions import GENERIC_TRANSITIONS

from plan import (assemblies, attic_access, braced_walls, circuits, ducts, ducts_erv, electrical,
                  electrical_service, electrical_upper, exhaust, exterior, gas,
                  furnace_vent, handrail_types, kitchen, kitchen_types, lighting_types, lineset, mep, mep_equipment, mep_types, millwork, placeables, plumbing, roof,
                  siding_selection, site, supply, views)
from plan import basement_types, court, earthwork, landscape, window_types, window_wells
from plan import finish, finish_types
from plan.storeys import basement, garage, garage_foundation, main, upper

format_version = 1
requires_engine = ">=0.1,<0.2"

# variants.toml `finished-basement`: rooms only; every service stays as authored.
_FINISHED = parameter("finished_basement", False)

# Generated once by `haus new`; retained in source forever.
PROJECT_UUID = uuid.UUID("6f6e0000-0000-4000-8000-000000000001")

# plan/window_types.py replaces the library presets of the same tag; the rest stay generic.
_HOUSE_WINDOWS = {t.tag for t in window_types.WINDOW_TYPES}
_WINDOW_TYPES = (*window_types.WINDOW_TYPES,
                 *(t for t in WINDOW_TYPES_16_INCH_MODULE if t.tag not in _HOUSE_WINDOWS))

# D-108's garage face: a 1 1/4" square casing over the gypsum's edge. A 2" one would run 5/8"
# into the bottom chord of the truss that stands against the board, 1 3/8" over the opening.
GARAGE_SWING_DOORWAY = exterior.EXT_SWING_DOORWAY.model_copy(update={
    "exterior_installation": exterior.EXT_SWING_DOORWAY.exterior_installation.model_copy(
        update={"casing_width": inch(1.25)})})

_library = Library(
    materials=(*siding_selection.with_selected_siding(assemblies.MATERIALS),
               *mep_types.VANITY_MATERIALS, *kitchen_types.KITCHEN_MATERIALS,
               *PLANT_MATERIALS),
    assemblies=(*assemblies.ASSEMBLIES, mep_types.HP_PAD, mep_types.HP_STAND,
                *exterior.ASSEMBLIES, *GARAGE_ASSEMBLIES),
    construction_rules=tuple(assemblies.CONSTRUCTION_RULES),
    # The exterior swing door takes its sill envelope from plan/exterior.py; D-108's copy is
    # the R302.5.1 garage door: a 1 3/4" insulated steel leaf on a closer.
    door_types=(*with_updates(STANDARD_DOOR_TYPES, {
                    "DT-EXT-SWING36": {"doorway": exterior.EXT_SWING_DOORWAY}}),
                *(t.model_copy(update={"tag": "DT-EXT-SWING36-GAR", "doorway": GARAGE_SWING_DOORWAY,
                                       "core": "solid", "self_closing": True})
                  for t in STANDARD_DOOR_TYPES if t.tag == "DT-EXT-SWING36"),
                DT_EXT_OVERHEAD108,
                *(finish_types.DOOR_TYPES if _FINISHED else ())),
    window_types=_WINDOW_TYPES,
    railing_types=(RAILING_EXT_STEEL_HANDRAIL_KIT, *handrail_types.RAILING_TYPES),
    electrical_device_types=(*ALL_ELECTRICAL_DEVICE_TYPES, *circuits.PANEL_TYPES,
                             *lighting_types.LUMINAIRE_TYPES, *lighting_types.DEVICE_TYPES, *kitchen_types.KITCHEN_DEVICE_TYPES,
                             *GROUNDING_DEVICE_TYPES),
    furniture_types=(*STARTER_FURNITURE_TYPES, *lighting_types.MIRROR_TYPES,
                     basement_types.STEP_UNIT, basement_types.PLATFORM_BED_QUEEN, CHAISE_NAMMARO,
                     *kitchen_types.KITCHEN_FURNITURE_TYPES,
                     *(finish_types.FURNITURE_TYPES if _FINISHED else ())),
    products=(*STARTER_FURNITURE_PRODUCTS, *handrail_types.HANDRAIL_PRODUCTS, NAMMARO_CHAISE_PRODUCT, TREX_ENHANCE_BASICS_PRODUCT,
              *GROUNDING_PRODUCTS, *ducts.DUCT_PRODUCTS, *lineset.LINESET_PRODUCTS,
              *attic_access.ATTIC_HATCH_PRODUCTS, *WINDOW_WELL_PRODUCTS, *window_types.WINDOW_PRODUCTS, basement_types.GRAB_BAR,
              *siding_selection.SIDING_PRODUCTS, *mep_types.VANITY_PRODUCTS, mep_types.HP_STAND_PRODUCT,
              *lighting_types.LIGHTING_PRODUCTS, *kitchen_types.KITCHEN_PRODUCTS),
    fixture_types=(*mep_types.FIXTURE_TYPES, *(finish_types.FIXTURE_TYPES if _FINISHED else ())),
    appliance_types=mep_types.APPLIANCE_TYPES,
    equipment_types=mep_types.EQUIPMENT_TYPES,
    register_types=(*mep_types.REGISTER_TYPES, *(finish_types.REGISTER_TYPES if _FINISHED else ())),
    duct_product_types=(*ALL_DUCT_PRODUCT_TYPES, *ducts.DUCT_PRODUCT_TYPES),
    # Illustrative planting: counted in the takeoff, never priced (plan/landscape.py).
    plant_types=PLANT_TYPES,
    circuits=tuple(circuits.CIRCUITS),
    # Opt-in: every junction between library assemblies, starred where a permit set needs it.
    transitions=(*assemblies.TRANSITIONS, *GENERIC_TRANSITIONS),
)

_project = Project(
    name="Type:Haus Starter",
    project_uuid=PROJECT_UUID,
    site=site.SITE,
    building=Building(name="Starter House"),
    format_version=format_version,
    requires_engine=requires_engine,
)

# Datums are the top of each deck's joists. Main to upper is 8'-1 7/8" of wall (92 5/8"
# precut studs, three plates, the 3/4" subfloor) plus 11 7/8" joists: 9'-1 3/4".
_storeys = (
    Storey(tag="basement", elevation=inch(-105.375), default_ceiling_height=inch(93.5)),
    Storey(uid="STMAINAAAA", tag="main", elevation=ft(0),
           default_ceiling_height=inch(97.375)),
    Storey(uid="STUPPRAAAA", tag="upper", elevation=inch(109.75),
           default_ceiling_height=inch(97.875)),
    # The attached garage's datum (decision 171): its frost walls' top, level with the house pour, where
    # its walls bear. One structure with the house (NEC, IRC); drawn with main.
    Storey(tag="garage", level="main", elevation=inch(-13.375),
           default_ceiling_height=inch(97.125)),
)

_basement = [
    *basement.NODES, *basement.WALLS, *basement.FOOTINGS,
    *garage_foundation.NODES, *garage_foundation.WALLS, *garage_foundation.FOOTINGS, *earthwork.EXCAVATION, *basement.BEDDINGS, *basement.SLABS,
    *basement.OPENINGS, *court.COURT, *window_wells.WINDOW_WELL_STANDARD,
    *basement.STAIRS, *basement.RAILINGS, *basement.ROOMS, *basement.ALARMS,
    *placeables.BASEMENT_PLACEABLES,
    *mep.SUMP, *mep.SUMP_DISCHARGE, *mep.RISER, *plumbing.DRAINS_BASEMENT,
    *plumbing.ROUGH_DRAINS_BASEMENT,
    *plumbing.SLEEVES_BASEMENT,
    *plumbing.SLEEVES_ROUGH, *plumbing.CLEANOUTS_ROUGH, *plumbing.PLATE_TIES_ROUGH,
    *plumbing.CLEANOUTS_BASEMENT, *supply.PIPE_INSULATION,
    *supply.SLEEVES_SUPPLY, *supply.SUPPLY_BASEMENT, *supply.SUPPLY_UPPER,
    *supply.SUPPLY_DEVICES_BASEMENT, *supply.SUPPLY_DEVICES_MAIN,
    *supply.SUPPLY_DEVICES_UPPER, *gas.GAS_BASEMENT, *gas.GAS_DEVICES_BASEMENT,
    *mep.SLEEVES_LAUNDRY, *mep.CONDENSATE_BASEMENT,
    *mep_equipment.BASEMENT_EQUIPMENT, *mep_equipment.PIPES, *ducts.DUCT_STANDARD,
    *ducts.DUCTS_BASEMENT, *ducts.REGISTERS_BASEMENT, *ducts_erv.ERV_DUCTS, *lineset.LINESET_STANDARD,
    *lineset.LINESETS_BASEMENT, *furnace_vent.FURNACE_VENT_BASEMENT,
    *electrical.BASEMENT_DEVICES, *electrical_service.GROUNDING,
]
if _FINISHED:
    _basement = finish.finish_basement(_basement)

PLAN = (
    PlanModel(project=_project, library=_library, storeys=_storeys)
    .with_elements("basement", _basement)
    .with_elements(
        "main",
        [*main.NODES, *main.WALLS, *main.OPENINGS, *main.ROOMS, *main.FLOOR,
         *main.FLOOR_OPENINGS, *main.BEAMS, *main.STAIRS, *main.RAILINGS,
         *main.ALARMS, *placeables.MAIN_PLACEABLES, *kitchen.KITCHEN, *exterior.SLABS, *exterior.STAIRS,
         *court.COURT_STAIRS, *court.COURT_RAILS, *court.COURT_WALK, *court.COURT_SECTIONS,
         *landscape.RAIN_GARDENS, *landscape.FRONT_PLANTS, *landscape.BACK_PLANTS,
         *landscape.DOOR_SHRUBS, *landscape.COURT_SHRUBS,
         *mep.DECK_HOLES_MAIN, *plumbing.DRAINS_MAIN, *plumbing.VENTS_MAIN,
         *plumbing.ROUGH_VENTS_MAIN,
         *plumbing.CLEANOUTS_MAIN, *mep.LAUNDRY_MAIN, *mep.CLEANOUTS_LAUNDRY,
         *supply.HOSE_BIBS_MAIN, *supply.HOSE_BIB_SEALS_MAIN, *supply.HOSE_BIB_BACKING_MAIN,
         *mep_equipment.MAIN_EQUIPMENT, *mep_equipment.DUCTS, *exhaust.EXHAUST_MAIN,
         *exhaust.HOODS_MAIN, *ducts.REGISTERS_MAIN, *ducts.STACK_HOLES_MAIN,
         *ducts_erv.ERV_REGISTERS_MAIN, *ducts_erv.ERV_HOLES_MAIN,
         *electrical.MAIN_DEVICES, *electrical.MOUNTS, *electrical_service.SERVICE_DEVICES,
         *views.DETAIL_SLICES, *millwork.TRIM, *braced_walls.MAIN_BRACED_WALLS],
    )
    .with_elements(
        "garage",
        [*garage.NODES, *garage.WALLS, *garage.OPENINGS, *garage.ROOMS, *garage.SLABS,
         *garage.ROOFS, *garage.DOWNSPOUTS, *garage.ALARMS,
         *garage.DEVICES, *exterior.SLABS_GARAGE, *exterior.STAIRS_GARAGE,
         *braced_walls.GARAGE_BRACED_WALLS, *braced_walls.GARAGE_BRACED_CONNECTORS],
    )
    .with_elements(
        "upper",
        [*upper.NODES, *upper.WALLS, *upper.OPENINGS, *upper.ROOMS, *upper.FLOOR,
         *upper.FLOOR_OPENINGS, *upper.BEAMS, *upper.ALARMS, *placeables.UPPER_PLACEABLES,
         *roof.ROOFS, *roof.ROOFS_DORMER, *roof.DORMERS, *roof.ROOFING, *exterior.DOWNSPOUTS,
         *attic_access.ATTIC_ACCESS,
         *mep.FAN_BOX, *mep.DECK_HOLES_UPPER, *plumbing.VENT_STACK, *plumbing.DRAINS_UPPER,
         *plumbing.VENTS_UPPER,
         *ducts.REGISTERS_UPPER, *exhaust.EXHAUST_UPPER, *exhaust.HOODS_UPPER,
         *ducts.STACK_HOLES_UPPER, *ducts_erv.ERV_REGISTERS_UPPER, *ducts_erv.ERV_HOLES_UPPER,
         *electrical_upper.UPPER_DEVICES,
         *braced_walls.UPPER_BRACED_WALLS],
    )
)
