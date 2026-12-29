# Court face: LP SmartSide 38 Series smooth panel (W-B-S2-FR, W-B-S3-FR)

**Decided 2026-11-24 (owner).** The sunken court's house face (behind D-B-SUNKEN and WIN-B-SAUNA)
is LP SmartSide 38 Series 3/8" smooth panel, 4x8 vertical, field-painted Benjamin Moore Black
Beauty (2128-10; Potters Clay 1221 until 2026-12-28) with a Stuart Gold stencil (section 2b), on the house's own EXT_2X6 girt stack (`plan/assemblies/lp_panel.py`,
`materials_lp.py`). It replaces the brick wythe W-B-BRICK on the grade beam W-SG-BRKBM, which
stays one switch away (variant `court-face-brick`, section 6). The study that chose it is
`court_face_cladding_study.md` (option B, re-skinned in LP).

What it removes: the masonry-anchor register item (32 -> 31), the 6 1/2" cavity against the
2024 table's 6 5/8", the ties' unverified friction bound, the beam, its board, bed, slab void and
tread-bed recess, two soft joints, two lintels and six stainless flashings.

**On the ESR row, off LP's warranty.** The panel is nailed to the house's KDAT girts, closed to
16" o.c. on these two walls, with 0.092" nails at 6" edges and field: ESR-1301 Table 3B's row,
which needs only 1-1/2" into framing, the girt's thickness (section 1; owner, 2026-11-25).
`structural.cladding_wind` PASSes and `haus print` admits the set. Two things stay off-label,
accepted by the owner (a small wall, sheltered below grade under the porch roof, cheap to
replace; no warranty cover wanted):

1. LP does not recommend panel siding over furring or strapping and will not warrant buckling
   there (AI 2024 p.2). That is a warranty exclusion, not part of the ESR row; the girts are
   read as the row's framing. An inspector who reads Table 3B's "stud" literally is the risk.
2. The panel's foot overhangs the lifted starter girt by 1.22" over the base Z (section 2):
   `structural.sheathing_edge_support` reads it UNKNOWN. It does not gate the permit print.

**Opening trim.** D-B-SUNKEN is trimmed as D-M-PORCH is: Captivate jamb extension and casing,
the `metal-dark-exterior` wrap, and the dark custom door head (`DOOR_HEAD_CUSTOM`); the panel
butts the casing with LP's 3/16" gap and sealant, so there is no jamb trim. WIN-B-SAUNA takes
the house's generic Z drip head (`OPENING_HEAD_DRIP_FLASHING`), membrane and sill pan. **A
painted picture-frame of LP trim at the window was not simple:** the engine's window casing
is a palette part with no material, no bill and no casing-material setting, so it would need a
new engine path. The window keeps the dark head, by the owner's rule (only if simple and cheap).

**The tread.** D-B-SUNKEN's foam-bed Trex tread drains off its nose onto the rim slab
(`drain_slab_ref="SL-SG-FLOOR"`): the nose clears the slab's north edge by 0.77" and drops
3.99" to it. The slab now runs north to the curb's coated foam, a 0.69" joint (the coating takes
no depth in the model, so 1/2" off its 1/8" face), sealed since 2026-11-25 (section 2a).

## 1. Wind read (ESR-1301 Table 3B)

`structural.cladding_wind` on `W-B-S2-FR` and `W-B-S3-FR` (material `lp-smartside-smooth-panel`,
`published_cladding`, `basis="ultimate"`). Reproduced by `tests/test_cladding_ultimate_row.py`.

**Demand (worked in `catlin_truss_engineering.md` §2 and `board_batten_girt_span.md` §2).**
V_ult 115 mph, Exposure B, RC II, h = 34.7626 ft above the lowest ground, K_h 0.73071,
q_h = 21.0282 psf. Zone 5 (the fastener's area is under 10 ft^2 at 16 or 24 in girts, so GC_p is
flat):

    outward  q_h (1.4 + 0.18) = 33.2246 psf ultimate   ->  0.6 x = 19.9348 psf ASD
    inward   q_h (1.0 + 0.18) = 24.8133 psf ultimate   ->  0.6 x = 14.8880 psf ASD

**The rows (ESR-1301, reissued Feb 2026; APA PR-N124 rev. 2026-07-02).** Category 3/8, 7/16 and
19/32, max wall stud spacing 16 in, edges 6 in:

