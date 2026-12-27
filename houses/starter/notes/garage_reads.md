# Garage reads: codes, header, drift (decisions 171, 174)

Read 2026-12-20. "Quoted" is page text as fetched, not checked against a printed book.
Minnesota text: revisor.mn.gov Minn. R. 1309 and UpCodes' Minnesota IRC 2018.

## 1. Code text
- **R302.5.1 (MN).** Garage door to the dwelling: 1 3/8" solid wood, solid or honeycomb steel,
  or 20-minute. No self-closing sentence in the MN text; D-108's closer is the house's own.
- **R302.5.2.** Ducts in the garage: No. 26 gage steel, no openings into the garage.
- **R302.6 (MN).** 1/2" gypsum on the garage side toward the residence and its attic; 5/8" Type X
  only under a habitable room.
- **R309.1 (MN).** The MN text lists allowed surfaces (concrete, asphalt, gravel...) and, as read,
  has no slope sentence. The 1/8"/ft fall is kept from the base IRC.
- **R401.2, R403.1.** Footings bear on "undisturbed natural soils or engineered fill".
- **R506.2.1.** Fill "shall not exceed 24 inches for clean sand or gravel and 8 inches for earth",
  "except where approved". R506.2.3 exception 1: no vapour retarder under a garage.
- **R903.2.1 (MN).** A kick-out where the eave of a sloped roof meets a vertical sidewall, at
  least 2 1/2" long. R905.2.8.3: step flashing 4" x 4", its leg under the siding.
- **R602.10, method CS-G** (UpCodes, Minnesota IRC 2018, read 2026-12-24). Table R602.10.4: beside
  a garage door, "supporting gable end wall or roof load only", on one wall of the garage, header
  per Table R602.7(1), 3/8" panel least, nailed as CS-WSP. R602.10.4.3: 1/2" gypsum on the
  inside, or the omitted-gypsum factor. R602.10.4.4: horizontal joints over blocking; only WSP and
  CS-WSP may leave it out. Table R602.10.5: 24" at 8 ft, 27" at 9 ft, so 24.3" at 97 1/8".
- **Figure R602.10.7** (same reading). All five end conditions are drawn at an outside corner. None
  shows a line that butts the face of another wall. W-1G-S butts W-102 through 1/2" gypsum and 1/2"
  foam, so W-102 is not its return panel. The west pier takes the figure's 800 lb hold-down: HTT4
  over a cast-in SSTB16, 2,580 lb.
- **ICC-ES ESR-3373** (ZIP R-sheathing, reissued June 2025). Table 1 makes the R-3 panel a WSP
  panel on Douglas fir-larch. Table 2 note 3 multiplies the engineered shear by 1 - (0.50 - SG):
  0.92 on SPF, SG 0.42. Counting 0.92 of each panel's length is our reading, not the maker's.
- **Not read:** R317.1, R609.4, the NEC garage sections beyond a secondary read of 210.8(A)(2).

## 2. Fill under the slab
SL-G-FLOOR stands over EX-HOUSE's refilled over-dig near the house: 94" at the wall. Earth stops
at 8", so the refill inside the frost walls (24' x 22') is #57 stone in 8" lifts: 37.9 cy. Past
24" the building official approves it. `BackfillZone.approval` stays empty until that is in hand,
so `code.R506_2_1_slab_fill` stays UNKNOWN.

## 3. Overhead-door headers
Boise Cascade VERSA-LAM 1.7 2650 Eastern Header Guide (06/2009, rev 07/21/2011) p.7, "Garage Door
and Other Roof Headers", 40 psf snow (115%) + 15 dead, 9'-3" clear, 36'-0" structure width: 3 1/2"
x 8 5/8" on two trimmers (3" bearing), L/240 and L/180, 2' overhang, dry, uniform load; two 1 3/4"
plies allowed, p.22 nailing 2 rows 16d @ 12". The plan carries 2-ply 9 1/4", two jacks each side.
- Row's own load: (40 + 15) x (18' + 2') = **1,100 plf**.
- D-G1, the door nearer the house: 11' tributary. Dead 15 x 11 = 165. Snow 42 x 11 = 462. Drift
  (§4) starts 2.9' and ends 10.1' from the wall over this opening: 51.7 x 7.2/10.1 = 37 psf, x 7.2'
  / 2 / 9' = mean 14.8 psf, x 11 = 163. **790 plf**, 0.72.
