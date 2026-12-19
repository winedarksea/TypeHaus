# haus: editable
# Air distribution (P6b): the furnace's supply and return, the ERV's legs, and the one duct
# standard every part is derived from (decision #114).
#
# Supply: a 16 x 8 plenum rises off the furnace through the cased coil to a 16 x 8 trunk on
# y=100; every branch is 3 1/4 x 10, flat under BM-MAIN's 6'-9 5/8" soffit. Bed 2 and Bed 3
# rise as 3 1/4 x 10 stacks in framed chases (W-120/W-210's 64-80" bay; the linen closets).
# Return: one 6 x 30 floor grille in the living room, a 12 x 14 drop, a 16 x 8 trunk into
# EQ-B-RET-BOX and a neck into the furnace. IMC 918.6 keeps returns out of the kitchen,
# baths and the furnace room.
# ERV (Broan B130E65RT, 115 cfm, interlocked to the blower): stale air from floor grilles in
# the kitchen and laundry (one 6" leg, a 4" take-off), fresh air into EQ-B-RET-BOX (#125).
# The intake leaves through the linen closet's north wall, its hood 36" over grade; the exhaust
# through the south rim beside the dryer. The baths keep their own fans.
# Elevations are basement-relative: ceiling board at 93", pipes at 89 7/8" and up.

from typehaus import (
    DuctElbowRow,
    DuctInsulationRow,
    DuctPartRow,
    DuctRun,
    DuctStandard,
    DuctSupportRow,
    DuctSystem,
    FloorOpening,
    FloorOpeningPurpose,
    Layer,
    LayerFunction,
    Mount,
    MountKind,
    Product,
    RectElbowRow,
    Register,
    RoundGaugeRow,
    deg,
    ft,
    inch,
    pt,
)
from typehaus.model import Location, WallAttachment

_STOCK = "Stock galvanized duct fitting, any maker; no submittal read (house standard)"
_ROUND = "SMACNA HVAC DCS 1995 Table 4-2, round to 10 in."
_RECT = "SMACNA HVAC DCS 1995 Table 4-1, half-perimeter to 30 in."
# One wrap for every duct the envelope rule reaches (ERV outdoor legs, the dryer's run).
WRAP = "2 1/4 in. R-8 wrap, vapour-sealed"

DUCT_PRODUCTS = (
    Product(tag="PROD-DUCT-ELBOW-4", brand="Any", model="4 in. adjustable elbow",
            name="4 in. adjustable 90 degree galvanized elbow", source=_STOCK),
    Product(tag="PROD-DUCT-ELBOW-6", brand="Any", model="6 in. adjustable elbow",
            name="6 in. adjustable 90 degree galvanized elbow", source=_STOCK),
    Product(tag="PROD-DUCT-ELBOW-7", brand="Any", model="7 in. adjustable elbow",
            name="7 in. adjustable 90 degree galvanized elbow", source=_STOCK),
    Product(tag="PROD-DUCT-MASTIC", brand="Any", model="UL 181B-M duct mastic, 1 gal",
            name="UL 181A-M/B-M water-based duct sealant, 1 gal", source=_STOCK),
    Product(tag="PROD-DUCT-STRAP", brand="Any", model="1 in. x 22 ga hanger strap",
            name="1 in. galvanized duct strapping, 22 ga", source=_STOCK),
)

