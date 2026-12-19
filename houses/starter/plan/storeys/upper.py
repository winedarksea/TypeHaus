# haus: editable
# Upper storey (1 1/2-storey Cape): 18" knee walls on the long sides, gable walls split at
# the ridge and raked to RF-MAIN, ceilings that follow the roof up to a flat 8'-0".
#
#   BED 2 (west gable) | landing . hall . BATH 2 (dormer, over BATH 1) | BED 3 (east gable)
#
# The stair arrives at x=14'-6 3/8" heading west; the 36" landing runs to the x=11'-4"
# partition. FO-UP-STAIR holds the whole 11'-8" run, so its foot end passes the x=24'-8"
# partition by 1'-6 3/8": BED 3's wall jogs round it (W-215..W-217). Partitions at x=11'-4" and
# 24'-8" are where the ridge posts stand.
from typehaus import (
    Alarm,
    AlarmKind,
    Beam,
    DeckLayer,
    Door,
    FloorOpening,
    FloorSystem,
    FollowRoof,
    JoistReinforcement,
    JoistSpec,
    Layer,
    LayerFunction,
    Node,
    Occupancy,
    Room,
    RoughOpening,
    StructuralRole,
    ToRoof,
    Wall,
    Window,
    centered,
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
    Node(uid="ESSXM6Y4JM", tag="N-2E2", position=pt(ft(24, 8), ft(13))),
    Node(uid="SVVV1D4QXK", tag="N-2E3", position=pt(ft(24, 8), ft(16, 6))),
    Node(uid="62Q2SRVT31", tag="N-2E4", position=pt(ft(24, 8), ft(20, 6))),
    Node(uid="9F8AP4XZXM", tag="N-2K1", position=pt(ft(26, 4.875), ft(13))),
    Node(uid="5EK46B8FRZ", tag="N-2K2", position=pt(ft(26, 4.875), ft(16, 6))),
    # DM-S: the dormer's west corner on the knee wall, the cheek walls' back ends, and the
    # front wall's own ends (it stands on the knee wall's plate, a run of its own).
    Node(uid="D09RFRWJXX", tag="N-DM-W", position=pt(ft(19, 3.25), ft(0))),
    Node(uid="YYPJYEK86R", tag="N-DM-RW", position=pt(ft(19, 3.25), ft(6, 4))),
    Node(uid="ESXFYJQ85P", tag="N-DM-RE", position=pt(ft(24, 8), ft(6, 4))),
    Node(uid="VZP4QE5XN1", tag="N-DM-F1", position=pt(ft(19, 3.25), ft(0)), open_end=True),
    Node(uid="KSF9V5FG5J", tag="N-DM-F2", position=pt(ft(24, 8), ft(0)), open_end=True),
    Node(uid="G9B2X4TN0F", tag="N-DM-FC", position=pt(inch(263.625), ft(0))),
    Node(uid="KRBZ1WXBSM", tag="N-2B2", position=pt(ft(19, 3.25), ft(13))),
    Node(uid="3AWVQEFEYS", tag="N-2WL1", position=pt(inch(174.375), ft(13)), open_end=True),
    Node(uid="RF4VVMCTHK", tag="N-2WL2", position=pt(inch(174.375), ft(16, 6)), open_end=True),
    Node(uid="1J9QE7NAPW", tag="N-2L1", position=pt(ft(19, 8), ft(20, 6))),
    # The ridge line: gables split here; the ridge beam's segments end here.
    Node(uid="Z3B7006EYP", tag="N-2WR", position=pt(ft(0), ft(13))),
    Node(uid="SDVG37Z021", tag="N-2ER", position=pt(ft(36), ft(13))),
    Node(uid="CXJNV65XH8", tag="N-2RC", position=pt(ft(11, 4), ft(13))),
    # BM-FLUSH: laps W-113 by 6 3/8" and lands on W-102's plate.
    Node(uid="Y3GQTKF7M1", tag="N-FB-W", position=pt(ft(25, 8), ft(13))),
    Node(uid="SC0WPC0GF2", tag="N-FB-E", position=pt(ft(35, 10), ft(13))),
]

