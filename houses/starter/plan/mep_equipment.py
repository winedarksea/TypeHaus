# haus: editable
# The mechanical room, the outdoor unit and the combustion terminals (P6, decision #165).
#
# Dual fuel: a 40 kBtu/h 96% furnace with a 2-ton cased coil on it, backed onto a 2-ton heat
# pump outdoors. The heat pump runs down to the 20 F switchover, the furnace below. A
# 40 gal power-vent water heater and a 130 cfm ERV sit beside the furnace, south of the stair.
# Both burners vent through the side wall on 2" PVC (no chimney), so Table 501.4.1 is column A.

from typehaus import (DuctRun, DuctSystem, Equipment, EquipmentKind, Mount, MountKind, PipeRun,
                      PipeSystem, Slab, WallBacking, deg, degF, inch, pt)
from typehaus.model import Location, WallAttachment

BASEMENT_EQUIPMENT = [
    # Front (service side) faces north into the open basement: 24" clear for service.
    Equipment(uid="BKECHTAKS0", tag="EQ-B-FURNACE", kind=EquipmentKind.FURNACE,
              position=pt(inch(190), inch(40)), rotation=deg(180), room="RM-Basement",
              type_ref="EQ-T-GOODMAN-GM9S960403AN", footprint=(inch(17.5), inch(28.75)), circuit="CKT-FURNACE",
              outdoor_ref="EQ-M-HP-OD", switchover_temp=degF(20),
              zone_rooms=("RM-Basement", "RM-Main", "RM-Bed1", "RM-Bed1-CL", "RM-Linen",
                          "RM-Mud", "RM-Mud-CL", "RM-Bath1", "RM-Kitchen", "RM-Bed2",
                          "RM-Bed3", "RM-Bath2", "RM-Upper-Hall", "RM-Linen2"),
              # IMC 307.2.3: the coil sits over the furnace, so its overflow switch cuts the
              # furnace's 24 V (and through it the heat pump's call).
              float_switch_ref="EQ-B-FURNACE"),
    Equipment(uid="PAKPEH9TBC", tag="EQ-B-COIL", kind=EquipmentKind.AIR_HANDLER,
              position=pt(inch(190), inch(40)), rotation=deg(180), room="RM-Basement",
              type_ref="EQ-T-GOODMAN-CAPTA2422B3", footprint=(inch(17.5), inch(21)), installed_in_ref="EQ-B-FURNACE",
              outdoor_ref="EQ-M-HP-OD", float_switch_ref="EQ-B-FURNACE",
              mount=Mount(kind=MountKind.FLOOR, elevation=inch(34.625))),
    Equipment(uid="1VHSKZ21P0", tag="EQ-B-WH", kind=EquipmentKind.WATER_HEATER,
              position=pt(inch(140), inch(36)), rotation=deg(180), room="RM-Basement",
              type_ref="EQ-T-RHEEM-XG40T06PV40UO", footprint=(inch(19.75), inch(19.75)), circuit="CKT-MECH",
              # On the slab: UPC 507.5's pan is not required (MN 4714 keeps 507.1-507.5).
              relief_discharge_ref="PR-B-WH-TPR"),
    # Interlocked with the furnace blower: it shares its return (1322.0403 R403.5).
    Equipment(uid="7BVKYG466N", tag="EQ-B-ERV", kind=EquipmentKind.ERV,
              position=pt(inch(240), inch(36)), rotation=deg(180), room="RM-Basement",
              type_ref="EQ-T-BROAN-B130E65RT", footprint=(inch(16.125), inch(21)), circuit="CKT-MECH",
              blower_interlock_ref="EQ-B-FURNACE"),
    # Fresh air joins the return here, upstream of the filter, blower and coil (#125).
    Equipment(uid="ZVSSXXPN8F", tag="EQ-B-RET-BOX", kind=EquipmentKind.MIXING_BOX,
              position=pt(inch(170), inch(39)), room="RM-Basement",
              type_ref="EQ-T-RETURN-BOX", footprint=(inch(16), inch(26)),
              mount=Mount(kind=MountKind.FLOOR)),
]

