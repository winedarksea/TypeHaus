# Wall headers against IRC 2018 Table R602.7 — hand-worked oracle

Oracle for `structural.header_span` and the solver's header choice
(`resolve/framing/header_tables.py`, `resolve/header_loads.py`,
`resolve/framing/header_choice.py`; decision #116). Worked by hand from the plan source and the
printed table, 2026-11-06. `tests/test_header_spans.py` pins these numbers.

## Basis

- **Table:** IRC 2018 R602.7(1) (exterior bearing walls) and R602.7(2) (interior bearing walls),
  as adopted by Minnesota (UpCodes). The 2021 tables are identical cell for cell; the 2015
  edition is not (its widths are 20/28/36' and its spans longer). Sources in the
  `header_tables.py` docstring.
- **Site:** ground snow 50 psf (`project.site.ground_snow_load_psf`) → the 50 psf column.
- **Building width:** `RF-HOUSE` bears on `W-A-E1`/`-E2` (x = 432") and `W-A-W1`/`-W1B` (x = 0);
  the ridge runs y, so the width is 432" = 36'-0" → the 36' column (note c; no interpolation,
  the next column that covers).
- **Note f (R602.7(2): note e):** a header whose top carries cripple studs is not laterally
  braced, and a 2x8/2x10/2x12 span is multiplied by 0.70. Every catlin bearing header sits
  13–18" under its plates, so every one carries cripples. A 2-2x6 is not named by the note
  and keeps its printed span — which is why the house's 2-2x8 minimum can need more than the
  code minimum does.
- **Clear span:** between the trimmers, i.e. the RO (a pocket's 2W + 1").
- **A floor's bearing ref is a LINE** (2026-11-06 review): the floor framing cuts its joists at
  the named wall's line coordinate across the whole deck, so a floor loads every wall of that
  storey on the line, named or not. `FS-ATTIC` names only `W-S-E2` on the east line, and its
  joists still land on `W-S-E1` and `W-S-E3` (checked against the resolved joist ends,
  x = 429.8").
- **A floor opening is not a load across its hole:** on a wall across its floor's joists it
  bears only where its trimmers land, at its outline's corners. A stair still counts along
  its whole width.
- **`HeaderStandard.min_bearing_header = "2-2x8"`** removes the 2-2x4 and 2-2x6 candidates. The
  gable-end windows author their 2-2x6 (§6).

## 1. WIN-M-LIV-E1 — `W-M-E1`, exterior, BEARING

- RO 27.5", head 82.281" above the main datum; plate underside 105.125" (108 1/8" plate top less
  the double plate). A 2-2x8 leaves 105.125 − 82.281 − 7.25 = 15.59" → head cripples → note f.
- Load: `FS-S-EAST` names `W-M-E1` directly; its bearing refs also name `W-M-C2` (interior) and
  `BM-M-HALL`, so it is a **center-bearing** floor. Above the span, `W-S-E1` stands on the line
  and `W-A-E1` above it carries `RF-HOUSE`. `FS-ATTIC` (center-bearing on `W-S-C1`) lands on
  `W-S-E1` by the line rule above — so this is read as **two center-bearing floors**. Conservative since
  2026-12-21: `FO-A-STAIR` cuts the attic joists from y 5.9" to 106.4", so over this span only
  `BM-S-VOID-E`'s own weight is left of that floor (§5c).
- Row: **"Roof, ceiling and two center-bearing floors"**, 50 psf, 36': 2-2x8 = 3'-3" = 39" ×
  0.70 = 27.3" < 27.5" (short by 0.2"), so the solver takes **2-2x10**: 3'-10" = 46" × 0.70 =
  **32.2"** ≥ 27.5" → PASS (27.5 / 32.2 = 0.85), **NJ 3**. A 2-2x10 still leaves 105.125 −
  82.281 − 9.25 = 13.6" of cripples, so note f stands.
- WIN-M-LIV-E2 (under `W-S-E2`) reads the same: 2-2x10, NJ 3. So do the west main windows
  `WIN-M-BED-W1`/`-W2` and `WIN-M-BATH2` (`FS-S-WEST` and `FS-ATTIC` on the x = 0 line).

## 2. WIN-S-BED1 — `W-S-E2`, exterior, BEARING

- RO 27.5", head 204.0", plate underside 225.125": a 2-2x8 leaves 13.9" → cripples → note f.
- Load: `FS-ATTIC` names `W-S-E2` (and `W-S-C1`, interior → center-bearing); `W-A-E2` above
  carries `RF-HOUSE`. One floor.
- Row: "Roof, ceiling and one center-bearing floor", 50 psf, 36': 2-2x8 45" × 0.70 = **31.5"**
  ≥ 27.5", **NJ 2** → PASS, 0.87.

## 3. D-B-SAUNA — `W-B-CS`, interior, BEARING → past R602.7 (§5 reads it)

- RO 26.24". Load: `FS-M-WEST` and `FS-M-EAST` both name `W-B-CS` — two half-decks, **one**
  floor level (center-bearing). Above: `W-M-C1` (on the x = 18' line `FS-S-WEST`/`-EAST` bear
  on, the second floor) → `W-S-C1` (named by `FS-ATTIC`, a third) → `W-A-C1`, which carries
  `RB-HOUSE`, `RF-HOUSE`'s ridge beam. So the span carries the roof and three floors, and is
  interior.
- R602.7 stops at two floors, R602.7(2) has no roof row, and R602.7(1) is for exterior walls.
  **No row**, for this and every door in the x = 18' centre stack (`D-B-GYM`, `D-M-BED2`,
  `D-M-STUDY`, `D-S-PLANT`, `D-S-SUITE`, `D-A-HALVES`). §5 answers each off Boise's guide.

## 4. D-M-LAUN — `W-M-HS3`, interior pocket, BEARING → Boise's published row (PASS)

Re-worked by hand 2026-11-07, after the owner moved the door 11 1/2" east (the 2026-11-06 read,
when the hanger stood inside the span, is in git history at c47b14082).

### 4a. What bears on it

Neither floor frames onto this line: `FS-S-WEST`'s trusses and `FS-ATTIC`'s joists both run in
x, parallel to it. What comes down is `FO-A-HALL`'s south trimmer, a 2-ply 1 3/4 x 11 7/8 LVL
(y = 268.0"/269.75", x 120..216") lying on `W-S-SN3`'s plate over this wall. `W-A-HALL-S` stands on
the pair's centre, y = 269" (268" until 2026-12-29), so no load below changes:

- **Uniform**, per foot: trimmer strip (30+12) x 0.67' = 28; `W-A-HALL-S` on the trimmer,
  <= 7.7' x 8.4 psf = 65; `W-S-SN3` 9.0' x 10 psf = 90; `FS-S-WEST`'s subfloor strip
  (40+12) x 0.67' = 35; cripples and board over the header ~10; the header 6 → **w ≈ 234,
  taken as 240 plf** (ASCE 7-16 Table C3.1-1a: 2x4 studs 4 psf, 1/2" gypsum 2.2 psf a face).
- **The point** is `BM-S-BATH-E`'s south end, on `W-S-SN3`'s plate beside the trimmer at x = 120"
  (`attic_studio.py`): 51.5" span (y 268..319.5"), `FS-ATTIC` cut ends at x = 120" (~4.9'
  tributary), 30 psf live + 12 dead, `W-A-BA-E` ~42 plf, 3 plies 18 plf:
  w = 42 x 4.9 + 42 + 18 = 266 plf x 4.29' = 1,141 lb → **P ≈ 570 lb** (605 lb at 40 + 10 psf,
  `center_beams.md`). It bears on `W-S-SN3`, so P comes straight down onto this wall at x = 120".

### 4b. Where it lands now

RO x = 121 1/2"..157 1/2" (`from_node("N-M-D1", 23 1/2")`), cavity 38 1/2" to x = 196".
Strike end, from the model: king x 117..118 1/2", jacks 118 1/2..121 1/2" (two since
2026-11-28, §4c), header bearing on the jacks. **The beam's x = 120" is the seam between the
jacks: the pack is under it** (and inside the 3-ply beam's 117 3/8..122 5/8" bearing above). P goes down the pack to
the floor; the header's clear span is 121 1/2..196", **L = 74.5" = 6.21'**, uniform only.

**Through the floor (decision 22, 2026-11-22).** `FS-S-WEST`'s trusses run in x at y = 256"/272",
parallel to this line, so nothing in the floor stood between `W-S-SN3`'s plate and this wall's top
plate. Two parts now do:

- **The point.** `P-S-SN3-SQUASH` (2026-11-07 review): a 4x4 block, 11 7/8" (top plate 108 1/8" to
  the 120" datum), at (120", 268 1/2"), clear of both chords (257 3/4" / 270 1/4"), 3" onto this
  wall's plate, centred on the king/jack seam. 570 / (3.5 x 3.5) = 47 psi on its end grain.
- **The uniform part (~240 plf).** `W-S-SN3` is a BEARING wall of continuous 2x6 studs
  (`INT_2X6_BRG_HALF`; it was staggered and "not bearing" until 2026-11-22, which contradicted
  `main.py` calling `W-M-HS3`/`HS4` BEARING for it). Under it, between the chords, lies a 1 1/4"
  LSL rim board on edge, full depth 11 7/8", x 131"..216" (`FS-S-WEST.reinforcements`, a
  `JoistReinforcement` sistered to the y=272 truss at y 269"..270 1/4"): TJ-8000 vertical load
  **5,400 plf** (`library/rim_boards.py`, ESR-1387 Table 4, 1 1/4" 1.3E) against **240 plf**, d/c
  **0.04**; 1.25" of it lies on the 3 1/2" plate. The squash block carries the line to x = 121 3/4",
  the strip from 131": the ladder's 16" module is met (121 3/4 -> 137 3/4). It starts at 131" so
  `ED-M-LAUNDRY-TRACK`'s bar (x = 128.4") keeps its 16" bay. It must go on TrimJoist's layout.
  `structural.stacked_line_ladder` PASSes: "carried by P-S-SN3-SQUASH, sister-0-0 (1.25x11.875 rim,
  TJ-8000 vertical 5,400 plf)". `W-S-SN2` (staggered, now authored NONBEARING) is off the ladder
  on an open-web deck: R502.4 asks parallel *bearing* partitions to be supported.

**R602.6 on the retyped wall.** A bearing 2x6 stud may be bored 40% = 2.20" (5/8" of stud left each
side). The widest bore through `W-S-SN3` is the 1 1/2" vents' 1.90" outside (`PR-S-SUITEBATH-VENT`,
`-LAV-VENT`, `-WC-VENT`): 0.86 of the limit, 1.80" of stud either side; nothing is 2" or larger.
`mep.run_through_stud` PASSes every one (`notes/framing_bore_limits.md` §2).