| Table | Nail | Into framing | Field | psf (ultimate) | V_ult B / C / D |
|---|---|---|---|---|---|
| 3A (p.6) | 0.113 in | 2 in | 12 / 6 in | 71 / 133 | 170/140/130, 200/180/180 |
| **3B (p.7)** | **0.092 in** | **1-1/2 in** | 12 / **6 in** | 44 / **87** | 130/110/-, **180/160/140** |

The only 24 in rows are 19/32 (190 Series). 3B fn 1 "Tabulated values assume nails penetrate a
minimum of 1 1/2 inches into the studs"; fn 2 studs SG >= 0.42; fn 3 HDG plain (smooth) shank,
0.092 in minimum, "a minimum of 1 1/2 inches" into framing, not for lateral bracing; fn 4
three-second gust at 30 ft, Zone 5, smallest area. The pressures are ULTIMATE, so the demand is
compared at 33.2 psf, not 19.93.

**Why 3B.** The girt is a 1-1/2 in KDAT 2x4 laid flat: 3A's 2 in penetration cannot be had in
it, and a ring-shank nail does not help (3A names plain shank; ESR's ring-shank rows, Tables 4
and 5, are for panels on SIP or wood-structural-panel sheathing). 3B's 1-1/2 in is the girt's
full depth: a 2 in nail through the 0.354 in panel puts 1.646 in of shank past the panel face,
so 1-1/2 in in the girt and 0.15 in of tip in the vent space behind it.

**Check (16 in girts, the 6/6 row).**

    outward  33.2 / 87 = 0.38      inward  24.8 / 87 = 0.29      V_ult 115 <= 180 (B)
    framing  KDAT southern pine, SG 0.55 >= 0.42; 1-1/2 in penetration = 1-1/2 in required

The 6/12 row (44 psf, 0.75) would also pass; the field stays at 6 in, as decided first
(owner, 2026-11-25), for the margin. The girts' own anchorage at 16 in is
`structural.girt_fastening`, the 24 in walls' read at two-thirds the area: one TLOK08 per
32 x 16 in crossing, 19.93 psf x 3.556 sf x 1.25 (girt) x 1.143 (panel) = 101.3 lb suction
+ 27.5 lb prying = 128.8 lb against 224 lb head pull-through, d/c 0.575 (PASS).

**History.** At 24 in girts and 3A the read was UNKNOWN with an off-label estimate (0.70 on
the nail at 6/12, 0.94 with withdrawal capped for the girt's embedment; 0.56 on panel bending at
6/6), and that UNKNOWN blocked `haus print`. Closing the girts to 16 in and taking 3B's nail put
the wall on the row.

`structural.cladding_fastener` is N/A for this panel: the row's pressure is the nailed
assembly's capacity, so the nail is a condition of the row (graded here), and no concealed-leg
screw or metal flange exists for the NDS screw / AISI pull-through arithmetic.

## 2. Sheet layout and joint battens

Worked by hand from the model's walls, girts and openings (not from the engine's layout), and
pinned by `test_sheet_layout.py::test_catlin_court_face_matches_the_lp_panel_oracle`. Stations
are inches along W-B-S2-FR's axis from its start (x = 118"); the two walls are collinear and
laid as one run.

**Inputs.**

- Run: W-B-S2-FR x 118 to 216 (98"), W-B-S3-FR x 216 to 314 (98"): 196" between the nodes,
  and the skin runs 3 3/4" past each end to the court walls (section 2a): s -3.75 to 199.75,
  **203.5"**, both ends free (no through corner). The layout is **centred** (`SheetLayoutStandard.centre_cladding`, owner
  2026-11-25): equal end columns, for the look.
- Band: the panel's foot stands on the base strip, -102 3/16 (wall base) + 1" (base trim
  rise) + 0.032" (strip) = **-101.1555"**, to -13 7/16", where W-M-S1/S2's cladding begins
  over the court walls: **87.718"**. One 96" sheet stood vertically covers it, so there is
  **no horizontal joint** and no Z-flashing seam (AI 2024 p.2 is for a horizontal seam).
