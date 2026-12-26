# haus: editable
# The attached two-car garage on the east gable (decision 171): 24' x 22', x 36'-60', y 4'-26',
# set back 4' from the front and flush with the house's north face. Unconditioned; the house
# wall W-102 stays the envelope and takes the R302.6 gypsum on its garage face.
#
#   x=36'     39'      48' 49'      58' 60'
#   y=26 +-----------------------------+  W-1G-N (bearing)
#        |  D-108                      |
#   W-1G-W* stoop    RM-Garage         |  W-1G-E (gable end)
#        |                             |
#   y=4  +--+--D-G1--+---+--D-G2--+--+  W-1G-S (bearing): two 9'-0" x 7'-0" doors
#
# Its own building and storey (the `garage` storey, drawn with `main`): the datum is the
# frost walls' top, -1'-1 3/8" (level with the house pour, 10 5/8" over grade), where the 2x4 walls bear. W-1G-W is no framing:
# it is the R302.6 gypsum on W-102's sheathing, slab to roof deck, which the garage room
# closes on; W-1G-W and W-1G-WS meet under the ridge. The slab falls 1/8"/ft south to the doors (R309.1). Foundation:
# plan/storeys/garage_foundation.py.
from typehaus import (
    Alarm,
    DeviceKind,
    ElectricalDevice,
    Mount,
    MountKind,
    deg,
    AlarmKind,
    DischargeExtension,
    Door,
    Downspout,
    EaveDripEdge,
    EaveGutter,
    EaveTrim,
    FasciaBoard,
    Pitch,
    PublishedCapacity,
    PublishedSpan,
    Roof,
    RoofForm,
    Slab,
    SlabFall,
    SpecifiedReaction,
    ToRoof,
    Node,
    Occupancy,
    Room,
    StructuralRole,
    Wall,
    face,
    from_node,
    ft,
    inch,
    pt,
)
from typehaus.model import Location, WallAttachment

NODES = [
    Node(uid="K346PY2MVQ", tag="N-G1", position=pt(inch(433.4375), ft(4))),
    Node(uid="T1DX7M3AZ0", tag="N-G2", position=pt(ft(60), ft(4))),
    Node(uid="G1YYWT5C6E", tag="N-G3", position=pt(ft(60), ft(26))),
    # The R302.6 board's garage face: W-102's sheathing (stud face + 1/2" foam + 7/16" ZIP)
    # plus 1/2" gypsum. The garage walls' end studs land on the board.
    Node(uid="Y24EDAZBWQ", tag="N-G4", position=pt(inch(433.4375), ft(26))),
    # Under the ridge: the board rakes up to the deck from each eave.
    Node(uid="AW8TGJRCE8", tag="N-G5", position=pt(inch(433.4375), ft(15))),
]

# 92 5/8" precuts and three plates on the frost wall's PT sill: plate top +6'-11 3/4".
WALLS = [
    Wall(uid="YHCA1PQ5DR", tag="W-1G-S", start_node="N-G1", end_node="N-G2", assembly="GARAGE_DOOR_WALL_2X4_ZIP_VINYL",
         alignment=face("stud-ext"), structural_role=StructuralRole.BEARING, top=inch(97.125)),
    Wall(uid="FMS43M07DT", tag="W-1G-E", start_node="N-G2", end_node="N-G3", assembly="DORMER_WALL_2X4_ZIP_VINYL",
         alignment=face("stud-ext"), structural_role=StructuralRole.BEARING, top=inch(97.125)),
    Wall(uid="RWGSY0E16Y", tag="W-1G-N", start_node="N-G3", end_node="N-G4", assembly="DORMER_WALL_2X4_ZIP_VINYL",
         alignment=face("stud-ext"), structural_role=StructuralRole.BEARING, top=inch(97.125)),
    Wall(uid="1GAQ2Z3JJA", tag="W-1G-W", start_node="N-G4", end_node="N-G5", assembly="GARAGE_SEPARATION_GWB_HALF",
         alignment=face("gwb-int"), structural_role=StructuralRole.NONBEARING,
         top=ToRoof(roof_ref="RF-GARAGE")),
    Wall(uid="NE6WFBN37S", tag="W-1G-WS", start_node="N-G5", end_node="N-G1", assembly="GARAGE_SEPARATION_GWB_HALF",
         alignment=face("gwb-int"), structural_role=StructuralRole.NONBEARING,
         top=ToRoof(roof_ref="RF-GARAGE")),
]

