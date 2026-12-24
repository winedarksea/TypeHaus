# haus: editable
# Catlin MEP: the straps holding VR-M-STACK's and VR-M-RADON's outdoor legs on W-A-N2. Split
# out of plan/mep_venting.py (2026-11-19) to keep that file near AGENTS.md's 500 lines.

from typehaus import Connector, ConnectorKind, inch, pt

# Each strap fixes INTO WOOD: a girt course or the rake nailer (bottom 252.03" + x/2 on
# W-A-N2). 316 stainless two-hole strap: radon #11 (3.5" OD), vent "4in" (4.5" OD).
#
# * WALL: BBD75 board-and-batten (concealed fastener; 2" battens at x = 12n, 10" flats). Strap
#   and block sit on a flat: vent x 97-107, radon x 1-11. No seam to clamp, so no S-5! ring.
# * BLOCK: laminated cellular PVC (PVC-cemented), 5" off the flat, 5" wide, 1" or more off the
#   battens. Radon pipe centre 6.75" off the flat (5.95" off the crowns; a fan needs 5.35",
#   subp. 5.D). Sealant or butyl at the panel holes under the block.
# * THROUGH-SCREWS: 316 stainless, 6" (5" block + panel + ~1" into the 1 1/2" KDAT). The tip
#   must stay in the girt: 6 1/2" reaches its back face at the vent gap.
# * LOWER STRAPS: a level block on the course. The vent's is on the 24' course, its strap at
#   292.5", over the 4" elbow's hub; the radon's is on the 20' course at 242".
# * TOP STRAPS: a RAKED-TOP block on the rake nailer, top cut 6:12 and held 1/4" under the
#   trim hem (254.70" + x/2), the strap 2.7" under it: vent 302.5", radon 255.75". Two
#   through-screws on a line parallel to the rake, 1" over the nailer bottom, 3" apart.
# * FREE PIPE: 17" over the vent's top strap, 39" over the radon's. Ask the installer whether
#   the radon's 3" PVC wants a brace; the roof edge beside it is 33" below its top.
# * FITTING: the vent's 4" elbow hub top is ~289.5", under its lifted strap. Confirm on the
#   elbow delivered; its exit stays 23'-8" (option (a), DESIGN-LOG).
# * WALL PENETRATIONS and BLOCKS are DERIVED (decision #142, PENETRATION-STANDARD): the WP-VR-*
#   records and the MB-* blocks, billed in [wall_penetrations].
# * PAINT: both exterior PVC legs, exterior water-based latex (Linen White) per IAPMO IS 9 /
#   Charlotte Pipe UV guidance. Never oil-based.
# * FAN, if ever fitted: in-line on rubber couplings just above the radon's elbow, 17'-9" to
#   20'-9". CN-M-RADON-CLAMP1 comes off if the housing needs the room.
VENT_CLAMPS = [
    # The vent leg on 8'-5".
    Connector(uid="CMVC01AAAA", tag="CN-M-VENT-CLAMP1", kind=ConnectorKind.PIPE_STRAP,
              position=pt(inch(101), inch(444.7)), elevation=inch(292.5), size="SS316-STANDOFF-STRAP 4in",
              connects=("VR-M-STACK", "W-A-N2")),
    Connector(uid="CMVC02AAAA", tag="CN-M-VENT-CLAMP2", kind=ConnectorKind.PIPE_STRAP,
              position=pt(inch(101), inch(444.7)), elevation=inch(302.5), size="SS316-STANDOFF-STRAP 4in",
              connects=("VR-M-STACK", "W-A-N2")),
    # The radon leg on 7 1/2".
    Connector(uid="97GJ68XRY2", tag="CN-M-RADON-CLAMP1", kind=ConnectorKind.PIPE_STRAP,
              position=pt(inch(7.5), inch(444.7)), elevation=inch(242), size="SS316-STANDOFF-STRAP #11",
              connects=("VR-M-RADON", "W-A-N2")),
    Connector(uid="ZRBRXDKJVF", tag="CN-M-RADON-CLAMP2", kind=ConnectorKind.PIPE_STRAP,
              position=pt(inch(7.5), inch(444.7)), elevation=inch(255.75), size="SS316-STANDOFF-STRAP #11",
              connects=("VR-M-RADON", "W-A-N2")),
]
