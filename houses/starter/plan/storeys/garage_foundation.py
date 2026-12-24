# haus: editable
# The garage's frost walls (decision 171): 8" plain stems on 16" x 8" strips, poured on the
# basement storey's datum like W-B-*, outer faces on the garage's node lines. The strips bear
# 42" under the lowest adjacent grade (Minn. R. 1303.1600); where they cross the basement's
# over-dig they step down to bear below its 1:1 cut face (EX-HOUSE: floor -10'-7 3/8", toe
# at x~38'-7"): native at the floor west of x=40'-10", -8'-4" to 43'-4", frost depth east. The west ends butt W-B-E's outer
# face on #4 dowels drilled into it. Fill stands on both faces (the garage's stone and
# backfill to the slab, grade outside 2-5" lower), so each retains ~6" (R404.1.2's NR row).
# Tops match the house pour, -1'-1 3/8", so one line is shot and the siding courses run through.
# Under each overhead door the stem drops under the slab.
from typehaus import Footing, FoundationWall, Node
from typehaus.model import face, ft, inch, pt

NODES = [
    Node(uid="3ZG917HHT8", tag="N-GF-SW", position=pt(ft(36), ft(4)), open_end=True),
    Node(uid="QG5FZ10Z5T", tag="N-GF-S1", position=pt(inch(467.4375), ft(4))),
    Node(uid="89G9MKQQ1B", tag="N-GF-S2B", position=pt(inch(490), ft(4))),
    Node(uid="RBCQYS905D", tag="N-GF-S2C", position=pt(inch(520), ft(4))),
    Node(uid="6TR5ACTVWJ", tag="N-GF-S2", position=pt(inch(575.4375), ft(4))),
    Node(uid="T4PNXQ223R", tag="N-GF-S3", position=pt(inch(587.4375), ft(4))),
    Node(uid="7PAY0QNQQC", tag="N-GF-S4", position=pt(inch(695.4375), ft(4))),
    Node(uid="YTD1NJ9RYH", tag="N-GF-SE", position=pt(ft(60), ft(4))),
    Node(uid="K0BRXN0HY9", tag="N-GF-NE", position=pt(ft(60), ft(26))),
    Node(uid="V4KBZ01CEX", tag="N-GF-N2", position=pt(inch(520), ft(26))),
    Node(uid="J1TTH7CXM6", tag="N-GF-N3", position=pt(inch(490), ft(26))),
    Node(uid="2S43KMQFEQ", tag="N-GF-NW", position=pt(ft(36), ft(26)), open_end=True),
]

