# haus: editable
# The kitchen (decisions #181, #185; notes/starter_basis.md section 20): a U round an open floor.
#
#   west   DW 24 | sink 36 | filler 6 1/8 | NW carousel 38
#   north  waste 15 | drawers 36 | trays 12 | RANGE 30 | filler 7 | NE carousel 38
#   east   base 12 | fridge bay 34 3/4 | chase
#
# WIN-108 is over the drawers. No island: the centre stays open. The pantry and broom
# cupboards stand south of D-108, where the groceries come in. Types and products:
# plan/kitchen_types.py.

from typehaus import (Appliance, Countertop, Fixture, Furniture, LightRun, Location, Mount,
                      MountKind, PanelingSpan, WallAttachment, WallBacking, WallPaneling, deg, inch, pt)

BASES = [
    # West, south to north from the stair wall.
    Furniture(uid="C5N9B02XRW", tag="FU-Kit-DW-PANEL", type_ref="KIT-FILLER-1_5", room="RM-Kitchen",
              position=pt(inch(261.375), inch(201.125)), rotation=deg(90)),
    Appliance(uid="3C4ZKB792B", tag="AP-Kitchen-DW", type_ref="APPL-DISHWASHER", room="RM-Kitchen",
              position=pt(inch(261.375), inch(213.875)), rotation=deg(90),
              plugs_into=("ED-Kitchen-RC16",)),
    Furniture(uid="8QF4M7KHF3", tag="FU-Kit-SINK", type_ref="KIT-SINK-B36", room="RM-Kitchen",
              position=pt(inch(261.375), inch(243.875)), rotation=deg(90)),
    Fixture(uid="A80FNVVC1S", tag="FX-Kitchen-SINK", type_ref="FX-KITCHEN-SINK-33-DROPIN", room="RM-Kitchen",
            position=pt(inch(262), inch(243.875)), rotation=deg(90), wall_ref="W-131",
            mount=Mount(kind=MountKind.FLOOR, elevation=inch(26)),  # borne by the top, off the wall
            drain_position=pt(inch(258.5), inch(243.875))),
    Furniture(uid="TM9F1RQ816", tag="FU-Kit-FILL-W", type_ref="KIT-FILLER-6_125", room="RM-Kitchen",
              position=pt(inch(261.375), inch(264.9325)), rotation=deg(90)),
    # North, west to east: each carousel turns the corner.
    Furniture(uid="KMV4H48GY9", tag="FU-Kit-CORNER-NW", type_ref="KIT-CORNER-B38", room="RM-Kitchen",
              position=pt(inch(268.375), inch(286.99)), rotation=deg(90)),
    Furniture(uid="SJCMHGJVMX", tag="FU-Kit-WASTE", type_ref="KIT-WASTE-B15", room="RM-Kitchen",
              position=pt(inch(294.875), inch(293.99)), rotation=deg(0)),
    Furniture(uid="3YS9XQQM8N", tag="FU-Kit-DRAWERS", type_ref="KIT-DRAWERS-B36", room="RM-Kitchen",
              position=pt(inch(320.375), inch(293.99)), rotation=deg(0)),
    Furniture(uid="7P6TVA2V7E", tag="FU-Kit-TRAYS", type_ref="KIT-B12", room="RM-Kitchen",
              position=pt(inch(344.375), inch(293.99)), rotation=deg(0)),
    Furniture(uid="EQTHWVXFDV", tag="FU-Kit-RANGE-PANEL", type_ref="KIT-FILLER-0_625", room="RM-Kitchen",
              position=pt(inch(350.6875), inch(293.99)), rotation=deg(0)),
    Appliance(uid="ZCPVYNP05W", tag="AP-Kitchen-RANGE", type_ref="APPL-ELECTRIC-RANGE", room="RM-Kitchen",
              position=pt(inch(366), inch(290.99)), rotation=deg(0), plugs_into=("ED-Kitchen-RC240",)),
    Furniture(uid="VWZ6HCHTRS", tag="FU-Kit-FILL-NE", type_ref="KIT-FILLER-7", room="RM-Kitchen",
              position=pt(inch(384.495), inch(293.99)), rotation=deg(0)),
    Furniture(uid="9EFX6KWFA6", tag="FU-Kit-CORNER-NE", type_ref="KIT-CORNER-B38", room="RM-Kitchen",
              position=pt(inch(406.99), inch(286.99)), rotation=deg(0)),
    # East, north to south: groceries land beside the refrigerator, whose door hinges south.
    Furniture(uid="0S7RWH70CE", tag="FU-Kit-LANDING", type_ref="KIT-B12", room="RM-Kitchen",
              position=pt(inch(413.99), inch(261.99)), rotation=deg(-90)),
    Appliance(uid="4E8TD50SGN", tag="AP-Kitchen-FRIDGE", type_ref="APPL-REFRIGERATOR-33", room="RM-Kitchen",
              position=pt(inch(408.5), inch(238.625)), rotation=deg(-90), door_hinge="right"),
]

