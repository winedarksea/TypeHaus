# haus: editable
# The basement escape window's well (decision 191): a sunken patio cast with the basement. Its
# walls stand free at the top, so they are read off Minn. R. 1309.0404 Table R404.1.1(6), whose
# backfill is measured to a slab poured tight to them (notes/starter_basis.md 18); the court
# itself is plan/court.py. For the covered block well with a ladder instead, use the library's
# BLOCK_WELL_STANDARD.

from typehaus import WindowWellStandard, inch
from typehaus.library import CAST_WELL_ROW_10

WINDOW_WELL_STANDARD = [
    WindowWellStandard(uid="XX8T0FG092", tag="WINDOW-WELL-STANDARD", rows=(CAST_WELL_ROW_10,),
                       default="cast_concrete", floor_below_sill=inch(11),
                       source="IRC R310.2.3 (9 sf, 36 in.), R310.2.3.1 (steps over 44 in.), R310.2.3.2 (drainage); Minn. R. 1309.0404 Table R404.1.1(6)"),
]