DUCT_STANDARD = [
    DuctStandard(
        uid="Q2JX7M4HVA", tag="DUCT-STANDARD",
        pressure_class_in_wg=0.5,
        seal_class="UL 181B-M mastic on every joint and seam (IMC 603.9)",
        sealant_product_ref="PROD-DUCT-MASTIC", sealant_coverage_lf=213.0, sealant_unit="gal",
        insulations=(
            DuctInsulationRow(spec=WRAP, thickness=inch(2.25), r_value=8.0,
                              vapour_retarder=True, material_ref="fiberglass",
                              source="House standard: 2 1/4 in. FSK-faced fibreglass duct wrap, R-8 installed, joints taped"),
            DuctInsulationRow(spec="1 1/8 in. R-4.2 wrap, vapour-sealed", thickness=inch(1.125),
                              r_value=4.2, vapour_retarder=True, material_ref="fiberglass",
                              source="House standard: 1 1/2 in. FSK-faced fibreglass duct wrap, R-4.2 at its 1 1/8 in. installed thickness, joints taped"),
        ),
        citations=("IMC 2018 603 (Minn. R. 1346)", "SMACNA HVAC DCS 1995"),
        round_gauges=(
            RoundGaugeRow(max_diameter=inch(14), gauge=30, thickness=inch(0.013),
                          source="IMC 2018 Table 603.4, round to 14 in., 1/2 in. w.g.: 0.013 in."),
        ),
        elbows=(
            DuctElbowRow(diameter=inch(4), product_ref="PROD-DUCT-ELBOW-4", angles=(90.0, 45.0),
                         radius_diameters=1.0, source=_STOCK),
            DuctElbowRow(diameter=inch(6), product_ref="PROD-DUCT-ELBOW-6", angles=(90.0, 45.0),
                         radius_diameters=1.0, source=_STOCK),
            DuctElbowRow(diameter=inch(7), product_ref="PROD-DUCT-ELBOW-7", angles=(90.0, 45.0),
                         radius_diameters=1.0, source=_STOCK),
        ),
        rect_elbow=RectElbowRow(radius_ratio=1.0, source="SMACNA radius elbow, shop-made with the trunk"),
        parts=(
            DuctPartRow(kind="takeoff", size="16x8", branch="10x3.25", fabricated=True,
                        source="3 1/4 x 10 side take-off, shop-made with the trunk"),
            DuctPartRow(kind="tee", size="16x8", branch="16x8", fabricated=True,
                        source="trunk tee at the plenum, shop-made"),
            DuctPartRow(kind="takeoff", size="16x8", branch="6in", fabricated=True,
                        source="6 in. collar into the return drop, shop-made"),
            DuctPartRow(kind="takeoff", size="6in", branch="4in", fabricated=True,
                        source="4 in. side take-off on the 6 in. stale-air run, stock"),
            DuctPartRow(kind="cap", fabricated=True, source="trunk end cap, shop-made"),
            DuctPartRow(kind="boot", size="10x3.25", branch="10x4", entry="straight",
                        fabricated=True, source="straight floor boot on the stack, stock"),
            DuctPartRow(kind="boot", size="10x3.25", branch="10x6", entry="straight",
                        fabricated=True, source="stack head or straight wall boot, stock"),
            DuctPartRow(kind="reducer", size="3.25x10", branch="10x3.25", fabricated=True,
                        source="stack-to-head elbow, shop-made"),
            DuctPartRow(kind="reducer", size="12x14", branch="16x8", fabricated=True,
                        source="return drop to trunk transition, shop-made"),
            DuctPartRow(kind="boot", size="3.25x10", branch="10x6", entry="straight",
                        fabricated=True, source="stack head on the wall stack, stock"),
            DuctPartRow(kind="boot", size="12x14", branch="30x6", entry="straight",
                        fabricated=True, source="return boot, shop-made"),
            DuctPartRow(kind="boot", size="6in", branch="10x4", entry="straight",
                        fabricated=True, source="straight 6 in. floor boot, stock"),
            DuctPartRow(kind="boot", size="4in", branch="10x2.25", entry="straight",
                        fabricated=True, source="straight 4 in. floor boot, stock"),
        ),
        supports=(
            DuctSupportRow(section="round", max_size=inch(10), spacing=ft(12),
                           product_ref="PROD-DUCT-STRAP", width=inch(1),
                           thickness=inch(0.0336), source=_ROUND),
            DuctSupportRow(section="rectangular", max_size=inch(30), spacing=ft(10),
                           product_ref="PROD-DUCT-STRAP", width=inch(1),
                           thickness=inch(0.0336), source=_RECT),
            # The intake leg in the linen closet sits on a 2x14 block on edge (its invert is 14").
            DuctSupportRow(section="round", max_size=inch(10), spacing=ft(12), hanger="saddle",
                           product_ref="PROD-DUCT-STRAP", width=inch(1),
                           thickness=inch(0.0336), sleeper=inch(13.25),
                           source="Strap saddle over a 2x14 block on edge, house practice"),
        ),
    ),
]

