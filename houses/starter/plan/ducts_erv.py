# haus: editable
# The ERV (Broan B160E75RT, its own fans), notes/starter_basis.md §7, §9.
#
# Fresh air: a 6" riser off the ERV into EQ-B-ERV-MAN-SUP, a fabricated 6-port plenum under
# the joists, and one home-run radial per room: 4" to the flex room's floor and up the
# fridge chase (SF-M-PRI-CHASE) to the primary's; 3" up the 2x4 partitions to a high wall
# grille in Child S, the study (both W-120/W-210) and Child N (W-123/W-211N). The 3" pair to
# the south rooms runs x=6'-8"/8'-0", clear of the furnace branches, under BM-MAIN.
# Stale air: one 6" trunk from the laundry's floor grille, east and north round the stair to
# the ERV, with the kitchen's floor pickup (13' from the range), Bath 1's floor grille and
# 3" stacks from Bath 2 (W-143/W-250N) and Bath 3 (W-B-STR-N/W-140E/W-224E) teed in.
# Outdoor legs, R-8 wrapped: the intake hood on the linen closet's north wall, 41" over grade;
# the discharge low along the north wall and up through the rim at x=2', 10'-8" from the intake.
# Elevations are basement-relative: 90" under the joists, 78" under BM-MAIN.

from typehaus import (
    DuctRun,
    DuctSystem,
    Equipment,
    EquipmentKind,
    FloorOpening,
    FloorOpeningPurpose,
    Layer,
    LayerFunction,
    Mount,
    MountKind,
    PlateTie,
    Register,
    deg,
    inch,
    pt,
)
from typehaus.model import Location, WallAttachment

WRAP = "2 1/4 in. R-8 wrap, vapour-sealed"
_SUP = DuctSystem.SUPPLY
_RET = DuctSystem.RETURN
_EXH = DuctSystem.EXHAUST
_TOP = inch(295.125)  # a stack's head behind a grille 80" over the upper floor

