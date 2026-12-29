# haus: editable
# Main storey: 26' x 36' outside of framing (decision 167, the two-storey family box).
#
#   x=0      11'-4"   15'    20'-6"           36'
#   y=26 +--------+-----+------+--------------+  north (yard)
#        |  FLEX  |LINEN| BATH1|   KITCHEN    |
#        |        +hall-+      | sink on 20'-6"
#   16'6"|        +=====STAIR (up W)====+     | <- D-108 east door
#   y=13 +--brg---+-O-101--brg----------+ BM-FLUSH
#        | LIVING |   gallery   |   DINING    |
#   7'9" |        +-D-103-------+             |
#        |        | ENTRY  bench|             |
#   y=0  +--------+-W/D-D-101-+--+-------------+  south (street; D-101 centred, x=18')
#
# The stair, its well and the y=13' bearing line are the Cape's: the foot opens east into
# the kitchen/dining room, the head lands at the x=11'-4" partition. Node lines are the
# studs' outside face. The gables carry their trusses' strip of roof, so they are bearing (IRC R202).
# Partitions are nonbearing: the upper trusses clear-span 26'.
from typehaus import (
    Alarm,
    AlarmKind,
    Beam,
    DeckLayer,
    Door,
    FloorOpening,
    FloorSystem,
    JoistReinforcement,
    JoistSpec,
    Layer,
    LayerFunction,
    Node,
    Occupancy,
    PlyFastening,
    PublishedSpan,
    Railing,
    RailingKind,
    Room,
    RoughOpening,
    Stair,
    StructuralRole,
    Wall,
    Window,
    face,
    from_node,
    ft,
    inch,
    pt,
)

NODES = [
    Node(uid="N001AAAAAA", tag="N-1", position=pt(ft(0), ft(0))),
    Node(uid="N002AAAAAA", tag="N-2", position=pt(ft(36), ft(0))),
    Node(uid="N003AAAAAA", tag="N-3", position=pt(ft(36), ft(26))),
    Node(uid="N004AAAAAA", tag="N-4", position=pt(ft(0), ft(26))),
    Node(uid="YFHY6FSA7P", tag="N-S1", position=pt(ft(11, 4), ft(0))),
    Node(uid="54ZJCAYQEP", tag="N-S2", position=pt(ft(20, 6), ft(0))),
    Node(uid="5CFSPYT2Z8", tag="N-W1", position=pt(ft(0), ft(13))),
    Node(uid="G1MKVK3056", tag="N-N1", position=pt(ft(20, 6), ft(26))),
    # Splits the kitchen's north wall so its studs run on the wet wall's grid, shared with W-203K above.
    Node(uid="QD7HDHZ2YD", tag="N-N0", position=pt(ft(31, 2), ft(26))),
    Node(uid="032MFWXCWF", tag="N-N2", position=pt(ft(15), ft(26))),
    Node(uid="Q4KJ0WE95B", tag="N-N3", position=pt(ft(11, 4), ft(26))),
    # The bearing line.
    Node(uid="SJJ9HDSM9R", tag="N-C1", position=pt(ft(11, 4), ft(13))),
    Node(uid="9AZEDWB5Y9", tag="N-C2", position=pt(ft(20, 6), ft(13))),
    Node(uid="0QKPTFGTG7", tag="N-C3", position=pt(ft(24, 8), ft(13))),
    Node(uid="Y0B4PA9E42", tag="N-C4", position=pt(ft(26, 2.375), ft(13)), open_end=True),
    # The stair's north wall, split where the hall and wet wall tee in.
    Node(uid="KEH37HRGY0", tag="N-ST1", position=pt(ft(11, 4), ft(16, 6))),
    Node(uid="NXR92QPG2N", tag="N-ST3", position=pt(ft(15), ft(16, 6))),
    Node(uid="BEFK7DSZK3", tag="N-ST4", position=pt(ft(20, 6), ft(16, 6))),
    Node(uid="K8BAWR11ED", tag="N-ST2", position=pt(ft(26, 2.375), ft(16, 6)), open_end=True),
    # The linen closet's south wall.
    Node(uid="X70EHG8AP2", tag="N-CL1", position=pt(ft(11, 4), ft(21))),
    Node(uid="DFX08BHFAM", tag="N-CL2", position=pt(ft(15), ft(21))),
    # The entry's north wall.
    Node(uid="X73MB51XDQ", tag="N-EN1", position=pt(ft(11, 4), ft(7, 9))),
    Node(uid="1RXKEHBNQS", tag="N-EN2", position=pt(ft(20, 6), ft(7, 9))),
    # The basement beams: outer ends 5" on the end pours' sills, 3" in from the outer face;
    # inner ends lapping W-B-STR-S by 5 1/2".
    Node(uid="0JR2VM3H3Q", tag="N-BM-W", position=pt(inch(3), ft(13))),
    Node(uid="QF5KD65JQB", tag="N-BM-WI", position=pt(inch(141.5), ft(13))),
    Node(uid="463QSE25N4", tag="N-BM-EI", position=pt(inch(298.875), ft(13))),
    Node(uid="E0HX6CNV4S", tag="N-BM-E", position=pt(inch(429), ft(13))),
]