WALLS = [
    # --- knee walls (18") on the eave sides ----------------------------------------------
    Wall(uid="7RNPWZPFTH", tag="W-201W", start_node="N-201", end_node="N-2S1", assembly="HOUSE_WALL_2X6_ZIP_VINYL",
         alignment=face("stud-ext"), top=inch(18), structural_role=StructuralRole.BEARING, stacks_on="W-101W"),
    Wall(uid="W201AAAAAA", tag="W-201", start_node="N-2S1", end_node="N-DM-W",
         assembly="HOUSE_WALL_2X6_ZIP_VINYL", alignment=face("stud-ext"), top=inch(18), structural_role=StructuralRole.BEARING,
         stacks_on="W-101"),
    Wall(uid="7YVD5DXQR0", tag="W-201D", start_node="N-DM-W", end_node="N-2S2",
         assembly="HOUSE_WALL_2X6_ZIP_VINYL", alignment=face("stud-ext"), top=inch(18), structural_role=StructuralRole.BEARING,
         stacks_on="W-101"),
    Wall(uid="ZC824E7W16", tag="W-201E", start_node="N-2S2", end_node="N-202", assembly="HOUSE_WALL_2X6_ZIP_VINYL",
         alignment=face("stud-ext"), top=inch(18), structural_role=StructuralRole.BEARING, stacks_on="W-101E"),
    Wall(uid="7MMF490QFN", tag="W-203E", start_node="N-203", end_node="N-2N1", assembly="HOUSE_WALL_2X6_ZIP_VINYL",
         alignment=face("stud-ext"), top=inch(18), structural_role=StructuralRole.BEARING, stacks_on="W-103E"),
    Wall(uid="EPN9MEZ7BN", tag="W-203M", start_node="N-2N1", end_node="N-2N2", assembly="HOUSE_WALL_2X6_ZIP_VINYL",
         alignment=face("stud-ext"), top=inch(18), structural_role=StructuralRole.BEARING, stacks_on="W-103M"),
    Wall(uid="W203AAAAAA", tag="W-203", start_node="N-2N2", end_node="N-2N3",
         assembly="HOUSE_WALL_2X6_ZIP_VINYL", alignment=face("stud-ext"), top=inch(18), structural_role=StructuralRole.BEARING,
         stacks_on="W-103"),
    Wall(uid="VWJ40VKWSV", tag="W-203W", start_node="N-2N3", end_node="N-204", assembly="HOUSE_WALL_2X6_ZIP_VINYL",
         alignment=face("stud-ext"), top=inch(18), structural_role=StructuralRole.BEARING, stacks_on="W-103W"),
    # --- gables, split at the ridge: each half rakes linearly to RF-MAIN -----------------
    Wall(uid="W202AAAAAA", tag="W-202", start_node="N-202", end_node="N-2ER",
         assembly="HOUSE_WALL_2X6_ZIP_VINYL", alignment=face("stud-ext"),
         top=ToRoof(roof_ref="RF-MAIN"), stacks_on="W-102"),
    Wall(uid="MMFYD41ZCC", tag="W-202N", start_node="N-2ER", end_node="N-203",
         assembly="HOUSE_WALL_2X6_ZIP_VINYL", alignment=face("stud-ext"),
         top=ToRoof(roof_ref="RF-MAIN"), stacks_on="W-102"),
    Wall(uid="W204AAAAAA", tag="W-204", start_node="N-204", end_node="N-2WR",
         assembly="HOUSE_WALL_2X6_ZIP_VINYL", alignment=face("stud-ext"),
         top=ToRoof(roof_ref="RF-MAIN"), stacks_on="W-104"),
    Wall(uid="3668DARRTJ", tag="W-204S", start_node="N-2WR", end_node="N-201",
         assembly="HOUSE_WALL_2X6_ZIP_VINYL", alignment=face("stud-ext"),
         top=ToRoof(roof_ref="RF-MAIN"), stacks_on="W-104S"),
    # --- bedroom | core partitions (ridge-post lines) --------------------------------------
    # 2x6: VR-RADON (3") rises in this wall to the attic (plan/mep.py).
    Wall(uid="RE2BQFB5WX", tag="W-210", start_node="N-2S1", end_node="N-2N3", assembly="INT_2X6_PLUMBING",
         top=ft(8), structural_role=StructuralRole.NONBEARING),
    Wall(uid="51ZMCTAHDJ", tag="W-212", start_node="N-DM-RE", end_node="N-2E2", assembly="INT_2X6_PLUMBING",
         alignment=face("center", inch(-1.125)), top=ft(8), structural_role=StructuralRole.NONBEARING,
         stacks_on="W-126"),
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
    # --- BATH 2 in the dormer DM-S, over BATH 1 ------------------------------------------
    # The cheek walls stand on the deck over a doubled joist each, up to the 8' ceiling
    # (decisions 10, 11); the front wall stands on the knee wall's plate.
    Wall(uid="0HYRWVNNRN", tag="W-DM-W", start_node="N-DM-W", end_node="N-DM-RW", assembly="HOUSE_WALL_2X6_ZIP_VINYL",
         top=inch(97.25), interior_room="RM-Bath2", structural_role=StructuralRole.BEARING),
    Wall(uid="5Y6CA2NGEF", tag="W-DM-E", start_node="N-2S2", end_node="N-DM-RE", assembly="HOUSE_WALL_2X6_ZIP_VINYL",
         top=inch(97.25), interior_room="RM-Bath2", structural_role=StructuralRole.BEARING,
         stacks_on="W-125"),
    Wall(uid="XT58M0P5KJ", tag="W-DM-F", start_node="N-DM-F1", end_node="N-DM-FC", assembly="HOUSE_WALL_2X6_ZIP_VINYL",
         alignment=face("stud-ext"), base_elevation=inch(127.75), top=ToRoof(roof_ref="RF-DM-S"),
         interior_room="RM-Bath2", stacks_on="W-201D"),
    Wall(uid="CF2E8T8R1X", tag="W-DM-FE", start_node="N-DM-FC", end_node="N-DM-F2", assembly="HOUSE_WALL_2X6_ZIP_VINYL",
         alignment=face("stud-ext"), base_elevation=inch(127.75), top=ToRoof(roof_ref="RF-DM-S"),
         interior_room="RM-Bath2", stacks_on="W-201D"),
    Wall(uid="K4JHVFPW2P", tag="W-221", start_node="N-DM-RW", end_node="N-2B2", assembly="INT_2X4_PARTITION",
         top=ft(8), structural_role=StructuralRole.NONBEARING),
    Wall(uid="CFDTCJA9MM", tag="W-222", start_node="N-2B2", end_node="N-2E2", assembly="INT_2X6_PLUMBING",
         top=ft(8), structural_role=StructuralRole.NONBEARING),
    # --- the stair well's guard walls ------------------------------------------------------
    Wall(uid="0DJGBZDABX", tag="W-223", start_node="N-2WL1", end_node="N-2B2", assembly="INT_2X4_PARTITION",
         top=ft(8), structural_role=StructuralRole.NONBEARING),
    Wall(uid="PQGMJPV0DK", tag="W-224", start_node="N-2WL2", end_node="N-2E3", assembly="INT_2X4_PARTITION",
         top=ft(8), structural_role=StructuralRole.NONBEARING),
    # --- linen closet off the north hall ---------------------------------------------------
    Wall(uid="6NR5HYNGFR", tag="W-225", start_node="N-2L1", end_node="N-2E4", assembly="INT_2X4_PARTITION",
         top=ToRoof(roof_ref="RF-MAIN"), structural_role=StructuralRole.NONBEARING),
    Wall(uid="KQ14BT9H82", tag="W-226", start_node="N-2L1", end_node="N-2N2", assembly="INT_2X4_PARTITION",
         top=ft(8), structural_role=StructuralRole.NONBEARING),
]

