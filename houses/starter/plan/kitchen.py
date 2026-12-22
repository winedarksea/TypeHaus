# haus: editable
# The kitchen (decision #181, notes/starter_basis.md section 20): a U round an open floor.
#
#   north  drawers 36 | drawers 36 | RANGE 30 | trays 15      (WIN-108 over the drawers)
#   west   DW 24 | sink 36 | waste 15       east  landing 18 | fridge bay 36 1/4 | chase
#
# No island and no carousels: the centre stays open and both dead corners are empty under a
# top carried on cleats. The pantry and broom cupboard stand south of D-108, where the
# groceries come in. Types and products: plan/kitchen_types.py.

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
            drain_position=pt(inch(258.5), inch(243.875))),
    Furniture(uid="SJCMHGJVMX", tag="FU-Kit-WASTE", type_ref="KIT-WASTE-B15", room="RM-Kitchen",
              position=pt(inch(261.375), inch(269.375)), rotation=deg(90)),
    Furniture(uid="TM9F1RQ816", tag="FU-Kit-FILL-W", type_ref="KIT-FILLER-3_5", room="RM-Kitchen",
              position=pt(inch(261.375), inch(278.625)), rotation=deg(90)),
    # North, west to east.
    Furniture(uid="154F8Z324F", tag="FU-Kit-FILL-NW", type_ref="KIT-FILLER-4_875", room="RM-Kitchen",
              position=pt(inch(276.5625), inch(293.99)), rotation=deg(0)),
    Furniture(uid="NA4XWR974Q", tag="FU-Kit-DRAWERS-W", type_ref="KIT-DRAWERS-B36", room="RM-Kitchen",
              position=pt(inch(297), inch(293.99)), rotation=deg(0)),
    Furniture(uid="3YS9XQQM8N", tag="FU-Kit-DRAWERS-E", type_ref="KIT-DRAWERS-B36", room="RM-Kitchen",
              position=pt(inch(333), inch(293.99)), rotation=deg(0)),
    Appliance(uid="ZCPVYNP05W", tag="AP-Kitchen-RANGE", type_ref="APPL-ELECTRIC-RANGE", room="RM-Kitchen",
              position=pt(inch(366), inch(290.99)), rotation=deg(0), plugs_into=("ED-Kitchen-RC240",)),
    Furniture(uid="7P6TVA2V7E", tag="FU-Kit-TRAYS", type_ref="KIT-B15", room="RM-Kitchen",
              position=pt(inch(388.5), inch(293.99)), rotation=deg(0)),
    Furniture(uid="VWZ6HCHTRS", tag="FU-Kit-FILL-NE", type_ref="KIT-FILLER-4_875", room="RM-Kitchen",
              position=pt(inch(398.4375), inch(293.99)), rotation=deg(0)),
    # East, north to south: groceries land beside the refrigerator, whose door hinges south.
    Furniture(uid="3P09CJG8H0", tag="FU-Kit-FILL-E", type_ref="KIT-FILLER-4_875", room="RM-Kitchen",
              position=pt(inch(413.99), inch(277.9375)), rotation=deg(-90)),
    Furniture(uid="RNPPZBWTRX", tag="FU-Kit-LANDING", type_ref="KIT-B18", room="RM-Kitchen",
              position=pt(inch(413.99), inch(266.5)), rotation=deg(-90)),
    Appliance(uid="4E8TD50SGN", tag="AP-Kitchen-FRIDGE", type_ref="APPL-REFRIGERATOR-33", room="RM-Kitchen",
              position=pt(inch(408.5), inch(239.375)), rotation=deg(-90), door_hinge="right"),
]

# 40" uppers to within 2 1/2" of the ceiling, over an 18" backsplash.
UPPERS = [
    Furniture(uid="JKGCRB7VKM", tag="FU-Kit-W-1", type_ref="KIT-W24-40", room="RM-Kitchen",
              mount=Mount(kind=MountKind.WALL, elevation=inch(54)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-131", face="right", distance_from_start=inch(15.875),
                  normal_gap=inch(0), rotation_offset=deg(0)))),
    Furniture(uid="X9SRRHJJ3S", tag="FU-Kit-W-2", type_ref="KIT-W36-40", room="RM-Kitchen",
              mount=Mount(kind=MountKind.WALL, elevation=inch(54)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-131", face="right", distance_from_start=inch(45.875),
                  normal_gap=inch(0), rotation_offset=deg(0)))),
    Furniture(uid="5SKDBGSTAV", tag="FU-Kit-W-3", type_ref="KIT-W15-40", room="RM-Kitchen",
              mount=Mount(kind=MountKind.WALL, elevation=inch(54)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-131", face="right", distance_from_start=inch(71.375),
                  normal_gap=inch(0), rotation_offset=deg(0)))),
    Furniture(uid="95NEHNFTXV", tag="FU-Kit-N-1", type_ref="KIT-W24-40", room="RM-Kitchen",
              mount=Mount(kind=MountKind.WALL, elevation=inch(54)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-103K", face="left", distance_from_start=inch(93),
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
    Furniture(uid="SR4MTFHHPH", tag="FU-Kit-N-3", type_ref="KIT-W24-40", room="RM-Kitchen",
              mount=Mount(kind=MountKind.WALL, elevation=inch(54)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-103E", face="left", distance_from_start=inch(39),
                  normal_gap=inch(0), rotation_offset=deg(180)))),
    Furniture(uid="AG6478ZH5R", tag="FU-Kit-E-1", type_ref="KIT-W18-40", room="RM-Kitchen",
              mount=Mount(kind=MountKind.WALL, elevation=inch(54)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-102", face="left", distance_from_start=inch(266.5),
                  normal_gap=inch(0), rotation_offset=deg(180)))),
    # That cabinet stands alone over one stud, so its rail takes a flat 2x6 too.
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
]