# Piers 2'-10", 1'-0" and 2'-0 9/16", for Method CS-G (plan/braced_walls.py). The east pier has
# 1/4" to spare over the table's 24 5/16", so D-G2 cannot move east; the middle one is eight studs,
# full. A 76" car centred in D-G1 clears D-108's steps (x=37'-11 15/16") by 27 1/2". Thresholds on the
# frost wall's dropped top at the slab's low edge (-1'-9"), 7 5/8" under the wall base.
OPENINGS = [
    Door(uid="72A4YE1XTD", tag="D-G1", host="W-1G-S", type_ref="DT-EXT-OVERHEAD108",
         position=from_node("N-G1", inch(34)), swing="north", sill_height=inch(-7.625),
         header_spec='2-ply 9-1/4" LVL',
         published_span=PublishedSpan(
             source="Boise Cascade EWP, VERSA-LAM 1.7 2650 Header Guide (Eastern), 06/2009 r 07/21/2011, p.7, 3-1/2\" VERSA-LAM 1.7 2650 Header Sizing Tables",
             table="Garage Door and Other Roof Headers, 40 psf roof (115%) + 15 psf dead, 36'-0\" structure width, 9'-3\" clear span: 3-1/2\" x 8-5/8\" (not bolded, two trimmers); double 1-3/4\" substituted per the table note, one depth up at 9-1/4\"",
             member='2-ply 9-1/4" LVL', span=ft(9, 6), capacity_plf=1100.0, min_bearing_in=3.0,
             condition="the row carries (36'/2 + 2' overhang) x 55 psf = 1,100 plf, uniform; plies nailed 2 rows 16d @ 12\" (p.22); dry use; notes/garage_reads.md section 3")),
    Door(uid="GHAYEJVSHC", tag="D-G2", host="W-1G-S", type_ref="DT-EXT-OVERHEAD108",
         position=from_node("N-G1", inch(154)), swing="north", sill_height=inch(-7.625),
         header_spec='2-ply 9-1/4" LVL',
         published_span=PublishedSpan(
             source="Boise Cascade EWP, VERSA-LAM 1.7 2650 Header Guide (Eastern), 06/2009 r 07/21/2011, p.7, 3-1/2\" VERSA-LAM 1.7 2650 Header Sizing Tables",
             table="Garage Door and Other Roof Headers, 40 psf roof (115%) + 15 psf dead, 36'-0\" structure width, 9'-3\" clear span: 3-1/2\" x 8-5/8\" (not bolded, two trimmers); double 1-3/4\" substituted per the table note, one depth up at 9-1/4\"",
             member='2-ply 9-1/4" LVL', span=ft(9, 6), capacity_plf=1100.0, min_bearing_in=3.0,
             condition="the row carries (36'/2 + 2' overhang) x 55 psf = 1,100 plf, uniform; plies nailed 2 rows 16d @ 12\" (p.22); dry use; notes/garage_reads.md section 3")),
]

ROOMS = [
    Room(uid="BH86492KQR", tag="RM-Garage", seed=pt(ft(52), ft(15)), occupancy=Occupancy.GARAGE,
         conditioned=False, floor_finish="sealed-concrete"),
]

# 4" on 4" of stone inside the frost walls (over the door stems), against W-B-E's dimple board; -1'-9" at the
# south (door) edge, rising 1/8"/ft north.
SLABS = [
    Slab(uid="R2E8WZD7JT", tag="SL-G-FLOOR", kind="pour", assembly="GARAGE_SLAB_4_STONE4", thickness=inch(4),
         outline=(pt(inch(433), inch(56)), pt(inch(467.4375), inch(56)), pt(inch(467.4375), inch(48)),
                  pt(inch(575.4375), inch(48)), pt(inch(575.4375), inch(56)), pt(inch(587.4375), inch(56)),
                  pt(inch(587.4375), inch(48)), pt(inch(695.4375), inch(48)), pt(inch(695.4375), inch(56)),
                  pt(inch(712), inch(56)), pt(inch(712), inch(304)), pt(inch(433), inch(304))),
         top_elevation=inch(-21),
         fall=SlabFall(toward="south", rate_in_per_ft=0.125, low_edge=inch(48))),
    # The drive: 4" on 4" of stone from the door line to the street, 1/2" under the
    # thresholds and falling 1/16"/ft to the street line at -2'-0 1/16".
    Slab(uid="90T93EY6FM", tag="SL-G-DRIVE", kind="pour", assembly="WALK_PAD_4", thickness=inch(4),
         outline=(pt(inch(444), inch(-420)), pt(inch(708), inch(-420)), pt(inch(708), inch(48)),
                  pt(inch(444), inch(48))),
         top_elevation=inch(-24.0625),
         fall=SlabFall(toward="south", rate_in_per_ft=0.0625, low_edge=inch(-420))),
]

