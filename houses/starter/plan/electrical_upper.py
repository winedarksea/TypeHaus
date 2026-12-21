# haus: editable
# The upper storey's wiring: three bedrooms, the study, two baths, the stair hall and the
# attic over its hatch. A light + switch per room (210.70), 210.52(A) receptacles round each
# wall line. The hall and stair lights are a three-way with the stair foot (ED-Stair-SW1).

from typehaus import DeviceKind, ElectricalDevice, Mount, MountKind, deg, inch, pt
from typehaus.model import Location, WallAttachment

UPPER_DEVICES = [
    # Child S.
    ElectricalDevice(uid="N5J9G738WF", tag="ED-ChildS-LT1", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-CAN6", position=pt(inch(69.75), inch(67.75)),
                     room="RM-Child-S", circuit="CKT-LIGHTS", controlled_by=("ED-ChildS-SW1",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="TX0KDCBH3T", tag="ED-ChildS-SW1", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH", room="RM-Child-S", circuit="CKT-LIGHTS",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-210", face="left", distance_from_start=inch(103),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="X86W9YRDRE", tag="ED-ChildS-RC1", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Child-S", circuit="CKT-RECEPT-2",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-230", face="right", distance_from_start=inch(8),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="58BW56Z2VN", tag="ED-ChildS-RC2", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Child-S", circuit="CKT-RECEPT-2",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-204S", face="left", distance_from_start=inch(51),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="WCHPE2TPMF", tag="ED-ChildS-RC3", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Child-S", circuit="CKT-RECEPT-2",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-201W", face="left", distance_from_start=inch(61),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="09P3H3XKD9", tag="ED-ChildS-RC4", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Child-S", circuit="CKT-RECEPT-2",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-210", face="left", distance_from_start=inch(64),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    # Child N.
    ElectricalDevice(uid="6HR1Y86SXM", tag="ED-ChildN-LT1", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-CAN6", position=pt(inch(69.75), inch(244.25)),
                     room="RM-Child-N", circuit="CKT-LIGHTS", controlled_by=("ED-ChildN-SW1",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="5VE0K9X1GG", tag="ED-ChildN-SW1", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH", room="RM-Child-N", circuit="CKT-LIGHTS",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-211", face="left", distance_from_start=inch(60),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="69H6B0GG7G", tag="ED-ChildN-RC1", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Child-N", circuit="CKT-RECEPT-2",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-230", face="left", distance_from_start=inch(36),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="WJKNX56Q2H", tag="ED-ChildN-RC2", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Child-N", circuit="CKT-RECEPT-2",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-204", face="left", distance_from_start=inch(86),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="EJC97FB1K9", tag="ED-ChildN-RC3", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Child-N", circuit="CKT-RECEPT-2",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-203W", face="left", distance_from_start=inch(80),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="YVJ11ZAWCT", tag="ED-ChildN-RC4", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Child-N", circuit="CKT-RECEPT-2",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-211N", face="left", distance_from_start=inch(16),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    # The study.
    ElectricalDevice(uid="S74MQ7MXP9", tag="ED-Study-LT1", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-CAN6", position=pt(inch(164.75), inch(30.875)),
                     room="RM-Study", circuit="CKT-LIGHTS", controlled_by=("ED-Study-SW1",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="CBGPNWJXJ0", tag="ED-Study-LT2", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-CAN6", position=pt(inch(217.25), inch(30.875)),
                     room="RM-Study", circuit="CKT-LIGHTS", controlled_by=("ED-Study-SW1",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="0GXZPNRR4Y", tag="ED-Study-LT3", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-CAN6", position=pt(inch(164.75), inch(80.75)),
                     room="RM-Study", circuit="CKT-LIGHTS", controlled_by=("ED-Study-SW1",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="3P5J4V4GXC", tag="ED-Study-LT4", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-CAN6", position=pt(inch(217.25), inch(80.75)),
                     room="RM-Study", circuit="CKT-LIGHTS", controlled_by=("ED-Study-SW1",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="4NWN21AC5M", tag="ED-Study-SW1", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH", room="RM-Study", circuit="CKT-LIGHTS",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-240", face="right", distance_from_start=inch(84),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="R8QSH86G6S", tag="ED-Study-RC1", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Study", circuit="CKT-RECEPT-3",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-241", face="left", distance_from_start=inch(77),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="8TDAJ84B1H", tag="ED-Study-RC2", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Study", circuit="CKT-RECEPT-3",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-201", face="left", distance_from_start=inch(49),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="3P6NKHAPAK", tag="ED-Study-RC3", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Study", circuit="CKT-RECEPT-3",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-210", face="right", distance_from_start=inch(84),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # The primary: a dimmer for the ceiling light; a receptacle at each nightstand.
    ElectricalDevice(uid="X25NVPB8PC", tag="ED-Primary-LT1", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-CAN6", position=pt(inch(337.25), inch(79.75)),
                     room="RM-Primary", circuit="CKT-LIGHTS", controlled_by=("ED-Primary-SW1",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="GT0G0CG4BV", tag="ED-Primary-SW1", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH-DIM", room="RM-Primary", circuit="CKT-LIGHTS",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-241", face="right", distance_from_start=inch(100),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="EY3C0A4YQ5", tag="ED-Primary-RC1", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Primary", circuit="CKT-RECEPT-3",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-215", face="right", distance_from_start=inch(47),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="WJSH7SP8YG", tag="ED-Primary-RC2", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Primary", circuit="CKT-RECEPT-3",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-252A", face="left", distance_from_start=inch(12),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="0Y701TK30M", tag="ED-Primary-RC3", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Primary", circuit="CKT-RECEPT-3",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-253", face="right", distance_from_start=inch(54),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="PT8YQ2FNS7", tag="ED-Primary-RC4", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Primary", circuit="CKT-RECEPT-3",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-202", face="left", distance_from_start=inch(130),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="TBKYR6W4C2", tag="ED-Primary-RC5", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Primary", circuit="CKT-RECEPT-3",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-202", face="left", distance_from_start=inch(30),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="G9Z8Z7KBWY", tag="ED-Primary-RC6", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Primary", circuit="CKT-RECEPT-3",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-201E", face="left", distance_from_start=inch(64),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="N3EP50YSQV", tag="ED-Primary-RC7", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Primary", circuit="CKT-RECEPT-3",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-241", face="right", distance_from_start=inch(45),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # The hall: its light and the stair's on the three-way with ED-Stair-SW1 at the foot
    # (R303.7, 210.70(A)(2)(3)); the 210.52(H) receptacle (hall over 10 ft).
    ElectricalDevice(uid="VH39A6HFZW", tag="ED-UHall-LT1", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-CAN6", position=pt(inch(191), inch(133.25)),
                     room="RM-Upper-Hall", circuit="CKT-LIGHTS", controlled_by=("ED-Stair-SW1", "ED-Stair-SW2"),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="SQXH40QSRP", tag="ED-Stair-LT1", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-CAN6", position=pt(inch(230), inch(178)),
                     room="RM-Upper-Hall", circuit="CKT-LIGHTS", controlled_by=("ED-Stair-SW1", "ED-Stair-SW2"),
                     serves_stair="ST-MAIN",
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="0EY0T64N7E", tag="ED-Stair-SW2", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH", room="RM-Upper-Hall", circuit="CKT-LIGHTS",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-211", face="right", distance_from_start=inch(8),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="3R1J90NH8H", tag="ED-UHall-RC1", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Upper-Hall", circuit="CKT-RECEPT-2",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-240", face="left", distance_from_start=inch(100),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    # The attic over the hall hatch: a lampholder on the chords, switched below it (210.70(C),
    # the radon fan's future service). No receptacle: the model has no attic host for one.
    ElectricalDevice(uid="7WQNF49CV6", tag="ED-Attic-LT1", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-KEYLESS", position=pt(inch(160), inch(240)),
                     circuit="CKT-LIGHTS", controlled_by=("ED-Attic-SW1",),
                     mount=Mount(kind=MountKind.FLOOR, elevation=inch(102))),
    ElectricalDevice(uid="ENJZVWSKN4", tag="ED-Attic-SW1", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH", room="RM-Upper-Hall", circuit="CKT-LIGHTS",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-211", face="right", distance_from_start=inch(80),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # The baths: a guide-light GFCI within 36" of each lavatory (210.52(D)), on CKT-BATH; a
    # Karlie over each mirror on the bath switch, the can kept for the shower.
    ElectricalDevice(uid="YQFZA5YZKE", tag="ED-Bath2-LT1", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-CAN4-WET", position=pt(inch(212.5), inch(253.25)),
                     room="RM-Bath2", circuit="CKT-LIGHTS", controlled_by=("ED-Bath2-SW1",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="NSCD31JPXY", tag="ED-Bath2-SW1", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH", room="RM-Bath2", circuit="CKT-LIGHTS",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-250", face="right", distance_from_start=inch(46),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="FBQ2C7V52R", tag="ED-Bath2-LT2", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-KARLIE-2-CM", room="RM-Bath2",
                     circuit="CKT-LIGHTS", controlled_by=("ED-Bath2-SW1",),
                     mount=Mount(kind=MountKind.WALL, elevation=inch(80)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-255", face="left", distance_from_start=inch(19),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="0N8W5CF1BW", tag="ED-Bath2-RC1", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE-GFCI-GUIDE", room="RM-Bath2", circuit="CKT-BATH",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(42)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-224M", face="left", distance_from_start=inch(50),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="SGTTA56YBC", tag="ED-Bath3-LT1", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-CAN4-WET", position=pt(inch(294.5), inch(253.25)),
                     room="RM-Bath3", circuit="CKT-LIGHTS", controlled_by=("ED-Bath3-SW1",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="AS05Q9RC1H", tag="ED-Bath3-SW1", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH", room="RM-Bath3", circuit="CKT-LIGHTS",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-224E", face="left", distance_from_start=inch(67),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="SCEQFPKGG2", tag="ED-Bath3-LT2", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-KARLIE-3-CM", room="RM-Bath3",
                     circuit="CKT-LIGHTS", controlled_by=("ED-Bath3-SW1",),
                     mount=Mount(kind=MountKind.WALL, elevation=inch(78)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-224E", face="left", distance_from_start=inch(33.5),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="9C0V0J949B", tag="ED-Bath3-RC1", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE-GFCI-GUIDE", room="RM-Bath3", circuit="CKT-BATH",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(42)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-255", face="right", distance_from_start=inch(30),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # The WIC: one wafer on its centreline, clear of both rods' storage (410.16), switched
    # from the bedroom at D-208's latch.
    ElectricalDevice(uid="JR3ZMDNG5D", tag="ED-WIC-LT1", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-CAN6", position=pt(inch(385), inch(238)),
                     room="RM-WIC", circuit="CKT-LIGHTS", controlled_by=("ED-WIC-SW1",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="AXRB00D46R", tag="ED-WIC-SW1", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH", room="RM-Primary", circuit="CKT-LIGHTS",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-253", face="right", distance_from_start=inch(44),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
]
