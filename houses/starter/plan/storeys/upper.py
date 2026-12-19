# haus: editable
# Upper storey (1 1/2-storey Cape): 18" knee walls on the long sides, gable walls at the
# ends, a flat ceiling at 8'-0". No roof yet: the knee walls and gables stop at their own
# heights until RF-MAIN (P3) takes them to the rafters.
#
#   BED 2 (west gable) | landing . hall . BATH 2 (dormer, over BATH 1) | BED 3 (east gable)
#
# The stair arrives at x=14'-6 3/8" heading west; the 36" landing runs to the x=11'-4"
# partition. FO-UP-STAIR holds the whole 11'-8" run, so its foot end passes the x=24'-8"
# partition by 1'-6 3/8": BED 3's wall jogs round it (W-215..W-217). Partitions at x=11'-4" and
# 24'-8" are where the ridge posts stand (P3).
from typehaus import (
    Alarm,
    AlarmKind,
    Beam,
    DeckLayer,
    Door,
    FloorOpening,
    FloorSystem,
    JoistSpec,
    Layer,
    LayerFunction,
    Node,
    Occupancy,
    Room,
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
    Node(uid="N201AAAAAA", tag="N-201", position=pt(ft(0), ft(0))),
    Node(uid="N202AAAAAA", tag="N-202", position=pt(ft(36), ft(0))),
    Node(uid="N203AAAAAA", tag="N-203", position=pt(ft(36), ft(26))),
    Node(uid="N204AAAAAA", tag="N-204", position=pt(ft(0), ft(26))),
    Node(uid="B11TG3E7DP", tag="N-2S1", position=pt(ft(11, 4), ft(0))),
    Node(uid="939R543591", tag="N-2S2", position=pt(ft(24, 8), ft(0))),
    Node(uid="7F1AH7M4Q6", tag="N-2N1", position=pt(ft(24, 8), ft(26))),
    Node(uid="S3AKQ8KHA8", tag="N-2N2", position=pt(ft(19, 8), ft(26))),
    Node(uid="WB0GK3HMYA", tag="N-2N3", position=pt(ft(11, 4), ft(26))),
    Node(uid="J474P4WR1Z", tag="N-2E1", position=pt(ft(24, 8), ft(4, 6.5))),
    Node(uid="ESSXM6Y4JM", tag="N-2E2", position=pt(ft(24, 8), ft(13))),
    Node(uid="SVVV1D4QXK", tag="N-2E3", position=pt(ft(24, 8), ft(16, 6))),
    Node(uid="62Q2SRVT31", tag="N-2E4", position=pt(ft(24, 8), ft(20, 6))),
    Node(uid="9F8AP4XZXM", tag="N-2K1", position=pt(ft(26, 4.875), ft(13))),
    Node(uid="5EK46B8FRZ", tag="N-2K2", position=pt(ft(26, 4.875), ft(16, 6))),
    Node(uid="EQA5PA470S", tag="N-2B1", position=pt(ft(19, 3.25), ft(4, 6.5))),
    Node(uid="KRBZ1WXBSM", tag="N-2B2", position=pt(ft(19, 3.25), ft(13))),
    Node(uid="3AWVQEFEYS", tag="N-2WL1", position=pt(inch(174.375), ft(13)), open_end=True),
    Node(uid="RF4VVMCTHK", tag="N-2WL2", position=pt(inch(174.375), ft(16, 6)), open_end=True),
    Node(uid="1J9QE7NAPW", tag="N-2L1", position=pt(ft(19, 8), ft(20, 6))),
    # BM-FLUSH: laps W-113 by 6 3/8" and lands on W-102's plate.
    Node(uid="Y3GQTKF7M1", tag="N-FB-W", position=pt(ft(25, 8), ft(13))),
    Node(uid="SC0WPC0GF2", tag="N-FB-E", position=pt(ft(35, 10), ft(13))),
]

