"""House panel stations and seam crowns, derived from the authored assembly."""
import math

from params.cladding import HOUSE_EW_OUTBOARD_IN, HOUSE_NS_OUTBOARD_IN
from plan.assemblies.envelope_roofs import ROOF as HOUSE_ROOF
from plan.assemblies.board_batten import EXT_2X6_BOARD_BATTEN
from typehaus import inch
from typehaus.quantities import M_PER_IN
from typehaus.authoring import eave_deck_z_m, panel_stations

PITCH = 6 / 12
PANEL_PITCH_IN = 16.0
RIDGE_IN = 18 * 12.0
PLATE_TOP_IN = 20 * 12 + 3.75
STRUCTURE = next(layer for layer in HOUSE_ROOF.layers if layer.function.value == 'structure')
STRUCTURE_INDEX = HOUSE_ROOF.layers.index(STRUCTURE)
ABOVE_DECK = HOUSE_ROOF.layers[STRUCTURE_INDEX + 1:]
ROOFING = next(layer for layer in ABOVE_DECK if layer.name == 'roofing')
ROOFING_BASE_IN = sum(layer.thickness.inches for layer in ABOVE_DECK[:ABOVE_DECK.index(ROOFING)])
ROOFING_TOP_IN = ROOFING_BASE_IN + ROOFING.thickness.inches
# The roof footprint is the cladding face. The deck is anchored at the birdsmouth heel, the
# rafter plate's outer face 1/2" in from the house line (storeys/attic.py's
# face("plate-ext", inch(0.5))), by the engine's own formula (decision #109).
EAVE_X_IN = -HOUSE_EW_OUTBOARD_IN
PLATE_OUTER_FACE_IN = 0.5
EAVE_DECK_IN = eave_deck_z_m(
    inch(PLATE_TOP_IN).meters, inch(PLATE_OUTER_FACE_IN - EAVE_X_IN).meters,
    STRUCTURE.thickness.meters, PITCH) / M_PER_IN
# Roof metal laps the outer furring face by .6 inch, independent of the profile height.
RAKE_CLADDING_IN = next(layer.thickness.inches for layer in EXT_2X6_BOARD_BATTEN.layers
                       if layer.function.value == 'cladding')
RAKE_METAL_OUTBOARD_IN = HOUSE_NS_OUTBOARD_IN - RAKE_CLADDING_IN + .6
# The engine's own register off the roofing rectangle's rakes, datum on the ridge midpoint.
SEAM_STATIONS_IN = panel_stations(-RAKE_METAL_OUTBOARD_IN, 36 * 12 + RAKE_METAL_OUTBOARD_IN,
                                  PANEL_PITCH_IN, RIDGE_IN)


def seam_top_inches(x_inches):
    return (EAVE_DECK_IN + (RIDGE_IN - abs(x_inches - RIDGE_IN) - EAVE_X_IN) * PITCH
            + ROOFING_TOP_IN * math.hypot(1, PITCH))


def clamp_columns_inches(start, width, end_inset=6.0):
    candidates = [station for station in SEAM_STATIONS_IN
                  if start + end_inset <= station <= start + width - end_inset]
    if len(candidates) < 2:
        raise ValueError('PV module has fewer than two seams inside its clamp zone')
    return candidates[0], candidates[-1]
