# haus: editable
# Main storey: 26' x 36' outside of framing, three ~12' bays along the E-W ridge.
#
#   x=0      11'-4"             24'-8"      36'
#   y=26 +--------+-----+------+-----------+  north
#        | BED 1  | CL  |LINEN |  EATING   |
#        |        +-back hall--+           |
#        |        |==STAIR (up W)====|     |  basement stair under, same direction
#   y=13 +--brg---+--brg-------+---+ flush LVL (upper deck)
#        | LIVING | MUD |  BATH  | KITCHEN |
#        |        | +CL +--------+         |
#        |        |   W/D alcove |         |
#   y=0  +--------+--D-101-------+---------+  south (street)
#
# The core is 13'-4", not 12': the main stair's well (FO-UP-STAIR) must hold its whole
# 11'-8" run AND leave a 36" landing at its head inside the core upstairs. Its foot still
# spills 1'-6" into the eating bay, so the stair zone, passage and back hall read as one
# room with the kitchen (no wall can close a stair's open foot).
# Node lines are the studs' outside face (26' x 36' outside of framing).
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
    Node(uid="54ZJCAYQEP", tag="N-S2", position=pt(ft(24, 8), ft(0))),
    Node(uid="5CFSPYT2Z8", tag="N-W1", position=pt(ft(0), ft(13))),
    Node(uid="G1MKVK3056", tag="N-N1", position=pt(ft(24, 8), ft(26))),
    Node(uid="032MFWXCWF", tag="N-N2", position=pt(ft(18), ft(26))),
    Node(uid="Q4KJ0WE95B", tag="N-N3", position=pt(ft(11, 4), ft(26))),
    # The bearing line.
    Node(uid="SJJ9HDSM9R", tag="N-C1", position=pt(ft(11, 4), ft(13))),
    Node(uid="9AZEDWB5Y9", tag="N-C2", position=pt(ft(19, 3.25), ft(13))),
    Node(uid="0QKPTFGTG7", tag="N-C3", position=pt(ft(24, 8), ft(13))),
    Node(uid="Y0B4PA9E42", tag="N-C4", position=pt(ft(26, 2.375), ft(13)), open_end=True),
    # The stair's north wall.
    Node(uid="KEH37HRGY0", tag="N-ST1", position=pt(ft(11, 4), ft(16, 6))),
    Node(uid="K8BAWR11ED", tag="N-ST2", position=pt(ft(26, 2.375), ft(16, 6)), open_end=True),
    # Closets behind the back hall.
    Node(uid="X70EHG8AP2", tag="N-CL1", position=pt(ft(11, 4), ft(21))),
    Node(uid="DFX08BHFAM", tag="N-CL2", position=pt(ft(18), ft(21))),
    Node(uid="MXJQQZK5GX", tag="N-CL3", position=pt(ft(24, 8), ft(21))),
    # Wet wall (laundry | bath) and the mud closet.
    Node(uid="PB8NQ0XQG0", tag="N-WW1", position=pt(ft(16, 9.5), ft(4, 6.5))),
    Node(uid="QCZ2YT4TKT", tag="N-WW2", position=pt(ft(19, 3.25), ft(4, 6.5))),
    Node(uid="7QXC5DKDZY", tag="N-WW3", position=pt(ft(24, 8), ft(4, 6.5))),
    Node(uid="082N8XP6GK", tag="N-MC1", position=pt(ft(16, 9.5), ft(8, 4))),
    Node(uid="J8CP7E5ABF", tag="N-MC2", position=pt(ft(19, 3.25), ft(8, 4))),
    # BM-MAIN's ends, pocketed 3" into the end pours.
    Node(uid="0JR2VM3H3Q", tag="N-BM-W", position=pt(inch(3), ft(13))),
    Node(uid="E0HX6CNV4S", tag="N-BM-E", position=pt(inch(429), ft(13))),
]