WALLS = [
    # --- knee walls (18") on the eave sides ----------------------------------------------
    Wall(uid="7RNPWZPFTH", tag="W-201W", start_node="N-201", end_node="N-2S1", assembly="HOUSE_WALL_2X6_ZIP_VINYL",
         alignment=face("stud-ext"), top=inch(18), stacks_on="W-101W"),
    Wall(uid="W201AAAAAA", tag="W-201", start_node="N-2S1", end_node="N-2S2",
         assembly="HOUSE_WALL_2X6_ZIP_VINYL", alignment=face("stud-ext"), top=inch(18),
         stacks_on="W-101"),
    Wall(uid="ZC824E7W16", tag="W-201E", start_node="N-2S2", end_node="N-202", assembly="HOUSE_WALL_2X6_ZIP_VINYL",
         alignment=face("stud-ext"), top=inch(18), stacks_on="W-101E"),
    Wall(uid="7MMF490QFN", tag="W-203E", start_node="N-203", end_node="N-2N1", assembly="HOUSE_WALL_2X6_ZIP_VINYL",
         alignment=face("stud-ext"), top=inch(18), stacks_on="W-103E"),
    Wall(uid="EPN9MEZ7BN", tag="W-203M", start_node="N-2N1", end_node="N-2N2", assembly="HOUSE_WALL_2X6_ZIP_VINYL",
         alignment=face("stud-ext"), top=inch(18), stacks_on="W-103M"),
    Wall(uid="W203AAAAAA", tag="W-203", start_node="N-2N2", end_node="N-2N3",
         assembly="HOUSE_WALL_2X6_ZIP_VINYL", alignment=face("stud-ext"), top=inch(18),
         stacks_on="W-103"),
    Wall(uid="VWJ40VKWSV", tag="W-203W", start_node="N-2N3", end_node="N-204", assembly="HOUSE_WALL_2X6_ZIP_VINYL",
         alignment=face("stud-ext"), top=inch(18), stacks_on="W-103W"),
    # --- gables: to the 8' ceiling plane for now (ToRoof in P3) ----------------------------
    Wall(uid="W202AAAAAA", tag="W-202", start_node="N-202", end_node="N-203",
         assembly="HOUSE_WALL_2X6_ZIP_VINYL", alignment=face("stud-ext"), top=ft(8)),
    Wall(uid="W204AAAAAA", tag="W-204", start_node="N-204", end_node="N-201",
         assembly="HOUSE_WALL_2X6_ZIP_VINYL", alignment=face("stud-ext"), top=ft(8)),
    # --- bedroom | core partitions (ridge-post lines) --------------------------------------
    Wall(uid="RE2BQFB5WX", tag="W-210", start_node="N-2S1", end_node="N-2N3", assembly="INT_2X4_PARTITION",
         top=ft(8), structural_role=StructuralRole.NONBEARING),
    Wall(uid="1Z85ET0RBB", tag="W-211", start_node="N-2S2", end_node="N-2E1", assembly="INT_2X4_PARTITION",
         top=ft(8), structural_role=StructuralRole.NONBEARING),
    Wall(uid="51ZMCTAHDJ", tag="W-212", start_node="N-2E1", end_node="N-2E2", assembly="INT_2X4_PARTITION",
         top=ft(8), structural_role=StructuralRole.NONBEARING),
    Wall(uid="WV35C9HBJY", tag="W-213", start_node="N-2E3", end_node="N-2E4", assembly="INT_2X4_PARTITION",
         top=ft(8), structural_role=StructuralRole.NONBEARING),
    Wall(uid="4KH13VHFTY", tag="W-214", start_node="N-2E4", end_node="N-2N1", assembly="INT_2X4_PARTITION",
         top=ft(8), structural_role=StructuralRole.NONBEARING),
    # BED 3's jog round the stair well's foot end.
    Wall(uid="2BGBFFC17B", tag="W-215", start_node="N-2E2", end_node="N-2K1", assembly="INT_2X4_PARTITION",
         top=ft(8), structural_role=StructuralRole.NONBEARING),
    Wall(uid="XJ9QG3786W", tag="W-216", start_node="N-2K1", end_node="N-2K2", assembly="INT_2X4_PARTITION",
         top=ft(8), structural_role=StructuralRole.NONBEARING),
    Wall(uid="GK4Y5DZ9A5", tag="W-217", start_node="N-2K2", end_node="N-2E3", assembly="INT_2X4_PARTITION",
         top=ft(8), structural_role=StructuralRole.NONBEARING),
    # --- BATH 2, stacked on BATH 1; W-220 stacks on the W-131 wet wall ---------------------
    Wall(uid="GGYSTX29TB", tag="W-220", start_node="N-2B1", end_node="N-2E1", assembly="INT_2X6_PLUMBING",
         top=ft(8), structural_role=StructuralRole.NONBEARING, stacks_on="W-131"),
    Wall(uid="K4JHVFPW2P", tag="W-221", start_node="N-2B1", end_node="N-2B2", assembly="INT_2X4_PARTITION",
         top=ft(8), structural_role=StructuralRole.NONBEARING),
    Wall(uid="CFDTCJA9MM", tag="W-222", start_node="N-2B2", end_node="N-2E2", assembly="INT_2X4_PARTITION",
         top=ft(8), structural_role=StructuralRole.NONBEARING),
    # --- the stair well's guard walls ------------------------------------------------------
    Wall(uid="0DJGBZDABX", tag="W-223", start_node="N-2WL1", end_node="N-2B2", assembly="INT_2X4_PARTITION",
         top=ft(8), structural_role=StructuralRole.NONBEARING),
    Wall(uid="PQGMJPV0DK", tag="W-224", start_node="N-2WL2", end_node="N-2E3", assembly="INT_2X4_PARTITION",
         top=ft(8), structural_role=StructuralRole.NONBEARING),
    # --- linen closet off the north hall ---------------------------------------------------
    Wall(uid="6NR5HYNGFR", tag="W-225", start_node="N-2L1", end_node="N-2E4", assembly="INT_2X4_PARTITION",
         top=ft(8), structural_role=StructuralRole.NONBEARING),
    Wall(uid="KQ14BT9H82", tag="W-226", start_node="N-2L1", end_node="N-2N2", assembly="INT_2X4_PARTITION",
         top=ft(8), structural_role=StructuralRole.NONBEARING),
]

