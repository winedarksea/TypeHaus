# haus: editable
# The upper storey's wiring: bedrooms, bath and the stair hall. The hall light is the
# main stair's R303.7 light, switched here and at its foot (ED-Kitchen-SW2).

from typehaus import DeviceKind, ElectricalDevice, Mount, MountKind, deg, inch, pt
from typehaus.model import Location, WallAttachment

UPPER_DEVICES = [
    ElectricalDevice(uid="N5J9G738WF", tag="ED-Bed2-LT1", kind=DeviceKind.LIGHT, position=pt(inch(70), inch(156)),
                     room="RM-Bed2", circuit="CKT-LIGHTS", controlled_by=("ED-Bed2-SW1",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="TX0KDCBH3T", tag="ED-Bed2-SW1", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH", room="RM-Bed2", circuit="CKT-LIGHTS", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-210", face="left", distance_from_start=inch(245),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="X86W9YRDRE", tag="ED-Bed2-RC1", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Bed2", circuit="CKT-RECEPT-2", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-210", face="left", distance_from_start=inch(145),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="58BW56Z2VN", tag="ED-Bed2-RC2", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Bed2", circuit="CKT-RECEPT-2", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-210", face="left", distance_from_start=inch(10),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="WCHPE2TPMF", tag="ED-Bed2-RC3", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Bed2", circuit="CKT-RECEPT-2", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-204S", face="left", distance_from_start=inch(130),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="09P3H3XKD9", tag="ED-Bed2-RC4", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Bed2", circuit="CKT-RECEPT-2", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-204", face="left", distance_from_start=inch(150),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="W5PRMB8DFC", tag="ED-Bed2-RC5", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Bed2", circuit="CKT-RECEPT-2", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-204", face="left", distance_from_start=inch(13),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="SH4T7MDPE4", tag="ED-Bed2-RC6", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Bed2", circuit="CKT-RECEPT-2", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-210", face="left", distance_from_start=inch(301),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="MW9EY65XCN", tag="ED-Bed2-RC7", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Bed2", circuit="CKT-RECEPT-2", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(9)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-201W", face="left", distance_from_start=inch(70),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="6HR1Y86SXM", tag="ED-Bed3-LT1", kind=DeviceKind.LIGHT, position=pt(inch(362), inch(100)),
                     room="RM-Bed3", circuit="CKT-LIGHTS", controlled_by=("ED-Bed3-SW1",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="5VE0K9X1GG", tag="ED-Bed3-SW1", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH", room="RM-Bed3", circuit="CKT-LIGHTS", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-214", face="right", distance_from_start=inch(6),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="69H6B0GG7G", tag="ED-Bed3-RC1", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Bed3", circuit="CKT-RECEPT-2", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-214", face="right", distance_from_start=inch(52),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="WJKNX56Q2H", tag="ED-Bed3-RC2", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Bed3", circuit="CKT-RECEPT-2", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-202N", face="left", distance_from_start=inch(146),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="EJC97FB1K9", tag="ED-Bed3-RC3", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Bed3", circuit="CKT-RECEPT-2", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-202N", face="left", distance_from_start=inch(14),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="YVJ11ZAWCT", tag="ED-Bed3-RC4", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Bed3", circuit="CKT-RECEPT-2", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-202", face="left", distance_from_start=inch(30),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="XMFCYY79BN", tag="ED-Bed3-RC5", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Bed3", circuit="CKT-RECEPT-2", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-DM-E", face="right", distance_from_start=inch(24),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="GPWPA8RZF9", tag="ED-Bed3-RC6", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Bed3", circuit="CKT-RECEPT-2", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-212", face="right", distance_from_start=inch(57.5),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="8AVPKBR8KR", tag="ED-Bed3-RC7", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Bed3", circuit="CKT-RECEPT-2", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-216", face="right", distance_from_start=inch(35),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="35MAE5E71D", tag="ED-Bed3-RC8", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Bed3", circuit="CKT-RECEPT-2", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(9)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-201E", face="left", distance_from_start=inch(74),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="YQFZA5YZKE", tag="ED-Bath2-LT1", kind=DeviceKind.LIGHT, position=pt(inch(263), inch(105)),
                     room="RM-Bath2", circuit="CKT-LIGHTS", controlled_by=("ED-Bath2-SW1",),
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="NSCD31JPXY", tag="ED-Bath2-SW1", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH", room="RM-Bath2", circuit="CKT-LIGHTS", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-221", face="right", distance_from_start=inch(18.5),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="SQXH40QSRP", tag="ED-Hall-LT1", kind=DeviceKind.LIGHT, position=pt(inch(200), inch(178)),
                     room="RM-Upper-Hall", circuit="CKT-LIGHTS", controlled_by=("ED-Hall-SW1", "ED-Kitchen-SW2"),
                     serves_stair="ST-MAIN",
                     mount=Mount(kind=MountKind.CEILING)),
    ElectricalDevice(uid="0EY0T64N7E", tag="ED-Hall-SW1", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH", room="RM-Upper-Hall", circuit="CKT-LIGHTS", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-210", face="right", distance_from_start=inch(170),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="3R1J90NH8H", tag="ED-Hall-RC1", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Upper-Hall", circuit="CKT-RECEPT-2", 
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-210", face="right", distance_from_start=inch(100),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
]