- Sheet 4x8 (48" module; LP's actual 47.81" plus the 1/8" gap is the module). Narrowest rip 12"
  (the house's `SheetLayoutStandard`).
- Girt courses at 16" (KDAT 2x4 flat, 3 1/2" tall), phased -3 1/4" (`lp_panel.py`), bottoms
  at -99 15/16 (the starter, lifted 2 1/4" clear of the base metal), -89 7/16, -73 7/16,
  -57 7/16, -41 7/16 (WIN-B-SAUNA's head course, exact), -25 7/16 and the top course -15 3/8;
  the window breaks the courses round it, the door's head ladder the -25 7/16 course over it.
- WIN-B-SAUNA: RO s 43 to 57 (x 161 to 175), z -65 7/16 to -41 7/16, sill ladder
  -68 15/16 to -65 7/16, head ladder -41 7/16 to -37 15/16.
- D-B-SUNKEN: RO 63 5/16" wide, s 106 11/32 to 169 21/32 (x 224.34 to 287.66), head
  -21 1/16, head ladder -21 1/16 to -17 9/16; its foot is below the band. Jamb posts (KDAT 2x4
  flat) centred at s 104 19/32 and 171 13/32, from the wall base -102 3/16 to -17 9/16; the
  buck's 3/8" jamb legs inside the RO. Its casing and head trim span s 101.84 to 174.16.

**Joints.** 203.5 / 48 = 4 modules and 11.5" over; 5.75" end columns are under the 12" rip, so
one module goes to the ends: (203.5 - 3 x 48) / 2 = **29.75"** each. Joints at s **26, 74,
122, 170** (x 144, 192, 240, 288), where they were on the 196" run: the run grew equally both
ends. s 26 and 74 stand 17" clear of WIN-B-SAUNA's RO either side and
24" from its centre (s 50), so no joint crosses the window. s 122 crosses D-B-SUNKEN over its
head. s 170 is 11/32" past the door's RO edge, under its casing (to s 174.16).

**Sheets.** Columns -3.75-26 and 26-74 (W-B-S2-FR, the second cut round the window), 74-122
(across the wall split at s 98, cut round the door), 122-170 (door, W-B-S3-FR), 170-199.75
(W-B-S3-FR). The two 29.75" end columns cannot share a 47.81" sheet (59.5"), and their 18"
offcuts fit no other column. **5 sheets**: W-B-S2-FR 2, W-B-S3-FR 2, one across the split.

- Gross 203.5 x 87.718 = 17,850.6 in2. Window 14 x 24 = 336.0; door 63.3125 x (-21.0625 +
  101.1555 = 80.093) = 5,070.9. Net **12,443.7 in2 = 86.4 ft2**.
- Bought 5 x 32 = 160 ft2: 73.6 ft2 of offcut, 46% of what is bought (the door takes most).

**Joint nailers** (KDAT 2x4 flat, 3 1/2" on the panel, cut between courses; ESR-1301 s.4.3).
s 26 and 74 lie clear of the window, so every course runs through both.

| Joint | Pieces (z, in) | Length |
|---|---|---|
| s 26 | the six bays between courses, -96 7/16 to -15 3/8 | 7.0 + 4 x 12.5 + 6.5625 = 63.5625 |
| s 74 | as s 26 | 63.5625 |
| s 122 | head ladder top -17 9/16 to top course -15 3/8 | 2.1875 |
| s 170 | as s 122 (below it, the jamb post backs the joint) | 2.1875 |
| s -1.875, 197.875 (end nailers, flush with each panel end) | as s 26, each | 2 x 63.5625 |

**26 pieces, 258.625" = 21.55 LF.** At s 170 the joint's 7/16" bearing either side (s 169 9/16
to 170 7/16) lies on the jamb post (169 21/32 to 173 5/32) with the buck's jamb leg beside it
(169 9/32 to 169 21/32), from the wall base up; above the head ladder, the nailer. No nailer
goes under the starter course: it would stand on the aluminium base strip (AWC DCA6). So the
panel's foot, -101.1555 to -99 15/16 (**1.22"**), is bare at s 26 and 74 (s 122 starts at the
door head; s 170 sits on the post): `structural.sheathing_edge_support` reads it UNKNOWN. The
same 1.22" is the whole bottom edge's overhang below the starter, which is the base detail's
question, not the joints'.

**Battens** (LP 440 Series smooth 3.50" x 0.675", 16 ft, PID 46000), vertical joints only,
stopped at an opening their 3.50" face touches, over the full height of that opening and the
trim hosted on it:

| Joint | Pieces (z, in) | Length |
|---|---|---|
| s 26 | -101.1555 to -13 7/16 | 87.718 |
| s 74 | -101.1555 to -13 7/16 | 87.718 |
| s 122 | none: the door's custom head and flashing reach the top of the panel | 0 |
| s 170 | none: the batten would sit on the casing; the joint is under it | 0 |

**2 pieces, 175.44" = 14.62 LF**, cut from **1 stick** (87.718 x 2 + kerf in 192"). The two
battens frame WIN-B-SAUNA symmetrically, 48" apart.

## 2a. Court-wall ends (owner, 2026-11-25)

The framed runs stop 4" short of each court wall: W-B-S1/S4's pour laps 4" past W-SG-W1/E1's
court face (x 114 to 118 and 314 to 318), and N-B-S1 cannot move (W-B-SA-W, the sauna's west
wall, tees there). The panel stopped at the node, so that strip showed the pour's XPS, coated
only above -40" as if buried. Now (`Wall.skin_overrun`, engine):

- **The skin runs on.** W-B-S2-FR/S3-FR carry the vent gap, girts, panel and paint 3 3/4" past
  their open ends, over W-B-S1/S4's XPS (face -4.06", the ccSPF's plane within 1/16"), to
  1/4" off the stem board's court edge. The curbs' coating runs 4" on, to the board.
- **Girts.** Every course runs to the band's end (x 114.25 / 317.75). Its end block is the
  framed run's end block at x 118.75-122.25 (W) and the mirror (E), so a girt end reaches
  **4 1/2"** past it, where it reached 3/4" before. No block can go over the pour (no screw in
  the house's list fastens through 6" of wood and 4" of XPS into concrete). Load on the tail:
  16/12 x 3.75/12 = 0.417 ft2 x 33.2 psf = 13.8 lb ultimate per course, centred ~2.6" off the
  block: 36 lb-in on a flat 2x4 (S = 1.5^2 x 3.5 / 6 = 1.31 in3), 28 psi. Trivial, but it is a
  short cantilever, which nothing in the engine grades.
- **Panel edge.** ESR-1301 s.4.3 puts every panel edge on framing: each end takes a KDAT 2x4
  nailer flat in the girt plane, flush with the panel end, cut between the courses (six pieces
  each) like the joint nailers. The engine now derives an end nailer at both ends of
  any sheet-laid panel run whose girts ask for joint nailers.
- **Seals** (`params/court_face.py` `_LP_JOINTS`, category `sealant_joint`, siding crew).
  MJ-SG-W1/E1-STEM: each stem board's 2 1/2" court edge, slab to panel top (W-M-S1/S2's skin
  covers it above), capped 1/4"
  deep flush with the court face over closed-cell rod, paintable ASTM C920 Class 50 (the board
  moves with the court), painted with the panel: the cap is also the panel's butt joint (LP AI
  2024 p.11). It keeps UV off the XPS edge. MJ-SG-CURB: the rim slab's 0.69" joint to the
  curbs, Grade P traffic seal over rod, between the caps. **33.0 LF, ESTIMATE $396-825** at the
  movement-joint rate (`prices.toml` `sealant_joint`). The envelope sealant allowance no longer
  covers these.
- **Tread bed face (owner, 2026-12-25).** D-B-SUNKEN's 60 psi XPS tread bed stands proud of the
  coated curb; its open front face (3/4" x 61 13/16") takes the curb's Tuff II coat over mesh,
  1/8", held behind the tread's drip nose (the bed course is cut back 1/8"), drawn and billed from `bed_face_coating_material_ref`
  (`plan/french_door_installations.py`), 5.15 LF.
- **The rim slab stops at the footing boards (owner, 2026-12-25).** TB-SG-W1/E1 (y -6 to -4)
  keep their size, and no slab is poured over them. `FO-SG-TOE-N-W`/`-N-E` cut the rim out of
  x 114 to 150 and 282 to 318 up to its own north edge at -4 3/4", so the net pour (110.1 sf,
  1.19 cy, plain) ends at x 150 and 282; only `SL-SG-FLOOR`'s outline, which some checks read
  without its voids, still spans the boards. `test_the_net_rim_laps_no_footing` pins it.
