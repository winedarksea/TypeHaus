# haus: editable
# The basement escape well's standard (decision 172): dry-stacked garden-wall block on a #57
# pad, 12" of washed stone under the floor, the rim at least 2" over the finished grade at the
# house wall, a ladder (50" deep, over R310.2.3.1's 44"), and a clear polycarbonate cover that
# lifts off from inside, at 1:10 so its high edge lands on concrete, under the siding. No pipe into the footing tile (it runs to the sealed radon sump SM-RADON):
# the bed drains by a stone column down the wall face to the footing. Fabric on soil sides only.

from typehaus import WindowWellStandard, inch
from typehaus.library import WINDOW_WELL_LADDER, WINDOW_WELL_ROWS
from typehaus.model import WellCoverRow

WINDOW_WELL_STANDARD = [
    WindowWellStandard(uid="XX8T0FG092", tag="WINDOW-WELL-STANDARD", rows=WINDOW_WELL_ROWS, default="segmental_block",
                       rim_above_grade=inch(2), floor_below_sill=inch(4), bed_depth=inch(12),
                       side_clearance=inch(6), cover=WellCoverRow(product_ref="PROD-WELL-COVER", slope=0.1, releasable_from_inside=True,
                                          source="R310.4: releasable or removable from inside without a key, tool or special knowledge"),
                       ladder=WINDOW_WELL_LADDER,
                       fabric_material_ref="geotextile-separation",
                       source="IRC R310.2.3 (9 sf, 36 in.), R310.2.3.1 (ladder over 44 in.), R310.2.3.2 (drainage), R310.4 (cover)"),
]
