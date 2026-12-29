# BM-M-SPIRAL: the beam under ST-S2A's column and the study's two posts

**House:** catlin
**Structure:** `BM-M-SPIRAL`, four plies of 1 3/4 × 11 7/8 LVL flush in `FS-S-EAST` at y = 69"; the Mylen
Condor 60" kit's 3 1/2" column at (311", 69"); `P-S-NOOK`; `P-S-LAND`; what stands under the two ends
**Written:** 2026-12-21; reworked 2026-12-26, when one LVL beam replaced three I-joists.
**Oracle for:** `resolve/beam_points.py` and `structural.floor_beam_span` (posts, a spiral column and the
floor beside a flush beam), and `resolve/header_points.py`; pinned by `tests/test_floor_beam_span.py`.
**Companions:** `spiral_stair_basis.md` (the stair), `study_landing.md` and `study_void.md` (the posts),
`header_spans_r602_7.md` §5b (the header under the west end).
**What is asked of the reviewer:** section 1's loads, and section 5, the west end's way to the footing.

> ⚠ The west end stands over `D-B-SAUNA`'s header, not over a stud. It needs the two LSL panels and two
> cripples of section 5. The model draws them: `bearing_panels` on `FS-M-WEST` and `FS-M-EAST`, and
> `D-B-SAUNA`'s `point_cripples`.

> ⚠ The kit's weight is a reseller's figure for a 60" kit whose tread count is not stated. Weigh the
> crates. The beam has room: each extra 100 lb adds 0.012 to its bending ratio.

---

## 1. Loads

| term | working | value |
|---|---|---|
| Treads, 10 at 30° | π × 2.5² × 300/360 | 16.4 sf |
| Platform | 31 × 31 / 144 | 6.7 sf |
| Live, 40 psf on all of it | 23.1 × 40 | 924 lb |
| Kit | reseller's figure | 528 lb |
| **P, the column** | the platform's lags to the landing are ignored | **1,450 lb** |
| Base plate | the owner read it as 6" diameter; 28.3 sq in | 51 psi |
| **N, `P-S-NOOK`** | `study_void.md` §3, a 500 lb person and box standing at it | **700 lb** |
| **Q, `P-S-LAND`** | `study_landing.md` §2, a 300 lb foot on it | **425 lb** |
| Floor carried | half the gap to y = 60, the beam, half the gap to y = 80: 2.17 + 7 + 3.17 = 12.3" × 50 psf | 51.4 plf |
| The beam itself | 4 × 6.1 (TJ-9000 p.4) | 24.4 plf |

The engine reads the same sheet and floor, but takes the posts from the floor each one holds: 133 lb and
44 lb. It leaves out the person, the foot and the beam's own weight, which the maker's row is already net of.

## 2. The beam

Bearing 2" on `W-M-C1` and 4 1/4" on `W-M-E1`; centre to centre, x 217.75 to 428.125, L = 210.4" = **17.53'**.
From the west: P at 7.77', N at 5.00', Q at 4.79'.

