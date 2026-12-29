# haus: editable
# Upper storey: two full storeys under raised-heel trusses that clear-span 26' (decision 167).
#
# The primary has two independent entries beside the fixed stair. The bath projects 18"
# east at its south end to fit D-207. Beyond the turn the two hanging runs face each other.
# W-253 stays at y=14' so the two floor registers still clear BM-FLUSH at y=13'.
# The baths share the x=20'-6" wet wall. The children's closets back together on y=13'.
# Partitions are nonbearing; the walls stop flat at the plates and the gable triangles are
# the gable-end trusses', which stand on W-202*/W-204*: a strip of roof, so both are bearing (IRC R202).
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
    PlyFastening,
    PublishedSpan,
    Room,
    SkinOverrun,
    StructuralRole,
    ToRoof,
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
    Node(uid="939R543591", tag="N-2S2", position=pt(ft(20, 6), ft(0))),
    Node(uid="WB0GK3HMYA", tag="N-2N3", position=pt(ft(11, 4), ft(26))),
    Node(uid="S3AKQ8KHA8", tag="N-2N2", position=pt(ft(15), ft(26))),
    Node(uid="7F1AH7M4Q6", tag="N-2N1", position=pt(ft(20, 6), ft(26))),
    Node(uid="D0KJPZTAM1", tag="N-2N0", position=pt(ft(28, 6), ft(26))),
    Node(uid="JR705GDB2W", tag="N-2W11", position=pt(ft(0), ft(11))),
    Node(uid="Z3B7006EYP", tag="N-2WR", position=pt(ft(0), ft(13))),
    Node(uid="CJNN2271RV", tag="N-2W15", position=pt(ft(0), ft(15))),
    Node(uid="2CPH5JFPWR", tag="N-2E5", position=pt(ft(36), ft(14))),
    # x=11'-4": the study, the closets' divider and the linen tee in from either side.
    Node(uid="45C8J3CYPX", tag="N-2H1", position=pt(ft(11, 4), ft(9))),
    Node(uid="CXJNV65XH8", tag="N-2C1", position=pt(ft(11, 4), ft(13))),
    Node(uid="FZ4W82T73N", tag="N-2L0", position=pt(ft(11, 4), ft(21))),
    # x=20'-6": study | primary, hall | primary, the wet wall.
    Node(uid="K9RYVJF9F0", tag="N-2H2", position=pt(ft(20, 6), ft(9))),
    Node(uid="KRBZ1WXBSM", tag="N-2C2", position=pt(ft(20, 6), ft(13))),
    Node(uid="ESSXM6Y4JM", tag="N-2B2", position=pt(ft(20, 6), ft(16, 6))),
    # The well's guard walls; the primary's wall jogs round its foot end.
    Node(uid="3AWVQEFEYS", tag="N-2WL1", position=pt(inch(174.375), ft(13)), open_end=True),
    Node(uid="RF4VVMCTHK", tag="N-2WL2", position=pt(inch(174.375), ft(16, 6)), open_end=True),
    Node(uid="2EZFYHM4S5", tag="N-2B1", position=pt(ft(15), ft(16, 6))),
    Node(uid="9F8AP4XZXM", tag="N-2K1", position=pt(inch(316.875), ft(13))),
    Node(uid="5EK46B8FRZ", tag="N-2K2", position=pt(inch(316.875), ft(16, 6))),
    Node(uid="KW7D0A9ABG", tag="N-2K3", position=pt(inch(316.875), ft(14))),
    # Turn the divider back west beyond the open bath door.
    Node(uid="31XY9KT780", tag="N-2BA", position=pt(inch(360), inch(168))),
    Node(uid="BWHEZNVNY9", tag="N-2BB", position=pt(inch(360), inch(238))),
    Node(uid="GKHMVP7538", tag="N-2BC", position=pt(inch(342), inch(238))),
    # Bath 3's SE corner; the shower's end stub dies into the north wall's finish face.
    Node(uid="T356B867P0", tag="N-2B3", position=pt(ft(30), ft(16, 6))),
    Node(uid="AV5PVJMTKW", tag="N-2SH-N", position=pt(inch(277.5), inch(306)), open_end=True),
    Node(uid="J8S6R60SCQ", tag="N-2SH-S", position=pt(inch(277.5), inch(274)), open_end=True),
    Node(uid="1J9QE7NAPW", tag="N-2L2", position=pt(ft(15), ft(21))),
    # The children's closets.
    Node(uid="09JY3E71GQ", tag="N-2CL1", position=pt(ft(7, 4), ft(11))),
    Node(uid="0R3ECMJQ4G", tag="N-2CL0", position=pt(ft(7, 4), ft(13))),
    Node(uid="419JGGFZP0", tag="N-2CL2", position=pt(ft(7, 4), ft(15))),
    # DM-S, the overframed attic dormer on RF-MAIN's south slope (decision 168), centred on the
    # house and on D-101 below: cheeks at x=15'-6" and 20'-6", behind the front wall 2' up the
    # slope, which laps their ends; the cheeks die into the deck at the back.
    Node(uid="5MYAK8ZD1M", tag="N-DM-W", position=pt(inch(186), inch(27.5)), open_end=True),
    Node(uid="5CXH0B6CT9", tag="N-DM-RW", position=pt(inch(186), inch(89)), open_end=True),
    Node(uid="6ZFAEQBA8S", tag="N-DM-E", position=pt(inch(246), inch(27.5)), open_end=True),
    Node(uid="7K0M01PMXS", tag="N-DM-RE", position=pt(inch(246), inch(89)), open_end=True),
    Node(uid="EE6MD0XKAF", tag="N-DM-F1", position=pt(inch(184.25), inch(24)), open_end=True),
    Node(uid="NG74VD5CP3", tag="N-DM-FC", position=pt(inch(216), inch(24))),
    Node(uid="SN3GEV64S5", tag="N-DM-F2", position=pt(inch(247.75), inch(24)), open_end=True),
    # BM-FLUSH: laps W-113 by 6 3/8" and lands on W-102's plate.
    Node(uid="Y3GQTKF7M1", tag="N-FB-W", position=pt(ft(25, 8), ft(13))),
    Node(uid="SC0WPC0GF2", tag="N-FB-E", position=pt(ft(35, 10), ft(13))),
]