Pack in bearing on the bottom plate: (570 + header end 745) / (3 x 1.5 x 3.5) = 84 psi
against SPF Fc⊥ 425 psi — 0.20 (king and two jacks since 2026-11-28; 125 psi, 0.29, on one).

The engine reads the same: `resolve/header_loads.py` puts the trimmer's strip on this wall as
`FS-ATTIC` and puts `BM-S-BATH-E`'s end, which bears on `W-S-SN3`, at x = 120",
outside the span (`tests/test_header_spans.py`).

### 4c. The rows

- **R602.7 still has none.** R602.7(2) "One floor only", 36': 2-2x12 = 6'-3" x 0.70 (cripples)
  = 52.5" < 74.5"; a 3-ply does not fit a 2x4 wall.
- **Boise Cascade EWP, *VERSA-LAM 1.7 2650 Header Guide* (Eastern), 06/2009 r 07/21/2011, p.4,
  "3½" VERSA-LAM 1.7 2650 Header Look Up Tables"** (read from the PDF 2026-11-07): Door and
  Window Headers, **Floor - 1 Story, 40 PSF Live, 12 PSF Dead, Flush Joists**. The 6'-8" row
  reads 7" at 24'-0", 28'-0" and 32'-0", and p.4 publishes no 36' column. This was the
  authored read (the 32' row plus a load comparison, §4d) until 2026-11-28.
- **Authored since 2026-11-28: p.9, "Floor Beams"** (re-read from the PDF that day), 40 psf
  live + 12 psf dead, **36'-0" structure width, 8'-0" clear span: 3½" x 9½"**, a literal cell
  at the house's width. The cell is plain type, and the legend reads "Minimum End Bearing
  Lengths: 2 trimmer studs (3"). Bolded sizes require 3 trimmer studs (4½")." So it is a
  2-ply 9 1/2" LVL on **two jacks each end** (`header_jacks=2`, `min_bearing_in=3.0`). The row is
  a floor beam under half the structure width (~936 plf) against this header's ~240 plf. Page
  notes: L/360 live, L/240 total; uniform loading only; lateral support at each support and
  along the compression edge; roof framing on exterior walls only; dry use only; "Double 1¾"
  VERSA-LAM® 1.7 2650 may be substituted". The strike pack is now king x 117..118 1/2" and jacks
  118 1/2..121 1/2", still under the hanger at x = 120". p.3 publishes no 1 3/4" ply below 9 1/2"
(7 1/4" is a 1 1/2" width), so the member is **2-ply 1 3/4 x 9 1/2 VERSA-LAM**, the
smallest 1 3/4" depth, the `WIN-M-DINING-E` idiom (corrected 2026-11-08 from a 7 1/4" ply).

