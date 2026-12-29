# The four center beams and the bath beam: hand-worked basis

**House:** catlin
**Structure:** `BM-M-HALL`, `BM-S-HALL`, `BM-S-BATH-E`, `BM-S-GALLERY`, `BM-S-NOOK-E`,
`BM-S-NOOK-N`
**Written:** 2026-12-25, by hand; the last three reworked 2026-12-26 with the larger nook.
**Oracle for:** `resolve/beam_takedown.py`, `beam_bearings.py` and `beam_stack.py`, reported by
`structural.floor_beam_span`; pinned by `tests/test_floor_beam_span.py`.
**Companions:** `spiral_column_load.md` (`BM-M-SPIRAL`, the other LVL read off this guide), `study_void.md` (the gallery and nook beams with 500 lb of people on them),
`header_spans_r602_7.md` §4 (what stands under `BM-S-BATH-E`).
**What is asked of the reviewer:** section 5, the plate under `BM-M-HALL`'s south end, and
section 6, the block that takes it through the floor.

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
| `BM-S-GALLERY` | joists from x 216: 35" / 2 = 1.46' | 15 | 58 | 0 | 73 |
| … and the nook, y 12 to 60 | 26 3/4" / 2 = 1.115' | 11 | 45 | 0 | + 56 on 4' |
| … and `ST-A-STEPS`, y 69 to 105.75 | half of 20" = 0.833' at 12 + 40 | 10 | 33 | 0 | + 43 on 3.06', and 300 lb |
| `BM-S-NOOK-E` | the nook's other half, 1.115' | 11 | 45 | 0 | 56 on 4' |
| `BM-S-NOOK-N` | the beam and half the gap to the y = 60 joist, 5.67" | 5 | 19 | 0 | 24 |

**The gallery beam** (reworked 2026-12-26: the nook now runs to y 60, and the steps are in). The steps' three
stringers hang on its face, so half their run is a strip as wide as the flight, and one 300 lb foot (IRC
Table R301.5) stands at the flight's middle. Feet from the south end, on 8.375':

| load | lb | at | to the south | to the north |
|---|---|---|---|---|
| Floor, 72.92 plf throughout | 611 | 4.19 | 305 | 305 |
| Nook, 55.73 plf from 0.51 to 4.51 | 223 | 2.51 | 156 | 67 |
| `BM-S-NOOK-N`'s end | 23 | 5.11 | 9 | 14 |
| Steps, 43.33 plf x 3.0625' + 300 | 433 | 6.79 | 82 | 351 |
| **Reactions** | 1,289 | | **552** | **737** |

- Shear is zero in the nook: (552 + 55.73 x 0.51) / (72.92 + 55.73) = 4.51'.
- M = 552 x 4.51 - 72.92 x 4.51²/2 - 55.73 x 4.00²/2 = 2,490 - 742 - 446 = **1,302 lb-ft**, or 8M/L² = 149 plf.
- Sag at midspan, each load as the uniform one that sags as much, a point as P b (3L² - 4b²) x 8 / 5L⁴: floor 72.9,
  nook 31.2, the 23 lb 4.0, the strip 12.7, the foot 30.0: **151 plf**, which governs. Live alone 58.3 + 25.0 +
  3.2 + 9.8 + 30.0 = **126 plf**.
- Bending 1,302 / 17,800 = 0.07. `study_void.md` §2 adds each load's own peak and gets 1,428, 0.08, a little over.

`BM-S-NOOK-E`, 5.11': south 223 x 2.604/5.115 = 113.5, 114 lb; zero shear at 0.51 + 113.5/55.73 = 2.55'; M = 289.3 - 115.7 =
173.6, 174 lb-ft, **53 plf**, live 42.

## 2. The rows

Weyerhaeuser **TJ-9000, July 2026**, 2.0E Microllam LVL, 11 7/8", Floor Load Tables (100%), read at
the next tabulated span. Shear is p.4's 3,950 lb a ply. Total load is at L/240, live at L/360, net
of the beam's weight. A star in the live row means the total load controls.

