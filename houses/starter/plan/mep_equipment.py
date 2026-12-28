# haus: editable
# The mechanical room, the outdoor unit and the combustion terminals (P6, decision #165).
#
# Dual fuel: a 40 kBtu/h 96% furnace with a 2-ton cased coil on it, backed onto a 2-ton heat
# pump outdoors. The heat pump runs down to the 20 F switchover, the furnace below. A 65 gal
# heat-pump water heater sits beside the furnace; the ERV (dedicated ducts) under the linen
# closets. The furnace is the only burner, direct vent on 2" PVC: Table 501.4.1 column A.

from typehaus import (DuctRun, DuctSystem, Equipment, EquipmentKind, Mount, MountKind, PipeRun,
                      PipeSystem, Post, Slab, WallBacking, deg, degF, inch, pt)
from typehaus.model import Location, WallAttachment

BASEMENT_EQUIPMENT = [
    # Front (service side) faces north into the open basement: 24" clear for service.
    Equipment(uid="BKECHTAKS0", tag="EQ-B-FURNACE", kind=EquipmentKind.FURNACE,
              position=pt(inch(190), inch(40)), rotation=deg(180), room="RM-Basement",
              type_ref="EQ-T-GOODMAN-GM9S960403AN", footprint=(inch(14), inch(28.75)), circuit="CKT-FURNACE",
              outdoor_ref="EQ-M-HP-OD", switchover_temp=degF(20),
              zone_rooms=("RM-Basement", "RM-Main", "RM-Entry", "RM-Gallery", "RM-Kitchen",
                          "RM-Flex", "RM-Hall", "RM-Linen", "RM-Bath1", "RM-Child-S",
                          "RM-Child-S-CL", "RM-Child-N", "RM-Child-N-CL", "RM-Study",
                          "RM-Upper-Hall", "RM-Linen2", "RM-Bath2", "RM-Bath3", "RM-Primary",
                          "RM-WIC"),
              # IMC 307.2.3: the coil sits over the furnace, so its overflow switch cuts the
              # furnace's 24 V (and through it the heat pump's call).
              float_switch_ref="EQ-B-FURNACE"),
    # One size wider than the 14" furnace, as the maker allows: the 16" plenum lands on it.
    # Set back flush with the furnace's rear: the 21" coil over the 28 3/4" cabinet leaves
    # 7 3/4" at the front for the flue and intake stubs (SS-GM9S96 p.5: supply opening
    # 3/4" to 20 1/4" off the rear, so the coil still covers it).
    Equipment(uid="PAKPEH9TBC", tag="EQ-B-COIL", kind=EquipmentKind.AIR_HANDLER,
              position=pt(inch(190), inch(36.125)), rotation=deg(180), room="RM-Basement",
              type_ref="EQ-T-GOODMAN-CAPTA2422B3", footprint=(inch(17.5), inch(21)), installed_in_ref="EQ-B-FURNACE",
              outdoor_ref="EQ-M-HP-OD", float_switch_ref="EQ-B-FURNACE",
              mount=Mount(kind=MountKind.FLOOR, elevation=inch(34.625))),
    Equipment(uid="1VHSKZ21P0", tag="EQ-B-WH", kind=EquipmentKind.WATER_HEATER,
              position=pt(inch(153), inch(84)), rotation=deg(0), room="RM-Basement",
              type_ref="EQ-T-RHEEM-PROPH65", footprint=(inch(24.25), inch(24.25)), circuit="CKT-WH",
              # On the slab: UPC 507.5's pan is not required (MN 4714 keeps 507.1-507.5).
              # ~7,500 ft3 of open basement around it, ten times the maker's 700 ft3; once the
              # room is walled in (about 440 ft3) it breathes through a louvred door.
              relief_discharge_ref="PR-B-WH-TPR"),
    # Fully ducted (ducts_erv.py): its own fan, no interlock with the furnace blower.
    Equipment(uid="7BVKYG466N", tag="EQ-B-ERV", kind=EquipmentKind.ERV,
              position=pt(inch(150), inch(288)), room="RM-Basement",
              type_ref="EQ-T-BROAN-B160E75RT", footprint=(inch(21.0625), inch(16.125)), circuit="CKT-MECH"),
    # The side-return box (filter rack) under the return trunk.
    Equipment(uid="ZVSSXXPN8F", tag="EQ-B-RET-BOX", kind=EquipmentKind.MIXING_BOX,
              position=pt(inch(170), inch(39)), room="RM-Basement",
              type_ref="EQ-T-RETURN-BOX", footprint=(inch(16), inch(26)),
              mount=Mount(kind=MountKind.FLOOR)),
]