- **The board tops are covered (owner, 2026-12-25).** Beyond the toes' ends the board's top is
  the court's surface: foam 2" wide and 36" long at each corner. FL-SG-W1/E1-COVER, a gritted
  FRP strip 4" x 1/4" x 36" (`frp-joint-cover`, D-M-PORCH's), y -8 5/16 to -4 5/16, lies flush
  with the falling floor (N12, 2026-12-26): the footing top beside it is struck up 1 1/4" to the
  slope in the footing pour, and a 1 1/4" strip of the board's own XPS and sponge offcut sits on
  the board, so the cover bears on both sides of the joint (not drawn or billed). It is fixed
  along its court edge only, to FT-SG-W1/E1's concrete (2 5/16" of it), and
  stops 1/4" short of the curb's coat and of the stem's sealant, so the house and the court still
  move apart or together under it. It stands 1/4" proud of the slab. 6.0 LF, ESTIMATE $120-276.
  At D-B-SUNKEN the nose (y -5.52, x 225.1 to 286.9) drips its last 5.4" onto the east cover,
  whose end laps the slab 1/2" (x 281.5); the door names it (`drain_cover_ref`), and
  `integrity.doorway_assembly` credits it by its material and extent. The bed's underside, the
  door's lowest part, is 2.98" above the cover; the tread's nose is 3.75".