# Gable-end egress casements (R310); BATH 2's light comes with the dormer (P4).
OPENINGS = [
    Door(uid="D201AAAAAA", tag="D-201", host="W-210", type_ref="DT-INT-SWING32",
         position=from_node("N-2S1", inch(205))),
    Door(uid="D5T9W6G96X", tag="D-202", host="W-213", type_ref="DT-INT-SWING32",
         position=from_node("N-2E3", inch(8))),
    Door(uid="WSCS6F8HWY", tag="D-203", host="W-221", type_ref="DT-INT-SWING30",
         position=from_node("N-2B1", inch(55))),
    Door(uid="7RVGTN7YT5", tag="D-204", host="W-225", type_ref="DT-INT-SWING30",
         position=from_node("N-2L1", inch(15))),
    Window(uid="WN20AAAAAA", tag="WIN-201", host="W-204", type_ref="WT-3048",
           position=from_node("N-204", inch(145)), sill_height=ft(2)),
    Window(uid="WN21AAAAAA", tag="WIN-202", host="W-204", type_ref="WT-2748",
           position=from_node("N-204", inch(66.5)), sill_height=ft(2)),
    Window(uid="WN22AAAAAA", tag="WIN-203", host="W-204", type_ref="WT-2748",
           position=from_node("N-201", inch(74.5)), sill_height=ft(2)),
    Window(uid="WN23AAAAAA", tag="WIN-204", host="W-202", type_ref="WT-3048",
           position=from_node("N-202", inch(145)), sill_height=ft(2)),
    Window(uid="26PGEG7QK2", tag="WIN-205", host="W-202", type_ref="WT-2748",
           position=from_node("N-202", inch(66.5)), sill_height=ft(2)),
    Window(uid="BE6RM26BPH", tag="WIN-206", host="W-202", type_ref="WT-2748",
           position=from_node("N-203", inch(74.5)), sill_height=ft(2)),
]