# `top` unset: every main wall stops under FS-UPPER (plate top 8'-1 7/8" off the datum).
WALLS = [
    # --- exterior, split at each partition tee ----------------------------------------
    Wall(uid="JJDNAQJHB7", tag="W-101W", start_node="N-1", end_node="N-S1", assembly="HOUSE_WALL_2X6_ISS_VINYL_S",
         alignment=face("stud-ext"), structural_role=StructuralRole.BEARING),
    Wall(uid="W101AAAAAA", tag="W-101", start_node="N-S1", end_node="N-S2",
         assembly="HOUSE_WALL_2X6_ISS_VINYL_S", alignment=face("stud-ext"),
         structural_role=StructuralRole.BEARING, stacks_on="W-B-S"),
    Wall(uid="Y4YXGX2WDZ", tag="W-101E", start_node="N-S2", end_node="N-2", assembly="HOUSE_WALL_2X6_ISS_VINYL_S",
         alignment=face("stud-ext"), structural_role=StructuralRole.BEARING),
    Wall(uid="W102AAAAAA", tag="W-102", start_node="N-2", end_node="N-3",
         assembly="HOUSE_WALL_2X6_ISS_VINYL", alignment=face("stud-ext"),
         structural_role=StructuralRole.BEARING),
    Wall(uid="CA3Z12CH34", tag="W-103E", start_node="N-3", end_node="N-N0", assembly="HOUSE_WALL_2X6_ISS_VINYL",
         alignment=face("stud-ext"), structural_role=StructuralRole.BEARING, stacks_on="W-B-N"),
    Wall(uid="T255MBQ7WG", tag="W-103K", start_node="N-N0", end_node="N-N1", assembly="HOUSE_WALL_2X6_ISS_VINYL",
         alignment=face("stud-ext"), structural_role=StructuralRole.BEARING, stacks_on="W-B-N"),
    Wall(uid="VAMAXG84VD", tag="W-103M", start_node="N-N1", end_node="N-N2", assembly="HOUSE_WALL_2X6_ISS_VINYL",
         alignment=face("stud-ext"), structural_role=StructuralRole.BEARING),
    Wall(uid="W103AAAAAA", tag="W-103", start_node="N-N2", end_node="N-N3",
         assembly="HOUSE_WALL_2X6_ISS_VINYL", alignment=face("stud-ext"),
         structural_role=StructuralRole.BEARING),
    Wall(uid="5A5S43Z0SB", tag="W-103W", start_node="N-N3", end_node="N-4", assembly="HOUSE_WALL_2X6_ISS_VINYL",
         alignment=face("stud-ext"), structural_role=StructuralRole.BEARING),
    Wall(uid="W104AAAAAA", tag="W-104", start_node="N-4", end_node="N-W1",
         assembly="HOUSE_WALL_2X6_ISS_VINYL", alignment=face("stud-ext"),
         structural_role=StructuralRole.BEARING, stacks_on="W-B-W"),
    Wall(uid="JPQ010GK4H", tag="W-104S", start_node="N-W1", end_node="N-1", assembly="HOUSE_WALL_2X6_ISS_VINYL_S",
         alignment=face("stud-ext"), structural_role=StructuralRole.BEARING),
    # --- the bearing line (y=13'), over W-B-STR-S and its two beams --------------------
    Wall(uid="EXV7M2MYMP", tag="W-110", start_node="N-W1", end_node="N-C1", assembly="INT_2X4_STAGGERED_X_HALF",
         structural_role=StructuralRole.BEARING),
    Wall(uid="7NEXB3MR9H", tag="W-111", start_node="N-C1", end_node="N-C2", assembly="INT_2X6_BRG",
         structural_role=StructuralRole.BEARING, stacks_on="W-B-STR-S"),
    Wall(uid="YACCRHHS5T", tag="W-112", start_node="N-C2", end_node="N-C3", assembly="INT_2X6_BRG",
         structural_role=StructuralRole.BEARING),
    # Runs on past the core to the stair foot so the south stringer is carried full length;
    # BM-FLUSH takes the line on from its end.
    Wall(uid="7HKC5G3EQH", tag="W-113", start_node="N-C3", end_node="N-C4", assembly="INT_2X6_BRG",
         structural_role=StructuralRole.BEARING),
    # --- x=11'-4": entry | living, living | gallery; flex | landing, hall, linen ---------
    # 2x6 where the basement duct stacks climb: 3 1/4" stacks leave 1 1/8" of plate a side.
    Wall(uid="48YHPKSGGF", tag="W-120", start_node="N-S1", end_node="N-EN1", assembly="INT_2X6_PLUMBING",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="GEYVRZPGB7", tag="W-120N", start_node="N-EN1", end_node="N-C1", assembly="INT_2X6_PLUMBING",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="BBQ8A7ZDJ5", tag="W-121", start_node="N-C1", end_node="N-ST1", assembly="INT_2X4_BATT_HALF",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="P3VS5P7MQX", tag="W-122", start_node="N-ST1", end_node="N-CL1", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="S4202T8PT0", tag="W-123", start_node="N-CL1", end_node="N-N3", assembly="INT_2X6_PLUMBING",
         structural_role=StructuralRole.NONBEARING),
    # --- x=20'-6": entry | dining (the washer box), gallery | dining ---------------------
    Wall(uid="ED1W6K9A14", tag="W-125", start_node="N-S2", end_node="N-EN2", assembly="INT_2X6_PLUMBING",
         structural_role=StructuralRole.NONBEARING),
    # Its dining face is flush with W-125's 2x6; the 2" step falls behind W-130's end.
    Wall(uid="9KQ4Q731B7", tag="W-126", start_node="N-EN2", end_node="N-C2", assembly="INT_2X4_PARTITION",
         alignment=face("stud-ext", offset=inch(-2.75)), structural_role=StructuralRole.NONBEARING),
    # --- the entry's north wall ----------------------------------------------------------
    Wall(uid="KK7FFFEFQF", tag="W-130", start_node="N-EN1", end_node="N-EN2", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    # --- the wet wall (x=20'-6"): Bath 1 west, kitchen sink east; the chase runs to the roof
    Wall(uid="PP2S7CCNKB", tag="W-131", start_node="N-ST4", end_node="N-N1", assembly="INT_2X6_PLUMBING",
         structural_role=StructuralRole.NONBEARING),
    # --- the stair's north wall: carries the north stringer and FO-UP-STAIR's header ---
    Wall(uid="2B0A99HR0X", tag="W-140", start_node="N-ST1", end_node="N-ST3", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.BEARING),
    Wall(uid="V9M9J8GPBQ", tag="W-140M", start_node="N-ST3", end_node="N-ST4", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.BEARING),
    Wall(uid="5HNT8EYT60", tag="W-140E", start_node="N-ST4", end_node="N-ST2", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.BEARING),
    # --- the hall: linen north, Bath 1 east ----------------------------------------------
    Wall(uid="373CZ7D2DA", tag="W-141", start_node="N-CL1", end_node="N-CL2", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="W55MC1C1HC", tag="W-142", start_node="N-ST3", end_node="N-CL2", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="CCYYPWZMR7", tag="W-143", start_node="N-CL2", end_node="N-N2", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
]

# R303.1: 8% glazing / 4% openable per habitable room. Inward tilt-turns (plan/window_types.py);
# every WT-2748 is an R310 escape size (notes/starter_basis.md 2).
OPENINGS = [
    Door(uid="D101AAAAAA", tag="D-101", host="W-101", type_ref="DT-EXT-SWING36", egress=True,
         position=from_node("N-S1", inch(60.88)), hinge="east", swing="north"),
    # The house-to-garage door (R302.5.1), clear of BM-FLUSH's bearing at y=13'.
    Door(uid="0EC18215AE", tag="D-108", host="W-102", type_ref="DT-EXT-SWING36-GAR",
         position=from_node("N-2", inch(166)), hinge="north", swing="west"),
    Door(uid="9JYJWKDKQK", tag="D-103", host="W-130", type_ref="DT-INT-SWING32",
         position=from_node("N-EN1", inch(38)), hinge="east", swing="north"),
    Door(uid="BC4KNB47WV", tag="D-104", host="W-122", type_ref="DT-INT-SWING32-SC",
         position=from_node("N-ST1", inch(8)), hinge="north", swing="west"),
    Door(uid="73YQYJP3SX", tag="D-105", host="W-142", type_ref="DT-INT-SWING32-SC",
         position=from_node("N-ST3", inch(8)), hinge="north", swing="west"),
    # Clears W-123's king stud; its casing meets the hall base, scribed 1/8" at the linen side.
    Door(uid="A55TTXJ4A4", tag="D-106", host="W-141", type_ref="DT-INT-SWING30",
         position=from_node("N-CL1", inch(5.9375)), hinge="east", swing="north"),
    # Cased openings: gallery -> landing, landing -> hall, living -> gallery -> dining.
    RoughOpening(uid="FEJPMWWV7S", tag="O-101", host="W-111", position=from_node("N-C1", inch(5)),
                 width=inch(32), height=ft(6, 8), sill_height=inch(0)),
    RoughOpening(uid="65YSDDSJ74", tag="O-102", host="W-140", position=from_node("N-ST1", inch(5)),
                 width=inch(31), height=ft(6, 8), sill_height=inch(0)),
    RoughOpening(uid="3Q58VTBHM2", tag="O-103", host="W-120N", position=from_node("N-EN1", inch(8)),
                 width=inch(48), height=ft(6, 8), sill_height=inch(0)),
    RoughOpening(uid="Q0V1JD72DX", tag="O-104", host="W-126", position=from_node("N-EN2", inch(8)),
                 width=inch(48), height=ft(6, 8), sill_height=inch(0)),
    # Living: south and west.
    Window(uid="WN10AAAAAA", tag="WIN-101", host="W-101W", type_ref="WT-2748",
           position=from_node("N-1", inch(50.25)), sill_height=ft(2, 8), hinge="east"),
    # Entry: over the washer and dryer, centre x=13'-4" (mirrors WIN-105 about D-101's 18'-0");
    # WIN-105's size and sill, fixed (the pair stands under it); 23" off the door, so tempered.
    Window(uid="WN1EAAAAAA", tag="WIN-110", host="W-101", type_ref="WT-2748-FIX-T",
           position=from_node("N-S1", inch(10.25)), sill_height=ft(2, 8)),
    # West gable: WIN-102/103 centred 6'-8" off each corner, under WIN-202/205; W-104S lays
    # out from the line's corner origin, W-104 from N-4, so both land on a stud line.
    Window(uid="WN11AAAAAA", tag="WIN-102", host="W-104S", type_ref="WT-2748",
           position=from_node("N-W1", inch(62.25)), sill_height=ft(2, 8), hinge="south"),
    # Flex: two escape windows, north and west; the west sash turns in over the bed (FU-Flex-BED). The north elevation shares one glass
    # centre a storey: 64" here, set by the kitchen counter and splash under WIN-108; 60" upstairs.
    Window(uid="WN12AAAAAA", tag="WIN-103", host="W-104", type_ref="WT-2748",
           position=from_node("N-4", inch(66.25)), sill_height=ft(2, 8), hinge="south"),
    Window(uid="WN13AAAAAA", tag="WIN-104", host="W-103W", type_ref="WT-2748",
           position=from_node("N-N3", inch(18.25)), sill_height=ft(3, 4), hinge="west"),
    # Dining: two south (the east wall is the garage's).
    Window(uid="NFETQYN8R1", tag="WIN-105", host="W-101E", type_ref="WT-2748",
           position=from_node("N-S2", inch(12.25)), sill_height=ft(2, 8), hinge="east"),
    Window(uid="R906F7CEVN", tag="WIN-109", host="W-101E", type_ref="WT-2748",
           position=from_node("N-S2", inch(108.25)), sill_height=ft(2, 8), hinge="east"),
    # Kitchen: over the prep drawers, sill 4" above the counter; 3' clear of the range hood's
    # cap at x=30'-6" (exhaust.py), so 16" west of WIN-104's mirror.
    # Bath 1 has no window: its only outside wall is the shower's.
    Window(uid="KBVSKRXVFE", tag="WIN-108", host="W-103K", type_ref="WT-2748",
           position=from_node("N-N0", inch(50.25)), sill_height=ft(3, 4), hinge="west"),
]

ROOMS = [
    Room(uid="RMMNAAAAAA", tag="RM-Main", name="Living", seed=pt(ft(5), ft(6)),
         occupancy=Occupancy.LIVING, floor_finish="oak"),
    Room(uid="3YBACT29X3", tag="RM-Entry", seed=pt(ft(15), ft(4)), occupancy=Occupancy.LAUNDRY,
         floor_finish="vinyl-sheet"),
    Room(uid="MS7CFQ391C", tag="RM-Gallery", seed=pt(ft(15), ft(10)), occupancy=Occupancy.HALLWAY,
         floor_finish="oak"),
    Room(uid="79X981APZ6", tag="RM-Flex", seed=pt(ft(5), ft(20)), occupancy=Occupancy.BEDROOM,
         floor_finish="oak"),
    Room(uid="8NXRWG0NWA", tag="RM-Hall", seed=pt(ft(13), ft(19)), occupancy=Occupancy.HALLWAY,
         floor_finish="oak"),
    Room(uid="3XKJT730YQ", tag="RM-Linen", seed=pt(ft(13), ft(23, 6)), occupancy=Occupancy.CLOSET,
         floor_finish="oak"),
    Room(uid="S7NHNTEXF9", tag="RM-Bath1", seed=pt(ft(17, 9), ft(21)), occupancy=Occupancy.BATHROOM,
         floor_finish="vinyl-sheet"),
    # Kitchen + dining, open, with the stair zone and landing (no wall can close a stair's
    # open foot).
    Room(uid="BX10471YDZ", tag="RM-Kitchen", seed=pt(ft(30), ft(6)), occupancy=Occupancy.KITCHEN,
         floor_finish="vinyl-sheet"),
]

FLOOR = [
    FloorSystem(uid="FSMNAAAAAA", tag="FS-MAIN",
                joists=JoistSpec(member="11.875 I-joist", spacing=inch(16), direction="y",
                                 bearing_refs=("W-B-S", "W-B-N", "BM-MAIN-W", "W-B-STR-S",
                                               "BM-MAIN-E"),
                                 sill_tie="A35Z", station_ties=5,
                                 # Bath 1's shower drain at x=224 3/4" would land on this line.
                                 line_overrides=((inch(224), inch(222)),)),
                subfloor=DeckLayer(material_ref="osb-subfloor", thickness=inch(0.75)),
                ceiling_below=(Layer(name="gwb-ceil", material_ref="gwb",
                                     thickness=inch(0.5), function=LayerFunction.FINISH),),
                openings=("FO-BSMT-STAIR", "FO-M-STUDY-RET", "FO-M-CHS-RET", "FO-M-CHS-SUP",
                          "FO-M-STUDY-SUP", "FO-M-CHN-RET", "FO-M-CHN-SUP", "FO-M-PRI-CHASE",
                          "FO-M-ERV-OA", "FO-M-ERV-CHS", "FO-M-ERV-STUDY", "FO-M-ERV-CHN",
                          "FO-M-BATH2-EXH", "FO-M-BATH3-EXH", "FO-M-RADON"),
                # Minn. R. 1309.0404 fn. f: blocking in the first three bays
                # along W-B-W / W-B-E, 72" o.c. max.
                reinforcements=(
                    JoistReinforcement(at=pt(inch(16), inch(36)), plies=1, blocking=True),
                    JoistReinforcement(at=pt(inch(16), inch(104)), plies=1, blocking=True),
                    JoistReinforcement(at=pt(inch(16), inch(172)), plies=1, blocking=True),
                    JoistReinforcement(at=pt(inch(16), inch(240)), plies=1, blocking=True),
                    JoistReinforcement(at=pt(inch(16), inch(264)), plies=1, blocking=True),
                    JoistReinforcement(at=pt(inch(48), inch(36)), plies=1, blocking=True),
                    JoistReinforcement(at=pt(inch(48), inch(104)), plies=1, blocking=True),
                    JoistReinforcement(at=pt(inch(48), inch(172)), plies=1, blocking=True),
                    JoistReinforcement(at=pt(inch(48), inch(240)), plies=1, blocking=True),
                    JoistReinforcement(at=pt(inch(48), inch(264)), plies=1, blocking=True),
                    JoistReinforcement(at=pt(inch(384), inch(36)), plies=1, blocking=True),
                    JoistReinforcement(at=pt(inch(384), inch(104)), plies=1, blocking=True),
                    JoistReinforcement(at=pt(inch(384), inch(172)), plies=1, blocking=True),
                    JoistReinforcement(at=pt(inch(384), inch(240)), plies=1, blocking=True),
                    JoistReinforcement(at=pt(inch(384), inch(264)), plies=1, blocking=True),
                    JoistReinforcement(at=pt(inch(416), inch(36)), plies=1, blocking=True),
                    JoistReinforcement(at=pt(inch(416), inch(104)), plies=1, blocking=True),
                    JoistReinforcement(at=pt(inch(416), inch(172)), plies=1, blocking=True),
                    JoistReinforcement(at=pt(inch(416), inch(240)), plies=1, blocking=True),
                    JoistReinforcement(at=pt(inch(416), inch(264)), plies=1, blocking=True),
                )),
]

FLOOR_OPENINGS = [
    # The basement stair's well, under the main stair: head at the passage, foot 8 3/8" short
    # of the main stair's first riser so that riser stands on deck.
    FloorOpening(uid="9EEH6YYWF9", tag="FO-BSMT-STAIR",
                 outline=(pt(inch(174.375), inch(159.375)), pt(inch(306), inch(159.375)),
                          pt(inch(306), inch(195.625)), pt(inch(174.375), inch(195.625))),
                 bearing_refs=("W-B-STR-N", "W-B-STR-S", "BM-MAIN-E"),
                 lining=(
                     Layer(name="gwb-well", material_ref="gwb", thickness=inch(0.625),
                           function=LayerFunction.FINISH),
                 )),
]

BEAMS = [
    # Flush either side of W-B-STR-S, which carries the joists between them
    # (notes/starter_basis.md section 5): FS-MAIN's joists hang on both faces.
    Beam(uid="XB3KE9N0AB", tag="BM-MAIN-W", start_node="N-BM-W", end_node="N-BM-WI", size="3-1.75x11.875 LVL",
         bearing_refs=("W-B-W", "W-B-STR-S"), top_elevation=inch(0),
         published_span=PublishedSpan(
             source="Weyerhaeuser TJ-9000 (July 2026), Beam, Header and Column Specifier's Guide, p.9, Floor Load Tables (100% load duration), 2.0E Microllam LVL",
             table="5-1/4\" (3-ply) x 11-7/8\", 12' span: Total Load 1,469 plf, Live Load L/360 1,137 plf, min. end bearing 2.3\"",
             member="3-1.75x11.875 LVL", span=ft(12), capacity_plf=1469.0, live_capacity_plf=1137.0,
             shear_lb=11850.0, min_bearing_in=2.3, deflection_limit="L/360",
             condition="span centre to centre of bearing, read at the next tabulated span; total load at L/240, net of the beam's weight; shear is p.4's 3,950 lb a ply; dry use; the top edge held by the subfloor; plies nailed 3 rows 10d (0.131 x 3) at 12 in o.c. from BOTH faces for side load (p.28: 420 plf either outside member); notes/starter_basis.md section 5",
             ply_fastening=PlyFastening(fastener="10d", rows=3, spacing=inch(12), part="10d 0.131x3", faces="both"))),
    Beam(uid="HFHGDVGAJR", tag="BM-MAIN-E", start_node="N-BM-EI", end_node="N-BM-E", size="2-1.75x11.875 LVL",
         bearing_refs=("W-B-STR-S", "W-B-E"), top_elevation=inch(0),
         published_span=PublishedSpan(
             source="Weyerhaeuser TJ-9000 (July 2026), Beam, Header and Column Specifier's Guide, p.8, Floor Load Tables (100% load duration), 2.0E Microllam LVL",
             table="3-1/2\" (2-ply) x 11-7/8\", 12' span: Total Load 979 plf, Live Load L/360 758 plf, min. end bearing 2.3\"",
             member="2-1.75x11.875 LVL", span=ft(12), capacity_plf=979.0, live_capacity_plf=758.0,
             shear_lb=7900.0, min_bearing_in=2.3, deflection_limit="L/360",
             condition="span centre to centre of bearing, read at the next tabulated span; total load at L/240, net of the beam's weight; shear is p.4's 3,950 lb a ply; dry use; the top edge held by the subfloor; plies nailed 2 rows 10d (0.131 x 3) at 12 in o.c. for side load (p.28: 370 plf either outside member); notes/starter_basis.md section 5",
             ply_fastening=PlyFastening(fastener="10d", rows=2, spacing=inch(12), part="10d 0.131x3"))),
]

# 15 risers of 7.36" main -> upper; 14 of 7.59" basement -> main (notes/starter_basis.md §1). Both climb west, the
# basement flight directly under the main one; both heads land at x=14'-6 3/8", 36" from
# the core's west partition (the R311.7.6 landing).
STAIRS = [
    Stair(uid="623E5Q707Z", tag="ST-MAIN", floor_opening="FO-UP-STAIR", from_storey="main", to_storey="upper",
          width=inch(36), run_direction="x", run_reversed=True,
          start=pt(inch(314.375), inch(159.5)), riser_thickness=inch(0.75),
          # Finished floor to finished floor: 3/4" subfloor + 0.12" vinyl sheet below,
          # 3/4" subfloor + 1/2" hall finish above (R311.7.5.1 measures the walking surfaces).
          base_elevation=inch(0.87), top_elevation=inch(111),
          head_nosing_material="oak",
          # Gypsum under the flight: ST-BSMT's headroom and R302.7 read it.
          underside_material="gwb",
          bearing_refs=("W-111", "W-112", "W-113", "W-140")),
]

ALARMS = [
    # R314.3 / R315.3: outside the flex bedroom, in the hall's NW corner: 3 ft clear of
    # Bath 1's door (R314.3 item 3), which the hall's seed is not.
    # Every smoke head is photoelectric (R314.3.3: 6 ft from the range, not 20): the ordinary
    # hardwired interconnected alarm, e.g. Kidde 20SA10 (smoke) or 30CUA10-V (smoke/CO).
    Alarm(uid="ALMNAAAAAA", tag="AL-Main", kind=AlarmKind.COMBO, smoke_sensor="photoelectric", room="RM-Hall",
          circuit="CKT-ALARMS", position=pt(inch(143), inch(245))),
    Alarm(uid="PWS6HNJJJX", tag="AL-Flex", kind=AlarmKind.SMOKE, smoke_sensor="photoelectric", room="RM-Flex", circuit="CKT-ALARMS"),
    # CO inside the garage door D-108 (R315.2.1, the attached garage); CO only, no smoke
    # head over the range.
    Alarm(uid="CP88ET0P2V", tag="AL-Kitchen-CO", kind=AlarmKind.CO, room="RM-Kitchen",
          circuit="CKT-ALARMS", position=pt(inch(400), inch(185))),
]

RAILINGS = [
    # R311.7.8: one wall rail, 1.55" clear of the north wall's finish face.
    Railing(uid="A2ARYSPB3Y", tag="RL-MAIN", path=(pt(inch(314.375), inch(193.125)), pt(inch(174.375), inch(193.125))),
            kind=RailingKind.METAL_SURFACE_MOUNT, height=inch(36), base_elevation=inch(0),
            post_spacing=inch(48), post_size="2x2", rail_count=1, mount="wall",
            role="handrail", serves_stair="ST-MAIN", top_height=inch(36),
            graspable_profile="1.9in round — Type I", type_ref="RAILING-WALL-HANDRAIL",
            start_termination="wall_return", end_termination="wall_return"),
]