DUCTS_BASEMENT = [
    # ---- furnace supply -------------------------------------------------------------------
    DuctRun(uid="M1TT7D3RBW", system=DuctSystem.SUPPLY, tag="DU-B-SUP-TRUNK", width=inch(16), depth=inch(8),
            material="galvanized",
            path=(pt(inch(190), inch(40)), pt(inch(190), inch(40)), pt(inch(190), inch(100)),
                  pt(inch(384), inch(100))),
            elevations=(inch(34), inch(82), inch(82), inch(82))),
    DuctRun(uid="VK046RYXH3", system=DuctSystem.SUPPLY, tag="DU-B-SUP-TRUNK-W", width=inch(16), depth=inch(8),
            material="galvanized",
            path=(pt(inch(190), inch(100)), pt(inch(64), inch(100))),
            elevations=(inch(82), inch(82))),
    DuctRun(uid="ER4NPZRBKN", system=DuctSystem.SUPPLY, tag="DU-B-SUP-LIV", width=inch(10), depth=inch(3.25),
            material="galvanized",
            path=(pt(inch(72), inch(100)), pt(inch(72), inch(20)), pt(inch(72), inch(20))),
            elevations=(inch(79.625), inch(79.625), inch(101))),
    # Under BM-MAIN, then up an offset over VR-RADON's diagonal leg.
    DuctRun(uid="890AZNBG6D", system=DuctSystem.SUPPLY, tag="DU-B-SUP-BED1", width=inch(10), depth=inch(3.25),
            material="galvanized",
            path=(pt(inch(88), inch(100)), pt(inch(88), inch(166)), pt(inch(88), inch(174)),
                  pt(inch(88), inch(294)), pt(inch(88), inch(294))),
            elevations=(inch(79.625), inch(79.625), inch(84), inch(84), inch(101))),
    # Bed 2: flat to the foot of a 3 1/4 x 10 stack up W-120's and W-210's 64-80" bay.
    DuctRun(uid="T4ETM3649E", system=DuctSystem.SUPPLY, tag="DU-B-SUP-BED2", width=inch(10), depth=inch(3.25),
            material="galvanized",
            path=(pt(inch(136), inch(100)), pt(inch(136), inch(73))),
            elevations=(inch(79.625), inch(79.625))),
    DuctRun(uid="H3MF15MVEX", system=DuctSystem.SUPPLY, tag="DU-B-SUP-BED2-STACK", width=inch(3.25), depth=inch(10),
            material="galvanized",
            path=(pt(inch(136), inch(73)), pt(inch(136), inch(73))),
            elevations=(inch(79.625), inch(223.125))),
    DuctRun(uid="VX7RK9XNJM", system=DuctSystem.SUPPLY, tag="DU-B-SUP-KITCH", width=inch(10), depth=inch(3.25),
            material="galvanized",
            path=(pt(inch(376), inch(100)), pt(inch(376), inch(200)), pt(inch(376), inch(200))),
            elevations=(inch(79.625), inch(79.625), inch(101))),
    # Bed 3: up the corner of the two linen closets (FS-MAIN's and FS-UPPER's 288-294 bays),
    # then a flat head east through W-214's 278-294" bay.
    DuctRun(uid="VS9JWJK636", system=DuctSystem.SUPPLY, tag="DU-B-SUP-BED3", width=inch(10), depth=inch(3.25),
            material="galvanized",
            path=(pt(inch(322), inch(100)), pt(inch(322), inch(286)), pt(inch(291.0625), inch(286))),
            elevations=(inch(79.625), inch(79.625), inch(79.625))),
    DuctRun(uid="KVYQ62DHZF", system=DuctSystem.SUPPLY, tag="DU-B-SUP-BED3-STACK", width=inch(3.25), depth=inch(10),
            material="galvanized",
            path=(pt(inch(291.0625), inch(286)), pt(inch(291.0625), inch(286))),
            elevations=(inch(79.625), inch(226.875))),
    DuctRun(uid="VAZ3VCNCRB", system=DuctSystem.SUPPLY, tag="DU-B-SUP-BED3-HEAD", width=inch(10), depth=inch(3.25),
            material="galvanized",
            path=(pt(inch(291.0625), inch(286)), pt(inch(297.5), inch(286))),
            elevations=(inch(226.875), inch(226.875))),
    # ---- furnace return -------------------------------------------------------------------
    DuctRun(uid="0EQ36HD1S5", system=DuctSystem.RETURN, tag="DU-B-RET-DROP", width=inch(12), depth=inch(14),
            material="galvanized",
            path=(pt(inch(104), inch(23)), pt(inch(104), inch(23))),
            elevations=(inch(101), inch(84))),
    DuctRun(uid="G45VWT0PVT", system=DuctSystem.RETURN, tag="DU-B-RET", width=inch(16), depth=inch(8),
            material="galvanized",
            path=(pt(inch(104), inch(23)), pt(inch(170), inch(23)), pt(inch(170), inch(47)),
                  pt(inch(170), inch(47))),
            elevations=(inch(84), inch(84), inch(84), inch(20))),
    DuctRun(uid="PXBQN8G9X0", system=DuctSystem.RETURN, tag="DU-B-RET-NECK", width=inch(16), depth=inch(8),
            material="galvanized",
            path=(pt(inch(175), inch(40)), pt(inch(186), inch(40))),
            elevations=(inch(9), inch(9))),
    # ---- ERV ------------------------------------------------------------------------------
    DuctRun(uid="VRBN80J671", system=DuctSystem.OUTDOOR_AIR, tag="DU-B-ERV-OA", diameter=inch(6),
            material="galvanized", insulation=WRAP, design_cfm=115.0,
            path=(pt(inch(272), inch(318)), pt(inch(272), inch(301)), pt(inch(280), inch(295.5)),
                  pt(inch(280), inch(295.5)),
                  pt(inch(344), inch(295.5)), pt(inch(344), inch(295.5)), pt(inch(344), inch(74)),
                  pt(inch(344), inch(74)), pt(inch(344), inch(41)), pt(inch(243), inch(41)),
                  pt(inch(243), inch(41))),
            elevations=(inch(122.375), inch(122.375), inch(122.375), inch(87), inch(87), inch(100), inch(100),
                        inch(83), inch(83), inch(83), inch(21.5))),
    DuctRun(uid="6C40V8ZR2P", system=DuctSystem.EXHAUST, tag="DU-B-ERV-EA", diameter=inch(6),
            material="galvanized", insulation=WRAP, design_cfm=115.0,
            path=(pt(inch(246), inch(30)), pt(inch(246), inch(30)), pt(inch(264), inch(30)),
                  pt(inch(264), inch(30)), pt(inch(264), inch(-4))),
            elevations=(inch(21.5), inch(84), inch(84), inch(100), inch(100))),
    # Fresh air into EQ-B-RET-BOX, over the furnace and coil's south edge.
    DuctRun(uid="C36Q7PXNGZ", system=DuctSystem.SUPPLY, tag="DU-B-ERV-SUP", diameter=inch(6),
            material="galvanized", design_cfm=115.0,
            path=(pt(inch(236), inch(29)), pt(inch(236), inch(29)), pt(inch(170), inch(29)),
                  pt(inch(170), inch(29))),
            elevations=(inch(21.5), inch(62), inch(62), inch(18))),
    # Stale air: the kitchen grille's 6" leg takes Bath 1's and the laundry's 4" on the way.
    DuctRun(uid="W9D9HAFTXA", system=DuctSystem.RETURN, tag="DU-B-ERV-RET-KITCH", diameter=inch(6),
            material="galvanized", design_cfm=115.0,
            path=(pt(inch(328), inch(74)), pt(inch(328), inch(74)), pt(inch(234), inch(74)),
                  pt(inch(234), inch(43)), pt(inch(234), inch(43))),
            elevations=(inch(101), inch(83), inch(83), inch(83), inch(21.5))),
    DuctRun(uid="9E7GSQYFYV", system=DuctSystem.RETURN, tag="DU-B-ERV-RET-MUD", diameter=inch(4),
            material="galvanized", design_cfm=45.0,
            path=(pt(inch(216), inch(36)), pt(inch(216), inch(36)), pt(inch(216), inch(56)),
                  pt(inch(234), inch(56))),
            elevations=(inch(101), inch(83), inch(83), inch(83))),
    # Bath 1's local exhaust (R303.3, 20 cfm continuous): a 4" drop in the 240-256 bay, over
    # the supply trunk and the lineset, tees down into the kitchen leg.
    DuctRun(uid="V43YB77TK3", system=DuctSystem.EXHAUST, tag="DU-B-ERV-RET-BATH1", diameter=inch(4),
            material="galvanized", design_cfm=35.0,
            path=(pt(inch(248), inch(120)), pt(inch(248), inch(120)), pt(inch(248), inch(74)),
                  pt(inch(248), inch(74))),
            elevations=(inch(101), inch(89), inch(89), inch(83))),
]

