# ST-S2A's column on the second floor — hand-worked basis

**House:** catlin
**Structure:** the Mylen Condor 60" kit's 3 1/2" column at (277", 74"), on `FS-S-EAST`
**Written:** 2026-12-21, by hand from the maker's sheets and the resolved joist lines.
**Oracle for:** nothing in the engine. `structural.spiral_column_bearing` grades that the plate
stands whole on a blocked pack; the strength is here.
**Companions:** `spiral_stair_basis.md` (the stair itself), `study_void.md` (the opening above).
**What is asked of the reviewer:** agree with the load in section 1. The rest is one beam.

> ⚠ One ply under this column fails (ratio 1.68) and two reach 0.84. Three are drawn. Do not
> drop a ply on site.

> ⚠ The kit's weight is a reseller's figure for a 60" kit whose tread count is not stated. Weigh
> the crates. Each extra 100 lb adds 0.03 to the bending ratio.

---

## 1. Load on the column

| term | working | value |
|---|---|---|
| Treads, 12 at 30°, one full circle | π × 2.5² | 19.6 sf |
| Platform | 31 × 31 / 144 | 6.7 sf |
| Live, 40 psf on all of it | 26.3 × 40 | 1,052 lb |
| Kit | reseller's figure | 528 lb |
| **P** | the platform's lags to the deck are ignored | **1,580 lb** |
| Base plate | the owner read it as 6" diameter; 28.3 sq in | 56 psi |

## 2. The joist line

Three TJI 230 11 7/8, flanges touching, at y = 71.69, 74.00 and 76.31. The pack is 3 × 2.3125 =
6.94" wide (y 70.53 to 77.47), so the 6" plate stands inside it with 0.47" each side.

| term | working | value |
|---|---|---|
| Span L | x 216.75 to 430.25, full length, no bearing deducted | 213.5" = 17.79' |
| P from the west end | 277 − 216.75 | 60.25" = 5.02' |
| Floor carried by the pack | half the gap to y = 64, the pack, half the gap to y = 80.125 | 3.84 + 4.63 + 1.91 = 10.4" |
| Floor load, 40 + 10 psf | 50 × 10.4 / 12 | 43 plf |

| check | working | value | allowable, 3 plies | ratio |
|---|---|---|---|---|
| West reaction | 1,580 × 153.25/213.5 + 43 × 17.79/2 = 1,134 + 384 | 1,518 lb | 3 × 1,060 | 0.48 |
| East reaction | 446 + 384 | 830 lb | 3 × 1,060 | 0.26 |
| Shear | the west reaction | 1,518 lb | 3 × 1,655 | 0.31 |
| **Moment at P** | 1,134 × 5.02 + 43 × 5.02 × 12.77/2 = 5,693 + 1,378 | **7,070 lb-ft** | 3 × 4,215 = 12,645 | **0.56** |
| Deflection from P | Pa²b²/(3EIL), EI = 3 × 347 × 10⁶ | 0.20" | | |
| Deflection from the floor | 5wL⁴/(384EI), w = 3.6 lb/in | 0.09" | | |
| Deflection, both | added at one point, bending only | 0.29" | L/360 = 0.59" | 0.50 |

**Bending of the pack governs, 0.56.** 1,060 lb is the maker's end bearing at 1 3/4" with no
stiffener; the west end has 2".

## 3. What makes three plies one

- **Filler blocks** between the webs, glued and nailed, 24" each way from the column. Tight under
  the top flanges, so the plate's load goes into the webs and not through a flange's edge.
- **Web panels** on the pack's two outer faces at the column, the same way.
- **Blocking** to both neighbours at x = 277: a joist offcut in the 5 3/8" gap to the south, and
  a solid 2x rip in the 1 1/2" gap to the north (an I-joist cannot be cut that short).
- The maker's 3/8 × 3 lags go through the oak and plywood into flanges. Lay the plate so no lag
  lands within 3/4" of a flange edge or on a joint between plies.
- `y = 80` moved 1/8" north so the pack fits beside it.

A squash block does nothing here: it needs a wall below, and this is midspan.

## 4. Down to the foundation

West: 1,518 lb on `W-M-C1`, whose studs stand at y = 64 and 78.75 (D-M-BED2's king). R602.3.3
allows a joist 5" from a stud on a double plate, and the pack's centre is 4.75" from the king.
**Add one full-height stud at y = 74** anyway: without it the double plate sees about 1,185 psi.
East: 830 lb on `W-M-E1` between the king at y = 68.75 and the cripple at 87. **Add one cripple
at y = 74** over the niche header. The header gains 830 lb at 4 1/2" from its end, which is nearly
all in its south jack. Both studs are site additions; the model has no way to author one stud.

## 5. What is NOT graded here

- The kit's steel, its lags' withdrawal and its guard posts: the maker's.
- Walking vibration. The pack's 0.20" under full load is the only number offered.
- Shear deflection of the web, usually about a tenth more.
- W-M-C1's wall, plates and footing under this extra 1,518 lb, beyond the stud above.

## Sources

- Weyerhaeuser TJ-4000 (July 2025) p.6; ICC-ES ESR-1153 Table 3: 4,215 lb-ft, 1,655 lb, EI 347 × 10⁶
- Mylen Condor 42"/60" installation instructions (lags, column); a reseller's listing (528 lb)
- IRC 2018 Table R301.5 (40 psf), R602.3.3