WALLS = [
    FoundationWall(uid="676JTW7XPZ", tag="W-GF-S1", start_node="N-GF-SW", end_node="N-GF-S1",
                   assembly="GARAGE_FROST_WALL_8", alignment=face("concrete-ext"),
                   top_elevation=inch(-13.375), bottom_elevation=inch(-119.375),
                   unbalanced_fill=inch(6)),
    FoundationWall(uid="RJ3469DT22", tag="W-GF-S2", start_node="N-GF-S1", end_node="N-GF-S2B",
                   assembly="GARAGE_FROST_WALL_8", alignment=face("concrete-ext"),
                   top_elevation=inch(-25), bottom_elevation=inch(-119.375),
                   unbalanced_fill=inch(6)),
    FoundationWall(uid="B57MKCQE4V", tag="W-GF-S2B", start_node="N-GF-S2B", end_node="N-GF-S2C",
                   assembly="GARAGE_FROST_WALL_8", alignment=face("concrete-ext"),
                   top_elevation=inch(-25), bottom_elevation=inch(-92),
                   unbalanced_fill=inch(6)),
    FoundationWall(uid="F5DTRJ4CBV", tag="W-GF-S2C", start_node="N-GF-S2C", end_node="N-GF-S2",
                   assembly="GARAGE_FROST_WALL_8", alignment=face("concrete-ext"),
                   top_elevation=inch(-25), bottom_elevation=inch(-68),
                   unbalanced_fill=inch(6)),
    FoundationWall(uid="F0EV347MWQ", tag="W-GF-S3", start_node="N-GF-S2", end_node="N-GF-S3",
                   assembly="GARAGE_FROST_WALL_8", alignment=face("concrete-ext"),
                   top_elevation=inch(-13.375), bottom_elevation=inch(-68),
                   unbalanced_fill=inch(6)),
    FoundationWall(uid="8S2X0EFGYC", tag="W-GF-S4", start_node="N-GF-S3", end_node="N-GF-S4",
                   assembly="GARAGE_FROST_WALL_8", alignment=face("concrete-ext"),
                   top_elevation=inch(-25), bottom_elevation=inch(-68),
                   unbalanced_fill=inch(6)),
    FoundationWall(uid="ZC74PEJS3C", tag="W-GF-S5", start_node="N-GF-S4", end_node="N-GF-SE",
                   assembly="GARAGE_FROST_WALL_8", alignment=face("concrete-ext"),
                   top_elevation=inch(-13.375), bottom_elevation=inch(-68),
                   unbalanced_fill=inch(6)),
    FoundationWall(uid="B1Y1648ZFW", tag="W-GF-E", start_node="N-GF-SE", end_node="N-GF-NE",
                   assembly="GARAGE_FROST_WALL_8", alignment=face("concrete-ext"),
                   top_elevation=inch(-13.375), bottom_elevation=inch(-68),
                   unbalanced_fill=inch(6)),
    FoundationWall(uid="T8Q3T6HWNQ", tag="W-GF-N", start_node="N-GF-NE", end_node="N-GF-N2",
                   assembly="GARAGE_FROST_WALL_8", alignment=face("concrete-ext"),
                   top_elevation=inch(-13.375), bottom_elevation=inch(-68),
                   unbalanced_fill=inch(6)),
    FoundationWall(uid="73DY7C084H", tag="W-GF-N2", start_node="N-GF-N2", end_node="N-GF-N3",
                   assembly="GARAGE_FROST_WALL_8", alignment=face("concrete-ext"),
                   top_elevation=inch(-13.375), bottom_elevation=inch(-92),
                   unbalanced_fill=inch(6)),
    FoundationWall(uid="9NDHW15Q9N", tag="W-GF-N3", start_node="N-GF-N3", end_node="N-GF-NW",
                   assembly="GARAGE_FROST_WALL_8", alignment=face("concrete-ext"),
                   top_elevation=inch(-13.375), bottom_elevation=inch(-119.375),
                   unbalanced_fill=inch(6)),
]

FOOTINGS = [
    Footing(uid="2HXW2XC6PV", tag="FT-GF-S1", under="W-GF-S1", width=inch(16), depth=inch(8), center_on="wall",
            assembly="FOOTING_STRIP"),
    Footing(uid="VXX3CFA7Z7", tag="FT-GF-S2", under="W-GF-S2", width=inch(16), depth=inch(8), center_on="wall",
            assembly="FOOTING_STRIP"),
    Footing(uid="G25FXPNSFK", tag="FT-GF-S2B", under="W-GF-S2B", width=inch(16), depth=inch(8), center_on="wall",
            assembly="FOOTING_STRIP"),
    Footing(uid="P691SZ78BD", tag="FT-GF-S2C", under="W-GF-S2C", width=inch(16), depth=inch(8), center_on="wall",
            assembly="FOOTING_STRIP"),
    Footing(uid="38RQ3HP5JC", tag="FT-GF-S3", under="W-GF-S3", width=inch(16), depth=inch(8), center_on="wall",
            assembly="FOOTING_STRIP"),
    Footing(uid="YPM7BNVKRG", tag="FT-GF-S4", under="W-GF-S4", width=inch(16), depth=inch(8), center_on="wall",
            assembly="FOOTING_STRIP"),
    Footing(uid="FGQFWSEMTX", tag="FT-GF-S5", under="W-GF-S5", width=inch(16), depth=inch(8), center_on="wall",
            assembly="FOOTING_STRIP"),
    Footing(uid="Z8NDWXB85Y", tag="FT-GF-E", under="W-GF-E", width=inch(16), depth=inch(8), center_on="wall",
            assembly="FOOTING_STRIP"),
    Footing(uid="GBW4ES82GS", tag="FT-GF-N", under="W-GF-N", width=inch(16), depth=inch(8), center_on="wall",
            assembly="FOOTING_STRIP"),
    Footing(uid="YZYHC4MED9", tag="FT-GF-N2", under="W-GF-N2", width=inch(16), depth=inch(8), center_on="wall",
            assembly="FOOTING_STRIP"),
    Footing(uid="C45CTXY6PZ", tag="FT-GF-N3", under="W-GF-N3", width=inch(16), depth=inch(8), center_on="wall",
            assembly="FOOTING_STRIP"),
]