# Framed chases for the two stacks (preferences: risers over 4" need a FloorOpening).
_FIREBLOCK = (Layer(name="fireblock", material_ref="plywood-subfloor", thickness=inch(0.75),
                    function=LayerFunction.SHEATHING),)
STACK_HOLES_MAIN = [
    FloorOpening(uid="RFTSGK34AR", tag="FO-M-ERV-OA", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(274.5), inch(290)), pt(inch(285.5), inch(290)),
                          pt(inch(285.5), inch(301)), pt(inch(274.5), inch(301))),
                 penetration_for=("DU-B-ERV-OA",), fireblock=_FIREBLOCK,
                 fireblock_sealant="firestop-sealant"),
    FloorOpening(uid="NTA2MZ1S2T", tag="FO-M-BED2-STACK", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(134.375), inch(68)), pt(inch(137.625), inch(68)),
                          pt(inch(137.625), inch(78)), pt(inch(134.375), inch(78))),
                 penetration_for=("DU-B-SUP-BED2-STACK",), fireblock=_FIREBLOCK,
                 fireblock_sealant="firestop-sealant"),
    FloorOpening(uid="M2QK2K8GM3", tag="FO-M-BED3-STACK", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(289.4375), inch(281)), pt(inch(292.6875), inch(281)),
                          pt(inch(292.6875), inch(291)), pt(inch(289.4375), inch(291))),
                 penetration_for=("DU-B-SUP-BED3-STACK",), fireblock=_FIREBLOCK,
                 fireblock_sealant="firestop-sealant"),
]
STACK_HOLES_UPPER = [
    FloorOpening(uid="BNABV2V8M1", tag="FO-UP-BED2-STACK", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(134.375), inch(68)), pt(inch(137.625), inch(68)),
                          pt(inch(137.625), inch(78)), pt(inch(134.375), inch(78))),
                 penetration_for=("DU-B-SUP-BED2-STACK",), fireblock=_FIREBLOCK,
                 fireblock_sealant="firestop-sealant"),
    FloorOpening(uid="QQJY221BBR", tag="FO-UP-BED3-STACK", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(289.4375), inch(281)), pt(inch(292.6875), inch(281)),
                          pt(inch(292.6875), inch(291)), pt(inch(289.4375), inch(291))),
                 penetration_for=("DU-B-SUP-BED3-STACK",), fireblock=_FIREBLOCK,
                 fireblock_sealant="firestop-sealant"),
]

