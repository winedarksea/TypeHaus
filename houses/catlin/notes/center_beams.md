# The four center beams and the bath beam: hand-worked basis

**House:** catlin
**Structure:** `BM-M-HALL`, `BM-S-HALL`, `BM-S-BATH-E`, `BM-S-GALLERY`, `BM-S-NOOK-E`
**Written:** 2026-12-25, by hand.
**Oracle for:** `resolve/beam_takedown.py` and `resolve/beam_bearings.py`, reported by
`structural.floor_beam_span`; pinned by `tests/test_floor_beam_span.py`.
**Companions:** `study_void.md` (the gallery and nook beams with 500 lb of people on them),
`header_spans_r602_7.md` §4 (what stands under `BM-S-BATH-E`).
**What is asked of the reviewer:** section 5, the plate under `BM-M-HALL`'s south end.

---

## 1. Loads

Floors 40 live + 10 dead psf. Roof 35 snow (0.7 x 50) + 15 dead psf. The worst of D+L, D+S and
D + 0.75(L+S) (ASCE 7-16 §2.4.1). Spans are centre to centre of bearing.

**What `BM-S-HALL` really carries.**

- The roof comes down on it. `RB-HOUSE` is a flat plate on the attic's centre wall from end to end,
  so it spans nothing: the rafters' ridge load passes through it and `W-A-C2B` onto the beam.
  Tributary 9' each side, 18'.
- East, `FS-ATTIC`'s joists hang on it: half of 18', 9'.
- West there is no deck. `FO-A-HALL` runs along the beam past both its supports, and its two
  trimmers land beyond the span. Read as filled, that side would add 9' and the end would need
  2.9" of its 2 3/4".

| beam | working, plf | D | L | S | governs |
|---|---|---|---|---|---|
| `BM-M-HALL` | 18' of floor | 180 | 720 | 0 | D+L **900** |
| `BM-S-HALL` | 9' of floor; wall 65; 18' of roof | 90 + 65 + 270 = 425 | 360 | 630 | 425 + 0.75 x 990 = **1,168** |
| `BM-S-BATH-E` | joists from the west wall, half of 10'; `W-A-BA-E` 32 | 50 + 32 = 82 | 200 | 0 | **282** |
| `BM-S-GALLERY` | joists from x 216: 28 1/4" / 2 = 1.18' | 12 | 47 | 0 | 59 |
| … and the nook, y 12 to 40.8 | 36" / 2 = 1.5' | 15 | 60 | 0 | + 75 on 2.4' |
| `BM-S-NOOK-E` | the nook's other half, 1.5' | 15 | 60 | 0 | 75 on 2.4' |

The gallery beam: R_south = 59 x 4.19 + 75 x 2.40 x 6.61/8.375 = 247 + 142 = 389 lb. Shear is zero
at (389 + 75 x 0.56) / (59 + 75) = 3.21' if that is under the nook, which ends at 2.97', so it is
past it: (389 - 180) / 59 = 3.54'. M = 389 x 3.54 - 59 x 3.54²/2 - 180 x 1.78 = 687 lb-ft, or
8M/L² = 78 plf uniform (the engine reads deflection, 79).

## 2. The rows

Weyerhaeuser **TJ-9000, July 2026**, 2.0E Microllam LVL, 11 7/8", Floor Load Tables (100%), read at
the next tabulated span. Shear is p.4's 3,950 lb a ply. Total load is at L/240, live at L/360, net
of the beam's weight. A star in the live row means the total load controls.

| beam | supports | span | row | plf | ratio | end shear |
|---|---|---|---|---|---|---|
| `BM-M-HALL`, 3-ply | `W-M-C3`, `W-M-C5` | 3.51' | p.9, 6': 4,272 / * | 900 | **0.21** | 1,580 / 11,850 |
| `BM-S-HALL`, 3-ply | `W-S-C2C`, `W-S-C4B` | 8.27' | p.9, 9'-6": 2,354 / 2,170 | 1,168 / 742 | **0.50** | 4,829 / 11,850 |
| `BM-S-BATH-E`, 3-ply | `W-S-SN3`, `W-S-BA-E1B` | 4.06' | p.9, 6': 4,272 / * | 282 | **0.07** | 572 / 11,850 |
| `BM-S-GALLERY`, 3 1/2" | `FO-A-STAIR`'s two trimmer packs | 8.38' | p.8, 9'-6": 1,569 / 1,446 | 79 / 63 | **0.05** | 389 / 7,900 |
| `BM-S-NOOK-E`, 3 1/2" | south pack, `P-S-NOOK` | 2.92' | p.8, 6': 2,848 / * | 70 | **0.02** | 105 / 7,900 |

The tables' own bearing lengths are for the full row load. P.26 gives the length for a reaction
(750 psi): 1 1/2" to 4,000 lb and 1 3/4" at 6,000 lb on a 5 1/4" beam. The plate governs (section 3).

## 3. Ends

Reaction with the load over the lap, on a plate at 425 psi: 425 x 5.25 = 2,231 lb an inch.

| end | reaction | needs / has |
|---|---|---|
| `BM-S-HALL`, either | 1,168 x 8.5/2 = 4,962 lb | 2.2" / 2.75" (0.81) |
| `BM-M-HALL` | 900 x 3.75/2 = 1,688, 1,683 south | 0.8" / 2.75" |
| `BM-S-BATH-E`, either | 282 x 4.29/2 = 605 lb | 0.3" / 2.75" |

`BM-S-BATH-E`'s south end rests on the north half of `W-S-SN3`'s plate, over a pack of studs, and
`FO-A-HALL`'s trimmer butts its side. The gallery and nook ends hang in HHUS410s, 4,845 lb against
389 (`study_void.md` §2).

## 4. Plies

TJ-9000 p.28, the most a side may bring to one outside ply. `BM-M-HALL` takes 9 x 50 = 450 plf on
each face, past three rows of 10d (420): **two rows of 5" SDW22 at 19.2"**, one face, 565 (0.80). The
other two 3-ply beams take the same (450 and 250). The 3 1/2" beams are two plies nailed 2 rows 10d at 12", 370.

## 5. What is NOT graded here

- **The plate under `BM-M-HALL`'s south end takes two beams.** `BM-S-HALL`'s south studs stand on the
  2 3/4" of `BM-M-HALL` that lies on `W-M-C3`. All of both: D 337 + 1,807, L 1,346 + 1,530, S 2,678 →
  2,144 + 0.75 x 5,554 = 6,309 lb over 2.75 x 5.25 = 14.4 in² = **437 psi against 425 (1.03)** on SPF.
  The engine reads each end alone. A Douglas fir or southern pine top plate, or 1/8" more lap, clears it.
- The hangers, the post and the trimmer packs: `study_void.md`.

## Sources

- Weyerhaeuser TJ-9000 (July 2026), *Trus Joist Beam, Header and Column Specifier's Guide*, pp. 4, 8, 9, 26, 28:
  https://www.weyerhaeuser.com/application/files/7917/8525/8572/TJ-9000_Specifiers_Guide_for_Trus_Joist_Beams_Headers_and_Columns.pdf
- ASCE 7-16 §2.4.1; AWC NDS 2018 §3.10.2 (425 psi, SPF across the grain)