| beam | supports | span | row | plf | ratio | end shear |
|---|---|---|---|---|---|---|
| `BM-M-HALL`, 3-ply | `W-M-C3`, `W-M-C5` | 3.55' | p.9, 6': 4,272 / * | 900 | **0.21** | 1,598 / 11,850 |
| `BM-S-HALL`, 3-ply | `W-S-C2C`, `W-S-C4B` | 8.27' | p.9, 9'-6": 2,354 / 2,170 | 1,168 / 742 | **0.50** | 4,829 / 11,850 |
| `BM-S-BATH-E`, 3-ply | `W-S-SN3`, `W-S-BA-E1B` | 4.06' | p.9, 6': 4,272 / * | 282 | **0.07** | 572 / 11,850 |
| `BM-S-GALLERY`, 3 1/2" | `FO-A-STAIR`'s two trimmer packs | 8.38' | p.8, 9'-6": 1,569 / 1,446 | 152 / 127 | **0.10** | 737 / 7,900 |
| `BM-S-NOOK-E`, 3 1/2" | south pack, `P-S-NOOK` | 5.11' | p.8, 6': 2,848 / * | 53 | **0.02** | 114 / 7,900 |
| `BM-S-NOOK-N`, 3 1/2" | `BM-S-GALLERY`, `BM-S-NOOK-E` | 1.94' | p.8, 6': 2,848 / * | 24 | **0.01** | 23 / 7,900 |

The tables' own bearing lengths are for the full row load. P.26 gives the length for a reaction
(750 psi): 1 1/2" to 4,000 lb and 1 3/4" at 6,000 lb on a 5 1/4" beam. The plate governs (section 3).

## 3. Ends

Reaction with the load over the lap, on a plate at 425 psi: 425 x 5.25 = 2,231 lb an inch.

| end | reaction | needs / has |
|---|---|---|
| `BM-S-HALL`, either | 1,168 x 8.5/2 = 4,962 lb | 2.2" / 2.75" (0.81) |
| `BM-M-HALL` north | 900 x 3.83' less the south's 1,739 = 1,711 lb | 0.8" / 3.0" |
| `BM-M-HALL` south, `BM-S-HALL`'s end over it | 6,486 lb (section 5) | 2.9" / 3.75" (0.78) |
| `BM-S-BATH-E`, either | 282 x 4.29/2 = 605 lb | 0.3" / 2.75" |

`BM-S-BATH-E`'s south end rests on the north half of `W-S-SN3`'s plate, over a pack of studs, and
`FO-A-HALL`'s trimmer butts its side. The gallery and nook ends hang in HHUS410s, 4,845 lb against
987 with the steps and a person on them (`study_void.md` §2).

## 4. Plies

TJ-9000 p.28, the most a side may bring to one outside ply. `BM-M-HALL` takes 9 x 50 = 450 plf on
each face, past three rows of 10d (420): **two rows of 5" SDW22 at 19.2"**, one face, 565 (0.80). The
other two 3-ply beams take the same (450 and 250). The 3 1/2" beams are two plies nailed 2 rows 10d at 12", 370.

## 5. The plate that takes two beams

`BM-S-HALL`'s south end stands on `W-S-C2C`'s two end studs, and they stand on `BM-M-HALL`'s lap on
`W-M-C3`. That plate takes both beams. The load is over the lap, so the span does not see it.

**As first drawn**, a lap of 2 3/4" (beam from y 268):

- D 337 + 1,807, L 1,346 + 1,530, S 2,678: 2,144 + 0.75 x 5,554 = **6,309 lb**.
- 6,309 / (2.75 x 5.25) = **437 psi against 425, 1.03: it fails.** It needs 2.83" of lap.
- No C_b (NDS §3.10.4): the lap is at the plate's end.

**As drawn now**, the beam starts 1" further south (`N-M-C2-BM-S`, y 267), a lap of 3 3/4". 2" would
be better and does not fit: `CD-M-DATA-KITCH` crosses at y 265.5 to 266.5.