# UPC 608.5 (MN 4714.0608): full size, down, ending within 18" of the floor.
PIPES = [
    PipeRun(uid="MFD5Z26MZ9", tag="PR-B-WH-TPR", system=PipeSystem.DRAIN, sanitary=False,
            path=(pt(inch(162.9), inch(88)), pt(inch(164.5), inch(88)), pt(inch(164.5), inch(88))),
            diameter=inch(0.75), material="copper",
            elevations=(inch(53.5), inch(53.3), inch(6))),
]

MAIN_EQUIPMENT = [
    # The stand's base: 4" of concrete on stone, 2" over grade, under the stand's feet.
    Slab(uid="TPG9W1KXEH", tag="SL-M-HP-PAD", kind="pour", assembly="HP_PAD_ON_GRADE", thickness=inch(4),
         outline=(pt(inch(390), inch(324)), pt(inch(430), inch(324)), pt(inch(430), inch(360)),
                  pt(inch(390), inch(360))),
         top_elevation=inch(-22)),
    # The 18" stand: a leg under each cabinet corner, wedge-anchored to the pad.
    Post(uid="XHTCE1H1K7", tag="PT-M-HP-L1", position=pt(inch(398), inch(330)), size="2.0x2.0", height=inch(18),
         supported_by="SL-M-HP-PAD", carries="EQ-M-HP-OD", product_ref="PROD-HP-STAND-QSTD3000",
         assembly="HP_STAND_18"),
    Post(uid="D5PCDGJDPY", tag="PT-M-HP-L2", position=pt(inch(422), inch(330)), size="2.0x2.0", height=inch(18),
         supported_by="SL-M-HP-PAD", carries="EQ-M-HP-OD", product_ref="PROD-HP-STAND-QSTD3000",
         assembly="HP_STAND_18"),
    Post(uid="F9TS4D8149", tag="PT-M-HP-L3", position=pt(inch(398), inch(354)), size="2.0x2.0", height=inch(18),
         supported_by="SL-M-HP-PAD", carries="EQ-M-HP-OD", product_ref="PROD-HP-STAND-QSTD3000",
         assembly="HP_STAND_18"),
    Post(uid="JP745AS60E", tag="PT-M-HP-L4", position=pt(inch(422), inch(354)), size="2.0x2.0", height=inch(18),
         supported_by="SL-M-HP-PAD", carries="EQ-M-HP-OD", product_ref="PROD-HP-STAND-QSTD3000",
         assembly="HP_STAND_18"),
    # North yard behind the kitchen, under the WIC, clear of WW-B-EGRESS (x 28'-32') and the
    # electrical lane's disconnect (x 31'-10"). On an 18" DiversiTech QSTD3000 stand (rating:
    # plan/mep_types.HP_STAND_PRODUCT; unit weight: the library type's source) over snow; defrost water falls on the pad's stone, no walk here.
    # GLZS5 wants 10/10/18/20" clear: 10 1/2" off DS-NE behind it, 13 1/2" off the siding.
    Equipment(uid="2QGMAZTHQ9", tag="EQ-M-HP-OD", kind=EquipmentKind.HEAT_PUMP,
              position=pt(inch(410), inch(342)),
              type_ref="EQ-T-GOODMAN-GLZS5BA2410A", footprint=(inch(29), inch(29)), circuit="CKT-HP",
              mount=Mount(kind=MountKind.FLOOR, elevation=inch(-4))),
    # The furnace's pair on the west gable (plan/furnace_vent.py), out the rim at y=3'-5" and
    # 2'-4 3/4" and turned up outside (IOG-2029A Fig. 19): the intake snorkels to 30" over
    # grade, its crown 12" under the flue's end; 2' clear of WIN-102, 15" of FX-HB-WEST.
    Equipment(uid="AD0B9ZE0MQ", tag="EQ-M-VT-FURN-EX", kind=EquipmentKind.VENT_TERMINAL,
              type_ref="EQ-T-PVC-TERMINAL-2", footprint=(inch(3), inch(4)), vent_of_ref="EQ-B-FURNACE", vent_role="exhaust",
              mount=Mount(kind=MountKind.WALL, elevation=inch(27.25)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-104S", face="right", distance_from_start=inch(115),
                  normal_gap=inch(4.5), rotation_offset=deg(0)))),
    Equipment(uid="HPJ7J3DV8C", tag="EQ-M-VT-FURN-IN", kind=EquipmentKind.VENT_TERMINAL,
              type_ref="EQ-T-PVC-TERMINAL-2", footprint=(inch(3), inch(4)), vent_of_ref="EQ-B-FURNACE", vent_role="intake",
              mount=Mount(kind=MountKind.WALL, elevation=inch(6)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-104S", face="right", distance_from_start=inch(133.5),
                  normal_gap=inch(0), rotation_offset=deg(0)))),
]

# The dryer is a ventless heat pump (APPL-DRYER-HP): no M1502 duct.
DUCTS = []
