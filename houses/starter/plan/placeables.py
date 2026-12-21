# haus: editable
from typehaus import (Appliance, DeviceKind, DuctSystem, ElectricalDevice, Equipment,
                      EquipmentKind, Fixture, Furniture, Location, Mount, MountKind, Register,
                      WallAttachment, WallBacking, deg, ft, inch, m, pt)

# Canvas placement targets: the editor's Place tool appends furniture, fixtures, appliances,
# equipment, registers and devices here, one list per storey. The imports cover every name
# a placed object is written with, so a first placement never needs a hand edit.
# Rotation 0 puts an object's back at +y (project north).

MAIN_PLACEABLES = [
    # Bath 1 (3/4): the shower at the north end, WC and lavatory on the wet wall W-131.
    Fixture(uid="TNB1GH33DQ", tag="FX-Bath1-SHOWER", type_ref="FX-SHOWER-36", room="RM-Bath1",
            position=pt(inch(224.75), inch(288)), rotation=deg(0), wall_ref="W-131",
            drain_position=pt(inch(224.75), inch(288))),
    Fixture(uid="5B9JDHV3YZ", tag="FX-Bath1-WC", type_ref="FX-TOILET-STD", room="RM-Bath1",
            position=pt(inch(229), inch(250)), rotation=deg(-90), wall_ref="W-131"),
    Fixture(uid="5E66SN14HZ", tag="FX-Bath1-LAV", type_ref="FX-HAVBACK-30", room="RM-Bath1",
            position=pt(inch(231.75), inch(217)), rotation=deg(-90), wall_ref="W-131",
            mount=Mount(kind=MountKind.WALL, elevation=inch(8.375))),
    # A plain mirror centred on the vanity, under its light (plan/electrical.py).
    Furniture(uid="QEXCAEAED0", tag="FU-Bath1-MIRROR", type_ref="FT-MIRROR-PLAIN-24X30", room="RM-Bath1",
              mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-131", face="left", distance_from_start=inch(19),
                  normal_gap=inch(0), rotation_offset=deg(180)))),
    # 3/4" plywood stud to stud in the two bays behind the vanity rail and the glass (in
    # front of the soil stack; the vent's level leg runs at 44 1/2" between them).
    WallBacking(uid="N0GTHH9TEW", tag="BK-M-BATH1-MIRROR", wall_ref="W-131", face="left", start=inch(16.75),
                length=inch(14.5), elevation=inch(47), height=inch(32), profile="0.75x32.0",
                purpose="FU-Bath1-MIRROR cleat and clips"),
    WallBacking(uid="3B6FAV7B9W", tag="BK-M-BATH1-MIRROR-W", wall_ref="W-131", face="left", start=inch(3.25),
                length=inch(12), elevation=inch(47), height=inch(32), profile="0.75x32.0",
                purpose="FU-Bath1-MIRROR cleat and clips"),
    WallBacking(uid="3QPC46T4DW", tag="BK-M-BATH1-LAV", wall_ref="W-131", face="left", start=inch(16.75),
                length=inch(14.5), elevation=inch(8), height=inch(26), profile="0.75x26.0",
                purpose="FX-Bath1-LAV rail"),
    WallBacking(uid="EG7XA5VXT2", tag="BK-M-BATH1-LAV-W", wall_ref="W-131", face="left", start=inch(3.25),
                length=inch(12), elevation=inch(8), height=inch(26), profile="0.75x26.0",
                purpose="FX-Bath1-LAV rail"),
    # The entry: washer and dryer side by side on the front wall west of D-101 (under WIN-110),
    # the dryer a ventless heat pump draining to the washer's standpipe; boots and coats east.
    Appliance(uid="W6TXYJFDEH", tag="AP-Entry-WASHER", type_ref="APPL-WASHER", room="RM-Entry",
              position=pt(inch(182), inch(21)), rotation=deg(180)),
    Appliance(uid="F7YC8QPD39", tag="AP-Entry-DRYER", type_ref="APPL-DRYER-HP", room="RM-Entry",
              position=pt(inch(154), inch(21)), rotation=deg(180), plugs_into=("ED-Entry-RC240",)),
    Furniture(uid="A83E02W05N", tag="FU-Entry-BENCH", type_ref="FURN-M-MUD-BENCH", room="RM-Entry",
              position=pt(inch(233.5), inch(64)), rotation=deg(-90)),
    # Kitchen: sink and dishwasher on the wet wall, fridge and range on the east wall, the
    # hood ducted north out W-103E.
    Fixture(uid="A80FNVVC1S", tag="FX-Kitchen-SINK", type_ref="FX-KITCHEN-SINK-33", room="RM-Kitchen",
            position=pt(inch(258), inch(262)), rotation=deg(90), wall_ref="W-131",
            drain_position=pt(inch(260), inch(262))),
    Appliance(uid="3C4ZKB792B", tag="AP-Kitchen-DW", type_ref="APPL-DISHWASHER", room="RM-Kitchen",
              position=pt(inch(259), inch(234)), rotation=deg(90)),
    Appliance(uid="4E8TD50SGN", tag="AP-Kitchen-FRIDGE", type_ref="APPL-REFRIGERATOR", room="RM-Kitchen",
              position=pt(inch(409), inch(226)), rotation=deg(-90)),
    Appliance(uid="ZCPVYNP05W", tag="AP-Kitchen-RANGE", type_ref="APPL-ELECTRIC-RANGE", room="RM-Kitchen",
              position=pt(inch(413), inch(272)), rotation=deg(-90), plugs_into=("ED-Kitchen-RC240",)),
    Appliance(uid="RN950Q59E5", tag="AP-Kitchen-HOOD", type_ref="APPL-BROAN-BKSH130", room="RM-Kitchen",
              mount=Mount(kind=MountKind.WALL, elevation=inch(66)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-102", face="left", distance_from_start=inch(272),
                  normal_gap=inch(0), rotation_offset=deg(180)))),
    Furniture(uid="J6W74K152W", tag="FU-Dining-TABLE", type_ref="FURN-DINING-6", room="RM-Kitchen",
              position=pt(inch(336), inch(72)), rotation=deg(0)),
    # Living: the sofa backs on the bearing wall, facing the south window.
    Furniture(uid="M9QPV8MWTA", tag="FU-Living-SOFA", type_ref="FURN-SOFA-84", room="RM-Main",
              position=pt(inch(70), inch(135)), rotation=deg(0)),
    # Flex: a queen, headboard on the west wall, its egress casement in the north wall.
    Furniture(uid="1PWXMZSAJA", tag="FU-Flex-BED", type_ref="FURN-QUEEN-BED", room="RM-Flex",
              position=pt(inch(48), inch(200)), rotation=deg(90)),
]

