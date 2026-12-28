# haus: editable
# The finished basement (variant `finished-basement`; plan/finish.py assembles it). Finish
# only: partitions, doors, rooms, furniture and the devices a room needs. Services stay where
# the main house puts them, exposed overhead. A partition meeting a foundation or stair wall
# mid-length butts its face; its node sits on that wall's axis so the rooms close.
#
#   bedroom SW (egress window)   mechanical south   cinema + gym: RM-Basement, open
#   3/4 bath on the rough-in, off the gym (its fixtures and pipes: basement_bath.py)
#   storage NW, off the bedroom, with the space under the stair, the ERV and the sump
from typehaus import (
    Alarm,
    AlarmKind,
    DeviceKind,
    Door,
    ElectricalDevice,
    Furniture,
    Mount,
    MountKind,
    Node,
    Occupancy,
    Room,
    StructuralRole,
    Wall,
    deg,
    from_node,
    ft,
    inch,
    pt,
)
from typehaus.model import Location, WallAttachment

_EXPOSED = "finished with ducts, pipes and joists left open overhead"

NODES = [
    Node(uid="J57A1QEJDH", tag="N-BF-S1", position=pt(ft(11, 4), ft(0))),
    Node(uid="PR03264BMV", tag="N-BF-STUB", position=pt(ft(11, 4), inch(31.5))),
    Node(uid="T8N0371EEK", tag="N-BF-C1", position=pt(ft(11, 4), inch(114.25))),
    Node(uid="CP6T1159N2", tag="N-BF-W", position=pt(ft(0), ft(13))),
    Node(uid="TWWF954J6H", tag="N-BF-S2", position=pt(inch(222), ft(0))),
    Node(uid="VGRQYAWBJ9", tag="N-BF-C3", position=pt(inch(222), inch(114.25))),
    # On a stair wall, open_end: its framing stays whole.
    Node(uid="MJH31F49QC", tag="N-BF-STR-S", position=pt(ft(11, 4), ft(13)), open_end=True),
    Node(uid="C42SFDX2AY", tag="N-BF-K1", position=pt(ft(22), ft(13)), open_end=True),
    Node(uid="XXX8Q9PXYQ", tag="N-BF-K2", position=pt(ft(22), ft(16, 6)), open_end=True),
    Node(uid="CP6C72FN0X", tag="N-BF-E", position=pt(inch(246), ft(16, 6)), open_end=True),
    Node(uid="4KJC8PGJMB", tag="N-BF-BATH-S", position=pt(ft(14, 4), ft(16, 6)), open_end=True),
    Node(uid="RFGAFT6G04", tag="N-BF-BATH-SW", position=pt(inch(158), ft(16, 6))),
    Node(uid="XBW7HE4R3K", tag="N-BF-BATH-NW", position=pt(inch(158), inch(263.5))),
    Node(uid="KN109WQNYB", tag="N-BF-BATH-NE", position=pt(inch(246), inch(263.5))),
    Node(uid="JRDBDQSZJN", tag="N-BF-N", position=pt(inch(246), ft(26))),
]

# BED-N stands under the flush centre beam: hold it short on slip clips (role left open).
# Batt at the bedroom (sound). BED-E is 2x6 and lies under W-120, so the duct stacks drop into its bays.
# GYM-W lies under W-131 and swallows the soil stack; BATH-N is the bath's 2x6 wet wall.
WALLS = [
    # Stops under the study's two duct feet in the corner; the gap over it is boxed in.
    Wall(uid="525CKST8XJ", tag="W-BF-BED-E0", start_node="N-BF-STUB", end_node="N-BF-S1", assembly="INT_2X6_PLUMBING", structural_role=StructuralRole.NONBEARING,
         top=inch(82)),
    Wall(uid="AWMDVS0PD0", tag="W-BF-BED-E1", start_node="N-BF-C1", end_node="N-BF-STUB", assembly="INT_2X6_PLUMBING", structural_role=StructuralRole.NONBEARING),
    Wall(uid="N434CC0CCV", tag="W-BF-BED-E2", start_node="N-BF-C1", end_node="N-BF-STR-S", assembly="INT_2X6_PLUMBING", structural_role=StructuralRole.NONBEARING),
    Wall(uid="V6Z8F1Q0FD", tag="W-BF-BED-N", start_node="N-BF-W", end_node="N-BF-STR-S", assembly="INT_2X4_BATT_HALF"),
    Wall(uid="84XT9H4JJT", tag="W-BF-MECH-N", start_node="N-BF-C1", end_node="N-BF-C3", assembly="INT_2X4_BATT_HALF", structural_role=StructuralRole.NONBEARING),
    Wall(uid="MHE6XXFB3H", tag="W-BF-MECH-E", start_node="N-BF-S2", end_node="N-BF-C3", assembly="INT_2X4_PARTITION", structural_role=StructuralRole.NONBEARING),
    Wall(uid="WYVBW29RJ0", tag="W-BF-GYM-W1", start_node="N-BF-E", end_node="N-BF-BATH-NE", assembly="INT_2X6_PLUMBING", structural_role=StructuralRole.NONBEARING),
    Wall(uid="ECQHN8FXGY", tag="W-BF-GYM-W2", start_node="N-BF-N", end_node="N-BF-BATH-NE", assembly="INT_2X6_PLUMBING", structural_role=StructuralRole.NONBEARING),
    Wall(uid="ZDCDXTX9M0", tag="W-BF-BATH-N", start_node="N-BF-BATH-NE", end_node="N-BF-BATH-NW", assembly="INT_2X6_PLUMBING", structural_role=StructuralRole.NONBEARING),
    Wall(uid="32W5FE43A0", tag="W-BF-BATH-W", start_node="N-BF-BATH-SW", end_node="N-BF-BATH-NW", assembly="INT_2X4_PARTITION", structural_role=StructuralRole.NONBEARING),
    Wall(uid="HNQ2Y26R5S", tag="W-BF-BATH-S", start_node="N-BF-BATH-SW", end_node="N-BF-BATH-S", assembly="INT_2X4_PARTITION", structural_role=StructuralRole.NONBEARING),
    Wall(uid="TPSY5RYX0B", tag="W-BF-UNDER", start_node="N-BF-K1", end_node="N-BF-K2", assembly="INT_2X4_PARTITION", structural_role=StructuralRole.NONBEARING,
         top=inch(24)),
]