# Uppers top out at 94", 2 1/2" under the ceiling: 40" boxes over an 18" splash, 20" over the sink.
UPPERS = [
    Furniture(uid="JKGCRB7VKM", tag="FU-Kit-W-1", type_ref="KIT-W24-40", room="RM-Kitchen",
              mount=Mount(kind=MountKind.WALL, elevation=inch(54)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-131", face="right", distance_from_start=inch(15.875),
                  normal_gap=inch(0), rotation_offset=deg(0)))),
    Furniture(uid="X9SRRHJJ3S", tag="FU-Kit-W-2", type_ref="KIT-W36-20", room="RM-Kitchen",
              mount=Mount(kind=MountKind.WALL, elevation=inch(74)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-131", face="right", distance_from_start=inch(45.875),
                  normal_gap=inch(0), rotation_offset=deg(0)))),
    Furniture(uid="5SKDBGSTAV", tag="FU-Kit-W-3", type_ref="KIT-W18-40", room="RM-Kitchen",
              mount=Mount(kind=MountKind.WALL, elevation=inch(54)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-131", face="right", distance_from_start=inch(72.875),
                  normal_gap=inch(0), rotation_offset=deg(0)))),
    Furniture(uid="E7H5VXSD0C", tag="FU-Kit-CORNER-W-NW", type_ref="KIT-CORNER-W26-40", room="RM-Kitchen",
              mount=Mount(kind=MountKind.WALL, elevation=inch(54)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-131", face="right", distance_from_start=inch(94.99),
                  normal_gap=inch(0), rotation_offset=deg(0)))),
    Furniture(uid="95NEHNFTXV", tag="FU-Kit-N-1", type_ref="KIT-W15-40", room="RM-Kitchen",
              mount=Mount(kind=MountKind.WALL, elevation=inch(54)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-103K", face="left", distance_from_start=inch(91.125),
                  normal_gap=inch(0), rotation_offset=deg(180)))),
    Furniture(uid="FGZB51GYZ3", tag="FU-Kit-N-2", type_ref="KIT-W24-40", room="RM-Kitchen",
              mount=Mount(kind=MountKind.WALL, elevation=inch(54)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-103K", face="left", distance_from_start=inch(35),
                  normal_gap=inch(0), rotation_offset=deg(180)))),
    Furniture(uid="5Z1QV79EQ4", tag="FU-Kit-N-HOOD", type_ref="KIT-W30-30", room="RM-Kitchen",
              mount=Mount(kind=MountKind.WALL, elevation=inch(64)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-103K", face="left", distance_from_start=inch(8),
                  normal_gap=inch(0), rotation_offset=deg(180)))),
    Furniture(uid="SR4MTFHHPH", tag="FU-Kit-N-3", type_ref="KIT-W18-40", room="RM-Kitchen",
              mount=Mount(kind=MountKind.WALL, elevation=inch(54)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-103E", face="left", distance_from_start=inch(42),
                  normal_gap=inch(0), rotation_offset=deg(180)))),
    # Screwed to N-3's side, not to the wall.
    Furniture(uid="4G87EQ5Q6E", tag="FU-Kit-N-FILL", type_ref="KIT-FILLER-W1-40", room="RM-Kitchen",
              position=pt(inch(399.495), inch(298.49)), rotation=deg(0),
              mount=Mount(kind=MountKind.FLOOR, elevation=inch(54))),
    Furniture(uid="RDAWGHTY1G", tag="FU-Kit-CORNER-W-NE", type_ref="KIT-CORNER-W26-40", room="RM-Kitchen",
              mount=Mount(kind=MountKind.WALL, elevation=inch(54)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-103E", face="left", distance_from_start=inch(19.01),
                  normal_gap=inch(0), rotation_offset=deg(180)))),
    Furniture(uid="AG6478ZH5R", tag="FU-Kit-E-1", type_ref="KIT-W18-40", room="RM-Kitchen",
              mount=Mount(kind=MountKind.WALL, elevation=inch(54)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-102", face="left", distance_from_start=inch(270.98),
                  normal_gap=inch(0), rotation_offset=deg(180)))),
    # One stud falls behind each of these two rails, so each takes a flat 2x6 too.
    WallBacking(uid="EMJAB62KF0", tag="BK-Kit-N-1", wall_ref="W-103K", face="left", start=inch(82), length=inch(30),
                elevation=inch(88), height=inch(5.5), profile="2x6", material_ref="spf",
                purpose="FU-Kit-N-1 suspension rail"),
    WallBacking(uid="2X4N8BHCNH", tag="BK-Kit-E-1", wall_ref="W-102", face="left", start=inch(256), length=inch(32),
                elevation=inch(88), height=inch(5.5), profile="2x6", material_ref="spf",
                purpose="FU-Kit-E-1 suspension rail"),
    # 23" over the cooktop (18-24" by the sheet), ducted straight out the bay behind it.
    Appliance(uid="RN950Q59E5", tag="AP-Kitchen-HOOD", type_ref="APPL-BROAN-BKSH130", room="RM-Kitchen",
              mount=Mount(kind=MountKind.WALL, elevation=inch(59)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-103K", face="left", distance_from_start=inch(8),
                  normal_gap=inch(0), rotation_offset=deg(180)))),
]

