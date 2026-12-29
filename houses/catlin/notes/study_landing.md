# ST-S2A's landing and the three steps to the attic study: hand-worked basis

**House:** catlin
**Structure:** `FS-A-LAND`, `BM-S-LAND-N`, `BM-S-LAND-S`, `P-S-LAND`, `ST-A-STEPS` and
their guards; `params/study_landing.py`
**Written:** 2026-12-25, by hand; the post and the south guard reworked 2026-12-26.
**Oracle for:** nothing in the engine; it grades the joists, the steps, the guards and the headroom itself.
**Companions:** `spiral_stair_basis.md` §3a (the kit), `spiral_column_load.md` (the beam under the post),
`study_void.md` (the opening).
**What is asked of the reviewer:** agree that the spiral ends at this landing and that the three steps are
a separate, ordinary flight.

> ⚠ **Two answers are owed before the permit set or the kit is ordered** (`tasks.toml`). The building
> official: the arrangement above, in writing. Mylen: the 10-tread Condor 60 at a 100.4" rise, the
> platform's true depth, and lagging it to wood on its north and west sides. If either is no, the
> spiral goes back to arriving at the attic floor.

---

## 1. Layout

| piece | where |
|---|---|
| Landing | x 273.5 to 311, y 69 to 105.75; top 19.6" under the attic floor |
| Kit's platform, its southeast corner | x 280 to 311, y 69 to 100 |
| Wood, an L round the plate's west and north | 6 1/2" and 5 3/4" wide |
| Steps | three risers of 6.53", two 10" treads, 36 3/4" wide, x 273.5 west to 253.5 |

Code wants a landing as wide as the flight and 36" deep in its direction (R311.7.6). From the first
riser at 273.5 it is 37 1/2" to the kit's east rail, and 36 3/4" across. The column stands in the corner as the
stair's newel. No code text addresses this exact arrangement, hence the question above.

There is **no east post**: it would stand on the kit's base plate and narrow the first tread.

## 2. Loads

40 psf live and 10 dead, with one 300 lb foot (R301.5) put where it hurts each part.

| part | working | value |
|---|---|---|
| West strip and half the steps | (9.5 × 36.75 + 10 × 36.75)/144 = 5.0 sf × 50 | 250 lb |
| … half to the post, half to the ledger | | 125 lb each |
| North strip | 40.5 × 5.5/144 = 1.5 sf × 50 | 77 lb |
| A quarter of the plate, by its north lags | 6.7 × 50 / 4 | 84 lb |
| **Post** | 125 + 300 | **425 lb** |
| **Ledger** | 125 + 77 + 84 + 300 | **586 lb** |

The column is still checked for the whole platform, so the plate's share is counted twice, on purpose.

## 3. The parts

| part | working | ratio |
|---|---|---|
| 2x6 joists, 26" clear | 300 lb mid-span: 163 lb-ft on S 7.56 = 258 psi against 875 × 1.3 | 0.23 |
| Post, 4x6 SPF, 94.9", 5 1/2" east-west | l/d 27.1; a 4x4 carries about 5,000 lb | under 0.10 |
| Its foot at (276.75, 70.75), whole on `BM-M-SPIRAL` | (425 + 260) / 19.25 = 36 psi against 425 | 0.08 |
| Stub tipping west: all 425 lb on the joist at x = 271.25, the post's edge at 274 | 425 × 2.75 = 1,169 lb-in; over 4.5" to the screws at 278.5 | 260 lb, 130 a screw |

**The two posts line up**: `P-S-LAND` stands against `P-S-NOOK`'s north face, east faces flush at x = 279.5. A
4x4 wholly in line would leave the steps' joist 4 3/4" outside it. **Two SDWS22800DB hold the stub down**, through its
5 1/2" into the nook post's side grain, 2 1/2" deep, 1 1/2" from the stub's top and bottom.

**The ledger** is four 2x6 on edge, 6" deep off the studs, so the joists and the kit's lags have
solid wood. It meets studs at x = 279, 295 and 311; the west joist line at 271 is 8" from the first, and the
plies carry it.

| term | working | value |
|---|---|---|
| Down, on three studs | 586 / 3 | 195 lb a stud |
| Turning it off the wall | joists and plate at its face, strip and foot on its middle: (125 + 84) × 6 + (77 + 300) × 3 | 2,385 lb-in |
| Pull on the top screws, 2 1/2" between rows | 2,385 / 2.5 / 3 | 318 lb a stud |

Use **two SDWS22800DB (8") a stud, each 1 1/2" from the ledger's top or bottom edge**, through all four
plies. Each has 2" in the stud: withdrawal in SPF is 187 lb/in (ER-192 Table 7), so 374 lb against 318,
**0.85**. Down, 98 lb a screw, small. That is the ledger alone; the joists, the post and the plate also hold its
front edge up, so the real turning is less. Nailing the outer plies on instead of screwing through is not
enough. Clamp the plies tight to the studs first: 1" of thread stands in the last ply. All this goes in
**before the board does**.

**Under the wall.** `W-S-SS2` stands between joists and nothing is under it on the main floor. The y = 112"
joist is tripled toward it from the centre bearing wall to the east wall, and both sisters stand under its studs (R502.4),
with blocking to y = 96 and y = 128 at x = 311. Extra on that pack, 586 lb near midspan: 586 × 7.85 × 9.94/17.79 =
2,570 lb-ft against 3 × 4,215, **0.20** before its share of floor.

**The steps** are three 2x12 stringers. Each head hangs on `BM-S-GALLERY`'s face in an **LSCZ**, packed out 3/4"
behind the top riser: 5.84" of beam behind it (4 1/8" needed) and 1.06" of stringer below the beam (2 5/8" allowed).
The feet stand on the landing's floor, over the west joist.

## 4. Guards, rail, light and edges

- **South side:** the nook's floor runs along the steps and past the landing's west end, 19.6" above it, with
  its header closing the face below. `RL-A-STAIR` stands on that edge. Where the nook stops, `RL-A-LAND-S`, a
  3/4" oak board 36" high, closes the slot between it and the kit's plate (x 273.5 to 280).
- `RL-A-LAND-E`, a 3/4" oak board 36" high, closes the 5 3/4" slot between the kit's east rail and the wall.
- Three risers need no handrail (R311.7.8 starts at four). `RL-A-STEPS-HR` is there anyway, at 34 1/4".
  Its
  two brackets screw to `RL-A-STAIR`'s posts, 3 1/2" south. It leaves 33.6" clear.
- `ED-A-STUDY-STEP-SC` lights the steps from over the oak infill, on the stair's 3-way.
- **Mark each step's edge** and the landing's: a 1 1/2" walnut strip let into the oak nosing, flush. A step
  down just inside a study door is easy to miss. Not in the model.

## 5. What is NOT graded here

- The kit's steel and its lags into the landing: the maker's.
- The ledger's plies acting as one between studs, taken from the through-screws.
- Whether the official reads the platform as part of this landing. That is the open question.

## Sources

- IRC 2018 R301.5, R311.7.5.1, R311.7.6, R311.7.8, R312.1, R502.4, as adopted by Minn. R. ch. 1309
- IAPMO UES ER-192 rev. 09/08/2026 Table 7 (SDWS22 withdrawal, SPF), as held in `library/hardware/fasteners.py`
- AWC NDS 2018 §3.7.1
