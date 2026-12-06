# haus: editable
# Mount.elevation is above FINISHED floor; WallBacking.elevation is above wall framing base.
# Bare hardware; tests reserve an 8.11 x 6 x 5.5 in. loaded envelope and 33.44 in. pivot top.

from typehaus import Furniture, Location, Mount, MountKind, WallAttachment, deg, inch, pt


_HOLDER_BASE = inch(25.33)
_PAD_BASE = inch(23.25)

BASEMENT_BATH_ACCESSORIES = [
    # On FX-B-BATH-LAV's west side, facing the WC; moves with the vanity (FURN-A-STUBATH-TP).
    Furniture(uid="TPBBATH001", tag="FURN-B-BATH-TP", type_ref="FT-MOEN-ALIGN-TP",
              room="RM-B-BATH", host_fixture_ref="FX-B-BATH-LAV",
              position=pt(inch(186.83), inch(112.625)), rotation=deg(-90),
              mount=Mount(kind=MountKind.WALL, elevation=_HOLDER_BASE)),
    Furniture(uid="PF963RXEQF", tag="FURN-B-BATH-TP-PAD", type_ref="FT-TP-CABINET-BACKING-12",
              room="RM-B-BATH", host_fixture_ref="FX-B-BATH-LAV",
              position=pt(inch(189.625), inch(112)), rotation=deg(-90),
              mount=Mount(kind=MountKind.WALL, elevation=_PAD_BASE,
                          recessed_into_host_surface=True)),
]

MAIN_BATH_ACCESSORIES = [
    Furniture(uid="TPMBATH101", tag="FURN-M-BATH1-TP", type_ref="FT-MOEN-ALIGN-TP",
              room="RM-M-BATH1", mount=Mount(kind=MountKind.WALL, elevation=_HOLDER_BASE),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-M-W2", face="left", distance_from_start=inch(19.0),
                  rotation_offset=deg(-180)))),
    Furniture(uid="4APHG6FW5N", tag="FURN-M-BATH2-TP", type_ref="FT-MOEN-ALIGN-TP-CH",
              room="RM-M-BATH2", mount=Mount(kind=MountKind.WALL, elevation=_HOLDER_BASE),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-M-W3", face="left", distance_from_start=inch(41.26),
                  rotation_offset=deg(-180)))),
    # Shared vertical bar (2026-12-06, owner): a pull for rising off the WC and a steady over
    # the tub head deck, NOT ADA side-wall geometry. Bay B of W-M-HS1 (studs x 40/56), clear
    # of the WC's 15" (x 45) and the cabinets (x 48); flanges 33"/57" AFF on BK-M-HS1-GRAB-S
    # and -GRAB-S-V.
    Furniture(uid="JN7XX15R4R", tag="FURN-M-BATH2-GRAB", type_ref="FT-GRAB-24-V-CH",
              room="RM-M-BATH2", mount=Mount(kind=MountKind.WALL, elevation=inch(31.375)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-M-HS1", face="right", distance_from_start=inch(51),
                  rotation_offset=deg(0)))),
]

SECOND_BATH_ACCESSORIES = [
    Furniture(uid="TPSBATH101", tag="FURN-S-BATH1-TP", type_ref="FT-MOEN-ALIGN-TP",
              room="RM-S-BATH1", mount=Mount(kind=MountKind.WALL, elevation=_HOLDER_BASE),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-S-CH-S", face="left", distance_from_start=inch(6),
                  rotation_offset=deg(-180)))),
    # On W-S-STE's WC face (2026-11-28), beside the bowl's front; the lav moved to W-S-C2C.
    # W-S-DC2 was tried: PR-A-COND-HP1 drops through its bay and the bath towel hangs north.
    Furniture(uid="TPSBATH201", tag="FURN-S-SUITEBATH-TP", type_ref="FT-MOEN-ALIGN-TP",
              room="RM-S-SUITEBATH", mount=Mount(kind=MountKind.WALL, elevation=_HOLDER_BASE),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-S-STE", face="right", distance_from_start=inch(26.12),
                  rotation_offset=deg(0)))),
]

ATTIC_BATH_ACCESSORIES = [
    Furniture(uid="TPABATH001", tag="FURN-A-STUBATH-TP", type_ref="FT-MOEN-ALIGN-TP",
              room="RM-A-STUBATH", host_fixture_ref="FX-A-STUBATH-LAV",
              position=pt(inch(150.955), inch(253)), rotation=deg(-90),
              mount=Mount(kind=MountKind.WALL, elevation=_HOLDER_BASE)),
    Furniture(uid="TPABATH002", tag="FURN-A-STUBATH-TP-PAD", type_ref="FT-TP-CABINET-BACKING-12",
              room="RM-A-STUBATH", host_fixture_ref="FX-A-STUBATH-LAV",
              position=pt(inch(153.75), inch(253.625)), rotation=deg(-90),
              mount=Mount(kind=MountKind.WALL, elevation=_PAD_BASE,
                          recessed_into_host_surface=True)),
]
