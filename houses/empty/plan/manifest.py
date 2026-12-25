"""Empty house manifest — one storey with no walls yet, for drawing from scratch.

NOT ``# haus: editable``: the plain-Python assembler. The storey is wired here, so
``plan/storeys/main.py`` carries no ``STOREY =`` of its own.
"""

from __future__ import annotations

import uuid

from typehaus import Building, Library, PlanModel, Project, Storey, ft
from typehaus.library import (
    ALL_DOOR_TYPES,
    ALL_DUCT_PRODUCT_TYPES,
    ALL_ELECTRICAL_DEVICE_TYPES,
    ALL_RAILING_TYPES,
    ALL_REGISTER_TYPES,
    ALL_VENTILATION_EQUIPMENT_TYPES,
    GENERIC_CONSTRUCTION_RULES,
    PLANT_MATERIALS,
    PLANT_TYPES,
    RAILING_PRODUCTS,
    SHOWER_ENCLOSED_TYPES,
    STARTER_APPLIANCE_TYPES,
    STARTER_CASEWORK_TYPES,
    STARTER_FIXTURE_TYPES,
    STARTER_FURNITURE_PRODUCTS,
    STARTER_FURNITURE_TYPES,
    TREX_ENHANCE_BASICS_PRODUCT,
    WINDOW_TYPES_16_INCH_MODULE,
    with_house_rows,
)
from typehaus.library.lighting import LUMINAIRE_CLASSES
from typehaus.library.track_lighting import TRACK_LUMINAIRES, TRACK_PRODUCTS
from typehaus.library.transitions import GENERIC_TRANSITIONS

from plan import assemblies, placeables, site
from plan.storeys import main

format_version = 1
requires_engine = ">=0.1,<0.2"

# Generated once by `haus new`; retained in source forever.
PROJECT_UUID = uuid.UUID("6f6e0000-0000-4000-8000-000000000002")

# The library's stock types, for the editor's Place, Door and Window tools. A panelboard is the
# house's own choice: add the one it installs from ``typehaus.library.electrical.PANEL_TYPES``.
# ``GENERIC_TRANSITIONS`` are the joint details between library assemblies. They match by the
# start of a tag, so an exterior wall of the house's own is bound when it is named
# ``HOUSE_WALL_...``; any other name needs rows of its own ahead of them.
_library = Library(
    materials=(*assemblies.MATERIALS, *PLANT_MATERIALS),
    assemblies=tuple(assemblies.ASSEMBLIES),
    construction_rules=GENERIC_CONSTRUCTION_RULES,
    door_types=with_house_rows(ALL_DOOR_TYPES, main.DOOR_TYPES),
    window_types=with_house_rows(WINDOW_TYPES_16_INCH_MODULE, main.WINDOW_TYPES),
    railing_types=ALL_RAILING_TYPES,
    electrical_device_types=(*ALL_ELECTRICAL_DEVICE_TYPES, *LUMINAIRE_CLASSES,
                             *TRACK_LUMINAIRES),
    furniture_types=(*STARTER_FURNITURE_TYPES, *STARTER_CASEWORK_TYPES),
    products=(*STARTER_FURNITURE_PRODUCTS, *RAILING_PRODUCTS, TREX_ENHANCE_BASICS_PRODUCT,
              *TRACK_PRODUCTS),
    fixture_types=(*STARTER_FIXTURE_TYPES, *SHOWER_ENCLOSED_TYPES),
    appliance_types=tuple(STARTER_APPLIANCE_TYPES),
    equipment_types=ALL_VENTILATION_EQUIPMENT_TYPES,
    register_types=ALL_REGISTER_TYPES,
    duct_product_types=ALL_DUCT_PRODUCT_TYPES,
    plant_types=PLANT_TYPES,
    transitions=GENERIC_TRANSITIONS,
)

_project = Project(
    name="Type:Haus Empty",
    project_uuid=PROJECT_UUID,
    site=site.SITE,
    building=Building(name="Empty House"),
    format_version=format_version,
    requires_engine=requires_engine,
)

_storeys = (
    Storey(uid="STMAINAAAA", tag="main", elevation=ft(0), default_ceiling_height=ft(9)),
)

PLAN = PlanModel(project=_project, library=_library, storeys=_storeys).with_elements(
    "main",
    [*assemblies.STANDARDS, *main.NODES, *main.WALLS, *main.OPENINGS, *main.ROOMS, *placeables.MAIN_PLACEABLES],
)
