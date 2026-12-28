# haus: editable
# Air distribution (P6b, two-storey re-route): the furnace's supply and return, and the one
# duct standard every part is derived from (decision #114). The ERV is ducts_erv.py.
#
# Supply: a 16 x 8 plenum rises off the furnace through the cased coil to a 16 x 8 trunk on
# y=100 at 82"; branches are 3 1/4 x 10, flat at 79 5/8" or 84". Nothing hangs below 78": the
# centre beams are flush, so no run dips at y=13'. The upper rooms take
# 3 1/4 x 10 stacks: Child S and the study up W-120/W-210 (x=11'-4"), Child N up
# W-123/W-211N; the primary a 6" round up SF-M-PRI-CHASE, the framed chase between the
# fridge and D-108 on W-102 (no wall lines up under it), into FS-UPPER's 400-416 bay.
# Return: the living room's 6 x 30 floor grille and a high 10 x 6 stack grille in each of
# Child S, the study and Child N, and a floor grille in the flex room, all into one 16 x 8
# trunk and EQ-B-RET-BOX. The primary's path is an offset transfer pair (ducts_erv.py).
# IMC 918.6 keeps returns out of the kitchen, baths and the furnace room.
# Basement, to be finished later: bedroom (SW), cinema (SE) and gym (NE) have a dampered supply
# each, open now (the block load counts the basement). Their return waits as DU-B-RET-BSMT, a
# capped 10 x 6 off DU-B-RET-N, to be opened when walls separate the furnace. Register cfm is a
# hand balance to 730 cfm, not a Manual D (notes/starter_basis.md 9).
# Elevations are basement-relative: ceiling board at 93", FS-MAIN's bay centre 99 3/8",
# FS-UPPER's 209", the upper floor 215 1/8".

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
    RectElbowRow,
    Register,
    RoundGaugeRow,
    Soffit,
    deg,
    ft,
    inch,
    pt,
)
from typehaus.library import (
    DUCT_ELBOW_3,
    DUCT_ELBOW_4,
    DUCT_ELBOW_6,
    DUCT_ELBOW_7,
    DUCT_MASTIC,
    DUCT_STRAP,
    DUCT_T_GALV_3,
)
from typehaus.model import FramingSpec, Location, WallAttachment

_STOCK = "Stock galvanized duct fitting, any maker; no submittal read (house standard)"
_ROUND = "SMACNA HVAC DCS 1995 Table 4-2, round to 10 in."
_RECT = "SMACNA HVAC DCS 1995 Table 4-1, half-perimeter to 30 in."
# One wrap for every duct the envelope rule reaches (the ERV's outdoor legs).
WRAP = "2 1/4 in. R-8 wrap, vapour-sealed"

DUCT_PRODUCTS = (DUCT_ELBOW_3, DUCT_ELBOW_4, DUCT_ELBOW_6, DUCT_ELBOW_7,
                 DUCT_MASTIC, DUCT_STRAP)