# Gable-end egress casements (R310), two per gable, both under the flat 8' ceiling and
# clear of the ridge post.
OPENINGS = [
    Door(uid="D201AAAAAA", tag="D-201", host="W-210", type_ref="DT-INT-SWING32",
         position=from_node("N-2S1", inch(205))),
    Door(uid="D5T9W6G96X", tag="D-202", host="W-213", type_ref="DT-INT-SWING32",
         position=from_node("N-2E3", inch(8))),
    Door(uid="WSCS6F8HWY", tag="D-203", host="W-221", type_ref="DT-INT-SWING30",
         position=from_node("N-DM-RW", inch(25.5))),
    # The linen closet sits under the slope (W-225's plate is ~6'-1"), so it is a doorless
    # eave alcove, not a 6'-8" door.
    RoughOpening(uid="7RVGTN7YT5", tag="D-204", host="W-225", position=from_node("N-2L1", inch(17)),
                 width=inch(30), height=ft(6), sill_height=inch(0)),
    # BATH 2's light and air (R303.3): a pair in the dormer's front gable, one per half, each
    # on the half's middle stud line: a 14" unit in either bay sits 1" off the half's end,
    # and a 24" one's jamb packs run into the end studs.
    Window(uid="11GBAJ4YQH", tag="WIN-203", host="W-DM-F", type_ref="WT-2036-T", position=from_node("N-DM-F1", inch(6)),
           sill_height=ft(2)),
    Window(uid="YQA3XVRQZY", tag="WIN-206", host="W-DM-FE", type_ref="WT-2036-T", position=from_node("N-DM-FC", inch(6)),
           sill_height=ft(2)),
    Window(uid="WN20AAAAAA", tag="WIN-201", host="W-204S", type_ref="WT-3048",
           position=from_node("N-2WR", inch(33)), sill_height=ft(2)),
    Window(uid="WN21AAAAAA", tag="WIN-202", host="W-204", type_ref="WT-3048",
           position=from_node("N-204", inch(97)), sill_height=ft(2)),
    Window(uid="WN23AAAAAA", tag="WIN-204", host="W-202", type_ref="WT-3048",
           position=from_node("N-202", inch(97)), sill_height=ft(2)),
    Window(uid="26PGEG7QK2", tag="WIN-205", host="W-202N", type_ref="WT-3048",
           position=from_node("N-2ER", inch(33)), sill_height=ft(2)),
]

