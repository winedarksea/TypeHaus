# haus: editable
# The basement's over-dig (decision 171): 24" working space past the drain column, laid back
# 1:1 (OSHA 1926 Subpart P App. B, Type B, presumed until a soils report). The garage's frost
# strips step down to bear under this cut face. Under its slab the whole refill is clean stone
# inside the frost walls: earth stops at 8" under a slab (R506.2.1), and clay there settles.
from typehaus import BackfillZone, Excavation, SideSlope, SoilFactor
from typehaus.model import ft, inch, pt

EXCAVATION = [
    Excavation(uid="1VKK29HBME", tag="EX-HOUSE", hosts=("FB-B-S", "FB-B-E", "FB-B-N", "FB-B-W"),
               working_space=inch(24),
               side_slope=SideSlope(h_per_v=1.0, basis="OSHA 29 CFR 1926 Subpart P App. B, Type B soil: 1:1; presumed, confirm with a soils report"),
               swell=SoilFactor(fraction=0.25, source="Caterpillar Performance Handbook, swell factors: common earth ~25%; presumed"),
               shrink=SoilFactor(fraction=0.10, source="Peurifoy, Construction Planning, Equipment and Methods, bank-to-compacted shrinkage for common earth ~10%; presumed"),
               cap_thickness=inch(12), cap_material="native clay, low-permeability cap",
               lift=inch(8),
               backfill_zones=(
                   BackfillZone(
                       outline=(pt(ft(36), ft(4)), pt(ft(60), ft(4)), pt(ft(60), ft(26)), pt(ft(36), ft(26))),
                       material="capillary-break-stone", lift=inch(8), granular=True,
                       basis="#57 clean stone under SL-G-FLOOR, dig floor to slab base, each 8 in. lift seated with a vibratory plate; past R506.2.1's 24 in. the building official approves it"),
               )),
]