# 3 in. round, for the ERV's stacks in 2x4 partitions.
DUCT_PRODUCT_TYPES = (DUCT_T_GALV_3,)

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
            DuctElbowRow(diameter=inch(3), product_ref="PROD-DUCT-ELBOW-3", angles=(90.0, 45.0),
                         radius_diameters=1.0, source=_STOCK),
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
            DuctPartRow(kind="reducer", size="16x8", branch="14x8", fabricated=True,
                        source="living connector into the trunk's head, shop-made"),
            DuctPartRow(kind="takeoff", size="16x8", branch="3.25x10", fabricated=True,
                        source="stack foot onto the trunk's top, shop-made with the trunk"),
            DuctPartRow(kind="reducer", size="10x6", branch="3.25x10", fabricated=True,
                        source="child N stack foot onto the 10 x 6, shop-made"),
            DuctPartRow(kind="tee", size="10x6", branch="10x6", fabricated=True,
                        source="drop or stub tee into the 10 x 6, shop-made"),
            DuctPartRow(kind="boot", size="10x6", branch="10x6", entry="straight",
                        fabricated=True, source="straight 10 x 6 floor return boot, stock"),
            DuctPartRow(kind="collar_damper", size="4in", fabricated=True,
                        source="4 in. manifold collar balancing damper, stock"),
            DuctPartRow(kind="collar_damper", size="3in", fabricated=True,
                        source="3 in. manifold collar balancing damper, stock"),
            DuctPartRow(kind="collar_damper", size="6in", integral=True,
                        source="the wall hood's own 6 in. collar takes the duct"),
            DuctPartRow(kind="takeoff", size="16x8", branch="10x6", fabricated=True,
                        source="10 x 6 side take-off on the return trunk, shop-made"),
            DuctPartRow(kind="reducer", size="12x14", branch="14x8", fabricated=True,
                        source="living drop to connector transition, shop-made"),
            DuctPartRow(kind="takeoff", size="16x8", branch="6in", fabricated=True,
                        source="6 in. collar into the return drop, shop-made"),
            DuctPartRow(kind="takeoff", size="6in", branch="4in", fabricated=True,
                        source="4 in. side take-off on the 6 in. stale-air run, stock"),
            DuctPartRow(kind="takeoff", size="6in", branch="3in", fabricated=True,
                        source="3 in. side take-off on the 6 in. stale-air run, stock"),
            DuctPartRow(kind="cap", fabricated=True, source="trunk end cap, shop-made"),
            DuctPartRow(kind="boot", size="10x3.25", branch="10x4", entry="straight",
                        fabricated=True, source="straight floor boot on the stack, stock"),
            DuctPartRow(kind="boot", size="10x3.25", branch="10x6", entry="straight",
                        fabricated=True, source="stack head or straight wall boot, stock"),
            DuctPartRow(kind="boot", size="10x3.25", branch="10x4", entry="end",
                        fabricated=True, source="90 ceiling boot, end entry, stock"),
            DuctPartRow(kind="damper", size="10x3.25", fabricated=True, length=inch(4),
                        source="3 1/4 x 10 in-line stack damper, hand quadrant, stock"),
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
            DuctPartRow(kind="boot", size="4in", branch="4x4", entry="straight",
                        fabricated=True, source="straight 4 in. round floor boot, stock"),
            DuctPartRow(kind="boot", size="3in", branch="6x2.25", entry="straight",
                        fabricated=True, source="3 in. stack head to a 6 x 2 1/4 grille, stock"),
        ),
        supports=(
            DuctSupportRow(section="round", max_size=inch(10), spacing=ft(12),
                           product_ref="PROD-DUCT-STRAP", width=inch(1),
                           thickness=inch(0.0336), source=_ROUND),
            DuctSupportRow(section="rectangular", max_size=inch(30), spacing=ft(10),
                           product_ref="PROD-DUCT-STRAP", width=inch(1),
                           thickness=inch(0.0336), source=_RECT),
            # The ERV's discharge low along the north foundation wall, banded to it.
            DuctSupportRow(section="round", max_size=inch(10), spacing=ft(12), hanger="bracket",
                           product_ref="PROD-DUCT-STRAP", width=inch(1),
                           thickness=inch(0.0336), source="SMACNA HVAC DCS 1995 Fig. 4-8, wall band"),
            # The intake leg in the linen closet sits on a 2x14 block on edge (its invert is 14").
            DuctSupportRow(section="round", max_size=inch(10), spacing=ft(12), hanger="saddle",
                           product_ref="PROD-DUCT-STRAP", width=inch(1),
                           thickness=inch(0.0336), sleeper=inch(13.25),
                           source="Strap saddle over a 2x14 block on edge, house practice"),
        ),
    ),
]

_SUP = DuctSystem.SUPPLY
_RET = DuctSystem.RETURN

