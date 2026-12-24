"""Starter house manifest — assembles the Project from the editable modules.

This file is NOT ``# haus: editable``: it is the plain-Python assembler that wires the
declarative modules together. The engine reads ``format_version``/``requires_engine``
from here via the dialect path (AST, no import) before ever executing it (#31).
"""

from __future__ import annotations

import uuid

from typehaus import Building, Library, PlanModel, Project, Storey, ft, inch, u_us
from typehaus.library import (
    DT_EXT_OVERHEAD108,
    GARAGE_ASSEMBLIES,
    TREX_ENHANCE_BASICS_PRODUCT,
    ALL_DUCT_PRODUCT_TYPES,
    ALL_ELECTRICAL_DEVICE_TYPES,
    CHAISE_NAMMARO,
    NAMMARO_CHAISE_PRODUCT,
    PLANT_MATERIALS,
    PLANT_TYPES,
    RAILING_EXT_STEEL_HANDRAIL_KIT,
    STANDARD_DOOR_TYPES,
    STARTER_FURNITURE_PRODUCTS,
    STARTER_FURNITURE_TYPES,
    WINDOW_TYPES_16_INCH_MODULE,
    WINDOW_WELL_PRODUCTS,
)
from typehaus.library.transitions import GENERIC_TRANSITIONS

from plan import (assemblies, attic_access, braced_walls, circuits, ducts, ducts_erv, electrical,
                  electrical_service, electrical_upper, exhaust, exterior, gas, grounding_types,
                  furnace_vent, handrail_types, kitchen, kitchen_types, lighting_types, lineset, mep, mep_equipment, mep_types, millwork, placeables, plumbing, roof,
                  siding_selection, site, supply, views)
from plan import basement_types, court, earthwork, landscape, window_wells
from plan.storeys import basement, garage, garage_foundation, main, upper

format_version = 1
requires_engine = ">=0.1,<0.2"

# Generated once by `haus new`; retained in source forever.
PROJECT_UUID = uuid.UUID("6f6e0000-0000-4000-8000-000000000001")

# The house's window is Andersen 100 Series Low-E, U-0.28 / SHGC 0.28 (notes/sources_makers.md),
# not the library's generic U-0.25: the energy reads use the product's numbers (p0_reads §9b).
# Its guide's casement table (9045491 p.21) prints the 2640's clear opening, the WT-3048's.
_CLEAR = {"WT-3048": {"net_clear_width": inch(21.6875), "net_clear_height": inch(41.8125)}}
_WINDOW_TYPES = tuple(
    t if t.tag.endswith("-HP") else t.model_copy(
        update={"u_factor": u_us(0.28), "shgc": 0.28, **_CLEAR.get(t.tag, {})})
    for t in WINDOW_TYPES_16_INCH_MODULE)