# `top` unset: every main wall stops under FS-UPPER (plate top 8'-1 7/8" off the datum).
WALLS = [
    # --- exterior, split at each partition tee ----------------------------------------
    Wall(uid="JJDNAQJHB7", tag="W-101W", start_node="N-1", end_node="N-S1", assembly="HOUSE_WALL_2X6_ZIP_VINYL",
         alignment=face("stud-ext"), structural_role=StructuralRole.BEARING),
    Wall(uid="W101AAAAAA", tag="W-101", start_node="N-S1", end_node="N-S2",
         assembly="HOUSE_WALL_2X6_ZIP_VINYL", alignment=face("stud-ext"),
         structural_role=StructuralRole.BEARING, stacks_on="W-B-S"),
    Wall(uid="Y4YXGX2WDZ", tag="W-101E", start_node="N-S2", end_node="N-2", assembly="HOUSE_WALL_2X6_ZIP_VINYL",
         alignment=face("stud-ext"), structural_role=StructuralRole.BEARING),
    Wall(uid="W102AAAAAA", tag="W-102", start_node="N-2", end_node="N-3",
         assembly="HOUSE_WALL_2X6_ZIP_VINYL", alignment=face("stud-ext"),
         structural_role=StructuralRole.BEARING),
    Wall(uid="CA3Z12CH34", tag="W-103E", start_node="N-3", end_node="N-N1", assembly="HOUSE_WALL_2X6_ZIP_VINYL",
         alignment=face("stud-ext"), structural_role=StructuralRole.BEARING, stacks_on="W-B-N"),
    Wall(uid="VAMAXG84VD", tag="W-103M", start_node="N-N1", end_node="N-N2", assembly="HOUSE_WALL_2X6_ZIP_VINYL",
         alignment=face("stud-ext"), structural_role=StructuralRole.BEARING),
    Wall(uid="W103AAAAAA", tag="W-103", start_node="N-N2", end_node="N-N3",
         assembly="HOUSE_WALL_2X6_ZIP_VINYL", alignment=face("stud-ext"),
         structural_role=StructuralRole.BEARING),
    Wall(uid="5A5S43Z0SB", tag="W-103W", start_node="N-N3", end_node="N-4", assembly="HOUSE_WALL_2X6_ZIP_VINYL",
         alignment=face("stud-ext"), structural_role=StructuralRole.BEARING),
    Wall(uid="W104AAAAAA", tag="W-104", start_node="N-4", end_node="N-W1",
         assembly="HOUSE_WALL_2X6_ZIP_VINYL", alignment=face("stud-ext"),
         structural_role=StructuralRole.BEARING, stacks_on="W-B-W"),
    Wall(uid="JPQ010GK4H", tag="W-104S", start_node="N-W1", end_node="N-1", assembly="HOUSE_WALL_2X6_ZIP_VINYL",
         alignment=face("stud-ext"), structural_role=StructuralRole.BEARING),
    # --- the bearing line (y=13'), over BM-MAIN --------------------------------------
    Wall(uid="EXV7M2MYMP", tag="W-110", start_node="N-W1", end_node="N-C1", assembly="INT_2X6_BRG",
         structural_role=StructuralRole.BEARING),
    Wall(uid="7NEXB3MR9H", tag="W-111", start_node="N-C1", end_node="N-C2", assembly="INT_2X6_BRG",
         structural_role=StructuralRole.BEARING, stacks_on="W-B-STR-S"),
    Wall(uid="YACCRHHS5T", tag="W-112", start_node="N-C2", end_node="N-C3", assembly="INT_2X6_BRG",
         structural_role=StructuralRole.BEARING),
    # Runs on past the core to the stair foot so the south stringer is carried full length;
    # BM-FLUSH takes the line on from its end.
    Wall(uid="7HKC5G3EQH", tag="W-113", start_node="N-C3", end_node="N-C4", assembly="INT_2X6_BRG",
         structural_role=StructuralRole.BEARING),
    # --- x=11'-4" (west bay | core) ---------------------------------------------------
    # 2x6: VR-RADON (3") rises in this wall to the attic (plan/mep.py).
    Wall(uid="48YHPKSGGF", tag="W-120", start_node="N-S1", end_node="N-C1", assembly="INT_2X6_PLUMBING",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="BBQ8A7ZDJ5", tag="W-121", start_node="N-C1", end_node="N-ST1", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="P3VS5P7MQX", tag="W-122", start_node="N-ST1", end_node="N-CL1", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="S4202T8PT0", tag="W-123", start_node="N-CL1", end_node="N-N3", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    # --- x=24'-8" (core | kitchen bay); W-125/W-126 carry the dormer's east cheek -----
    Wall(uid="ED1W6K9A14", tag="W-125", start_node="N-S2", end_node="N-WW3", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.BEARING),
    Wall(uid="9KQ4Q731B7", tag="W-126", start_node="N-WW3", end_node="N-C3", assembly="INT_2X6_PLUMBING",
         alignment=face("center", inch(-1.125)), structural_role=StructuralRole.BEARING),
    Wall(uid="HBK5R8DDW0", tag="W-127", start_node="N-CL3", end_node="N-N1", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    # --- mudroom closet, and the wet wall: washer box south, tub north, bath above ------
    Wall(uid="KK7FFFEFQF", tag="W-130", start_node="N-WW1", end_node="N-WW2", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="PP2S7CCNKB", tag="W-131", start_node="N-WW2", end_node="N-WW3", assembly="INT_2X6_PLUMBING",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="H988J268SH", tag="W-132", start_node="N-WW2", end_node="N-MC2", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.BEARING),
    Wall(uid="T81KN9X2HY", tag="W-133", start_node="N-MC2", end_node="N-C2", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="GRQF12GPP8", tag="W-134", start_node="N-WW1", end_node="N-MC1", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="PJEJSCP2S1", tag="W-135", start_node="N-MC1", end_node="N-MC2", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    # --- the stair's north wall: carries the north stringer and FO-UP-STAIR's header ---
    Wall(uid="2B0A99HR0X", tag="W-140", start_node="N-ST1", end_node="N-ST2", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.BEARING),
    # --- closets behind the back hall -------------------------------------------------
    Wall(uid="373CZ7D2DA", tag="W-141", start_node="N-CL1", end_node="N-CL2", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="W55MC1C1HC", tag="W-142", start_node="N-CL2", end_node="N-CL3", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="CCYYPWZMR7", tag="W-143", start_node="N-CL2", end_node="N-N2", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
]

# R303.1: 8% glazing / 4% openable per habitable room. Casements from the library's
# 16" module presets (RO <= 30" breaks one stud). WT-3048 is the R310 egress unit.
OPENINGS = [
    Door(uid="D101AAAAAA", tag="D-101", host="W-101", type_ref="DT-EXT-SWING36", egress=True,
         position=from_node("N-S1", inch(20.9))),
    Door(uid="ZFPZ2XKJ6Q", tag="D-102", host="W-103E", type_ref="DT-EXT-SWING36",
         position=from_node("N-N1", inch(25.4))),
    Door(uid="9JYJWKDKQK", tag="D-103", host="W-133", type_ref="DT-INT-SWING30",
         position=from_node("N-MC2", inch(14))),
    Door(uid="BC4KNB47WV", tag="D-104", host="W-122", type_ref="DT-INT-SWING32",
         position=from_node("N-ST1", inch(11))),
    Door(uid="73YQYJP3SX", tag="D-105", host="W-123", type_ref="DT-INT-SWING30",
         position=from_node("N-CL1", inch(14))),
    Door(uid="A55TTXJ4A4", tag="D-106", host="W-142", type_ref="DT-INT-SWING30",
         position=from_node("N-CL2", inch(25))),
    Door(uid="SS3ECV6JKW", tag="D-107", host="W-134", type_ref="DT-INT-SWING30",
         position=from_node("N-WW1", inch(8))),
    # Cased openings: mudroom -> stair passage -> back hall, and living -> mudroom.
    RoughOpening(uid="FEJPMWWV7S", tag="O-101", host="W-111", position=from_node("N-C1", inch(5)),
                 width=inch(32), height=ft(6, 8), sill_height=inch(0)),
    RoughOpening(uid="65YSDDSJ74", tag="O-102", host="W-140", position=from_node("N-ST1", inch(5)),
                 width=inch(31), height=ft(6, 8), sill_height=inch(0)),
    RoughOpening(uid="3Q58VTBHM2", tag="O-103", host="W-120", position=from_node("N-S1", inch(98)),
                 width=inch(36), height=ft(6, 8), sill_height=inch(0)),
    Window(uid="WN10AAAAAA", tag="WIN-101", host="W-101W", type_ref="WT-2748",
           position=from_node("N-1", inch(50.5)), sill_height=ft(2, 8)),
    Window(uid="WN11AAAAAA", tag="WIN-102", host="W-104S", type_ref="WT-2748",
           position=from_node("N-W1", inch(66.5)), sill_height=ft(2, 8)),
    Window(uid="WN12AAAAAA", tag="WIN-103", host="W-104", type_ref="WT-2748",
           position=from_node("N-4", inch(66.5)), sill_height=ft(2, 8)),
    Window(uid="WN13AAAAAA", tag="WIN-104", host="W-103W", type_ref="WT-2748",
           position=from_node("N-N3", inch(50.5)), sill_height=ft(2, 8)),
    Window(uid="NFETQYN8R1", tag="WIN-105", host="W-101E", type_ref="WT-2748",
           position=from_node("N-S2", inch(50.5)), sill_height=ft(3, 4)),
    Window(uid="2GM3FGXJMJ", tag="WIN-106", host="W-102", type_ref="WT-2748",
           position=from_node("N-2", inch(66.5)), sill_height=ft(2, 8)),
    Window(uid="0F4DTT1QRJ", tag="WIN-107", host="W-102", type_ref="WT-2748",
           position=from_node("N-2", inch(226.5)), sill_height=ft(2, 8)),
    Window(uid="KBVSKRXVFE", tag="WIN-108", host="W-103E", type_ref="WT-2748",
           position=from_node("N-3", inch(18.5)), sill_height=ft(2, 8)),
]

ROOMS = [
    Room(uid="RMMNAAAAAA", tag="RM-Main", seed=pt(ft(5), ft(6)),
         occupancy=Occupancy.LIVING, floor_finish="oak"),
    Room(uid="79X981APZ6", tag="RM-Bed1", seed=pt(ft(5), ft(20)), occupancy=Occupancy.BEDROOM,
         floor_finish="carpet"),
    Room(uid="8NXRWG0NWA", tag="RM-Bed1-CL", seed=pt(ft(14), ft(23, 6)), occupancy=Occupancy.CLOSET,
         floor_finish="carpet"),
    Room(uid="3XKJT730YQ", tag="RM-Linen", seed=pt(ft(21), ft(23, 6)), occupancy=Occupancy.CLOSET,
         floor_finish="oak"),
    Room(uid="3YBACT29X3", tag="RM-Mud", seed=pt(ft(13), ft(4)), occupancy=Occupancy.LAUNDRY,
         floor_finish="vinyl-sheet"),
    Room(uid="N2ZPRD8QCH", tag="RM-Mud-CL", seed=pt(ft(18), ft(6, 3)), occupancy=Occupancy.CLOSET,
         floor_finish="vinyl-sheet"),
    Room(uid="S7NHNTEXF9", tag="RM-Bath1", seed=pt(ft(22), ft(9)), occupancy=Occupancy.BATHROOM,
         floor_finish="vinyl-sheet"),
    # Kitchen + eating, open, with the stair zone, passage and back hall (see the header).
    Room(uid="BX10471YDZ", tag="RM-Kitchen", seed=pt(ft(30), ft(6)), occupancy=Occupancy.KITCHEN,
         floor_finish="vinyl-sheet"),
]

FLOOR = [
    FloorSystem(uid="FSMNAAAAAA", tag="FS-MAIN",
                joists=JoistSpec(member="11.875 I-joist", spacing=inch(16), direction="y",
                                 bearing_refs=("W-B-S", "W-B-N", "BM-MAIN"),
                                 sill_tie="A35Z", station_ties=5,
                                 extra_lines=(inch(230), inch(294.75))),
                subfloor=DeckLayer(material_ref="plywood-subfloor", thickness=inch(0.75)),
                ceiling_below=(Layer(name="gwb-ceil", material_ref="gwb",
                                     thickness=inch(0.5), function=LayerFunction.FINISH),),
                openings=("FO-BSMT-STAIR", "FO-M-RADON", "FO-M-SOIL-STACK",
                          "FO-M-BED2-STACK", "FO-M-BED3-STACK", "FO-M-ERV-OA"),
                # Minn. R. 1309.0404 fn. f: blocking in the first three bays
                # along W-B-W / W-B-E, 72" o.c. max.
                reinforcements=(
                    # R502.4: the dormer's cheeks bear on W-125/W-126 and W-132, along the
                    # joists: a doubled joist centred under each. The east one runs only
                    # under the cheek (y 0..78), so Bath 1's drains and vents pass W-126's
                    # plate beside the single line north of it.
                    JoistReinforcement(at=pt(inch(231.25), inch(80)), plies=2),
                    JoistReinforcement(at=pt(inch(296), inch(38)), plies=2,
                                       extent=(inch(0), inch(78))),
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
                 outline=(pt(inch(174.375), inch(158.5)), pt(inch(306), inch(158.5)),
                          pt(inch(306), inch(195.625)), pt(inch(174.375), inch(195.625))),
                 bearing_refs=("W-B-STR-N", "BM-MAIN")),
]

BEAMS = [
    # The basement centre beam; FS-MAIN's joists bear on it from both sides.
    Beam(uid="XB3KE9N0AB", tag="BM-MAIN", start_node="N-BM-W", end_node="N-BM-E", size="3-1.75x11.875 LVL",
         bearing_refs=("W-B-W", "W-B-E", "W-B-STR-S")),
]

# 15 risers of 7.36" main -> upper; 14 of 7.59" basement -> main (notes/cape_basis.md §1). Both climb west, the
# basement flight directly under the main one; both heads land at x=14'-6 3/8", 36" from
# the core's west partition (the R311.7.6 landing).
STAIRS = [
    Stair(uid="623E5Q707Z", tag="ST-MAIN", floor_opening="FO-UP-STAIR", from_storey="main", to_storey="upper",
          width=inch(36), run_direction="x", run_reversed=True,
          start=pt(inch(314.375), inch(159.5)), riser_thickness=inch(0.75),
          # Finished floor to finished floor: 3/4" subfloor + 0.12" vinyl sheet below,
          # 3/4" subfloor + 3/4" oak above (R311.7.5.1 measures the walking surfaces).
          base_elevation=inch(0.87), top_elevation=inch(111.25),
          head_nosing_material="oak",
          # Gypsum under the flight: ST-BSMT's headroom and R302.7 read it.
          underside_material="gwb",
          bearing_refs=("W-111", "W-112", "W-113", "W-140")),
]

ALARMS = [
    # R314.3: outside the main-floor bedroom, in the back hall/kitchen region it opens onto.
    Alarm(uid="ALMNAAAAAA", tag="AL-Main", kind=AlarmKind.COMBO, room="RM-Main",
          circuit="CKT-ALARMS"),
    Alarm(uid="PWS6HNJJJX", tag="AL-Bed1", kind=AlarmKind.SMOKE, room="RM-Bed1", circuit="CKT-ALARMS"),
]

RAILINGS = [
    # R311.7.8: one wall rail, 1 1/2" clear of the north wall's finish face.
    Railing(uid="A2ARYSPB3Y", tag="RL-MAIN", path=(pt(inch(314.375), inch(193.375)), pt(inch(174.375), inch(193.375))),
            kind=RailingKind.METAL_SURFACE_MOUNT, height=inch(36), base_elevation=inch(0),
            post_spacing=inch(48), post_size="2x2", rail_count=1, mount="wall",
            role="handrail", serves_stair="ST-MAIN", top_height=inch(36),
            graspable_profile="1.5in round — Type I",
            start_termination="wall_return", end_termination="wall_return"),
]
