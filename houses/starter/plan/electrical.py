# haus: editable
# The starter's wiring, basement and main storey (upper: plan/electrical_upper.py). The
# panel schedule is plan/circuits.py; a device joins it by naming a circuit tag.
#
# A light + switch in every habitable, laundry and utility room, NEC 210.52(A) receptacles
# on each wall line (no point more than 6' from one), and the receptacles 210.52 names
# by place: laundry, hallway, basement, and outdoors front and back. Lights carry no
# type_ref: a product with real photometrics is a house's decision.

from typehaus import DeviceKind, ElectricalDevice, Mount, MountKind, deg, inch, pt
from typehaus.model import Location, MountBlockRow, PenetrationStandard, WallAttachment

BASEMENT_DEVICES = [
    ElectricalDevice(uid="95YK2Q5XDP", tag="ED-PANEL", kind=DeviceKind.PANEL, type_ref="ED-T-PANEL", room="RM-Basement", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(36)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-S", face="left", distance_from_start=inch(372),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="6E54C29681", tag="ED-Bsmt-LT1", kind=DeviceKind.LIGHT, position=pt(inch(110), inch(80)),
                     room="RM-Basement", circuit="CKT-LIGHTS", controlled_by=("ED-Bsmt-SW1", "ED-Kitchen-SW3"),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="Y2DXK3YAAG", tag="ED-Bsmt-LT3", kind=DeviceKind.LIGHT, position=pt(inch(360), inch(230)),
                     room="RM-Basement", circuit="CKT-LIGHTS", controlled_by=("ED-Bsmt-SW1", "ED-Kitchen-SW3"),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="1QESSJ001S", tag="ED-Bsmt-LT4", kind=DeviceKind.LIGHT, position=pt(inch(372), inch(50)),
                     room="RM-Basement", circuit="CKT-LIGHTS", controlled_by=("ED-Bsmt-SW1", "ED-Kitchen-SW3"),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="X9N1X2JSCZ", tag="ED-Bsmt-LT2", kind=DeviceKind.LIGHT, position=pt(inch(240), inch(140)),
                     room="RM-Basement", circuit="CKT-LIGHTS", controlled_by=("ED-Bsmt-SW1", "ED-Kitchen-SW3"),
                     serves_stair="ST-BSMT",
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="AP4E7HT1E9", tag="ED-Bsmt-SW1", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH", room="RM-Basement", circuit="CKT-LIGHTS", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-STR-S", face="right", distance_from_start=inch(160),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="BPSF8452H1", tag="ED-Bsmt-RC1", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE-GFCI", room="RM-Basement", circuit="CKT-BSMT", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-S", face="left", distance_from_start=inch(330),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    # NEC 210.8(A)(5): the sump pump's own GFCI receptacle, beside SM-RADON.
    ElectricalDevice(uid="418BDTE98A", tag="ED-Bsmt-RC3", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE-GFCI", room="RM-Basement", circuit="CKT-BSMT",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-W", face="left", distance_from_start=inch(42),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="AT80620J3D", tag="ED-Bsmt-RC2", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE-GFCI", room="RM-Basement", circuit="CKT-BSMT", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-N", face="left", distance_from_start=inch(200),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
]

MAIN_DEVICES = [
    ElectricalDevice(uid="FAAQD3FZQW", tag="ED-Main-LT1", kind=DeviceKind.LIGHT, position=pt(inch(70), inch(80)),
                     room="RM-Main", circuit="CKT-LIGHTS", controlled_by=("ED-Main-SW1",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="CWHQVSCH5H", tag="ED-Main-SW1", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH", room="RM-Main", circuit="CKT-LIGHTS", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-120", face="left", distance_from_start=inch(88),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="6840M32QNF", tag="ED-Main-RC1", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Main", circuit="CKT-RECEPT", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-120", face="left", distance_from_start=inch(36),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="41FKBS711Q", tag="ED-Main-RC2", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Main", circuit="CKT-RECEPT", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-101W", face="left", distance_from_start=inch(30),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="E64ZE87SAR", tag="ED-Main-RC3", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Main", circuit="CKT-RECEPT", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-104S", face="left", distance_from_start=inch(32),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="FDFPDFDTX8", tag="ED-Main-RC4", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Main", circuit="CKT-RECEPT", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-110", face="right", distance_from_start=inch(112),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="D9YP63T69N", tag="ED-Bed1-LT1", kind=DeviceKind.LIGHT, position=pt(inch(70), inch(232)),
                     room="RM-Bed1", circuit="CKT-LIGHTS", controlled_by=("ED-Bed1-SW1",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="EVR2MECMY7", tag="ED-Bed1-SW1", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH", room="RM-Bed1", circuit="CKT-LIGHTS", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-122", face="left", distance_from_start=inch(52),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="TSGZ7XYK5F", tag="ED-Bed1-RC1", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Bed1", circuit="CKT-RECEPT", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-121", face="left", distance_from_start=inch(13),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="R301177X1M", tag="ED-Bed1-RC2", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Bed1", circuit="CKT-RECEPT", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-110", face="left", distance_from_start=inch(14),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="ZC91T1JB6V", tag="ED-Bed1-RC3", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Bed1", circuit="CKT-RECEPT", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-104", face="left", distance_from_start=inch(21),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="QR04NH74K9", tag="ED-Bed1-RC4", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Bed1", circuit="CKT-RECEPT", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-103W", face="left", distance_from_start=inch(15),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="RY6EH71Z39", tag="ED-Bed1-RC5", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Bed1", circuit="CKT-RECEPT", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-122", face="left", distance_from_start=inch(52),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="XKZ59XAH53", tag="ED-Mud-LT1", kind=DeviceKind.LIGHT, position=pt(inch(180), inch(100)),
                     room="RM-Mud", circuit="CKT-LIGHTS", controlled_by=("ED-Mud-SW1",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="5SEJRJEGES", tag="ED-Mud-SW1", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH", room="RM-Mud", circuit="CKT-LIGHTS", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-120", face="right", distance_from_start=inch(60),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="4JTA3SZG9E", tag="ED-Mud-RC1", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE-GFCI", room="RM-Mud", circuit="CKT-LAUNDRY", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(42)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-131", face="right", distance_from_start=inch(30),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="NEXF7743N7", tag="ED-Bath1-LT1", kind=DeviceKind.LIGHT, position=pt(inch(263), inch(105)),
                     room="RM-Bath1", circuit="CKT-LIGHTS", controlled_by=("ED-Bath1-SW1",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="J4BRC75AXW", tag="ED-Bath1-SW1", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH", room="RM-Bath1", circuit="CKT-LIGHTS", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-133", face="right", distance_from_start=inch(6),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="5XDG0HACMP", tag="ED-Kitchen-LT1", kind=DeviceKind.LIGHT, position=pt(inch(362), inch(80)),
                     room="RM-Kitchen", circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW1",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="J3RFYGQ0C3", tag="ED-Kitchen-LT2", kind=DeviceKind.LIGHT, position=pt(inch(362), inch(230)),
                     room="RM-Kitchen", circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW1",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="SQMD9GMP38", tag="ED-Kitchen-SW1", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH", room="RM-Kitchen", circuit="CKT-LIGHTS", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-126", face="right", distance_from_start=inch(70),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="1B4J4CB91D", tag="ED-Kitchen-SW2", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH", room="RM-Kitchen", circuit="CKT-LIGHTS", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-126", face="right", distance_from_start=inch(85),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="G9N0VCC489", tag="ED-Kitchen-SW3", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH", room="RM-Kitchen", circuit="CKT-LIGHTS", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-121", face="right", distance_from_start=inch(30),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="C56AKNBPM3", tag="ED-Kitchen-RC1", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Kitchen", circuit="CKT-KITCHEN-1", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-101E", face="left", distance_from_start=inch(30),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="72F4V7WHYN", tag="ED-Kitchen-RC2", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Kitchen", circuit="CKT-KITCHEN-2", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-101E", face="left", distance_from_start=inch(100),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="S3AKV413H4", tag="ED-Kitchen-RC3", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Kitchen", circuit="CKT-KITCHEN-1", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-102", face="left", distance_from_start=inch(40),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="QJP3KBQXYP", tag="ED-Kitchen-RC4", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Kitchen", circuit="CKT-KITCHEN-2", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-102", face="left", distance_from_start=inch(130),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="WWSVKMHJSN", tag="ED-Kitchen-RC5", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Kitchen", circuit="CKT-KITCHEN-1", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-102", face="left", distance_from_start=inch(230),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="9G5905GTQF", tag="ED-Kitchen-RC6", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Kitchen", circuit="CKT-KITCHEN-2", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-102", face="left", distance_from_start=inch(290),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="5QKTV7ZXVE", tag="ED-Kitchen-RC7", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Kitchen", circuit="CKT-KITCHEN-1", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-103E", face="left", distance_from_start=inch(50),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="95YVEAJCYA", tag="ED-Kitchen-RC8", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Kitchen", circuit="CKT-KITCHEN-2", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-127", face="right", distance_from_start=inch(30),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="514Y843NCZ", tag="ED-Kitchen-RC9", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Kitchen", circuit="CKT-KITCHEN-1", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-125", face="right", distance_from_start=inch(30),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="7NFSRHT6T6", tag="ED-Kitchen-RC10", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Kitchen", circuit="CKT-KITCHEN-2", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-126", face="right", distance_from_start=inch(60),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="AH2NHP23TM", tag="ED-Kitchen-RC11", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Kitchen", circuit="CKT-KITCHEN-1", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-140", face="left", distance_from_start=inch(40),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="9TKTK3ESRT", tag="ED-Kitchen-RC12", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Kitchen", circuit="CKT-KITCHEN-2", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-140", face="left", distance_from_start=inch(150),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="DSS79V8H5G", tag="ED-Kitchen-RC13", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Kitchen", circuit="CKT-KITCHEN-1", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-141", face="right", distance_from_start=inch(40),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="A7ZDMC6033", tag="ED-Kitchen-RC14", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Kitchen", circuit="CKT-KITCHEN-2", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-121", face="right", distance_from_start=inch(36),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="R20BR49N6A", tag="ED-Ext-RC1", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE-WR-GFCI", circuit="CKT-OUTDOOR", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(18)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-101W", face="right", distance_from_start=inch(60),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="4NMWB8FJWY", tag="ED-Ext-RC2", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE-WR-GFCI", circuit="CKT-OUTDOOR", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(18)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-103", face="right", distance_from_start=inch(40),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
]

# A device on the vinyl stands on a mounting block, so the course under it is not crushed
# (CTS205). Size is the house's: a 3/4" block 1" larger than the box all round.
MOUNTS = [
    PenetrationStandard(
        uid="YXF9NM6RX4", tag="PENETRATION-STANDARD",
        lap_mount_block=MountBlockRow(thickness=inch(0.75), margin=inch(1)),
    ),
]