# Shallow, so the walk from D-108 to the table stays open.
PANTRY = [
    Furniture(uid="37Y043EW9Z", tag="FU-Kit-PANTRY", type_ref="KIT-HIGH18-80-D15", room="RM-Kitchen",
              position=pt(inch(418.24), inch(122)), rotation=deg(-90)),
    Furniture(uid="492QH4YABQ", tag="FU-Kit-BROOM", type_ref="KIT-HIGH18-80-D15", room="RM-Kitchen",
              position=pt(inch(418.24), inch(140)), rotation=deg(-90)),
    Furniture(uid="3ENQHRCYDH", tag="FU-Kit-PANTRY-2", type_ref="KIT-HIGH18-80-D15", room="RM-Kitchen",
              position=pt(inch(418.24), inch(104)), rotation=deg(-90)),
    Furniture(uid="RJV24ERAYH", tag="FU-Kit-PANTRY-3", type_ref="KIT-HIGH18-80-D15", room="RM-Kitchen",
              position=pt(inch(418.24), inch(86)), rotation=deg(-90)),
]

# Laminate, 25 5/8" deep, square edge. An L turns each corner; the west top butts the NW one.
COUNTERTOPS = [
    Countertop(uid="HQNRZKHW4S", tag="CT-Kit-NW", hosts=("FU-Kit-CORNER-NW", "FU-Kit-WASTE", "FU-Kit-DRAWERS", "FU-Kit-TRAYS", "FU-Kit-RANGE-PANEL"),
               material_ref="laminate-counter", thickness=inch(1.5), overhang=inch(1.625)),
    Countertop(uid="HA2M4E1TMC", tag="CT-Kit-NE", hosts=("FU-Kit-FILL-NE", "FU-Kit-CORNER-NE", "FU-Kit-LANDING"),
               material_ref="laminate-counter", thickness=inch(1.5), overhang=inch(1.625)),
    Countertop(uid="PBKSAJ7F6A", tag="CT-Kit-W", hosts=("FU-Kit-DW-PANEL", "AP-Kitchen-DW", "FU-Kit-SINK", "FU-Kit-FILL-W"),
               cutouts=("FX-Kitchen-SINK",),
               material_ref="laminate-counter", thickness=inch(1.5), overhang=inch(1.625)),
]