DUCTS_BASEMENT = [
    # ---- furnace supply -------------------------------------------------------------------
    DuctRun(uid="M1TT7D3RBW", system=_SUP, tag="DU-B-SUP-TRUNK", width=inch(16), depth=inch(8),
            material="galvanized",
            path=(pt(inch(190), inch(36.125)), pt(inch(190), inch(36.125)), pt(inch(190), inch(100)),
                  pt(inch(384), inch(100))),
            elevations=(inch(34), inch(82), inch(82), inch(82))),
    DuctRun(uid="VK046RYXH3", system=_SUP, tag="DU-B-SUP-TRUNK-W", width=inch(16), depth=inch(8),
            material="galvanized",
            path=(pt(inch(190), inch(100)), pt(inch(64), inch(100))),
            elevations=(inch(82), inch(82))),
    # West to WIN-102, clear of the basement window's inward sash and its steps.
    DuctRun(uid="ER4NPZRBKN", system=_SUP, tag="DU-B-SUP-LIV", width=inch(10), depth=inch(3.25),
            material="galvanized",
            path=(pt(inch(72), inch(100)), pt(inch(72), inch(80)), pt(inch(24), inch(80)), pt(inch(24), inch(80))),
            elevations=(inch(79.625), inch(79.625), inch(79.625), inch(101))),
    DuctRun(uid="890AZNBG6D", system=_SUP, tag="DU-B-SUP-FLEX", width=inch(10), depth=inch(3.25),
            material="galvanized",
            path=(pt(inch(88), inch(100)), pt(inch(88), inch(294)), pt(inch(88), inch(294))),
            elevations=(inch(84), inch(84), inch(101))),
    DuctRun(uid="T4ETM3649E", system=_SUP, tag="DU-B-SUP-CHS", width=inch(10), depth=inch(3.25),
            material="galvanized",
            path=(pt(inch(152), inch(100)), pt(inch(152), inch(72.75)), pt(inch(136), inch(72.75))),
            elevations=(inch(79.625), inch(79.625), inch(79.625))),
    DuctRun(uid="H3MF15MVEX", system=_SUP, tag="DU-B-SUP-CHS-STACK", width=inch(3.25), depth=inch(10),
            material="galvanized",
            path=(pt(inch(136), inch(72.75)), pt(inch(136), inch(72.75))),
            elevations=(inch(79.625), inch(223.125))),
    DuctRun(uid="3RN70V6DF0", system=_SUP, tag="DU-B-SUP-STUDY", width=inch(10), depth=inch(3.25),
            material="galvanized",
            path=(pt(inch(120), inch(100)), pt(inch(120), inch(86.75)), pt(inch(136), inch(86.75))),
            elevations=(inch(79.625), inch(79.625), inch(79.625))),
    DuctRun(uid="QGQ38R8R8Z", system=_SUP, tag="DU-B-SUP-STUDY-STACK", width=inch(3.25), depth=inch(10),
            material="galvanized",
            path=(pt(inch(136), inch(86.75)), pt(inch(136), inch(86.75))),
            elevations=(inch(79.625), inch(223.125))),
    # Child N: north to the foot of W-123's 285-300 bay.
    DuctRun(uid="VS9JWJK636", system=_SUP, tag="DU-B-SUP-CHN", width=inch(10), depth=inch(3.25),
            material="galvanized",
            path=(pt(inch(104), inch(100)), pt(inch(104), inch(292.75)), pt(inch(136), inch(292.75))),
            elevations=(inch(79.625), inch(79.625), inch(79.625))),
    DuctRun(uid="KVYQ62DHZF", system=_SUP, tag="DU-B-SUP-CHN-STACK", width=inch(3.25), depth=inch(10),
            material="galvanized",
            path=(pt(inch(136), inch(292.75)), pt(inch(136), inch(292.75))),
            elevations=(inch(79.625), inch(223.125))),
    DuctRun(uid="VX7RK9XNJM", system=_SUP, tag="DU-B-SUP-KITCH", width=inch(10), depth=inch(3.25),
            material="galvanized",
            path=(pt(inch(376), inch(100)), pt(inch(376), inch(200)), pt(inch(376), inch(200))),
            elevations=(inch(84), inch(84), inch(101))),
    DuctRun(uid="AR5D24RJ7F", system=_SUP, tag="DU-B-SUP-DINING", width=inch(10), depth=inch(3.25),
            material="galvanized",
            path=(pt(inch(344), inch(100)), pt(inch(344), inch(14)), pt(inch(344), inch(14))),
            elevations=(inch(79.625), inch(79.625), inch(101))),
    DuctRun(uid="5MS9FZY21G", system=_SUP, tag="DU-B-SUP-ENTRY", width=inch(10), depth=inch(3.25),
            material="galvanized",
            path=(pt(inch(232), inch(100)), pt(inch(232), inch(62)), pt(inch(232), inch(62))),
            elevations=(inch(79.625), inch(79.625), inch(101))),
    # The primary: 6" off the trunk's top to 90, over the lineset, east to SF-M-PRI-CHASE, up
    # it, then south in FS-UPPER's 400-416 bay to a floor register between BM-FLUSH and W-253.
    DuctRun(uid="VAZ3VCNCRB", system=_SUP, tag="DU-B-SUP-PRIMARY", diameter=inch(6),
            material="galvanized",
            path=(pt(inch(360), inch(100)), pt(inch(360), inch(100)), pt(inch(360), inch(215)),
                  pt(inch(408), inch(215)), pt(inch(408), inch(215)),
                  pt(inch(408), inch(161.75)), pt(inch(408), inch(161.75))),
            elevations=(inch(82), inch(90), inch(90), inch(90), inch(209), inch(209),
                        inch(215))),
    # The future basement rooms (bedroom, cinema, gym): dampered, open now, ceiling boots at 82".
    DuctRun(uid="CDZ7NTP289", tag="DU-B-SUP-BED", system=_SUP, width=inch(10), depth=inch(3.25),
            material="galvanized", design_cfm=35.0, inline_dampers=(inch(14),),
            path=(pt(inch(70), inch(100)), pt(inch(70), inch(132))),
            elevations=(inch(84), inch(84))),
    DuctRun(uid="C2QAZK64P9", tag="DU-B-SUP-CINEMA", system=_SUP, width=inch(10), depth=inch(3.25),
            material="galvanized", design_cfm=45.0, inline_dampers=(inch(14),),
            path=(pt(inch(290), inch(100)), pt(inch(290), inch(136))),
            elevations=(inch(84), inch(84))),
    DuctRun(uid="S61W674EEY", tag="DU-B-SUP-GYM", system=_SUP, width=inch(10), depth=inch(3.25),
            material="galvanized", design_cfm=35.0, inline_dampers=(inch(14),),
            path=(pt(inch(340), inch(100)), pt(inch(340), inch(252))),
            elevations=(inch(84), inch(84))),
    # ---- furnace return -------------------------------------------------------------------
    DuctRun(uid="0EQ36HD1S5", system=_RET, tag="DU-B-RET-DROP", width=inch(12), depth=inch(14),
            material="galvanized",
            path=(pt(inch(88), inch(39.5)), pt(inch(88), inch(39.5))),
            elevations=(inch(101), inch(84))),
    # One straight line on y=39.5 from the living room's drop, east under Child S's stack, down
    # into the box.
    DuctRun(uid="G45VWT0PVT", system=_RET, tag="DU-B-RET", width=inch(16), depth=inch(8),
            material="galvanized",
            path=(pt(inch(106), inch(39.5)), pt(inch(170), inch(39.5)), pt(inch(170), inch(39.5))),
            elevations=(inch(84), inch(84), inch(20))),
    # The living room's drop, east into the trunk's head.
    DuctRun(uid="QR8N9MVPFB", system=_RET, tag="DU-B-RET-LIV", width=inch(14), depth=inch(8),
            material="galvanized",
            path=(pt(inch(88), inch(39.5)), pt(inch(106), inch(39.5))),
            elevations=(inch(84), inch(84))),
    DuctRun(uid="PXBQN8G9X0", system=_RET, tag="DU-B-RET-NECK", width=inch(16), depth=inch(8),
            material="galvanized",
            path=(pt(inch(175), inch(40)), pt(inch(186), inch(40))),
            elevations=(inch(9), inch(9))),
    # Down W-210/W-120 (x=11'-4"): Child S's lands on the trunk, the study's foot jogs to its side.
    DuctRun(uid="74YBMMMP21", system=_RET, tag="DU-B-RET-STUDY-STACK", width=inch(3.25), depth=inch(10),
            material="galvanized",
            path=(pt(inch(136), inch(24.75)), pt(inch(136), inch(24.75))),
            elevations=(inch(295.125), inch(84))),
    DuctRun(uid="84ETKTM3B4", system=_RET, tag="DU-B-RET-STUDY", width=inch(10), depth=inch(3.25), material="galvanized",
            path=(pt(inch(136), inch(24.75)), pt(inch(147), inch(24.75)), pt(inch(147), inch(39.5))),
            elevations=(inch(84), inch(84), inch(84))),
    DuctRun(uid="CPHPWHNEZ5", system=_RET, tag="DU-B-RET-CHS-STACK", width=inch(3.25), depth=inch(10),
            material="galvanized",
            path=(pt(inch(136), inch(40.75)), pt(inch(136), inch(40.75))),
            elevations=(inch(295.125), inch(84))),
    # Child N and the flex room: a flat 10 x 6 on x=10' at 84, under the ERV radials, up over
    # the supply trunk and the study branch, into the return trunk's north side.
    DuctRun(uid="PRG10Z8MZZ", system=_RET, tag="DU-B-RET-CHN-STACK", width=inch(3.25), depth=inch(10),
            material="galvanized",
            path=(pt(inch(136), inch(276.75)), pt(inch(136), inch(276.75))),
            elevations=(inch(295.125), inch(84))),
    DuctRun(uid="Y2FC69HYXZ", system=_RET, tag="DU-B-RET-N", width=inch(10), depth=inch(6),
            material="galvanized",
            path=(pt(inch(136), inch(276.75)), pt(inch(120), inch(276.75)), pt(inch(120), inch(160)),
                  pt(inch(120), inch(154)), pt(inch(120), inch(72)), pt(inch(120), inch(66)),
                  pt(inch(120), inch(39.5))),
            elevations=(inch(84), inch(84), inch(84), inch(90), inch(90), inch(84), inch(84))),
    # For the basement, once walls separate the furnace (IMC 918.6): capped outside the future bedroom.
    DuctRun(uid="XSJWSDE20S", tag="DU-B-RET-BSMT", system=_RET, width=inch(10), depth=inch(6), material="galvanized",
            path=(pt(inch(120), inch(140)), pt(inch(146), inch(140))),
            elevations=(inch(90), inch(90)), end_capped=True),
    DuctRun(uid="W7MR7PF5P6", system=_RET, tag="DU-B-RET-FLEX", width=inch(10), depth=inch(6),
            material="galvanized",
            path=(pt(inch(120), inch(176)), pt(inch(120), inch(176))),
            elevations=(inch(101), inch(84))),
]

