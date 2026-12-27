"""The hardware section of the bill of materials.

One entry point that runs every hardware derivation against the resolved model and returns
BOM rows in a single shape. Nothing here knows a house: the counts come from the resolved
framing, assemblies, construction returns, junctions, and modeled connectors, and the rules
that turn geometry into quantities live in
:class:`~typehaus.hardware.config.HardwareTakeoffConfig`.
"""

from __future__ import annotations

from typehaus.hardware.config import (
    DEFAULT_HARDWARE_TAKEOFF_CONFIG,
    HardwareTakeoffConfig,
)
from typehaus.resolve.model import ResolvedModel
from typehaus.takeoff.anchors import anchorage_rows
from typehaus.takeoff.connector_fasteners import connector_fastener_rows
from typehaus.takeoff.diaphragm_attachments import diaphragm_attachment_rows
from typehaus.takeoff.doors import door_hardware_rows
from typehaus.takeoff.fasteners import (
    exposed_fastener_cladding_screw_rows,
    exterior_insulation_screw_rows,
)
from typehaus.takeoff.glazing import glazing_fastener_rows
from typehaus.takeoff.hangers import joist_hanger_rows, ridge_tie_strap_rows
from typehaus.takeoff.panel_fasteners import concealed_panel_screw_rows
from typehaus.takeoff.partition_fasteners import partition_deflection_screw_rows
from typehaus.takeoff.ply_fasteners import ply_fastener_rows
from typehaus.takeoff.sheathing_nails import sheathing_nail_rows
from typehaus.takeoff.site_bolts import site_bolt_rows, tension_rod_rows
from typehaus.takeoff.slat_braces import slat_brace_rows
from typehaus.takeoff.snow_retention import snow_retention_rows
from typehaus.takeoff.stair_ledgers import stair_ledger_rows
from typehaus.takeoff.stair_spacers import stair_spacer_screw_rows
from typehaus.takeoff.strap_braces import strap_brace_rows
from typehaus.takeoff.suspension_anchors import suspension_anchor_rows
from typehaus.takeoff.treated_framing_fasteners import treated_framing_fastener_rows
from typehaus.takeoff.trim_fasteners import trim_fastener_rows
from typehaus.takeoff.uplift import uplift_rows
from typehaus.takeoff.window_fasteners import window_fastener_rows


def hardware_takeoff(model: ResolvedModel,
                     config: HardwareTakeoffConfig = DEFAULT_HARDWARE_TAKEOFF_CONFIG,
                     wall_top: str = "") -> list:
    """Every critical hardware line item, derived from the resolved model.

    Rows share one schema (see
    :func:`~typehaus.takeoff.hardware_row.hardware_row`): what the part is, how many,
    the purchase unit, and the ``basis`` rule that produced the count.
    """
    rows = [
        *exterior_insulation_screw_rows(model, config.exterior_insulation_fasteners),
        *exposed_fastener_cladding_screw_rows(model, config.exposed_fastener_cladding),
        *concealed_panel_screw_rows(model),
        *partition_deflection_screw_rows(model, config.partition_deflection),
        *joist_hanger_rows(model, config.hanger_detection),
        *ridge_tie_strap_rows(model, config.hanger_detection),
        *stair_spacer_screw_rows(model),
        *stair_ledger_rows(model),
        *uplift_rows(model, config.uplift, config.gable_end_ties, wall_top),
        *anchorage_rows(model, config),
        *snow_retention_rows(model),
        *strap_brace_rows(model, config.wall_ties),
        *slat_brace_rows(model),
        *diaphragm_attachment_rows(model),
        *glazing_fastener_rows(model),
        *door_hardware_rows(model),
        *suspension_anchor_rows(model),
    ]
    # Decisions #105/#147: every authored fastening schedule, counted.
    return [
        *rows,
        *connector_fastener_rows(rows, model.plan),
        *site_bolt_rows(model),
        *tension_rod_rows(model),
        *treated_framing_fastener_rows(model, config.treated_framing),
        *ply_fastener_rows(model),
        *sheathing_nail_rows(model),
        *trim_fastener_rows(model),
        *window_fastener_rows(model),
    ]
