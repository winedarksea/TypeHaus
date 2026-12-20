# haus: editable
# Local exhaust to outdoors (R303.3, M1501.1, M1503.1) and the hood on every outdoor duct end.
#
# The three baths exhaust through the ERV (ducts_erv.py), continuously, so no bath fan. The
# range hood's 3 1/4 x 10 smooth metal duct leaves its rear outlet straight out W-102's
# 272-288 bay to a capped hood, 3 ft clear of every operable opening. It carries the R-4.2 +
# V the 1322 table asks for within 3 ft of the envelope.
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

EXHAUST_MAIN = [
    # Straight out the hood's 3 1/4 x 10 rear outlet, through W-102's 272-288 stud bay.
    DuctRun(uid="TT9YGQJ680", system=DuctSystem.EXHAUST, tag="DU-M-RANGE-EXH", width=inch(10),
            depth=inch(3.25), material="galvanized", insulation=SLIM_WRAP, design_cfm=250.0,
            path=(pt(inch(424), inch(280)), pt(inch(438), inch(280))),
            elevations=(inch(68.5), inch(68.5))),
]

EXHAUST_UPPER = []

HOODS_MAIN = [
    # The ERV's intake: the linen closet's north wall, 41" over grade (>= 36" for snow).
    Equipment(uid="C2D4X8NTHW", tag="EQ-M-HOOD-ERV-OA", kind=EquipmentKind.DUCT_MANIFOLD, type_ref="EQ-T-HOOD-INTAKE",
              footprint=(inch(10), inch(10)), mount=Mount(kind=MountKind.WALL, elevation=inch(12)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-103", face="right", distance_from_start=inch(28),
                  normal_gap=inch(0), rotation_offset=deg(0)))),
    # The ERV's discharge, on the north rim band at x=2', 10'-8" from the intake.
    Equipment(uid="81SQ9FJB63", tag="EQ-M-HOOD-ERV-EA", kind=EquipmentKind.DUCT_MANIFOLD, type_ref="EQ-T-HOOD-EXHAUST",
              footprint=(inch(10), inch(10)), mount=Mount(kind=MountKind.WALL, elevation=inch(-11)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-103W", face="right", distance_from_start=inch(112),
                  normal_gap=inch(0), rotation_offset=deg(0)))),
    Equipment(uid="QNAB21XE38", tag="EQ-M-HOOD-DRYER", kind=EquipmentKind.DUCT_MANIFOLD, type_ref="EQ-T-HOOD-DRYER",
              footprint=(inch(10), inch(10)), mount=Mount(kind=MountKind.WALL, elevation=inch(7)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-101", face="right", distance_from_start=inch(88),
                  normal_gap=inch(0), rotation_offset=deg(0)))),
    Equipment(uid="HZGXWZMH4W", tag="EQ-M-HOOD-RANGE", kind=EquipmentKind.DUCT_MANIFOLD, type_ref="EQ-T-HOOD-EXHAUST",
              footprint=(inch(10), inch(10)), mount=Mount(kind=MountKind.WALL, elevation=inch(63.5)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-102", face="right", distance_from_start=inch(280),
                  normal_gap=inch(0), rotation_offset=deg(0)))),
]

HOODS_UPPER = []
