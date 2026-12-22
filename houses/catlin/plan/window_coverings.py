# haus: editable
# Curtain tracks and cellular shades (2026-10-29). Types in plan/window_covering_types.py;
# the seal rule, clearances and products in notes/window_coverings.md.
#
# Every closed curtain edge ends against a wall: in a room corner, in a VIDGA end-closing
# curve back to the wall, or at a centre overlap. Ceiling runs seal the top. Envelopes are
# the CLOSED curtain from a 1/2" floor kiss (Mount.elevation is off the room's finished
# floor) to the ceiling, 6" deep with the back on the finish face (y/x 6.51"); the rail
# runs 3" off the wall. The ceiling runs screw into a joist: FS-S-EAST's
# extra line at y 9 1/2", and FS-S-WEST's trusses crossing the bedroom run at 16".
#
# Shades are inside mount at the opening (the FURN-M-LIV-BLIND-* idiom): sill AFF and the
# window's centre station.

from typehaus import Furniture, Location, Mount, MountKind, WallAttachment
from typehaus.model import deg, inch, pt

MAIN_WINDOW_COVERINGS = [
    # Living south, WIN-M-LIV-S2/-S1: x 301" (end-closing curve) to 425 1/4" (SE corner).
    Furniture(uid="BZJF36KH8Q", tag="FURN-M-LIV-TRACK-S", type_ref="FT-CURTAIN-TRACK-LIV-S", room="RM-M-LIVING",
              position=pt(inch(363.125), inch(9.5625)), rotation=deg(180),
              mount=Mount(kind=MountKind.CEILING, elevation=inch(0.5))),
    # D-M-PORCH (2026-12-21): the leaves swing in, so D-S-BALCONY's raised shade replaces the
    # curtain track. Stack 84 3/4"-89 3/4" AFF: over the ~80 1/2" leaves, under
    # EQ-M-HP2-LIVING's 90". Outside mount on the 11/16" casing face; its brackets land over
    # the header (preferences.toml).
    Furniture(uid="TXC7JQJME5", tag="FURN-M-LIV-SHADE-PORCH", type_ref="FT-CELLULAR-SHADE-6696-CORDLESS",
              room="RM-M-LIVING",
              mount=Mount(kind=MountKind.WALL, elevation=inch(84.75)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-M-S2", face="left", distance_from_start=inch(40),
                  normal_gap=inch(0.6875), rotation_offset=deg(-180)))),
    # Bedroom west, WIN-M-BED-W1/-W2: SW corner to NW corner.
    Furniture(uid="SR87WAPT5T", tag="FURN-M-BED-TRACK-W", type_ref="FT-CURTAIN-TRACK-BED-W", room="RM-M-BED",
              position=pt(inch(9.5625), inch(80.125)), rotation=deg(90),
              mount=Mount(kind=MountKind.CEILING, elevation=inch(0.5))),
    # WIN-M-BED-S1/-S2: cordless. S2 has EQ-M-HP2-BED over it; S1 would need an extra truss.
    Furniture(uid="X3SXCVEE19", tag="FURN-M-BED-BLIND-S1", type_ref="FT-CELLULAR-SHADE-3048-CORDLESS",
              room="RM-M-BED",
              mount=Mount(kind=MountKind.WALL, elevation=inch(30.5)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-M-S1", face="left", distance_from_start=inch(48),
                  normal_gap=inch(0), rotation_offset=deg(-180)))),
    Furniture(uid="976HP4VWK0", tag="FURN-M-BED-BLIND-S2", type_ref="FT-CELLULAR-SHADE-3048-CORDLESS",
              room="RM-M-BED",
              mount=Mount(kind=MountKind.WALL, elevation=inch(30.5)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-M-S1", face="left", distance_from_start=inch(176),
                  normal_gap=inch(0), rotation_offset=deg(-180)))),
]