# The mechanical door is louvred: the heat-pump water heater breathes through it.
OPENINGS = [
    Door(uid="WMZAD0A19Z", tag="D-BF-BED", host="W-BF-BED-E2", type_ref="DT-INT-SWING30-SC-CUT34",
         position=from_node("N-BF-C1", inch(3.85)), hinge="north", swing="east"),
    Door(uid="VHY5DP9RMP", tag="D-BF-MECH", host="W-BF-MECH-N", type_ref="DT-INT-LOUVRE32",
         position=from_node("N-BF-C1", inch(38.875)), hinge="east", swing="north"),
    Door(uid="M2PZ8FMCAH", tag="D-BF-STOR", host="W-BF-BED-N", type_ref="DT-INT-SWING32",
         position=from_node("N-BF-W", inch(38.875)), hinge="west", swing="north"),
    Door(uid="FQMJYZ9QCS", tag="D-BF-BATH", host="W-BF-GYM-W1", type_ref="DT-INT-SWING30",
         position=from_node("N-BF-E", inch(28.5)), hinge="north", swing="east"),
]

ROOMS = [
    Room(uid="STYQ15V782", tag="RM-B-Bedroom", seed=pt(ft(4), ft(6)), occupancy=Occupancy.BEDROOM,
         floor_finish="sealed-concrete", exposed_services=_EXPOSED),
    Room(uid="XPPN5A6MEM", tag="RM-B-Mech", seed=pt(inch(170), ft(6)), occupancy=Occupancy.MECHANICAL,
         floor_finish="sealed-concrete", exposed_services=_EXPOSED),
    Room(uid="56P25VBW14", tag="RM-B-Bath", seed=pt(inch(218), inch(240)), occupancy=Occupancy.BATHROOM,
         floor_finish="sealed-concrete", exposed_services=_EXPOSED),
    Room(uid="GWQMG8BAFY", tag="RM-B-Storage", seed=pt(ft(5), ft(20)), occupancy=Occupancy.STORAGE,
         floor_finish="sealed-concrete", exposed_services=_EXPOSED),
]

ALARMS = [
    Alarm(uid="2TF7NHVMYV", tag="AL-B-Bedroom", kind=AlarmKind.SMOKE, smoke_sensor="photoelectric",
          room="RM-B-Bedroom", circuit="CKT-ALARMS"),
]