ERV_DUCTS = [
    Equipment(uid="4V6SGTBWY0", tag="EQ-B-ERV-MAN-SUP", kind=EquipmentKind.DUCT_MANIFOLD, room="RM-Basement",
              position=pt(inch(150), inch(258)), rotation=deg(90), footprint=(inch(24), inch(8)),
              type_ref="EQ-T-ERV-MANIFOLD-6", mount=Mount(kind=MountKind.CEILING, elevation=inch(85.5))),
    # ---- outdoor legs ---------------------------------------------------------------------
    DuctRun(uid="VRBN80J671", system=DuctSystem.OUTDOOR_AIR, tag="DU-B-ERV-OA", diameter=inch(6),
            material="galvanized", insulation=WRAP, design_cfm=133.0,
            path=(pt(inch(152), inch(318)), pt(inch(152), inch(295)), pt(inch(152), inch(295))),
            elevations=(inch(122.375), inch(122.375), inch(21.5))),
    DuctRun(uid="6C40V8ZR2P", system=_EXH, tag="DU-B-ERV-EA", diameter=inch(6),
            material="galvanized", insulation=WRAP, design_cfm=133.0,
            path=(pt(inch(141), inch(285)), pt(inch(141), inch(296.625)), pt(inch(24), inch(296.625)),
                  pt(inch(24), inch(296.625)), pt(inch(24), inch(318))),
            elevations=(inch(21.5), inch(21.5), inch(21.5), inch(99.375), inch(99.375))),
    # ---- fresh air ------------------------------------------------------------------------
    DuctRun(uid="C36Q7PXNGZ", system=_SUP, tag="DU-B-ERV-SUP", diameter=inch(6),
            material="galvanized", design_cfm=133.0,
            path=(pt(inch(150), inch(283)), pt(inch(150), inch(283)), pt(inch(150), inch(269.5))),
            elevations=(inch(21.5), inch(90), inch(90))),
    DuctRun(uid="3BF154PH4W", tag="DU-B-ERV-FLEX", system=_SUP, diameter=inch(4), material="galvanized", design_cfm=26.0,
            path=(pt(inch(148), inch(264)), pt(inch(56), inch(264)), pt(inch(56), inch(290)),
                  pt(inch(56), inch(290))),
            elevations=(inch(90), inch(90), inch(90), inch(101))),
    DuctRun(uid="FZ6XEW91S1", system=_SUP, tag="DU-B-ERV-CHN", diameter=inch(3), material="galvanized",
            design_cfm=27.0,
            path=(pt(inch(148), inch(259)), pt(inch(136), inch(259)), pt(inch(136), inch(259))),
            elevations=(inch(90), inch(90), _TOP)),
    DuctRun(uid="0YV2894A5F", system=_SUP, tag="DU-B-ERV-STUDY", diameter=inch(3), material="galvanized",
            design_cfm=26.0,
            path=(pt(inch(148), inch(253)), pt(inch(80), inch(253)), pt(inch(80), inch(166)),
                  pt(inch(80), inch(166)), pt(inch(80), inch(146)), pt(inch(80), inch(146)),
                  pt(inch(80), inch(11.25)), pt(inch(136), inch(11.25)), pt(inch(136), inch(11.25))),
            elevations=(inch(90), inch(90), inch(90), inch(78), inch(78), inch(90), inch(90),
                        inch(90), _TOP)),
    DuctRun(uid="RF2XXYTF0X", system=_SUP, tag="DU-B-ERV-CHS", diameter=inch(3), material="galvanized",
            design_cfm=27.0,
            path=(pt(inch(148), inch(248)), pt(inch(96), inch(248)), pt(inch(96), inch(166)),
                  pt(inch(96), inch(166)), pt(inch(96), inch(146)), pt(inch(96), inch(146)),
                  pt(inch(96), inch(60)), pt(inch(136), inch(60)), pt(inch(136), inch(60))),
            elevations=(inch(90), inch(90), inch(90), inch(78), inch(78), inch(90), inch(90),
                        inch(90), _TOP)),
    DuctRun(uid="XG905K8SMV", system=_SUP, tag="DU-B-ERV-PRIMARY", diameter=inch(4), material="galvanized",
            design_cfm=27.0,
            path=(pt(inch(152), inch(250)), pt(inch(152), inch(240)), pt(inch(420), inch(240)),
                  pt(inch(420), inch(250.5)), pt(inch(420), inch(250.5)), pt(inch(420), inch(200)),
                  pt(inch(420), inch(200))),
            elevations=(inch(90), inch(90), inch(90), inch(90), inch(209), inch(209), inch(215))),
    # ---- stale air ------------------------------------------------------------------------
    DuctRun(uid="W9D9HAFTXA", system=_RET, tag="DU-B-ERV-RET", diameter=inch(6),
            material="galvanized", design_cfm=133.0,
            path=(pt(inch(216), inch(80)), pt(inch(216), inch(80)), pt(inch(316), inch(80)),
                  pt(inch(316), inch(120)), pt(inch(316), inch(120)), pt(inch(316), inch(164)),
                  pt(inch(316), inch(170)), pt(inch(316), inch(226)), pt(inch(190), inch(226)),
                  pt(inch(190), inch(281)), pt(inch(157), inch(281)), pt(inch(157), inch(281))),
            elevations=(inch(101), inch(90), inch(90), inch(90), inch(78), inch(78), inch(84),
                        inch(84), inch(84), inch(84), inch(84), inch(21.5))),
    DuctRun(uid="3PAX3E2PY9", tag="DU-B-ERV-RET-KITCH", system=_RET, diameter=inch(4), material="galvanized",
            design_cfm=26.0,
            path=(pt(inch(328), inch(140)), pt(inch(328), inch(140)), pt(inch(316), inch(140))),
            elevations=(inch(101), inch(78), inch(78))),
    DuctRun(uid="V43YB77TK3", system=_EXH, tag="DU-B-ERV-RET-BATH1", diameter=inch(4),
            material="galvanized", design_cfm=27.0,
            path=(pt(inch(200), inch(256)), pt(inch(200), inch(256)), pt(inch(190), inch(256))),
            elevations=(inch(101), inch(84), inch(84))),
    DuctRun(uid="A40GEKEEAE", system=_EXH, tag="DU-B-ERV-RET-BATH2", diameter=inch(3),
            material="galvanized", design_cfm=27.0,
            path=(pt(inch(180), inch(276)), pt(inch(180), inch(276)), pt(inch(180), inch(281))),
            elevations=(_TOP, inch(84), inch(84))),
    DuctRun(uid="S4MKXG5JCK", tag="DU-B-ERV-RET-BATH3", system=_EXH, diameter=inch(3), material="galvanized",
            design_cfm=27.0,
            path=(pt(inch(297.75), inch(198)), pt(inch(297.75), inch(198)), pt(inch(297.75), inch(212)),
                  pt(inch(297.75), inch(212)), pt(inch(297.75), inch(226))),
            elevations=(_TOP, inch(99.375), inch(99.375), inch(84), inch(84))),
]