# Standard-heel trusses @24" spanning 22' N-S, ridge E-W at RF-MAIN's 8:12 so one supplier
# and one shingle serve both; the west gable dies into W-102 (step flashing up both rakes).
_HEEL = "all five truss-side nails in the heel, the supplier's drawing to show it"
_BASIS = "the order's 200 lb/heel; design uplift is the R802.11 read, 176 lb"
_DEFLECTION = ("L/240 snow", "L/180 total")

ROOFS = [
    Roof(uid="W5B1ND6P45", tag="RF-GARAGE", form=RoofForm.GABLE, pitch=Pitch(8, 12),
         bearing_refs=("W-1G-S", "W-1G-N"), assembly="GARAGE_ROOF_TRUSS", overhang=inch(12),
         edge_overhangs=(("east", inch(12)), ("west", inch(0))), ridge_direction="x",
         # The west end is a common truss on W-1G-S/-N, against W-102's board: no framed wall
         # stands under it, only the gypsum of W-1G-W/-WS, and it hands them nothing.
         gable_ends=("east",),
         eave_trim=EaveTrim(
             fascia=(FasciaBoard(material="spf", thickness=inch(1.5), depth=inch(5.5)),
                     FasciaBoard(material="aluminum-coil-prefinished", thickness=inch(0.019),
                                 depth=inch(6))),
             soffit_material="vinyl-soffit-vented", soffit_thickness=inch(0.25),
             soffit_vented=True,
             gutter=EaveGutter(material="aluminum-coil-prefinished", depth=inch(5),
                               thickness=inch(5), top_drop=inch(0.5), edges=("south", "north"),
                               slope="1/16 in/ft west on both eaves, to DS-G-SW and DS-G-NW",
                               downspout_ref=("DS-G-SW", "DS-G-NW")),
             drip_edge=EaveDripEdge(material="aluminum-coil-prefinished")),
         # RF-MAIN's heel tie and order, read the same way (the 28 ft row covers this 22' span).
         published_uplift=(
             PublishedCapacity(
                 source="Simpson Strong-Tie C-C-2024 p.288, the H/TSP table, SPF/HF half",
                 table="the truss heel tie; H2.5A, SPF/HF (SG 0.42), uplift 615 lbf at 160%",
                 member="H2.5A", capacity_lb=615.0, demand_lb=176.0, spacing=inch(24),
                 wind_speed_mph=115.0, exposure="B",
                 condition="truss heel to the double top plate, five 0.131x2-1/2in nails each side; demand is IRC R802.11 at 24in o.c., pitch >= 5:12, 115 mph Exp. B, the 28 ft row, 176 lb (rounded up, not interpolated); 15 psf dead included; overhang 12in"),
         ),
         specified_reactions=(
             SpecifiedReaction(member="*", bearing="W-1G-S", uplift_lb=200.0, connector="H2.5A", truss_species="SPF", capacity_lb=615.0, reduced_capacity_lb=260.0, design_uplift_lb=176.0, heel_condition=_HEEL, bottom_chord_dead_psf=10.0, basis=_BASIS, deflection=_DEFLECTION),
             SpecifiedReaction(member="*", bearing="W-1G-N", uplift_lb=200.0, connector="H2.5A", truss_species="SPF", capacity_lb=615.0, reduced_capacity_lb=260.0, design_uplift_lb=176.0, heel_condition=_HEEL, bottom_chord_dead_psf=10.0, basis=_BASIS, deflection=_DEFLECTION),
         )),
]

