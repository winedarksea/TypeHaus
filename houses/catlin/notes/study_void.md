# The study open to the roof — hand-worked basis

**House:** catlin
**Structure:** `FO-A-STAIR` (x 252.75–425.5, y 6.5–105.75), `BM-S-GALLERY`, `BM-S-NOOK-E`,
`BM-S-NOOK-N`,
`P-S-NOOK`, `BM-S-VOID-E`, `FS-A-NOOK`, the guards; `params/study_gallery.py`
**Written:** 2026-12-21, by hand; reworked 2026-12-25 (west edge from 246 to 252.75),
2026-12-26 (the nook runs north to the steps) and 2026-12-28 (south edge 5.25 to 6.5, with the 5/8" lining).
**Oracle for:** nothing in the engine; the joists and the three beams read their published rows
(`center_beams.md`), the rest is here.
**Companions:** `study_landing.md`, `spiral_column_load.md`, `attic_hook.md`,
`spiral_stair_basis.md`.
**What is asked of the reviewer:** section 4, wind on the south wall with no floor behind it.

> ⚠ The south trimmer pack does three jobs: it edges the floor, carries two beams past the balcony
> door, and spans the south wall sideways. It must be one length, wall to wall, and nailed down to
> `W-S-S2`'s plates (section 4). Do not splice it over the door.

---

## 1. Layout, and why it is where it is

- **The opening runs wall to wall in y**, so the solver lays its south trimmer pack (two 1 3/4 ×
  11 7/8 LVL) on `W-S-S2`'s plates. An edge a few inches inside the wall would have needed a
  separate ledge and a flat LVL tie. The north pack spans clear over `W-S-SS1`/`W-S-SS2`, which
  keep a deflection gap under it (section 2).
- **The nook fills the west end back in**, x to 279.5 and y to 69, where the steps start: with the gallery it
  is one room, 56" × 59" inside the guards, and the floor hoisted loads land on. It bears at both ends of
  every member; nothing cantilevers. **x = 279.5 is the limit:** a floor to 282 covers the spiral's top
  tread and fails headroom. It leaves 1 1/2" to the kit's rail.
- **The column is at (311, 69)**, 34" east of its first place, because the spiral now stops at a
  landing 19.6" under the attic floor (`study_landing.md`). x ≤ 311.5: past it the ceiling over the
  platform and the platform over the treads both run out. y = 69 leaves the landing 36 3/4" to the
  north wall and the kit's rail 6 3/4" off it.
- **The way into the study** from the hall is x 219 to 273.5, 54", under the landing's west edge. South of
  the spiral, 33" stays clear between its rail and the wall: put no furniture west of x = 345 there.
- **Finish of the opening's edges** (not in the model; `finish-study-void-edges` carries it). South and
  east, 5/8" board over the LVL closes the band between the wall finishes above and below. North, the
  LVL is already flush with those finishes, over the landing: sand and paint it. The gallery and nook beams are painted too.
- **Guards**, 36": `RL-A-STAIR` runs along the nook's north edge at y = 66.5, over the steps, and turns south
  along x = 277 to y = 39.5; the hoist section from there to y = 9 lifts out.

## 2. Beams

`structural.floor_beam_span` counts the steps too, as `center_beams.md` §1 works them: 0.07 in bending, against the
0.08 here, which adds peaks that stand at different places. Attic floor 40 + 10 psf. LVL 2.0E: F_b 2,600 psi, F_v 285 psi. One 3 1/2 × 11 7/8: S = 82.3 in³,
M allowed 17,800 lb-ft.

| member | working | value | ratio |
|---|---|---|---|
| Gallery beam, joists cut at x 252.75 | 50 × 1.46 = 73 plf on 8.38' | 641 lb-ft | |
| … plus the nook, 56 plf on y 12 to 60 | 223 lb at 2.51' | |
| … plus `BM-S-NOOK-N` | 23 lb at 5.11' | |
| Those three | R_S 469, shear zero at 3.89' | 963 lb-ft | |
| … plus `ST-A-STEPS`, half its 5.1 sf and one 300 lb foot | 428 lb at 1.59' from the north | |
| **Gallery beam** | shear zero at 4.48' | **1,291 lb-ft** | **0.07** |
| … with 500 lb of people and boxes mid-length | | 2,332 lb-ft | 0.13 |
| Its south end, hung in the pack | | 547 lb | |
| Its north end | | 737 lb; 987 with the 500 | |
| Nook beam, 56 plf on 4' of its 5.11' | 174 lb-ft; + 500 lb mid-span | 813 lb-ft | 0.05 |
| Its south end | 114 lb, + 250 | 364 lb | |
| Nook header `BM-S-NOOK-N`, 1.94' | 24 plf of floor, half the gap to y = 60 | 23 lb an end | tiny |
| Nook joists, 26" | published row 19'-10" | | tiny |

**South pack over the balcony door**, on its own, ignoring the wall under it: 547 lb at 2.92' and
364 lb at 5.15' from `W-S-C1`, on 18'. R_w = (547 × 15.08 + 364 × 12.85)/18 = 718 lb. M at 5.15' =
718 × 5.15 − 547 × 2.23 = **2,478 lb-ft against 17,800: 0.14.** So the door's header still carries
nothing but wall, which is what keeps it nonbearing.

**North pack**, 17.8' from the centre wall to `W-S-E1`, touching nothing between: 737 lb from the gallery
beam at 2.9', and 120 plf of `W-A-SN`, its bookcase and 8" of floor. R_w = 618 + 1,068 = 1,686, shear zero
at 7.9': **5,893 lb-ft against 17,800: 0.33**; deflection 0.35" = L/609, so the wall below keeps its gap.

**Beam ends.** The three ends hung in the packs take
**HHUS410**, (30) + (10) 0.162 × 3 1/2 nails: 4,845 lb floor against 987, **0.20** (SPF/HF column, the house
rule; the LVL packs would allow 5,635). The nook beam's north end sits on the post under a KBS1Z strap.

The nook header's **two ends** take **HUCQ410-SDS**, flanges turned in: 3,240 lb (C-C-2026 p.160, SPF/HF) against 273
with a person on it, 0.08. An outside flange would have no wood behind it at the east, where `BM-S-NOOK-E` stops flush
with the header, and would run under a step stringer's LSCZ at the west. The header and the south stringer
share the y=69" line, so that stringer's LSCZ folds to its **north** face.

The nook header's fasteners go through the full 3 1/2" of the beam that carries it. A joist offcut runs from its
back to the y = 60 joist at x = 265, so the guard posts screwed at its face cannot roll it (`tasks.toml`); pack that joist's web where it lands.

**Guard blocks.** 200 lb at 37 1/2" over a 5" base, 3 1/2" between screw rows, pulls 7,500 / 3.5 = 2,140 lb on one row.
Where that row is in a 2x12 block, **four SDWS22400DB (4")** fix the block to the LVL: 4 x 405 x 1.6 = 2,592 lb
(ER-192 Table 5, 1 1/2" side member), **0.83**.

`BM-S-VOID-E` spans nothing. It lies on `W-S-E1`'s plate and fills the height the cut joist ends
used to fill, so the rafter plate above and the wall below stay tied.

## 3. The nook post

| term | working | value |
|---|---|---|
| Load | 114 + 23 + 500, all 500 standing at the post | 637, take 700 lb |
| 4 × 4 SPF, 108" | l/d = 30.9; F_cE = 0.822 × 440,000 / 30.9² = 379 psi, × 12.25, × 0.85 | 3,950 lb |
| Post | 700 / 3,950 | 0.18 |
| Its foot, whole on `BM-M-SPIRAL` | 700 / 12.25 = 57 psi | tiny |

It stands at (277.75, 67.25), y 65.5 to 69, through the sheet and on the beam under the spiral, so it needs
no block and loads no I-joist. `spiral_column_load.md` carries the 700 lb on down.

## 4. Wind on the south wall

The floor used to brace this wall's top. Now, between the nook (x 279.5) and the east wall, nothing
does for 12.5'. The pack, laid flat on the plates, spans it sideways.

| term | working | value |
|---|---|---|
| Wind, components and cladding | V 115, Exposure B, zone 4–5, ASD | 15.7 psf |
| From the wall below | 15.7 × 4.5' | 70 plf |
| From the gable above | shorter there, its studs reach the roof | 45 plf |
| Pack on the flat | 11.875 × 3.5²/6; 11.875 × 3.5³/12 | S 24.2 in³, I 42.4 in⁴ |
| Moment | 115 × 12.5² / 8 | 2,246 lb-ft |
| **Bending** | 2,246 × 12 / 24.2 = 1,114 psi against 2,600 × 1.6, no flat-use bonus | **0.27** |
| Deflection, pack alone | 5wL⁴/(384EI), E 2.0 × 10⁶ | 0.75" = L/200 |
| Deflection with the wall's two top plates and the gable's sole plate sharing | three 2x6 on edge, I 62 at E 1.4: EI 87 beside 85 | 0.37" = L/400 |

L/240 is a fair limit for a wall under gypsum; the shared figure is the real one, and it depends on
the nailing. **Nail the pack down to the plates and the gable's sole plate down to the pack with
two rows at 8".** End reaction 115 × 12.5/2 = 719 lb: at the east into `W-S-E1`'s plates, at the
west into the nook deck, 719 lb over its 64" depth = 135 plf in glued and nailed plywood, and on
into the gallery floor through the plywood lapping `BM-S-GALLERY`.

**East wall**, 8.4' without a deck: 100 plf × 8.375²/8 = 877 lb-ft on `BM-S-VOID-E` laid flat,
S 24.2 → 435 psi, 0.10. The roof braces its head at the same height.

**North wall** (`y = 108`) is inside the house: 5 psf, nothing to check.

**The partitions under the north pack.** `W-S-SS1` and `W-S-SS2` carry nothing from above (the
landing's ledger hangs on `W-S-SS2`'s studs, `study_landing.md`), so they stop 3/4" short of the pack like every other partition (`partition_top_deflection.md`).

## 5. What is NOT graded here

- The house's lateral system. The attic deck loses about 107 sf out of 1,296 beside the south wall.
  `structural.braced_wall_panels` still passes, but the prescriptive rule does not look at the hole.
- The guard posts' screws. They follow the type's published base; the lift-out section must meet
  the same 200 lb when fitted.
- Sound and heat: one air volume over two storeys, see `system1_study_supply.md`.

## Sources

- IRC 2018 Tables R301.5, R301.7; §R312.1; §R602.7; §R602.10
- ASCE 7-16 §30.4 (components and cladding), at the plan's 115 mph, Exposure B
- Simpson face-mount hanger tables, 3 1/2 × 11 7/8 rows (HHUS410)
- AWC NDS 2018 §3.7.1, Table 4B; LVL 2.0E 2,600F, typical published values