| | engine's loads | all of section 1 |
|---|---|---|
| Point loads' west reaction | 933 | 1,617 |
| … and the floor's, wL/2 | 451 | 664 |
| **West reaction** (1,389 with the lap's own floor, as the check prints) | **1,384 lb** | **2,281 lb** |
| **East reaction** | **1,143 lb** | **1,623 lb** |
| Moment at P, shear zero there | 8,706 lb-ft | **12,230 lb-ft** |
| The uniform load of the same moment, 8M/L² | 227 plf | 318 plf |

By hand, second column: R_W = 1,450 × 9.76/17.53 + 700 × 12.53/17.53 + 425 × 12.74/17.53 + 75.8 × 8.77 =
807 + 500 + 309 + 664. M = 2,281 × 7.77 − 700 × 2.77 − 425 × 2.98 − 75.8 × 7.77²/2 = 17,720 − 1,940 −
1,266 − 2,288.

**Against the table.** Weyerhaeuser TJ-9000 (July 2026) p.8, 3 1/2" × 11 7/8", 18'-6" span: Total 316 plf,
Live 218. The guide prints no 7" LVL column, so two 2-ply rows side by side: **632 and 436**. Shear, p.4:
4 × 3,950 = 15,800 lb.

| check | working | ratio |
|---|---|---|
| Engine, total | 227 / 632 | **0.36** |
| Engine, live | 154 / 436 | 0.35 |
| Engine, end shear | 1,385 / 15,800 | 0.09 |
| All of section 1, moment | 12,230 / (4 × 8,925 = 35,700) | **0.34** |
| … deflection, EI = 2.0 × 10⁶ × 976 | 0.31" = L/681 | 0.53 of L/360 |

The three I-joists this replaces would be at 0.91 with both posts on them, and nothing graded them.

## 3. On top of it

- **The column's plate** is 6" across on 7" of beam, y 65.5 to 72.5: whole, with 1/2" each side. 1,450 lb on
  28.3 sq in is 51 psi against 750.
- **Both posts stand whole on it**: `P-S-NOOK` y 65.5 to 69 and `P-S-LAND` y 69 to 72.5 (a 4x6, 5 1/2" along the beam).
  700 lb on 12.25 sq in is 57 psi. No block or hanger is needed beside the beam.
- **Each post's foot is held by two LS30Z angles**, one on its west and one on its east face, (3) 0.148 x 1 1/2
  nails a leg, on the LVL itself with the sheet cut out round them. A standoff base (ABU44) is made for concrete,
  and two would overlap here: the posts touch at y = 69. No uplift; 200 lb of side load on one leg row is within
  F1 = 275 lb (C-C-2026 p.313, SPF/HF).
- **The posts' plies.** `P-S-NOOK` presses the south two and `P-S-LAND` the north two, so the screws share them.

## 4. Four plies as one

- TJ-9000 p.30, a 4-ply beam loaded on top: 6 3/4" SDW22 from one face, **two rows at 24"**.
- P.29, Assembly F: four 6 3/4" SDW22 on one face carry a 1,600 lb point load brought to a side. **Four more
  within 8" of the two posts**, 700 lb at most. `PlyFastening.at_point_loads` bills them: 20 in the rows and 4 here, 24.
- The maker's 3/8 × 3 lags go through the oak and plywood into LVL. Keep each 3/4" from a joint between plies.

## 5. Down to the footings

**West, 2,281 lb.** The model draws five studs in `W-M-C1` under this end. Below, `W-B-CS`'s plate runs over
`D-B-SAUNA`'s opening, and the main floor's joists there stand at y = 64 and 80, so the load must cross a
joist bay and then a header.

| step | working | ratio |
|---|---|---|
| Plate under the beam | 2,281 / (7 × 2) = 163 psi of 425 | 0.38 |
| **Two blocking panels, y 64 to 80, 1 1/4" LSL rim** | the point on two at 5,400 plf over 7" 0.36, and the wall's line 1,924 plf 0.18 | **0.54**; 0.90 if one takes the whole point |
| Two 2x6 cripples at y = 68 and 70, on the header | 2,281 / 16.5 = 138 psi of 425 | 0.33 |
| **`D-B-SAUNA`'s header** | `header_spans_r602_7.md` §5b: 4,381 / 5,395 plf; shear 5,517 / 6,983 lb | **0.81**, 0.79 |
| North jacks, two | 5,517 / 16.5 = 334 psi on the 565 psi sill | 0.59 |

An I-joist panel, the stock block in every other bay of that line, is not made for a point load like this.

**The footing**, `FT-B-CS`, 25" wide on 2,000 psf. The north pack's 5,517 lb counts 7.5' of attic floor over
the study's opening that is not there: without it 5,058. With the king's ~2,000 lb of line, 7,060 lb spreads
to 24.5 × 25" = 4.25 sf: 1,661 psf, and 163 of wall and footing, **1,824 psf, 0.91**. Left in, the missing floor
makes it (5,517 + 2,000) / 4.25 + 163 = 1,930, 0.97: that is the bound, not the load.

**East, 1,623 lb** on `W-M-E1`, straight over two full-height kings at y = 67 and 68.75: 98 psi. The fireplace
niche's header starts at y = 69.5, so the beam's north 3" lies over its end and the jack under that end. All of the load is
put on the two kings here; what the jack takes comes off them and does not bend the header.

## 6. What is NOT graded here

- The kit's steel, its lags' withdrawal and its guard posts: the maker's.
- Walking vibration. L/681 under everything at once is the only number offered.
- The panels and cripples of section 5 are drawn, and an ERROR if they cannot be laid, but no engine check
  reads a point load crossing a floor: their ratios are this note's.

## Sources

- Weyerhaeuser TJ-9000 (July 2026) pp. 4, 8, 26, 29, 30; link in `center_beams.md`
- Mylen Condor 42"/60" installation instructions (lags, column); a reseller's listing (528 lb)
- IRC 2018 Table R301.5 (40 psf); AWC NDS 2018 §3.10.2
