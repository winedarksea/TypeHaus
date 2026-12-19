"""Starter house manifest — assembles the Project from editable modules + params/.

This file is NOT ``# haus: editable``: it is the plain-Python assembler that wires the
declarative modules together. The engine reads ``format_version``/``requires_engine``
from here via the dialect path (AST, no import) before ever executing it (#31).
"""

from __future__ import annotations

import uuid

from typehaus import Building, Library, PlanModel, Project, Storey, ft, inch
from typehaus.library import (
    TREX_ENHANCE_BASICS_PRODUCT,
    ALL_DUCT_PRODUCT_TYPES,
    ALL_ELECTRICAL_DEVICE_TYPES,
    STANDARD_DOOR_TYPES,
    STARTER_FURNITURE_PRODUCTS,
    STARTER_FURNITURE_TYPES,
    WINDOW_TYPES_16_INCH_MODULE,
)
from typehaus.library.transitions import GENERIC_TRANSITIONS

from plan import (assemblies, braced_walls, circuits, ducts, electrical, electrical_service,
                  electrical_upper, exhaust, gas, grounding_types, lineset, mep, mep_equipment,
                  mep_types, millwork, placeables, plumbing, roof, site, supply, views)
from plan.storeys import basement, main, upper

format_version = 1
requires_engine = ">=0.1,<0.2"

# Generated once by `haus new`; retained in source forever.
PROJECT_UUID = uuid.UUID("6f6e0000-0000-4000-8000-000000000001")

_library = Library(
    materials=tuple(assemblies.MATERIALS),
    assemblies=(*assemblies.ASSEMBLIES, mep_types.HP_PAD),
    construction_rules=tuple(assemblies.CONSTRUCTION_RULES),
    door_types=STANDARD_DOOR_TYPES,
    window_types=WINDOW_TYPES_16_INCH_MODULE,
    electrical_device_types=(*ALL_ELECTRICAL_DEVICE_TYPES, *circuits.PANEL_TYPES,
                             *grounding_types.GROUNDING_DEVICE_TYPES),
    furniture_types=tuple(STARTER_FURNITURE_TYPES),
    products=(*STARTER_FURNITURE_PRODUCTS, TREX_ENHANCE_BASICS_PRODUCT,
              *grounding_types.GROUNDING_PRODUCTS, *ducts.DUCT_PRODUCTS, *lineset.LINESET_PRODUCTS),
    fixture_types=mep_types.FIXTURE_TYPES,
    appliance_types=mep_types.APPLIANCE_TYPES,
    equipment_types=mep_types.EQUIPMENT_TYPES,
    register_types=mep_types.REGISTER_TYPES,
    duct_product_types=ALL_DUCT_PRODUCT_TYPES,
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
           default_ceiling_height=inch(96.75)),
)

PLAN = (
    PlanModel(project=_project, library=_library, storeys=_storeys)
    .with_elements(
        "basement",
        [*basement.NODES, *basement.WALLS, *basement.FOOTINGS, *basement.BEDDINGS, *basement.SLABS,
         *basement.OPENINGS, *basement.WELLS,
         *basement.STAIRS, *basement.RAILINGS, *basement.ROOMS, *basement.ALARMS,
         *mep.SUMP, *mep.SUMP_DISCHARGE, *mep.RISER,
         *electrical.BASEMENT_DEVICES, *mep_equipment.BASEMENT_EQUIPMENT, *mep_equipment.PIPES,
         *electrical_service.GROUNDING, *plumbing.DRAINS_BASEMENT, *plumbing.SLEEVES_BASEMENT,
         *plumbing.CLEANOUTS_BASEMENT, *supply.PIPE_INSULATION, *supply.SLEEVES_SUPPLY,
         *supply.SUPPLY_BASEMENT, *supply.SUPPLY_DEVICES_BASEMENT, *supply.SUPPLY_DEVICES_MAIN,
         *supply.SUPPLY_DEVICES_UPPER, *gas.GAS_BASEMENT, *gas.GAS_DEVICES_BASEMENT,
         *ducts.DUCT_STANDARD, *ducts.DUCTS_BASEMENT,
         *lineset.LINESET_STANDARD, *lineset.LINESETS_BASEMENT],
    )
    .with_elements(
        "main",
        [*main.NODES, *main.WALLS, *main.OPENINGS, *main.ROOMS, *main.FLOOR,
         *main.FLOOR_OPENINGS, *mep.DECK_HOLES_MAIN, *main.BEAMS, *main.STAIRS, *main.RAILINGS,
         *main.ALARMS, *electrical.MAIN_DEVICES, *electrical.MOUNTS, *views.DETAIL_SLICES,
         *placeables.MAIN_PLACEABLES,
         *millwork.TRIM, *mep_equipment.MAIN_EQUIPMENT, *mep_equipment.DUCTS,
         *exhaust.EXHAUST_MAIN, *exhaust.HOODS_MAIN,
         *electrical_service.SERVICE_DEVICES, *braced_walls.MAIN_BRACED_WALLS,
         *plumbing.DRAINS_MAIN, *plumbing.VENTS_MAIN, *plumbing.CLEANOUTS_MAIN,
         *plumbing.DECK_HOLES_MAIN, *supply.HOSE_BIBS_MAIN, *supply.HOSE_BIB_SEALS_MAIN,
         *supply.HOSE_BIB_BACKING_MAIN, *ducts.REGISTERS_MAIN, *ducts.STACK_HOLES_MAIN],
    )
    .with_elements(
        "upper",
        [*upper.NODES, *upper.WALLS, *upper.OPENINGS, *upper.ROOMS, *upper.FLOOR,
         *upper.FLOOR_OPENINGS, *upper.BEAMS, *upper.ALARMS, *electrical_upper.UPPER_DEVICES,
         *placeables.UPPER_PLACEABLES, *roof.ROOFS, *roof.DORMERS, *roof.BEAMS, *roof.POSTS,
         *roof.ROOFING, *braced_walls.UPPER_BRACED_WALLS, *mep.FAN_BOX, *mep.DECK_HOLES_UPPER,
         *plumbing.VENT_STACK, *plumbing.DRAINS_UPPER, *plumbing.VENTS_UPPER,
         *ducts.REGISTERS_UPPER, *exhaust.EXHAUST_UPPER, *exhaust.HOODS_UPPER,
         *ducts.STACK_HOLES_UPPER],
    )
)