_EXT = "HOUSE_WALL_2X6_ISS_VINYL"
_EXT_S = "HOUSE_WALL_2X6_ISS_VINYL_S"

WALLS = [
    # --- exterior: full storey, each on the main wall below -----------------------------
    Wall(uid="7RNPWZPFTH", tag="W-201W", start_node="N-201", end_node="N-2S1", assembly=_EXT_S,
         alignment=face("stud-ext"), structural_role=StructuralRole.BEARING, stacks_on="W-101W"),
    Wall(uid="W201AAAAAA", tag="W-201", start_node="N-2S1", end_node="N-2S2", assembly=_EXT_S,
         alignment=face("stud-ext"), structural_role=StructuralRole.BEARING, stacks_on="W-101"),
    Wall(uid="ZC824E7W16", tag="W-201E", start_node="N-2S2", end_node="N-202", assembly=_EXT_S,
         alignment=face("stud-ext"), structural_role=StructuralRole.BEARING, stacks_on="W-101E"),
    Wall(uid="W202AAAAAA", tag="W-202", start_node="N-202", end_node="N-2E5", assembly=_EXT,
         alignment=face("stud-ext"), structural_role=StructuralRole.BEARING, stacks_on="W-102"),
    Wall(uid="MMFYD41ZCC", tag="W-202N", start_node="N-2E5", end_node="N-203", assembly=_EXT,
         alignment=face("stud-ext"), structural_role=StructuralRole.BEARING, stacks_on="W-102"),
    Wall(uid="7MMF490QFN", tag="W-203E", start_node="N-203", end_node="N-2N0", assembly=_EXT,
         alignment=face("stud-ext"), structural_role=StructuralRole.BEARING, stacks_on="W-103E"),
    Wall(uid="GT5A7CV7GP", tag="W-203K", start_node="N-2N0", end_node="N-2N1", assembly=_EXT,
         alignment=face("stud-ext"), structural_role=StructuralRole.BEARING, stacks_on="W-103K"),
    Wall(uid="EPN9MEZ7BN", tag="W-203M", start_node="N-2N1", end_node="N-2N2", assembly=_EXT,
         alignment=face("stud-ext"), structural_role=StructuralRole.BEARING, stacks_on="W-103M"),
    Wall(uid="W203AAAAAA", tag="W-203", start_node="N-2N2", end_node="N-2N3", assembly=_EXT,
         alignment=face("stud-ext"), structural_role=StructuralRole.BEARING, stacks_on="W-103"),
    Wall(uid="VWJ40VKWSV", tag="W-203W", start_node="N-2N3", end_node="N-204", assembly=_EXT,
         alignment=face("stud-ext"), structural_role=StructuralRole.BEARING, stacks_on="W-103W"),
    Wall(uid="W204AAAAAA", tag="W-204", start_node="N-204", end_node="N-2W15", assembly=_EXT,
         alignment=face("stud-ext"), structural_role=StructuralRole.BEARING, stacks_on="W-104"),
    Wall(uid="JJC8QXX8HW", tag="W-204C", start_node="N-2W15", end_node="N-2WR", assembly=_EXT,
         alignment=face("stud-ext"), structural_role=StructuralRole.BEARING, stacks_on="W-104"),
    Wall(uid="SCTQD7E8P8", tag="W-204D", start_node="N-2WR", end_node="N-2W11", assembly=_EXT,
         alignment=face("stud-ext"), structural_role=StructuralRole.BEARING, stacks_on="W-104S"),
    Wall(uid="3668DARRTJ", tag="W-204S", start_node="N-2W11", end_node="N-201", assembly=_EXT_S,
         alignment=face("stud-ext"), structural_role=StructuralRole.BEARING, stacks_on="W-104S"),
    # --- x=11'-4": the children's rooms | study, hall, linen --------------------------------
    Wall(uid="RE2BQFB5WX", tag="W-210", start_node="N-2S1", end_node="N-2H1", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="YH89MN75CP", tag="W-210H", start_node="N-2H1", end_node="N-2C1", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="9FQDA6156V", tag="W-211", start_node="N-2C1", end_node="N-2L0", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="YA976YYNSN", tag="W-211N", start_node="N-2L0", end_node="N-2N3", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    # --- the children's closets, backed together on y=13' ------------------------------
    Wall(uid="1ZJG0RGJQX", tag="W-230W", start_node="N-2WR", end_node="N-2CL0", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="GV2REQ8F0Q", tag="W-230", start_node="N-2CL0", end_node="N-2C1", assembly="INT_2X4_BATT_HALF",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="X52FS1Q403", tag="W-231", start_node="N-2W11", end_node="N-2CL1", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="MFXKVZ7RVS", tag="W-232S", start_node="N-2CL1", end_node="N-2CL0", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="9QPJTZRA8J", tag="W-232N", start_node="N-2CL0", end_node="N-2CL2", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="NEYR7BZEHB", tag="W-233", start_node="N-2W15", end_node="N-2CL2", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    # --- the study and the primary's west walls -----------------------------------------
    Wall(uid="K8D62M05WT", tag="W-240", start_node="N-2H1", end_node="N-2H2", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="J3FMB7GFW3", tag="W-241", start_node="N-2S2", end_node="N-2H2", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="CP97HHDS51", tag="W-242", start_node="N-2H2", end_node="N-2C2", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    # --- the stair well's guard walls, full height ----------------------------------------
    Wall(uid="0DJGBZDABX", tag="W-223", start_node="N-2WL1", end_node="N-2C2", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="2BGBFFC17B", tag="W-215", start_node="N-2C2", end_node="N-2K1", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="XJ9QG3786W", tag="W-216", start_node="N-2K1", end_node="N-2K3", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="5RHX0NZDC6", tag="W-216N", start_node="N-2K3", end_node="N-2K2", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="PQGMJPV0DK", tag="W-224", start_node="N-2WL2", end_node="N-2B1", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="GK4Y5DZ9A5", tag="W-224M", start_node="N-2B1", end_node="N-2B2", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="WV35C9HBJY", tag="W-224E", start_node="N-2B2", end_node="N-2K2", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="X1TZ6RCR20", tag="W-224F", start_node="N-2K2", end_node="N-2B3", assembly="INT_2X4_BATT_HALF",
         structural_role=StructuralRole.NONBEARING),
    # --- the baths: the shared bath over Bath 1, Bath 3 off the bedroom ----------------------
    Wall(uid="K4JHVFPW2P", tag="W-250", start_node="N-2B1", end_node="N-2L2", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="KQ14BT9H82", tag="W-250N", start_node="N-2L2", end_node="N-2N2", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="6NR5HYNGFR", tag="W-251", start_node="N-2L0", end_node="N-2L2", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    # The wet wall, over W-131: both baths' fixtures back onto it.
    Wall(uid="CFDTCJA9MM", tag="W-255", start_node="N-2B2", end_node="N-2N1", assembly="INT_2X6_PLUMBING",
         structural_role=StructuralRole.NONBEARING, stacks_on="W-131"),
    Wall(uid="HB9QF2TSV0", tag="W-252A", start_node="N-2BA", end_node="N-2B3", assembly="INT_2X4_BATT_HALF",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="JQE9NDWTA4", tag="W-252B", start_node="N-2B3", end_node="N-2BB", assembly="INT_2X4_BATT_HALF",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="RQRY79V4J4", tag="W-252C", start_node="N-2BC", end_node="N-2BB", assembly="INT_2X4_BATT_HALF",
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="4KH13VHFTY", tag="W-252", start_node="N-2BC", end_node="N-2N0", assembly="INT_2X4_BATT_HALF",
         structural_role=StructuralRole.NONBEARING),
    # The shower's end stub: closes the 60" alcove, a towel niche west of it under WIN-210.
    Wall(uid="AAT3GB84GX", tag="W-256", start_node="N-2SH-N", end_node="N-2SH-S", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
    # --- DM-S: cold walls on the truss deck (base_elevation is absolute) -----------------
    Wall(uid="KRS424AW64", tag="W-DM-W", start_node="N-DM-W", end_node="N-DM-RW", assembly="DORMER_WALL_2X4_ZIP_VINYL",
         base_elevation=inch(239.5), top=inch(48), structural_role=StructuralRole.BEARING,
         skin_overrun=SkinOverrun(from_layer="zip", start=inch(4.7))),
    Wall(uid="BEC7WG34J3", tag="W-DM-E", start_node="N-DM-RE", end_node="N-DM-E", assembly="DORMER_WALL_2X4_ZIP_VINYL",
         base_elevation=inch(239.5), top=inch(48), structural_role=StructuralRole.BEARING,
         skin_overrun=SkinOverrun(from_layer="zip", end=inch(4.7))),
    Wall(uid="6CDWKZ7BXM", tag="W-DM-F", start_node="N-DM-FC", end_node="N-DM-F1", assembly="DORMER_WALL_2X4_ZIP_VINYL",
         alignment=face("stud-ext"), base_elevation=inch(241.98), top=ToRoof(roof_ref="RF-DM-S"),
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="BW07RG5A9B", tag="W-DM-FE", start_node="N-DM-F2", end_node="N-DM-FC", assembly="DORMER_WALL_2X4_ZIP_VINYL",
         alignment=face("stud-ext"), base_elevation=inch(241.98), top=ToRoof(roof_ref="RF-DM-S"),
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="PA342WC8TZ", tag="W-253", start_node="N-2BA", end_node="N-2E5", assembly="INT_2X4_PARTITION",
         structural_role=StructuralRole.NONBEARING),
]

# Escape tilt-turns (R310) in every bedroom; the attic dormer's window is the roof's.
OPENINGS = [
    Door(uid="D201AAAAAA", tag="D-201", host="W-210H", type_ref="DT-INT-SWING32-SC",
         position=from_node("N-2H1", inch(6)), hinge="north", swing="west"),
    Door(uid="D5T9W6G96X", tag="D-202", host="W-211", type_ref="DT-INT-SWING32-SC",
         position=from_node("N-2C1", inch(20)), hinge="north", swing="west"),
    Door(uid="WSCS6F8HWY", tag="D-203", host="W-240", type_ref="DT-INT-SWING30-SC",
         position=from_node("N-2H1", inch(44)), hinge="west", swing="south"),
    Door(uid="75XD84TJEV", tag="D-204", host="W-242", type_ref="DT-INT-SWING32-SC",
         position=from_node("N-2H2", inch(6)), hinge="north", swing="west"),
    Door(uid="JX9BXH4SGN", tag="D-205", host="W-250", type_ref="DT-INT-SWING30-SC",
         position=from_node("N-2B1", inch(8)), hinge="north", swing="west"),
    Door(uid="7RVGTN7YT5", tag="D-206", host="W-251", type_ref="DT-INT-SWING30",
         position=from_node("N-2L0", inch(5)), hinge="east", swing="north"),
    Door(uid="11S24FS2GZ", tag="D-207", host="W-224F", type_ref="DT-INT-SWING30-SC",
         position=from_node("N-2K2", inch(5.125)), hinge="east", swing="north"),
    Door(uid="TY25CSMJ5P", tag="D-208", host="W-253", type_ref="DT-INT-SWING30",
         position=from_node("N-2BA", inch(6)), hinge="west", swing="north"),
    Door(uid="7FKTS8DTWV", tag="D-209", host="W-231", type_ref="DT-INT-BYPASS60",
         position=from_node("N-2W11", inch(17.5)), swing="south"),
    Door(uid="8FVS6P960W", tag="D-210", host="W-233", type_ref="DT-INT-BYPASS60",
         position=from_node("N-2W15", inch(17.5)), swing="north"),
    # Child S: south and west.
    Window(uid="WN20AAAAAA", tag="WIN-201", host="W-201W", type_ref="WT-2748",
           position=from_node("N-201", inch(50.25)), sill_height=ft(2, 2), hinge="east"),
    # West gable: WIN-202/205 over WIN-102/103, 6'-8" off each corner.
    Window(uid="WN21AAAAAA", tag="WIN-202", host="W-204S", type_ref="WT-3048",
           position=from_node("N-2W11", inch(37)), sill_height=ft(2, 2), hinge="south"),
    # Child N: north and west. WIN-204 stacks on WIN-104 at x = 8'-8"; the north glass
    # centres sit at 60".
    Window(uid="WN23AAAAAA", tag="WIN-204", host="W-203W", type_ref="WT-2748",
           position=from_node("N-2N3", inch(18.25)), sill_height=ft(3), hinge="west"),
    Window(uid="26PGEG7QK2", tag="WIN-205", host="W-204", type_ref="WT-3048",
           position=from_node("N-204", inch(65)), sill_height=ft(2, 2), hinge="south"),
    # The study.
    Window(uid="11GBAJ4YQH", tag="WIN-203", host="W-201", type_ref="WT-2748",
           position=from_node("N-2S1", inch(10.25)), sill_height=ft(2, 2), hinge="east"),
    # The primary: two south over the dining pair, fixed glass above the east headboard.
    Window(uid="YQA3XVRQZY", tag="WIN-206", host="W-201E", type_ref="WT-2748",
           position=from_node("N-2S2", inch(12.25)), sill_height=ft(2, 2), hinge="east"),
    Window(uid="68YP419RRN", tag="WIN-207", host="W-201E", type_ref="WT-2748",
           position=from_node("N-2S2", inch(108.25)), sill_height=ft(2, 2), hinge="east"),
    Window(uid="XECCZA2PA8", tag="WIN-208", host="W-202", type_ref="WT-2736-FIX-T",
           position=from_node("N-202", inch(66.25)), sill_height=ft(4)),
    # DM-S's fixed attic windows, one per front-wall half, over the deck's vent cut; no
    # room's daylight.
    Window(uid="77GSQXFP8B", tag="WIN-211", host="W-DM-F", type_ref="WT-2024-FIX",
           position=from_node("N-DM-F1", inch(5.75)), sill_height=inch(12)),
    Window(uid="11C5VQVCB4", tag="WIN-212", host="W-DM-FE", type_ref="WT-2024-FIX",
           position=from_node("N-DM-FC", inch(5.75)), sill_height=inch(12)),
    # Bath 3: over the towel niche, clear of the shower. Bath 2 has none: its outside wall is
    # the tub-shower's.
    Window(uid="1A665Y3QP8", tag="WIN-210", host="W-203K", type_ref="WT-2036-T",
           position=from_node("N-2N0", inch(70.05)), sill_height=ft(3, 6), hinge="west"),
]

# The flat ceiling: the trusses' bottom chords sit on the 8'-1 7/8" plates; 1/2" board under.
_CEILING = inch(97.375)

ROOMS = [
    Room(uid="1FA2DVNPB5", tag="RM-Child-S", seed=pt(ft(4), ft(5)), occupancy=Occupancy.BEDROOM,
         floor_finish="carpet", ceiling=_CEILING),
    Room(uid="V7VXFBW193", tag="RM-Child-S-CL", seed=pt(ft(3), ft(12)), occupancy=Occupancy.CLOSET,
         floor_finish="carpet", ceiling=_CEILING),
    Room(uid="8DF9A1A8B3", tag="RM-Child-N", seed=pt(ft(4), ft(21)), occupancy=Occupancy.BEDROOM,
         floor_finish="carpet", ceiling=_CEILING),
    Room(uid="PGP273QAZJ", tag="RM-Child-N-CL", seed=pt(ft(3), ft(14)), occupancy=Occupancy.CLOSET,
         floor_finish="carpet", ceiling=_CEILING),
    Room(uid="58JABGSBTS", tag="RM-Study", seed=pt(ft(15), ft(4)), occupancy=Occupancy.OFFICE,
         floor_finish="carpet", ceiling=_CEILING),
    Room(uid="RMUHAAAAAA", tag="RM-Upper-Hall", seed=pt(ft(13), ft(11)),
         occupancy=Occupancy.HALLWAY, floor_finish="carpet", ceiling=_CEILING),
    Room(uid="73NB6VRQBN", tag="RM-Linen2", seed=pt(ft(13), ft(23, 6)), occupancy=Occupancy.CLOSET,
         floor_finish="carpet", ceiling=_CEILING),
    Room(uid="85NHMR51YW", tag="RM-Bath2", seed=pt(ft(17, 9), ft(21)), occupancy=Occupancy.BATHROOM,
         floor_finish="vinyl-sheet", ceiling=_CEILING),
    Room(uid="59DP3WX7N5", tag="RM-Bath3", seed=pt(inch(290), inch(240)), occupancy=Occupancy.BATHROOM,
         floor_finish="vinyl-sheet", ceiling=_CEILING),
    Room(uid="AXBQ3QJRFB", tag="RM-Primary", seed=pt(ft(30), ft(6)), occupancy=Occupancy.BEDROOM,
         floor_finish="carpet", ceiling=_CEILING),
    Room(uid="3B20K4RZFR", tag="RM-WIC", seed=pt(ft(31), ft(23)), occupancy=Occupancy.CLOSET,
         floor_finish="carpet", ceiling=_CEILING),
]

FLOOR = [
    FloorSystem(uid="P8C4X1NX2V", tag="FS-UPPER",
                joists=JoistSpec(member="11.875 I-joist", spacing=inch(16), direction="y",
                                 bearing_refs=("W-101W", "W-101", "W-101E", "W-103E",
                                               "W-103M", "W-103", "W-103W", "W-110",
                                               "W-111", "W-112", "W-113", "BM-FLUSH"),
                                 # Bath 2's tub drain at x=238 would land on this line.
                                 line_overrides=((inch(240), inch(242)),)),
                subfloor=DeckLayer(material_ref="osb-subfloor", thickness=inch(0.75)),
                ceiling_below=(Layer(name="gwb-ceil", material_ref="gwb",
                                     thickness=inch(0.5), function=LayerFunction.FINISH),),
                openings=("FO-UP-STAIR", "FO-UP-STUDY-RET", "FO-UP-CHS-RET", "FO-UP-CHS-SUP",
                          "FO-UP-STUDY-SUP", "FO-UP-CHN-RET", "FO-UP-CHN-SUP", "FO-UP-BATH2-EXH",
                          "FO-UP-ERV-CHS", "FO-UP-ERV-STUDY", "FO-UP-ERV-CHN", "FO-UP-BATH3-EXH",
                          "FO-UP-RADON", "FO-UP-LAUNDRY-VENT")),
]

FLOOR_OPENINGS = [
    # The main stair's well: its whole 11'-8" run; the north header sits on W-140 below.
    FloorOpening(uid="2WV90TBYVQ", tag="FO-UP-STAIR",
                 outline=(pt(inch(174.375), inch(159.375)), pt(inch(314.375), inch(159.375)),
                          pt(inch(314.375), inch(195.625)), pt(inch(174.375), inch(195.625))),
                 bearing_refs=("W-140", "W-140M", "W-140E", "W-111", "W-112", "W-113"),
                 lining=(
                     Layer(name="gwb-well", material_ref="gwb", thickness=inch(0.625),
                           function=LayerFunction.FINISH),
                 )),
]

BEAMS = [
    # Flush over the open kitchen/dining: the upper joists hang on it.
    Beam(uid="V0WZK99MFX", tag="BM-FLUSH", start_node="N-FB-W", end_node="N-FB-E", size="2-1.75x11.875 LVL",
         bearing_refs=("W-113", "W-102"), top_elevation=inch(109.75),
         published_span=PublishedSpan(
             source="Weyerhaeuser TJ-9000 (July 2026), Beam, Header and Column Specifier's Guide, p.8, Floor Load Tables (100% load duration), 2.0E Microllam LVL",
             table="3-1/2\" (2-ply) x 11-7/8\", 10' span: Total Load 1,415 plf, Live Load L/360 1,257 plf, min. end bearing 2.7\"",
             member="2-1.75x11.875 LVL", span=ft(10), capacity_plf=1415.0, live_capacity_plf=1257.0,
             shear_lb=7900.0, min_bearing_in=2.7, deflection_limit="L/360",
             condition="span centre to centre of bearing, read at the next tabulated span; total load at L/240, net of the beam's weight; shear is p.4's 3,950 lb a ply; dry use; the top edge held by the subfloor; plies nailed 2 rows 10d (0.131 x 3) at 12 in o.c. for side load (p.28: 370 plf either outside member); notes/starter_basis.md section 5",
             ply_fastening=PlyFastening(fastener="10d", rows=2, spacing=inch(12), part="10d 0.131x3"))),
]

ALARMS = [
    Alarm(uid="ALUPAAAAAA", tag="AL-Child-S", kind=AlarmKind.SMOKE, smoke_sensor="photoelectric", room="RM-Child-S",
          circuit="CKT-ALARMS"),
    Alarm(uid="CSJ1YHT5KJ", tag="AL-Child-N", kind=AlarmKind.SMOKE, smoke_sensor="photoelectric", room="RM-Child-N", circuit="CKT-ALARMS"),
    Alarm(uid="JV282WP5NR", tag="AL-Primary", kind=AlarmKind.SMOKE, smoke_sensor="photoelectric", room="RM-Primary", circuit="CKT-ALARMS"),
    # R314.3 / R315.3: outside the sleeping rooms.
    Alarm(uid="ALUHAAAAAA", tag="AL-Upper-Hall", kind=AlarmKind.COMBO, smoke_sensor="photoelectric",
          room="RM-Upper-Hall", circuit="CKT-ALARMS"),
]