# Every ERV hole is fireblocked: plywood over mineral wool packed round the round duct.
_FIREBLOCK = (Layer(name="fireblock", material_ref="plywood-subfloor", thickness=inch(0.75),
                    function=LayerFunction.SHEATHING),
              Layer(name="wool", material_ref="mineral-wool", thickness=inch(3.5),
                    function=LayerFunction.INSULATION))


ERV_HOLES_MAIN = [
    FloorOpening(uid="RFTSGK34AR", tag="FO-M-ERV-OA", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(146.75), inch(289.75)), pt(inch(157.25), inch(289.75)),
                          pt(inch(157.25), inch(300.25)), pt(inch(146.75), inch(300.25))),
                 penetration_for=("DU-B-ERV-OA",), fireblock=_FIREBLOCK,
                 fireblock_sealant="firestop-sealant"),
    FloorOpening(uid="SN48A493T3", tag="FO-M-ERV-CHS", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(134.375), inch(58.375)), pt(inch(137.625), inch(58.375)),
                          pt(inch(137.625), inch(61.625)), pt(inch(134.375), inch(61.625))),
                 penetration_for=("DU-B-ERV-CHS",), fireblock=_FIREBLOCK,
                 fireblock_sealant="firestop-sealant"),
    FloorOpening(uid="F7HQ6V1MQM", tag="FO-M-ERV-STUDY", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(134.375), inch(9.625)), pt(inch(137.625), inch(9.625)),
                          pt(inch(137.625), inch(12.875)), pt(inch(134.375), inch(12.875))),
                 penetration_for=("DU-B-ERV-STUDY",), fireblock=_FIREBLOCK,
                 fireblock_sealant="firestop-sealant"),
    FloorOpening(uid="DXBVQ77KFV", tag="FO-M-ERV-CHN", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(134.375), inch(257.375)), pt(inch(137.625), inch(257.375)),
                          pt(inch(137.625), inch(260.625)), pt(inch(134.375), inch(260.625))),
                 penetration_for=("DU-B-ERV-CHN",), fireblock=_FIREBLOCK,
                 fireblock_sealant="firestop-sealant"),
    FloorOpening(uid="23VEW26TR0", tag="FO-M-BATH2-EXH", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(178.375), inch(274.375)), pt(inch(181.625), inch(274.375)),
                          pt(inch(181.625), inch(277.625)), pt(inch(178.375), inch(277.625))),
                 penetration_for=("DU-B-ERV-RET-BATH2",), fireblock=_FIREBLOCK,
                 fireblock_sealant="firestop-sealant"),
    FloorOpening(uid="B9E1KFK9C6", tag="FO-M-BATH3-EXH", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(296.125), inch(196.375)), pt(inch(299.375), inch(196.375)),
                          pt(inch(299.375), inch(199.625)), pt(inch(296.125), inch(199.625))),
                 penetration_for=("DU-B-ERV-RET-BATH3",), fireblock=_FIREBLOCK,
                 fireblock_sealant="firestop-sealant"),
]
ERV_HOLES_UPPER = [
    FloorOpening(uid="0ZT8AX8Z4S", tag="FO-UP-ERV-CHS", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(134.375), inch(58.375)), pt(inch(137.625), inch(58.375)),
                          pt(inch(137.625), inch(61.625)), pt(inch(134.375), inch(61.625))),
                 penetration_for=("DU-B-ERV-CHS",), fireblock=_FIREBLOCK,
                 fireblock_sealant="firestop-sealant"),
    FloorOpening(uid="9FDVF4WBA6", tag="FO-UP-ERV-STUDY", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(134.375), inch(9.625)), pt(inch(137.625), inch(9.625)),
                          pt(inch(137.625), inch(12.875)), pt(inch(134.375), inch(12.875))),
                 penetration_for=("DU-B-ERV-STUDY",), fireblock=_FIREBLOCK,
                 fireblock_sealant="firestop-sealant"),
    FloorOpening(uid="MZZSTYHX9F", tag="FO-UP-ERV-CHN", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(134.375), inch(257.375)), pt(inch(137.625), inch(257.375)),
                          pt(inch(137.625), inch(260.625)), pt(inch(134.375), inch(260.625))),
                 penetration_for=("DU-B-ERV-CHN",), fireblock=_FIREBLOCK,
                 fireblock_sealant="firestop-sealant"),
    FloorOpening(uid="2SAYZWGDPP", tag="FO-UP-BATH2-EXH", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(178.375), inch(274.375)), pt(inch(181.625), inch(274.375)),
                          pt(inch(181.625), inch(277.625)), pt(inch(178.375), inch(277.625))),
                 penetration_for=("DU-B-ERV-RET-BATH2",), fireblock=_FIREBLOCK,
                 fireblock_sealant="firestop-sealant"),
    FloorOpening(uid="SQCVV15EQY", tag="FO-UP-BATH3-EXH", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(296.125), inch(196.375)), pt(inch(299.375), inch(196.375)),
                          pt(inch(299.375), inch(199.625)), pt(inch(296.125), inch(199.625))),
                 penetration_for=("DU-B-ERV-RET-BATH3",), fireblock=_FIREBLOCK,
                 fireblock_sealant="firestop-sealant"),
]

