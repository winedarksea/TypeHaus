# haus: editable
# Catlin lighting — the basement stair hall, its lobe and the bath (split from
# plan/lighting_basement.py 2026-12-21 for length; uids and tags unchanged). Composed in
# plan/manifest.py. Conventions: plan/lighting_basement.py.

from typehaus.model import (
    DeviceKind,
    ElectricalDevice,
    Location,
    Mount,
    MountKind,
    WallAttachment,
    deg,
    ft,
    inch,
    pt,
)

BASEMENT_STAIR_LIGHTING = [
    # RM-B-STAIR's landing lights (owner, 2026-11-25): two recessed cans over the two
    # half-landings, one per lane, on CKT-LT-BSMT (not backup; ED-M-STAIR-NIGHT-LT is the
    # outage light) and the stair's 3-way pair. They recess into ST-M2S's landing underside
    # (painted gypsum at +51.89" abs), which a ceiling mount over FO-M-STAIR's open well hangs
    # from (resolve/placeables.py). y=33'-11 1/2" is the mid-bay between that landing's joists
    # at 399.1"/415.1"; x=190" is the hall cans' line, x=145 1/2" the west lane's centre. The
    # railing tape LR-B-STAIR-RAIL and its supply ED-B-STAIR-LT-PSU are retired.
    ElectricalDevice(uid="9KFSBVZDPD", tag="ED-B-STAIR-LAND-CAN1", kind=DeviceKind.LIGHT,
                     position=pt(inch(145.5), inch(407.5)), type_ref="ED-T-LT-CAN4",
                     circuit="CKT-LT-BSMT", room="RM-B-STAIR", serves_stair="ST-B2M",
                     controlled_by=("ED-B-STAIR-SW", "ED-M-STAIR-SW"),
                     mount=Mount(kind=MountKind.CEILING, recessed_into_host_surface=True)),
    ElectricalDevice(uid="BSSN4HYTM5", tag="ED-B-STAIR-LAND-CAN2", kind=DeviceKind.LIGHT,
                     position=pt(inch(190), inch(407.5)), type_ref="ED-T-LT-CAN4",
                     circuit="CKT-LT-BSMT", room="RM-B-STAIR", serves_stair="ST-B2M",
                     controlled_by=("ED-B-STAIR-SW", "ED-M-STAIR-SW"),
                     mount=Mount(kind=MountKind.CEILING, recessed_into_host_surface=True)),
    # The 3-way at the stair foot. It hung on W-B-STR3's east face at (10'-4 3/8", 26'-6")
    # until 2026-09-05, which the under-stair closet then enclosed — so it moved across the
    # well onto **W-B-WELL-HEAD's east face** (x=14'-2 1/4") at the same height, level with the
    # bathroom's north wall. That is the hall side, which is where you reach for it.
    # y=25'-9 3/4", 3 3/4" north of W-B-BA-E's end; that face is flush with this one since
    # 2026-11-16, so the offset is no longer forced, and it is still the first thing your
    # hand finds at the stair foot. The box nails beside the stub's own end stud (2026-11-20).
    ElectricalDevice(uid="QTB000HAAA", tag="ED-B-STAIR-SW", kind=DeviceKind.SWITCH,
                     type_ref="ED-T-LEV-SW3",
                     circuit="CKT-LT-BSMT", room="RM-B-STAIR",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(46)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-WELL-HEAD", face="right", distance_from_start=inch(3.75),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # The can lights the HALL — the slot between W-B-BA-E and W-B-CN2 — centred in it and
    # level with D-B-BATH's leaf. The slot was 3'-2 5/8" and the can sat at x=15'-9";
    # sliding W-B-BA-E 1 5/16" west onto the well partition's line (2026-09-05) made it
    # **3'-4", x 14'-2"..17'-6"** (since 2026-10-30), whose centre is x=15'-10". x=14' would still
    # put the can inside W-B-BA-E's studs. It no longer runs "south to O-B-HALL": since
    # 2026-09-07 the slot runs to the sauna wall and this is the first of four cans on it.
    ElectricalDevice(uid="QTB000JAAA", tag="ED-B-STAIR-CAN1", kind=DeviceKind.LIGHT,
                     position=pt(inch(190), ft(23, 6)), type_ref="ED-T-LT-CAN4",
                     circuit="CKT-LT-BSMT", room="RM-B-STAIR",
                     controlled_by=("ED-B-STAIR-SW", "ED-M-STAIR-SW"),
                     mount=Mount(kind=MountKind.CEILING, recessed_into_host_surface=True)),
    # ** THREE MORE CANS DOWN THE EXTENDED HALL (2026-09-07). ** The hall is 15'-6" of
    # windowless circulation now and CAN1 alone lit its north quarter. Same type, same
    # circuit, same two-way pair, on the same x=190" centre line — the new wall's east face
    # lands at 170.0725" and W-B-CN2's west face at 210", so the centre did not move when
    # the slot grew. (South of y=13'-10" the east side is W-B-CS3's face at 212.615" and the
    # true centre is 191 5/16"; holding 190" keeps the ladder straight, which is worth more
    # than 1 5/16" on a 3" aperture.) The three are 19.5 VA (6.5 W PAR20), on CKT-LT-BSMT.
    #
    # ** THE MIDDLE ONE IS AT 15'-0", NOT THE 15'-6" A 4'-0" LADDER WANTS. ** PR-B-HW-SAUNA
    # crosses the hall east-west at y=15'-6", 2 9/16" below the finished ceiling, and a
    # recessed can wants that plane for its trim. 15'-0" is 6" clear of the pipe and leaves
    # 4'-0"/4'-6"/3'-6" spacings, which nobody standing in a 3'-4" hall can read.
    #
    # Recessing is legitimate here: this hall's ceiling is FS-M-WEST's joist bays, with depth
    # for the 6" housing.
    ElectricalDevice(uid="J2YZPDZ9MP", tag="ED-B-STAIR-CAN2", kind=DeviceKind.LIGHT,
                     position=pt(inch(190), ft(19, 6)), type_ref="ED-T-LT-CAN4",
                     circuit="CKT-LT-BSMT", room="RM-B-STAIR",
                     controlled_by=("ED-B-STAIR-SW", "ED-M-STAIR-SW"),
                     mount=Mount(kind=MountKind.CEILING, recessed_into_host_surface=True)),
    ElectricalDevice(uid="780QDKJASC", tag="ED-B-STAIR-CAN3", kind=DeviceKind.LIGHT,
                     position=pt(inch(190), ft(15)), type_ref="ED-T-LT-CAN4",
                     circuit="CKT-LT-BSMT", room="RM-B-STAIR",
                     controlled_by=("ED-B-STAIR-SW", "ED-M-STAIR-SW"),
                     mount=Mount(kind=MountKind.CEILING, recessed_into_host_surface=True)),
    # The lobe west of the hall (2026-12-21), on CAN3's y=15'-0" line: between D-B-SHOP and the
    # water heater, in the joist bay south of PR-M-S-SUITE-DRAIN's and west of PR-B-CW-WH.
    ElectricalDevice(uid="NBQB75QAKT", tag="ED-B-STAIR-CAN4", kind=DeviceKind.LIGHT,
                     position=pt(inch(146), ft(15)), type_ref="ED-T-LT-CAN4",
                     circuit="CKT-LT-BSMT", room="RM-B-STAIR",
                     controlled_by=("ED-B-STAIR-SW", "ED-M-STAIR-SW"),
                     mount=Mount(kind=MountKind.CEILING, recessed_into_host_surface=True)),
    # The hall's old fourth can, inside RM-B-BATH since 2026-11-25: the bath's ceiling light,
    # south of DU-B-ERV-R-GYM's leg and over the open floor, clear of the pan (2026-12-21).
    ElectricalDevice(uid="K96T60Y9RX", tag="ED-B-BATH-CAN1", kind=DeviceKind.LIGHT,
                     position=pt(inch(160), ft(10, 4)), type_ref="ED-T-LT-CAN4",
                     circuit="CKT-LT-BSMT", room="RM-B-BATH",
                     controlled_by=("ED-B-BATH-SW",),
                     mount=Mount(kind=MountKind.CEILING, recessed_into_host_surface=True)),

    # RM-B-BATH (moved north of the sauna 2026-11-25). On CKT-LT-BSMT, off backup
    # (notes/backup_power.md §5): ED-B-BATH-CAN1 (the old hall CAN4, now inside the bath)
    # and the VALLMORA over the mirror (plan/mirrors.py). The switch is on W-B-BT-N's bath face
    # at D-B-BATH's latch (east) side.
    ElectricalDevice(uid="QTB000LAAA", tag="ED-B-BATH-SW", kind=DeviceKind.SWITCH,
                     type_ref="ED-T-LEV-SW1",
                     circuit="CKT-LT-BSMT", room="RM-B-BATH",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(46)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-BT-N", face="right", distance_from_start=inch(51),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
]
