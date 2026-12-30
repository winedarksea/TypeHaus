# haus: editable
# Stair-landing guide-light duplexes (T6525-W, 12" above the deck) and the two exterior
# in-use receptacles. Owner decisions 2026-10-27, notes/workshop_receptacles.md.
#
# Elevations are storey-relative: landing deck top + 12". ST-B2M's decks sit at 51 1/16"
# (east, lower landing) and 58 3/8" (west, upper landing) over the basement slab; ST-M2S's
# level landing is 61 1/4" over the main floor. ED-M-STAIR-RC2 is the exception (below).

from typehaus import DeviceKind, ElectricalDevice, Mount, MountKind, deg, inch
from typehaus.model import Location, WallAttachment

STAIR_BASEMENT = [
    # W-B-N2 runs east to west from x=18'-0": 28" is x=15'-8 1/2", the lower (east) landing.
    ElectricalDevice(uid="EWK9TNBGRH", tag="ED-B-STAIR-RC1", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-GUIDE", circuit="CKT-RC-BSMT", room="RM-B-STAIR",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(63)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-N2", face="left", distance_from_start=inch(28),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
]

STAIR_MAIN = [
    # ST-B2M's upper (west) landing, in the framed wall above the pour (owner, 2026-12-29): a
    # flush box, no conduit, 57 1/2" over that deck. 70" is x=12'-2", beside the stud at 12'-0".
    ElectricalDevice(uid="AVTBXKVZWX", tag="ED-M-STAIR-RC2", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-GUIDE", circuit="CKT-RC-MAIN",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(6.5)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-N2", face="left", distance_from_start=inch(70),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    # ST-M2S's level landing; 42" is x=14'-6".
    ElectricalDevice(uid="9BNPRT11G5", tag="ED-M-STAIR-RC1", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-GUIDE", circuit="CKT-RC-MAIN",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(73.2)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-N2", face="left", distance_from_start=inch(42),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
]

STAIR_ATTIC = [
    # Standard duplex on the study wall beside the attic stair; retained at 12" AFF.
    ElectricalDevice(uid="PNBZMKXZCC", tag="ED-A-STAIR-RC1", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-15", circuit="CKT-RC-ATTIC",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(12)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-A-C1", face="right", distance_from_start=inch(60),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
]

# No room=: an exterior placeable names none (the wet-location checks rely on it).
EXTERIOR_MAIN = [
    # Front: north face of W-M-N2 on the entry bridge side of D-M-ENTRY. 22 1/2" up puts the
    # box's mid-line in the 24" girt course; the BBD75 flat is its centre (#155: no block).
    ElectricalDevice(uid="1XK99YN2KR", tag="ED-M-FRONT-RC1", kind=DeviceKind.RECEPTACLE_GFCI,
                     type_ref="ED-T-LEV-GFCI-WR", circuit="CKT-RC-MAIN",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(22.5)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-N2", face="right", distance_from_start=inch(18),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # Rear: south face of W-M-S2 between D-M-PORCH and WIN-M-LIV-S2, x=24'-6", on the flat's
    # centre and the same girt course as the front one (#155).
    ElectricalDevice(uid="7QVNCGSY39", tag="ED-M-REAR-RC1", kind=DeviceKind.RECEPTACLE_GFCI,
                     type_ref="ED-T-LEV-GFCI-WR", circuit="CKT-RC-MAIN",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(22.5)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-S2", face="right", distance_from_start=inch(78),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
]
