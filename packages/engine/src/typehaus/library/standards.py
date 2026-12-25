"""Ready-made house standards, opt-in: a house takes one by listing it among its elements.

A house that lists none has none, and the checks say so. Nothing here claims a maker's rating:
a field one publishes (a vent's free area, a cap's coverage) stays unset until a house reads it.
Edit one with ``model_copy(update={...})``, or write your own. Each carries a minted uid, for a
house holds one of a kind.
"""

from __future__ import annotations

from typehaus.model import RoofingStandard, TrimStandard
from typehaus.quantities import inch

#: Store-bought 1x4 poplar, primed and painted: base and casing the same board, butt-jointed.
#: ``jamb_allowance`` is the shim plus the jamb of the doors bought; ask the supplier.
TRIM_PAINTED_1X4 = TrimStandard(
    uid="8EEKDS86BJ", tag="TRIM-STANDARD", material_ref="poplar-trim-paint",
    thickness=inch(0.75), base_height=inch(3.5), casing_width=inch(3.5),
    reveal=inch(0.1875), jamb_allowance=inch(1), min_leg_width=inch(1.5))

#: An asphalt shingle roof's parts: ice barrier, starter strip, ridge vent and caps, nails,
#: flashing and a galvanized open valley (IRC Table R905.2.8.2, 24 ga over its 26 ga minimum).
ROOFING_ASPHALT_SHINGLE = RoofingStandard(
    uid="KBWMZ9AQ3G", tag="ROOFING-STANDARD", ice_barrier_material="roof-adhered-asphalt-ht",
    starter_strip_material="asphalt-starter-strip", nail_material="roofing-nail-galvanized",
    ridge_vent_material="shingle-ridge-vent", ridge_cap_material="asphalt-ridge-cap",
    ridge_nail_material="ridge-vent-nail-3in",
    flashing_material="aluminum-coil-prefinished",
    valley_lining_material="steel-valley-24ga-prefinished",
    valley_lining_metal="galvanized_steel", valley_lining_thickness_in=0.0239,
    valley_lining_width=inch(24), valley_ice_band_width=inch(36),
    source="IRC R905.2; no maker's instructions read")
