# haus: editable
# One owner-stock oak infill between the study door's east casing leg and the fixed
# bookcase, in the casing's plane on W-A-SN's study face. notes/study_bookcase_bridge.md.

from typehaus import Furniture, FurnitureType
from typehaus.model import inch, pt

INFILL_WIDTH = inch(13.75)
BOARD_THICKNESS = inch(0.75)
INFILL_HEIGHT = inch(60)

# Envelope: x=255 5/8..269 3/8", y=105..105.75" (the finish face; paint takes no depth, over the
# 1/2" board); butts CASING-D-A-STUDY-R's east leg in its plane. 13 3/4" since the door
# narrowed to a 32" RO and moved west (2026-11-01; 6 1/2" before).
INFILL_POSITION = pt(inch(262.5), inch(105.375))

INFILL_SOURCE = """Owner-stock 4/4 oak dressed to 3/4 in.; match the oak-trim casing finish.
Infill 13 3/4 x 60 x 3/4 in. on W-A-SN's study face, butted to the east casing leg in its plane.
Fasten to partition backing and glue/biscuit to the leg; scribe the east edge to the filler.
Cut list and fabrication/install allowance: notes/study_bookcase_bridge.md."""

INFILL = FurnitureType(
    tag="FT-A-STUDY-BRIDGE-FRONT", name='Study oak casing infill, 13 3/4 x 60 x 3/4"',
    footprint=(INFILL_WIDTH, BOARD_THICKNESS), height=INFILL_HEIGHT,
    storage=False, work_surface=False, plan_symbol="closet-board",
    wood_material_ref="oak-trim", source=INFILL_SOURCE,
)

# A low box screwed to the landing plate: it keeps feet west of x=275", where the ceiling is 78
# 1/2" over the platform. Scribed to the column, it runs to the north wall.
CURB = FurnitureType(
    tag="FT-A-STUDY-CURB", name='Spiral landing curb box, 30 x 2 x 8", painted poplar',
    footprint=(inch(30), inch(2)), height=inch(8),
    storage=False, work_surface=False, plan_symbol="closet-board",
    source="Site-built box, fixed to the platform plate; notes/study_void.md.",
)

STUDY_BRIDGE_TYPES = (INFILL, CURB)

# SX3RBRDG02..04 (the former returns and cap) are retired; never reuse them.
STUDY_BRIDGE = [
    Furniture(uid="SX3RBRDG01", tag="FURN-A-STUDY-BRIDGE-FRONT",
              type_ref="FT-A-STUDY-BRIDGE-FRONT", room="RM-A-STUDY",
              position=INFILL_POSITION),
]