REGISTERS_MAIN = [
    Register(uid="P5JWVY7H8K", kind=DuctSystem.SUPPLY, tag="REG-M-SUP-LIV", room="RM-Main",
             position=pt(inch(72), inch(20)), duct_ref="DU-B-SUP-LIV",
             type_ref="REG-T-SUP-FLOOR-4X10", mount=Mount(kind=MountKind.FLOOR)),
    Register(uid="KQVX1XRKK6", kind=DuctSystem.SUPPLY, tag="REG-M-SUP-BED1", room="RM-Bed1",
             position=pt(inch(88), inch(294)), duct_ref="DU-B-SUP-BED1",
             type_ref="REG-T-SUP-FLOOR-4X10", mount=Mount(kind=MountKind.FLOOR)),
    Register(uid="R2YK4DQMW1", kind=DuctSystem.SUPPLY, tag="REG-M-SUP-KITCH", room="RM-Kitchen",
             position=pt(inch(376), inch(200)), duct_ref="DU-B-SUP-KITCH",
             type_ref="REG-T-SUP-FLOOR-4X10", mount=Mount(kind=MountKind.FLOOR)),
    Register(uid="K8Y0AK089N", kind=DuctSystem.RETURN, tag="REG-M-RET", room="RM-Main",
             position=pt(inch(104), inch(23)), duct_ref="DU-B-RET-DROP", rotation=deg(90),
             type_ref="REG-T-RET-FLOOR-6X30", mount=Mount(kind=MountKind.FLOOR)),
    Register(uid="2QQT00T32F", kind=DuctSystem.RETURN, tag="REG-M-ERV-KITCH", room="RM-Kitchen",
             position=pt(inch(328), inch(74)), duct_ref="DU-B-ERV-RET-KITCH", design_cfm=35.0,
             type_ref="REG-T-ERV-EXH-FLOOR-4X10", mount=Mount(kind=MountKind.FLOOR)),
    Register(uid="HN6TSM0Q2F", kind=DuctSystem.RETURN, tag="REG-M-ERV-MUD", room="RM-Mud",
             position=pt(inch(216), inch(36)), duct_ref="DU-B-ERV-RET-MUD", design_cfm=45.0,
             type_ref="REG-T-ERV-EXH-FLOOR-2X10", mount=Mount(kind=MountKind.FLOOR)),
    Register(uid="KWHDZ58C81", kind=DuctSystem.EXHAUST, tag="REG-M-ERV-BATH1", room="RM-Bath1",
             position=pt(inch(248), inch(120)), duct_ref="DU-B-ERV-RET-BATH1", design_cfm=35.0,
             type_ref="REG-T-ERV-EXH-FLOOR-2X10", mount=Mount(kind=MountKind.FLOOR)),
]

REGISTERS_UPPER = [
    Register(uid="P05X8E1AGZ", kind=DuctSystem.SUPPLY, tag="REG-U-SUP-BED2", room="RM-Bed2",
             duct_ref="DU-B-SUP-BED2-STACK", type_ref="REG-T-SUP-WALL-10X6-STACK",
             mount=Mount(kind=MountKind.WALL, elevation=inch(8)),
             location=Location(attachment=WallAttachment(
                 wall_ref="W-210", face="left", distance_from_start=inch(73),
                 normal_gap=inch(0), rotation_offset=deg(0)))),
    Register(uid="0SAJMPGGAJ", kind=DuctSystem.SUPPLY, tag="REG-U-SUP-BED3", room="RM-Bed3",
             duct_ref="DU-B-SUP-BED3-HEAD", type_ref="REG-T-SUP-WALL-10X6",
             mount=Mount(kind=MountKind.WALL, elevation=inch(8)),
             location=Location(attachment=WallAttachment(
                 wall_ref="W-214", face="right", distance_from_start=inch(40),
                 normal_gap=inch(0), rotation_offset=deg(0)))),
]
