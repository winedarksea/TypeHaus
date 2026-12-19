# haus: editable
# Local exhaust to outdoors (R303.3, M1501.1, M1503.1) and the hood on every outdoor duct end.
#
# Bath 1 exhausts through the ERV (a floor grille, ducts.py): no rim-band hood under the
# dormer windows clears IMC 501.3.1's 3 ft. Bath 2: its fan sits under the dormer's flat
# ceiling and blows up and out through the dormer's front gable, 3 ft over WIN-203's head.
# The range hood's 7 in. smooth metal duct rises in the wall cabinet into FS-UPPER's
# 400-416 bay and out the rim, 3 ft clear of WIN-105. Each run carries the R-3.3 + V the
# 1322 table asks for within 3 ft of the envelope; Bath 2's crosses the dormer's unheated
# attic and takes the R-8 wrap.
# Hoods: each body's base is its Mount.elevation; the duct end lands inside it.

from typehaus import (
    DuctRun,
    DuctSystem,
    Equipment,
    EquipmentKind,
    Mount,
    MountKind,
    deg,
    inch,
    pt,
)
from typehaus.model import Location, WallAttachment

SLIM_WRAP = "1 1/8 in. R-4.2 wrap, vapour-sealed"
WRAP = "2 1/4 in. R-8 wrap, vapour-sealed"

EXHAUST_MAIN = [
    DuctRun(uid="TT9YGQJ680", system=DuctSystem.EXHAUST, tag="DU-M-RANGE-EXH", diameter=inch(7),
            material="galvanized", insulation=SLIM_WRAP, design_cfm=260.0,
            path=(pt(inch(409.625), inch(14.75)), pt(inch(409.625), inch(14.75)), pt(inch(409.625), inch(-4))),
            elevations=(inch(72), inch(103), inch(103))),
]

EXHAUST_UPPER = [
    DuctRun(uid="KWFYG1TRE3", system=DuctSystem.EXHAUST, tag="DU-U-BATH2-EXH", diameter=inch(4),
            material="galvanized", insulation=WRAP, design_cfm=80.0,
            path=(pt(inch(248), inch(40)), pt(inch(248), inch(40)), pt(inch(248), inch(-4))),
            elevations=(inch(101), inch(106), inch(106))),
]

HOODS_MAIN = [
    Equipment(uid="C2D4X8NTHW", tag="EQ-M-HOOD-ERV-OA", kind=EquipmentKind.DUCT_MANIFOLD, type_ref="EQ-T-HOOD-INTAKE",
              footprint=(inch(10), inch(10)), mount=Mount(kind=MountKind.WALL, elevation=inch(12)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-103M", face="right", distance_from_start=inch(24),
                  normal_gap=inch(0), rotation_offset=deg(0)))),
    Equipment(uid="81SQ9FJB63", tag="EQ-M-HOOD-ERV-EA", kind=EquipmentKind.DUCT_MANIFOLD, type_ref="EQ-T-HOOD-EXHAUST",
              footprint=(inch(10), inch(10)), mount=Mount(kind=MountKind.WALL, elevation=inch(-10.375)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-101", face="right", distance_from_start=inch(128),
                  normal_gap=inch(0), rotation_offset=deg(0)))),
    Equipment(uid="QNAB21XE38", tag="EQ-M-HOOD-DRYER", kind=EquipmentKind.DUCT_MANIFOLD, type_ref="EQ-T-HOOD-DRYER",
              footprint=(inch(10), inch(10)), mount=Mount(kind=MountKind.WALL, elevation=inch(7)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-101", face="right", distance_from_start=inch(136),
                  normal_gap=inch(0), rotation_offset=deg(0)))),
    Equipment(uid="HZGXWZMH4W", tag="EQ-M-HOOD-RANGE", kind=EquipmentKind.DUCT_MANIFOLD, type_ref="EQ-T-HOOD-EXHAUST",
              footprint=(inch(10), inch(10)), mount=Mount(kind=MountKind.WALL, elevation=inch(98)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-101E", face="right", distance_from_start=inch(113.625),
                  normal_gap=inch(0), rotation_offset=deg(0)))),
]

HOODS_UPPER = [
    Equipment(uid="9XAHK29H87", tag="EQ-U-HOOD-BATH2", kind=EquipmentKind.DUCT_MANIFOLD, type_ref="EQ-T-HOOD-EXHAUST",
              footprint=(inch(10), inch(10)), mount=Mount(kind=MountKind.WALL, elevation=inch(101)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-DM-F", face="right", distance_from_start=inch(16.75),
                  normal_gap=inch(0), rotation_offset=deg(0)))),
]
