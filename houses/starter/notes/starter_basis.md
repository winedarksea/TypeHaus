# Starter house — hand-worked basis (decision 167, two-storey family box)

The numbers the model reads, worked by hand. Code and maker reads are in `p0_reads.md`;
`cape_basis.md` keeps only the retired Cape's §3 oracle. Re-work a section when you change
what it reads.

## 1. Stairs
<!-- structure lane -->
Both flights are the Cape's, unchanged in plan; only the upper landing moved with the deck.

| Flight | Rise | Risers | Riser | Treads | Going | Headroom (model) |
|---|---|---|---|---|---|---|
| ST-BSMT (slab to main) | 106.25" | 14 | 7.59" | 13 | 10" | 8.01' under ST-MAIN |
| ST-MAIN (main to upper) | 110.38" (9'-1 3/4" + finish) | 15 | 7.36" (7.11" top) | 14 | 10" | 7.47' under FS-UPPER |

R311.7.5.1: 7 3/4" max, end risers within 3/8" of typical (0.25" here). R311.7.2: 6'-8".
FO-UP-STAIR bears on W-140/-140M/-140E and the bearing line W-111..W-113.

## 2. Rooms, areas and windows (R303, R304, R305, R310)
<!-- structure lane -->
**Areas and light** (R304.1 70 sf; R303.1 glazing 8%, openable 4%):

| Room | Floor sf | Glazing sf (needs) | Openable sf (needs) |
|---|---|---|---|
| Main (living) | 131 | 18.0 (10.5) | 9.0 (5.2) |
| Flex (bedroom) | 131 | 18.0 (10.5) | 9.0 (5.2) |
| Kitchen + dining | 397 | 27.0 (31.8, Exc. 2) | 13.5 (15.9, Exc. 1) |
| Child S / Child N | 117 | 19.0 (9.4) | 9.5 (4.7) |
| Study | 73 | 9.0 (5.8) | 4.5 (2.9) |
| Primary | 199 | 24.75 (15.9) | 9.0 (8.0) |

**Ceilings (R305, 7'-0").** Main rooms clear 7'-11 7/8" under FS-UPPER (8'-0 1/2" where
the deck has no soffit); upper rooms 8'-1 3/8" over the datum: plate 97 7/8" less 1/2" board.

**Windows on the stud module** (`structural.window_framing_module`, 16" from the segment's
start node): bearing walls take WT-2748 (27" RO) at 16k - 13.5; the nonbearing gables take
WT-3048 (30" RO, R602.7.4 flat header) at 16k - 15, except the fixed 27" WIN-208
above the primary headboard at 16k - 13.5. The south walls (W-101W/W-101/W-101E and
W-201x) are `HOUSE_WALL_2X6_ISS_VINYL_S`, whose grid runs from the layout line (x=0), so D-101
(centre 18'-0" = a bay centre) and the windows mirrored about it (WIN-101/WIN-109 at 5'-4"/30'-8",
WIN-110/WIN-105 at 13'-4"/22'-8", and WIN-201/203/206/207 above them) all land on stud lines.
The west gable mirrors about its centre: WIN-102/202 and WIN-103/205 stack at 6'-8" and
19'-4". A 26' wall has no 16" grid symmetric from both ends, so W-104S/W-204S lay out from the
line's south-corner origin (`_S`) and W-104/W-204 from N-4/N-204: both pairs land on stud lines.
WIN-110 (WT-2748-T, WIN-105's size and 32" sill) is 23" off the door's RO, so it is tempered (R308.4.2);
its lower foot of glass stands behind the washer and dryer, whose receptacles sit at 18" under the sill.

> ⚠ **Open: escape windows against the chosen maker.** The R310 passes above rest on a generic
> casement. The house's window is Andersen 100 Series, whose guide (9045491, p.21 table and p.88
> formulas) gives net clear openings of **21 11/16" x 41 13/16" (6.30 sf) for WT-3048, which passes**;
> **14.4" x 41.8" (4.2 sf) for WT-2748** (18.7" wide on the widest hinge, still under 20"); and
> **17.4" x 29.8" (3.6 sf) for WT-3036**. R310.2.1 wants 20" x 24" and 5.7 sf, 5.0 at grade.
> So the flex room (WIN-103, WIN-104), the primary (WIN-206, WIN-207) and the basement
> (WIN-B-EGRESS) need a larger casement or another maker; both child rooms pass on WIN-202/205.
> Only WT-3048's figures are authored until the owner picks.

**The north elevation** shares one glass centre per storey. Main: 64", set by
the 36" counter and 4" splash under WIN-108 (sill 40"), so WIN-104 sits at 40" too (R310: <= 44").
Upper: 60", WIN-204 at 36" and WIN-210 at 42". WIN-204 stacks on WIN-104 at x = 8'-8" (decision
180: 32" in from 6'-0", same stud module), but WIN-108 stands at 25'-10", 18" short of its mirror about the 18'-0" centre: one stud
module west, so the range hood's cap clears it by 3' (section 20). WIN-210 sits off the grid to keep
its sash over the towel niche. W-103K starts at N-N0 (x = 31'-2") so its studs run on W-203K's grid. Baths 1 and 2 have no
window: their only outside wall is the shower's or tub's, and the ERV extracts from both (R303.3 Exc.).
Every bedroom and the flex room has an
R310 casement; the dormer's WT-2024-FIX pair lights the attic only and is no room's daylight.

**Shade (P1 3).** 24" eave, soffit ~17'-3" over the main deck, upper glass 11'-1 3/4"..15'-1 3/4".
June 21 noon, altitude 90 - 45.0 + 23.4 = 68.5 deg: shadow drop 24 x tan 68.5 = 61", line at
~12'-2", so ~3/4 of the upper south glass is shaded and the main storey not at all. Sept 22,
45 deg: drop 24", line at ~15'-3", above every head: no shade. The west child-room gable units
(WIN-202, WIN-205) have only a 12" rake: afternoon sun is answered by SHGC 0.28 and blinds.

**Review scenes (P1 2).**
- *Boots and the washer.* D-101 is centred (x 18'-0") and swings in hinged east; the pair stands
  west of it on the front wall under WIN-110 and faces north, so an open washer door leaves ~4' of
  the 7'-9" Entry clear. The bench (east wall, W-125) is north of the door leaf's sweep and the
  entry switches sit on that wall past the leaf's end.
- *Stair and fridge.* The fridge stands on the east wall (x 34'); ST-MAIN's foot lands at x
  ~26'-2" facing the kitchen, ~5' clear of the open door.
- *Shower and WC.* Three baths; Bath 2's tub and Bath 3's shower drain to the W-131/W-255 chase,
  and Bath 1 on the main floor serves the flex room.
- *Primary suite (decision 180, plans/starter-primary-bath.pdf A2).* The bath and the WIC each
  open off the bedroom. Bath 3 (71 sf) has a 60 x 32 curtain shower in the NE corner, the WC on
  the wet wall, the towel niche under WIN-210 (no library open shelf fits 24 x 14, so it stays
  empty in the model) and a 61" vanity on W-224E, 12" short of D-207. The 18" jog in the divider
  makes room for D-207 beside the fixed stair. D-208 opens into the 68 sf WIC. W-253 stays on
  y=14' so the two floor registers clear BM-FLUSH at y=13'. The king stands on the east wall
  under WIN-208, a fixed 27 x 36 at a 48" sill; the south pair stays operable.
- *Vanities.* Baths 1 and 2: IKEA HAVBÄCK 30 on an ORRSJÖN 31 (996.299.59), wall-hung, rim
  36", centred y = 217 between the south wall face (200 1/4) and the WC's 15" line (235). The
  ORRSJÖN 31 is drilled 8" widespread (IKEA US 706.054.40), so the faucet is an 8" widespread,
  not catlin's single-hole Moen. The cabinet hangs on its rail: 3/4" plywood 8" to 34" in
  both bays behind it. Bath 3: a 60 x 21 x 33 1/2 drawer base (Glacier Bay Canfield
  HASSR60D4Y) under a 61 x 22 engineered-marble top (A&A CALANOVA6122SB), rim 34 1/4", flush
  to W-255's face and 12" short of D-207. Every top bills a placeholder 8" widespread chrome
  faucet (`PROD-FAUCET-8WS-CHROME`); the model is not selected. Both Home Depot pages refuse automated reads: before ordering,
  confirm the base's doors are centred, the top's bowl position, drilling and backsplash.
  Fallback base: a 30" sink base between two 15" drawer bases.
- *Bath lights and mirrors.* Each bath keeps its wet can over the shower and adds a Hinkley
  Karlie (chrome, 2-light over the 31" tops, 3-light over the 61") on the bath switch, over a
  plain mirror (24 x 30, 48 x 30) on a cleat. 3/4" plywood fills each stud bay behind the
  glass that no pipe or duct holds: both bays in Baths 1 and 2, the two either side of the
  278 stud in Bath 3, where the ERV stack fills the bay east of 294, so the cleat's two screws
  (14" off centre) take the 294 stud and the west band. The GFCI is Leviton's
  GFNL2 with a dusk guide light. In Baths 1 and 2 the light and band sit in front of the 3"
  stack at y = 218: 1" behind the stud face, so the band is plywood and the Karlie takes a
  shallow (pancake) box.
- *Bath specifications the model does not carry.* Acrylic shower pan and one-piece or panel
  walls, no grout; a hand shower on a slide bar; satin moisture-resistant paint; a
  smooth-sided toilet if the premium is small; ask whether the Broan ERV's wall control can
  boost on humidity.
- *Sleeping child and noise.* Child N sits over the flex room, not the kitchen; the dishwasher
  is under the baths; the blower is in the basement. Bedroom-to-noisy walls are batt (§13).

**The east-door mudroom alternative (P1 5).** Moving the laundry and bench to the kitchen's NE
corner beside D-108 frees the south Entry for a coat closet, but puts the washer on the kitchen
wall (no wet-wall reuse: the W-131 chase is 13' west) and the boots in the dining traffic. The
south-centre Entry keeps the pair on W-125's plumbing wall and the front door's landing; kept.

## 3. Roof, attic and trusses (R802, R806, R807, heel)
<!-- structure lane -->
- **Trusses:** 2x4 SPF raised-heel, 8:12, clear span 26' between W-20x/W-203x, 24" o.c., 24"
  eaves, 12" rakes on outlookers; the gables are gable-end trusses over flat-topped walls.
- **Heel 15.5":** R-49 over the plate with the R806.3 1" baffle space; R-60 (17.3" blown
  cellulose) in the field. MN footnote j asks a 6" minimum heel.
- **Uplift (R802.11):** 115 mph, Exp. B, >= 5:12, 24" o.c. The engine reads the 28' row
  without interpolating: 176 lb (158 at 24', 176 at 28'). H2.5A SPF 615 lb, three-nail
  reduced row 260 lb, so the heel closes whatever the nailing. The order specifies 200 lb a
  heel at every bearing, BCDL 10 psf, L/240 snow, L/180 total (`structural.truss_reactions`);
  the supplier's reaction schedule stays an UNKNOWN by design.
- **Venting (R806.2):** 983 sf of attic. 1/150 = 944 in2 NFA. With the garage, 1,493 sf needs
  1,434 in2 and 2,773 in2 is provided.
  The 1/300 reduction would also be met: the Class II primer ceiling, with 40-50% high.
  The ridge credits 18 in2/LF over the **slot** (decision 175), not the ridge: RF-MAIN 35.0 LF
  (630 in2), RF-GARAGE 22.9 LF (412 in2), RF-DM-S 4.6 LF (83 in2).
- **Ridge (decision 175):** Cobra Snow Country Advanced under OC ProEdge caps, one vent and one
  cap run per roof. The slot is 7/8" a side off the ridge line (1 5/8" over RF-DM-S's ridge
  board), stops 6" inside an end wall (18" from a rake edge) and 12" from a roof the ridge dies into;
  the vent runs the whole ridge, or 6" short of that roof, and the caps run end to end. Makers' numbers:
  `sources_makers.md`, Roofing 2. The slot is cut from the full sheets, so sheet counts hold.
- **Condensation:** the monthly Glaser gate stops at the fill's top (a vented attic). The
  worst month is December, 74% RH at the fill.
- **Access (R807.1, decision 169):** AA-UPPER-HALL, a 22 1/2" x 30 1/2" gasketed hatch
  between trusses 006 and 007 in the upper-hall ceiling (Battic Door E-Z Hatch), 54" of
  headroom over it. R402.2.4 asks the lid be "equivalent to the insulation on the
  surrounding surfaces": R-60 here, so the R-80 version, not the R-50 retail kit. Its 12"
  frame is the loose-fill dam; a 6" plywood collar on it clears 17.3" of cellulose (unbilled).

## 4. Overframed dormer
<!-- structure lane -->
DM-S (decision 168) is centred on the house and on D-101 (x = 18'): cold 2x4 cheeks W-DM-W/E at
x = 15'-6" and 20'-6" stand on RF-MAIN's deck (`base_elevation` 239.5", plates 48" up at 287.5"),
raking on it, and die into it at y = 89"; the front wall W-DM-F/FE, 2' up the slope, bases at
241.98" under its high edge. RF-DM-S is 9:12 2x6 rafters @16" on a ridge board, 12" overhang,
uplift 70 lb (R802.11 16" o.c., 7' span) on H2.5A.
- **Ridge.** RF-DM-S's deck ridge is 316.24" against RF-MAIN's 327.12": 10.9" under it, so the
  dormer dies into the south plane ~16" short of the main ridge (its vent stops 6" short of
  that plane, its slot 12" short) and its vent runs unbroken
  (`integrity.dormer` FAILs a dormer ridge at or over its host's). The earlier 12:12 dormer on
  60" cheeks stood 18" over the main ridge.
- **Pitch.** 9:12, not RF-MAIN's 8:12: the end rafter under the rake outlookers is dropped 3.5",
  leaving 3.11" of plumb depth at 8:12, so its 1.5" birdsmouth on the cheek plate passed
  R802.7.1's quarter-depth limit. At 9:12 it holds.
- **Windows.** WT-2024-FIX: 12" sill + 24" + 2x6 header + plates = 44.5" against the 45.5"
  from the front base to the cheek plate. They light the attic only.

The trusses under it run unbroken; the deck takes only a vent cut between two chords and the
shingles take the hole. Its load is a row on the truss order (S-001). It is an attic dormer,
outside the envelope: cold walls and roof, no insulation, no lining.

## 5. Foundation, sub-slab and footings (R403.1, R402.2)
<!-- structure lane -->
- **Strip footings** stay 20" x 8" against R403.1(1)'s 19" x 6" for a two-storey house on a
  basement (50 psf snow, 1,500 psf soil, 26' wide; footnote b). FT-B-STR-N is 20" x 9".
- **The girder footing FT-B-STR-S** is engineered (`girder_footing/FT-B-STR-S`) and governs
  on average bearing pressure, d/c 0.71. It was 0.96 under the Cape's ridge posts. The
  trusses clear-span, so only FS-MAIN and FS-UPPER and the walls on the line reach it.
  It stays 40" x 18". A 32" x 14" strip passes the average (46.1 k over 37.4 sf, 1,232 psf,
  0.82), but both beams land on its ends: worked as an elastic strip on springs of 50-200 pci
  (assumed), its west end reads 1,360-1,710 psf against 1,500; 40" x 18" reads 1,105-1,270. The two
  ends also bend the strip lengthwise: 270-360 psi of tension in 14" of plain concrete, 150-170
  in 18" (2" off the depth for the soil face). **Nothing grades that bending**, and the footing
  carries no bars; it was so before this change too.
- **Two mixes, on purpose** (Minn. R. 1309.0402, Table R402.2, severe weathering). Footings take
  the table's 5,000 psi (footnotes g, h). The basement walls (FW1) take its row for walls exposed to the
  weather, 3,000 psi with 5-7% air (footnote d). The garage's frost walls stand in road salt, so they
  share the garage slab's 5,000 psi salted-exterior mix.
- **Basement wall steel** (MN IRC R404.1.3.2). Verticals #6 @ 43" from Table R404.1.2(8), with no
  more than 1 1/4" of cover to the inside face (R404.1.3.3.7.2), so 1 1/4" is what is drawn; it clears the
  3/4" least for a face not exposed to weather (R404.1.3.3.7.4). Horizontals from Table R404.1.2(1) for a wall 8'
  or less: one #4 within 12" of the top and one near mid-height. Laps follow Table R608.5.4(1)
  (R404.1.3.3.7.5); its lengths were not read here, so the lap stays open on the foundation sheet.
- **Slabs** carry no steel: 4" on 4" of stone, plain by choice.
- **Frost:** every base is at least 42" under the lowest adjacent grade.
- **Sub-slab:** SLAB_4_XPS2_POLY10_STONE4. It is 2" XPS Type IV (25 psi, R-10) under the
  10 mil retarder, on 4" of #57 stone. Code does not require it at 81" below grade: it is an
  owner pick.
- **Datum option A:** the slab top is unchanged; the board stops at the footing's inner face,
  leaving a 6" uninsulated lip, so no concrete moves.

### The centre line (decision 178)

W-B-STR-S runs full height and carries FS-MAIN's joists between two LVLs set **flush** in the
joist depth. Their ends lap it 5 1/2"; their outer ends sit 5" on the end pours' 1 1/2" treated
sills (pour top -13 3/8", soffit -11 7/8"), 3" in from the outer face. Soffit: 7'-9 1/2" over the
slab. `structural.floor_beam_span` is this table's check; the rows are Weyerhaeuser TJ-9000
(July 2026) pp. 8-9, 2.0E Microllam, 100% duration, at the next tabulated span.

| Beam | Span c-c | Total / live (plf) | Row, total / live | End shear / 3,950 lb a ply |
|---|---|---|---|---|
| BM-MAIN-W, 3-ply 11 7/8" | 11.10' | 1,415 / 1,040 | 12': 1,469 / 1,137 | 7,860 / 11,850 lb |
| BM-MAIN-E, 2-ply | 10.41' | 791 / 629 | 12': 979 / 758 | 7,372 / 7,900 lb |
| BM-FLUSH, 2-ply | 9.76' | 650 / 520 | 10': 1,415 / 1,257 | 3,199 / 7,900 lb |

- **West, by hand.** 13' of each floor at 50 psf is 650 + 650; W-110 60 and W-230W/W-230 ~54:
  1,414 plf. Shear 1,414 x 11.10/2 = 7,850 lb. The check takes 40 psf live upstairs; at R301.5's
  30 psf for sleeping rooms it is 1,284 / 910.
- **East, by hand.** FS-MAIN alone, 650 plf, over the whole span. The first 1.06' also carries
  W-113, W-215, the stair's ledger and FS-UPPER, 855 plf; BM-FLUSH's 3,387 lb lands 0.80' out.
  Shear at the wall: 3,383 + 862 + 3,127 = 7,372 lb (0.93, what governs it). Far reaction
  3,689 lb, so M = 3,689^2 / (2 x 650) = 10,470 ft-lb, or 773 plf uniform; its deflection reads 791.
- **End bearing**, 425 psi across the plate's grain (the reaction includes the load over the lap):

  | End | Reaction | Needs / has |
  |---|---|---|
  | BM-MAIN-W, either end | 8,155 lb | 3.7" / 5.0" |
  | BM-MAIN-E on W-B-STR-S | 7,717 lb | 5.2" / 5.5" |
  | BM-MAIN-E on W-B-E | 3,823 lb | 2.6" / 5.0" |
  | BM-FLUSH on W-113, W-102 | 3,387, 3,266 lb | 2.3" / 6.4", 2.2" / 3.5" |

- **Studs.** Three under each end that lands on a stud wall (`stud-load-*`).
- **Ply nailing (TJ-9000 p. 28).** Each face hangs 6 1/2' x 50 = 325 plf. A 3-ply beam's 2-row
  pattern of 10d (0.131 x 3") at 12" allows 280, so BM-MAIN-W takes **3 rows from both faces**
  (420). Two plies at 2 rows allow 370. A hanger's 3" nails stop in the second ply; the ply
  nailing carries the rest. The IUS hanger's own load is not graded.
- **Protection.** The LVL ends stand on treated sill, never on the pour (TJ-9000 p. 24, L4).
- **Wall tops (Minn. R. 1309.0404).** W-B-S and W-B-N push 400 plf at the top, 533 lb a joist, and
  the A35Zs hand it to the joists as before. The joists now stop at the flush beams, so the two
  opposite thrusts meet through the LVL in compression: keep the joists in line across the beam
  and cut tight to it. The check grades the tie at the wall, not this butt.

## 6. Bracing (R602.10)
<!-- structure lane -->
Method WSP intermittent: ZIP-R is listed for WSP only, never CS-WSP (HUB 3021). Every full
pier between openings is a panel (`plan/braced_walls.py`); the two lone 44 1/2" corner piers
on W-101E/W-201E are under R602.10.5's 48" and are not counted. Engine reads (it takes the
next spacing row up: 30' for the 26' lines, 40' for the 36' lines):

| Line | Main req / provided (ft) | Upper req / provided (ft) |
|---|---|---|
| S (W-101) | 9.97 / 19.04 | 5.22 / 19.04 |
| N (W-103) | 9.97 / 29.96 | 5.22 / 30.04 |
| E (W-102) | 12.82 / 22.81 | 6.65 / 23.50 |
| W (W-104) | 12.82 / 21.50 | 6.65 / 21.00 |

Factors: Exp B x1.00, eave-to-ridge x1.00 (10 ft row, roof plus 1 floor), 9 ft storey x0.95,
two lines x1.00. Item 8 (unblocked joint) is not taken because the 9 ft ZIP-R's horizontal
joint lands on the sole plate. The hand read (p0_reads §13, uninterpolated 26'/36'
spacing) is 8.8 / 11.7 main and 4.4 / 6.0 upper on the 0.85 eave-to-ridge row; the engine
reads the 10 ft row (x1.00), so its demand is higher, and every line still passes by 1.5x+.

## 7. Conditioned floor area and ventilation (R403.5)
<!-- air lane -->
- CFA as the engine reads it (to the structural face, basement in, stair wells out): 936 + 912 +
  910 = **2,758 sf**. Bedrooms 3 + flex = 4. Total = 0.02 x 2,758 + 15 x 5 = 55.2 + 75 =
  **130.2 cfm**; continuous 65 cfm (MN 1322 R403.5.2, p0_reads §5).
- Unit: **Broan B160E75RT**, 140 cfm at 0.2" and 133 at 0.4" (the B130E65 gives 119 at 0.4", short).
  `ventilation_cfm=133` is the 0.4" row, so the rating holds at the house budget.
- Supply: a 6" riser into `EQ-B-ERV-MAN-SUP` (library 6-port box, 4" collars), then home-run
  radials: flex 4" 26, child N 3" 27, child S 3" 27, study 3" 26, primary 4" 27 cfm (one spare
  collar). The 3" round climbs a 2x4 stud bay, so no chase. Engine: worst path DU-B-ERV-STUDY at
  0.210" w.g. (study 0.136", terminal 7 Pa, manifold 2.3 Pa, OA 0.021"); **139.7 cfm delivered**
  off the fan curve. Every radial is inside its DUCT-T-GALV row's cfm cap.
- Extract is trunk and branch, which the engine does not grade (`erv_static_budget` reads only a
  manifold's radials). Worked by hand on a 6" galvanized trunk, friction off a ductulator, elbows at
  C = 0.4: laundry 26 to kitchen tap (15 ft, 133 fpm) 0.001"; +kitchen 52 (7 ft) 0.002"; +Bath 3
  79 (13.5 ft, 403 fpm) 0.007"; +Bath 1 106 (2.4 ft) 0.002"; +Bath 2 133 to the unit (7 ft, 677
  fpm) 0.010". Elbows about 0.029", converging tees about 0.01", the 4 x 10 grille about 0.03":
  **about 0.09"**. The EA leg (19 ft, 2 elbows, hood) adds about 0.08", so the exhaust side totals
  **about 0.17"**, under the supply side's 0.21". The fan is balanced at the supply side's point.
- Stale air comes from Bath 1, 2 and 3 and the laundry (in the entry) at 26-27 cfm each, plus the kitchen
  floor pickup 13' from the range (`ventilation_distribution` wants a stale terminal there).

## 8. Makeup air (1346.0501)
<!-- air lane -->
- Table 501.4.1 column A (sealed-combustion furnace, HPWH, no atmospheric appliance): infiltration
  credit 0.15 x 2,758 = 414 cfm. Exhaust = 0.8 x the largest (the hood); the dryer is a ventless
  heat pump (`APPL-DRYER-HP`, condensate to the washer's standpipe), so it exhausts nothing.
- Hood **BKSH130**: maker range 250/300 cfm (p0_reads §10, taken at 300). 240 < 414, so **no makeup
  is required**. The threshold hood is 414/0.8 = 517 cfm. The ERV is balanced, and bath extract
  rides the ERV, so it adds nothing.
- The hood discharges straight back through W-103K (rear 3 1/4 x 10 outlet, 18" of duct to the
  cap at 56.5"). The dryer takes no duct, cap or makeup path (M1502.1 exempts a ventless one).

## 9. Ducts, returns and exhaust terminations
<!-- air lane -->
- **Supply** (16 x 8 trunk at 82"; the crossings at 76-79.6" clear the flush centre beams by a
  foot): every conditioned room has a
  register; the baths take ERV extract only. No duct is in the vented attic or in the x=20'-6" wet
  wall. Child N/S and study rise as 3 1/4 x 10 stacks in W-120/W-210 and W-123/W-211N bays.
- **Stack walls:** W-120, W-120N and W-123 are 2x6, so each stack leaves 1 1/8" of plate a side
  (a 2x4 left 1/8"). The walls over them stay 2x4: only their bottom plates are cut, and those
  are nailed to the deck. `advisory.plate_remnant` asks 3/4" of top plate on one side, a house
  practice; Bath 2's 3" extract in W-143 (2x4) leaves 1/4" and stays an open advisory.
- **Primary riser (chase):** no stacked wall lines up from the basement to the primary. So it
  takes one 2x2-framed corner chase, `SF-M-PRI-CHASE`, between D-108 and the fridge on W-102 (x 33'-6" to
  35'-5", y 17'-5" to 18'-5"). It carries the 6" furnace supply and the 4" ERV feed, through
  `FO-M-PRI-CHASE`, which is fireblocked at FS-MAIN. They turn south in FS-UPPER's 400-416
  (supply) and 416-432 (ERV) bays, under the WIC, to floor registers in the 12" strip between
  BM-FLUSH (y=13') and W-253 (y=14'), so there is no hole in the upper deck. Both lie long side
  along x: the 4 x 10 at (408, 161 3/4); the ERV a 4 x 4 on a 4" round boot at (420, 161 3/4),
  since a 10" boot in the 416-432 bay would cross joist 416. The supply runs north to the
  chase and back south over the beam: 361" for a 154" straight line, 2.34x, under the default 2.5.
- **Returns:** the living room has a 12 x 14 drop (450 cfm) and a 14 x 8 connector into the head
  of a 16 x 8 trunk on x=11'-4". That trunk takes the CHS/study wall-stack collars on its top
  face, then runs east and north into `EQ-B-RET-BOX`. Child N (70) and the flex room (80) share a
  10 x 6 that taps the connector's north side. The kitchen, gallery, hall and main room are open to
  the stair. The trunk goes round PR-B-WATER-SVC's riser (x=10', y=1'-2") and stays out of
  plumbing's FS-MAIN/FS-UPPER 240-256 bays.
- **Primary transfer** (137 cfm: 110 furnace + 27 ERV): two offset pairs on W-215, each high in the
  primary and low in the hall in one stud bay (262-278 and 246-262). A 10 x 8 stamped grille is
  about 56 in2 free; the 2x4 bay is 50.75 in2; in series, A_eff = 1/sqrt(2/56^2 + 1/50.75^2) =
  31.2 in2 a pair. With the 16 in2 undercut, A = 78.4 in2. On the check's orifice (1.07 cfm per
  in2 per root Pa), dp = (137/(1.07 x 78.4))^2 = **2.7 Pa <= 3**. `door_transfer_air` stays
  UNKNOWN: it does not rate a transfer grille, and it does not solve the WIC chain.
- **Other rooms**, graded by the engine: entry 2.0 Pa; flex 2.3; study 2.6; children 2.5; baths
  2.5-2.8 Pa in.
- **Terminations:**
  - The ERV intake is on W-103 at x=12'-8", 41" over grade (>= 36" snow).
  - The ERV discharge is on the north rim at x=2'. That is 10'-8" from the intake, so >= 10 ft
    (M1504.3, IMC 501.3.1).
  - The range cap is on W-102; the dryer is ventless.
  - Every hood sits on a derived lap block.
  - The EA runs low along W-B-N on SMACNA Fig. 4-8 wall bands.

## 10. DWV, DFU, vent stack and radon (UPC, 1303.2402)
<!-- plumbing lane -->
DFU (UPC Table 702.1, each fixture counted on its own, no bath-group discount):

| Branch | Fixtures | DFU |
|---|---|---|
| Bath 1 (main) | WC 3 + shower 2 + lav 1 | 6 |
| Bath 2 (upper) | WC 3 + tub 2 + lav 1 | 6 |
| Bath 3 (upper) | WC 3 + shower 2 + lav 1 | 6 |
| Kitchen | sink 2 + DW 2 (through the sink's tailpiece) | 4 |
| Laundry | washer standpipe 3 | 3 |
| **Building drain** | | **25** |

- **Collectors.** Two 3" collectors, upper 12 DFU and main 10, run in the 240-256 bay under
  W-131/W-255. They sit in the bay, not under the joists, because the basement ceiling
  carries the ducts. 3" horizontal allows 35 DFU (Table 703.2).
- **Stack.** One 3" soil stack at (246, 218) carries 22 DFU; 3" vertical allows 48. Its foot
  is a 6" long-sweep heel under the slab.
- **Building drain.** 4" to the south sewer exit under FT-B-S, sleeved (SP-B-SEWER-EXIT);
  180 DFU allowed at 1/4"/ft.
- **Slope.** Every drain falls at least 0.33"/ft: UPC 708.1's 1/4" plus the house's 1/16" margin
  (`mep.drain_slope_margin`).
- **Rough-ins.** Each WC flange is 12" off its finished wall. No tub, shower or lav is picked,
  so their drains take the usual place the library's port gives (Bath 2's tub drains at its
  right end, 8 1/4" off the east wall, after `assets/sterling-71370126-spec.pdf` p.2, where it is
  off the studs; the lavs' 20" outlet has no source). The enlarged plans mark each `*`, to confirm.
- **Arms.** WC arms are 3", the tub and shower arms 2" (the tub must be 2" for
  `mep.pipe_sizing`), lavs 1 1/2". Every arm is well inside Table 1002.2's lengths.
- **Kitchen sink.** It drops through the cabinet floor at (252, 253), 11" from its drain point, so the
  drain reaches within the 12" `fixture_drain_reach` allows. Its vent leaves the tee at 45°
  into W-131.
- **Baths 1 and 2 (decision 180).** The HAVBÄCK's RÄNNILEN trap sits under the bowl at
  y = 217; its arm runs behind the drawers at about 20" to the in-wall vent tee and drop at
  y = 226, clear of the stack at y = 218 (13" arm). The vent rises to 44 1/2" (8 1/2" over
  the rim) and runs level under the mirror band: Bath 1's north onto the WC vent at y = 250,
  Bath 2's to y = 238 and on up to the header. Supply stubs rise to 24".
- **Bath 3.** The shower's end drain is at (291, 290.75), 11 1/4" off its end wall, in the 288-304 bay; its arm crosses
  joists 288, 272 and 256 to land at y=286 with its vent. The WC drains at y=255. The 61"
  vanity copies the kitchen sink, but the wall under W-224E carries the stair-well header, so
  the drain cannot drop in the wall: the arm runs 5" from the bowl to a tee at (280, 203) at
  the cabinet back, drops through the cabinet floor into the 272-288 bay, runs north to
  y = 230 and west through joists 272 and 256 onto the collector. Its vent rises in W-224E at
  x = 280 to 42" (7 3/4" over the 34 1/4" rim), turns west under the mirror bands to
  x = 254, west of the glass, then rises through the plates onto VR-STACK just over the
  ceiling (VR-RADON fills W-255's south end; the ERV extract stack fills the 294-310 bay). Its `wall_ref` is W-255, the wet wall its
  drain and vent land on.
- **Laundry drain.** The washer takes a 2" standpipe (UPC 804.1: 24" over its trap) in a
  recessed box in W-101. The drain drops through the slab and runs east under it onto the
  building drain (PR-M-WASH-DRAIN).
- **Cleanouts.**
  - CO-B-SEWER is a two-way fitting at the sewer connection. It also stands in for the
    building drain's upper terminal (707.4 ex. 4; the run is tagged `*MAIN-DRAIN` for that
    reason).
  - CO-M-KITCHEN is in the sink base (MN keeps kitchen lines above the lowest floor).
  - CO-M-WASH is the washer arm's upper terminal, reached through the box's wall panel.
- **Vents.**
  - Every vent rises plumb to 6" over its fixture's rim (a shower's is its 7' body top),
    then runs level as a 2" header under W-255's plates.
  - The header ends on VR-STACK: 3" through the north slope (MN 4714.0906's 3" minimum).
  - The washer is 3 DFU and far from the stack, so it has its own 1 1/2" vent, VR-LAUNDRY.
    It rises in W-101/W-201's 176-192 bay (between WIN-110/WIN-203 and the door) through
    FO-UP-LAUNDRY-VENT (a 1.9" pipe cannot clear the bearing block's flange; the opening cuts
    joist 176 and its header replaces the block), jogs west over the chords to x=148, clear of
    the dormer, and is increased to 3" in the attic. That is cheaper than a 20' horizontal back to the header.
- **Radon (1303.2402).**
  - The pit is SM-RADON: sealed, 18", on the north wall between the stair well's LVL
    trimmers, on FB-B-N's tile.
  - The pump carries the tile water out through the north rim. It has a battery backup and
    no gravity overflow.
  - The 3" riser VR-RADON goes from the lid into FS-MAIN's 193-207 bay, then diagonally
    through three I-joist webs (mid-web, over the water lines) to W-131's south bay. It
    then runs plumb in 2x6 W-131/W-255 into the attic, with a fireblocked FO at each deck,
    and out the roof.
  - Its 3' attic leg is clear of VR-STACK's 24" circle (subp. 5.D).
  - ED-RADON-FAN-JB stands on the chords 16" east of it (subp. 6). CKT-RADON is the
    electrical lane's.
  - Choice: the pit sits inside the trimmers, so no LVL is bored. An LVL bore has no chart
    in the engine.

## 11. Water supply and the HPWH (condensate, 4714.0814)
<!-- plumbing lane -->
- **Service.** 1" PEX at 5' cover through W-B-S, 17' west of the sewer (UPC 609.2 keeps
  them apart). It has a 1" full-port main shutoff 4' up. The meter and backflow device are
  the utility's.
- **Trunks.** A 1" cold and a 3/4" hot trunk, the hot in R-3.1 sleeve (R403.4.2), run IN
  FS-MAIN's bays (cold 9 1/2" and hot 7 1/2" under the deck) through mid-web holes.
  - They dip exposed under the stair well's LVL trimmers instead of boring them; the
    basement declares its services exposed.
  - They then run as two lines either side of the wet wall.
  - The upper floor is fed by a 3/4" riser pair in W-131's 294-306 bay.
  - Bath 3's pair runs south in the 256-272 bay to y=206; the shower supplies rise in W-256,
    the WC stop in W-255 and the vanity stubs in its base at x 276/284 (hot on the left).
  - There are 1/2" stubs to 19 fixture connections, with a stop at each (606.5).
- **Insulation.** The kitchen sink's and DW's 1/2" hot lines are insulated R-3
  (`mep.pipe_insulation`).
- **Washer.** Lines rise at y = 5" on W-101's room side, clear of the freeze plane
  (`supply_freeze_exposure`). It has a box valve pair and hammer arrestors (609.10), as the
  DW does.
- **Hose bibs.** Woodford 19 frost-free (603.5.7 vacuum breaker) on W-104S (west) and W-102
  (east, clear of D-108).
  - These walls run parallel to the joists, so each barrel lies in a bay with a 2x6 rim
    block.
  - Each has a ball-valve stop behind a ceiling panel.
- **HPWH (EQ-B-WH, ProPH65).**
  - Copper connections: PR-B-CW-WH and PR-B-HW-WH, bonded at BC-WATER (604.13).
  - The T&P discharge, PR-B-WH-TPR, is the AIR lane's.
  - The water heater takes no gas: the PR-B-GAS-WH branch is gone. The gas main serves only
    the furnace, a 3/4" main then a 1/2" drop. The meter is at x = 250 (clear of the stoop).
- **Condensate (MN 4714.0814 indirect waste).**
  - 3/4" PVC runs from the heater to a slab condensate pump (VCMA-15ULS class, on the
    heater's receptacle).
  - Its 1/2" line rises into FS-MAIN, falls 1/4"/ft to W-101, and ends 2" over the washer
    standpipe's rim, an air break.
  - The furnace (`PR-B-FURN-COND`) and its coil (`PR-B-COIL-COND`) share one 3/4" line to the
    same pump; Goodman IOG-2029A allows it with an open tee near the coil.
  - It never goes to the radon sump: that pit is sealed (1303.2402 subp. 4.E).
  - Choice: the standpipe is the nearest legal receptor. A floor drain would need a slab
    trap and a vent.

## 12. Electrical (NEC 210, 220 load, panel)
<!-- electrical lane -->

Files: `plan/circuits.py` (schedule), `plan/electrical.py` (basement, main, exterior),
`plan/electrical_upper.py`, `plan/electrical_service.py` (meter-main, grounding; unchanged).

**210.11(A) general circuits.** 3 VA/sf (220.14(J)) over 26' x 36' x 3 storeys, the basement
counted as adaptable: 2,808 sf x 3 = 8,424 VA. Supplied by CKT-LIGHTS (15 A, 1,800 VA) +
CKT-RECEPT, -2, -3 and CKT-BSMT (20 A, 2,400 VA each) = 11,400 VA >= 8,424. Plus the 210.11(C)
circuits: two 20 A small-appliance (kitchen + dining, fridge on SA-1 by 210.52(B)(1) Ex. 2),
20 A laundry, 20 A bath (all three baths' receptacles, 210.11(C)(3)).

**Dedicated loads.**

| Circuit | Load | Breaker / wire | Basis |
|---|---|---|---|
| CKT-RANGE | 30" electric range, ~12 kW nameplate (assumed) | 40 A 2P, 14-50R | 210.19(A)(3) |
| CKT-DW | dishwasher, 1,200 VA (assumed) | 20 A 1P AFCI/GFCI, 5-20R | 210.52(B)(2), 210.8(D) |
| CKT-DRYER | 5,000 VA (220.54 minimum) | 30 A 2P, 14-30R | 220.54 |
| CKT-WH | Rheem PROPH65, 4,500 W elements, max 21 A | 30 A 2P, 10 AWG Cu, 10 AWG EGC | 422.13: 21 x 1.25 = 26.3 A |
| CKT-EV | garage 6-20R, a 16 A cord-and-plug charger, 3,840 VA | 20 A 2P GFCI, 12 AWG Cu | 625.40, 625.41: 16 x 1.25 = 20 A; 625.54 |
| CKT-HP | GLZS5BA2410A, MCA 13.8 A, MOCP 20 A | 20 A 2P | 440.4(B) |
| CKT-FURNACE | GM9S960403AN, MCA 10.3 A, max 15 A (SS-GM9S96 p.3): 1,236 VA | 15 A | 422.12 |
| CKT-MECH | Broan B160E75RT, 2.4 A (spec sheet, Feb 2025): 288 VA | 20 A | — |

**Service, optional method (220.82; 2026 NEC 120.82).**
- 220.82(B): general 8,424 + small appliance 3,000 + laundry 1,500 + range 12,000 + dryer
  5,000 + HPWH 4,500 + dishwasher 1,200 (assumed) + ERV 288 + radon fan 100 = 36,012 VA.
  First 10,000 at 100% + 26,012 x 40% = 10,405 -> **20,405 VA**.
- 220.82(C): heat pump with gas (not electric) supplementary heat, 100%: 13.8 A x 240 V =
  3,312 VA + furnace 10.3 A MCA x 120 V = 1,236 VA -> **4,548 VA**; larger than the A/C alone.
- EV at 100% of nameplate (2026 NEC 120.57): **3,840 VA**.
- Total 28,793 VA / 240 V = **120 A <= 200 A**. The engine's `electrical.service_load` reads
  85 A: it sees only the loads the circuits and equipment state (no range or
  dishwasher nameplate, none being chosen), so the hand figure governs.

**Lighting** (`plan/lighting_types.py`; `advisory.room_illuminance`, lumen method, CU 0.60 x
LLF 0.80 = 0.48). Targets: kitchen and study 300 lx (engine default); the basement 200 lx, the
engine's mechanical figure, overriding UTILITY's 500 lx workshop default in `preferences.toml`
(the brief calls it unfinished mechanical).

| Room | Fixtures | lm | Area | lx |
|---|---|---|---|---|
| RM-Basement | 8 x 4' shop light (4,400) + stair lampholder (800) | 36,000 | 77.16 m² (831 sf) | 224 |
| RM-Kitchen | 16 x 6" wafer (1,500) + 36" bar pendant (1,800) | 25,800 | 36.85 m² (397 sf) | 336 |
| RM-Study | 4 x 6" wafer (1,500) | 6,000 | 6.76 m² (73 sf) | 426 |

Kitchen: three columns at x 279 / 337 3/4 / 396 1/2" by six rows at 50" (y 31..278 1/2), half a
pitch off each wall, the north row 12" clear of the uppers; five under-cabinet bars (6 W/ft, 500 lm/ft)
on their own switch at D-108 bring it to 420 lx; the pendant replaces the can over the table, and none stands over the
fridge. Study: a 2 x 2 on its quarter points. Every other room: one 6" wafer at its centre
(the WIC's is on its centreline, clear of both rods' storage, NEC 410.16, switched from the
bedroom at D-208's latch); baths take the wet-listed 4" can, plus a Hinkley Karlie bar over
each mirror (2-light in Baths 1/2, 3-light in Bath 3, 9 W A19 each, on the can's switch; decision
180). Basement shop
lights sit in the bays clear of every duct within 24" below the deck
(`advisory.luminaire_placement`), one beside the furnace for the water heater. Connected
lighting load 1,091 + 77 VA under the cabinets on CKT-LIGHTS (15 A, 1,800 VA; x 1.25 = 1,460).

**Panel spaces.** 16 one-pole (lights, three receptacle, two SA, dishwasher, laundry, basement, outdoor,
garage, alarms, radon, bath, furnace, ERV) + 6 two-pole (range, dryer, EV, HP, HPWH, SPD) =
28 of the 54-space ED-T-PANEL; `electrical.panel_spaces` agrees.

## 13. Acoustics
<!-- structure lane -->
`min_partition_stc = 36` (preferences.toml). That is the cheapest tested lift over a bare
1/2" partition. INT_2X4_BATT_HALF adds a 3-1/2" batt for STC 36 (National Gypsum, test
NGC 2012051). JM's guide prints 38 for the same build from NAIMA data, but cites no test, and
NAIMA's own Intertek tests and NRC IR-761's Type X rows read 33-34, so 38 is not used. With
resilient channel the same wall would reach 47.

It (W-110 excepted) goes on the doorless bedroom/noisy walls `advisory.acoustic_adjacency` finds (W-252, Bath 3 |
WIC, keeps its batt as a buffer; D-207 is solid core on the short wall facing the bedroom):

| Wall | Between |
|---|---|
| W-110 | Flex and living. INT_2X4_STAGGERED_X_HALF, STC 45: 2x4s staggered on 2x6 plates, 1/2" Type C each face, 6 1/2" thick. One 16" row alone carries one floor (R602.3(5): 24" o.c., 10') |
| W-121 | Flex and kitchen |
| W-230 | The child rooms' closet wall |
| W-224F | Bath 3 and the primary (D-207's wall) |

Solid-core leaves (DT-INT-SWING30-SC / 32-SC) hang on the flex, bedroom, study and bath doors.
Upper bedrooms, office and hall are carpet and pad.

Batts in the deck bays under the upper baths and round the stack are a specification line
only. `FloorSystem` has no local cavity fill to model them.
<!-- structure lane -->

## 14. Dormer ablation (quantities)
<!-- structure lane -->
What DM-S adds, by `haus takeoff --json` with and without it (2026-12-19). Taken on the earlier
12:12 dormer (5' x 10' cheeks, 60" plates); the centred 9:12 one is smaller, so read these as
an upper bound until re-run. The comparison
copy dropped DM-S, RF-DM-S, the W-DM-* walls and nodes, and WIN-211/212; it was created and
removed in one script. The trusses do not change: the dormer is overframed, so the deck,
shingles and underlayment under it stay in place, apart from the vent cut.

| Item | Adds |
|---|---|
| 2x4 (cheek and front walls, plates, outlookers) | 47 pcs, 213 LF ordered |
| 2x6 (dormer rafters, ridge, barge, ceiling ties) | 26 pcs, 176 LF ordered |
| 2x10 plate on the deck; 2-2x6 headers | 1 pc; 2 pcs |
| Roof OSB (dormer deck net of vent cut) | +84 sf, 3 sheets |
| ZIP sheathing (cheeks and front) | 7 sheets |
| Vinyl siding | 61 sf |
| Shingles and underlayment (net) | +47 sf |
| Ice barrier on RF-DM-S; valley ice band | 65 sf; 43 sf |
| Valley lining, 24 ga | 14.4 LF |
| Step flashing; apron | 46 ea; 5.4 LF |
| Ridge vent, starter strip | 12.9 LF, 15.4 LF |
| Fascia (SPF and aluminium coil), soffit, eave and rake trim | ~50 LF, ~25 LF, ~35 LF |
| Fixed windows WT-2024-FIX | 2 |
| Hardware: H2.5A; LS30; SP4 | 10; 8; 18 |
| Roofing nails | +192 net (402 on the dormer, 210 fewer on RF-MAIN) |

The dormer's real cost is flashing and trim labour: two valleys, 46 step flashings, an apron
and two new gable ends of siding trim. A house that does not want the attic window can drop
it; the trusses and the attic are unaffected.

## 15. Landings, steps and roof water (exterior lane)

`plan/exterior.py`. Datum 0 = top of the main deck; grade -2'-0" at the wall, -2'-3" ~5' out.

- **Threshold.** Schematic adjustable in-swing sill (`EXT_SWING_DOORWAY`, merged onto
  DT-EXT-SWING36): RO base +0.75", 1/4" seat, 1 1/4" crest = **+2.25"**; entry floor +0.87",
  so 1.38" over it (R311.3.1 interior, <= 1.5"). The exact sill section stays UNKNOWN until a
  product is ordered.
- **Landing (D-101).** It swings in, so R311.3.1 allows 7.75" down outside. Top
  -4.5" = **6.8" below the crest**. 5'-0" wide x 4'-0" deep (>= 36" x door width).
- **Steps (D-101).** -27" (foot pad on grade) to -4.5" = 22.5" = **3 risers x 7.5"** (<= 7.75"),
  2 treads x 11" (>= 10"), 5'-0" wide. Fewer than 4 risers: no handrail (R311.7.8); top
  22.5" over grade < 30": no guard (R312.1.1). Three cast tiers (F3 plain concrete) on
  4" of compacted washed rock, the walk pad's own bed (this house's pick), not frost-founded (catlin's north-entry call); 5' x 3' foot pad.
  D-101: x 15'-6"..20'-6", out to y -9'-0". D-108 (garage): no landing. It
  swings in, over the entry, so IRC R311.7.6 (stairs in an enclosed garage) and MN R311.3.2
  (stair < 30" high) both except it. 3 risers x 7.27" off the slab to the sill crest (+2 1/4"),
  2 treads x 11", 42 1/4" wide, 22" into the bay (x 37'-11 3/4").
- **Gutters.** 5" K-style aluminium, both 38' eaves of RF-MAIN, 1/16"/ft one way (2.4"
  over the run): the south falls east, the north falls west. The dormer sheds onto RF-MAIN's south slope, so it needs no gutter.
- **Leaders.** Catchment 15' x 38' = 570 sf plan per eave. A 3x4 leader (12 in2) clears
  ~720 sf at 8 in/hr, pro rata from catlin's 3" round (7.07 in2, ~425 sf). So **2 leaders**:
  DS-SE at x = 35'-0" and DS-NW at x = 6". With the garage's DS-G-SW and DS-G-NW they feed two
  rain gardens through buried 4" pipe, 1" of rain off 870 sf each (decision 189,
  `notes/rain_gardens.md`). The garage's north pipe runs round the HP pad and WW-B-EGRESS.
- **Ice barrier** passes: 24" inside the wall line. Baffle read for 24" o.c.: AccuVent
  ACBP11739, 25.7 in2.

## 16. Wall variants (`haus variants compare`, 2026-12-19)
<!-- structure lane -->
Each variant swaps only the exterior wall assembly (`variants.toml`). Against as-authored
(ZIP-R + Intello Plus, R-18.75 whole-wall):

| Variant | Wall R | Monthly Glaser (Jan, 35% RH) | Other change |
|---|---|---|---|
| `zip-plain` (kraft R-20, taped ZIP) | 15.75 | **FAIL** at the sheathing | siding_attachment PASS (no foam) |
| `osb-housewrap` (kraft R-20, OSB) | — | **FAIL** at the sheathing | siding_attachment PASS |
| `2x4-ci-vinyl` (R-13 + 1" polyiso) | — | PASS | thinner wall moves a rim and a receptacle: a member_interference and a receptacle_spacing FAIL to re-author if adopted |

The two code-minimum walls pass 1309.0702 (Class II kraft) yet put the dew point on cold
sheathing in January: no exterior foam keeps it warm. That is the reason the template pays
for ZIP-R and the smart retarder. The as-authored wall's one open item is
`structural.siding_attachment` UNKNOWN: R703.11.2 caps the wind for vinyl over foam, and no
rated label is authored.

## 17. Attached garage (decision 171, 2026-12-20)
<!-- structure lane -->
- **Frost.** Lowest adjacent grade -2'-6" (spot at 69',14'); strips bottom at -6'-4": 46" >= 42"
  (Minn. R. 1303.1600). 16" x 8" strips under one story: Table R403.1(1), 1 story plus basement,
  50 psf, 1,500 psf asks 15" x 6".
- **Stem top.** -1'-1 3/8", the house pour's top (W-B-*), so the siding starts and courses level
  across both. The slab, drive and D-108's steps are set off grade, not off the stem.
- **Over-dig.** EX-HOUSE floor -10'-7 3/8", 24" past the drain column, 1:1: the cut face is
  z = x - 588.4" east of the toe (~38'-7"). Bottoms: -10'-7 3/8" to x=40'-10" (the floor);
  -8'-4" to 43'-4" (face -8'-2"); frost depth east (face -5'-8" at 43'-4"). Stems retain ~6"
  (fill both faces), under R404.1's 4'.
- **Bracing.** One story, N and S 22' apart, E 24' from the house's own east line
  (W-102); both read Table R602.10.3(1)'s 30' row at V 115 Exp B. N needs 14.6' WSP (two 8' panels, 16');
  S needs 4.3' CS-PF (34" + 19 1/2" + 17" = 5.9'). S's west end tees into W-102's 166" panel,
  its R602.10.7 return. E needs 14.6' WSP, 16' provided.
- **West car.** D-G1's centre x=43'-5 1/2"; a 76" car's side at 40'-3 1/2" is 14" clear of the
  steps (39'-1 3/4").
- **Separation.** W-1G-W/W-1G-WS 1/2" gypsum on W-102's garage face to the deck, meeting under
  the ridge, holed at D-108 (`resolve/lining_openings.py`); no habitable room over
  the garage, so not Type X (R302.6). D-108 solid core, self-closing (R302.5.1).
- **Floor.** SL-G-FLOOR -1'-9" at the doors, +1/8"/ft north (21.7' x 1/8" = 2.7"); the drive
  meets the thresholds 1/2" low and falls 1/16"/ft to the street.
- **Meeting the house** (decision 174, `garage_reads.md`). Siding stops 1" over the garage
  roofing and is off W-102 inside the garage; step flashing up both rakes, one 4" kick-out at the
  south eave. Headers read a published row; the 51.7 psf drift is a truss-order line; stone
  under the slab waits on the official's approval (R506.2.1, UNKNOWN).
- **Light.** Six 4' shop lights, 26,400 lm: 270 lx over 505 sf (target 200), clear of the open
  door panels.
- **Hood duct.** On the north wall since decision 181 (section 20).


## 18. Basement escape well (decision 172, 2026-12-20)
- **Opening.** WIN-B-EGRESS, WT-3036 casement, sill 44" off W-B-N's base (the footing top,
  -9'-1 3/8"): -5'-5 3/8", 40" over the slab. R310.2.1 measures from the floor, so the check
  now adds the wall base's offset to the storey datum (-4").
- **Derivation** (plan/window_wells.py, `resolve/window_wells.py`). Floor = sill - 4" =
  -5'-9 3/8"; 12" washed stone under it, bottom -6'-9 3/8"; 4" #57 pad under the first course.
  The rim clears the highest ground against the well, -2'-0" at the house wall (the ground is
  -2'-3" at the well's front). 15 x 4" courses + 2" cap from the bed bottom: rim -1'-7 3/8",
  4 5/8" over grade (14 courses give 5/8"). Depth rim to floor 50": a ladder (R310.2.3.1).
- **Plan.** Width RO 30" + 2 x 6" = 42", up to the half-block module (5 7/8"): 47"; projection
  36"; 11.8 sf net clear at the bottom course (each course steps 1/2" back). The 24" sash
  (30" frame less two 75 mm schematic frames) opens to 90° inside the 36".
- **Ladder.** On the front well wall, centred on the window, leaning 1/2" per 4" with the courses.
  Rungs 12", 24", 36", 48" over the floor (50" - 2" over 12" = 4); rails stop at 49", 1" under the rim.
  By hand, at the floor (12" over the bed bottom, the top of course 3): that course's face is
  36 + 2 x 1/2 = 37" off the house wall; less 3 1/2" to the rung centre = 33 1/2"; less half the
  1 1/2" rail = 32 3/4" clear. Encroachment 36 - 32 3/4 = 3 1/4" (6" max). Sash 30 - 2 x 2.953 =
  24.09", so 8.66" from its open edge to the ladder.
- **Block count.** Course k centreline (47 + k + 6.75) + 2 x (36 + k/2 + 3.375) over 11.75":
  12 to 14 a course, 194 units, 14 caps.
- **Water.** No pipe into the tile (it runs to the sealed SM-RADON). A 12" stone column down
  the wall face from the pad to FT-B-N's top reaches FB-B-N's tile (R310.2.3.2 PASS without a
  standpipe); clear polycarbonate cover, releasable from inside (R310.4), at 1:10: its
  high edge is under the siding, on the foundation wall; fabric on soil sides.
- **Window.** Cast-in treated 2x buck (its inner face is the RO), self-adhered wrap onto the
  waterproofing, sloped pan with back dam, termination bar over the head where the dimple
  board is cut (`resolve/concrete_window_buck.py`); the flashing advisory closes.
- **Earth.** The well stands inside EX-HOUSE's cut: its footprint and the air in it come off the
  backfill (no separate over-dig billed).

## 19. Furnace vent and combustion air (decision 179, 2026-12-21)
Goodman IOG-2029A, read off the pages: p.12 (PVC/CPVC/ABS, medium- or long-radius 90s), p.13 (never
common vent, supports every 3-5 ft, 1/4"/ft down to the furnace, 1/2" closed-cell foam outdoors),
p.14 Table 4, p.16-18 (12" over grade or snow; Figs. 18-19, flue turned up: 3-24" between pipes,
12" min intake to vent). Stubs: SS-GM9S96 p.5, 2" on top, flue 2" and intake 2 5/8" back from the
front (side views), flue 1 7/8" in from the right side, intake C = 10 1/2" to its left on the 14" cabinet.
- **Coil.** EQ-B-COIL (CAPTA2422B3, 17 1/2 x 21) slides back flush with the furnace rear,
  y = 36 1/8", so both stubs clear it. The condensate line, the lineset end, the gas drop
  (y = 34") and the supply trunk's head follow.
- **Flue** (`PR-B-FURN-FLUE` + lagged `PR-B-FURN-FLUE-OUT`), basement-relative, inches:
  | Leg | From -> to | Length |
  |---|---|---|
  | stub up | (184.875, 52.375, 34.5) -> z 60 | 25.50 |
  | 45 offset | -> (179.875, 52.375, 65) | 7.07 |
  | up | -> z 89.5 | 24.50 |
  | west, +1.69 | -> (99, 52.375, 91.19) | 80.89 |
  | up into the 96-112 bay | -> z 98.5 | 7.31 |
  | south, +1.13 | -> (99, -1.69, 99.63) | 54.08 |
  | through the skin, +0.06 | -> (99, -5, 99.69) | 3.31 |
  | up outside | -> z 134 | 34.31 |
  | out, +0.1 | -> (99, -9, 134.1) | 4.00 |
  Developed 240.96" = **20.08 ft**. Turns: 2 x 45 (one 90) + 90s at z 89.5, x 99, z 98.5, the
  outdoor foot and head = **6 elbows**; Table 4, 040 at 2": 6 elbows -> **50 ft**. PASS.
  Slopes: 1.69/80.875 x 12 = **0.251"/ft**, 1.13/54.07 x 12 = 0.251 (>= 1/4). Supports (level
  legs over 5 ft): ceil(80.9/60) + ceil(54.1/60) = **3**. Outdoors (past the skin at y = -1.69):
  3.31 + 34.31 + 4.00 = 41.6" = **3.47 ft**, all in 1/2" foam. End 134.1 - 81.375 = 52.7" over grade.
- **Intake** (`PR-B-FURN-INTAKE`):
  | Leg | From -> to | Length |
  |---|---|---|
  | stub up | (195.375, 51.75, 34.5) -> z 58 | 23.50 |
  | 45 offset | -> (200.25, 48, 64.15) | 8.70 |
  | up | -> z 89.75 | 25.60 |
  | west, +1.9 | -> (109, 48, 91.65) | 91.27 |
  | up | -> z 98.5 | 6.85 |
  | south, +1.12 | -> (109, -4.75, 99.62) | 52.76 |
  | up outside | -> z 119.5 | 19.88 |
  | east | -> (115.25, -4.75, 119.5) | 6.25 |
  | down into the terminal | -> z 113.9 | 5.60 |
  Developed 240.41" = **20.03 ft**. Turns: 2 x 45 + 6 x 90 = **7 elbows** -> **45 ft**. PASS.
  Supports: ceil(91.3/60) + ceil(52.8/60) + ceil(6.25/60) = **4**. Outdoors 2.97 ft.
- **Pair** (Fig. 19, flue raised): open ends (99, -9) and (115.25, -4.75) are 16.8" apart; the
  outdoor risers at x 99 and 109 are 10 - 2.375 = 7.6" clear (3-24"); the flue's end is
  134.1 - 119.5 = **14.6"** over the intake's crown (>= 12"). The intake's U opens 32.5" over
  grade (its terminal body, 30"), the flue 52.7" (>= 12" and the 24" snow line).
- **Clearances.** West under the ceiling board (93") the pipes run 4 3/8" apart in y, over the
  return ducts (top 88"); they rise into FS-MAIN's 96-112 bay and
  bore the rim band at z 99.6, inside its middle third.

## 20. Kitchen (decisions 181 and 185, 2026-12-22)
Files: `plan/kitchen.py` (placements), `plan/kitchen_types.py` (types, products). Inches; finish
faces west 249 3/8, north 305.99, east 425.99, stair wall 200 3/8.

- **Layout.** A U round an open floor, no island: 72 x 36 table, D-108 and the stair keep the
  centre. A 38" carousel base turns each corner, its bifold door on the 14" notch.

  | Wall | Run | Sum |
  |---|---|---|
  | West, y | panel 1.5, DW 24, sink 36, filler 6 1/8, NW corner 38 | 200.375 + 105.615 = 305.99 |
  | North, x | NW corner 38 from 249.375, waste 15, drawers 36, base 12, panel 5/8, range 30 (351-381), filler 7, NE corner 38 | 249.375 + 176.615 = 425.99 |
  | East, y | NE corner 38 down from 305.99, base 12, fridge bay 34.74, chase 12.25 | 209 |

  The corner cabinets push the waste and drawers 14" off the west fronts, so crossing doors and
  pulls clear. The bay leaves 7/8" a side for a 33" class refrigerator (1" for the 32 3/4" reference).
- **Tops.** 24" + 1 5/8" = 25 5/8" deep, 1 1/2" square-edge laminate: an L of 101 5/8" x 38" (NW
  corner to range), an L of 45" x 50" (range to fridge) and a straight 67 5/8" (sink) that butts the
  NW one. They nest on one 12' x 5' sheet: both L's interlock, and the tight line is 25 5/8 + 67 5/8 + 50 =
  143 1/4" of 144, 3/4" for two cuts. The sink's rim covers its cut edge. Seal cuts; put a foil or steel guard
  over the dishwasher. The drop-in bears on the top: 26" + 10" rim = 36".
- **Uppers.** All top out at 94" under a 96 1/2" ceiling: 40" frames at 54", 18" over the counter,
  and a 36 x 20" at 74" over the sink, 38" clear. West W24, W36x20, W18; north W15, WIN-108, W24,
  hood, W18, 1" filler; east W18; a 26 x 26 x 40" diagonal cabinet in each corner. Their rail screws
  to the studs; the W15 on W-103K and the W18 on W-102 cross one stud each, so each takes a 2x6
  (`BK-Kit-N-1`, `BK-Kit-E-1`). Tile runs to each cabinet's underside, 74" over the sink, and to the hood's at 59". One
  light bar under each cabinet, none in the open space. The north cans sit at y 277 1/4, 12"
  off the corner cabinets' faces.
- **Hood and window.** Hood bottom 59" - counter 36" = 23" (sheet: 18" min electric, 24" max). Rear duct on x=366,
  in W-103K's 358-374 bay (14 1/2" clear for 10" + 2 x 1 1/8" wrap). Cap (366) to WIN-108's RO: at
  its old place (312.5-339.5) 21" to the cap's edge, under 3 ft; one module west (296.5-323.5) it is
  42.5" off the duct's centre and 37.5" off its edge. Bracing: panels 50.5" and 50.5" replace 34.5" and
  66.5", each over R602.10.5's 48", same 101" total.
- **Counter receptacles (210.52(C)).** Every point within 24": W-131 at y 212 and 275, W-103K at x 266,
  288 and 328.5, W-103E at 404.75, W-102 at y 279.5 (21 1/4 + 26 1/2 = 47 3/4" round the corner;
  23 3/4" to the range and 23 1/2" to the refrigerator, so neither can move 1/4").
- **Pantry.** Four 18 x 15 x 80" cabinets (food, brooms) on W-102 south of D-108, y 77-149. Their
  fronts at x 410 1/2 clear the table's 36" chair zone (408). ED-Kitchen-RC11 stands south of them, y 71. The
  stair wall's dining side was tried first: 15 1/2" of cabinet leaves about 27" behind the
  chairs and narrows O-104, so it is not there.
- **AL-Main** is 17.5 ft from the range: buy a photoelectric head (R314.3.3 wants 20 ft of an
  ionization one). The hall is too small to move it further.
- **Drawn as.** VALLSTENA slab fronts, the drop-in and the four appliances have their own glyphs
  (`KIT-*` types, `plan/mep_types.py`). The dishwasher's 24" box holds its handle, so its door draws
  about 2 1/2" behind the cabinet doors; set it flush on site.
- **Open:** the sink's cutout comes from its template; the refrigerator, under-cabinet bar and tile
  are classes, not picks; the microwave sits on the north-east counter.
