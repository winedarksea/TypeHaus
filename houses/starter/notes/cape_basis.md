# Cape basis: the starter's numbers, worked by hand

**House:** starter. **Written:** 2026-12-19 (Cape plan P7, Wave 6-B).
**Method:** every number below is worked from the plan source (`plan/*.py`) and the code
table, not copied from `haus check`. Each section ends with **Engine:** the matching finding,
and says where the two differ. Companions: `cape_open_reads.md` (the reads),
`sources_makers.md` (maker rows), `docs/local-code-notes/mn-*-cape-paraphrase.md` (tables).

Datums (`manifest.py`): basement slab top −105.375", main joist top 0, upper joist top
109.75". Grade −24". Walls are 26' × 36' to the outside stud face (node lines).

## 1. Stairs (R311.7.5)

| | ST-MAIN | ST-BSMT |
|---|---|---|
| Bottom walking surface | 0 + ¾ ply + 0.12 vinyl = 0.87" | slab −105.375" |
| Top walking surface | 109.75 + ¾ ply + ¾ oak = 111.25" | 0.87" |
| Total rise | 110.38" | 106.245" |
| Risers | 15 → **7.359"** | 14 → **7.589"** |
| Treads × going | 14 × 10" = 140" (= FO-UP-STAIR, 174⅜→314⅜) | 13 × 10" = 130" (FO 131⅝") |

Both under R311.7.5.1's 7¾" and at R311.7.5.2's 10". Headroom (R311.7.2): FS-UPPER's
underside is 109.75 − 11.875 = 97.875" (gypsum unmodelled; 97.375" with it); the nosing line
at the well's east header is 0.87 + 7.36 = 8.23", so 89.6" = **7.47'** (7.43' under the board),
over 6'-8".

**Engine:** 7.36" / 7.59", headroom 7.47'. Agrees. The old `main.py` comment said 7 5/16" and
7 1/2"; corrected to the worked values.

## 2. Upper rooms under the slope (R305.1.1, R304.3)

RF-MAIN is 12:12. The 2x12 is 11.25" deep, so 15.91" plumb. The lining under it is 2½"
polyiso, ¾" strapping and ½" gypsum: 3.75" square, so **5.30" plumb**. The knee-wall plate top
is 127.75". The subfloor is at 110.5".

The seat is the variable. With a full 5½" bird's-mouth, the rafter's underside meets the plate
top at the plate's inside edge. Measured from the outside stud face, the finished ceiling is
then h(d) = d + 6.45" above the subfloor:

- 5'-0" falls at d = 53.6";
- 7'-0" falls at d = 77.6";
- the 8'-0" flat (`flat_at` 96.75" + datum − subfloor = 96") starts at d = 89.6".

BED 2 is 126.75" wide in x: 6" to 132.75", the half-thickness of W-210's 6½" wall. It is
312 − 12 = 300" in y, between gypsum faces, so **264.1 sf**.

| | Hand, full seat | Engine seat (2½") |
|---|---|---|
| ≥ 5'-0" | (312 − 2·53.6) × 126.75 / 144 = **180 sf** | 185 sf |
| ≥ 7'-0" | (312 − 2·77.6) × 126.75 / 144 = **138 sf** | 142 sf |

R305.1.1 needs 50% of the 70 sf required area at 7'. Both readings pass by about 4×.

**Engine:** R305 reports 185 / 142 sf. Its rafter carries a 2½" seat run
(`seat.seat_run_m` = 0.0635), which lifts the plane 3" over a full-width seat. That accounts
for the whole gap.

R303.1's R304.3 deduction reads differently: "264 sf of deck less 68 sf raking below 5'-0"".
68 sf is a 38.6" strip each side, about 5¼" lower than the finished-ceiling line. That is the
rafter underside without the 5.30" lining. Hand, off the finished ceiling: 264 − 180 =
**84 sf** deducted (78 sf at the engine's seat). R303.1 still passes: 8% of 180 is 14.4 sf,
against 20 sf of glass.

## 3. Ridge, posts and load path

Each ridge segment carries half of each rafter's span. That is ~6.4' a side between the plate
and the beam, read as **13'** of roof.

- **Snow.** Minn. R. 1309.0301 fn: 0.7 × Pg 50 = 35 psf. No Cs slope reduction is taken (at
  45° it would be 0.625).
- **Dead load, per sloped sf:**
  - shingles 2.5, ⅝ OSB 2.0, underlayment 0.2;
  - 2x12 @16" 2.9, R-38C 0.8, 2½" polyiso 0.4;
  - strapping 0.3, ½" gypsum 2.2.

  That totals ≈ **11.3 psf sloped = 16.0 psf horizontal** (× √2).
- **Beam self-weight.** 2-ply 1¾ × 11⅞ LVL ≈ 12 plf.

w = 13 × (35 + 16.0) + 12 = **675 plf**. The roof.py comment uses 650 plf, taking 15 psf as
horizontal.

| Segment | Span read | TJ-9000 p.14 capacity | Hand w | Ratio |
|---|---|---|---|---|
| BM-RIDGE-W, -E | 133¼" c/c (12' row) | 1,128 plf | 675 | 0.60 |
| BM-RIDGE-C | 160" c/c (14' row) | 734 plf (L/240) | 675 | **0.92** |

**Basis, resolved 2026-12-19.** The assembly's layers are thicknesses measured square to the
slope, so its weight is per *sloped* sf: 11.3 psf, 16.0 psf in plan. A flat 15 psf read per
sloped sf (743 plf, 1.01) is not this roof. The demand is derived, not authored:
`structural.ridge_published_span` takes D 15 + S 35 psf over 14.33' of plan to the eave tails,
**717 plf**, BM-RIDGE-C at **0.98** of 734. That bounds the hand's 675: the extra 1.33' of
tributary outweighs the 1 psf of dead load and the 12 plf of beam. The roof.py comment's 650 is
gone. No member change.

### Post loads at 675 plf (simple spans)

- **PO-RIDGE-W and -E:** 675 × (133.25/2 + 2.75)/12 = **3.90 k**. Add the 12" rake ladder if
  the ridge cantilevers to carry it: +0.7 k.
- **PO-RIDGE-CW and -CE:** 675 × (133.25/2 + 160/2)/12 = **8.25 k**.

The post species and grade are not authored. For a 6x6 DF-L No. 2 P&T (NDS: Fc 700, Emin
470 ksi), unbraced over its 158.9" (deck 110.5" to beam soffit 269.4"):

- le/d = 28.9, FcE = 0.822 × 470,000 / 28.9² = 463 psi;
- Fc* = 700 × 1.15 = 805 psi, Cp = 0.484;
- P' = 390 psi × 30.25 in² = **11.8 k**, ratio 0.70.

A grade with Fc ≤ ~500 psi fails. The posts now name it: `assembly="POST_DFL_NO2"` (6x6 DF-L
No. 2 P&T, dry). **Engine:** `ridge_post/PO-RIDGE-CW` and `-CE` (NDS §3.7.1, Table 4D) grade
**8,849 lb** (717 plf × (11.10 + 13.33)/2 + 91 lb of post) against **11,790 lb**, **0.75**;
the end posts 4,071 lb, 0.35. A post with no grade is INCOMPLETE.

### Path

1. PO-RIDGE-CW at x = 136" lands on the W-110/W-111 junction. PO-RIDGE-CE at x = 296" lands
   on W-112/W-113. Both need squash blocks in FS-UPPER.
2. Down to FS-MAIN, then BM-MAIN (3-ply LVL), which sits on W-B-STR-S (x 136 → 304⅜").
3. FT-B-STR-S, 24" × 10".
4. The end posts ride the gable walls into W-104 and W-102 and the perimeter pours.

### FT-B-STR-S, by hand

- Line load on the bearing line:
  - main floor 13' × (40 + 10) = 650 plf;
  - upper floor 13' × (30 + 10) = 520 plf;
  - walls ≈ 100 plf;
  - total 1,270 plf.
- Over the wall's 14.03': 17.8 k.
- Two posts: 16.5 k.
- BM-MAIN's outer spans: 1,270 × (11.08 + 10.38)/2 = 13.6 k.
- Σ ≈ **47.9 k** over 28.1 sf = **1,705 psf** average.

That passes 2,000 psf and fails IRC Table R401.4.1's 1,500 psf for CL/ML. The x = 136" end
takes ~15.6 k (post + west span) at the wall's open end.

**Resolved 2026-12-19.** With no soils report the site states `soil_class="ML"`, R401.4.1's
1,500 psf row (R404 keeps its 45 psf/ft column). The perimeter strips still pass Table
R403.1(1) (20" against 19"). FT-B-STR-S is now **40" × 18"** (18" keeps the plain strip's
projection, 17¼", under T). Its hand load is 47.9 k + 10.5 k of footing = 58.4 k over 46.8 sf =
**1,248 psf**. `structural.footing_size` now hands a strip a girder bears on to
`girder_footing/FT-B-STR-S`. That record is a bound: both floors at 40 + 10 psf over 13', and
BM-MAIN's outer spans at 5/8 (continuous over the wall). It reads **67.3 k, 1,439 psf, 0.96**.
FT-B-STR-N, which carries no girder, is read on Table R403.1(1) and widened to 20" × 9".
BM-MAIN itself is still graded by no check.

## 4. Valleys (DM-S into RF-MAIN)

Both roofs are 12:12. The dormer ridge is at x = 263⅝", and its eaves (12" past the cheeks)
are at x = 219¼" and 308".

- RF-MAIN's plane: z = 141.16 + y.
- RF-DM-S's plane: z = 255.20 − |x − 263.625|.

They meet on y = 114.04 − |dx|:

- foot at the dormer eave (|dx| = 44.375): y = 69.66";
- head at the dormer ridge: y = 114.04".

Each valley is 44.375 × √2 = 62.75" in plan, rising 44.375", so √(62.75² + 44.375²) =
**76.9" = 6.40 LF**. Two valleys = **12.8 LF**, lined 24" wide with the 36" ice band.

**Engine:** 12.8 LF. Agrees.

## 5. Dormer roof opening: header and trimmers (R802.9)

The cheek walls' outside stud faces are 231¼" and 296" (64¾" apart). The trimmers stand clear
of the cheeks' ZIP, siding and step flashing: inside faces at 227.65" and 299.60". That gives
a header span of **71.95" = 6.00 ft**.

R802.9:

- over 4 ft, the header and trimmers are doubled: 2-ply and 2-ply;
- hangers are needed only *over* 6 ft, and 71.95" is under it by 0.05".

The header sits at y ≈ 79–80", above the cheeks' 76" back end.

**Engine:** "6.0 ft header, 2-ply header and 2-ply trimmers, no hanger". Agrees, but on a
0.05" margin. A ¼" move of either trimmer, or a reader that measures the header's
centre-to-centre (73.5"), flips it to *hangers required*. Specify the two hangers: they cost
less than the argument. **Open:** the engine has no way to declare a roof-opening hanger
(`roof_opening.py` frames none), so it lives here as a field instruction: face-mount hangers
on the header ends and the trimmers.

### Main-storey headers (R602.7)

D-101 is a 2-2x12 over 38.2" clear (~3.4' with bearing). The wall carries:

- roof 7.83' × (35 + 15) = 392 plf;
- upper floor 6.5' × 40 = 260 plf;
- knee wall ≈ 20 plf.

That is ≈ 672 plf. M = 672 × 3.4² / 8 = 971 lb-ft. fb = 11,650 / 63.3 = **184 psi**, against
SPF No. 2's 875 × 1.15 = 1,006 psi (ratio 0.18). The reaction is 1.14 k. One jack bears
8.25 in² × 425 = 3.5 k, so R602.7(1)'s NJ 3 (the 36' width column, the next above 26') is
what governs.

## 6. Attic ventilation, per bay (R806.2, R806.3)

The intake path per 16" bay is the lesser of the soffit panel and the baffle.

- **Soffit panel:** 10.7 in²/LF, as rated off the panel → 14.3 in² per bay.
- **Baffle (was):** OC Raft-R-Mate, 22.3 in² per 22½" vent, halved as a house standard →
  11.15 in², 8.36 in²/LF. Two eaves gave 22.3 in² against 24.0 of ridge, 0.93×.
- **Baffle (now, 2026-12-19):** Brentwood AccuVent ACBP11754, 1½" × 14½" for 16" o.c.,
  15.5 in² published. The soffit's **14.3 in²** now governs each bay.
- **Ridge:** 18 in²/LF → 24.0 in² per bay.

Per bay, two eaves give **28.6 in²** against 24.0 of ridge: **1.19×**, so decision 20 holds on
RF-MAIN. RF-DM-S's 12" soffit gives 7.4 in² a bay, 14.8 against 24.0, so it is still short per
bay. On the whole roof, 839 in² of intake meets 762 of exhaust.

| Run | LF | in²/LF | NFA |
|---|---|---|---|
| RF-MAIN eaves (baffle) | 72.4 | 8.36 | 605 |
| RF-MAIN ridge | 36.0 | 18.0 | 648 |
| RF-DM-S eaves (soffit, narrower) | 11.6 | 5.55 | 64 |
| RF-DM-S ridge | 6.33 | 18.0 | 114 |
| **Total** | | | **1,431 in²** |

- The upper share is 762 / 1,431 = **53%**. That is outside R806.2's 40–50% band, so the
  1/300 exception is not available, and 1/150 governs.
- The required NFA is 1/150 of the vented area:
  - on the horizontal attic floor (936 sf + 48 sf dormer), 945 in²;
  - on the sloped ceiling area the engine uses (1,372 sf), 1,317 in².
- 1,431 in² passes both.

The table above is the old baffle. With AccuVent the RF-MAIN eaves read 72.4 × 10.7 = 775, and
the total is **1,601 in²**. The upper share is 762 / 1,601 = 48%, inside the band.

**Engine:** 1,601 in². It now caps each roof's soffit rate at its baffle's per-bay rating (the
narrowest element, `attic_ventilation._vent_areas`). It read 1,432 at the old baffle, the same
as the hand. R806.3: 1½" of channel over the 9¾" fill. Agrees.

## 7. Ice barrier (R905.1.2, MN Table R301.2(1) "Yes")

- **RF-MAIN:** the barrier runs from the eave edge to 24" inside the exterior wall line,
  16 + 24 = 40" horizontal × √2 = **56.6" up the slope**.
- **RF-DM-S:** (12 + 24) × √2 = **50.9"**.

LF at the eave:

- north 38' (36' + two 12" rakes);
- south 38', of which the 6.0' under the dormer front is only the 22.6" overhang;
- the dormer's two eaves, 81.7" each (y −12 → 69.66").

Area ≈ 181 + 163 + 58 sf, plus the valleys' 36" band (38 sf), ≈ **440 sf**.

**Engine:** 57" and 51". Agrees with the code.

The maker is stricter. OC's instructions (`sources_makers.md`) want 24" inside the *interior*
wall line, which is ~6.4" further: (16 + 6.4 + 24) × √2 = **65.6"**. That is the two courses
OC itself expects. **Not graded:** the engine reads R905.1.2's exterior line only. The crew
should lay to 66".

## 8. Step flashing (R905.2.8.3, R903.2.1)

- **Run up each cheek.** The step flashing runs from the apron at the dormer front (y ≈ 0) up
  to where the cheek disappears under the dormer's eave framing. That is the cheek plate top
  (207"), which the main roof surface (≈ 142.4 + y) reaches at y ≈ 65". The dormer eave meets
  the main roof at y = 69.66".
- **Length.** Taking the run to ~70" plan gives 99" up the slope. At OC Duration's 5⅝"
  exposure that is 99 / 5.625 = 17.6 → 18 courses, +1 = **19 pieces per cheek**, 38 in all.
- **Apron.** The house standard is 5" up the wall and 4" on the roof, over the front's 64¾" +
  cladding ≈ 2 × 36".

**Engine:** 21 per cheek over 112" (79" plan). It runs the cheek's full 76" depth plus its
cladding, past the point where the dormer's eave covers the joint. The difference is +2
pieces a side, which is harmless (over-flashing) but is not the joint. The apron matches.

## 9. R-value stacks (1322 / 2012 IECC Table R402.1.1, CZ 6–7)

| Assembly | Stack (nominal) | Required |
|---|---|---|
| Sloped roof | R-38C at 9.75" (38/10.25 × 9.75 = 36.1) + 2½" foil polyiso @ 6.0 = 15.0 → **R-51.1** | R-49 |
| Flat attic | 15" blown FG @ 2.5 = 37.5 + polyiso 15.0 → **R-52.5** | R-49 |
| Above-grade wall | R-20 kraft batt in 2x6 → **R-20** | R-20 or 13+5 |
| Basement wall | 2½" TSX-8500 = **R-16.7 ci** (ESR-1864) | R-15 ci or R-19 cavity |
| Windows | Andersen 100, **U-0.28** (decision 38) | U-0.32 |
| Rim band | 2" FROTH-PAK ccSPF ≈ R-12 + 1⅛" rim ≈ R-1.4 → **≈ R-13** | R-20 (it is wall) |

**Engine:** 51.1 / 52.6 / 20 / 18.2 (concrete and films counted) agree.

Two disagreements:

1. The engine's window rows read **U-0.25**. The library's `WINDOW_TYPES_16_INCH_MODULE` is
   not decision 38's product. `preferences.toml` now says 0.28, and both pass 0.32.
2. **The rim band is not in `energy_prescriptive`.** On the component path it is short of
   R-20. It passes only through the UA trade-off (R402.1.4), which the roof and windows
   easily cover, or with 3" of foam.

## 10. Conditioned floor area

Each storey is 26 × 36 = 936 sf to the outside stud face or pour. Each stair well is deducted
on the storey it pierces:

- main: FO-BSMT-STAIR, 131.625 × 37.125 = 33.9 sf;
- upper: FO-UP-STAIR, 140 × 36.25 = 35.2 sf.

CFA = 936 + 902.1 + 900.8 = **2,739 sf**, with the unfinished basement in, as 1346.0501 and
R403.5.2 both say.

**Engine:** 2,748 sf (936 + 907 + 905). That is a 9 sf (0.3%) difference in the well
deduction, and neither result below moves.

## 11. Whole-house ventilation (1322.0403, R403.5.2)

Bedrooms: BED 1 (main), BED 2 and BED 3 → 3.

- Total = 0.02 × 2,739 + 15 × (3 + 1) = 54.8 + 60 = **114.8 → 115 cfm**.
- Continuous = total / 2 = **57.4 cfm**, at least 40.

The ERV runs 115 cfm continuously, under the B130E65's 119 cfm at 0.4" (`sources_makers.md`).

**Engine:** 115 / 57. Agrees.

## 12. Makeup air (Minn. R. 1346.0501, Table 501.4.1)

- **Column.** The GM9S96 is direct vent and the Rheem PV is power vent, so the column is
  **A**: 0.15 cfm/sf, with no 2c term.
- **1a × 1b:** 0.15 × 2,739 = **410.9 cfm**.
- **2a, the dryer:** 135 cfm.
- **2b, 80% of the largest exhaust:** the Broan BUEZ330SS hood at 260 cfm (larger than Bath 2's
  80 cfm fan) → 0.8 × 260 = 208.
- **Makeup** = 343 − 411 = **−68 cfm**: none required.

The answer flips at a CFA under 343 / 0.15 = 2,287 sf, or a hood over (411 − 135) / 0.8 =
**345 cfm**. A 3" passive opening covers up to 36 cfm past it (Table 501.4.2, column A).

**Engine:** 343 − 412 = −69, none. Agrees.

## 13. Termination clearances

The furnace is 40 kBtu/h direct vent, so it falls in IFGC Table 503.8's > 10k–50k row:
**9"**. The power-vent water heater is IFGC 503.8 item 2: **4 ft below or beside, or 1 ft
above**, any door, operable window or gravity inlet. Item 3 puts it 3 ft above a forced-air
inlet within 10 ft. Grade is −24". Terminals are at +6", so **30" over grade**.

| Terminal | Where | Nearest opening | Hand | Needs |
|---|---|---|---|---|
| FURN-EX | W-101W, x = 100" | WIN-101 jamb x = 77.5", sill +32" | 21" beside (edge) | 9" (maker 12") ✓ |
| FURN-IN | W-101W, x = 112" | D-101 jamb x = 156.9" | 43" | — ✓ |
| WH-EX | W-104S, y = 140" (16" from the N corner) | WIN-102 far jamb y = 89.5" | **50.5" beside** | 48" ✓ |
| WH-EX | | WIN-101 (50.5", 0) | √(50.5² + 140²) = 148.8" | 48" ✓ |
| Dryer hood | W-101, x = 272" | WIN-105 jamb x = 346.5" | 74" | 36" (IMC 501.3.1) ✓ |
| ERV-EA | W-101, x = 264" | D-101 jamb x = 195" | 69" | 36" ✓ |

Two flags the engine passes:

- **WH-EX to FURN-IN was √(112² + 11²) = 112.5" = 9.4 ft, at the same height.** IFGC 503.8
  item 3 puts the WH terminal 3 ft *above* a "forced air inlet" within 10 ft. The engine reads
  a burner's combustion-air intake as not one, but the 10 ft line is the safe reading, so the
  terminal moved. The earlier "7" north" figure was wrong: at y = 18" the distance is still
  9.45 ft. The clear 10 ft line needs y ≥ 43", and the window jamb holds the wall's south
  stretch to 14.5", so the terminal now sits at the north end: **y = 140"**, √(112² + 140²)
  = 179" = **14.9 ft** from FURN-IN on its wall line (the engine's centres read 15.4 ft), and 50.5" clear of
  WIN-102's far jamb. Still 30" over grade, same height as the furnace terminals. No vent pipe
  run is modelled for the WH, only the terminal.
- **ERV intake height.** EQ-M-HOOD-ERV-OA's base is at +12" (**36" over grade**, the
  opening's bottom), and its centre at +17" reads **41"**. Before, the base was at +8"
  (32" over grade), and the engine's 37" centre hid it. The OA duct's outdoor leg is raised
  4" to match (basement datum 122.375"). Its 2x10 sleeper became a 2x14 (13.25"), so the
  saddle still bears on the same deck, now at a 14" invert.

## 14. DWV: fixture units and the building sewer (MN 4714 = 2018 UPC)

Table 702.1 (private):

| Fixture | DFU |
|---|---|
| tub/shower ×2 | 2 + 2 |
| WC 1.6 gpf ×2 | 3 + 3 |
| lavatory ×2 | 1 + 1 |
| kitchen sink | 2 |
| **Modelled fixtures** | **14** |
| dishwasher (Table 702.1 lists it, 2) | +2 |
| clothes washer standpipe (not modelled) | +3 |
| **As built** | **19** |

Table 703.2, horizontal: 3" carries 35 DFU. 710.1 keeps a WC off anything under 3". The 4"
building drain and sewer (PR-B-BLDG-DRAIN) are over-sized by one step at 14 or at 19.

- **Sewer.** The run is 30' to the main at the street line, from the 7'-deep entry. At ¼"/ft
  it drops 7½".
- **Vent aggregate (UPC 904.1).** The one 3" stack (7.07 in²) equals the area of a 3"
  required sewer. That holds at 19 DFU too.

**Engine:** 14 DFU. It counts only fixtures: the dishwasher is an Appliance, and the washer
has no standpipe yet (the open UNKNOWN in `CLAUDE.md`). Every size still holds at 19.

## 15. Braced wall lengths (R602.10, CS-WSP, V_ult 115, Exp. B)

The base lengths are from Table R602.10.3(1)'s CS-WSP column, as transcribed in
`houses/catlin/notes/wall_bracing_layout.md`:

- first of two: 9.0' at 30' spacing, 11.5' at 40';
- top of two: 4.5' / 6.0'.

The W-101/W-103 lines are 26' apart (the 30' column), and W-102/W-104 are 36' (40').

**The factor that differs: eave-to-ridge (item 2).** It is measured from the eave wall's top
plate: the knee-wall plate at 127.75" to the ridge's top at ≈ 297", which is **14.1'** → the
15' row. That is roof-only ×1.30 on the upper storey and roof + 1 floor ×1.15 on the main.
Story height (item 3) is 8'-1⅞" main → 9' row ×0.95, and the knee walls → 8' row ×0.90. Item
8's ×2.0 applies where the engine found unblocked 4x9 joints.

| Line | Provided (sum of panels) | Hand required | Engine required |
|---|---|---|---|
| main W-101 | 50.5 + 58.5 + 100.75 + 50.5 + 58.5 = 318.75" = **26.56'** | 9.0 × 1.15 × 0.95 = **9.83'** | 9.83' |
| main W-103 | 25.25 + 80 + 80 + 50.5 + 58.5 = **24.52'** | **9.83'** | 9.83' |
| main W-102, W-104 | 66.5 + 133 + 58.5 = **21.50'** (W-104: 2 × (66.5 + 62.5), the same) | 11.5 × 1.15 × 0.95 = **12.56'** | 12.56' |
| upper W-101 | knee walls 136 + 95.25 + 136 = **30.60'** | 4.5 × 1.30 × 0.90 × 2.0 = **10.53'** | 10.53' |
| upper W-103 | 136 + 100 + 136 = **31.00'** | 4.5 × 1.30 × 0.90 = **5.27'** | 5.27' |
| upper W-102, W-104 | 97 + 29 + 33 + 93 = **21.00'** | 6.0 × 1.30 × 0.90 × 2.0 = **14.04'** | 14.04' |

Every line passes; the tightest is upper W-102/104 at 1.50×.

**Engine (fixed 2026-12-19):** item 2 is now measured from the plate the roof's eave bears on
(`Roof.bearing_refs`), not from the highest top-storey plate, which here is a raked gable plate.
It reads ×1.30 upper and ×1.15 main, the hand's figures. Catlin's datum, its second-storey
plate, is unchanged.

## 16. Rafter span (R802.4)

The clear span between bearings runs from the knee wall's plate (inside edge, y = 5.5") to the
ridge beam's face (156 − 1.75 = 154.25"): **148.75" = 12.4'**. The allowance for a 2x12 SPF #2
@ 16", Pg 50 is 16.3'.

**Engine:** 14.3'. That is eave edge (y = −16") to ridge centre, so it counts the overhang as
span. That is conservative, and both pass.
