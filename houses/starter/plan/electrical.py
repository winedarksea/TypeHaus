# haus: editable
# The starter's wiring, basement and main storey (upper: plan/electrical_upper.py). The
# panel schedule is plan/circuits.py; a device joins it by naming a circuit tag.
#
# A light + switch in every habitable, laundry and utility room, NEC 210.52(A) receptacles
# on each wall line (no point more than 6' from one), and the receptacles 210.52 names
# by place: laundry, hallway, basement, and outdoors front and back. Lights take library
# classes (plan/lighting_types.py); a house picks the product.

from typehaus import DeviceKind, ElectricalDevice, Mount, MountKind, deg, inch, pt
from typehaus.model import Location, MountBlockRow, PenetrationStandard, WallAttachment

BASEMENT_DEVICES = [
    ElectricalDevice(uid="95YK2Q5XDP", tag="ED-PANEL", kind=DeviceKind.PANEL, type_ref="ED-T-PANEL", room="RM-Basement", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(36)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-S", face="left", distance_from_start=inch(372),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="6E54C29681", tag="ED-Bsmt-LT1", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-SHOP4", position=pt(inch(51), inch(62)),
                     room="RM-Basement", circuit="CKT-LIGHTS", controlled_by=("ED-Bsmt-SW1", "ED-Landing-SW1"),
                     mount=Mount(kind=MountKind.CEILING), rotation=deg(0)),
    ElectricalDevice(uid="Y2DXK3YAAG", tag="ED-Bsmt-LT3", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-SHOP4", position=pt(inch(267), inch(71)),
                     room="RM-Basement", circuit="CKT-LIGHTS", controlled_by=("ED-Bsmt-SW1", "ED-Landing-SW1"),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="1QESSJ001S", tag="ED-Bsmt-LT4", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-SHOP4", position=pt(inch(376), inch(79)),
                     room="RM-Basement", circuit="CKT-LIGHTS", controlled_by=("ED-Bsmt-SW1", "ED-Landing-SW1"),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="X9N1X2JSCZ", tag="ED-Bsmt-LT2", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-KEYLESS", position=pt(inch(240), inch(140)),
                     room="RM-Basement", circuit="CKT-LIGHTS", controlled_by=("ED-Bsmt-SW1", "ED-Landing-SW1"),
                     serves_stair="ST-BSMT",
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="G1B3KGRQ14", tag="ED-Bsmt-LT5", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-SHOP4", position=pt(inch(213), inch(48)),
                     room="RM-Basement", circuit="CKT-LIGHTS", controlled_by=("ED-Bsmt-SW1", "ED-Landing-SW1"),
                     mount=Mount(kind=MountKind.CEILING), rotation=deg(90)),
    ElectricalDevice(uid="BGF7BF7RB8", tag="ED-Bsmt-LT6", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-SHOP4", position=pt(inch(50), inch(229)),
                     room="RM-Basement", circuit="CKT-LIGHTS", controlled_by=("ED-Bsmt-SW1", "ED-Landing-SW1"),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="1KS37X5PYS", tag="ED-Bsmt-LT7", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-SHOP4", position=pt(inch(161), inch(225)),
                     room="RM-Basement", circuit="CKT-LIGHTS", controlled_by=("ED-Bsmt-SW1", "ED-Landing-SW1"),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="7689K2RTK2", tag="ED-Bsmt-LT8", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-SHOP4", position=pt(inch(276), inch(233)),
                     room="RM-Basement", circuit="CKT-LIGHTS", controlled_by=("ED-Bsmt-SW1", "ED-Landing-SW1"),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="67FDWFJ4TY", tag="ED-Bsmt-LT9", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-SHOP4", position=pt(inch(364), inch(259)),
                     room="RM-Basement", circuit="CKT-LIGHTS", controlled_by=("ED-Bsmt-SW1", "ED-Landing-SW1"),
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
    # Living.
    ElectricalDevice(uid="FAAQD3FZQW", tag="ED-Main-LT1", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-CAN6", position=pt(inch(69.75), inch(79.75)),
                     room="RM-Main", circuit="CKT-LIGHTS", controlled_by=("ED-Main-SW1",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="CWHQVSCH5H", tag="ED-Main-SW1", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH", room="RM-Main", circuit="CKT-LIGHTS",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-120", face="left", distance_from_start=inch(86),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="6840M32QNF", tag="ED-Main-RC1", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Main", circuit="CKT-RECEPT",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-110", face="right", distance_from_start=inch(90),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="41FKBS711Q", tag="ED-Main-RC2", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Main", circuit="CKT-RECEPT",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-104S", face="left", distance_from_start=inch(32),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="E64ZE87SAR", tag="ED-Main-RC3", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Main", circuit="CKT-RECEPT",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-101W", face="left", distance_from_start=inch(28),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="FDFPDFDTX8", tag="ED-Main-RC4", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Main", circuit="CKT-RECEPT",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-120", face="left", distance_from_start=inch(44),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    # Flex (a bedroom): switch at D-104's north jamb, four receptacles round the ring.
    ElectricalDevice(uid="D9YP63T69N", tag="ED-Flex-LT1", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-CAN6", position=pt(inch(69.75), inch(232)),
                     room="RM-Flex", circuit="CKT-LIGHTS", controlled_by=("ED-Flex-SW1",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="EVR2MECMY7", tag="ED-Flex-SW1", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH", room="RM-Flex", circuit="CKT-LIGHTS",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-123", face="left", distance_from_start=inch(4),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="TSGZ7XYK5F", tag="ED-Flex-RC1", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Flex", circuit="CKT-RECEPT",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-123", face="left", distance_from_start=inch(43),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="R301177X1M", tag="ED-Flex-RC2", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Flex", circuit="CKT-RECEPT",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-103W", face="left", distance_from_start=inch(121),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="ZC91T1JB6V", tag="ED-Flex-RC3", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Flex", circuit="CKT-RECEPT",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-104", face="left", distance_from_start=inch(127),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="QR04NH74K9", tag="ED-Flex-RC4", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Flex", circuit="CKT-RECEPT",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-110", face="left", distance_from_start=inch(111),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    # The hall and the gallery (both under 10 ft: no 210.52(H) receptacle).
    ElectricalDevice(uid="X33HR5WSF4", tag="ED-Hall-LT1", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-CAN6", position=pt(inch(158), inch(225)),
                     room="RM-Hall", circuit="CKT-LIGHTS", controlled_by=("ED-Hall-SW1",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="YFX0P3V9HP", tag="ED-Hall-SW1", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH", room="RM-Hall", circuit="CKT-LIGHTS",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-122", face="right", distance_from_start=inch(48),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="8QKZ6GPG51", tag="ED-Gallery-LT1", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-CAN6", position=pt(inch(191), inch(124)),
                     room="RM-Gallery", circuit="CKT-LIGHTS", controlled_by=("ED-Gallery-SW1",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="36YXMJ8XZX", tag="ED-Gallery-SW1", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH", room="RM-Gallery", circuit="CKT-LIGHTS",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-130", face="left", distance_from_start=inch(14),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    # Entry / laundry: the washer's receptacle (210.52(F)) and the dryer's 14-30R behind
    # them on the front wall, under WIN-110's sill; the light and the porch light switched at D-101 (switches on the east wall, hinge side).
    ElectricalDevice(uid="XKZ59XAH53", tag="ED-Entry-LT1", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-CAN6", position=pt(inch(190.5), inch(48.25)),
                     room="RM-Entry", circuit="CKT-LIGHTS", controlled_by=("ED-Entry-SW1",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="5SEJRJEGES", tag="ED-Entry-SW1", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH", room="RM-Entry", circuit="CKT-LIGHTS",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-125", face="left", distance_from_start=inch(41),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="H83PHV9P01", tag="ED-Entry-SW2", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH", room="RM-Entry", circuit="CKT-LIGHTS",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-125", face="left", distance_from_start=inch(44),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="4JTA3SZG9E", tag="ED-Entry-RC1", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE-GFCI", room="RM-Entry", circuit="CKT-LAUNDRY",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(18)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-101", face="left", distance_from_start=inch(34),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="7N1SEFYWT0", tag="ED-Entry-RC240", kind=DeviceKind.RECEPTACLE_240, type_ref="ED-T-RECEPTACLE-1430", room="RM-Entry", circuit="CKT-DRYER",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(18)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-101", face="left", distance_from_start=inch(28),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    # Bath 1: the lavatory's guide-light GFCI on the south wall beside it (210.52(D)); a
    # Karlie over the mirror on the bath switch, the can kept for the shower.
    ElectricalDevice(uid="NEXF7743N7", tag="ED-Bath1-LT1", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-CAN4-WET", position=pt(inch(212.5), inch(253.25)),
                     room="RM-Bath1", circuit="CKT-LIGHTS", controlled_by=("ED-Bath1-SW1",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="J4BRC75AXW", tag="ED-Bath1-SW1", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH", room="RM-Bath1", circuit="CKT-LIGHTS",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-142", face="right", distance_from_start=inch(48),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="SCCTH74K2Q", tag="ED-Bath1-LT2", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-KARLIE-2-CM", room="RM-Bath1",
                     circuit="CKT-LIGHTS", controlled_by=("ED-Bath1-SW1",),
                     mount=Mount(kind=MountKind.WALL, elevation=inch(80)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-131", face="left", distance_from_start=inch(19),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="57DCEGKFTA", tag="ED-Bath1-RC1", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE-GFCI-GUIDE", room="RM-Bath1", circuit="CKT-BATH",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(42)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-140M", face="left", distance_from_start=inch(50),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    # Kitchen + dining. Lights switched at D-108 (kitchen, side-door light) and O-104
    # (dining); the stair foot's three-way on W-113; the basement stair's head on W-121.
    ElectricalDevice(uid="5XDG0HACMP", tag="ED-Kitchen-LT1", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-CAN6", position=pt(inch(337.75), inch(277.25)),
                     room="RM-Kitchen", circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW1",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="J3RFYGQ0C3", tag="ED-Kitchen-LT2", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-CAN6", position=pt(inch(337.75), inch(31)),
                     room="RM-Kitchen", circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW2",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="SNFNWSKDWS", tag="ED-Kitchen-PND1", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-PENDANT-BAR", position=pt(inch(336), inch(72)),
                     room="RM-Kitchen", circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW2",),
                     mount=Mount(kind=MountKind.CEILING, drop=inch(30))),
    ElectricalDevice(uid="AKMTCQBQWM", tag="ED-Kitchen-LT3", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-CAN6", position=pt(inch(279), inch(31)),
                     room="RM-Kitchen", circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW2",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="MJM54JF5BM", tag="ED-Kitchen-LT4", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-CAN6", position=pt(inch(396.5), inch(31)),
                     room="RM-Kitchen", circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW2",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="3AH094BM2Y", tag="ED-Kitchen-LT5", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-CAN6", position=pt(inch(279), inch(81)),
                     room="RM-Kitchen", circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW2",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="PQ89824NMK", tag="ED-Kitchen-LT6", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-CAN6", position=pt(inch(396.5), inch(81)),
                     room="RM-Kitchen", circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW2",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="R59ERD4G33", tag="ED-Kitchen-LT7", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-CAN6", position=pt(inch(279), inch(131)),
                     room="RM-Kitchen", circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW1",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="8YZ9ZDSKZ7", tag="ED-Kitchen-LT8", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-CAN6", position=pt(inch(337.75), inch(131)),
                     room="RM-Kitchen", circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW1",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="ARFTJADC7C", tag="ED-Kitchen-LT9", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-CAN6", position=pt(inch(396.5), inch(131)),
                     room="RM-Kitchen", circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW1",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="T0PNKJRT9M", tag="ED-Kitchen-LT10", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-CAN6", position=pt(inch(279), inch(181)),
                     room="RM-Kitchen", circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW1",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="4SRA2VTXZ6", tag="ED-Kitchen-LT11", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-CAN6", position=pt(inch(337.75), inch(181)),
                     room="RM-Kitchen", circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW1",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="K8SNFWN4AX", tag="ED-Kitchen-LT12", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-CAN6", position=pt(inch(396.5), inch(181)),
                     room="RM-Kitchen", circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW1",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="2NH19DC1Z8", tag="ED-Kitchen-LT13", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-CAN6", position=pt(inch(279), inch(231)),
                     room="RM-Kitchen", circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW1",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="682XW0CXDB", tag="ED-Kitchen-LT14", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-CAN6", position=pt(inch(337.75), inch(231)),
                     room="RM-Kitchen", circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW1",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="AAHZNWM9V7", tag="ED-Kitchen-LT15", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-CAN6", position=pt(inch(279), inch(277.25)),
                     room="RM-Kitchen", circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW1",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="7JHQHX3T34", tag="ED-Kitchen-LT16", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-CAN6", position=pt(inch(396.5), inch(277.25)),
                     room="RM-Kitchen", circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW1",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="SQMD9GMP38", tag="ED-Kitchen-SW1", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH", room="RM-Kitchen", circuit="CKT-LIGHTS",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-102", face="left", distance_from_start=inch(156),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="J9F0HYXRBR", tag="ED-Kitchen-SW3", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH", room="RM-Kitchen", circuit="CKT-LIGHTS",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-102", face="left", distance_from_start=inch(158),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    # The under-cabinet light's (plan/kitchen.py).
    ElectricalDevice(uid="D4735RABPP", tag="ED-Kitchen-SW4", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH", room="RM-Kitchen", circuit="CKT-LIGHTS",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-102", face="left", distance_from_start=inch(154),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="1B4J4CB91D", tag="ED-Kitchen-SW2", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH", room="RM-Kitchen", circuit="CKT-LIGHTS",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-112", face="right", distance_from_start=inch(10),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="7CDWSPE8QK", tag="ED-Stair-SW1", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH", room="RM-Kitchen", circuit="CKT-LIGHTS",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-113", face="right", distance_from_start=inch(12),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="G9N0VCC489", tag="ED-Landing-SW1", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH", room="RM-Kitchen", circuit="CKT-LIGHTS",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-121", face="right", distance_from_start=inch(30),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # The landing and the stair wall's kitchen face are wall line too (210.52(A)).
    ElectricalDevice(uid="N7GMW0XCGG", tag="ED-Kitchen-RC13", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Kitchen", circuit="CKT-KITCHEN-1",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-121", face="right", distance_from_start=inch(14),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="PR6PZHAWW5", tag="ED-Kitchen-RC14", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Kitchen", circuit="CKT-KITCHEN-2",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-140E", face="left", distance_from_start=inch(44),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    # Counter receptacles 42" up (210.52(C)): sink wall, north prep wall, each side of the range.
    ElectricalDevice(uid="C56AKNBPM3", tag="ED-Kitchen-RC1", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Kitchen", circuit="CKT-KITCHEN-1",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(42)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-131", face="right", distance_from_start=inch(14),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="72F4V7WHYN", tag="ED-Kitchen-RC2", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Kitchen", circuit="CKT-KITCHEN-2",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(42)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-131", face="right", distance_from_start=inch(77),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="S3AKV413H4", tag="ED-Kitchen-RC3", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Kitchen", circuit="CKT-KITCHEN-1",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(42)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-103K", face="left", distance_from_start=inch(108),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="5CV0KTM301", tag="ED-Kitchen-RC15", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Kitchen", circuit="CKT-KITCHEN-1",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(42)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-103K", face="left", distance_from_start=inch(86),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="QJP3KBQXYP", tag="ED-Kitchen-RC4", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Kitchen", circuit="CKT-KITCHEN-2",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(42)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-103K", face="left", distance_from_start=inch(45.5),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="WWSVKMHJSN", tag="ED-Kitchen-RC5", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Kitchen", circuit="CKT-KITCHEN-1",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(42)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-103E", face="left", distance_from_start=inch(27.25),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="9G5905GTQF", tag="ED-Kitchen-RC6", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Kitchen", circuit="CKT-KITCHEN-2",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(42)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-102", face="left", distance_from_start=inch(279.5),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    # The refrigerator's, behind it (210.52(B)(1) Ex. 2 lets it share a small-appliance circuit).
    ElectricalDevice(uid="5QKTV7ZXVE", tag="ED-Kitchen-RC7", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Kitchen", circuit="CKT-KITCHEN-1",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(44)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-102", face="left", distance_from_start=inch(239.375),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    # The dishwasher's cord, in the sink base beside it.
    ElectricalDevice(uid="WVG06HAF2G", tag="ED-Kitchen-RC16", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE-20", room="RM-Kitchen", circuit="CKT-DW",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(7)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-131", face="right", distance_from_start=inch(34),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # Dining walls (210.52(A)), on the small-appliance circuits (210.52(B)(1)).
    ElectricalDevice(uid="95YVEAJCYA", tag="ED-Kitchen-RC8", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Kitchen", circuit="CKT-KITCHEN-2",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-125", face="right", distance_from_start=inch(46),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="514Y843NCZ", tag="ED-Kitchen-RC9", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Kitchen", circuit="CKT-KITCHEN-1",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-101E", face="left", distance_from_start=inch(84),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="7NFSRHT6T6", tag="ED-Kitchen-RC10", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Kitchen", circuit="CKT-KITCHEN-2",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-102", face="left", distance_from_start=inch(40),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="AH2NHP23TM", tag="ED-Kitchen-RC11", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Kitchen", circuit="CKT-KITCHEN-1",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-102", face="left", distance_from_start=inch(71),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="9TKTK3ESRT", tag="ED-Kitchen-RC12", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Kitchen", circuit="CKT-KITCHEN-2",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-112", face="right", distance_from_start=inch(34),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # The range's 14-50R behind it, low.
    ElectricalDevice(uid="KH6JVPJTJ2", tag="ED-Kitchen-RC240", kind=DeviceKind.RECEPTACLE_240, type_ref="ED-T-RECEPTACLE-240", room="RM-Kitchen", circuit="CKT-RANGE",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(4)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-103K", face="left", distance_from_start=inch(8),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    # Outdoors: WR GFCI front and back (210.52(E)(1)); the back one, beside the heat pump on
    # the north wall, is also its 210.63 service receptacle, and the disconnect is in sight
    # (440.14). A light at the front door, switched inside it (210.70(A)(2)); D-108 opens to
    # the garage, whose lights it switches (plan/storeys/garage.py).
    ElectricalDevice(uid="R20BR49N6A", tag="ED-Ext-RC1", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE-WR-GFCI", circuit="CKT-OUTDOOR",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(18)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-101W", face="right", distance_from_start=inch(130),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="4NMWB8FJWY", tag="ED-Ext-RC2", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE-WR-GFCI", circuit="CKT-OUTDOOR",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(18)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-103K", face="right", distance_from_start=inch(4),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="8B95M3A85K", tag="ED-Ext-HP-DISC", kind=DeviceKind.DISCONNECT, type_ref="ED-T-DISCONNECT-3R", circuit="CKT-HP",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(36)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-103E", face="right", distance_from_start=inch(50),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="SDSG78ZZNE", tag="ED-Ext-LT1", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-SCONCE-EXT", circuit="CKT-LIGHTS",
                     controlled_by=("ED-Entry-SW2",),
                     mount=Mount(kind=MountKind.WALL, elevation=inch(72)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-101", face="right", distance_from_start=inch(48),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # Over the sunken patio, for its stair and gate (R303.8); the front door's switch lights both.
    ElectricalDevice(uid="5RBKA8H32T", tag="ED-Ext-LT2", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-SCONCE-EXT", circuit="CKT-LIGHTS",
                     controlled_by=("ED-Entry-SW2",),
                     mount=Mount(kind=MountKind.WALL, elevation=inch(72)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-101W", face="right", distance_from_start=inch(100),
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
