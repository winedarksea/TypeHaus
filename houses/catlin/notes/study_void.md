# The study open to the roof — hand-worked basis

**House:** catlin
**Structure:** `FO-A-STAIR` (x 246–425.5, y 5.25–105.75), `BM-S-GALLERY`, `BM-S-NOOK-E`,
`P-S-NOOK`, `BM-M-NOOK-BLK`, `BM-S-VOID-E`, `FS-A-NOOK`, the guards; `params/study_gallery.py`
**Written:** 2026-12-21, by hand.
**Oracle for:** nothing in the engine; the joists and the two beams read their published rows
(`center_beams.md`), the rest is here.
**Companions:** `spiral_column_load.md`, `attic_hook.md`, `spiral_stair_basis.md`.
**What is asked of the reviewer:** section 4, wind on the south wall with no floor behind it.

> ⚠ The south trimmer pack does three jobs: it edges the floor, carries two beams past the balcony
> door, and spans the south wall sideways. It must be one length, wall to wall, and nailed down to
> `W-S-S2`'s plates (section 4). Do not splice it over the door.

---

## 1. Layout, and why it is where it is

- **The opening runs wall to wall in y**, so the solver lays its south trimmer pack (two 1 3/4 ×
  11 7/8 LVL) on `W-S-S2`'s plates. An edge a few inches inside the wall would have needed a
  separate ledge and a flat LVL tie. The north pack spans clear over `W-S-SS1`/`W-S-SS2`, which
  carry nothing now and keep a deflection gap (section 2).
- **The nook fills the southwest corner back in**, x to 282 and y to 42, for a floor to land
  hoisted loads on. It bears at both ends of every member; nothing cantilevers.
- **The column is at (277, 74).** East is held by the ceiling: 78" needs x ≤ 276.08. West is held
  by the only way into the study, 27 3/4" between the spiral and the west wall. North keeps the kit
  rail 1 3/4" off the wall (1 1/2" is the code's least). 277 keeps the passage and gives up the
  platform's last strip instead.
- **`FURN-A-STUDY-CURB`** closes that strip, x 275–277, 8" high, screwed down, so nobody stands
  where the ceiling is under 78". Measure the finished ceiling at x = 275 before ordering the kit.
- **Finish of the opening's edges** (not in the model; `finish-study-void-edges` carries it). South and
  east, 5/8" board over the LVL closes the band between the wall finishes above and below. North, the
  LVL is already flush with those finishes, and a board would cost the kit rail its clearance: sand and
  paint it. The gallery and nook beams are painted too.
- **Guards**, 36": the gallery line at x = 243.5 stops at y = 72.25, where two bars tie it to the
  kit's own post; the nook line turns at y = 39.5; the hoist section lifts out.

## 2. Beams

Attic floor 40 + 10 psf. LVL 2.0E: F_b 2,600 psi, F_v 285 psi. One 3 1/2 × 11 7/8: S = 82.3 in³,
M allowed 17,800 lb-ft.

| member | working | value | ratio |
|---|---|---|---|
| Gallery beam, joists cut at x 246 | 50 × 1.4 = 70 plf on 8.38' | 614 lb-ft | |
| … plus the nook, 75 plf on its south 3' | 225 lb at 1.9': 225 × 1.9 × 6.5/8.38 | 332 lb-ft | |
| **Gallery beam** | sum | **946 lb-ft** | **0.05** |
| … with 500 lb of people and boxes mid-length | + 500 × 8.38/4 = 1,048 | 1,994 lb-ft | 0.11 |
| Its south end, hung in the pack | 293 + 174 | 467, take 510 lb | |
| Nook beam | 75 plf on 3.06', + 500 lb mid-span | 470 lb-ft | 0.03 |
| Its south end | 115 lb, + 250 | 365, take 420 lb | |
| Nook joists, 36" | published row 19'-10" | | tiny |

**South pack over the balcony door**, on its own, ignoring the wall under it: 510 lb at 2.5' and
420 lb at 5.35' from `W-S-C1`, on 18'. R_w = (510 × 15.5 + 420 × 12.65)/18 = 734 lb. M at 5.35' =
734 × 5.35 − 510 × 2.85 = **2,470 lb-ft against 17,800: 0.14.** So the door's header still carries
nothing but wall, which is what keeps it nonbearing.

**North pack**, 17.8' from the centre wall to `W-S-E1`, touching nothing between: 344 lb from the gallery
beam at 2.4', and 120 plf of `W-A-SN`, its bookcase and 8" of floor. M = 714 + 120 × 17.8²/8 =
**5,470 lb-ft against 17,800: 0.31**; deflection 0.32" = L/670, so the wall below keeps its gap.