_FLOOR = Mount(kind=MountKind.FLOOR)
_HIGH = Mount(kind=MountKind.WALL, elevation=inch(80))
_GRILLE = "REG-T-ERV-EXH-FLOOR-2X10"
_DIFFUSER = "REG-T-ERV-SUP-FLOOR-2X10"
_WALL_SUP = "REG-T-ERV-SUP-WALL-3-STACK"
_WALL_EXH = "REG-T-ERV-EXH-WALL-3-STACK"


ERV_REGISTERS_MAIN = [
    # R602.6.1: Bath 3's 3" stack takes 3" of W-140E's 3 1/2" top plates.
    PlateTie(uid="3CQR7C8GPN", tag="PTIE-W-140E", wall="W-140E", covers=("DU-B-ERV-RET-BATH3",),
             product="Simpson PSPN58"),
    Register(uid="M0QVNA9V5D", kind=_SUP, tag="REG-M-ERV-FLEX", room="RM-Flex", position=pt(inch(56), inch(290)),
             rotation=deg(90), duct_ref="DU-B-ERV-FLEX", design_cfm=26.0, type_ref=_DIFFUSER, mount=_FLOOR),
    Register(uid="KWHDZ58C81", kind=_EXH, tag="REG-M-ERV-BATH1", room="RM-Bath1",
             position=pt(inch(200), inch(256)), rotation=deg(90), duct_ref="DU-B-ERV-RET-BATH1",
             design_cfm=27.0, type_ref=_GRILLE, mount=_FLOOR),
    Register(uid="HN6TSM0Q2F", kind=_RET, tag="REG-M-ERV-LAUNDRY", room="RM-Entry",
             position=pt(inch(216), inch(80)), rotation=deg(90), duct_ref="DU-B-ERV-RET", design_cfm=26.0,
             type_ref="REG-T-ERV-EXH-FLOOR-4X10", mount=_FLOOR),
    Register(uid="2S6PN9YM0Z", kind=_RET, tag="REG-M-ERV-KITCH", room="RM-Kitchen", position=pt(inch(328), inch(140)),
             rotation=deg(90), duct_ref="DU-B-ERV-RET-KITCH", design_cfm=26.0, type_ref=_GRILLE,
             mount=_FLOOR),
    # The dryer's makeup path to the gallery (M1502 runs it against a shut door otherwise):
    # high on the entry face, low on the gallery's, in W-130's 216-232 bay.
    Register(uid="QJ75YHHZ4A", kind=DuctSystem.TRANSFER, tag="REG-M-XFER-ENTRY-A", room="RM-Entry",
             type_ref="REG-T-TRANSFER-10X8", mount=_HIGH, location=Location(attachment=WallAttachment(
                 wall_ref="W-130", face="right", distance_from_start=inch(88),
                 normal_gap=inch(0), rotation_offset=deg(0)))),
    Register(uid="YN2Y1KPVD6", kind=DuctSystem.TRANSFER, tag="REG-M-XFER-ENTRY-B", room="RM-Gallery",
             type_ref="REG-T-TRANSFER-10X8", mount=Mount(kind=MountKind.WALL, elevation=inch(8)),
             location=Location(attachment=WallAttachment(
                 wall_ref="W-130", face="left", distance_from_start=inch(88),
                 normal_gap=inch(0), rotation_offset=deg(0)))),
]