# Tile, counter to uppers, and on up to the hood and the shorter cabinet over the sink.
BACKSPLASH = [
    WallPaneling(uid="MG9VS5B2NW", tag="WP-Kit-BACKSPLASH", room="RM-Kitchen", material_ref="tile-wall-white",
                 offset=inch(36), height=inch(18), thickness=inch(0.375),
                 spans=(PanelingSpan(wall_ref="W-131", start=inch(2.375), length=inch(105.6)),
                        PanelingSpan(wall_ref="W-103K", start=inch(0), length=inch(124.6)),
                        PanelingSpan(wall_ref="W-103E", start=inch(6), length=inch(52)),
                        PanelingSpan(wall_ref="W-102", start=inch(256), length=inch(49.99)))),
    WallPaneling(uid="XW81J378SR", tag="WP-Kit-SPLASH-SINK", room="RM-Kitchen", material_ref="tile-wall-white",
                 offset=inch(54), height=inch(20), thickness=inch(0.375),
                 spans=(PanelingSpan(wall_ref="W-131", start=inch(27.875), length=inch(36)),)),
    WallPaneling(uid="RAEXVNF4BZ", tag="WP-Kit-SPLASH-RANGE", room="RM-Kitchen", material_ref="tile-wall-white",
                 offset=inch(54), height=inch(5), thickness=inch(0.375),
                 spans=(PanelingSpan(wall_ref="W-103K", start=inch(0), length=inch(23)),
                        PanelingSpan(wall_ref="W-103E", start=inch(51), length=inch(7)))),
]

# Task light at each upper's front edge, on its own switch at D-108.
TASK_LIGHTS = [
    LightRun(uid="APEJ4WAMVP", tag="LR-Kit-W", type_ref="ED-T-LT-UNDERCAB", room="RM-Kitchen",
             path=(pt(inch(262.5), inch(203)), pt(inch(262.5), inch(224.5))),
             circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW4",), aperture="down",
             mount=Mount(kind=MountKind.WALL, elevation=inch(53))),
    LightRun(uid="MSHE11HJXD", tag="LR-Kit-W-SINK", type_ref="ED-T-LT-UNDERCAB", room="RM-Kitchen",
             path=(pt(inch(262.5), inch(228)), pt(inch(262.5), inch(259.5))),
             circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW4",), aperture="down",
             mount=Mount(kind=MountKind.WALL, elevation=inch(73))),
    LightRun(uid="V23T5EGKR9", tag="LR-Kit-W2", type_ref="ED-T-LT-UNDERCAB", room="RM-Kitchen",
             path=(pt(inch(262.5), inch(263)), pt(inch(262.5), inch(278.5))),
             circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW4",), aperture="down",
             mount=Mount(kind=MountKind.WALL, elevation=inch(53))),
    LightRun(uid="H4B7G7XCPE", tag="LR-Kit-N1", type_ref="ED-T-LT-UNDERCAB", room="RM-Kitchen",
             path=(pt(inch(276.5), inch(292.9)), pt(inch(289.5), inch(292.9))),
             circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW4",), aperture="down",
             mount=Mount(kind=MountKind.WALL, elevation=inch(53))),
    LightRun(uid="EDCYPJJNPM", tag="LR-Kit-N2", type_ref="ED-T-LT-UNDERCAB", room="RM-Kitchen",
             path=(pt(inch(328), inch(292.9)), pt(inch(350), inch(292.9))),
             circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW4",), aperture="down",
             mount=Mount(kind=MountKind.WALL, elevation=inch(53))),
    LightRun(uid="AFRAJXNTQT", tag="LR-Kit-N3", type_ref="ED-T-LT-UNDERCAB", room="RM-Kitchen",
             path=(pt(inch(382), inch(292.9)), pt(inch(398), inch(292.9))),
             circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW4",), aperture="down",
             mount=Mount(kind=MountKind.WALL, elevation=inch(53))),
    LightRun(uid="MP9KWT5K8F", tag="LR-Kit-E", type_ref="ED-T-LT-UNDERCAB", room="RM-Kitchen",
             path=(pt(inch(412.9), inch(263)), pt(inch(412.9), inch(279))),
             circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW4",), aperture="down",
             mount=Mount(kind=MountKind.WALL, elevation=inch(53))),
]

KITCHEN = [*BASES, *UPPERS, *PANTRY, *COUNTERTOPS, *BACKSPLASH, *TASK_LIGHTS]