SECOND_WINDOW_COVERINGS = [
    # D-S-BALCONY: one cordless shade on the wall over the casing, drawn raised. The leaves swing
    # in, so it is up whenever the door is used; a curtain would hang in their sweep.
    Furniture(uid="BSS2NFR26K", tag="FURN-S-STUDY-SHADE-BALCONY", type_ref="FT-CELLULAR-SHADE-6696-CORDLESS",
              room="RM-S-STUDY2",
              mount=Mount(kind=MountKind.WALL, elevation=inch(90)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-S-S2", face="left", distance_from_start=inch(40),
                  normal_gap=inch(0), rotation_offset=deg(-180)))),
    # Motorized: WIN-S-STUDY1/-2 (south), WIN-S-STUDY3 (east, 36" sill).
    # RM-S-PLANT (2026-11-12): motorized roller shades inside the Corian reveals, the summer
    # sun control. Closed only with sun on the glass, the room over setpoint and outdoors
    # >= ~60 F; otherwise open, and always open on heating-season nights (notes/window_coverings.md).
    Furniture(uid="QF6JM42JX2", tag="FURN-S-PLANT-SHADE-1", type_ref="FT-ROLLER-SHADE-3048-MOTOR",
              room="RM-S-PLANT",
              mount=Mount(kind=MountKind.WALL, elevation=inch(30.88)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-S-S1", face="left", distance_from_start=inch(48),
                  normal_gap=inch(0), rotation_offset=deg(-180)))),
    Furniture(uid="Q4QSDRF3W9", tag="FURN-S-PLANT-SHADE-2", type_ref="FT-ROLLER-SHADE-3048-MOTOR",
              room="RM-S-PLANT",
              mount=Mount(kind=MountKind.WALL, elevation=inch(30.88)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-S-S1", face="left", distance_from_start=inch(112),
                  normal_gap=inch(0), rotation_offset=deg(-180)))),
    Furniture(uid="626R0XDN4F", tag="FURN-S-PLANT-SHADE-4", type_ref="FT-ROLLER-SHADE-3048-MOTOR",
              room="RM-S-PLANT",
              mount=Mount(kind=MountKind.WALL, elevation=inch(30.88)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-S-S1", face="left", distance_from_start=inch(176),
                  normal_gap=inch(0), rotation_offset=deg(-180)))),
    Furniture(uid="YAZPRPS446", tag="FURN-S-PLANT-SHADE-3", type_ref="FT-ROLLER-SHADE-2754-MOTOR",
              room="RM-S-PLANT",
              mount=Mount(kind=MountKind.WALL, elevation=inch(26.38)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-S-W4", face="left", distance_from_start=inch(60),
                  normal_gap=inch(0), rotation_offset=deg(-180)))),
    Furniture(uid="NM0D2S1S3R", tag="FURN-S-STUDY2-SHADE-S1", type_ref="FT-CELLULAR-SHADE-3048-MOTOR",
              room="RM-S-STUDY2",
              mount=Mount(kind=MountKind.WALL, elevation=inch(30.5)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-S-S2", face="left", distance_from_start=inch(104),
                  normal_gap=inch(0), rotation_offset=deg(-180)))),
    Furniture(uid="QJ8G5PG4YK", tag="FURN-S-STUDY2-SHADE-S2", type_ref="FT-CELLULAR-SHADE-3048-MOTOR",
              room="RM-S-STUDY2",
              mount=Mount(kind=MountKind.WALL, elevation=inch(30.5)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-S-S2", face="left", distance_from_start=inch(168),
                  normal_gap=inch(0), rotation_offset=deg(-180)))),
    Furniture(uid="BZK9V8GDDD", tag="FURN-S-STUDY2-SHADE-E", type_ref="FT-CELLULAR-SHADE-2748-MOTOR",
              room="RM-S-STUDY2",
              mount=Mount(kind=MountKind.WALL, elevation=inch(34.5)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-S-E1", face="left", distance_from_start=inch(48),
                  normal_gap=inch(0), rotation_offset=deg(-180)))),
]

ATTIC_WINDOW_COVERINGS = [
    # WIN-A-S-JUL-E motorized. WIN-A-S3 stays bare: a 14" fixed light over the study void, out of
    # reach, and under a motor's minimum width.
    Furniture(uid="CRS8FD8CFD", tag="FURN-A-STUDY-SHADE-JUL-E", type_ref="FT-CELLULAR-SHADE-2754-MOTOR",
              room="RM-A-STUDY",
              mount=Mount(kind=MountKind.WALL, elevation=inch(30.5)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-A-S3", face="left", distance_from_start=inch(24),
                  normal_gap=inch(0), rotation_offset=deg(-180)))),
]
