# haus: editable
from typehaus import Furniture, Location, Mount, MountKind, WallAttachment
from typehaus.model import deg, ft, inch, pt

# The sunken garden's way out for D-B-SUNKEN (owner, 2026-12-06; the side-step gate is
# retired): a fixed aluminium ladder on W-SG-E1's court face UNDER FS-SG-PORCH, climbing
# through FURN-SG-ESCAPE-HATCH in the plank. Court floor to plank is 110 3/8", over
# R310.3.2.1's 44". The climber faces east, opens the spring lid (hinged west, held open),
# steps forward off the top rungs onto the hatch's east frame, through the east-flank
# walk-through and over E1's top to ST-SG-PORCH's head.
# Centre y = -7'-10 7/8" is 37 1/8" north of W-SG-E1's south node (y -11'-0"): the hatch's
# centre line, so the 17" rungs sit in its 23 1/2" N-S clear. The 7" stand-off puts the rung
# line at x 25'-11", 3 3/8" inside the lid's east edge (x 26'-2 3/8"). Brackets stay below
# BM-SG-LDGE's soffit (-11 1/4"). Oracle: notes/court_escape_ladder.md.
COURT_LADDER = [
    Furniture(uid="HDAN6KPMYC", tag="LAD-SG-ESCAPE", type_ref="FT-COURT-LADDER-LAD-AL",
              location=Location(attachment=WallAttachment(
                  wall_ref="W-SG-E1", face="left", distance_from_start=inch(37.125),
                  rotation_offset=deg(180))),
              mount=Mount(kind=MountKind.WALL, elevation=inch(0))),
]

# The lid lies flush in FO-SG-HATCH (params/court_escape.py), its frame on the rough opening:
# x 23'-0"..26'-4 1/2", y -9'-0 3/4"..-6'-9". The front curtain (y -8'-11 1/4") and the
# east flank (x 26'-3") both land on its frame channel, never on the lid. Filed on main
# (datum 0", joist tops); the plank top is +15/16", so the 1/4" lid starts at +11/16".
COURT_HATCH = [
    Furniture(uid="X035EWSVB9", tag="FURN-SG-ESCAPE-HATCH", type_ref="FT-COURT-HATCH-J-AL",
              position=pt(ft(24, 8.25), ft(-7, -10.875)), rotation=deg(0),
              mount=Mount(kind=MountKind.FLOOR, elevation=inch(0.6875))),
]