DEVICES = [
    # A switch at each new door's latch side.
    ElectricalDevice(uid="883TB2MAH7", tag="ED-B-BED-SW", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH",
                     room="RM-B-Bedroom", circuit="CKT-LIGHTS",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-BF-BED-E1", face="right", distance_from_start=inch(8),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="HY47ZRA5D6", tag="ED-B-MECH-SW", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH",
                     room="RM-B-Mech", circuit="CKT-LIGHTS",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-BF-MECH-N", face="right", distance_from_start=inch(32),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="P7Q1DVEQ0J", tag="ED-B-STOR-SW", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH",
                     room="RM-B-Storage", circuit="CKT-LIGHTS",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-BF-BED-N", face="left", distance_from_start=inch(80),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    # NEC 210.52(A) receptacles: bedroom.
    ElectricalDevice(uid="X1FDEEQ388", tag="ED-B-BED-RC1", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE",
                     room="RM-B-Bedroom", circuit="CKT-BSMT",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-S", face="left", distance_from_start=inch(96),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="2K9RPEH761", tag="ED-B-BED-RC2", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE",
                     room="RM-B-Bedroom", circuit="CKT-BSMT",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-W", face="left", distance_from_start=inch(230),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="31YYR0JS77", tag="ED-B-BED-RC3", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE",
                     room="RM-B-Bedroom", circuit="CKT-BSMT",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-BF-BED-N", face="right", distance_from_start=inch(24),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="DQZDDR8MHD", tag="ED-B-BED-RC4", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE",
                     room="RM-B-Bedroom", circuit="CKT-BSMT",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-BF-BED-E1", face="right", distance_from_start=inch(58.25),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="RPJPV4KF13", tag="ED-B-BED-RC6", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE",
                     room="RM-B-Bedroom", circuit="CKT-BSMT",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-BF-BED-N", face="right", distance_from_start=inch(104),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # Mechanical: one for service.
    ElectricalDevice(uid="7FTK4X286T", tag="ED-B-MECH-RC", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-RECEPTACLE-GFCI", room="RM-B-Mech", circuit="CKT-BSMT",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-BF-MECH-E", face="left", distance_from_start=inch(59),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    # Cinema and gym: the unfinished basement's three stay; these fill the wall spaces.
    ElectricalDevice(uid="GVJ2N38RDP", tag="ED-B-REC-RC1", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE",
                     room="RM-Basement", circuit="CKT-BSMT",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-BF-MECH-E", face="right", distance_from_start=inch(76),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="E9P7NFPQ0H", tag="ED-B-REC-RC2", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE",
                     room="RM-Basement", circuit="CKT-BSMT",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-S", face="left", distance_from_start=inch(240),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="5TAZX8WWZX", tag="ED-B-REC-RC3", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE",
                     room="RM-Basement", circuit="CKT-BSMT",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-E", face="left", distance_from_start=inch(75),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="VYJSE4HYT7", tag="ED-B-REC-RC4", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE",
                     room="RM-Basement", circuit="CKT-BSMT",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-E", face="left", distance_from_start=inch(219),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="J6540VS1YJ", tag="ED-B-REC-RC5", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE",
                     room="RM-Basement", circuit="CKT-BSMT",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-N", face="left", distance_from_start=inch(72),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="KKR441884F", tag="ED-B-REC-RC6", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE",
                     room="RM-Basement", circuit="CKT-BSMT",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-BF-GYM-W2", face="left", distance_from_start=inch(24),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="RD7XMT1HKR", tag="ED-B-REC-RC7", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE",
                     room="RM-Basement", circuit="CKT-BSMT",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-STR-S", face="right", distance_from_start=inch(158),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="K3FACK62RW", tag="ED-B-REC-RC8", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE",
                     room="RM-Basement", circuit="CKT-BSMT",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-BF-MECH-N", face="left", distance_from_start=inch(13),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="1WXGDDNRZB", tag="ED-B-REC-RC9", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE",
                     room="RM-Basement", circuit="CKT-BSMT",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-STR-S", face="right", distance_from_start=inch(22),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="X4NJ1VKQN8", tag="ED-B-REC-RC10", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE",
                     room="RM-Basement", circuit="CKT-BSMT",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-STR-N", face="left", distance_from_start=inch(84),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="WY592JJ7TX", tag="ED-B-BED-RC5", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE",
                     room="RM-B-Bedroom", circuit="CKT-BSMT",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-S", face="left", distance_from_start=inch(18),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="WX6P45H1GC", tag="ED-B-REC-RC11", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE",
                     room="RM-Basement", circuit="CKT-BSMT",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-S", face="left", distance_from_start=inch(396),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="GRFYZX8YM5", tag="ED-B-REC-RC12", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE",
                     room="RM-Basement", circuit="CKT-BSMT",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-STR-N", face="left", distance_from_start=inch(128),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
]

FURNITURE = [
    # Head on the west wall, clear of both doors; the window steps stay where they are.
    Furniture(uid="ZWAFWWA2H8", tag="FU-BF-BED", type_ref="FURN-BED-QUEEN-PLATFORM", room="RM-B-Bedroom",
              position=pt(inch(53), inch(92)), rotation=deg(90)),
    Furniture(uid="MWBFWB9C7C", tag="FU-BF-CHEST", type_ref="FURN-CHEST-34", room="RM-B-Bedroom",
              position=pt(inch(122.8), inch(56)), rotation=deg(-90)),
    # Cinema: a sofa facing the television on the mechanical room's wall. The panel's
    # 30" x 36" working space (x 357-387) stays clear.
    Furniture(uid="1MYZQBZ4C5", tag="FU-BF-SOFA", type_ref="FURN-SOFA-84", room="RM-Basement",
              position=pt(inch(326), inch(68)), rotation=deg(-90)),
    Furniture(uid="6PQ3B2F865", tag="FU-BF-TV", type_ref="FURN-TV-65-WALL", room="RM-Basement",
              mount=Mount(kind=MountKind.WALL, elevation=inch(30)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-BF-MECH-E", face="right", distance_from_start=inch(66),
                  normal_gap=inch(0), rotation_offset=deg(180)))),
    # Gym.
    Furniture(uid="7NXKENTMYM", tag="FU-BF-TREADMILL", type_ref="FURN-GYM-TREADMILL", room="RM-Basement",
              position=pt(inch(398), inch(254)), rotation=deg(0)),
    Furniture(uid="JJ389WB7ZQ", tag="FU-BF-BENCH", type_ref="FURN-GYM-BENCH", room="RM-Basement",
              position=pt(inch(324), inch(262)), rotation=deg(0)),
]