## 2b. Colour and stencil (owner, 2026-12-28)

From `work/court-paint-study.html`: the face, battens and stem caps are Benjamin Moore Black Beauty
2128-10 (LRV about 5), with "columns + folk crest" in Stuart Gold HC-10. Both colours are switches in
`plan/exterior_palette.py` (`COURT_FACE`, `COURT_STENCIL`); Potters Clay stays there as
`BM_POTTERS_CLAY`. LP's instructions state no colour or LRV limit. The hexes are the study's.

Set out from the panel's west end (x 114.25") and foot (z -101.1555"):

| Stencil | Size | Centre from west end | Foot above panel foot |
|---|---|---|---|
| ST-SG-COLUMN-W / -C / -E | 10" x 85 1/4" | 8" / 97 1/2" / 187" | 1 1/4" |
| ST-SG-CREST | 41 1/8" x 10 1/2" | 53 3/4" (WIN-B-SAUNA's centre) | 62 1/8" |

- Column C ends 3 1/8" short of D-B-SUNKEN's trim (x 219.84") and E starts 4 1/8" past it (292.16").
- The crest is 33 3/16" to 74 5/16" from the west end, 1 11/16" clear of each batten's face.
- The columns run the panel's full height, 1 1/4" clear of its foot and of its top (-13 7/16").
- Paint area 3 x 3.09 + 1.06 = 10.3 SF. Cutting template: `assets/placeables/court-stencil.svg`, 1 unit = 1".
- The model draws the paint 1/8" thick so the viewer shows it. The brick variant has no stencil.

## 3. Base and clearances (AI 2024, confirmed for panel)

LP's panel instructions keep the lap siding's clearances: 6" to grade, 1" over a walking surface
(3/8" under its stated conditions), 1" to roofing; every cut edge sealed.

    panel foot           -101.1555"  (wall base -102 3/16 + 1" base trim rise + 0.032" strip)
    court field          -109 7/16"  (SL-SG-FLOOR's low edge at the strut, and grade)
    porch floor at house -108 3/16"  (the 1/8"/ft fall, N12)
    clearance            7.02"       >= 6" to grade and >= 1" to a walking surface
    curb top             -102 3/16"  the panel laps the 7 1/4" curb's coated foam by 1.03"

The base closes as every house rainscreen base does: the Una-Clad Z, its EPDM strip and the bug
screen. At D-B-SUNKEN, whose opening reaches the curb, all three stop short of the door
(`resolve/rainscreen_closures.base_run_spans`): 4.7" and 22.7" stretches either side, each cut
back 3 5/8" past the RO so no aluminium touches the KDAT jamb strapping. The door's pan laps
over their ends.

At the top of the panel, W-M-S1/S2's BBD75 base screens (the storey above, where the two
cavities meet) graze the LP walls' top girt by 5.6 in3 each. Accepted in the overlap
baseline (owner, 2026-11-25): a sliver of screen against a girt face.

## 4. Winter tension (thermal_break_transfer, the side run)

The house side's sliding load at mu_max 1.00 is the free body's 129,306 lb (house body, section
11l), less the brick's beam that is no longer there (3,994 lb, counted before), shared by two
side lines:

    T = (129,306 - 3,994) / 2 = 62,656 lb per side run        (engine: 62,656.1)

