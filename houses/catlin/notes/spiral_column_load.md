# ST-S2A's column on the second floor — hand-worked basis

**House:** catlin
**Structure:** the Mylen Condor 60" kit's 3 1/2" column at (311", 69"), on `FS-S-EAST`
**Written:** 2026-12-21, reworked 2026-12-25 for the column's new place, by hand from the maker's
sheets and the resolved joist lines.
**Oracle for:** nothing in the engine. `structural.spiral_column_bearing` grades that the plate
stands whole on a blocked pack; the strength is here.
**Companions:** `spiral_stair_basis.md` (the stair itself), `study_landing.md` (the landing whose
post shares this pack), `study_void.md` (the opening above).
**What is asked of the reviewer:** agree with the loads in section 1. The rest is one beam.

> ⚠ Two plies under this column fail (ratio 1.13). Three are drawn. Do not drop a ply on
> site.

> ⚠ The kit's weight is a reseller's figure for a 60" kit whose tread count is not stated. Weigh
> the crates. Each extra 100 lb adds 0.035 to the bending ratio.

---

## 1. Loads on the pack

| term | working | value |
|---|---|---|
| Treads, 10 at 30° | π × 2.5² × 300/360 | 16.4 sf |
| Platform | 31 × 31 / 144 | 6.7 sf |
| Live, 40 psf on all of it | 23.1 × 40 | 924 lb |
| Kit | reseller's figure | 528 lb |
| **P, the column** | the platform's lags to the landing are ignored | **1,450 lb** |
| Base plate | the owner read it as 6" diameter; 28.3 sq in | 51 psi |
| **Q, the landing's post** at x = 275.25 | `study_landing.md`; all of it, though its block hands some to the y = 80 joist | **425 lb** |

## 2. The joist line

Three TJI 230 11 7/8, flanges touching, at y = 66.69, 69.00 and 71.31. The pack is 3 × 2.3125 =
6.94" wide (y 65.53 to 72.47), so the 6" plate stands inside it with 0.47" each side.

| term | working | value |
|---|---|---|
| Span L | x 216.75 to 430.25, full length, no bearing deducted | 213.5" = 17.79' |
| P from the west end | 311 − 216.75 | 94.25" = 7.85' |
| Q from the west end | 275.25 − 216.75 | 58.5" = 4.88' |
| Floor carried by the pack | half the gap to y = 60, the pack, half the gap to y = 80 | 2.19 + 6.94 + 3.19 = 12.3" |
| Floor load, 40 + 10 psf | 50 × 12.3 / 12 | 51 plf |

| check | working | value | allowable, 3 plies | ratio |
|---|---|---|---|---|
| West reaction | P 810 + Q 309 + floor 456 | 1,575 lb | 3 × 1,060 | 0.50 |
| East reaction | P 640 + Q 116 + floor 456 | 1,212 lb | 3 × 1,060 | 0.38 |
| Shear | the west reaction | 1,575 lb | 3 × 1,655 | 0.32 |
| **Moment at P** | 810 × 7.85 + 116 × 9.94 + 51 × 7.85 × 9.94/2 = 6,360 + 1,157 + 1,990 | **9,510 lb-ft** | 3 × 4,215 = 12,645 | **0.75** |
| Deflection from P | Pa²b²/(3EIL), EI = 3 × 347 × 10⁶ | 0.28" | | |
| Deflection from Q, at P | Qc(L−x)(L² − c² − (L−x)²)/(6EIL) | 0.06" | | |
| Deflection from the floor | 5wL⁴/(384EI), w = 4.25 lb/in | 0.11" | | |
| Deflection, all three | added at one point, bending only | 0.45" | L/360 = 0.59" | 0.76 |

**Bending and deflection run level, at 0.75.** The column stood 60" from the west end before and
gave 0.56; nearer midspan it asks more of the same pack. 1,060 lb is the maker's end bearing at
1 3/4" with no stiffener; the west end has 2".

## 3. What makes three plies one

- **Filler blocks** between the webs, glued and nailed, 24" each way from the column. Tight under
  the top flanges, so the plate's load goes into the webs and not through a flange's edge.
- **Web panels** on the pack's two outer faces at the column, the same way.
- **Blocking** to both neighbours at x = 311: a joist offcut in the 4 3/8" gap to the south and
  another in the 6 3/8" gap to the north.
- The maker's 3/8 × 3 lags go through the oak and plywood into flanges. Lay the plate so no lag
  lands within 3/4" of a flange edge or on a joint between plies.
- The y = 64 line moves to y = 60 so the pack fits beside it.

A squash block does nothing here: it needs a wall below, and this is midspan.

## 4. Down to the foundation

West: 1,575 lb on `W-M-C1`, whose studs stand at y = 64 and 78.75 (D-M-BED2's king). The pack's
centre is exactly 5" from the stud, R602.3.3's limit for a joist on a double plate.
**Add one full-height stud at y = 69** anyway: without it the plates bend. It is a site addition;
the model has no way to author one stud.

East: 1,212 lb on `W-M-E1`, straight over two full-height kings at y = 67 and 68.75, 3 sq in of
bearing apiece and more. The fireplace niche's header starts at y = 69.5 and takes nothing from the
column now, so the cripple once asked for over it is not needed.

## 5. What is NOT graded here

- The kit's steel, its lags' withdrawal and its guard posts: the maker's.
- Walking vibration. The pack's 0.20" under full load is the only number offered.
- Shear deflection of the web, usually about a tenth more.
- W-M-C1's wall, plates and footing under this extra 1,575 lb, beyond the stud above.

## Sources

- Weyerhaeuser TJ-4000 (July 2025) p.6; ICC-ES ESR-1153 Table 3: 4,215 lb-ft, 1,655 lb, EI 347 × 10⁶
- Mylen Condor 42"/60" installation instructions (lags, column); a reseller's listing (528 lb)
- IRC 2018 Table R301.5 (40 psf), R602.3.3