ROOMS = [
    Room(uid="1FA2DVNPB5", tag="RM-Bed2", seed=pt(ft(5), ft(13)), occupancy=Occupancy.BEDROOM,
         floor_finish="carpet"),
    Room(uid="8DF9A1A8B3", tag="RM-Bed3", seed=pt(ft(31), ft(6)), occupancy=Occupancy.BEDROOM,
         floor_finish="carpet"),
    Room(uid="85NHMR51YW", tag="RM-Bath2", seed=pt(ft(22), ft(9)), occupancy=Occupancy.BATHROOM,
         floor_finish="vinyl"),
    Room(uid="RMUHAAAAAA", tag="RM-Upper-Hall", seed=pt(ft(12, 6), ft(14, 6)),
         occupancy=Occupancy.HALLWAY, floor_finish="oak"),
    Room(uid="73NB6VRQBN", tag="RM-Linen2", seed=pt(ft(22), ft(23, 6)), occupancy=Occupancy.CLOSET,
         floor_finish="oak"),
]

FLOOR = [
    FloorSystem(uid="P8C4X1NX2V", tag="FS-UPPER",
                joists=JoistSpec(member="11.875 I-joist", spacing=inch(16), direction="y",
                                 bearing_refs=("W-101W", "W-101", "W-101E", "W-103E",
                                               "W-103M", "W-103", "W-103W", "W-110",
                                               "W-111", "W-112", "W-113", "BM-FLUSH")),
                subfloor=DeckLayer(material_ref="plywood-subfloor", thickness=inch(0.75)),
                ceiling_below=(Layer(name="gwb-ceil", material_ref="gwb",
                                     thickness=inch(0.5), function=LayerFunction.FINISH),),
                openings=("FO-UP-STAIR",)),
]

FLOOR_OPENINGS = [
    # The main stair's well: its whole 11'-8" run; the north header sits on W-140 below.
    FloorOpening(uid="2WV90TBYVQ", tag="FO-UP-STAIR",
                 outline=(pt(inch(174.375), inch(159.375)), pt(inch(314.375), inch(159.375)),
                          pt(inch(314.375), inch(195.625)), pt(inch(174.375), inch(195.625))),
                 bearing_refs=("W-140", "W-111", "W-112", "W-113")),
]

BEAMS = [
    # Flush over the open kitchen/eating: the upper joists hang on it.
    Beam(uid="V0WZK99MFX", tag="BM-FLUSH", start_node="N-FB-W", end_node="N-FB-E", size="2-1.75x11.875 LVL",
         bearing_refs=("W-113", "W-102"), top_elevation=inch(109.75)),
]

ALARMS = [
    Alarm(uid="ALUPAAAAAA", tag="AL-Upper-Bed", kind=AlarmKind.SMOKE, room="RM-Bed2",
          circuit="CKT-ALARMS"),
    Alarm(uid="CSJ1YHT5KJ", tag="AL-Bed3", kind=AlarmKind.SMOKE, room="RM-Bed3", circuit="CKT-ALARMS"),
    # R314.3 / R315.3: outside the sleeping rooms.
    Alarm(uid="ALUHAAAAAA", tag="AL-Upper-Hall", kind=AlarmKind.COMBO,
          room="RM-Upper-Hall", circuit="CKT-ALARMS"),
]
