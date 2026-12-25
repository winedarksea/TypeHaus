"""Take-offs derived from the resolved model: framing, sheet goods, solids, and hardware.

Public surface only — the derivations live in focused sibling modules:

- :mod:`typehaus.takeoff.framing` — the lumber cut list, its rollups, sheet goods, the
  construction-return laps, and the resolved structural solids.
- :mod:`typehaus.takeoff.glazing` — glazing panels by the sheet, their extrusions by the
  lineal foot, and the gasketed fixings that hold them.
- :mod:`typehaus.takeoff.hardware` — the critical connection hardware, with its rules in
  :mod:`typehaus.hardware.config` and its parts in ``library/hardware/``.
- :mod:`typehaus.takeoff.lighting` — the luminaire schedule, its controls, the LED runs
  and their supplies, and the real connected lighting load.
- :mod:`typehaus.takeoff.bom` — every section at once.
"""

from __future__ import annotations

from typehaus.hardware.config import (
    DEFAULT_HARDWARE_TAKEOFF_CONFIG,
    HardwareTakeoffConfig,
)
from typehaus.takeoff.backup_calc import backup_runtime_summary
from typehaus.takeoff.bom import bill_of_materials, house_bill
from typehaus.takeoff.data import data_device_schedule, data_raceway_takeoff, poe_budget
from typehaus.takeoff.edge_trim import edge_trim_takeoff
from typehaus.takeoff.electrical import (
    backup_component_rows,
    backup_equipment,
    conduit_takeoff,
    electrical_device_takeoff,
    panel_schedule,
    service_load_summary,
    solar_takeoff,
)
from typehaus.takeoff.fasteners import exposed_fastener_cladding_screw_rows
from typehaus.takeoff.fireblocking import fireblock_sealant_takeoff
from typehaus.takeoff.framing import (
    _board_feet_per_ft,
    _order_length_ft,
    construction_returns_takeoff,
    framing_bom_by_size,
    framing_takeoff,
    sheet_goods_takeoff,
    structural_solids_takeoff,
)
from typehaus.takeoff.glazing import (
    glazing_fastener_rows,
    glazing_panel_takeoff,
    glazing_trim_takeoff,
)
from typehaus.takeoff.hardware import hardware_takeoff
from typehaus.takeoff.lighting import (
    connected_lighting_va,
    light_run_takeoff,
    lighting_controls,
    luminaire_schedule,
)
from typehaus.takeoff.member_protection import member_protection_takeoff
from typehaus.takeoff.panel_feeders import PanelFeeder, panel_feeders
from typehaus.takeoff.placeables import floor_heat_takeoff, placeables_takeoff
from typehaus.takeoff.railings import railing_takeoff
from typehaus.takeoff.shelving import shelving_takeoff
from typehaus.takeoff.wall_structure import wall_structure_takeoff

__all__ = [
    "PanelFeeder", "panel_feeders",
    "glazing_panel_takeoff", "glazing_trim_takeoff", "glazing_fastener_rows",
    "exposed_fastener_cladding_screw_rows",
    "backup_component_rows", "backup_equipment", "backup_runtime_summary",
    "conduit_takeoff", "electrical_device_takeoff",
    "panel_schedule", "service_load_summary", "solar_takeoff",
    "bill_of_materials",
    "house_bill",
    "construction_returns_takeoff",
    "edge_trim_takeoff",
    "member_protection_takeoff",
    "fireblock_sealant_takeoff",
    "floor_heat_takeoff",
    "framing_bom_by_size",
    "framing_takeoff",
    "hardware_takeoff",
    "luminaire_schedule", "lighting_controls", "light_run_takeoff", "connected_lighting_va",
    "data_device_schedule", "data_raceway_takeoff", "poe_budget",
    "placeables_takeoff",
    "railing_takeoff",
    "shelving_takeoff",
    "sheet_goods_takeoff",
    "structural_solids_takeoff",
    "wall_structure_takeoff",
    "DEFAULT_HARDWARE_TAKEOFF_CONFIG",
    "HardwareTakeoffConfig",
    # Re-exported for the take-off unit tests, which exercise the ordering/board-foot rules.
    "_board_feet_per_ft",
    "_order_length_ft",
]