# Framed holes for the stacks (preferences: risers over 4" need a FloorOpening).
_FIREBLOCK = (Layer(name="fireblock", material_ref="osb-subfloor", thickness=inch(0.75),
                    function=LayerFunction.SHEATHING),)
STACK_HOLES_MAIN = [
    FloorOpening(uid="50K234RA9Y", tag="FO-M-STUDY-RET", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(134.375), inch(19.75)), pt(inch(137.625), inch(19.75)),
                          pt(inch(137.625), inch(29.75)), pt(inch(134.375), inch(29.75))),
                 penetration_for=("DU-B-RET-STUDY-STACK",), fireblock=_FIREBLOCK,
                 fireblock_sealant="firestop-sealant"),
    FloorOpening(uid="H99Q2J0EEC", tag="FO-M-CHS-RET", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(134.375), inch(35.75)), pt(inch(137.625), inch(35.75)),
                          pt(inch(137.625), inch(45.75)), pt(inch(134.375), inch(45.75))),
                 penetration_for=("DU-B-RET-CHS-STACK",), fireblock=_FIREBLOCK,
                 fireblock_sealant="firestop-sealant"),
    FloorOpening(uid="WW9K560688", tag="FO-M-CHS-SUP", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(134.375), inch(67.75)), pt(inch(137.625), inch(67.75)),
                          pt(inch(137.625), inch(77.75)), pt(inch(134.375), inch(77.75))),
                 penetration_for=("DU-B-SUP-CHS-STACK",), fireblock=_FIREBLOCK,
                 fireblock_sealant="firestop-sealant"),
    FloorOpening(uid="Y2DRF1Z187", tag="FO-M-STUDY-SUP", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(134.375), inch(81.75)), pt(inch(137.625), inch(81.75)),
                          pt(inch(137.625), inch(91.75)), pt(inch(134.375), inch(91.75))),
                 penetration_for=("DU-B-SUP-STUDY-STACK",), fireblock=_FIREBLOCK,
                 fireblock_sealant="firestop-sealant"),
    FloorOpening(uid="2JSJH7XBEB", tag="FO-M-CHN-RET", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(134.375), inch(271.75)), pt(inch(137.625), inch(271.75)),
                          pt(inch(137.625), inch(281.75)), pt(inch(134.375), inch(281.75))),
                 penetration_for=("DU-B-RET-CHN-STACK",), fireblock=_FIREBLOCK,
                 fireblock_sealant="firestop-sealant"),
    FloorOpening(uid="SKAGHADWM8", tag="FO-M-CHN-SUP", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(134.375), inch(287.75)), pt(inch(137.625), inch(287.75)),
                          pt(inch(137.625), inch(297.75)), pt(inch(134.375), inch(297.75))),
                 penetration_for=("DU-B-SUP-CHN-STACK",), fireblock=_FIREBLOCK,
                 fireblock_sealant="firestop-sealant"),
    # SF-M-PRI-CHASE's hole: the primary's 6" supply and its 4" ERV feed.
    FloorOpening(uid="D3ABZW3XD9", tag="FO-M-PRI-CHASE", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(404.5), inch(211.5)), pt(inch(423.5), inch(211.5)),
                          pt(inch(423.5), inch(218.5)), pt(inch(404.5), inch(218.5))),
                 penetration_for=("DU-B-SUP-PRIMARY", "DU-B-ERV-PRIMARY"), fireblock=_FIREBLOCK,
                 fireblock_sealant="firestop-sealant"),
    # The chase: 2x2 framing and gypsum, floor to ceiling, between D-108 and the fridge.
    Soffit(uid="1VT2CMJMX5", tag="SF-M-PRI-CHASE",
           outline=(pt(inch(402), inch(209)), pt(inch(425.375), inch(209)),
                    pt(inch(425.375), inch(221.25)), pt(inch(402), inch(221.25))),
           underside_elevation=inch(0), framing=FramingSpec(member="2x2", spacing=inch(16))),
]
STACK_HOLES_UPPER = [
    FloorOpening(uid="YBSRHXD6TJ", tag="FO-UP-STUDY-RET", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(134.375), inch(19.75)), pt(inch(137.625), inch(19.75)),
                          pt(inch(137.625), inch(29.75)), pt(inch(134.375), inch(29.75))),
                 penetration_for=("DU-B-RET-STUDY-STACK",), fireblock=_FIREBLOCK,
                 fireblock_sealant="firestop-sealant"),
    FloorOpening(uid="0BMYZ2J4HK", tag="FO-UP-CHS-RET", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(134.375), inch(35.75)), pt(inch(137.625), inch(35.75)),
                          pt(inch(137.625), inch(45.75)), pt(inch(134.375), inch(45.75))),
                 penetration_for=("DU-B-RET-CHS-STACK",), fireblock=_FIREBLOCK,
                 fireblock_sealant="firestop-sealant"),
    FloorOpening(uid="T2TQC4FR27", tag="FO-UP-CHS-SUP", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(134.375), inch(67.75)), pt(inch(137.625), inch(67.75)),
                          pt(inch(137.625), inch(77.75)), pt(inch(134.375), inch(77.75))),
                 penetration_for=("DU-B-SUP-CHS-STACK",), fireblock=_FIREBLOCK,
                 fireblock_sealant="firestop-sealant"),
    FloorOpening(uid="716W2CX56Y", tag="FO-UP-STUDY-SUP", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(134.375), inch(81.75)), pt(inch(137.625), inch(81.75)),
                          pt(inch(137.625), inch(91.75)), pt(inch(134.375), inch(91.75))),
                 penetration_for=("DU-B-SUP-STUDY-STACK",), fireblock=_FIREBLOCK,
                 fireblock_sealant="firestop-sealant"),
    FloorOpening(uid="AJHQB0PZWS", tag="FO-UP-CHN-RET", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(134.375), inch(271.75)), pt(inch(137.625), inch(271.75)),
                          pt(inch(137.625), inch(281.75)), pt(inch(134.375), inch(281.75))),
                 penetration_for=("DU-B-RET-CHN-STACK",), fireblock=_FIREBLOCK,
                 fireblock_sealant="firestop-sealant"),
    FloorOpening(uid="XYT39X03NC", tag="FO-UP-CHN-SUP", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(134.375), inch(287.75)), pt(inch(137.625), inch(287.75)),
                          pt(inch(137.625), inch(297.75)), pt(inch(134.375), inch(297.75))),
                 penetration_for=("DU-B-SUP-CHN-STACK",), fireblock=_FIREBLOCK,
                 fireblock_sealant="firestop-sealant"),
]