_library = Library(
    materials=(*siding_selection.with_selected_siding(assemblies.MATERIALS),
               *mep_types.VANITY_MATERIALS, *kitchen_types.KITCHEN_MATERIALS,
               *PLANT_MATERIALS),
    assemblies=(*assemblies.ASSEMBLIES, mep_types.HP_PAD, mep_types.HP_STAND,
                *exterior.ASSEMBLIES, *GARAGE_ASSEMBLIES),
    construction_rules=tuple(assemblies.CONSTRUCTION_RULES),
    # The exterior swing door takes its sill envelope from plan/exterior.py; D-108's copy is
    # the R302.5.1 garage door: a 1 3/4" insulated steel leaf on a closer.
    door_types=(*(t.model_copy(update={"doorway": exterior.EXT_SWING_DOORWAY})
                  if t.tag == "DT-EXT-SWING36" else t for t in STANDARD_DOOR_TYPES),
                *(t.model_copy(update={"tag": "DT-EXT-SWING36-GAR", "doorway": exterior.EXT_SWING_DOORWAY,
                                       "core": "solid", "self_closing": True})
                  for t in STANDARD_DOOR_TYPES if t.tag == "DT-EXT-SWING36"),
                DT_EXT_OVERHEAD108),
    window_types=_WINDOW_TYPES,
    railing_types=(RAILING_EXT_STEEL_HANDRAIL_KIT, *handrail_types.RAILING_TYPES),
    electrical_device_types=(*ALL_ELECTRICAL_DEVICE_TYPES, *circuits.PANEL_TYPES,
                             *lighting_types.LUMINAIRE_TYPES, *lighting_types.DEVICE_TYPES, *kitchen_types.KITCHEN_DEVICE_TYPES,
                             *grounding_types.GROUNDING_DEVICE_TYPES),
    furniture_types=(*STARTER_FURNITURE_TYPES, *lighting_types.MIRROR_TYPES,
                     basement_types.STEP_UNIT, CHAISE_NAMMARO,
                     *kitchen_types.KITCHEN_FURNITURE_TYPES),
    products=(*STARTER_FURNITURE_PRODUCTS, *handrail_types.HANDRAIL_PRODUCTS, NAMMARO_CHAISE_PRODUCT, TREX_ENHANCE_BASICS_PRODUCT,
              *grounding_types.GROUNDING_PRODUCTS, *ducts.DUCT_PRODUCTS, *lineset.LINESET_PRODUCTS,
              *attic_access.ATTIC_HATCH_PRODUCTS, *WINDOW_WELL_PRODUCTS, basement_types.GRAB_BAR,
              *siding_selection.SIDING_PRODUCTS, *mep_types.VANITY_PRODUCTS,
              *lighting_types.LIGHTING_PRODUCTS, *kitchen_types.KITCHEN_PRODUCTS),
    fixture_types=mep_types.FIXTURE_TYPES,
    appliance_types=mep_types.APPLIANCE_TYPES,
    equipment_types=mep_types.EQUIPMENT_TYPES,
    register_types=mep_types.REGISTER_TYPES,
    duct_product_types=(*ALL_DUCT_PRODUCT_TYPES, *ducts.DUCT_PRODUCT_TYPES),
    # Illustrative planting: counted in the takeoff, never priced (plan/landscape.py).
    plant_types=PLANT_TYPES,
    circuits=tuple(circuits.CIRCUITS),
    # Opt-in: every junction between library assemblies, starred where a permit set needs it.
    transitions=GENERIC_TRANSITIONS,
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

# Lane switches for the two-storey re-route (decision 167): each MEP lane turns its own on
# once its module builds against the new shell. Delete the switches when all are on.
PLUMBING_ON = True   # mep (sump, radon, riser, deck holes), plumbing, supply, gas
AIR_ON = True         # mep_equipment, ducts, exhaust, lineset
ELECTRICAL_ON = True  # electrical, electrical_upper, electrical_service, circuits
STRUCTURE_ON = True   # braced_walls, millwork, views


def _on(flag: bool, *lists: list) -> list:
    return [item for items in lists for item in items] if flag else []


PLAN = (
    PlanModel(project=_project, library=_library, storeys=_storeys)
    .with_elements(
        "basement",
        [*basement.NODES, *basement.WALLS, *basement.FOOTINGS,
         *garage_foundation.NODES, *garage_foundation.WALLS, *garage_foundation.FOOTINGS, *earthwork.EXCAVATION, *basement.BEDDINGS, *basement.SLABS,
         *basement.OPENINGS, *court.COURT, *window_wells.WINDOW_WELL_STANDARD,
         *basement.STAIRS, *basement.RAILINGS, *basement.ROOMS, *basement.ALARMS,
         *placeables.BASEMENT_PLACEABLES,
         *_on(PLUMBING_ON, mep.SUMP, mep.SUMP_DISCHARGE, mep.RISER, plumbing.DRAINS_BASEMENT,
              plumbing.SLEEVES_BASEMENT, plumbing.CLEANOUTS_BASEMENT, supply.PIPE_INSULATION,
              supply.SLEEVES_SUPPLY, supply.SUPPLY_BASEMENT, supply.SUPPLY_UPPER,
              supply.SUPPLY_DEVICES_BASEMENT, supply.SUPPLY_DEVICES_MAIN,
              supply.SUPPLY_DEVICES_UPPER, gas.GAS_BASEMENT, gas.GAS_DEVICES_BASEMENT,
              mep.SLEEVES_LAUNDRY, mep.CONDENSATE_BASEMENT),
         *_on(AIR_ON, mep_equipment.BASEMENT_EQUIPMENT, mep_equipment.PIPES, ducts.DUCT_STANDARD,
              ducts.DUCTS_BASEMENT, ducts_erv.ERV_DUCTS, lineset.LINESET_STANDARD,
              lineset.LINESETS_BASEMENT, furnace_vent.FURNACE_VENT_BASEMENT),
         *_on(ELECTRICAL_ON, electrical.BASEMENT_DEVICES, electrical_service.GROUNDING)],
    )
    .with_elements(
        "main",
        [*main.NODES, *main.WALLS, *main.OPENINGS, *main.ROOMS, *main.FLOOR,
         *main.FLOOR_OPENINGS, *main.BEAMS, *main.STAIRS, *main.RAILINGS,
         *main.ALARMS, *placeables.MAIN_PLACEABLES, *kitchen.KITCHEN, *exterior.SLABS, *exterior.STAIRS,
         *court.COURT_STAIRS, *court.COURT_RAILS, *court.COURT_WALK, *court.COURT_SECTIONS,
         *landscape.RAIN_GARDENS, *landscape.FRONT_PLANTS, *landscape.BACK_PLANTS,
         *landscape.DOOR_SHRUBS, *landscape.COURT_SHRUBS,
         *_on(PLUMBING_ON, mep.DECK_HOLES_MAIN, plumbing.DRAINS_MAIN, plumbing.VENTS_MAIN,
              plumbing.CLEANOUTS_MAIN, mep.LAUNDRY_MAIN, mep.CLEANOUTS_LAUNDRY, mep.VENT_LAUNDRY,
              supply.HOSE_BIBS_MAIN, supply.HOSE_BIB_SEALS_MAIN, supply.HOSE_BIB_BACKING_MAIN),
         *_on(AIR_ON, mep_equipment.MAIN_EQUIPMENT, mep_equipment.DUCTS, exhaust.EXHAUST_MAIN,
              exhaust.HOODS_MAIN, ducts.REGISTERS_MAIN, ducts.STACK_HOLES_MAIN,
              ducts_erv.ERV_REGISTERS_MAIN, ducts_erv.ERV_HOLES_MAIN),
         *_on(ELECTRICAL_ON, electrical.MAIN_DEVICES, electrical.MOUNTS,
              electrical_service.SERVICE_DEVICES),
         *_on(STRUCTURE_ON, views.DETAIL_SLICES, millwork.TRIM, braced_walls.MAIN_BRACED_WALLS)],
    )
    .with_elements(
        "garage",
        [*garage.NODES, *garage.WALLS, *garage.OPENINGS, *garage.ROOMS, *garage.SLABS,
         *garage.ROOFS, *garage.DOWNSPOUTS, *garage.ALARMS,
         *_on(ELECTRICAL_ON, garage.DEVICES), *exterior.SLABS_GARAGE, *exterior.STAIRS_GARAGE,
         *_on(STRUCTURE_ON, braced_walls.GARAGE_BRACED_WALLS)],
    )
    .with_elements(
        "upper",
        [*upper.NODES, *upper.WALLS, *upper.OPENINGS, *upper.ROOMS, *upper.FLOOR,
         *upper.FLOOR_OPENINGS, *upper.BEAMS, *upper.ALARMS, *placeables.UPPER_PLACEABLES,
         *roof.ROOFS, *roof.ROOFS_DORMER, *roof.DORMERS, *roof.ROOFING, *exterior.DOWNSPOUTS,
         *attic_access.ATTIC_ACCESS,
         *_on(PLUMBING_ON, mep.FAN_BOX, mep.DECK_HOLES_UPPER, plumbing.VENT_STACK,
              plumbing.DRAINS_UPPER, plumbing.VENTS_UPPER),
         *_on(AIR_ON, ducts.REGISTERS_UPPER, exhaust.EXHAUST_UPPER, exhaust.HOODS_UPPER,
              ducts.STACK_HOLES_UPPER, ducts_erv.ERV_REGISTERS_UPPER, ducts_erv.ERV_HOLES_UPPER),
         *_on(ELECTRICAL_ON, electrical_upper.UPPER_DEVICES),
         *_on(STRUCTURE_ON, braced_walls.UPPER_BRACED_WALLS)],
    )
)
