"""The geometry a house's ``plan/`` and ``params/`` files may read back from the engine.

A house imports these names from here, never from ``typehaus.resolve`` (a lint holds it), so a
resolver can be refactored without breaking a house. Add a name when a house needs it.
"""

from typehaus.joints.wall_top import block_station_offsets
from typehaus.model.ids import derived_uid
from typehaus.resolve.accessories import seam_clamp_half_length_m
from typehaus.resolve.connector_geometry.bases_caps import (
    COLUMN_BASE_DIMENSIONS,
    STEEL_GAUGE_THICKNESS_IN,
)
from typehaus.resolve.connector_geometry.hangers import LUS_DIMENSIONS, SHEET_THICKNESS_IN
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
    "EaveStack",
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