- With the 2' overhang on the demand too: (15 + 42 + 14.8) x 13 = 933 plf, still under.
- D-G2, clear of the drift: 627 plf, 0.57.
- **The eave tail is the header's too** (2026-12-26; the lines above stop at the wall). By moments about the far
  wall, 1' past a 22' span: 11 + 1 + 1²/44 = 12.02'. D-G1 180 + 505 + 178 = **863 plf**, 0.79; D-G2 685 plf, 0.62.
- **For the official.** CS-G asks for a header from Table R602.7(1). No row there fits a 3 1/2" wall
  at this span and snow, so this one is the LVL maker's. If refused: method CS-PF with one 24 ft LVL.

## 4. Step drift off the house (oracle for `resolve/step_drift.py`)
ASCE 7-16 §7.7.1. The primary text was not available. The height formula, density and w = 4 h_d
are read from FEMA's roof snowdrift guide (Aug 2019), which cites it. The 25' least fetch, the 0.75
windward share, the 30 pcf cap, the h_d > h_c width and the h_c/h_b < 0.2 exemption are recalled,
not read; none governs here.
- p_g = 50. Garage p_f = 0.7 x 1.2 x 50 = 42 psf. Density 0.13 x 50 + 14 = 20.5 pcf. h_b = 2.05'.
- Leeward fetch: RF-MAIN's 38.0' (36' + two 12" rakes).
  h_d = 0.43 x 38^(1/3) x 60^(1/4) - 1.5 = 0.43 x 3.362 x 2.783 - 1.5 = **2.52'**.
- Windward: 25' fetch, 0.75 x (0.43 x 2.924 x 2.783 - 1.5) = 1.50'. Leeward governs.
- h_c is over 9', so h_d stands. Peak 2.52 x 20.5 = **51.7 psf** at the wall, zero at
  4 x 2.52 = **10.1'**. It adds to the balanced 42 psf.
- The trusses run square to the house wall's slope line, so each carries its own drift ordinate;
  S-001 prints them for the supplier.
- One face line, one drift: W-102, W-202 and W-202N stack here. A roof in a corner takes one per
  face, each off the roof length square to it, and the larger at any point (not the sum). For a 50' x
  44' roof over that corner: 0.43 x 3.684 x 2.783 - 1.5 = 2.91' and 0.43 x 3.530 x 2.783 - 1.5 = 2.73'.

## 5. Soil under the 12" pier
The pier between the doors carries half of each header. Loads at the wall take 12/11 for the 1' eave.
- Roof: 790 x 12/11 = 862 plf, 627 x 12/11 = 684 plf. 862 x 4.5 + 684 x 4.5 + 684 x 1.0 = 7,640 lb. The
  drift is taken level over D-G1, which puts more on this pier than its slope does.
- Header, pier and door weight about 500 lb, stub of stem 97 lb: **8,240 lb** on the dropped stem.
- Stem from -2'-1" to the footing's bottom at -6'-4": 51". At 45 degrees 12" becomes 12 + 2 x 51 =
  114" = 9.5'. It ends short of the step in the footing (x 520") and of both other piers.
- 8,240 / 9.5 = 867 plf. Stem 358, footing 133, soil on the toes 287. 1,645 plf / 1.333' =
  **1,234 psf**, under 1,500 psf. No wider footing.
- The stem can spread it: 867 plf on a 4.25' cantilever = 94,000 in-lb on 8" x 43" of plain concrete
  (S 2,465 in3) = 38 psi, x 1.6 = 61 psi, under 0.6 x 5 x sqrt(5,000) = 212 psi.
- The east pier, one-sided, comes to about 1,180 psf.