Against the study's 6 #4 (64,800 lb) that read 0.967. Since the structure lane gave W1/E1 W2's
stem steel (free body §15n), each side run carries 4.4 in2 of steel, 0.9 x 4.4 x 60,000 =
237,600 lb: **0.264**. The record is now governed by the court-to-house joint closure, **0.665**
(brick: 0.676, governed by the house slab edge, the beam's board still on it).

## 5. Cost (takeoff, net installed, ESTIMATE rows as priced in prices.toml)

LP default against the `court-face-brick` house, both with the structure lane's steel and heel:
**-$2,792 to -$4,954.** The study read -$2.2k to -$4.3k with its additions.

| Change | Low | High |
|---|---|---|
| brick 88.5 SF out | -1,682 | -2,655 |
| beam SG_VENEER_BEAM_14, 1.0 cy out | -429 | -718 |
| reveal openings 19 -> 16 | -315 | -795 |
| lintels L3x3x1/4, 7.8 LF out | -249 | -513 |
| framed-wall membrane and 2" XPS (GARDEN_FRAMED_2X6's) out | -515 | -1,001 |
| Trex box sides, soft joints, brick flashings, bed stone, the beam's bars | -766 | -1,419 |
| LP panel 84.2 SF in (ESTIMATE) | +286 | +602 |
| panel paint 84.2 SF in (ESTIMATE) | +125 | +372 |
| LP 440 battens, 1 stick (ESTIMATE) | +46 | +130 |
| ccSPF 4" +84 SF, girts at 16", nailers, TimberLOKs, fibreglass for mineral wool, buck rip | +749 | +1,192 |
| rainscreen base Z, bug screens, strips, heads, closures, net | -144 | -348 |
| rim slab to the curb, capillary stone, allowances, sealants | +100 | +199 |
| **total** | **-2,792** | **-4,954** |

The 0.69" rim-slab-to-curb joint, added here by hand until 2026-11-25, is in the takeoff now
with the two stem caps (section 2a, +$396-825, not in the table above). The W-M-S1/S2
BBD75 panels above now bill their base C-closure (+37 LF, +$138-205: their panel end no longer
stops on a perforated strip, because the LP cavity runs on below), included above. Prices are retail and published labour
bands (2026-11-24); no Twin Cities yard quote yet (4x8 smooth panel, KDAT 2x4).

## 6. Switching back to brick

Brick is variant `court-face-brick` (houses/catlin/variants.toml): `sunken_garden.cladding =
"brick"` plus two assembly swaps, `EXT_2X6_LP_PANEL -> GARDEN_FRAMED_2X6` and
`SAUNA_LINER_ON_EXT_2X6_LP -> SAUNA_LINER_ON_GARDEN_FRAMED`. `params/court_face.py` builds the
wythe set (W-B-BRICK, its nodes, reveals, lintels, flashings, soft joints, the veneer slices and
three transitions); `OPTION.has_brick_face` gates the beam side in params/sunken_garden.py
(W-SG-BRKBM, FB-SG-BRKBM, FO-SG-BRKBM, AO-SG-BRKBM-TREAD-BED, N-SG-BMW/BME, the slab's north
edge, `_STONE_FROM`, AN-SG-PLACEMENTS/BLOCKOUTS) and D-B-SUNKEN's trim and tread drain. The
curb coating stays in both. `tests/test_court_face_variants.py` pins that the variant reproduces
main's pre-switch fingerprints, except the 7 court records the structure lane re-derived (free
body §15n).

To make brick the house again:

1. `params/sunken_garden_options.py`: `cladding` default `"brick"`.
2. `plan/storeys/basement.py`: W-B-S2-FR `assembly="SAUNA_LINER_ON_GARDEN_FRAMED"`, W-B-S3-FR
   `assembly="GARDEN_FRAMED_2X6"`.
3. `tasks.toml` (TOML cannot branch): the masonry visit takes back
   `"wall_structure:BASEMENT_BRICK_VENEER:brown-brick"` in `rows`, `"W-B-BRICK"` in
   `element_tags`, the `court` checkpoint ("Court veneer — W-B-BRICK on W-SG-BRKBM"), the
   weeps/soft-joints/anchor and scaffold constraints, and the 132.2 SF (112.5 court + 19.6
   firebox) blend line; the walls visit says "stem and beam blockouts" and "five" boards; the
   mineral-wash visit drops `envelope_layers:lp-panel-paint-exterior` and W-B-S2-FR/S3-FR and
   takes back "W-B-BRICK stays BARE brown". `git show 8609bd036:houses/catlin/tasks.toml` has
   every line.
4. `inspections.toml` `break_blockouts_stripped`: "all five blockouts ... and W-SG-BRKBM's" and
   the beam board's lock-in line (same commit).
5. Swap the variant: rename this one `court-face-lp` with the inverse parameter and swaps, and
   re-point the fixtures in `tests/conftest.py`.

The brick notes are dormant, not retired: `sunken_garden_veneer_beam.md`,
`veneer_opening_detail.md` and `engineering_review_2026-11-22/F_junction_veneer.md` stay the
oracles for the veneer tests, which run on the brick fixture.
