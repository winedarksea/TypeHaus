# haus: editable
from typehaus import RoofingStandard
from typehaus.model import inch

# The garage's eave baffle (owner, 2026-12-24): Brentwood AccuVent ACBP11739, the Starter's, one
# a bay for trusses 24" o.c. Its 1 1/2" channel is 1.58" plumb at 4:12, so 2 3/8" of the 3.94"
# heel is left for fill. The ice barrier is the roof's own full-deck membrane.
GARAGE_ROOFING = [
    RoofingStandard(uid="8P9NKQW0FP", tag="ROOFING-STANDARD",
                    ice_barrier_material="roof-adhered-asphalt-ht",
                    baffle_nfa_in2_per_bay=25.7,
                    baffle_material="attic-vent-baffle",
                    baffle_air_gap=inch(1.5),
                    baffles_per_bay=1,
                    # The house eave's (notes/box_gutter_sizing.md section 5).
                    gutter_hanger="aluminium hidden hanger, 316 screw, 12 in. o.c."),
]
