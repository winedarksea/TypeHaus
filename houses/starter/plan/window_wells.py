# haus: editable
# The basement escape well's standard (decision 172): dry-stacked garden-wall block on a #57
# pad, 12" of washed stone under the floor, the rim 2" over the local grade (3" snaps the
# coursing past 44"), the yard falling away, and a clear sloped polycarbonate cover that lifts
# off from inside. No pipe into the footing tile (it runs to the sealed radon sump SM-RADON):
# the bed drains by a stone column down the wall face to the footing. Fabric on soil sides only.

from typehaus import WindowWellStandard, inch
from typehaus.library import WINDOW_WELL_COVER, WINDOW_WELL_LADDER, WINDOW_WELL_ROWS

WINDOW_WELL_STANDARD = [
    WindowWellStandard(uid="XX8T0FG092", tag="WINDOW-WELL-STANDARD", rows=WINDOW_WELL_ROWS, default="segmental_block",
                       rim_above_grade=inch(2), floor_below_sill=inch(4), bed_depth=inch(12),
                       side_clearance=inch(6), cover=WINDOW_WELL_COVER, ladder=WINDOW_WELL_LADDER,
                       fabric_material_ref="geotextile-separation",
                       source="IRC R310.2.3 (9 sf, 36 in.), R310.2.3.1 (ladder over 44 in.), R310.2.3.2 (drainage), R310.4 (cover)"),
]