- That inch brings its own floor (D 11, L 45) and what stands on it: `W-S-C2C`, `W-A-C2M`, 18' of attic
  floor and of roof (D 48, L 60, S 52).
- D 2,203 + 0.75 x (L 2,981 + S 2,730) = **6,486 lb**, 329 psi, needs 2.9" (**0.78**).

**The studs under it**: `corner-end` and `stud-000`, 2x6 1.3E LSL, 16.5 in².

- The plate on their ends: 6,486 / 16.5 = 393 psi against 425 (**0.92**).
- As columns, TJ-9000 p.5 (F_c 1,835 psi, E_min 660,750): 102.9 / 5.5 = 18.7, F_cE = 1,553,
  C_P = 0.63 (c = 0.8, sawn; LSL is no worse), 1,160 psi, **0.34**. The gypsum and `W-M-HS4`'s
  corner hold them the weak way. No stud is added.

## 6. Through the floor to `W-B-CN`

The studs stand at y 267 3/4 to 270 3/4, x 213 1/4 to 218 3/4. Under them were two TJI 230 ends (the
west 2") and a floor truss end (the east 3 1/2"), and no solid wood. No engine check reads this.

**What was added (2026-12-25).**

- `FS-M-NE`'s 268" truss moves to 263 1/2" (`main_floor_truss_basis.md` §2). Nothing runs in that bay
  but two pipes square to the trusses, which still cross their webs, and `CD-B-KITCHEN` at y 280.
- `P-M-C3-SQUASH`: a 4x8 on end where the truss was, x 215 1/4 to 218 3/4, y 265 7/8 to 273 1/8,
  12 5/8" tall from `W-B-CN`'s top plate (-11 7/8") up **through the subfloor** to the sole plate. Cut the subfloor out round it:
  no plywood is left in the load's path.
- `W-M-C3`'s sole plate is DF-L No. 2 (`sole_plate_material_ref`); SPF would crush at 425.
- `P-B-CN-C3`: two 2x6 studs side by side in `W-B-CN`, y 265 3/4 to 268 3/4, 93 1/16" long, on the
  wall's own sole plate, which runs on uncut under them and keeps its anchors.
  `stud-000` (y 271 1/4 to 272 3/4) was already there. The sconce box between them stays.
  `BK-B-PLAY-TAPESTRY-ROD`'s first block is cut to butt the two studs.

The TJI ends get no credit: the block takes all 6,486 lb. The studs' load is centred at y 269 1/4.
It shifts 1" east, x 216 to 217: 6,486 x 1 / 103 = 63 lb of thrust, into the two floors.

| step | area | stress / allowable | ratio |
|---|---|---|---|
| studs on the DF-L sole plate, over the block only | 3 x 3.5 = 10.5 in² | 618 / 625 psi | **0.99** |
| sole plate on the block's end, y 265.88 to 270.75 | 4.88 x 3.5 = 17.1 in² | 380 / 625 | 0.61 |
| block, as a post (12.6 / 3.5 = 3.6, no buckling) | 10.5 in² at the least | 618 / 1,150 | 0.54 |

*The first row is a bound: any load the joist ends do take comes off it.* The studs bend 6,486 x 1 =
6,486 lb-in on S = 3 x 5.5² / 6 = 15.1 in³: 429 psi.

**Into the wall below.** The block stands over both supports, centres y 267 1/4 and 272:

- `P-B-CN-C3`: 6,486 x (272 - 269.25) / 4.75 = 3,755 lb. `stud-000`: 2,731 lb.
- Block on the DF-L plate: 3,755 / (2.88 x 3.5) = 373 psi; 2,731 / (1.5 x 3.5) = **520 against 625, 0.83**.
- The floor's own line there, 9' of truss and 4' of joist: 9 x 55 + 4 x 52 = 703 plf. Over
  (272 - 267.25) / 2 + 8 = 10.4" it adds 609 lb to `stud-000`: 3,340 lb.
