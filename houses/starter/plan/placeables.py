# haus: editable
from typehaus import (Appliance, DeviceKind, DuctSystem, ElectricalDevice, Equipment,
                      EquipmentKind, Fixture, Furniture, Location, Mount, MountKind, Register,
                      WallAttachment, deg, ft, inch, m, pt)

# Canvas placement targets: the editor's Place tool appends furniture, fixtures, appliances,
# equipment, registers and devices here, one list per storey. The imports cover every name
# a placed object is written with, so a first placement never needs a hand edit.
# Rotation 0 puts an object's back at +y (project north).

MAIN_PLACEABLES = [
    # Bath 1: the tub in its alcove, drain at the east end, so all three fixtures are
    # plumbed and vented in the east wall W-126 (wall_ref is the wet wall).
    Fixture(uid="6N01H8CXR0", tag="FX-Bath1-TUB", type_ref="FX-TUBSHOWER-60", room="RM-Bath1",
            position=pt(inch(263.625), inch(72.5)), rotation=deg(180), wall_ref="W-126",
            drain_position=pt(inch(290.5), inch(72.5))),
    Fixture(uid="5B9JDHV3YZ", tag="FX-Bath1-WC", type_ref="FX-TOILET-STD", room="RM-Bath1",
            position=pt(inch(279.75), inch(135)), rotation=deg(-90), wall_ref="W-126"),
    Fixture(uid="5E66SN14HZ", tag="FX-Bath1-LAV", type_ref="FX-LAV-24", room="RM-Bath1",
            position=pt(inch(283.75), inch(105)), rotation=deg(-90), wall_ref="W-126"),
    ElectricalDevice(uid="57DCEGKFTA", tag="ED-Bath1-RC1", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE-GFCI",
                     room="RM-Bath1", circuit="CKT-BATH",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(42)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-126", face="left", distance_from_start=inch(40),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # Laundry, backs on the front wall; the dryer vents straight out through it (M1502).
    Appliance(uid="W6TXYJFDEH", tag="AP-Mud-WASHER", type_ref="APPL-WASHER", room="RM-Mud",
              position=pt(inch(250.5), inch(21)), rotation=deg(180)),
    Appliance(uid="F7YC8QPD39", tag="AP-Mud-DRYER", type_ref="APPL-DRYER", room="RM-Mud",
              position=pt(inch(278.5), inch(21)), rotation=deg(180), plugs_into=("ED-Mud-RC240",)),
    ElectricalDevice(uid="7N1SEFYWT0", tag="ED-Mud-RC240", kind=DeviceKind.RECEPTACLE_240, type_ref="ED-T-RECEPTACLE-1430",
                     room="RM-Mud", circuit="CKT-DRYER",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(40)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-101", face="left", distance_from_start=inch(150),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # The heat pump's service receptacle (NEC 210.63) and its disconnect in sight (440.14).
    ElectricalDevice(uid="0WWH54W43A", tag="ED-Ext-RC3", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE-WR-GFCI",
                     circuit="CKT-OUTDOOR", mount=Mount(kind=MountKind.WALL, elevation=inch(18)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-102", face="right", distance_from_start=inch(112),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="8B95M3A85K", tag="ED-Ext-HP-DISC", kind=DeviceKind.DISCONNECT, type_ref="ED-T-DISCONNECT-3R",
                     circuit="CKT-HP", mount=Mount(kind=MountKind.WALL, elevation=inch(36)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-102", face="right", distance_from_start=inch(44),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # Kitchen: sink under WIN-105, dishwasher, range and its ducted 260 cfm hood.
    Fixture(uid="A80FNVVC1S", tag="FX-Kitchen-SINK", type_ref="FX-KITCHEN-SINK-33", room="RM-Kitchen",
            position=pt(inch(346.5), inch(15)), rotation=deg(180), wall_ref="W-101E",
            drain_position=pt(inch(346.5), inch(17))),
    Appliance(uid="3C4ZKB792B", tag="AP-Kitchen-DW", type_ref="APPL-DISHWASHER", room="RM-Kitchen",
              position=pt(inch(376), inch(16)), rotation=deg(180)),
    Appliance(uid="ZCPVYNP05W", tag="AP-Kitchen-RANGE", type_ref="APPL-ELECTRIC-RANGE", room="RM-Kitchen",
              position=pt(inch(405), inch(19)), rotation=deg(180), plugs_into=("ED-Kitchen-RC240",)),
    Appliance(uid="RN950Q59E5", tag="AP-Kitchen-HOOD", type_ref="APPL-BROAN-BUEZ330SS", room="RM-Kitchen",
              mount=Mount(kind=MountKind.WALL, elevation=inch(66)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-101E", face="left", distance_from_start=inch(109),
                  normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="KH6JVPJTJ2", tag="ED-Kitchen-RC240", kind=DeviceKind.RECEPTACLE_240, type_ref="ED-T-RECEPTACLE-240",
                     room="RM-Kitchen", circuit="CKT-RANGE",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(4)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-101E", face="left", distance_from_start=inch(100),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
]

UPPER_PLACEABLES = [
    Register(uid="QSD1TP1XBC", tag="REG-Bath2-FAN", kind=DuctSystem.EXHAUST, room="RM-Bath2",
             type_ref="REG-T-PANASONIC-FV-0511VQ1", design_cfm=80, circuit="CKT-BATH-FANS",
             duct_ref="DU-U-BATH2-EXH", position=pt(inch(248), inch(40)), mount=Mount(kind=MountKind.CEILING)),
    # Bath 2 (the dormer): tub along the north wall, drain at its east end; WC and
    # lavatory on W-212, the lavatory at its south end, clear of the cheek's doubled joists.
    Fixture(uid="CM5F32609H", tag="FX-Bath2-TUB", type_ref="FX-TUBSHOWER-60", room="RM-Bath2",
            position=pt(inch(263.625), inch(137.625)), rotation=deg(0), wall_ref="W-212",
            drain_position=pt(inch(290.5), inch(137.625))),
    Fixture(uid="W27P340626", tag="FX-Bath2-WC", type_ref="FX-TOILET-STD", room="RM-Bath2",
            position=pt(inch(279.75), inch(103)), rotation=deg(-90), wall_ref="W-212"),
    Fixture(uid="F3YZ2Q0AE0", tag="FX-Bath2-LAV", type_ref="FX-LAV-24", room="RM-Bath2",
            position=pt(inch(283.75), inch(76)), rotation=deg(-90), wall_ref="W-212"),
    ElectricalDevice(uid="0N8W5CF1BW", tag="ED-Bath2-RC1", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE-GFCI",
                     room="RM-Bath2", circuit="CKT-BATH",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(42)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-DM-E", face="left", distance_from_start=inch(54),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
]
