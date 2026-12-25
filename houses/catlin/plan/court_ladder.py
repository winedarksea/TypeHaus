# haus: editable
from typehaus import Furniture, Location, Mount, MountKind, WallAttachment
from typehaus.model import deg, inch

# The sunken garden's way out for D-B-SUNKEN (owner, 2026-12-13; the porch hatch and the
# guard gate are both retired): a fixed ladder on W-SG-E2's court face, south of the porch.
# Court floor to wall top is 109 7/16", over R310.3.2.1's 44". The climber steps off to the
# side over E2 onto the raised terrace (PB-TER-E, 0'-0"), open ground and the route's yard;
# the terrace is crossed only to escape (params/raised_garden.py).
# Centre y = -12'-6" is 178" north of W-SG-E2's south node (y -27'-4"): rails y -13'-4 1/2" to
# -11'-7 1/2", clear of the E1/E2 joint (-11'-0") and of PT-SG-BF3 on E1's top. The body hangs
# on the finish face. Oracle: notes/court_escape_ladder.md.
COURT_LADDER = [
    Furniture(uid="HDAN6KPMYC", tag="LAD-SG-ESCAPE", type_ref="FT-COURT-LADDER-WLA6SS",
              location=Location(attachment=WallAttachment(
                  wall_ref="W-SG-E2", face="left", distance_from_start=inch(178),
                  rotation_offset=deg(180))),
              mount=Mount(kind=MountKind.WALL, elevation=inch(0))),
]