_FLOOR = Mount(kind=MountKind.FLOOR)
_CEIL = Mount(kind=MountKind.CEILING, elevation=inch(82))
REGISTERS_BASEMENT = [
    Register(uid="ZWYMRV7742", kind=_SUP, tag="REG-B-SUP-BED", room="RM-Basement",
             position=pt(inch(70), inch(132)), duct_ref="DU-B-SUP-BED", rotation=deg(90),
             design_cfm=35.0, type_ref="REG-T-SUP-CEIL-10X4", mount=_CEIL),
    Register(uid="Z5QC0FW78E", kind=_SUP, tag="REG-B-SUP-CINEMA", room="RM-Basement",
             position=pt(inch(290), inch(136)), duct_ref="DU-B-SUP-CINEMA", rotation=deg(90),
             design_cfm=45.0, type_ref="REG-T-SUP-CEIL-10X4", mount=_CEIL),
    Register(uid="9R3XM7Q584", kind=_SUP, tag="REG-B-SUP-GYM", room="RM-Basement",
             position=pt(inch(340), inch(252)), duct_ref="DU-B-SUP-GYM", rotation=deg(90),
             design_cfm=35.0, type_ref="REG-T-SUP-CEIL-10X4", mount=_CEIL),
]
REGISTERS_MAIN = [
    Register(uid="P5JWVY7H8K", kind=_SUP, tag="REG-M-SUP-LIV", room="RM-Main",
             position=pt(inch(24), inch(80)), duct_ref="DU-B-SUP-LIV", design_cfm=95.0,
             type_ref="REG-T-SUP-FLOOR-4X10", mount=_FLOOR),
    Register(uid="KQVX1XRKK6", kind=_SUP, tag="REG-M-SUP-FLEX", room="RM-Flex",
             position=pt(inch(88), inch(294)), duct_ref="DU-B-SUP-FLEX", design_cfm=65.0,
             type_ref="REG-T-SUP-FLOOR-4X10", mount=_FLOOR),
    Register(uid="R2YK4DQMW1", kind=_SUP, tag="REG-M-SUP-KITCH", room="RM-Kitchen",
             position=pt(inch(376), inch(200)), duct_ref="DU-B-SUP-KITCH", design_cfm=75.0,
             type_ref="REG-T-SUP-FLOOR-4X10", mount=_FLOOR),
    Register(uid="872FQVE1KH", kind=_SUP, tag="REG-M-SUP-DINING", room="RM-Kitchen",
             position=pt(inch(344), inch(14)), duct_ref="DU-B-SUP-DINING", design_cfm=75.0,
             type_ref="REG-T-SUP-FLOOR-4X10", mount=_FLOOR),
    Register(uid="CM1MWC490C", kind=_SUP, tag="REG-M-SUP-ENTRY", room="RM-Entry",
             position=pt(inch(232), inch(62)), duct_ref="DU-B-SUP-ENTRY", design_cfm=40.0,
             type_ref="REG-T-SUP-FLOOR-4X10", mount=_FLOOR),
    Register(uid="K8Y0AK089N", kind=_RET, tag="REG-M-RET", room="RM-Main",
             position=pt(inch(88), inch(39.5)), duct_ref="DU-B-RET-DROP", rotation=deg(90),
             design_cfm=450.0, type_ref="REG-T-RET-FLOOR-6X30", mount=_FLOOR),
    Register(uid="Z090CM6Z09", kind=_RET, tag="REG-M-RET-FLEX", room="RM-Flex",
             position=pt(inch(120), inch(176)), duct_ref="DU-B-RET-FLEX", rotation=deg(90),
             design_cfm=80.0, type_ref="REG-T-RET-FLOOR-6X10", mount=_FLOOR),
]

