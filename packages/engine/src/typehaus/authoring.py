"""The geometry a house's ``plan/`` and ``params/`` files may read back from the engine.

A house imports these names from here, never from ``typehaus.resolve`` (a lint holds it), so a
resolver can be refactored without breaking a house. Add a name when a house needs it.
"""

from typehaus.hardware.catalog import AllowableLoads, StructuralHardware
from typehaus.hardware.connector_dimensions import (
    COLUMN_BASE_DIMENSIONS,
    SHEET_THICKNESS_IN,
    STEEL_GAUGE_THICKNESS_IN,
)
from typehaus.hardware.hanger_dimensions import LUS_DIMENSIONS, HangerDimensions
from typehaus.joints.wall_top import block_station_offsets
from typehaus.model.ids import derived_uid
from typehaus.model.trim_profile import TrimProfile
from typehaus.resolve.accessories import seam_clamp_half_length_m
from typehaus.resolve.framing.profiles import cross_section, post_outline
from typehaus.resolve.metal_skin_profiles import SHEET_24_GA_M
from typehaus.resolve.rafter_seat import eave_deck_z_m
from typehaus.resolve.railings.fascia_layout import fascia_stations
from typehaus.resolve.railings.frame import railing_post_stations
from typehaus.resolve.railings.guard_line import offset_path
from typehaus.resolve.roof_image_ii_eave import LAP_GAP_M, EaveStack
from typehaus.resolve.roof_panel_skin import panel_stations

__all__ = [
    "COLUMN_BASE_DIMENSIONS",
    "LAP_GAP_M",
    "LUS_DIMENSIONS",
    "SHEET_24_GA_M",
    "SHEET_THICKNESS_IN",
    "STEEL_GAUGE_THICKNESS_IN",
    "AllowableLoads",
    "EaveStack",
    "HangerDimensions",
    "StructuralHardware",
    "TrimProfile",
    "block_station_offsets",
    "cross_section",
    "derived_uid",
    "eave_deck_z_m",
    "fascia_stations",
    "offset_path",
    "panel_stations",
    "post_outline",
    "railing_post_stations",
    "seam_clamp_half_length_m",
]