# Each eave falls west to a 3x4 leader by the house, on the pier west of D-G1 and 21" east of
# the heat pump's pad line, then a buried 4" SDR 35 pipe to its rain garden: the front one
# keeps 8" off GE-ROD-1 and over the power lateral; the back one takes DS-NE at a wye under
# its foot and runs straight north, 16" east of the pad. Tops are the trough floor (+6'-2 3/4"), read off the build.
DOWNSPOUTS = [
    Downspout(uid="RQW8EN72GG", tag="DS-G-SW", position=pt(inch(440), inch(44.7)), outlet=pt(inch(440), inch(33.5)),
              top_elevation=inch(74.725), bottom_elevation=inch(-14),
              section=(inch(4), inch(3)), material="aluminum-coil-prefinished",
              gutter_ref="RF-GARAGE", discharge_ref="RG-FRONT",
              extension=DischargeExtension(
                  path=(pt(inch(440), inch(44.7)), pt(inch(440), inch(-52)),
                        pt(inch(360), inch(-144))),
                  diameter=inch(4), material="pvc-sdr35",
                  inlet_invert=inch(-35.5), outlet_invert=inch(-39))),
    Downspout(uid="1GH6RAJS8X", tag="DS-G-NW", position=pt(inch(446), inch(315.3)), outlet=pt(inch(446), inch(326.5)),
              top_elevation=inch(74.725), bottom_elevation=inch(-14),
              section=(inch(4), inch(3)), material="aluminum-coil-prefinished",
              gutter_ref="RF-GARAGE", discharge_ref="RG-BACK",
              extension=DischargeExtension(
                  path=(pt(inch(446), inch(315.3)), pt(inch(446), inch(501))),
                  diameter=inch(4), material="pvc-sdr35",
                  inlet_invert=inch(-35.75), outlet_invert=inch(-39))),
]

# Not asked by R314/R315 (an attached garage takes no smoke alarm); the template's standard
# heat detector, interconnected with the house's alarms.
ALARMS = [
    Alarm(uid="2SBWTVH5NN", tag="AL-Garage", kind=AlarmKind.HEAT, room="RM-Garage", circuit="CKT-ALARMS"),
]

# NEC 210.11(C)(4)/210.52(G)(1): a 20 A GFCI circuit (210.8(A)(2)) and a receptacle in each
# bay under 5 1/2 ft; 210.70(A)(2)(a): six 4' shop lights (200 lx), switched at D-108.
DEVICES = [
    ElectricalDevice(uid="PEWZM3296N", tag="ED-Garage-RC1", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Garage", circuit="CKT-GARAGE",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-1G-N", face="left", distance_from_start=inch(210),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="883DE1K83A", tag="ED-Garage-RC2", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE", room="RM-Garage", circuit="CKT-GARAGE",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-1G-N", face="left", distance_from_start=inch(78),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    # The EV's 6-20R (240 V, 16 A continuous, about 3.8 kW), back to back with the range's
    # 14-50R: its 12-2 follows the range's cable from the panel, on its own circuit (625.40).
    ElectricalDevice(uid="84WEBET5RF", tag="ED-Garage-EV", kind=DeviceKind.RECEPTACLE_240, type_ref="ED-T-EV-620", room="RM-Garage", circuit="CKT-EV",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-1G-W", face="left", distance_from_start=inch(40),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="MP925VNEZB", tag="ED-Garage-LT1", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-SHOP4", position=pt(inch(500), inch(180)),
                     room="RM-Garage", circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW3",),
                     mount=Mount(kind=MountKind.CEILING), rotation=deg(90)),
    ElectricalDevice(uid="M51ZA9W2HX", tag="ED-Garage-LT2", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-SHOP4", position=pt(inch(500), inch(276)),
                     room="RM-Garage", circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW3",),
                     mount=Mount(kind=MountKind.CEILING), rotation=deg(90)),
    ElectricalDevice(uid="1AYXAY1J1G", tag="ED-Garage-LT3", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-SHOP4", position=pt(inch(578), inch(96)),
                     room="RM-Garage", circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW3",),
                     mount=Mount(kind=MountKind.CEILING), rotation=deg(90)),
    ElectricalDevice(uid="NJTAET8WFK", tag="ED-Garage-LT4", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-SHOP4", position=pt(inch(585), inch(228)),
                     room="RM-Garage", circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW3",),
                     mount=Mount(kind=MountKind.CEILING), rotation=deg(90)),
    ElectricalDevice(uid="KJXVQKK76P", tag="ED-Garage-LT5", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-SHOP4", position=pt(inch(642), inch(180)),
                     room="RM-Garage", circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW3",),
                     mount=Mount(kind=MountKind.CEILING), rotation=deg(90)),
    ElectricalDevice(uid="NKEDKG39RR", tag="ED-Garage-LT6", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-SHOP4", position=pt(inch(642), inch(276)),
                     room="RM-Garage", circuit="CKT-LIGHTS", controlled_by=("ED-Kitchen-SW3",),
                     mount=Mount(kind=MountKind.CEILING), rotation=deg(90)),
]