### 4d. Hand check against the row's own load

Row load at 32': 52 x 16 = 832 + 60 = 892 plf over 6'-8" (6.67'): M = 892 x 6.67² / 8 =
4,956 lb-ft, V = 892 x 6.67 / 2 = 2,973 lb. This header, w = 240 plf over 6.21':

    M = 240 x 6.21^2 / 8 = 1,157 lb-ft   (0.23 of the row)
    V = 240 x 6.21 / 2   =   745 lb      (0.25)
    Δ ∝ w L^4: (240 / 892) x (6.21 / 6.67)^4 = 0.20 of the row's

All under the row; the read is the row and the conditions, not this arithmetic. The p.9 cell
authored since 2026-11-28 is wider still: 52 x 18 = 936 plf over 8'-0", and 240 plf over 6.21'
is 0.16 of its moment.
`structural.header_prescriptive` grades it (6.21' <= 6.67', PASS) and refuses it while a point
load bears inside the span. `structural.header_span` steps aside for a published row.

## 5. The x = 18' stack, the niche and WIN-S-STUDY3 (2026-11-08)

Boise guide as in §4c, read from the PDF. Every row is 50 psf snow (115%), 15 dead, the 32'
column (the widest; 36' is the same load comparison as §4), not bolded (single trimmers). The
header-type columns the guide publishes for a ridge line are a load comparison: the rows are
trusses on an exterior wall. Member: 2-ply 1 3/4 x 9 1/2, p.3's smallest 1 3/4" depth.

### 5a. The rows

Tributary at x = 18': roof 18' at 15 + 35 psf = 900 plf; floors 18' at 12 + 40 (attic 30 live).

| opening | clear | carries | plf | row (3'-2") | row plf |
|---|---|---|---|---|---|
| D-A-HALVES | 34.2" | ridge + ~60 partition | 960 | p.4 Roof Only: 3 1/2" | 1,250 |
| D-S-PLANT, -SUITE | 32.2", 34.2" | + FS-ATTIC 756, wall ~90 | 1,746 | p.5 Roof Only + 1 Floor (no mid support): 4 3/8" | 2,082 |
| D-M-BED2, -STUDY | 34.2", 32.2" | + FS-S 936, walls ~150 | 2,742 | p.6 Roof + 2 Floors (no mid support): 5 1/4" | 2,994 |
| AO-M-FIRE-NICHE | 34.0" | roof 445 + FS-S-EAST 463 + FS-ATTIC 374 + walls ~190; + a point, below | 1,472 | the same p.6 row | 2,994 |

Row loads: 65 x 18 + 80; + 52 x 16; + 52 x 32 + 160 (two walls). The 2,994 back-checks p.3's
3 1/2 x 5 1/4 (M 3,761 lb-ft <= 3,892; V 3,436 lb <= 3,491) at 3'-2". On BED2/STUDY the floor
term is 1,692 against the row's 1,664; the roof term (900 vs 1,170) covers it. The check grades
span against the row and the load basis, so these numbers are the `condition`, not an input.

**The spiral beam's end** (`AO-M-FIRE-NICHE`, 2026-12-26). `BM-M-SPIRAL` lands 1,623 lb on `W-M-E1` at y = 69"
(`spiral_column_load.md` §5), on the two full-height kings south of the opening. The header starts at y =
69.5: the beam's north 3" is over its end, on the jack, outside the span. The attic joists that ended over the niche are gone (FS-ATTIC's 374 plf is
kept: conservative).

### 5b. D-B-SAUNA and D-B-GYM: a load table, not a header column

The header-type columns stop at Roof + 2 Floors; this stack carries three floors and 3,258 plf
passes that row's 2,994. So it reads the guide's **p.16 Floor Load Tables (100% Load
Duration)**, the Allowable Total Load in plf, which names no header type. Span is centre to
centre of supports, at the next tabulated span with no interpolation.
`checks/structural/published_line_load.py` reads `PublishedSpan.capacity_plf` against the
derived load; `header_prescriptive` supplies the load, jack count and centre-to-centre span.

Derived line load (`resolve/header_line_load.py`, `typehaus/loads.py`):

| source | D | L | S |
|---|---|---|---|
| roof, 18' at 15 D + 35 S | 270 | | 630 |
| three floors, 18' at 10 D + 40 L each | 540 | 2,160 | |
| walls above, 10 psf x (8.76 + 10 + 10)' | 288 | | |
| **total** | **1,098** | **2,160** | **630** |

D + L = **3,258 plf** governs (D + S 1,728; D + 0.75L + 0.75S 3,190). The floor table is 100%
duration, so the snow case is read conservatively as well. `main_floor_truss_basis.md` §5 reaches
3,205 with 12/15 dead and 30 psf attic live. The full D + L + S sum, 3,888, is not a load
combination.

**2026-12-25, walls above by their own layers.** The engine now weighs every wall in the stack
(before, one with an unweighed board fell back to 10 psf, and a variant wall's studs weighed as a
solid plank). `W-M-C1`: 5 1/2" LSL 650 kg/m3 x 0.23 = 4.28 psf over 10'; two 1/2" boards 4.40 +
channel 0.15 psf over 9' = 42.8 + 41.0 = 84 plf, 82 net of the lining cut at the wall ends. With 65
plf on each of the two storeys over it, **212 plf** at D-B-GYM: D 1,022, D + L **3,182 plf**, d/c
0.88. D-B-SAUNA: 231 plf (the plant room's humid wall is 83), 3,201 plf, 0.59.

| | clear | jacks, bearing | c-c | row | d/c |
|---|---|---|---|---|---|
| D-B-SAUNA | 26.24" | 2, 3" | 29.24" = 2.44' | 3 ft: 5,395 plf, min end bearing 2.1" | 0.60 |
| D-B-GYM | 36.0" | 2, 3" | 39" = 3.25' | 4 ft: 3,632 plf, min end bearing 1.9" | 0.90 |

**A point load over D-B-SAUNA (2026-12-26).** `BM-M-SPIRAL`'s west end (`spiral_column_load.md` §5) stands
20.74" from the south jacks' centre, 8.5" from the north's. The row is a uniform load, so the read is the
uniform load of the same moment or deflection, whichever is more, and the end shear against p.3's 6,983 lb
(7" deep, 5 1/4" wide; moment 10,053 lb-ft). `resolve/header_points.py` does this.

| on 3,201 plf | north reaction | moment | the uniform load of it | d/c, shear |
|---|---|---|---|---|
| the engine's 1,389 lb | 3,900 + 985 = 4,885 | 2,893 lb-ft | 3,898; deflection asks 3,909 | **0.72**, 0.70 |
| the full 2,281 lb | 3,900 + 1,618 = 5,517 | 3,252 lb-ft | 4,381 | **0.81**, 0.79 |

A row that states no shear still refuses a point load.

Member: **5 1/4 x 7 VERSA-LAM** (p.3, p.16), 7" deep so its top stands where the old 2-2x8's did
and the ERV duct and condensate line over `D-B-GYM` keep their crossing (a 9 1/2" header reached
both, and p.3 caps a hole at 2"). It fits a 2x6 wall. **Bearing:** the GYM's reaction is
3,258 x 3.25 / 2 = 5,294 lb; the row's end bearing is 1.9" at its full load against 2 jacks x
1 1/2" = 3" (2 x 8.25 in2 of stud on the PT SYP sill, 321 psi against Fc-perp 565). The row also
assumes lateral support along the compression edge: head cripples and the plates above.

**The eave tail** (2026-12-26). Until then a roof's tributary stopped at the wall. On a side with no
bearing line the rafters run on to the roof's edge, a tail `a` past a span `L`. Moments about the far
bearing, `w` on the whole length, the far side's own tail given no relief:

R = w (L + a)² / 2L = w (L/2 + a + a²/2L)

| case | L | a | L/2 + a + a²/2L | D at 15 | S |
|---|---|---|---|---|---|
| 14' box, 1' eave, 20 psf | 14 | 1 | 7 + 1 + 0.036 = 8.036' | 120.5 | 160.7 |
| the same, 0.7 x 60 = 42 psf | 14 | 1 | 8.036' | 120.5 | 337.5 |

It was 7': one eighth of the load was missing. The ridge line of this stack has a bearing on both sides, so its
18' stands. A wall whose weight is not derivable is still taken at 10 psf, and the finding now says so.

**A row that names no load** (`PublishedSpan.load_psf` empty) is read only where the ground snow is 50 psf, as a
rafter row already was. Every wide row here is read there or states its load.

### 5c. WIN-S-STUDY3

Reworked 2026-12-29. RO 27.5", y 34 1/4..61 3/4"; two jacks and a king each side, kings centred at y 30.5" and
65.5"; 2-2x8 header, z 204.0..211.25".

**No attic floor lands here.** `FO-A-STAIR` runs from the south wall to y 105 3/4" (since 2026-12-21), its joists
stop at `BM-S-GALLERY`, x 252 3/4". Its two trimmer packs land at y 4.1" and 108.1" (`point_load_on_plate.md` §3):
26" south of the south king and 43" north of the north one. No point load is in the span or on its jacks.

| on the header | working | plf |
|---|---|---|
| `RF-HOUSE`, D 15 + S 35 | 18' span, 7 1/4" eave tail: 9 + 0.604 + 0.604^2/36 = 9.61' x 50 | 481 |
| `BM-S-VOID-E`, 2 x 1 3/4 x 11 7/8 LVL, 42 pcf | 0.289 ft2 x 42 | 12 |
| wall over the header, 211.25 to 228.13" | 1.41' x 10 psf | 14 |
| attic rafter plate | 2 x 2x6 | 4 |
| **total** | | **511** |

It was 909 until the floor (374) went, on a roof strip that left out the eave tail (445).

- **Row:** R602.7(1), "Roof, ceiling and one center-bearing floor", 50 psf, 36': 2-2x8 45" x 0.70 = **31.5"** >=
  27.5", NJ 2, **0.87** (§2). The engine still counts `FS-ATTIC` by the line rule, a floor more than there is.
- **The members alone:** 2-2x8, S 26.28 in3, A 21.75 in2, on 29" centre to centre of the jack pairs' inner
  studs = 2.42'. M = 511 x 2.42^2 / 8 = 374 lb-ft: 171 psi against SPF No. 2 875 x 1.2 = 1,050, **0.16**.
  V = 618 lb: 1.5 x 618 / 21.75 = 43 psi against 135, **0.32**. No duration bonus is taken for snow.

`BWP-S-E1-0000` ends at the south jamb and `-0062` starts at the north: 34.25 + 46.25 = 80.5".

### 5d. 2026-11-25 basement replan: what moved

- **D-B-GYM** is now a 36" RO on `W-B-CS2` (y 13'-7"..16'-7", north of the bath; it was on
  `W-B-CS3`). Same 5 1/4 x 7 VERSA-LAM, 2 jacks and 4 ft row (3,632 plf, d/c 0.90); the load
  is the same x=18' stack on the same bearing line. The ERV duct and condensate crossing that
  fixed the 7" depth was over its old position and is not re-derived here.
- **D-B-SAUNA** moved north on `W-B-CS` (y 51"..75"); RO, member and row unchanged (d/c 0.60).
- **Flat nonbearing heads (no table row):** `D-B-BATH` (32" leaf, 34.24" RO, `W-B-BT-N`) is a
  single flat 2x4 under R602.7.4
  (nonbearing, up to 8 ft, within 24" of the plates); `D-B-BATH` was a flat 2x6 over an Eclisse
  pocket in `W-B-BA-E` until then. Graded by `structural.header_span`; not pinned by
  `tests/test_header_spans.py`.

## 6. Openings in the gable ends' lower walls (2026-12-25)

Oracle for `checks/structural/_opening_loads.py`, `_header_alone.py` and `_rim_over_opening.py`. No
joist frames onto the north and south walls, which are BEARING for the gable's roof edge (IRC R202; owner,
2026-12-26). What stands over an opening there is the gable's roof strip, the walls above, each floor's edge
bay, and what comes down at a point. Table R602.7(1)'s "Roof and ceiling" row knows only the roof, so a
header passes in one of two ways:

- **by itself**: its table row covers the span and the sawn section carries every load; or
- **under the floor's edge rim**, which then is the header, and the header a nailer.

Every opening here now passes the first way.

**Every opening**: roof strip 1.764' x 15 = 26.5 plf dead, x 35 = 61.8 snow. Wall weights are the
engine's, from the assemblies' own layers (the method of section 5b); they are not re-worked here. A
floor's edge bay runs to half way to the first joist or trimmer that passes the whole opening.

### The header by itself

SPF No. 1/No. 2, NDS 2018 Supplement Table 4A (AWC, read 2026-12-25): Fb 875, Fv 135, Fc-perp 425 psi;
C_F 1.3 / 1.2 / 1.1 for a 2x6 / 2x8 / 2x10; C_fu 1.15 for a 2x6 or 2x8 laid flat. C_D 0.9 dead, 1.0
live, 1.15 snow. No repetitive-member factor. Span centre to centre of the jacks. The plates, cripples
and header over the opening are 15 psf.

**D-M-PORCH, 3-2x8** (S 39.42 in3, A 32.63 in2; 63.31" clear, two jacks, 66.31" = 5.526'):

- Walls: `W-A-S3` 111.2 + `W-S-S2` 105.8 = 217.0 plf. Floors: `FS-S-EAST` rim at y 1.12", joist at 9.5":
  4.19 + 1.12 = 5.31"; `FS-ATTIC` trimmer at 2.6": 0.75 + 1.12 = 1.87"; together 0.598' x 10 = 6.0 dead,
  x 40 = 23.9 live. D 249.4, L 24.0, S 61.8, and 30.6 dead over the header.
- Points: `D-S-BALCONY`'s sill-beam seats, 325.7 lb live each (`exterior_door_sill_beam.md`), 6.47" from
  each jack's centre. That door is as wide as this one, so its own jambs land on these jacks, and the
  line is left whole.
- D + L: 304.0 x 5.526^2 / 8 = 1,160 + 325.7 x 0.539 = 176: M 1,336 lb-ft, **407 of 1,050 psi, 0.39**.
  V 840 + 326 = 1,166 lb: 54 of 135 psi, **0.40**. Bearing (D + 0.75(L + S)) 1,239 lb on 4 1/2" x 3": 92 of
  425, 0.22.
- Table: 8'-1" x 0.70 = 67.9", NJ 1, against 63.3". PASS. The 2-2x8 it was reads 6'-5" x 0.70 = 53.9".

**D-S-BALCONY, 3-2x8**: D 139.2, L 6.2, S 61.8, and 30.6 over it. An attic window sends what is over its
sill to its own jambs; the 26" of wall under the sill stays on the line (sills and `WIN-A-S3` as of 2026-12-27).
`W-A-S3` is 111.2 plf over 123.5", so 87.8 above the sills, + 26.5 = 114.3 dead + 61.8 snow = 176.1 plf.
`WIN-A-S-JUL-E` and `WIN-A-S3` are both 27.5" ROs: x 27.5/24 = **202 lb** a jamb, two of the one and the west one
of the other over the door. `WIN-A-S3` is variant-only
(`attic-four-windows`); its jamb stays in the figures below as the heavier case. As drawn: 269 psi, 0.22.

- From the left jack's centre, D + S: 231.6 plf, less 176.1 from 0.284' to 2.576' and from 4.284' to the end;
  202 lb at 0.159', 2.701' and 4.159'. Left end 665 lb, right 598. Shear is zero at 2.87', M 955 lb-ft:
  **291 of 1,208 psi, 0.24**; shear 31 of 155 psi, 0.20; bearing 51 of 425, 0.12. Table as above. PASS.

**WIN-S-PLANT4, 2-2x6** (S 15.13 in3, A 16.5 in2; one jack, 31.5" = 2.625'): D 145.2, L 28.5, S 61.8, and 35.2
over it; `WIN-A-S-JUL-W`'s jamb, **202 lb** (196 before the 26" sill), 16.5" from the left jack's centre. D + S: 242.2 plf
less 176.4 from 18" to 30.75". Left end 372 lb; M at the point 512 - 229 = 283 lb-ft: 224 of 875 x 1.3 x 1.15 =
1,308 psi, 0.17; shear 34 of 155 psi, **0.22**. Table 5'-1" against 30". PASS. Laid flat (S 2.06 in3, C_fu 1.15) it bent
to 1,628 of 1,504 psi, 1.08.

**WIN-M-BED-S2, 2-2x6**: D 295.4 + 35.2, L 57.1. 387.7 x 2.625^2 / 8 = 334 lb-ft: 265 of 1,138 psi, 0.23;
shear 509 lb, 46 of 135 psi, **0.34**. PASS. Laid flat it bent to 1,943 of 1,308 psi, 1.49.

**The other eleven, 2-2x6** (nine by owner, 2026-12-26; flat 2x6 nailers under the rim until then): WIN-M-BED-S1,
WIN-M-LIV-S1 and -S2, WIN-S-PLANT1 and -PLANT2, WIN-S-STUDY1 and -STUDY2, WIN-S-HALL-N, WIN-S-STAIR-N, and from
2026-12-27 WIN-S-STAIR-N2 and WIN-S-LINEN-N, whose rim was never read. One jack each side; table 5'-1" against 27.5" or 30". The worst, WIN-M-BED-S1 (2.625'): D 245.1 (worked below) + 35.2, L
57.1, S 61.8.

- D + L: 337.4 x 2.625^2 / 8 = 291 lb-ft: 231 of 1,138 psi, 0.20. V 443 lb: 40 of 135 psi, **0.30**.
- Bearing (D + 0.75(L + S)): 369.5 x 1.3125 + 334.3 x 0.0625 = 506 lb on 3" x 1 1/2": 112 of 425, 0.26. PASS.

### The edge rim as the header

**Authority: the rim maker's published table**, Weyerhaeuser TJ-8000 (March 2025, read 2026-12-25), for
the 1 1/4" x 11 7/8" 1.3E TimberStrand LSL the floors name (`edge_rim_board`). IRC 2018 R602.7.2
(Minnesota, UpCodes, read the same day) is not that authority: it sizes a rim header off Table
R602.7(1), which has no LSL row. It is used only for the full-height studs: at each end, one for every
stud displaced by half the span.

Conditions: p.6 uniform load, simple span, span centre to centre of bearing, header weight neglected;
p.5 joints 12" or more beyond the opening; p.4 no hole over an opening wider than 24". Figure R602.7.2
(as AWC reprints it, *Wood Design Focus* 27) ends or splices the rim 6" or more past the outer
full-height stud. The p.6 rows are 100% duration, so snow is read conservatively. **p.6 asks for
4 1/2" of end bearing**: the rim has it on the wall's top plate, which runs on unbroken past the opening. The
full-height studs under that plate are graded at their real width, 1 1/2" each, at p.5's 5,400 plf: 675 lb a
stud. What lands beside the opening on the same studs is in that end load.

**No opening here relies on it since 2026-12-26.** The check still reads it for a flat nailer, so the worked
example stays: WIN-M-BED-S1 as it stood, the worst of the nine (30" clear, one king each side, centre 2 1/4" out):

- Walls 61.2 + 143.1 = 204.3. Floors: rims at 1.12", joists at 16": 7.44 + 1.12 = 8.56" twice =
  1.427' x 10 = 14.3 dead, x 40 = 57.1 live.
- D = 245.1; D + 0.75(57.1 + 61.8) = **334.3 plf**. Span 34.5" = 2.875': the 3'-0" row, **1,589 plf**,
  0.21. One king is the one stud half of 30" displaces at 16" o.c.
- End: 334.3 x (1.25 + 0.25)' = 501 lb, against 675 lb on one king, **0.74**.

**Never counted**, so these four carried themselves first (owner, 2026-12-25: either ply count, insulation first,
then construction; 0.2 W apart, so 3-2x8 for the doors): D-M-PORCH (the rims of `FS-S-WEST` and `FS-S-EAST` meet 7.59" from the opening, under
12", and the sill-beam seats); D-S-BALCONY (a joint 8.34" away, and the attic jambs); WIN-M-BED-S2
(`CD-M-DATA-PORCH` bores the rim over the opening); WIN-S-PLANT4 (the attic jamb).

**On site**, only if a header here is ever put back to a flat nailer: no joint in the rim over that opening or
within 12" of either side of it, no hole through it over the opening, and no post, beam or hanger on it there.

## 7. The garage's gable ends (2026-12-26)

Oracle for `resolve/framing/truss_gable_load.py` on Catlin; the small fixture is `tests/test_truss_gable_load.py`.
A gable-end truss has verticals at stud spacing and no engineered web, so it stands on its wall and does not span.
It hands the wall half the bay to the next truss and half of any bay of the next roof whose deck lands on it. Under
a rake ladder the outlookers span from the next truss over the frame to the barge rafter, so by statics the frame takes
(a + L)^2 / 2L, a the overhang past it and L the bay. The frame's outer face is the stud face, behind the 7/16" sheathing. y in inches; roof 15 psf dead + 0.7 x 50 = 35 psf snow, no thermal factor (section 5, decision 228).

| wall | from | to | strip | D | S | total |
|---|---|---|---|---|---|---|
| `W-G-S`, `RF-GARAGE` | bay middle (519.8125 + 542.625)/2 = 531.22 | deck edge 517.75 | 13.47" = 1.122' | 16.8 | 39.3 | |
| `W-G-S`, `RF-BW-CANOPY` | 517.75 | bay middle (496.0 + 519.8125)/2 = 507.91 | 9.84" = 0.820' | 12.3 | 28.7 | |
| **`W-G-S`** | | | **1.943'** | 29.1 | 68.0 | **97 plf** |
| **`W-G-N`**, `RF-GARAGE` | ladder: L = 805.4375 - 782.625 = 22.8125, a = 822.625 - 805.4375 = 17.1875 | 40.0^2 / (2 x 22.8125) | 35.07" = **2.922'** | 43.8 | 102.3 | **146 plf** |

R202 calls a wall under any vertical load but its own weight load-bearing, so both are BEARING. They stand on the
ICF stem: no joist runs under them for R502.4 to double.

**D-G-SERVICE, 3-2x4 on edge** (S 9.19 in3, A 15.75 in2; 34" clear, one jack and two kings a side, as before;
span 35.5" = 2.958'). The rough head is 93 1/2" and the plates' underside 97", so 3 1/2" is all that fits.

- **Table R602.7(1)**, "Roof and ceiling", 50 psf, 12' column (2 x 1.943'): it prints no 3-2x4, so the 2-2x4 row is
  read, **3'-5" = 41", NJ 1**. 34 / 41 = **0.83**. No cripples; note f does not name a 2x4.
- **Alone**: 97.1 + 8.1 of plates and header = 105.2 plf. M 115 lb-ft, 150 of 875 x 1.5 x 1.15 = 1,509 psi, **0.10**;
  V 156 lb, 15 of 155 psi, 0.10; bearing 162 lb on 4 1/2" x 1 1/2", 24 of 425 psi, 0.06.
- **With the canopy's engineered snow** (73.7 psf: open-air factor and the drift off the house) over the whole strip,
  and 15 plf of gable frame and skin: 1.943 x 88.7 + 23 = 195 plf, 279 psi, 0.19.

**D-G-OVERHEAD** keeps its published row (`garage_door_header.md`): the 146 plf, with 4.3' of gable frame and skin at the ridge (43) and the header and plates (25), 214 plf against the row's
12' x 55 = 660: 0.32.

## Cross-checks of the table read (not catlin openings)

- R602.7(1) "Roof and ceiling", 50 psf, 36': 2-2x8 = 4'-2" NJ 2 (50 × 0.70 = 35.0").
- R602.7(1) "Roof, ceiling and two center-bearing floors", 50 psf, 36': 2-2x8 = 3'-3" NJ 2.
- R602.7(2) "One floor only", 36': 2-2x8 = 4'-5" NJ 2; "Two floors", 36': 2-2x8 = 3'-1" NJ 2.
- 2015 R602.7(1), 50 psf, 36', one center-bearing floor: 2-2x8 = 4'-1"; 2018: 3'-9".