# Sloped up from the knee walls, flat at 8'-0" over the 3/4" subfloor under the attic.
_CAPE_CEILING = FollowRoof(roof_ref="RF-MAIN", flat_at=inch(96.75), flat_assembly="CAPE_ATTIC_FLOOR")

ROOMS = [
    Room(uid="1FA2DVNPB5", tag="RM-Bed2", seed=pt(ft(5), ft(13)), occupancy=Occupancy.BEDROOM,
         floor_finish="carpet", ceiling=_CAPE_CEILING),
    Room(uid="8DF9A1A8B3", tag="RM-Bed3", seed=pt(ft(31), ft(6)), occupancy=Occupancy.BEDROOM,
         floor_finish="carpet", ceiling=_CAPE_CEILING),
    Room(uid="85NHMR51YW", tag="RM-Bath2", seed=pt(ft(22), ft(9)), occupancy=Occupancy.BATHROOM,
         floor_finish="vinyl-sheet", ceiling=_CAPE_CEILING),
    Room(uid="RMUHAAAAAA", tag="RM-Upper-Hall", seed=pt(ft(12, 6), ft(14, 6)),
         occupancy=Occupancy.HALLWAY, floor_finish="oak", ceiling=_CAPE_CEILING),
    Room(uid="73NB6VRQBN", tag="RM-Linen2", seed=pt(ft(22), ft(23, 6)), occupancy=Occupancy.CLOSET,
         floor_finish="oak", ceiling=_CAPE_CEILING),
]

FLOOR = [
    FloorSystem(uid="P8C4X1NX2V", tag="FS-UPPER",
                joists=JoistSpec(member="11.875 I-joist", spacing=inch(16), direction="y",
                                 bearing_refs=("W-101W", "W-101", "W-101E", "W-103E",
                                               "W-103M", "W-103", "W-103W", "W-110",
                                               "W-111", "W-112", "W-113", "BM-FLUSH"),
                                 extra_lines=(inch(231.25), inch(294.125))),
                # R502.4: the dormer's bearing cheek walls run along the joists, on doubled ones.
                # The east line sits at the west edge of W-DM-E's studs and its sister only
                # under the cheek (y 0..78), leaving W-212's cavity clear for Bath 2's waste
                # and vents.
                reinforcements=(JoistReinforcement(at=pt(inch(231.25), inch(38)), plies=2),
                                JoistReinforcement(at=pt(inch(296), inch(38)), plies=2,
                                                   extent=(inch(0), inch(78)))),
                subfloor=DeckLayer(material_ref="plywood-subfloor", thickness=inch(0.75)),
                ceiling_below=(Layer(name="gwb-ceil", material_ref="gwb",
                                     thickness=inch(0.5), function=LayerFunction.FINISH),),
                openings=("FO-UP-STAIR", "FO-UP-RADON", "FO-UP-BED2-STACK",
                          "FO-UP-BED3-STACK")),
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