ERV_REGISTERS_UPPER = [
    Register(uid="ZXJD9VC88V", kind=_SUP, tag="REG-U-ERV-CHS", room="RM-Child-S", duct_ref="DU-B-ERV-CHS",
             design_cfm=27.0, type_ref=_WALL_SUP, mount=_HIGH, location=Location(attachment=WallAttachment(
                 wall_ref="W-210", face="left", distance_from_start=inch(60),
                 normal_gap=inch(0), rotation_offset=deg(0)))),
    Register(uid="H8TXCYHMCE", kind=_SUP, tag="REG-U-ERV-STUDY", room="RM-Study", duct_ref="DU-B-ERV-STUDY",
             design_cfm=26.0, type_ref=_WALL_SUP, mount=_HIGH, location=Location(attachment=WallAttachment(
                 wall_ref="W-210", face="right", distance_from_start=inch(11.25),
                 normal_gap=inch(0), rotation_offset=deg(0)))),
    Register(uid="ZZA61RSPTJ", kind=_SUP, tag="REG-U-ERV-CHN", room="RM-Child-N", duct_ref="DU-B-ERV-CHN",
             design_cfm=27.0, type_ref=_WALL_SUP, mount=_HIGH, location=Location(attachment=WallAttachment(
                 wall_ref="W-211N", face="left", distance_from_start=inch(7),
                 normal_gap=inch(0), rotation_offset=deg(0)))),
    Register(uid="EXE88Y2DXM", kind=_SUP, tag="REG-U-ERV-PRIMARY", room="RM-Primary",
             position=pt(inch(420), inch(200)), rotation=deg(90), duct_ref="DU-B-ERV-PRIMARY",
             design_cfm=27.0, type_ref=_DIFFUSER, mount=_FLOOR),
    Register(uid="Y2AXT86B6V", kind=_EXH, tag="REG-U-ERV-BATH2", room="RM-Bath2", duct_ref="DU-B-ERV-RET-BATH2",
             design_cfm=27.0, type_ref=_WALL_EXH, mount=_HIGH, location=Location(attachment=WallAttachment(
                 wall_ref="W-250N", face="right", distance_from_start=inch(24),
                 normal_gap=inch(0), rotation_offset=deg(0)))),
    Register(uid="2QQT00T32F", kind=_EXH, tag="REG-U-ERV-BATH3", room="RM-Bath3", duct_ref="DU-B-ERV-RET-BATH3",
             design_cfm=27.0, type_ref=_WALL_EXH, mount=_HIGH, location=Location(attachment=WallAttachment(
                 wall_ref="W-224E", face="left", distance_from_start=inch(51.75),
                 normal_gap=inch(0), rotation_offset=deg(0)))),
    # The primary's return path: two offset pairs through W-215, each pair high and low in
    # one stud bay (262-278 and 246-262), 2.7 Pa at 137 cfm with the undercut (starter_basis §9).
    Register(uid="THYB8H4Z1X", kind=DuctSystem.TRANSFER, tag="REG-U-XFER-PRI-A", room="RM-Primary",
             type_ref="REG-T-TRANSFER-10X8", mount=_HIGH, location=Location(attachment=WallAttachment(
                 wall_ref="W-215", face="right", distance_from_start=inch(24),
                 normal_gap=inch(0), rotation_offset=deg(0)))),
    Register(uid="2WRK74PH11", kind=DuctSystem.TRANSFER, tag="REG-U-XFER-PRI-B", room="RM-Upper-Hall",
             type_ref="REG-T-TRANSFER-10X8", mount=Mount(kind=MountKind.WALL, elevation=inch(8)),
             location=Location(attachment=WallAttachment(
                 wall_ref="W-215", face="left", distance_from_start=inch(24),
                 normal_gap=inch(0), rotation_offset=deg(0)))),
    Register(uid="PKJPKFX45J", kind=DuctSystem.TRANSFER, tag="REG-U-XFER-PRI-C", room="RM-Primary",
             type_ref="REG-T-TRANSFER-10X8", mount=_HIGH, location=Location(attachment=WallAttachment(
                 wall_ref="W-215", face="right", distance_from_start=inch(8),
                 normal_gap=inch(0), rotation_offset=deg(0)))),
    Register(uid="HEEPRVZXND", kind=DuctSystem.TRANSFER, tag="REG-U-XFER-PRI-D", room="RM-Upper-Hall",
             type_ref="REG-T-TRANSFER-10X8", mount=Mount(kind=MountKind.WALL, elevation=inch(8)),
             location=Location(attachment=WallAttachment(
                 wall_ref="W-215", face="left", distance_from_start=inch(8),
                 normal_gap=inch(0), rotation_offset=deg(0)))),
]