_LOW = Mount(kind=MountKind.WALL, elevation=inch(8))
_HIGH = Mount(kind=MountKind.WALL, elevation=inch(80))
REGISTERS_UPPER = [
    Register(uid="P05X8E1AGZ", kind=_SUP, tag="REG-U-SUP-CHS", room="RM-Child-S",
             duct_ref="DU-B-SUP-CHS-STACK", type_ref="REG-T-SUP-WALL-10X6-STACK",
             design_cfm=60.0, mount=_LOW,
             location=Location(attachment=WallAttachment(
                 wall_ref="W-210", face="left", distance_from_start=inch(72.75),
                 normal_gap=inch(0), rotation_offset=deg(0)))),
    Register(uid="XVC6KG0GW9", kind=_RET, tag="REG-U-RET-CHS", room="RM-Child-S",
             duct_ref="DU-B-RET-CHS-STACK", type_ref="REG-T-RET-WALL-10X6-STACK",
             design_cfm=70.0, mount=_HIGH,
             location=Location(attachment=WallAttachment(
                 wall_ref="W-210", face="left", distance_from_start=inch(40.75),
                 normal_gap=inch(0), rotation_offset=deg(0)))),
    Register(uid="1QEZM8QCQ7", kind=_SUP, tag="REG-U-SUP-STUDY", room="RM-Study",
             duct_ref="DU-B-SUP-STUDY-STACK", type_ref="REG-T-SUP-WALL-10X6-STACK",
             design_cfm=50.0, mount=_LOW,
             location=Location(attachment=WallAttachment(
                 wall_ref="W-210", face="right", distance_from_start=inch(86.75),
                 normal_gap=inch(0), rotation_offset=deg(0)))),
    Register(uid="2HE892WRJ4", kind=_RET, tag="REG-U-RET-STUDY", room="RM-Study",
             duct_ref="DU-B-RET-STUDY-STACK", type_ref="REG-T-RET-WALL-10X6-STACK",
             design_cfm=60.0, mount=_HIGH,
             location=Location(attachment=WallAttachment(
                 wall_ref="W-210", face="right", distance_from_start=inch(24.75),
                 normal_gap=inch(0), rotation_offset=deg(0)))),
    Register(uid="0SAJMPGGAJ", kind=_SUP, tag="REG-U-SUP-CHN", room="RM-Child-N",
             duct_ref="DU-B-SUP-CHN-STACK", type_ref="REG-T-SUP-WALL-10X6-STACK",
             design_cfm=60.0, mount=_LOW,
             location=Location(attachment=WallAttachment(
                 wall_ref="W-211N", face="left", distance_from_start=inch(40.75),
                 normal_gap=inch(0), rotation_offset=deg(0)))),
    Register(uid="8V4YXT108M", kind=_RET, tag="REG-U-RET-CHN", room="RM-Child-N",
             duct_ref="DU-B-RET-CHN-STACK", type_ref="REG-T-RET-WALL-10X6-STACK",
             design_cfm=70.0, mount=_HIGH,
             location=Location(attachment=WallAttachment(
                 wall_ref="W-211N", face="left", distance_from_start=inch(24.75),
                 normal_gap=inch(0), rotation_offset=deg(0)))),
    Register(uid="1HGZ3VD60W", kind=_SUP, tag="REG-U-SUP-PRIMARY", room="RM-Primary",
             position=pt(inch(408), inch(161.75)), duct_ref="DU-B-SUP-PRIMARY", rotation=deg(0),
             design_cfm=95.0, type_ref="REG-T-SUP-FLOOR-4X10", mount=_FLOOR),
]
