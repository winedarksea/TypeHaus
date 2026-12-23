"""Prairie Bungalow: a small one-storey slab house that sets no print options."""
from __future__ import annotations

import uuid

from typehaus import Building, Circuit, Library, PlanModel, Project, Storey, ft, inch
from typehaus import library as lib
from typehaus.library.electrical import panel_type
from typehaus.library.hvac_equipment import HEAT_PUMP_TYPES
from typehaus.library.hvac_gas import GAS_EQUIPMENT_TYPES
from typehaus.library.lighting import LUMINAIRE_CLASSES
from typehaus.library.transitions import GENERIC_TRANSITIONS

from plan import electrical, main, placed, roof, site

format_version = 1
requires_engine = ">=0.1,<0.2"

_WALLS = (lib.HOUSE_WALL_2X6_ZIP_VINYL, lib.HOUSE_ROOF_TRUSS_VENTED, lib.INT_2X4_PARTITION,
          lib.INT_2X6_PLUMBING, lib.FOUNDATION_WALL_8_XPS4, lib.SLAB_4_XPS2_POLY10_STONE4,
          lib.FOOTING_STRIP, lib.SLAB_4_POLY10_STONE4)

_CIRCUITS = tuple(
    Circuit(tag=tag, slot=slot, panel_ref="ED-PANEL", breaker_amps=amps, poles=1, afci=True,
            gfci=tag in ("CKT-KITCHEN", "CKT-BATH"),
            description=text)
    for slot, tag, amps, text in (
        (1, "CKT-LIGHTS", 15, "Lighting"), (3, "CKT-RECEPT", 20, "Living receptacles"),
        (5, "CKT-BED", 20, "Bedroom receptacles"), (7, "CKT-KITCHEN", 20, "Kitchen counter"),
        (9, "CKT-BATH", 20, "Bathroom receptacle"), (2, "CKT-ALARMS", 15, "Smoke and CO alarms")))

_library = Library(
    materials=lib.ALL_MATERIALS,
    assemblies=_WALLS,
    door_types=lib.STANDARD_DOOR_TYPES,
    window_types=lib.WINDOW_TYPES_16_INCH_MODULE,
    electrical_device_types=(*(t for t in lib.ALL_ELECTRICAL_DEVICE_TYPES
                               if not t.tag.startswith("ED-T-LT-TRACK")), panel_type("ED-T-PANEL-200A"),
                             *(t for t in LUMINAIRE_CLASSES if not t.tag.startswith("ED-T-LT-TRACK"))),
    fixture_types=lib.STARTER_FIXTURE_TYPES,
    appliance_types=lib.STARTER_APPLIANCE_TYPES,
    equipment_types=(*HEAT_PUMP_TYPES, *GAS_EQUIPMENT_TYPES),
    furniture_types=lib.STARTER_FURNITURE_TYPES,
    products=(*lib.STARTER_FURNITURE_PRODUCTS, lib.TREX_ENHANCE_BASICS_PRODUCT),
    circuits=_CIRCUITS,
    # Only the patterns this house can match (no rim band, no opening in a foundation wall).
    transitions=tuple(t for t in GENERIC_TRANSITIONS if t.tag not in
                      ("TR-GEN-FOUNDATION", "TR-GEN-FOUNDATION-OPENING", "TR-GEN-RIM-BAND")),
)

_project = Project(
    name="Prairie Bungalow",
    project_uuid=uuid.UUID("6f6e0000-0000-4000-8000-0000000000b1"),
    site=site.SITE,
    building=Building(name="Prairie Bungalow"),
    format_version=format_version,
    requires_engine=requires_engine,
)

_storeys = (Storey(uid="STBUNGAAAA", tag="main", elevation=ft(0),
                   default_ceiling_height=inch(97.125)),)

PLAN = PlanModel(project=_project, library=_library, storeys=_storeys).with_elements(
    "main",
    [*main.NODES, *main.WALLS, *main.FOUND_NODES, *main.FOUND_WALLS, *main.FOOTINGS, *main.SLABS,
     *main.OPENINGS, *main.ROOMS, *main.ALARMS, *roof.ROOFS, *roof.ATTIC_ACCESS, *placed.PLACEABLES,
     *electrical.DEVICES],
)