# Laminate, 25 5/8" deep, square edge. Two tops meet square at each corner, on the cleats.
COUNTERTOPS = [
    Countertop(uid="HQNRZKHW4S", tag="CT-Kit-NW", hosts=("FU-Kit-DRAWERS-E", "FU-Kit-DRAWERS-W"),
               material_ref="laminate-counter", thickness=inch(1.5), overhang=inch(1.625), length=inch(101.625)),
    Countertop(uid="HA2M4E1TMC", tag="CT-Kit-NE", hosts=("FU-Kit-TRAYS", "FU-Kit-FILL-NE"),
               material_ref="laminate-counter", thickness=inch(1.5), overhang=inch(1.625), length=inch(44.99)),
    Countertop(uid="PBKSAJ7F6A", tag="CT-Kit-W", hosts=("FU-Kit-DW-PANEL", "AP-Kitchen-DW", "FU-Kit-SINK", "FU-Kit-WASTE", "FU-Kit-FILL-W"),
               cutouts=("FX-Kitchen-SINK",),
               material_ref="laminate-counter", thickness=inch(1.5), overhang=inch(1.625), length=inch(79.99)),
    Countertop(uid="JMYAJSZCVY", tag="CT-Kit-E", hosts=("FU-Kit-LANDING", "FU-Kit-FILL-E"),
               material_ref="laminate-counter", thickness=inch(1.5), overhang=inch(1.625), length=inch(22.865)),
]

# Tile, counter to uppers.
BACKSPLASH = [
    WallPaneling(uid="MG9VS5B2NW", tag="WP-Kit-BACKSPLASH", room="RM-Kitchen", material_ref="tile-wall-white",
                 offset=inch(36), height=inch(18), thickness=inch(0.375),
                 spans=(PanelingSpan(wall_ref="W-131", start=inch(2.375), length=inch(105.6)),
                        PanelingSpan(wall_ref="W-103K", start=inch(0), length=inch(124.6)),
                        PanelingSpan(wall_ref="W-103E", start=inch(6), length=inch(52)),
                        PanelingSpan(wall_ref="W-102", start=inch(257.5), length=inch(48.49)))),
]

# Task light at the uppers' front edge, on its own switch at D-108.
TASK_LIGHTS = [
    LightRun(uid="APEJ4WAMVP", tag="LR-Kit-W", type_ref="ED-T-LT-UNDERCAB", room="RM-Kitchen",
             path=(pt(inch(262.5), inch(203)), pt(inch(262.5), inch(275.5))),
             circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW4",), aperture="down",
             mount=Mount(kind=MountKind.WALL, elevation=inch(53))),
    LightRun(uid="H4B7G7XCPE", tag="LR-Kit-N1", type_ref="ED-T-LT-UNDERCAB", room="RM-Kitchen",
             path=(pt(inch(270), inch(292.9)), pt(inch(292), inch(292.9))),
             circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW4",), aperture="down",
             mount=Mount(kind=MountKind.WALL, elevation=inch(53))),
    LightRun(uid="EDCYPJJNPM", tag="LR-Kit-N2", type_ref="ED-T-LT-UNDERCAB", room="RM-Kitchen",
             path=(pt(inch(328), inch(292.9)), pt(inch(350), inch(292.9))),
             circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW4",), aperture="down",
             mount=Mount(kind=MountKind.WALL, elevation=inch(53))),
    LightRun(uid="AFRAJXNTQT", tag="LR-Kit-N3", type_ref="ED-T-LT-UNDERCAB", room="RM-Kitchen",
             path=(pt(inch(382), inch(292.9)), pt(inch(404), inch(292.9))),
             circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW4",), aperture="down",
             mount=Mount(kind=MountKind.WALL, elevation=inch(53))),
    LightRun(uid="MP9KWT5K8F", tag="LR-Kit-E", type_ref="ED-T-LT-UNDERCAB", room="RM-Kitchen",
             path=(pt(inch(412.9), inch(258.5)), pt(inch(412.9), inch(274.5))),
             circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW4",), aperture="down",
             mount=Mount(kind=MountKind.WALL, elevation=inch(53))),
]

KITCHEN = [*BASES, *UPPERS, *PANTRY, *COUNTERTOPS, *BACKSPLASH, *TASK_LIGHTS]
