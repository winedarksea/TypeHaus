# haus: editable
from typehaus import (Appliance, DeviceKind, DuctSystem, ElectricalDevice, Equipment,
                      EquipmentKind, Fixture, Furniture, Location, Mount, MountKind, Register,
                      WallAttachment, deg, ft, inch, m, pt)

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
    Fixture(uid="5E66SN14HZ", tag="FX-Bath1-LAV", type_ref="FX-LAV-24", room="RM-Bath1",
            position=pt(inch(233), inch(222)), rotation=deg(-90), wall_ref="W-131"),
    # The entry: washer and dryer side by side on the front wall west of D-101 (under WIN-110),
    # the dryer a ventless heat pump draining to the washer's standpipe; boots and coats east.
    Appliance(uid="W6TXYJFDEH", tag="AP-Entry-WASHER", type_ref="APPL-WASHER", room="RM-Entry",
              position=pt(inch(182), inch(21)), rotation=deg(180)),
    Appliance(uid="F7YC8QPD39", tag="AP-Entry-DRYER", type_ref="APPL-DRYER-HP", room="RM-Entry",
              position=pt(inch(154), inch(21)), rotation=deg(180), plugs_into=("ED-Entry-RC240",)),
    Furniture(uid="A83E02W05N", tag="FU-Entry-BENCH", type_ref="FURN-M-MUD-BENCH", room="RM-Entry",
              position=pt(inch(233.5), inch(64)), rotation=deg(-90)),
    # Kitchen: sink and dishwasher on the wet wall, fridge and range on the east wall, the
    # hood ducted straight out through W-102.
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
    Fixture(uid="F3YZ2Q0AE0", tag="FX-Bath2-LAV", type_ref="FX-LAV-24", room="RM-Bath2",
            position=pt(inch(233), inch(222)), rotation=deg(-90), wall_ref="W-255"),
    # Bath 3 (the primary's): a 60x32 shower across the north end and the WC on the wet wall,
    # the 48" vanity backed on W-224E (shower + WC + 48" in a row misses UPC 402.5). Its
    # drain and vent land on W-255's collector and VR-STACK, so W-255 is its wet wall.
    Fixture(uid="CHXBAYH36N", tag="FX-Bath3-SHOWER", type_ref="FX-SHOWER-60X32", room="RM-Bath3",
            position=pt(inch(279.25), inch(290)), rotation=deg(0), wall_ref="W-255",
            drain_position=pt(inch(262), inch(290))),
    Fixture(uid="YVDQCS5HTS", tag="FX-Bath3-WC", type_ref="FX-TOILET-STD", room="RM-Bath3",
            position=pt(inch(263), inch(255)), rotation=deg(90), wall_ref="W-255"),
    Fixture(uid="XFK3F59R1E", tag="FX-Bath3-LAV", type_ref="FX-VANITY-48-SINGLE", room="RM-Bath3",
            position=pt(inch(273.25), inch(210.75)), rotation=deg(180), wall_ref="W-255",
            drain_position=pt(inch(273.25), inch(205))),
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
    Furniture(uid="7QY30PA275", tag="FU-Primary-BED", type_ref="FURN-QUEEN-BED", room="RM-Primary",
              position=pt(inch(290.5), inch(54)), rotation=deg(90)),
    Furniture(uid="8EWPYP128A", tag="FU-Primary-DRESSER", type_ref="FURN-DRESSER-60", room="RM-Primary",
              position=pt(inch(416), inch(126)), rotation=deg(-90)),
]