# UPC 608.5 (MN 4714.0608): full size, down, ending within 18" of the floor.
PIPES = [
    PipeRun(uid="MFD5Z26MZ9", tag="PR-B-WH-TPR", system=PipeSystem.DRAIN, sanitary=False,
            path=(pt(inch(149.9), inch(40)), pt(inch(151.5), inch(40)), pt(inch(151.5), inch(40))),
            diameter=inch(0.75), material="copper",
            elevations=(inch(53.5), inch(53.3), inch(6))),
]

MAIN_EQUIPMENT = [
    # The range hood's screws land in a flat 2x6 across the studs behind it.
    WallBacking(uid="HQQJPX5SHR", tag="BK-M-HOOD", wall_ref="W-101E", face="left", start=inch(79.25),
                length=inch(49.5), elevation=inch(66), height=inch(5.5), profile="2x6",
                material_ref="spf", purpose="AP-Kitchen-HOOD"),
    Slab(uid="TPG9W1KXEH", tag="SL-M-HP-PAD", kind="pour", assembly="HP_PAD_ON_GRADE", thickness=inch(4),
         outline=(pt(inch(444), inch(62)), pt(inch(480), inch(62)), pt(inch(480), inch(98)),
                  pt(inch(444), inch(98))),
         top_elevation=inch(-22)),
    # East yard, on its pad 2" over grade (grade is -2'): GLZS5 wants 10/10/18/20" clear.
    Equipment(uid="2QGMAZTHQ9", tag="EQ-M-HP-OD", kind=EquipmentKind.HEAT_PUMP,
              position=pt(inch(462), inch(80)), rotation=deg(-90),
              type_ref="EQ-T-GOODMAN-GLZS5BA2410A", footprint=(inch(29), inch(29)), circuit="CKT-HP",
              mount=Mount(kind=MountKind.FLOOR, elevation=inch(-22))),
    # The furnace's pair on the front wall, 12" apart, 30" over grade, clear of WIN-101 and
    # D-101 by the maker's 12". The water heater's power-vent end is on the west wall, 10'+
    # from the furnace intake and 4' clear of WIN-102's jamb (IFGC 503.8 items 2-3).
    Equipment(uid="AD0B9ZE0MQ", tag="EQ-M-VT-FURN-EX", kind=EquipmentKind.VENT_TERMINAL,
              type_ref="EQ-T-PVC-TERMINAL-2", footprint=(inch(3), inch(4)), vent_of_ref="EQ-B-FURNACE", vent_role="exhaust",
              mount=Mount(kind=MountKind.WALL, elevation=inch(6)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-101W", face="right", distance_from_start=inch(100),
                  normal_gap=inch(0), rotation_offset=deg(0)))),
    Equipment(uid="HPJ7J3DV8C", tag="EQ-M-VT-FURN-IN", kind=EquipmentKind.VENT_TERMINAL,
              type_ref="EQ-T-PVC-TERMINAL-2", footprint=(inch(3), inch(4)), vent_of_ref="EQ-B-FURNACE", vent_role="intake",
              mount=Mount(kind=MountKind.WALL, elevation=inch(6)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-101W", face="right", distance_from_start=inch(112),
                  normal_gap=inch(0), rotation_offset=deg(0)))),
    Equipment(uid="2SNPR96RQJ", tag="EQ-M-VT-WH-EX", kind=EquipmentKind.VENT_TERMINAL,
              type_ref="EQ-T-PVC-TERMINAL-2", footprint=(inch(3), inch(4)), vent_of_ref="EQ-B-WH", vent_role="exhaust",
              mount=Mount(kind=MountKind.WALL, elevation=inch(6)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-104S", face="right", distance_from_start=inch(16),
                  normal_gap=inch(0), rotation_offset=deg(0)))),
]

# M1502: 4" rigid metal, straight out through W-101's stud bay behind the dryer, wrapped
# where it runs in conditioned space by the envelope (1322 R403.3).
DUCTS = [
    DuctRun(uid="K1414TBPFE", tag="DU-M-DRYER", system=DuctSystem.DRYER,
            path=(pt(inch(272), inch(8)), pt(inch(272), inch(-1.1875))),
            diameter=inch(4), material="galvanized", elevations=(inch(12), inch(12)),
            insulation="2 1/4 in. R-8 wrap, vapour-sealed"),
]