**Beam ends.** The three ends hung in the packs take **HHUS410**, (30) + (10) 0.162 × 3 1/2 nails: 4,845
lb floor against 510, **0.11** (SPF/HF column, the house rule; the LVL packs would allow 5,635). The nook beam's north end sits on the post under a KBS1Z strap.

`BM-S-VOID-E` spans nothing. It lies on `W-S-E1`'s plate and fills the height the cut joist ends
used to fill, so the rafter plate above and the wall below stay tied.

## 3. The nook post

| term | working | value |
|---|---|---|
| Load | 115 + 75 + 500, all 500 standing at the post | 690, take 700 lb |
| 4 × 4 SPF, 108" | l/d = 30.9; F_cE = 0.822 × 440,000 / 30.9² = 379 psi, × 12.25, × 0.85 | 3,950 lb |
| Post | 700 / 3,950 | 0.18 |
| Block between joists y = 32 and 48 | 700 × 16/12/4 | 233 lb-ft, tiny |
| Each joist, west reaction | 350 × 12.5/17.8 + 66.7 plf × 17.8/2 = 246 + 593 | 839 lb |
| Its greatest moment, where shear is zero | (839 − 350)/66.7 = 7.33' from the west | |
| | 839 × 7.33 − 350 × 2.03 − 66.7 × 7.33²/2 = 6,150 − 711 − 1,792 | 3,647 / 4,215 = **0.87** |

The 0.87 has the full 40 psf on the study floor and the 700 lb at the same time. The block hangs in
two **IUS3.56/11.88** hangers, 1,220 lb each against 350 (SPF column), 12 face nails 0.148 × 3 and none
in the block. The joist webs under them are packed out to the flange edges, both sides. It is a block and not a joist line because the living-room cans need the bay.

## 4. Wind on the south wall

The floor used to brace this wall's top. Now, between the nook (x 282) and the east wall, nothing
does for 12.3'. The pack, laid flat on the plates, spans it sideways.

| term | working | value |
|---|---|---|
| Wind, components and cladding | V 115, Exposure B, zone 4–5, ASD | 15.7 psf |
| From the wall below | 15.7 × 4.5' | 70 plf |
| From the gable above | shorter there, its studs reach the roof | 45 plf |
| Pack on the flat | 11.875 × 3.5²/6; 11.875 × 3.5³/12 | S 24.2 in³, I 42.4 in⁴ |
| Moment | 115 × 12.3² / 8 | 2,175 lb-ft |
| **Bending** | 2,175 × 12 / 24.2 = 1,080 psi against 2,600 × 1.6, no flat-use bonus | **0.26** |
| Deflection, pack alone | 5wL⁴/(384EI), E 2.0 × 10⁶ | 0.70" = L/210 |
| Deflection with the wall's two top plates and the gable's sole plate sharing | three 2x6 on edge, I 62 at E 1.4: EI 87 beside 85 | 0.35" = L/420 |

L/240 is a fair limit for a wall under gypsum; the shared figure is the real one, and it depends on
the nailing. **Nail the pack down to the plates and the gable's sole plate down to the pack with
two rows at 8".** End reaction 115 × 12.3/2 = 707 lb: at the east into `W-S-E1`'s plates, at the
west into the nook deck, 707 lb over its 36" depth = 235 plf in glued and nailed plywood, and on
into the gallery floor through the plywood lapping `BM-S-GALLERY`.

**East wall**, 8.4' without a deck: 100 plf × 8.375²/8 = 877 lb-ft on `BM-S-VOID-E` laid flat,
S 24.2 → 435 psi, 0.10. The roof braces its head at the same height.

**North wall** (`y = 108`) is inside the house: 5 psf, nothing to check.

**The partitions under the north pack.** `W-S-SS1` and `W-S-SS2` carry nothing since the winder went, so
they stop 3/4" short of the pack like every other partition (`partition_top_deflection.md`).

## 5. What is NOT graded here

- The house's lateral system. The attic deck loses about 125 sf out of 1,296 beside the south wall.
  `structural.braced_wall_panels` still passes, but the prescriptive rule does not look at the hole.
- The guard posts' screws. They follow the type's published base; the lift-out section must meet
  the same 200 lb when fitted.
- Sound and heat: one air volume over two storeys, see `system1_study_supply.md`.

## Sources

- IRC 2018 Tables R301.5, R301.7; §R312.1; §R602.7; §R602.10
- ASCE 7-16 §30.4 (components and cladding), at the plan's 115 mph, Exposure B
- Simpson face-mount hanger tables, 3 1/2 × 11 7/8 rows (HHUS410, IUS3.56/11.88)
- AWC NDS 2018 §3.7.1, Table 4B; LVL 2.0E 2,600F, typical published values
- Weyerhaeuser TJ-4000 (July 2025) pp.6–7