- **`stud-000` is the support that carries it hardest.** On the DF-L plate 3,340 / 8.25 = 405 psi,
  0.65; on the treated SYP sole 405 / 565 = **0.72**; as a column 3,340 / 7,712
  (`main_floor_truss_basis.md` §5) = 0.43.
- `P-B-CN-C3`: 3,755 + 703 x 8/12 = 4,224 lb, 256 psi on 16.5 in²: 0.41 on the DF-L plate, **0.45** on the
  treated sole; the same column stress, 935: 0.27.

**One more stud, `P-B-CN-TRIM`**, under `FO-M-STAIR`'s south trimmer pack: two LVL plies, y 308 1/4 to
311 3/4, 2" onto the plate, 6" from the stud at y 304 where R602.3.3 allows 5" on a double plate.
The stud stands at y 310, under the pack. A bound on its load: a foot of floor, 52 plf x 7.94' / 2 =
206 lb, and the half of both stair flights that lands on this trimmer (`stair_stringer_ends.md`), all
taken to this end, 2 x 2.57' x 3.54' x 52 = 946 lb: 1,152 lb, 165 psi on the 7 in² of plate (0.26) and
0.15 of the column.

**The footing**, `FT-B-CN`, 25" x 10" on 2,000 psf: the load spreads at 45° from the 7" of studs to 27",
4.69 ft²: 1,383 psf, and the floor line, wall and footing 337 + 38 + 125: **1,883 psf, 0.94**. The pack under
`W-M-C3`'s passage header stands 10" south and its spread laps this one, so the strip has to even them
out: the whole line is 3,205 plf / 2.083 + 163 = 1,702 psf, 0.85.

## 7. What is NOT graded here

- The engine reads none of section 6: nothing grades a wall's point load where it crosses a floor.
- The hangers' capacity, the post and the trimmer packs: `study_void.md`.

## 8. Ply fasteners to order

Each row's own pattern (`PublishedSpan.ply_fastening`). An order count: one station at each end and
gaps no wider than the spacing, so stations per row = ceil(node length / spacing) + 1; count =
stations x rows x faces. TJ-9000 p.28 gives a 6" minimum end distance for bolts and screws (none for
nails); setting the end screws in that far never needs more than this count.

| Beam | Length | Pattern | Count |
|---|---|---|---|
| `BM-M-HALL` | 46" | SDW22500, 2 rows at 19.2" | (3 + 1) x 2 = 8 |
| `BM-S-HALL` | 102" | the same | (6 + 1) x 2 = 14 |
| `BM-S-BATH-E` | 51 1/2" | the same | (3 + 1) x 2 = 8 |
| `BM-M-SPIRAL` | 213 1/2" | SDW22634, 2 rows at 24", one face (p.30, 4 plies) | (9 + 1) x 2 = 20 |
| `BM-S-GALLERY` | 100 1/2" | 10d 0.131x3, 2 rows at 12" | (9 + 1) x 2 = 20 |
| `BM-S-NOOK-E` | 63 1/8" | the same | (6 + 1) x 2 = 14 |
| `BM-S-NOOK-N` | 23 1/4" | the same | (2 + 1) x 2 = 6 |

SDW22500 30, SDW22634 20, 10d 40. Not counted, no published row: `BM-S-VOID-E`, `BM-S-LAND-N`. Not counted,
treated: `BM-BW-FE`, `BM-BW-HOUSE-SEAT`, `BM-BW-GARAGE-SEAT` (the treated nail allowance does not read beams).

## Sources

- Weyerhaeuser TJ-9000 (July 2026), *Trus Joist Beam, Header and Column Specifier's Guide*, pp. 4, 5, 8, 9, 26, 28:
  https://www.weyerhaeuser.com/application/files/7917/8525/8572/TJ-9000_Specifiers_Guide_for_Trus_Joist_Beams_Headers_and_Columns.pdf
- ASCE 7-16 §2.4.1; AWC NDS 2018 §3.10.2 (425 psi, SPF across the grain); DF-L 625, SYP 565 and the
  SPF stud's 1,150 psi as `main_floor_truss_basis.md` §5 reads them