UPPER_PLACEABLES = [
    # Bath 2 (shared), over Bath 1: the tub across the north end, drain at its east end.
    Fixture(uid="CM5F32609H", tag="FX-Bath2-TUB", type_ref="FX-TUBSHOWER-60", room="RM-Bath2",
            position=pt(inch(212.5), inch(291)), rotation=deg(0), wall_ref="W-255",
            drain_position=pt(inch(238), inch(291))),
    Fixture(uid="W27P340626", tag="FX-Bath2-WC", type_ref="FX-TOILET-STD", room="RM-Bath2",
            position=pt(inch(229), inch(250)), rotation=deg(-90), wall_ref="W-255"),
    Fixture(uid="F3YZ2Q0AE0", tag="FX-Bath2-LAV", type_ref="FX-HAVBACK-30", room="RM-Bath2",
            position=pt(inch(231.75), inch(217)), rotation=deg(-90), wall_ref="W-255",
            mount=Mount(kind=MountKind.WALL, elevation=inch(8.375))),
    Furniture(uid="CCZCS38294", tag="FU-Bath2-MIRROR", type_ref="FT-MIRROR-PLAIN-24X30", room="RM-Bath2",
              mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-255", face="left", distance_from_start=inch(19),
                  normal_gap=inch(0), rotation_offset=deg(180)))),
    WallBacking(uid="6NCVA746PV", tag="BK-U-BATH2-MIRROR", wall_ref="W-255", face="left", start=inch(16.75),
                length=inch(14.5), elevation=inch(47), height=inch(32), profile="0.75x32.0",
                purpose="FU-Bath2-MIRROR cleat and clips"),
    WallBacking(uid="8B44BVHT4B", tag="BK-U-BATH2-MIRROR-W", wall_ref="W-255", face="left", start=inch(3.25),
                length=inch(12), elevation=inch(47), height=inch(32), profile="0.75x32.0",
                purpose="FU-Bath2-MIRROR cleat and clips"),
    WallBacking(uid="9TME56PT90", tag="BK-U-BATH2-LAV", wall_ref="W-255", face="left", start=inch(16.75),
                length=inch(14.5), elevation=inch(8), height=inch(26), profile="0.75x26.0",
                purpose="FX-Bath2-LAV rail"),
    WallBacking(uid="BJ3BQEFZ8J", tag="BK-U-BATH2-LAV-W", wall_ref="W-255", face="left", start=inch(3.25),
                length=inch(12), elevation=inch(8), height=inch(26), profile="0.75x26.0",
                purpose="FX-Bath2-LAV rail"),
    # Bath 3 (the primary's): a 60x32 shower in the NE corner, the WC on the wet wall and the
    # 61" vanity against W-224E, 12" short of D-207 and flush to W-255's face. Its drain drops inside the base (the
    # wall below carries the stair-well header); drain and vent land on W-255's collector and
    # VR-STACK. The shower's valve is in the divider W-256 beside the linen shelves.
    Fixture(uid="CHXBAYH36N", tag="FX-Bath3-SHOWER", type_ref="FX-SHOWER-60X32", room="RM-Bath3",
            position=pt(inch(309.75), inch(290)), rotation=deg(0), wall_ref="W-255",
            drain_position=pt(inch(292.5), inch(290))),
    Fixture(uid="YVDQCS5HTS", tag="FX-Bath3-WC", type_ref="FX-TOILET-STD", room="RM-Bath3",
            position=pt(inch(263), inch(255)), rotation=deg(90), wall_ref="W-255"),
    Fixture(uid="XFK3F59R1E", tag="FX-Bath3-LAV", type_ref="FX-VANITY-60-SINGLE", room="RM-Bath3",
            position=pt(inch(279.5), inch(211.375)), rotation=deg(180), wall_ref="W-255",
            drain_position=pt(inch(280), inch(208))),
    Furniture(uid="VHKGG249EB", tag="FU-Bath3-MIRROR", type_ref="FT-MIRROR-PLAIN-48X30", room="RM-Bath3",
              mount=Mount(kind=MountKind.WALL, elevation=inch(46)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-224E", face="left", distance_from_start=inch(33.5),
                  normal_gap=inch(0), rotation_offset=deg(180)))),
    # The two bays either side of the 278 stud (the vent runs west under them at 42"; the
    # ERV stack fills the bay east of 294, so the cleat's east screw takes that stud).
    WallBacking(uid="0204EBKV0H", tag="BK-U-BATH3-MIRROR", wall_ref="W-224E", face="left", start=inch(32.75),
                length=inch(14.5), elevation=inch(45), height=inch(32), profile="0.75x32.0",
                purpose="FU-Bath3-MIRROR cleat and clips"),
    WallBacking(uid="FNNE6E37W6", tag="BK-U-BATH3-MIRROR-W", wall_ref="W-224E", face="left", start=inch(16.75),
                length=inch(14.5), elevation=inch(45), height=inch(32), profile="0.75x32.0",
                purpose="FU-Bath3-MIRROR cleat and clips"),
    # The bedrooms: no headboard on a shared bedroom wall.
    Furniture(uid="WS85N7MMV6", tag="FU-Child-S-BED", type_ref="FURN-BED-TWIN", room="RM-Child-S",
              position=pt(inch(94), inch(85)), rotation=deg(-90)),
    Furniture(uid="Z57K2SQA5Z", tag="FU-Child-S-DESK", type_ref="FURN-DESK-48", room="RM-Child-S",
              position=pt(inch(30), inch(18)), rotation=deg(180)),
    Furniture(uid="3SBN2QCWCV", tag="FU-Child-N-BED", type_ref="FURN-BED-TWIN", room="RM-Child-N",
              position=pt(inch(94), inch(245)), rotation=deg(-90)),
    Furniture(uid="90D43WK72F", tag="FU-Child-N-DESK", type_ref="FURN-DESK-48", room="RM-Child-N",
              position=pt(inch(30), inch(294)), rotation=deg(0)),
    Furniture(uid="BZV13QP5JS", tag="FU-Study-DESK", type_ref="FURN-DESK-48", room="RM-Study",
              position=pt(inch(184), inch(18)), rotation=deg(180)),
    Furniture(uid="7QY30PA275", tag="FU-Primary-BED", type_ref="FURN-BED-KING", room="RM-Primary",
              position=pt(inch(383.75), inch(80)), rotation=deg(-90)),
    Furniture(uid="458MFPRGJ1", tag="FU-Primary-NS1", type_ref="FURN-NIGHTSTAND-24", room="RM-Primary",
              position=pt(inch(417.75), inch(25)), rotation=deg(-90)),
    Furniture(uid="FKE6D2845P", tag="FU-Primary-NS2", type_ref="FURN-NIGHTSTAND-24", room="RM-Primary",
              position=pt(inch(417.75), inch(135)), rotation=deg(-90)),
    Furniture(uid="8EWPYP128A", tag="FU-Primary-DRESSER", type_ref="FURN-DRESSER-60", room="RM-Primary",
              position=pt(inch(258.5), inch(58)), rotation=deg(90)),
]
