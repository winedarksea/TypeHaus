# Sunken-garden court — the closed free body, worked by hand

> ## ⚠ STILL A SCREENING. IT NOW CLEARS, AND THAT IS NOT A STAMP.
> This note supersedes the **conclusion** of `notes/sunken_garden_retaining_screening.md`
> and **not its arithmetic**. That note found `W-SG-W2`, `W-SG-E2` and `W-SG-S` at FS
> 0.58–0.64 against sliding where IRC R404.4 requires 1.5, and *as an isolated free
> cantilever each wall really is there*. Its §4 table is the frozen oracle for
> `engineering/retaining_basis.analyse()` and must not be restated or "corrected".
>
> What was wrong was the free body, not the mechanics. The three walls are not three
> cantilevers. They are three sides of a **closed loop of cast concrete**, and two of them
> face each other across a 19'-0" court and cancel.
>
> Every geotechnical input below is still a presumptive code-table value on a site with **no
> geotechnical report**, and the soil class comes from a survey for the wrong county. **FS
> 1.63 against 1.50 is a screening that clears. It is not a design and it is not a seal**, and
> `FoundationWall.engineering_spec` stays unset for the reason the screening note's §6 gives.
>
> **RE-WORKED BY HAND FOUR TIMES. THE FIRST THREE TOOK THE TOP OF THE WALL DOWN AND WERE
> FREE; THE FOURTH SPENDS MARGIN ON PLAN, DELIBERATELY.**
>
> *First* (2026-09-05), the three retaining footings rose 9" so that their tops became the
> court's walking surface (`params/sunken_garden._wall_bottom`, which is now `_court_top`):
> stem 10.37' → 9.62', `H` 11.37' → 10.62'.
>
> *Then* (2026-09-05), the owner capped the run at 36" out of the yard and the tops fell 4"
> from +0'-6" to +0'-2": stem 9.62' → 9.2865', `H` 10.62' → 10.2865'.
>
> *Then* (2026-09-10), **all five court walls came flush with the porch datum at 0'-0"** —
> one form height, one strip-and-set, one continuous top line, no 2-inch jog at the porch
> corner. The tops fell the last 2": stem 9.2865' → **9.1198'**, `H` 10.2865' →
> **10.1198'**. `SPEC.retaining_top_ft` is `porch_top_ft` now, not a figure derived off
> grade; the 36" is a RESULT, and against the yard `plan/site.py` now authors at -3'-4" the
> run stands 40" out of it.
>
> Thrust goes as `H²` and the resisting weights fall linearly, so all three of those moves
> pushed the same way.
>
> *Then* (2026-09-10), **two PLAN changes, and neither touches `H`.** The court's clear
> length went 28'-0" → **26'-0"**, which shortens `W-SG-W2` and `W-SG-E2` from 18'-4" to
> **16'-4"**; and the footing strip went 8'-0" offset 6" into the court → **7'-0" centred on
> the wall axis**, toe 4'-0" → **3'-0"**, heel held at 3'-0".
>
> The 8'-0" was a fossil. §3 records that the eccentricity check forced the strip from 7'-0"
> to 8'-0", and it did — at `H` = 11.3698'. Three height cuts later, at `H` = 10.1198', a
> 7'-0" centred base puts the resultant 0.800' off centre against a kern of 1.167', a 31%
> margin. The discipline of adding a table row after each height cut was applied to §6's bar
> schedule and never to §3's width, and the rejected row had crossed sides exactly as
> `#6 @ 16"` and `#5 @ 10"` did.
>
> **Neither plan change is free, and the length one is what costs.** Shortening the side
> walls removes base friction while the south wall's unopposed thrust holds — the resultant
> is the south wall's alone and the south wall is the court's WIDTH — so the system ratio
> falls. Narrowing the footing is nearly free by comparison: a foot of toe is 150 plf out of
> 5,578. **Never cut the heel**; see §7c for why.
>
> The compound of all four moves: FS **1.58 → 1.71 → 1.77 → 1.80 → 1.63** sliding, toe
> flexure 0.72 → 0.61 → 0.56 → 0.54 → **0.70**, stem flexure 0.72 → 0.65 → **0.61**
> (a stem property — the fourth move does not reach it).
>
> **Nothing here was recomputed from the engine's output**; §4, §6 and §7 are worked term by
> term below and the engine is then checked against them, which is the only order in which
> an oracle means anything. The fourth pass moves the PER-LINEAL-FOOT terms as well as the
> lengths, so §4 and §7 were re-run end to end rather than patched. The engine then
> reproduced §4's `system_demand` 61,446.1 lb and `system_capacity` 100,047 lb to the digit.
>
> **A FIFTH PASS (2026-09-20) ADDS A LOAD, NOT A DIMENSION: the raised-garden apron's
> surcharge (§4c).** The apron stands on its pad 4'-0" down, inside the soil these walls
> retain, and nothing had carried its weight onto them. Worked by hand in §4c as a rigid-wall
> Boussinesq strip on the heel's virtual back: +69.0 plf of thrust per wall at 110 pcf.
> System FS **1.63 → 1.59**; overturning 2.41 → 2.33; e 0.800' → 0.870'; stem flexure
> 0.61 → 0.62; the no-stone sensitivity 1.16 → 1.14. **Every number in §4, §5, §5a, §6, §7
> and §8 that this moves is kept where it was, marked superseded in place, with the new one
> beside it** — the graded figures are §4c's. Still clears; the margin is now 6.2%.
>
> **A SIXTH PASS (2026-09-21) CHANGES THE APRON'S UNIT (§4d):** Allan Block AB Classic at
> 130 pcf in place. The net surcharge falls 109.4 → 80.0 psf (0 at 130 pcf); system FS
> **1.59 → 1.60**, overturning 2.33 → 2.35. §4d lists every number it moves.

**House:** catlin, Ramsey County, Minnesota (MN Residential Code 2020, adopting the 2018 IRC).
**Written:** 2026-08-30, by hand, before the calculation it oracles was encoded.
**Oracle for:** `engineering/retaining_system.py` and `engineering/retaining_basis.py`,
reported by `structural.foundation_unbalanced_fill`; reproduced by
`tests/test_retaining_court.py`.
**Companions:** `notes/sunken_garden_retaining_screening.md` (the isolated-wall case, still
correct on its own terms), `notes/superseded/balcony_lateral_bracing_design.md` (the structure standing
on these walls).

---

## 0. The convention question, worked both ways, with a stated choice

The screening note and the engine both read the wall's own bottom as the **underside** of
the footing. It is the **top**. `resolve/envelope.py::_resolve_footing` resolves a
wall-hosted footing at `z1 = wall.z0_m`, so the footing hangs entirely below the wall — and
that same line is why the 2026-09-05 move had to be made by raising the WALL bottom, since
`depth` pushes only `z0` down and `bottom_elevation` is ignored on this branch:

```
                        before 09-05      after 09-05      after 09-10
W-SG-E2     z0          -118.4375"        -109.4375"       -109.4375"   (the wall)
            z1            +6.0000"          +2.0000"          0.0000"   (the porch datum)
FT-SG-E2    z0          -130.4375"        -121.4375"       -121.4375"   (the footing,
            z1          -118.4375"        -109.4375"       -109.4375"    wholly below it)
```

Two different heights were being conflated, and the choice matters because they differ by a
whole footing depth:

| quantity | value | what it is for |
|---|---|---|
| `unbalanced_fill` | **9.1198'** | the **IRC** quantity — fill against the wall, to the wall's base. R404.1.1's 48" threshold and Table R404.1.2(8)'s rows are read against it. Authored as `_ret_top - _wall_bottom`, so it followed the move on its own. |
| `H` for stability | **10.1198'** | top of retained soil to the **underside of the footing**. Soil bears on the back of the heel as well as the back of the stem, and the plane being slid along is the footing's underside. |
| stem height | **9.1198'** | what stands above the footing — the concrete's own weight, the soil column on the heel, and the flexural cantilever in §6. |

**Worked the other way,** for the record — the confusion this convention exists to prevent:
if the wall bottom were read as the footing underside, the stem would be 8.1198' and `H`
9.1198', giving a thrust of `½ × 60 × 9.1198² = 2,495 plf` instead of 3,072 — **19% light** — while also
under-counting the stem's own dead weight and the soil on the heel by a foot each. The two
errors are in opposite directions and **do not cancel**.

**Choice: `H` runs to the footing underside**, and `unbalanced_fill` keeps its IRC meaning.
Everything below uses that. `retaining_wall.BASIS_VERSION` went 1 → 2 for it.

---

## 1. The free body — what is actually built

> **HISTORY (2026-11-22).** The graded numbers are §15's: one body off the resolved solids,
> 17'-0" clear, S 18.0' on axes, W-SG-ARCH 12" x 12" in the footing plane, `#5 @ 10"`, dry FS
> **1.571** (no-stone 1.12). Figures below (19'-0" x 26'-0", 20'-0" S, 12" x 17 1/2", `#5 @ 7"`,
> FS 1.63 / 1.735, no-stone 1.16-1.24) are the record of how the design got here.

Plan, at the footing level. The court is 19'-0" clear × 26'-0", walls 12" cast concrete:

```
                     N-SG-MW                         N-SG-ME
      x=8.0  ---------+=================================+--------- x=28.0
                      |   W-SG-ARCH  (grade beam)       |
                      |   12" x 17 1/2", 20'-0" clear   |      y = -11.00
                      |   BURIED — top is the garden    |
                      |   floor's underside             |
                      |                                 |
       soil    -->    |                                 |    <--    soil
       pushes  -->    | W-SG-W2            W-SG-E2      |    <--    pushes
       EAST    -->    | 16'-4"             16'-4"       |    <--    WEST
                      |                                 |
                      |          the court              |
                      |        19'-0" x 26'-0"          |
                      |                                 |
      x=8.0  ---------+=================================+--------- x=28.0
                     N-SG-SW      W-SG-S              N-SG-SE       y = -27.33
                                  20'-0"
                            ^  ^  ^  ^  ^  ^  ^
                            soil pushes NORTH — unopposed
```

Section, one side wall, west (retained) to east (court):

```
    0'-0"   ============  top of wall = the PORCH DATUM, and the terrace the apron holds
            |          |    (40" over the -3'-4" yard the site now authors)
            | 12" stem |   <-- soil, 9'-1 7/16" of it, pushing this way
   terrace  |          |
   at 0'-0" |          |
            |          |
  -9'-1 7/16"   +------+----------+    <-- footing TOP = wall bottom = THE COURT FLOOR
                | 3'-0" |  1'-0"  | 3'-0"       7'-0" x 1'-0" strip
                |  heel |  stem   |  toe        CENTRED on the wall axis
  -10'-1 7/16"  +-------+---------+
                |  42" of ASTM C33 #57 washed crushed stone  |
                |  (FB-SG-*, non_frost_susceptible, no pipe)|
  -13'-7 7/16"  +--------------------------------------------+
```

**The toe IS the walking surface (2026-09-05).** It used to top out 5 1/2" below the rim
slab's underside with fill in the gap. `SL-SG-FLOOR` now carries five `FO-SG-TOE-*` voids —
W/E/S over these three strips, N-W/N-E over the two porch strips, which came up to the same
plane later the same day — so the rim bills net concrete while its `outline` still spans the
whole 494 sf court, which is what every derivation that gates on `category == "slab"` needs
(see the note at those openings). The net rim polygon's intersection with every FT-SG-*
footprint is 0.000 sf; it was 2.0 sf for one day, where the W/E toes were cut to the FIELD's
north edge and the footings run 6" further. **The invariant is now asserted rather than
measured by hand** — `test_retaining_court.py::test_the_net_rim_laps_no_footing` — because
the 2026-09-10 pass moved both of its inputs at once, the court's length and the toe reach.

**The one thing this drawing says that the old one did not:** `W-SG-W2` and `W-SG-E2` are
the same wall mirrored about x = 18'-0". Same 12" section, same top (0'-0"), same bottom
(−9'-1 7/16"), same 16'-4" length, same footing. Their thrusts are **equal and opposite**,
and they are joined at the south by `W-SG-S` through a cast corner and at the north by
`W-SG-ARCH`. What is between them is concrete, not air.

### The E-W cancellation, from the model's own constants and not asserted

`params/sunken_garden.py` derives both walls from one set of numbers, which is why they are
identical rather than merely similar:

| | `W-SG-W2` | `W-SG-E2` |
|---|---|---|
| nodes | `N-SG-MW` → `N-SG-SW` | `N-SG-SE` → `N-SG-ME` |
| axis | x = `_x_ax_w` = 8.000' | x = `_x_ax_e` = 28.000' |
| length | `_y_ax_mid − _y_ax_s` = 16.3333' | the same expression | 
| top / bottom | `_ret_top` / `_wall_bottom` | `_ret_top` / `_wall_bottom` |
| fill | `_ret_unbalanced_fill` | `_ret_unbalanced_fill` |
| assembly | `SUNKEN_GARDEN_WALL` | `SUNKEN_GARDEN_WALL` |

Every field is the **same symbol**, not a matching literal. There is no arithmetic by which
one can differ from the other, and the cancellation is therefore exact:

```
P_W2 · L_W2 · (+x)  +  P_E2 · L_E2 · (−x)  =  0        identically
```

**The sum is taken over the whole group as one rigid body, not by pairing walls up.** That is
deliberate: pairing needs a special case for "the unopposed one", and it gives no answer at
all for a wall whose restraint reaches nothing. Summed as a resultant, a wall with no partner
simply keeps its thrust.

---

## 2. Geotechnical inputs

Unchanged from `sunken_garden_retaining_screening.md` §3, which is where they are argued.
Repeated here only so this note can be read term by term:

| quantity | value | source |
|---|---|---|
| soil class | GM (silty gravel) | `plan/site.py` states it for this Ramsey parcel; the MN profile carries the same GM regionally |
| active EFP | 45 psf/ft | IBC Table 1610.1 — **see the correction below; the GM row is 40** |
| **at-rest EFP** | **60 psf/ft** | IBC Table 1610.1, same row — **this is the graded case, see §4** |
| allowable bearing, on the stone | 3,000 psf | IBC Table 1806.2 class 3 |
| friction, on the stone | **0.35** | IBC Table 1806.2 class 3, footnote a — × dead load |
| friction, on the site's own GM | 0.25 | class 4 — the **no-stone** sensitivity, §5 |
| soil unit weight | **110–130 pcf, a band** | no code table publishes one; both ends run |
| concrete unit weight | 150 pcf | conventional |
| f'c | **3,000 psi** | IRC Table R402.2, foundation walls exposed to weather, severe |

**Severe weathering is not a map lookup in Minnesota.** MN Rules 1309.0301 subp. 2 amends
IRC Table R301.2(1) and writes "Severe" into the weathering column outright. (The figure to
cite if one ever had to is R301.2(**4**); R301.2(3) is the 2012/2015 numbering.)

**The 0.35 is traced, not assumed.** It is IBC Table 1806.2's *class 3* row — "sandy gravel
and/or gravel" — and the engine reaches it only through
`FootingBedding.non_frost_susceptible=True`, which is an authored ASTM D422 gradation claim
(<6% passing #200) about the very stone under these footings. It is **not** inferred from the
`aggregate` free-text string. Eleven footings in this structure already stake their frost
design on that same claim (`structural.frost_depth`, ASCE 32 soil replacement, 2026-08-29).
**§5 says what happens if the bed is not built as specified.**

### ⚠ Correction: the active EFP cited for GM is the wrong row, in the safe direction

`sunken_garden_retaining_screening.md` §3 cites **45 psf/ft** active for GM silty gravel, and
this note repeated it. IBC Table 1610.1's **GM** row is **40 psf/ft**; 45 is the **GC** and
**SM** row. The design is graded at at-rest 60 throughout, so this reaches nothing but the two
active sensitivity corners in §4, where it is conservative — a lower EFP would raise those
ratios, not lower them. The corners are left at 45 rather than re-run at 40, so that the
sensitivity table keeps bracketing the GC/SM classes a boring might return instead of GM.

The screening note is a **frozen oracle** and is deliberately not edited. This paragraph is
the correction of record; anyone reading that note's §3 should read this one alongside it.

**The engine now reads 40 (2026-09-21, `engineering/soil.py`).** Its Table 1610.1 carried
the same 45 for GM; the whole table was re-read against the code text and GM active is 40
(at-rest also moved to 100 for SM-SC/SC/ML/ML-CL/CL, and ML to Table 1806.2 class 5 —
neither reaches catlin). No number in this note moves: the court is graded at-rest.
`tests/test_retaining_wall_calc.py` drives the screening's frozen table at its own 45.

---

## 3. The geometry, as it now stands

> **HISTORY (2026-11-22).** The graded numbers are §15's: one body off the resolved solids,
> 17'-0" clear, S 18.0' on axes, W-SG-ARCH 12" x 12" in the footing plane, `#5 @ 10"`, dry FS
> **1.571** (no-stone 1.12). Figures below (19'-0" x 26'-0", 20'-0" S, 12" x 17 1/2", `#5 @ 7"`,
> FS 1.63 / 1.735, no-stone 1.16-1.24) are the record of how the design got here.

| | |
|---|---|
| stem | 12" cast concrete, **9'-1 7/16"** above the footing |
| footing | **7'-0" wide × 1'-0" deep**, **centred on the wall axis** — toe 3'-0", heel 3'-0" |
| `H`, top of soil to footing underside | **10.1198'** |
| retained face | outboard, terrace at 0'-0" — the porch datum, 40" over the -3'-4" yard (the raised garden's apron holds it) |
| resisting face | inboard, court floor at −9'-1 7/16" — **the toe top IS that floor**, so the toe is buried 0" and `toe_embedment_ft` stays the hardcoded 0.0 it always was |
| side wall length | **16'-4"** each (`W-SG-W2`, `W-SG-E2`); `W-SG-S` 20'-0"; total run **52'-8"** |
| cross-member | `W-SG-ARCH`, 12" × 17 1/2", 20'-0" clear, buried |
| stem reinforcement | **`#5 @ 7" o.c.` vertical, retained face**, continuous from the footing on a 90° foot, 3" cover — sized in §6, bar chosen in §6b |
| footing reinforcement | **`#5 @ 12" o.c.` transverse, top AND bottom**, 3" cover — sized in §7; `#4 @ 18"` longitudinal |
| mix | **`EXPOSED_MIX`** — f'c **5,000 psi**, w/cm 0.40, 6% ±1.5 air, ACI class **F3 + C2**, ASTM A767 cl. 1 galvanized bar (galvanized AFTER fabrication; A780 repair at any cut or field bend), macro-synthetic fibre |

### Why the footing went to 8'-0" and why it has come back to 7'-0"

**It went out because of eccentricity, and the row it was rejected on has since crossed
sides.** At `H` = 11.3698' a 7'-0" base put the resultant OUTSIDE the middle third — e 1.30'
against a kern of 1.17' — so the heel lifts and the trapezoidal bearing distribution §4
reports stops describing anything. That was a real limit state and closing the loop does not
answer it: the loop answers sliding, and eccentricity is a moment question about one wall's
own footing.

Widening symmetrically was the obvious move and the one thing that did not fit.
`params/raised_garden.py` measures its apron 3'-0" clear of these walls' outer faces — **the
owner's own figure, from the brief** — which lands the apron legs' inner faces *exactly* on
the 7'-0" footings' outboard edges at x = 4.5 / 31.5. Tangent, no overlap, and asserted. So
the 12" went entirely on the court side, `Footing.offset` holding the outboard edge still.

**Three height cuts later, that row reads the other way.** At `H` = 10.1198' a 7'-0" base
centred on the axis puts the resultant 0.8005' off centre against a kern of 1.1667' — a 31%
margin (§4). The note's own discipline of adding a table row after each height cut was
applied to §6's bar schedule and never here; the width stayed at a number that was sized for
a wall 15" taller. It is a fossil, and §6 has the precedent for reading one: `#6 @ 16"` and
`#5 @ 10"` were both rejected and both later crossed sides.

**The outboard edge does not move, which is the one thing that may not.**

```
   8'-0" offset 6" into the court:  outboard reach = 96/24 − 6/12 = 3.500'
   7'-0" centred on the axis:       outboard reach = 84/24        = 3.500'   IDENTICAL
   outboard edge  =  8.000 − 3.500  =  4.500      UNCHANGED
   inboard edge   =  8.000 + 3.500  = 11.500      was 12.500
```

Verified in the resolved model, before and after: **4.50 / 31.50 to four figures**, with the
south strip's outboard edge following its own wall from −32.83 to −30.83. The whole 12" comes
off the TOE, on the court side, where the garden floor is — so the **planted field grows as
the strip narrows**, 147 sf → 160 sf, at the same time as the court gets shorter.

**And it gives back −1.95 CY across the three runs** (the widening cost +2.10 when those runs
were 4'-0" longer — `52.667 × 1.0 × 1.0 / 27`). Across all five strips, with the shortening
in as well, `COURT_FOOTING_12` falls 23.00 → 19.09 cy.

**The heel — the term that carries the stabilising soil column — is untouched at 3'-0". §7c is where that
matters: the same yard of concrete taken off the heel instead costs four times the system
factor of safety it costs off the toe.

---

## 4. The calculation

> **HISTORY (2026-11-22).** The graded numbers are §15's: one body off the resolved solids,
> 17'-0" clear, S 18.0' on axes, W-SG-ARCH 12" x 12" in the footing plane, `#5 @ 10"`, dry FS
> **1.571** (no-stone 1.12). Figures below (19'-0" x 26'-0", 20'-0" S, 12" x 17 1/2", `#5 @ 7"`,
> FS 1.63 / 1.735, no-stone 1.16-1.24) are the record of how the design got here.

Per lineal foot, moments about the toe, service loads.

```
P   = ½ · EFP · H²                                       lateral thrust, triangular
W   = W_stem + W_footing + W_soil-on-heel                 all dead load
F   = μ · W                                               passive on the toe neglected
M_ot = P · H/3
M_r  = W_ftg·B/2 + W_stem·(toe + t/2) + W_heel·(B − heel/2)
x̄    = (M_r − M_ot)/W ,   e = B/2 − x̄ ,   q = W/B · (1 + 6e/B)

SYSTEM:  demand   = | Σ P(m)·L(m)·n̂(m) |     a 2-D resultant
         capacity = Σ μ(m)·W(m)·L(m)
```

### The terms, at at-rest 60 / 110 pcf — the graded case

> **SUPERSEDED IN PLACE 2026-09-20 by §4c.** This block and the four-corner table below are
> the court WITHOUT the apron's surcharge, kept exactly as worked. §4c adds one term to `P`
> and one to `M_ot` and re-states every row; the resisting side (`W`, `F`, `M_r`, capacity)
> is untouched and is read from here.

```
P        = ½ × 60 × 10.1198²                      = 3,072.3 plf   UNCHANGED
W_stem   = 1.0  ×  9.1198 × 150                   = 1,368.0 plf   UNCHANGED
W_ftg    = 7.0  ×  1.0    × 150                   = 1,050.0 plf   (was 1,200.0)
W_heel   = 3.0  ×  9.1198 × 110                   = 3,009.5 plf   UNCHANGED — heel held
W                                                 = 5,427.5 plf   (was 5,577.5)
F        = 0.35 × 5,427.5                         = 1,899.6 plf   (was 1,952.1)

M_ot     = 3,072.3 × 10.1198/3                    = 10,364   ft-lb/ft   UNCHANGED
M_r      = 1,050×3.5 + 1,368.0×3.5 + 3,009.5×5.5  = 25,015   ft-lb/ft   (was 30,518)
x̄        = (25,015 − 10,364)/5,427.5              = 2.6995 ft
e        = 3.500 − 2.6995                         = 0.8005 ft  (kern B/6 = 1.1667 ft) ✓
q_max    = 5,427.5/7 × (1 + 6×0.8005/7)           = 1,307 psf  (allow 3,000)          ✓
FS_ot    = 25,015 / 10,364                        = 2.41       (need 1.50)            ✓

SYSTEM
  total thrust  = 3,072.3 × (16.333 + 16.333 + 20.0) = 161,808 lb
  resultant     = 3,072.3 × 20.0                     =  61,446 lb   (E-W cancels exactly)
  cancelled                                          = 100,362 lb
  capacity      = 1,899.6 × 52.667                   = 100,047 lb
  FS_sliding    = 100,047 / 61,446                   = 1.63       (need 1.50)         ✓
```

**The first three passes moved every term the same way and for one reason.** `P` goes as
`H²`. `H` fell three times — 11.3698' → 10.6198' when the footings rose 9", → 10.2865' when
the tops came down 4" to the 36" cap, → **10.1198'** when all five court walls came flush
with the porch datum — so the thrust is down 24% from where this note started. The resisting
terms fell too, the stem being 14 3/4" shorter than it was and the soil column on the heel
with it, but they fall LINEARLY, which is why every ratio improved rather than staying put.

**The fourth pass is different in kind, and it is worth saying why.** `H` did not move at
all. Two PLAN dimensions did, and they act on opposite halves of the system row:

* **The court shortened 28'-0" → 26'-0".** `W-SG-W2` and `W-SG-E2` lose 2'-0" each. That is
  4'-0" of base friction gone from the capacity — and **none** of it comes off the demand,
  because the E-W thrusts cancel identically (§1) and the resultant is the south wall's
  alone. The south wall is the court's WIDTH, which did not change. So the demand term
  `3,072.3 × 20.0` is untouched and the capacity falls 7%. **Court length is not the lever
  it looks like**, and this is the arithmetic of why: the capacity reaches the 1.50 line at
  **23'-11" clear** on today's inputs — a DERIVED floor, and one that has already moved once
  (23'-3" at the 8'-0" strip). Re-derive it, never quote it; "hard" overstates a number that
  is a consequence of the footing width and the friction coefficient —
  `run = 61,446 × 1.50 / 1,899.6 = 48.520'`, and `run = 2(L − 9.6667) + 20`.

  ** ⚠ THE FLOOR MOVED WITH THE FOOTING, AND IT MOVED THE WRONG WAY. ** At the 8'-0" strip
  it was 23'-3" (`F` 1,952.1, run 47.215'). Narrowing the strip took 150 plf off `W`, so
  the same 1.50 needs 1'-4" more wall to stand on. **The two cuts are not independent**:
  taking the width first raised the floor under the length, and about 2'-1" of shortening
  is what is left rather than the 2'-8" the width cut alone would have allowed.
* **The footing narrowed 8'-0" → 7'-0", centred.** That takes 150 plf off `W`, another 2.7%
  off `F`, and it is the cheap half: the toe carries only its own concrete, while the heel
  carries the 9'-1 7/16" soil column that is three fifths of `W`. Cut the same yard of
  concrete off the HEEL and the system loses 0.21 of FS instead of 0.05.

The two together take sliding from 1.80 to 1.63 — from 20% over the code minimum to **8.6%**
over it. That is a real reduction in a real margin and it is bought deliberately, for a court
the owner can use and a planted field that grows from 147 sf to 160 sf. **§5 is where this
has to be read**: the no-stone sensitivity goes 1.29 → 1.16, and both figures were already
this design's stated exposure.

### All four corners of (active, at-rest) × (110, 130 pcf)

| case | system FS | FS overturning | e / kern | q_max |
|---|---|---|---|---|
| **at-rest 60, 110 pcf — GRADED** | **1.63** ✓ | **2.41** ✓ | **0.800 / 1.167** ✓ | **1,307** ✓ |
| at-rest 60, 130 pcf | 1.79 ✓ | 2.70 ✓ | 0.544 / 1.167 ✓ | 1,252 ✓ |
| active 45, 110 pcf | 2.17 ✓ | 3.22 ✓ | 0.323 / 1.167 ✓ | 990 ✓ |
| active 45, 130 pcf | 2.39 ✓ | 3.61 ✓ | 0.110 / 1.167 ✓ | 934 ✓ |
| required | 1.50 | 1.50 | within B/6 | ≤ 3,000 |

**All four rows are now on the SAME side of centre, and the warning this paragraph used to
carry is retired.** At 8'-0" the two active rows put the resultant past mid-base toward the
heel, so their `e` figures did not mean what the at-rest rows' did and a reader comparing
straight down the column would have been misled. Narrowing the base moves mid-base 6" toward
the toe and walks every row back to the toe side of it: `x̄` is 2.699' / 2.956' / 3.177' /
3.390' against a mid-base of 3.500'. The column is now directly comparable, and the ordering
is the one intuition expects — heavier soil and a lighter load case both walk the resultant
toward centre.

**The eccentricity row is the one that narrowing spends, and it is the one to watch.** It
went 0.387 → 0.800 against a kern that shrank 1.333 → 1.167: from 29% of the kern to 69% of
it. That is still a 31% margin, and it is the row that would bind first if `H` ever grew
again — which is exactly how the 8'-0" got here in the first place.

**The graded row is the worst of the four.** Both ends of the soil band agree on the verdict,
so the answer does not turn on the one input no code table publishes — which is exactly the
condition under which `retaining_basis` is willing to report a verdict at all.

### Why at-rest, and the deflection that settles it

**You cannot cite a permanent base restraint in the resistance term and simultaneously claim
the walls are free enough to shed to the active wedge in the demand term.** Crediting the
restraint concedes the point. Worked, as a base-restrained top-free cantilever under the
triangular at-rest load:

```
w₀ = 60 × 9.1198 / 12                 = 45.60 lb/in per 12" of wall
E  = 57,000 √3,000                    = 3,122,000 psi
Ig = 12 × 12³/12                      = 1,728 in⁴
δ  = w₀ L⁴ / (30 E I)  ,  L = 109.44"

   uncracked, I = Ig          δ = 0.040"  =  0.00033 H
   cracked,   I ≈ 0.35 Ig     δ = 0.115"  =  0.00095 H
```

Against Clough & Duncan (1991), as **AASHTO LRFD Table C3.11.1-1** and Caltrans *Trenching
and Shoring Manual* Table 4-1 — dense sand **0.001H**, medium dense 0.002H, loose 0.004H.
(Do **not** cite NAVFAC DM 7.02 for these; its figures are 0.0005/0.002, roughly half, and
citing the friendlier source for the number you want is how a screening stops being one.)

The honest reading: **the answer is now clearly on the at-rest side, and it has crossed a
line.** Uncracked the wall does not move enough to mobilise the active state at all;
cracked it reaches 0.00095 H, which is **below** the dense-sand 0.001H figure rather than
at it. It sat at 0.00102 H before these last two inches. The L⁴ term turns each height cut
into a much larger one in δ (0.151" → 0.126" → 0.115" cracked across the three moves), so
active is *harder to argue than it was, three times over* — and the wall no longer reaches
even the friendliest published threshold for mobilising it. At-rest is *defensible*, and it
costs 1.63 instead of 2.17 — margin this design can afford. **Active is the sensitivity,
not the design.**

### 4c. The apron's surcharge (2026-09-20)

> **Superseded in place by §4d (2026-09-21):** the apron is Allan Block AB Classic at 130 pcf
> in place, not a 137.34 pcf solid stand-in, so `q_net` is 80.0 psf, not 109.37. The method
> below is unchanged and §4d re-runs it; every graded number is §4d's.

Worked by hand, before `engineering/tier_surcharge.py` was run against it. The raised-garden
SRW apron (`notes/raised_garden_srw.md`) stands on its levelling pad inside the soil these
walls retain; its §6 finds the court's wedge crossing the pad. IBC 2018 §1610.1: "lateral
pressure from surcharge loads shall be added to the lateral earth pressure". Nothing added it.

**What is where** (resolved model, measured from each court wall's axis, outward):

| | |
|---|---|
| court stem, retained face | 0.500' (12" structure layer centred on the axis) |
| heel end — the **virtual back** | 0.500 + 3.000 = **3.500'** |
| apron structure layer | **3.500' → 4.500'** (`W-RG-WEST` x 3.5..4.5 against `W-SG-W2` at 8.0; `-EAST` and `-BLOCK` mirror it) |
| apron base (its pad) | −4'-0" |
| court retained surface | −9'-1 7/16" + 9.1198' = **0'-0"** |
| depth of the pad below that surface, `d` | **4.000'** |

So the strip starts **a = 0** behind the virtual back and is **b = 1.000'** wide. It loads
the virtual back over `h = H − d = 10.1198 − 4.000 = 6.1198'` (to the footing underside) and
the stem face over `h_s = 9.1198 − 4.000 = 5.1198'` (to the footing top), where it starts
`a_s = 3.500 − 0.500 = 3.000'` back.

**The load.** The apron's weight on its pad, from `raised_garden_srw.md` §1/§3:
`W = 137.34 × 1.0 × 4.0 = 549.37 plf` on a 1.0' footprint, **549.37 psf gross**.

**q is taken NET of the soil the block displaces, and this is the one choice that moves the
verdict, so it is argued in full.** §4's Rankine free body assumes level backfill to the
retained surface everywhere behind the wall — including the 4.0' column the block now
occupies. The vertical stress that free body already carries at pad level, in the block's
footprint, is `γ × 4.0`. What the block adds is the difference:

```
q_net = 549.37 − 110 × 4.0 = 109.37 psf     (110 pcf — the graded end)
q_net = 549.37 − 130 × 4.0 =  29.37 psf     (130 pcf)
```

Adding the gross 549 psf would count that 4'-0" of ground twice. What is NOT credited, and
is the larger effect: beyond the apron the yard is at −3'-4", so the level-backfill model
carries ~3.33' × γ ≈ 370 psf of ground that is not there across most of the wedge. Netting
the block is consistent; crediting the missing yard would be the unconservative half, and it
is left alone. The strip's own vertical stress landing on the heel (which would help) is
also not credited.

**The method: a strip load, Boussinesq, rigid-wall form.** Terzaghi (1954), from Spangler's
tests: on an unyielding wall the horizontal stress from a strip load `q` is **twice** the
elastic half-space value,

```
σ_h(z) = (2q/π) (β − sin β cos 2α)
```

`β` the angle the strip subtends at depth `z`, `α` the angle to its bisector (NAVFAC DM 7.02
Fig. 7-11; AASHTO LRFD Eq. 3.11.6.2-5). The doubled form is chosen because it is the one that
agrees with the rest of this note: §4 grades the court at-rest *because* it does not yield,
and the image method's doubling is exactly the unyielding-wall correction. An "equivalent
uniform surcharge height" `h_eq = q/γ` with `K q` over the full height is the other method
IBC 1610.1 admits; it models an INFINITE surcharge, and on a 1'-0" strip it overstates the
thrust roughly five-fold (`K₀ q h = 0.545 × 109.4 × 6.12 = 365 plf` against 69 below), so it
is rejected as the wrong model rather than a conservative one.

**The resultant, integrated by hand.** Writing `β − sin β cos 2α = (α₂ − ½ sin 2α₂) −
(α₁ − ½ sin 2α₁)` with `αᵢ = atan(cᵢ/z)`, and `d/dz[z atan(c/z)] = atan(c/z) − cz/(z²+c²)`,
the integral over `0..h` is `h atan(c/h)` for each edge, so

```
P = (2q/π) h [θ₂ − θ₁]             θ₁ = atan(a/h), θ₂ = atan((a+b)/h)   (radians)
  = q h (θ₂° − θ₁°) / 90            — Jarquio (1981), as quoted in Das
z̄ above the base = [h²(θ₂−θ₁) − ((a+b)²(90−θ₂) − a²(90−θ₁)) + 57.296 b h] / [2h(θ₂−θ₁)]   (degrees)
```

(The moment form was integrated the same way, `∫z f dz = (z²/2)atan(c/z) − (c/2)(z − c atan(z/c))`,
and reduces to Jarquio's printed line. His `z̄` is from the BOTTOM of the plane.)

Virtual back, `a = 0, b = 1.0, h = 6.1198`:

```
θ₁ = 0                θ₂ = atan(1/6.1198) = 9.2804°
P  = q × 6.1198 × 9.2804/90                               = 0.63105 q
z̄  = [6.1198² × 9.2804 − (1² × 80.7196 − 0) + 57.296 × 6.1198] / [2 × 6.1198 × 9.2804]
   = [347.566 − 80.720 + 350.638] / 113.587               = 5.4362 ft above the footing underside
      110 pcf:  P = 0.63105 × 109.37 = 69.02 plf     M = 69.02 × 5.4362 = 375.2 ft-lb/ft
      130 pcf:  P = 0.63105 ×  29.37 = 18.53 plf     M = 18.53 × 5.4362 = 100.7 ft-lb/ft
      gross  :  P = 0.63105 × 549.37 = 346.7 plf     (the sensitivity below)
```

Stem face, `a = 3.0, b = 1.0, h = 5.1198`:

```
θ₁ = atan(3/5.1198) = 30.3687°     θ₂ = atan(4/5.1198) = 37.9999°
P  = q × 5.1198 × 7.6312/90                               = 0.43411 q
z̄  = [5.1198² × 7.6312 − (16 × 52.0001 − 9 × 59.6313) + 57.296 × 5.1198] / [2 × 5.1198 × 7.6312]
   = [200.03 − 295.32 + 293.35] / 78.140                  = 2.5346 ft above the footing top
      110 pcf:  P = 47.48 plf   M_stem = 47.48 × 2.5346 = 120.3 ft-lb/ft
      130 pcf:  P = 12.75 plf   M_stem = 32.3 ft-lb/ft
```

(Both were also checked by a 20,000-strip midpoint sum of `σ_h(z)`: 69.015 plf at 5.4362',
47.477 plf at 2.5346'.)

**The court, restated — at-rest 60 / 110 pcf, the graded case.** Resisting terms from §4,
unchanged:

```
P        = 3,072.3 + 69.0                        = 3,141.3 plf
M_ot     = 10,363.7 + 375.2                      = 10,738.9 ft-lb/ft
M_r      = 25,015.3                              (unchanged)     W = 5,427.5 plf (unchanged)
x̄        = (25,015.3 − 10,738.9)/5,427.5         = 2.6304 ft
e        = 3.500 − 2.6304                        = 0.8696 ft  (kern 1.1667) ✓   was 0.8005
q_max    = 775.36 × (1 + 6 × 0.8696/7)           = 1,353 psf  (allow 3,000) ✓   was 1,307
FS_ot    = 25,015.3 / 10,738.9                   = 2.33       (need 1.50)  ✓   was 2.41

SYSTEM
  every member carries its own apron: W2 ← W-RG-WEST, E2 ← W-RG-EAST, S ← W-RG-BLOCK
  side walls   3,141.3 × 16.333 each — equal and opposite, cancel exactly as before
  resultant    = 3,141.3 × 20.0                  = 62,826 lb      was 61,446
  cancelled    = 3,141.3 × 32.667                = 102,617 lb     was 100,362
  capacity     = 1,899.6 × 52.667                = 100,047 lb     unchanged
  FS_sliding   = 100,047 / 62,826                = 1.59  (d/c 0.942)  ✓   was 1.63 (0.921)
```

At 130 pcf: `P` 3,090.8, `M_ot` 10,464.4, FS_ot 2.68 (was 2.70), `e` 0.561 (was 0.544),
`q` 1,264 psf (was 1,252), system 110,133 / 61,817 = **1.78** (was 1.79).

| case | system FS | FS overturning | e / kern | q_max |
|---|---|---|---|---|
| **at-rest 60, 110 pcf — GRADED** | **1.59** ✓ | **2.33** ✓ | **0.870 / 1.167** ✓ | **1,353** ✓ |
| at-rest 60, 130 pcf | 1.78 ✓ | 2.68 ✓ | 0.561 / 1.167 ✓ | 1,264 ✓ |
| active 45, 110 pcf | 2.11 ✓ | 3.07 ✓ | 0.392 / 1.167 ✓ | 1,036 ✓ |
| active 45, 130 pcf | 2.37 ✓ | 3.56 ✓ | 0.127 / 1.167 ✓ | 947 ✓ |

(The surcharge rides unchanged into the active rows: it is an elastic term, not an EFP one.)

**⚠ The gross sensitivity does NOT clear, and it is printed on every record.** At the gross
549 psf the strip is 346.7 plf; the resultant is `(3,072.3 + 346.7) × 20 = 68,380 lb` and the
system reads **100,047 / 68,380 = 1.46 < 1.50**. The graded answer rests on netting out the
block's 4'-0" of displaced ground, which is argued above and is — this note maintains — the
right free body; but it is the second thing, after the stone bed (§5), that the 1.50 line
depends on. A reviewer who takes the surcharge gross takes the court under the line.

**What it does not settle.** The two balcony returns (`W-RG-*-BALCONY`) run east-west at
y −11..−10, north of `W-SG-W2`/`-E2`'s ends, and butt `W-SG-W1`/`-E1` end-on; they load no
length of any wall graded here. Their bearing lands behind `W-SG-W1`/`E1`, which are braced
top and bottom and graded prescriptively on Table R404.1.2(8) — a table with no surcharge
column — so that load is **not graded anywhere**, and it is small (a 1'-0" strip against a
braced wall). Deep-seated slip under the court and the apron together stays open (§9).

### 4d. The apron on the real unit (2026-09-21) — the graded case now

Worked by hand, same method and geometry as §4c; only the load moved. The apron is **Allan
Block AB Classic** (`notes/raised_garden_srw.md` §1): `γ_w = 130 pcf` in place, cores filled.
Its bearing on the pad is `γ_w × H = 130 × 4.0 = 520.0 psf` gross — independent of the unit
depth, because the weight and the footprint both scale with it. The strip is still the
resolved 1'-0" structure layer, `a = 0`, `b = 1.0`.

> **Later the same day the unit became AB Stones (12° setback; `raised_garden_srw.md` §1).**
> Same 130 pcf, same 4.0' height, same pad under the base course: nothing below moves.

```
q_net = 520.0 − 110 × 4.0 = 80.0 psf       (110 pcf — the graded end)
q_net = 520.0 − 130 × 4.0 =  0.0 psf       (130 pcf — no surcharge; nothing is credited)

virtual back   P = 0.63105 × 80.0 = 50.48 plf   at 5.4362'   M = 274.4 ft-lb/ft
stem face      P = 0.43411 × 80.0 = 34.73 plf   at 2.5346'   M_stem = 88.0 ft-lb/ft
gross 520 psf  P = 0.63105 × 520  = 328.1 plf   (the sensitivity)
```

The court, at-rest 60 / 110 pcf:

```
P        = 3,072.31 + 50.48                     = 3,122.8 plf       (§4c 3,141.3)
M_ot     = 10,363.7 + 274.4                     = 10,638.1 ft-lb/ft
x̄        = (25,015.3 − 10,638.1)/5,427.5        = 2.6489 ft
e        = 3.500 − 2.6489                       = 0.8511 ft  (kern 1.1667) ✓
q_max    = 775.36 × (1 + 6 × 0.8511/7)          = 1,341 psf  (allow 3,000) ✓
FS_ot    = 25,015.3 / 10,638.1                  = 2.35             (§4c 2.33)

SYSTEM
  resultant    = 3,122.8 × 20.0                 = 62,456 lb        (§4c 62,826)
  cancelled    = 3,122.8 × 32.667               = 102,011 lb
  capacity     = 1,899.6 × 52.667               = 100,047 lb       unchanged
  FS_sliding   = 100,047 / 62,456               = 1.60  (d/c 0.936) ✓  (§4c 1.59)
  no stone     = 71,462 / 62,456                = 1.14             unchanged at 2 dp
  gross 520    = 100,047 / ((3,072.3 + 328.1) × 20 = 68,009) = 1.47 ✗  (§4c 1.46)
```

At 130 pcf the apron adds nothing and the §4 values stand: FS_ot 2.70, `e` 0.544, `q` 1,252,
system 1.79.

What it moves elsewhere (each worked at `w = 3,122.8 plf`):

```
§5a  W2/E2 own thrust 3,122.8 × 16.333 = 51,006 lb, short 51,006 − 31,027 = 19,979 lb
     S own thrust 62,456, short 62,456 − 37,992 = 24,464 lb  (governs)
     Vu = 1.6 × 24,464 = 39,142 lb  vs 86,322    d/c 0.45
§6   M = 7,585.0 + 88.0 = 7,673.0;  Mu = 1.6 × 7,673.0 = 12,277 ft-lb/ft
     #5 @ 7" (20,028): d/c 0.613;  #6 @ 16" (12,520): 0.98
§7a  6e/B = 0.72947  q_toe 1,341.0  q_heel 209.8  slope 161.60 psf/ft  q at face 856.2
     toe M = 856.2 × 9/2 + ½ (1,341.0 − 856.2) × 3 × 2 = 3,852.7 + 1,454.4 = 5,307.1
     Mu = 1.6 × 5,307.1 = 8,491 ft-lb/ft  vs 11,865   d/c 0.72
     shear at d (cut 2.276'): q 973.2, Vu = 1.6 × ½(1,341.0 + 973.2) × 2.276 = 4,213
§8   wL = 3,122.8 × 16.333 = 51,006 lb; pinned P 25,503, Pu = 40,804 lb (d/c 0.39);
     fixed P 19,127
§10  length floor: run = 62,456 × 1.50 / 1,899.6 = 49.32', L = 29.32/2 + 9.667 = 24.33'
     — 24'-4", about 1'-8" of length left
§11d Vu 39,142 lb: footing row 39,142 × 10/24 = 16,309 lb, stem row 3,262 lb
     (1,630.9 lb per bar)
```

The apron's own thrust also presses its pad down (`P_v`, 54–65 plf); that is not carried onto
the court and is named as an ungraded remainder in `raised_garden_srw.md` §6.

---

### 4e. The capped apron (2026-11-22, lane L6)

The four SRW legs came down 4" and took AB capstones. On W-SG-S and W-SG-W2 the apron's net
bearing is now 86.67 psf at 110 pcf: 54.63 plf at 5.108' above the footing underside (worked
on `notes/raised_garden_srw.md`). W-RG-EAST keeps its old section, 50.48 plf on W-SG-E2, until
the owner's G9 decision. §15 carries both.

## 5. ⚠ The corner that does not clear, and what the design therefore depends on

> **Superseded in place by §4c (2026-09-20):** with the apron's surcharge the no-stone case
> is `71,462 / 62,826 = 1.14` (was 1.16). The argument below is unchanged.

**Without the washed-stone bed, at μ = 0.25 throughout, the system reaches FS 1.16 against
the 1.50 required.**

```
capacity = 0.25 × 5,427.5 × 52.667  =  71,462 lb
FS       = 71,462 / 61,446          =  1.16     ✗
```

That is not a rounding. **0.35 versus 0.25 is the whole margin**, and it rides entirely on
`FootingBedding.non_frost_susceptible=True` — an authored claim that the 42" section under
these three footings is clean, open-graded, **washed** ASTM C33 #57 crushed stone, placed and
compacted, draining through the open-graded stone into the soakaway course below it (a 12"
flood course under W2/E2/S/ARCH since 2026-09-22, never counted as frost or bearing section;
no pipe in the beds since 2026-09-23).

The claim is legitimate: eleven footings in this structure already stake their **frost**
design on the same sentence, and it was reasoned about there. But it must be said out loud
rather than absorbed:

> **This design depends on the stone bed being built as specified.** Unwashed stone, a fines-
> contaminated section, a bed placed without compaction, or a section that does not drain, and
> the court is at 1.29 and does not meet IRC R404.4. Inspect and document the bed at
> placement. It is not an incidental levelling course; it is the reason the walls stand.
>
> Four passes have moved this row — 1.13 → 1.22 when the footings rose, → 1.26 at the 36"
> cap, → 1.29 with the flush tops, → **1.16** when the court shortened and the strip
> narrowed — and none changed anything about the argument. It is still short of 1.50, the
> whole margin still rides on μ, and 0.35 versus 0.25 is still the difference between a court
> that stands and one that does not. Note what the four moves did *not* do: they cannot close
> this gap, because μ multiplies the same `W` on both sides of the comparison, so the ratio
> moves only through the geometry and never through the friction. Only the bed can close it.
>
> **The fourth pass moved it the wrong way, and that is accepted rather than discovered.**
> 1.29 → 1.16 is the price of the 2'-0" and the 12", stated at the top of §4 and carried
> here. It changes nothing structural about this paragraph — the design already did not clear
> without the bed — but it does mean less of a cushion if the bed is built short of the
> specification and only partly so.

The single highest-value thing anyone can buy before pouring remains a **geotechnical
boring**: μ = 0.25 is the presumptive floor for a broad class, and a real test on a genuine
silty gravel could plausibly support 0.35–0.45 on the native soil itself, which would make
the whole question moot — and would change the answer more than any amount of concrete. That
is true twice over now. The 2026-09-10 pass spent **0.17** of system FS on plan. A boring
that supported μ = 0.40 on the native soil would take the case above from 1.16 to
`0.40/0.25 × 1.163 = 1.86` — a gain of **0.70**, four times what the shortening cost — and
it would do something no amount of concrete can: remove the design's dependence on how the
stone bed gets built.

### 5a. What the cancellation is bought with — per footing, and the corner shear it costs

Added 2026-09-14, answering the outside review's R2: *"no footing is checked against its own
resultant"*. Half of that complaint is a misreading and half is a real gap, and separating
them is what the fix follows from.

**The group sum is right.** §4 sums isotropic friction against one 2-D resultant. For a loop
whose closure has been established — and `_verify` establishes it, or the record is
INCOMPLETE — that is the correct rigid-body statement: one body, one capacity disc, and the
cancelled component is carried by concrete precisely so that none of the disc is spent on it.
Apportioning the resultant back to the footings by their own capacity and re-checking each is
the same inequality rearranged; it would add a row and no information.

**What was genuinely unchecked is the delivery.** Cancellation is not free. Look at each
footing against its own wall, which nothing did until now:

```
                own thrust      own friction      short by
  W-SG-W2       50,181 lb        31,027 lb        19,154 lb
  W-SG-E2       50,181 lb        31,027 lb        19,154 lb
  W-SG-S        61,446 lb        37,992 lb        23,454 lb   <- governs
```

*No footing in this court holds its own wall.* Every one of them is short, and the shortfall
is not a failure — it is the force that has to reach the loop, through the corners, as
in-plane shear in the wall's own vertical section. §4's resultant is smaller than the sum of
the thrusts exactly because that transfer happens; the transfer had never been named.

The south wall governs. Grading its shortfall as one-way shear on its own section, concrete
alone, no horizontal steel credited — because corner reinforcement is precisely what the
model does not carry:

```
V     = 61,446 − 37,992                                  = 23,454 lb  (service)
Vu    = 1.6 × 23,454                                     = 37,526 lb
b     = 12 in                                   (stem thickness)
d     = 0.8 × 109.44                            = 87.55 in   (ACI 318-19 §11.5.4.3, 0.8 lw)
φVn   = 0.75 × 2 × √3,000 × 12 × 87.55                   = 86,322 lb   d/c 0.43  ✓
```

> **Superseded in place by §4c (2026-09-20).** Each thrust carries its apron (3,141.3 plf):
> W2/E2 own thrust 51,308 lb against 31,027 lb, **short 20,281**; S 62,826 against 37,992,
> **short 24,834** (governs); `Vu = 1.6 × 24,834 = 39,734 lb` against the same 86,322,
> **d/c 0.46**. Still no footing holds its own wall; still better than two to one.

ACI 318-19 §22.5.5.1 for `Vc = 2 λ √f'c b d`, Table 21.2.1 for φ = 0.75, §11.5.4.3 for the
0.8 `lw` effective depth. λ = 1.0, normalweight.

**It clears by better than two to one, and that is the useful result.** The cancellation the
whole court depends on is bought with a force the plain section can pass without any help
from the corner bars — so the corner reinforcement is a detailing and development question,
not a capacity one. That is a materially weaker statement than "the corners are fine", and it
is the strongest one this model supports: §5's warning about the stone bed is untouched, and
so is the module's standing note that corner bar development is not something this engine has
looked at. What has changed is that there is now a number to develop *for*.

---

## 6. The stem — the limit state nothing had computed, and the steel it wants

`SUNKEN_GARDEN_WALL` is one 12" concrete STRUCTURE layer with **no `vertical_reinforcement`
authored**, while the braced sibling `W-SG-E1` carries `#6 @ 38" o.c.` — so the model was
explicit that these three had none. **A base restraint acts inches from the stem's base and
relieves none of this.** Fixing sliding alone would have turned the report green over a
louder, uncomputed failure.

Cantilever from the top of the footing, at-rest, stem 9.1198':

```
M   = ½ × 60 × 9.1198² × 9.1198/3         =  7,585 ft-lb/ft   (service)
Mu  = 1.6 × 7,585                         = 12,136 ft-lb/ft   (IBC §1605.2 on H)
S   = 12 × 12²/6                          = 288 in³/ft
f   = 7,585 × 12 / 288                    = 316 psi           (service flexural tension)
```

> **Superseded in place by §4c (2026-09-20):** the apron's strip adds 120.3 ft-lb/ft at the
> stem base (read on the stem face, 3.0' from the strip), so `M = 7,705.7` and
> `Mu = 1.6 × 7,705.7 = 12,329 ft-lb/ft`; against the selected `#5 @ 7"`'s 20,028, **d/c
> 0.616** (was 0.606). The schedule below was sized at the old moment and every row it
> accepts still clears except `#6 @ 16"`, which was already at 0.97 and now reads 0.98 (12,329 / 12,520).

**Plain**, ACI 318 §14.5.2, φ = 0.60 (Table 21.2.1):

```
φMn = 0.60 × 5√5,000 × 288 / 12           = 5,091 ft-lb/ft    d/c = 2.38   ✗
```

**And "2.4 times over" understates it.** ACI 318 R22.6.3 says the plain-concrete wall provisions
apply *"only for walls laterally supported in such a manner as to prohibit relative lateral
displacement at top and bottom"*, and that the Code *"does not cover walls without horizontal
support … Such laterally unsupported walls are to be designed as reinforced concrete
members."* A retaining wall is unsupported at the top by definition — the same condition that
trips R404.4. **An unreinforced stem here is not a section that fails a check; it is a section
outside the Code.**

**Reinforced**, ACI 318 §22.3, φ = 0.90. Steel on the **retained** face — that is where the
cantilever puts the tension, and putting it on the wrong face is the classic way a correctly
sized wall falls over. Cover **3"**, which is not the Code minimum and is the point: ACI
Table 20.5.1.3.1 asks 1 1/2" of a #5 (2" of a #6) on a formed face exposed to weather, and
`structural.concrete_cover_meets_minimum` grades against that. The extra is bought for
class **C2** — see §6a.

| schedule | Aₛ in²/ft | d in | a in | φMn ft-lb/ft | d/c | |
|---|---|---|---|---|---|---|
| `#6 @ 16"` | 0.330 | 8.625 | 0.388 | 12,520 | 0.97 | ✓ sufficient, not selected |
| `#5 @ 10"` | 0.372 | 8.688 | 0.438 | 14,177 | 0.86 | ✓ sufficient, not selected |
| `#6 @ 12"` | 0.440 | 8.625 | 0.518 | 16,565 | 0.73 | ✓ sufficient, not selected |
| `#6 @ 10"` | 0.528 | 8.625 | 0.621 | 19,755 | 0.61 | ✓ selected until 2026-09-17 — its hook does not fit (§6b) |
| **`#5 @ 7"`** | **0.531** | **8.688** | **0.625** | **20,028** | **0.61** | **✓ selected** |
| `#6 @ 8"` | 0.660 | 8.625 | 0.776 | 24,463 | 0.50 | ✓ more than needed |

**`#5 @ 7" o.c.` replaced `#6 @ 10"` on 2026-09-17 as the same steel in a bar whose hook fits
the footing — §6b.** Everything below about the *amount* of steel was argued for `#6 @ 10"`
and carries over unchanged, because 0.531 in²/ft is 0.528. **`#6 @ 10"` stopped being the
arithmetic minimum on 2026-09-05.**
**The table has gained a row under it at each height cut since, and the flush tops gained
the last one**: `#6 @ 12"` crossed first, then `#5 @ 10"`, and `#6 @ 16"` — the coarsest
spacing listed, which failed outright at 1.02 two revisions ago — now clears at 0.97. Every
schedule in this table works. The selection is deliberately **not** dropped, for two reasons
written down here so the question does not have to be re-opened each time the top of the
wall moves:

1. **One bar, one spacing, on one pour.** §7 sizes the footing mat at `#6 @ 10"` and the
   footing's own demand did not fall as far (toe d/c 0.56). Two spacings on the same pour is
   two bundles, two bender setups and two things for an inspector to miscount, and the saving
   is a few hundred dollars of bar.
2. **The margin is not spare.** §5 is unchanged in kind: the entire sliding case rides on
   μ = 0.35, which rides on a stone bed being built as specified, and at μ = 0.25 the court
   is at 1.29. A wall whose stability depends on a construction claim is the wrong place to
   spend flexural margin.

**`#6 @ 16"` clearing is the row to be careful with.** It is the one schedule here whose
passing would actually save something — a third of the bar, at the coarsest spacing a crew
would place — and it clears at 0.97. That is a 3% margin on a wall whose load case
(at-rest rather than active) is itself a judgement worth about 25%, and **the 3% is the whole
of the rejection now.** The second half of it used to be reason 1 above: §7 sized the footing
mat at `#6 @ 10"`, so `#6 @ 16"` on the stem was two spacings on one pour. That half
dissolved on 2026-09-10 when the mat came down to `#5 @ 12"` — the pour already carries two
bar sizes, and a stem at `#6 @ 16"` would cost no new one. **The row stays rejected on the
margin alone**, which is what it actually rested on and is sufficient by itself.

`#5 @ 10"` sat at exactly 1.00 for two revisions and was listed then only to be rejected; it
clears now, which is worth noticing precisely because nothing about the bar changed — the
wall got shorter three times underneath it.

### 6a. What the third inch costs, and why it is spent anyway

Cover comes straight off `d`, so this is not a free durability upgrade — it is a purchase,
and the price is legible. For `#5 @ 7"` the Code's 1 1/2" gives `d` 10.188" and 3" gives 8.688":
φMn 23,615 → 20,028 ft-lb/ft, **d/c 0.51 → 0.61**, a 15% write-down on the same steel.
(For the `#6 @ 10"` this was worked at, 2" → 3" was `d` 9.625" → 8.625", φMn 22,131 →
19,755, d/c 0.55 → 0.61, 11%.)

It is spent because cover is the only term in the chloride problem that buys **distance**.
Every other lever this wall pulls buys *time* against a front that is still advancing —
w/cm 0.40 slows diffusion, the 25% Class F fly ash refines the pore structure, the ASTM A767
galvanizing raises the chloride threshold the bar can tolerate. Cover is what sets how far
the front has to travel before any of that matters, and it is the one term that cannot be
added later. These six walls are class **C2**, and the reason stated here until 2026-09-10
was **wrong in its facts and right in its conclusion**. It said they "take deicing salt off
the drive above". The drive is north of the garage, on the far side of the house, about 96
feet away; nothing washes off it to here.

The real argument is the one that made the class necessary in the first place: salt reaches
this court on boots, a shovel and the dog, from the north walk and the entry tiers, and
once here it **cannot leave**. There is no grade to daylight. The bearing stone's only
gravity outlet is the soakaway course **directly under these reinforced footings' own beds**
(since 2026-09-22; it was a separate well, `DRW-SG-MAIN`), so every chloride that arrives
pools in the stone beneath and against these faces and cycles through them with each thaw.
That makes the F3/C2 argument stronger than it was with the well. A drive sheds its salt to
a ditch. A sunken court concentrates it. **Keep the class; the correction is to the
sentence.**

⚠ **Read "the only outlet" narrowly, and do not carry it further than this paragraph.** It
is a statement about where the water against these FACES goes, and it is still true. It is
not a statement about the court's network: `FD-SG-OVERFLOW` has always named `SM-B-RADON`,
and FB-SG-ARCH's soakaway course has an authored overflow to it (the well's, 2026-09-14,
until the well was retired on 2026-09-22) and the sump has a gravity tie back (owner
decision 6). Those are relief paths above the stone, engaging at -10'-7 7/16"
and above; nothing drains the bearing bed itself anywhere but here. A 2026-09-14 outside
review read the sentence as a claim about the network and proposed retiring the F3/C2 class
on the strength of it — **the class stays**, and the reason is the sentence's own: chloride
in the stone against these faces, not the absence of a network.

The wall still passes at 0.61, and the structure's governing limit state is unchanged: base
restraint at FS 1.63, d/c 0.92 (§4). Nothing about this trade moves the number that governs.

It is authored on the **schedule** (`_RET_STEM_STEEL.cover`) and not on the mix, and that
distinction is load-bearing. `EXPOSED_MIX` pours the footings under these walls too,
where 3" is the Code figure and free; on the stem it costs 15%. One mix, two faces, two
covers — which is exactly why `resolve/concrete.cover_for` reads the element's schedule
before its mix.

**This table has been re-worked four times now, and the selection survived every one.**
Twice on 2026-09-03 — at 5,000 psi instead of 3,000, then at 3" cover instead of 2" — and
once at each of the two height cuts since. The two pull opposite
ways — the mix added 2-3% of capacity, the cover took 11% back — and `#6 @ 10"` is the answer
to all three versions of the question. What did change is its standing: it used to be the
comfortable choice above a working `#6 @ 12"`, and it is now the only schedule below `#6 @ 8"`
that carries the moment.

The mix half of that, for the record. The table was originally worked at
IRC Table R402.2's presumptive 3,000 psi, because until `ConcreteSpec` existed there was
nowhere for a pour to state a mix and the engine hardcoded that value for every concrete
calc it ran. `SUNKEN_GARDEN_WALL` now states the 5,000 psi F3+C2 mix it is actually poured
from, `stem_flexure` reads it, and every capacity above rose 2-3%. **The choice is unchanged
and so is the reason for it** — the margin at `#6 @ 12"` went 2% to 4%, which was not a
margin then. It is 27% now, and what carries the selection is reason 1 in §6 rather than the
arithmetic.

Checked alongside:

* **tension-controlled**, so φ = 0.90 is the right factor. `β1` is **0.80** at 5,000 psi,
  not 0.85 — ACI 318-19 Table 22.2.2.4.3 steps it down 0.05 per 1,000 psi above 4,000, and
  taking 0.85 here is the standard slip. At `#5 @ 7"`: `c = a/β1 = 0.625/0.80 = 0.782"`,
  `εt = 0.003 (8.688 − 0.782)/0.782 = 0.0303`, far past 0.005. (`#6 @ 10"`: c 0.777", 0.0303.)
* **minimum reinforcement**, ACI 318-19 §11.6.1: ρl ≥ 0.0012 for #5 and smaller → 0.173
  in²/ft (0.0015 → 0.216 for the `#6` it replaced). A fraction of the GROSS section, so it
  does not move with cover. **Maximum spacing**, §11.7.2.1: the lesser of 3h = 36" and 18";
  7" clears it.
  §11.6.2 raises it to 0.0025 → 0.360 in²/ft where `Vu > 0.5 φVc`, and this wall is under
  that line with room: `V = ½ × 60 × 9.1198² = 2,495 lb/ft`, `Vu = 1.6 × 2,495 = 3,992 lb/ft`
  against `0.5 φVc = 0.5 × 0.75 × 2√5,000 × 12 × 8.688 = 5,529 lb/ft`, a 28% margin
  (5,489 at the `#6`'s 8.625").
  (An earlier revision printed `1.6 × 3,226` here and called the margin 6%. The 3,226 was
  `½ × 60 × 10.37²` — the stem height from *before* the footings rose — left behind when the
  rest of the section was re-worked. It never changed a verdict, and it is the exact kind of
  survival this note's term-by-term discipline exists to catch.) **0.531 clears both figures
  either way**, so the selection has never depended on which side of §11.6.2 the wall falls.
* **one-way shear** at the base: `φVc = 0.75 × 2√5,000 × 12 × 8.688 = 11,057 lb/ft` against
  `Vu = 3,992 lb/ft`, d/c 0.36 ✓. (Superseded by §7g, with the §11.6.2 comparison above.)

**Authoring reinforcement makes the SECTION work. It does not make the DETAILING anything
this engine has looked at** — the corner cold joints, the splice at the top of the pour.
Those are the engineer's, and §9 says so. Development of the vertical into the footing is
worked by hand in §6b because it chose the bar.

### 6b. Addendum 2026-09-17 — `#6 @ 10"` → `#5 @ 7"`, because the hook has to fit

The stem vertical no longer laps a dowel at the base: it runs continuous from the footing,
its 90° foot resting on the bottom mat (`hooks=("start",)` on `_RET_STEM_STEEL`), so there is
no splice where the moment is greatest. The tension bar must then develop as a standard
hook inside the 12" footing, and the depth available below the stem–footing joint is:

```
embedment = 12 - 3 cover - 0.625 #5 bottom-x - 0.5 #4 bottom-y   = 7.875 in
```

ACI 318-19 §25.4.3.1(a), `ℓdh = fy ψe ψr ψo ψc / (55 λ √f'c) × db^1.5`, with ψe 1.0 (A767
galvanized, not epoxy), ψr 1.0 (spacing ≥ 6db), ψo 1.0 (hook terminating inside the footing
with cover), λ 1.0, and ψc = f'c/15,000 + 0.6 = 0.933 at 5,000 psi:

```
coefficient = 60,000 x 0.933 / (55 x 70.71)                   = 14.40
#6  ℓdh = 14.40 x 0.75^1.5  = 14.40 x 0.6495                  =  9.35 in   > 7.875  ✗
#5  ℓdh = 14.40 x 0.625^1.5 = 14.40 x 0.4941                  =  7.11 in   < 7.875  ✓
floor, §25.4.3.1(b)(c): max(8db, 6") = 6.0 in                              governs neither
```

A `#6` hook does not fit a 12" footing on this mat and a `#5` does, with 0.77" over. The
spacing is chosen to keep the steel: `0.31 × 12/7 = 0.531 in²/ft` against `#6 @ 10"`'s
0.528, so the §6 argument about *how much* steel stands untouched and the section reads
φMn 20,028 at d/c 0.61. The price is bar count — 12/7 per foot against 12/10 — and one bar
size fewer on the pour: the stem and the §7e mat both take `#5` now.

### 6c. Addendum 2026-11-02 — the owner selects `#5 @ 10"`

§6's table row, now selected. The owner takes the margin §6 kept: reason 1 dissolved with the
mat (§7e is `#5 @ 9"`/`12"`), and reason 2's stone-bed dependence (§5) is a sliding question,
which this section does not touch. Re-worked term by term on §4d's graded moment (AB Classic
apron, 88 ft-lb/ft at the stem base; §4c's 120.3 is superseded):

```
Mu  = 1.6 × (7,585 + 88)                                  = 12,277 ft-lb/ft
As  = 0.31 × 12/10                                        = 0.372 in²/ft
a   = 0.372 × 60,000 / (0.85 × 5,000 × 12)                = 0.438 in
φMn = 0.9 × 0.372 × 60,000 × (8.688 − 0.219) / 12         = 14,177 ft-lb/ft
d/c = 12,277 / 14,177                                     = 0.866  ✓
c   = 0.438 / 0.80 = 0.547;  εt = 0.003 × (8.688 − 0.547)/0.547 = 0.045 > 0.005, φ 0.90 ✓
```

* **§11.6.1 minimum**: 0.372 ≥ 0.173 in²/ft ✓. **§11.6.2**: with §4d's 50 plf strip,
  `Vu = 1.6 × (2,495 + 50) = 4,072 lb/ft` < `0.5 φVc = 5,529` ✓; 0.372 also clears the
  0.360 that would apply above that line, so the verdict still does not depend on it.
* **§11.7.2.1 spacing**: 10" ≤ min(3h, 18") ✓. **One-way shear**: 4,072 / 11,057, d/c 0.37 ✓
  (superseded by §7g: 4,080 / 6,759, 0.60).
* **§6b hook**: ℓdh 7.11" < 7.875" ✓, unchanged — ψr 1.0 needs spacing ≥ 6db = 3.75", and 10"
  is wider. The bar, not the spacing, set the hook.
* **What governs moves.** Stem flexure 0.866 now edges the base restraint's 0.865 (§12a) on
  `retaining_wall/W-SG-W2`/`-E2`/`-S`. Both are under 1.0; §6a's "nothing moves the number
  that governs" no longer holds, by 0.001.
* **Steel**: W-SG-S 32 → 23 verticals (244.51 lb, `rebar_layout_basis.md` addendum), W2/E2
  29 → 21 each; −265.9 lb of HDG #5, $346–572 at `[reinforcement]`.

Two-way plate action (W2, S and E2 as one U with W1's braced top) was screened at 0.50–0.51×
the cantilever moment and would allow `#5 @ 18"`. **Not adopted**: no engine calc grades a
two-way wall, it needs a PE, and the corner horizontals go borderline (0.148 vs 0.15 in²/ft)
on a rotating footing. Recorded in `plans/TODO.md`.

---

## 7. The footing — the OTHER limit state nothing had computed

§6 found that the stem was a cantilever nobody had sized. **The footing is the same
omission, one member down, and it is worse.** §4 computes the bearing pressure under the
strip and then stops: that is a stability analysis of a rigid body, and it never asks
whether the concrete in the strip can carry the pressure it just computed. A **3'-0" toe**
under 1,307 psf is a flexural cantilever every bit as real as the stem, and it was
unreinforced.

Added to `engineering/retaining_states.py::footing_states` on 2026-09-03. Same case as §4
and §6 throughout — **at-rest, 110 pcf**, because grading the footing on a different load
case from the stem it holds up would be two designs of one wall. And the same mix: f'c
**5,000 psi**, `EXPOSED_MIX` (§3), so `√f'c = 70.711`.

### 7a. The pressure diagram

From §4's governing case: `W = 5,427.5 plf`, `B = 7.000'`, `e = 0.8005'`.

```
W/B                    = 5,427.5 / 7          =   775.36 psf
6e/B                   = 6 x 0.8005 / 7       =    0.68614
q_toe  = W/B (1 + 6e/B) = 775.36 x 1.68614    = 1,307.4 psf     (at the toe TIP)
q_heel = W/B (1 - 6e/B) = 775.36 x 0.31386    =   243.4 psf     (at the heel end)
slope                   = (1,307.4 - 243.4)/7 =   152.00 psf/ft
q at the stem face (x = 3.000' from the tip)  = 1,307.4 - 456.0 =   851.4 psf
```

**The trapezoid steepened sharply, and that is the cost of narrowing.** `e` went
0.87' → 0.57' → 0.447' → 0.387' across the three height cuts, each flattening the diagram;
the 8'-0" → 7'-0" cut takes it straight back out to **0.8005'** and the toe-tip pressure from
899 to 1,307 psf. The toe cantilever is 12" shorter, which is what saves the section, but the
pressure it stands under is 45% higher. The two do not cancel — they nearly do, and §7b is
where that lands.

**The old check on this block does not survive the narrowing, and it should not be
re-derived.** At 8'-0" with a 4'-0" toe the stem face sat exactly at mid-base, where a linear
pressure diagram equals its own mean whatever `e` is, so `q` at the face landing on `W/B` was
a free arithmetic check. At 7'-0" with a 3'-0" toe the face is 0.500' short of mid-base and
`q` there is 851.4 against a mean of 775.4 — **76.0 psf higher, which is exactly 0.500' of
the 152.00 psf/ft slope**. That difference is the check now, and it is the one to re-run if
the trapezoid is ever suspected of being mis-assembled.

> **Superseded in place by §4c (2026-09-20)**, same steps at `e = 0.8696'`:
>
> ```
> 6e/B = 0.74537     q_toe = 775.36 x 1.74537 = 1,353.3     q_heel = 775.36 x 0.25463 = 197.4
> slope = (1,353.3 - 197.4)/7 = 165.12 psf/ft    q at the stem face = 1,353.3 - 495.4 = 857.9
> toe  M = 857.9 x 3²/2 + ½(1,353.3 - 857.9) x 3 x 2 = 3,860.6 + 1,486.1 = 5,346.7
>      Mu = 1.6 x 5,346.7 = 8,555 ft-lb/ft against 11,865 -> d/c 0.72 (was 0.70)
> shear at d 8.69" (cut 2.276'): q 977.5, Vu = 1.6 x ½(1,353.3 + 977.5) x 2.276 = 4,244 (was 4,131)
> ```
>
> The heel is designed for its soil column alone (§7c) and does not move: 0.70.

### 7b. Toe flexure — the governing number, and a deliberate conservatism

The critical section is the **face of the stem** (ACI 318-19 §13.2.7.1(a), a concrete wall).
The toe is designed for the **upward pressure alone**: the footing's own 150 psf pushes down
and relieves it, and is dropped. That is not laziness — keeping it means factoring a
*relieving* dead load, which ASCE 7-16 §2.3.1 takes at 0.9 and this module has no
combination machinery for. Taken properly — `1.6 x M_pressure - 0.9 x M_concrete` — the
factored demand would be about **7% lighter**. It costs 7% and it costs no argument at all.

The figure grows as the wall gets shorter and SHRANK when the toe did, and both are worth
expecting rather than being surprised by. The relief is the footing's own weight over the
toe, so it goes as the toe length SQUARED: 8% at the 36" cap, 10% with the flush tops, and
**7%** now that the toe is 3'-0" — narrowing cut the relief 44% against a demand that fell
only 22%. It is the one figure in §7 that the narrowing moved in the reassuring direction.

```
rectangle   851.4 x 3.000                = 2,554.1 lb   arm 1.500'  =  3,831.2
triangle    ½(1,307.4 - 851.4) x 3.000   =   684.0 lb   arm 2.000'  =  1,368.0
                                              M service              =  5,199.1 ft-lb/ft
Mu = 1.6 x 5,199.1   (IBC §1605.2 on H, exactly as §6)                =  8,319   ft-lb/ft
```

**Narrowing removed 22% of the toe moment, and that is the whole reason §7e can drop a bar
size.** 10,649 → 8,319 on a diagram whose peak rose 45%: the cantilever is the dominant term
because the moment goes as the arm squared and the pressure only linearly. It is the same
shape of result as the height cuts, one member down.

**PLAIN, ACI 318-19 §14.5.2.1(a).** And note `h` is **10", not 12"**: §14.5.1.7 takes 2" off
a plain footing cast against soil, the Code's allowance for an unformed bottom face poured
into a trench. Capacity goes as `h²`, so skipping that overstates the section by 44%.

```
Sm  = 12 x 10²/6                              = 200 in³/ft
φMn = 0.60 x 5√5,000 x 200 / 12               = 3,536 ft-lb/ft     d/c = 2.35   ✗
```

**Over twice.** ACI §14.1.4 does permit a plain concrete footing — unlike §14.1.5 for a
column — so unlike the stem in §6 this is not a section *outside* the Code. It is simply a
section that does not work. (It was **5.18** while the calculation read the presumptive
3,000 psi; stating the real mix bought 29% of capacity and did not come close to closing a
factor of five. Three height cuts took it 3.38 → 3.13 → 3.01, and narrowing the toe took it
to **2.35** — which is not close either, and unlike §6's stem table no row of this one has
changed sides. Note that it now lands on the same 2.35 the heel has always read: the two
cantilevers are the same length, and at this `e` they are carrying nearly the same moment.)

### 7c. Heel flexure — and why the heel is the one term that must never be cut

> The 1.6 on the heel here, in §7d.2 and in §7e is superseded by §7h: 1.4 on the weight alone.

The mirror image, and the standard conservatism: the heel is designed for the **downward**
soil column and concrete alone, with the upward bearing pressure under it dropped. The
heel's job is to hold a column of earth down, and the pressure that would help is exactly
the pressure that vanishes when the wall begins to rotate.

```
soil on heel   3.000 x  9.1198 x 110          = 3,009.5 lb   arm 1.500' = 4,514.3
concrete       3.000 x 1.000 x 150            =   450.0 lb   arm 1.500' =   675.0
                                                  M service             = 5,189.3 ft-lb/ft
Mu = 1.6 x 5,189.3                                                      = 8,303   ft-lb/ft
φMn (plain, as above)                         = 3,536 ft-lb/ft     d/c = 2.35   ✗
```

**None of this moved on 2026-09-10, and that is the point.** The heel was held at 3'-0"
through the narrowing, so every term above is the one it was at 8'-0": the soil column, its
arm, the concrete, the moment. Only the toe changed.

**Cutting the heel instead of the toe is the trade that looks equivalent and is not.** A foot
of either is the same 150 plf of concrete and the same 0.05 of system FS through `W_ftg` —
but a foot of heel *also* takes 1,003 plf of soil column off `W` (`1.0 × 9.1198 × 110`), which
is another 0.16, for **0.21 of system FS against the toe's 0.05**. Four times the cost for the
same yard of concrete. It walks the resultant the wrong way as well: the heel carries the
largest restoring arm in `M_r`, so cutting it raises `e` on a kern that is already shrinking.
**The heel is not where concrete comes out of this footing.**
### 7d. One-way shear on the toe

```
PLAIN: critical section at h = 10" from the stem face (§14.5.5.2(a)),
       i.e. 2.167' from the tip.
q at 2.167'  = 1,307.4 - 152.00 x 2.167                        =   978.0 psf
V service    = ½(1,307.4 + 978.0) x 2.167                      = 2,475.8 lb/ft
Vu           = 1.6 x 2,475.8                                   = 3,961   lb/ft
φVn = 0.60 x (4/3)√5,000 x 12 x 10                             = 6,788   lb/ft
                                                                   d/c = 0.58  ✓
```

**And this one PASSES as plain — at 5,000 psi.** At the presumptive 3,000 it was over. It is
worth writing down which way that cuts: shear was never the binding question here, and a
reader who saw only the shear row change sides might conclude the mix fixed the footing. It
did not. **Flexure is still three times over**, and that is the row that decides whether this
footing needs steel.

### 7d.1 One-way shear on the heel (2026-12-25)

> φVc and the 1.6 here, and the shear lines of §7d.2 and §7e, are superseded by §7g.

The heel hangs its soil and its own concrete from the stem, so the section is at the stem face,
with §7c's load and its 1.6; the pressure under the heel is dropped.

```
V service = 3.0 x 9.1198 x 110 + 3.0 x 1.0 x 150 = 3,009.5 + 450 = 3,459.5 lb/ft
Vu        = 1.6 x 3,459.5                                        = 5,535   lb/ft
φVc       = 0.75 x 2√5,000 x 12 x 8.6875                         = 11,057  lb/ft
                                                                    d/c = 0.50  ✓
```

### 7d.2 The heel's rows are printed at 130 pcf (2026-12-25)

Heavy soil loads the heel more and light soil holds the base down less, so no one end of the
110-130 pcf band is the worse for every row. The record prints each row at its own worse end and
says which. At 130 pcf (§7c and §7d.1 above are the 110 pcf end), with §7e's mats:

```
W2, E2, heel 3.0':  W = 3.0 x 9.1198 x 130 + 450                = 4,006.7 plf
   Vu = 1.6 x 4,006.7        = 6,411 / 11,057                      d/c 0.58
   Mu = 1.6 x 4,006.7 x 1.5  = 9,616 / 11,865                      d/c 0.81
S, heel 3.5' (§15n): W = 3.5 x 9.1198 x 130 + 525               = 4,674.5 plf
   Vu = 1.6 x 4,674.5        = 7,479 / 11,057                      d/c 0.68
   Mu = 1.6 x 4,674.5 x 1.75 = 13,089 / 15,707                     d/c 0.83
```

Stem flexure (0.865) governed all three until §7h. S's eccentricity also reads worse at 130 pcf
(0.126 against 0.063); its apron adds nothing there, being no heavier than the soil it displaces.

### 7e. The steel, and why it is the stem's bar

`#5 @ 12" o.c.`, both faces, 3" cover. It was `#6 @ 10"` — deliberately the stem's own bar —
for as long as the toe was 4'-0". **The mat and the width are one decision, not two**: at
8'-0" a `#5 @ 12"` mat reads 0.90 on the toe and that is not a margin worth holding, while at
7'-0" the 22% the narrowing took off the toe moment brings it to 0.70. The bar came down with
the strip and neither move stands without the other.

3" is ACI 318-19 Table 20.5.1.3.1(a) — cast against and permanently in contact with ground —
which is the footing's actual condition and a full inch more than the stem's formed 2". It
is applied *before* sizing, not bolted onto a `d` derived against something looser.

```
As    = 0.31 x 12/12                                    =  0.310 in²/ft
d     = 12 - 3.000 - 0.625/2                            =  8.688 in
a     = 0.310 x 60,000 / (0.85 x 5,000 x 12)            =  0.365 in
φMn   = 0.90 x 0.310 x 60,000 x (8.688 - 0.182) / 12    = 11,865 ft-lb/ft

  toe flexure     8,319 / 11,865                                d/c = 0.70   ✓
  heel flexure    8,303 / 11,865                                d/c = 0.70   ✓
```

**`#4 @ 12"` is not the next step down and must not be proposed.** It gives 0.200 in²/ft,
which fails flexure outright and also falls below ACI 318-19 §7.6.1.1's minimum for a
non-prestressed footing, `0.0018 Ag = 0.0018 × 12 × 12 = 0.259 in²/ft`. `#5 @ 12"` gives
0.310 and clears it by 20%. The 12" spacing clears §24.4.3.3's 18" maximum for shrinkage and
temperature reinforcement with room over.

**One bar size on this pour went, and came back (§6b).** §6 chose `#6 @ 10"` for the
stem partly so the footing could share it — one bundle, one bender's setup. The footing went
to `#5` while the stem kept `#6`, two sizes on the pour, until 2026-09-17, when the stem's
hook forced it to `#5 @ 7"` and the pour is one vertical/transverse size again. The 832 lb the change
saves across the three retaining runs is the reason; so is not carrying 43% of unused
capacity in a mat that ACI's minimum would have sized anyway. §6's rejection of `#6 @ 16"` on
the stem loses its "one bar, one spacing" half here and survives on its own 3% margin, which
is what that rejection actually rested on.

Shear re-runs on the reinforced section — critical at `d` rather than `h`, ACI §22.5.5.1,
`φ` 0.75 rather than 0.60:

```
cut at d = 8.688" from the face, i.e. 2.276' from the tip
q at 2.276'  = 1,307.4 - 152.00 x 2.276                        =   961.4 psf
Vu = 1.6 x ½(1,307.4 + 961.4) x 2.276                          = 4,131   lb/ft
φVc = 0.75 x 2√5,000 x 12 x 8.688                              = 11,057  lb/ft
                                                                   d/c = 0.37  ✓
```

`bottom-y` `#4 @ 18"` longitudinal distribution steel is authored alongside. It carries no
graded limit state here and is ordinary detailing practice for a strip footing.

### 7f. What this does NOT settle

The mat makes the **section** work. It does not make the **detailing** anything this engine
has looked at — development of the toe bars into and past the stem face, the hook at the toe
end, the corner mats where three footings meet, and the stem vertical's foot bearing on
this mat (its hooked development is §6b). §6 said the same thing about the stem and it is no less true here.

And the whole of §7 rests on §4's pressure diagram, which rests on the washed-stone bed
being built as specified. A softer bearing plane redistributes the trapezoid and every
number above moves with it.

### 7g. One-way shear by ACI 318-19's own formula (2026-12-25)

Every reinforced one-way shear strength above used `Vc = 2λ√f'c b d`. ACI 318-19 Table 22.5.5.1 keeps
that for members with at least minimum stirrups. The footings, the stems and the house wall have
none, so row (c) applies:

```
Vc  = 8 λs λ (ρw)^(1/3) √f'c b d      ρw = As / (b d)     λ 1.0, axial force left out
λs  = √(2 / (1 + d/10)) ≤ 1           (§22.5.5.1.3; 1 for every d here, all under 10")
φ   = 0.75                            (Table 21.2.1)
√f'c ≤ 100 psi                        (§22.5.3.1; 70.7 here)
```

Read in StructurePoint's worked cantilever retaining wall (§5), its wall-shear flow chart (the 100 psi)
and Bentley's RAM help, not in the code book itself. §13.2.6.2 lets a shallow footing leave λs out; it is kept, and changes nothing here.

**The heel's shear takes 1.2 on the soil's weight, not 1.6** (owner's ruling, 2026-12-25). The soil
over the heel is a vertical dead load; the 1.6 belongs to the lateral pressure. Tekla's check of ACI's
own retaining-wall example says the same (ACI's example uses 1.6). §7h then adds the 1.4D case, which
is worse, and takes flexure the same way.

```
strength        As        b d         ρw         ρw^(1/3)   8 ρw^(1/3) √5,000      φVc
#5 @ 12" mat    0.3100    104.25    0.0029736    0.14380        81.34 psi      6,360 lb/ft
#5 @ 9"  mat    0.4133    104.25    0.0039648    0.15828        89.54 psi      7,000 lb/ft
#5 @ 10" stem   0.3720    104.25    0.0035683    0.15280        86.44 psi      6,759 lb/ft
house wall      0.8922    759.63    0.0011745    0.10551        59.68 psi     34,003 lb    (118" x 6.4375", #5 @ 41")

                          demand                                        d/c        was
W2, E2 toe      4,215 (below)                 / 6,360                  0.663      0.381
W2, E2 heel     1.2 x 4,006.7 = 4,808         / 6,360                  0.756      0.580    (§7h: 0.882)
S toe           4,208 (below)                 / 7,000                  0.601      0.381
S heel          1.2 x 4,674.5 = 5,609         / 7,000                  0.801      0.676    (§7h: 0.935)
stem, reported  4,080 (W2, E2)                / 6,759                  0.604      0.369
house wall      2,016                         / 34,003                 0.059      0.025
```

The two toe demands, at rest and 110 pcf, the end that is worse for the toe. §4d's steps with the apron
strip as capped (§4e; §15n for S), cut at d = 8.6875" = 0.7240' from the stem face:

```
W2, E2    W = 5,427.5 plf    M_r = 25,015.3    M_o = 10,363.7 + 54.63 x 5.108 = 10,642.8 ft-lb/ft
x̄ = 14,372.5 / 5,427.5 = 2.6481'    e = 3.5000 − 2.6481 = 0.8519'    6e/B = 0.73020
q_toe = 775.36 x 1.73020 = 1,341.5    q_heel = 775.36 x 0.26980 = 209.2    slope = 1,132.3 / 7 = 161.76
cut   = 3.0000 − 0.7240 = 2.2760'     q_cut  = 1,341.5 − 161.76 x 2.2760 = 973.3 psf
V     = ½ (1,341.5 + 973.3) x 2.2760  = 2,634.2     Vu = 1.6 x 2,634.2               = 4,215 lb/ft

S         W = 1,368.0 + 1,325.0 + 3,511.1 = 6,204.1 plf
M_r = 1,325.0 x 4.4167 + 1,368.0 x 4.8333 + 3,511.1 x 7.0833                         = 37,334 ft-lb/ft
M_o = 10,363.7 + 27.52 x 5.422 = 10,512.9
x̄ = 26,821 / 6,204.1 = 4.3231'     e = 4.4167 − 4.3231 = 0.0936'     6e/B = 0.06358
q_toe = 702.35 x 1.06358 = 747.0     q_heel = 702.35 x 0.93642 = 657.7     slope = 89.3 / 8.8333 = 10.11
cut   = 4.3333 − 0.7240 = 3.6093'    q_cut  = 747.0 − 10.11 x 3.6093 = 710.5 psf
V     = ½ (747.0 + 710.5) x 3.6093   = 2,630.3     Vu = 1.6 x 2,630.3                = 4,208 lb/ft
```

At §7's own 110 pcf case: toe 4,131 / 6,360 = 0.65; heel 1.2 x 3,459.5 = 4,151 / 6,360 = 0.65.
Everything passes.

§11.6.2's 0.0025 minimum is set off by **in-plane** shear, so §6's out-of-plane `0.5 φVc` test was not
the right one. Nothing turns on it: the stem's 0.372 in²/ft clears 0.360 as well as 0.173.

### 7h. The heel at the worse of 1.2D and 1.4D (2026-12-25)

Owner's ruling, 2026-12-25: grade both cases, in shear and in flexure, and show the worse. What stands on
the heel is soil and concrete, all dead load. ACI 318-19 Table 5.3.1 gives `1.4D` (Eq. 5.3.1a) and `1.2D`
with the live loads at their own factors (5.3.1b, c); ASCE 7-16 §2.3.1 lists the same. No live or snow load
is modelled on the heel, so 1.4D is always the worse. At 130 pcf (§7d.2):

```
W2, E2, heel 3.0'   W = 3.0 x 9.1198 x 130 + 450 = 3,556.7 + 450            = 4,006.7 lb/ft
  shear     1.2 x 4,006.7 = 4,808 / 6,360   0.756      1.4 x 4,006.7 = 5,609 / 6,360     0.882  GOVERNS
  M = 4,006.7 x 1.5 = 6,010.1 ft-lb/ft
  flexure   1.2 x 6,010.1 = 7,212 / 11,865  0.608      1.4 x 6,010.1 = 8,414 / 11,865    0.709

S, heel 3.5'        W = 3.5 x 9.1198 x 130 + 525 = 4,149.5 + 525            = 4,674.5 lb/ft
  shear     1.2 x 4,674.5 = 5,609 / 7,000   0.801      1.4 x 4,674.5 = 6,544 / 7,000     0.935  GOVERNS
  M = 4,674.5 x 1.75 = 8,180.4 ft-lb/ft
  flexure   1.2 x 8,180.4 = 9,816 / 15,707  0.625      1.4 x 8,180.4 = 11,453 / 15,707   0.729
```

**Heel shear now governs all three walls**, over stem flexure's 0.865. At §7's 110 pcf case: shear
1.4 x 3,459.5 = 4,843 / 6,360 = 0.76, flexure 1.4 x 5,189.3 = 7,265 / 11,865 = 0.61, and with no mat
7,265 / 3,536 = 2.05.

*Snow, not modelled on the heel.* 50 psf of ground snow over the whole heel at 1.6 joins the 1.2 case:
W2, E2 4,808 + 1.6 x 150 = 5,048; S 5,609 + 1.6 x 175 = 5,889 lb/ft. Both stay under 1.4D's.

---

## 8. The cross-member

`W-SG-ARCH` returns as a **buried grade beam** on the retired arch's own node pair, reusing
its uid. `a160812` retired a 16" cast cross-wall with two semicircular arches carrying a 42"
masonry parapet and three balcony pillars — "the heaviest and most expensive element of the
structure". **None of that comes back.** 12" × 17 1/2", 20'-0", entirely below the garden
floor, invisible, doing one job.

### Why a beam and not a floor strut

The garden slab is cheaper and does not work:

* **⚠ THERE IS NO SLAB TO BE A STRUT. This is the objection that actually kills it, and this
  list used to bury it in third place.** `SL-SG-FLOOR` is a 3 1/2" **rim** around an open
  gravel field, carrying seven `FO-SG-*` voids — the 160 sf field, the grade beam's band, and
  five toe voids over the five wall footings. **There is no continuous concrete path across
  this court for a strut to be.** A compression strut has to run from the west wall to the
  east wall through material that can carry it, and between those two walls is washed stone
  and rootzone sand. Everything below is an argument about a member that does not exist, and
  is kept only because each objection stands on its own if a full slab were ever re-proposed.
* **Sequence.** The beam is cast *with* the walls, so the loop is closed before any backfill.
  A slab strut leaves the walls standing as free cantilevers at **FS 0.73** until the floor
  cures — and **backfill is what loads them.** IRC Table R404.1.2(8) footnote g says the same
  thing about its own walls: *"laterally supported at the top and bottom **before**
  backfilling."* This note used to call this the single strongest objection. It is the
  weakest of the three: footnote g is satisfied by ORDERING, and ordering is a schedule cost,
  not a structural one. Pour the floor, cure it, then backfill.
* No control joints, no shrinkage gap to close before the strut bears, no bearing on the
  compressible FPSF wing foam, and no permanent "`SL-SG-FLOOR` can never be saw-cut".
* `SL-SG-FLOOR` is **untouched by the strut question** — the beam needs nothing from it.

  It has since moved twice for unrelated reasons — dropped 7 1/4" on 2026-09-03 so heavy
  rain would pond outside `D-B-SUNKEN` rather than cross its threshold, and put back flush on
  2026-09-05 — and the floor is now a 3 1/2" **rim** around a 160 sf gravel-and-turf field.
  **None of this note's arithmetic moves with any of that.** The free body is bounded by the
  wall tops and the footing undersides; `_ret_unbalanced_fill` is `_ret_top − _wall_bottom`
  and the low side has never entered the retaining calculation at all (`toe_embedment_ft` is
  hardcoded 0.0). The court's own elevation only ever adds or removes toe overburden the
  model does not credit either way. **What DID move this note is the two ends themselves**
  — the footing tops rising to the court plane and the wall tops falling to the 36" cap —
  and those are worked through §4 term by term.

  The one thing that *would* have changed the strut is shrinking its section, and the court
  floor tried twice — once by holding the beam's TOP against a dropped floor (a 10 1/4"
  section), once by raising its BOTTOM with the retaining footings on 2026-09-05 (8 1/2").

  **⚠ BOTH OF THOSE SECTIONS NOW PASS, AND THIS PARAGRAPH USED TO REJECT THEM BECAUSE THEY
  FAILED. READ ON BEFORE SHRINKING THIS BEAM.** They failed at the thrust of their day —
  10 1/4" at d/c 1.02 against Pu 62,051 lb, 8 1/2" at d/c ~1.01 against Pu 50,789 lb — three
  height cuts then took the demand to Pu 49,157 lb, and the 2026-09-14 correction to the
  strut reaction (above) takes it to **Pu 40,145 lb**, where the arithmetic reads:

```
  12" x 17 1/2"   Ag 210 in²   φPn 103,655 lb    d/c 0.39   ✓  as built
  12" x 10 1/4"   Ag 123 in²   φPn  60,712 lb    d/c 0.66   ✓  passes now
  12" x  8 1/2"   Ag 102 in²   φPn  50,347 lb    d/c 0.80   ✓  passes now
```

  **The margin widened again, and the conclusion is unchanged.** Each time the demand has
  fallen, the shallower sections have passed by more; the section has never been held on the
  ratio since 2026-09-10 and is not held on it now.

  **The section is held, and it is no longer held on the strength ratio.** Three reasons,
  in the order they bind:

  1. **Sequencing, which is what the whole of §8 rests on.** This beam exists so the loop is
     closed *before backfill*, and its depth is what decouples it from everything that moves
     above it: `_grade_beam_bottom` is HELD at −10'-10 7/16" while the five wall footings
     rose to −10'-1 7/16", so a change to the court floor or to the footing plane cannot
     reach down and thin this member. Re-tying its bottom to either surface is what both
     shallower sections *were* — they were never chosen depths, they were the gap left over
     between two other things, and a strut whose section is a residue gets shaved again the
     next time something above it moves.
  2. **2% is not a margin on the only member with no redundancy.** The 8 1/2" section is the
     entire lateral restraint of a closed loop, and its demand is `0.5 × resultant` with no
     friction credit — an assumption this section itself calls conservative-by-construction
     rather than derived. λ is applied on the 20'-0" clear span and the 12" dimension, and φ
     is the plain-concrete 0.60. Any of those could move a few percent on review.
  3. **The saving is not real.** 87 in² of concrete over 20 feet is about **0.45 CY**, not
     the 1.1 CY this line read until 2026-09-14 — 1.1 CY is the WHOLE beam at 210 in², and
     the shallower section keeps 123 of those. The delta is what a saving would be, and it
     is less than half a yard. The 9" step in the dig this depth creates is the genuine
     cost, and it is being paid down from the other end — the beam's *bedding undercut* is
     what gets trimmed to the wall-bed plane, not the beam. The conclusion is unchanged and
     was never resting on this figure: the other two reasons are what hold the section.

  The 12" × 17 1/2" section this note grades is therefore the one that gets built. The beam
  stands 9" proud below the retaining footings' undersides, which is deliberate and is what
  `test_retaining_court` asserts.

### The strut check

Force: **a reaction, derived from compatibility.** Revised 2026-09-14 — see the superseded
block below for what it was and why the change is a correction rather than a relaxation.

A side leg spans **in plan** between two supports: the monolithic corner with the south wall
at one end, and the cross-member at the other. It carries its own base shear as a uniform
load along that span, and the share arriving at the strut is set by how fixed the corner is:

```
corner fully fixed   propped cantilever   R_prop = 3wL/8  = 0.375 wL
corner pinned        simple span          R_prop =  wL/2  = 0.500 wL
```

The real corner is a cast concrete L and is neither. A **softer** corner pushes more into
the strut, so the pinned end is the conservative one and is what the record grades; the
fixed end is published beside it so a reviewer sees the family and not one number.

Only the along-axis component of a member's thrust can compress the strut. Projecting each
member's thrust resultant onto the strut's own E–W axis retires the old "which walls face
each other" problem by geometry rather than by naming: the south wall pushes due north,
projects to zero, and drops out on its own.

```
w     = 3,072.31 plf          (at-rest 60 psf/ft, 110 pcf — §4's graded case)
L     = 16.333 ft             (a side leg, W-SG-E2 / W-SG-W2)
wL    = 3,072.31 × 16.333                                = 50,181 lb  (one leg's whole thrust)

pinned corner (GRADED):
P     = 0.500 × 50,181                                   = 25,090 lb  (service)
Pu    = 1.6 × 25,090                                     = 40,145 lb
fixed corner (reported):
P     = 0.375 × 50,181                                   = 18,818 lb  (service)
Pu    = 1.6 × 18,818                                     = 30,109 lb

Ag    = 12 × 17.5                                        =    210 in²
λ     = 1 − (240 / (32 × 12))²                           =  0.609
φPn   = 0.60 × 0.45 × 3,000 × 210 × 0.609                = 103,655 lb   d/c 0.39  ✓
```

> **Superseded in place by §4c (2026-09-20):** `w = 3,141.3 plf` with the apron, so
> `wL = 3,141.3 × 16.333 = 51,308 lb`; pinned `P = 25,654`, **`Pu = 41,047 lb`**; fixed
> `P = 19,241`. Against the same 103,655, **d/c 0.40** (was 0.39).

The strut is a **compression member between two opposing legs**, so the governing value is
the larger single reaction and **not** the sum: the two legs push toward each other and the
force passes through the member once. Where the two differ, the difference is net base shear
on the group, and §4's sliding row is where that is answered — not here.

Base friction is still **not** netted off first, for the reason it never was: it is spent in
§4 already, and spending it twice is how a load path stops being one.

#### Superseded: "half the largest member's whole thrust" (retired 2026-09-14)

The graded force used to be `0.5 × max(member thrust)` — half the **largest** thrust in the
loop, whichever wall that was and whichever way it pointed. On this court the largest member
is the **south** wall, whose thrust runs perpendicular to the strut and cannot compress it at
all, so the number graded was one wall's load applied to a member it does not push:

```
P     = 0.5 × 61,446 (the resultant, i.e. the south wall's thrust) = 30,723 lb
Pu    = 1.6 × 30,723                                              = 49,157 lb   d/c 0.47
```

This subsection already carried 25,090 lb, as the "conservative by 22%" comparison — the
right number was worked here and the engine graded the surrogate beside it. What changed is
which of the two is the record, and it is a correction: 49,157 lb was not a bound on the
strut's demand, it was a different wall's load that happened to be larger. **Do not read the
falling Pu as permission to shrink the beam** — that is settled by the three reasons below,
not by the ratio.

ACI 318-19 §14.5.4 (§22.6.5.2 in 318-11). **Note the section number**: §14.5.6 is *bearing*
and carries 0.85 rather than 0.45 — using it here would nearly double the allowable, and it
is the wrong provision. Plain concrete **is** in scope for this member, unlike the stem:
R22.6.3 excludes only walls free to translate at top and bottom, and a strut cast into a
closed loop confined by compacted stone on every face is the opposite case.

The slenderness bracket is applied on the **full 20'-0" clear span** and on the member's
12" dimension, even though the beam is buried in compacted stone on all four faces and is
braced far better than that. It clears anyway, so the conservative reading is free.

### On the front column's bell — checked, and it does NOT merge

An earlier scheme proposed merging `PD-SG-FCOL`'s 36" bell into the beam at midspan, on the
grounds that its south edge lands on the beam line. **In plan that is true and in section it
is not:**

```
PD-SG-FCOL   bell     z  -151.44"  to  -139.44"
W-SG-ARCH    beam     z  -130.44"  to  -112.94"
                              -------------------
                              9" of clear ground between them
```

The bell bottoms 1'-9" deeper and its top is 9" **below** the beam's underside. They do not
touch, there is no shared pour, and the beam gets **no intermediate bearing** — which is why
the slenderness above is computed on the full 20'-0" and not on 2 × 10'-0". The column
*shaft* passes nearest: its south face at y = −10.33' against the beam's north face at
y = −10.50', **2" clear.** Tight, buildable, and worth drawing.

### Frost, and what the beam does and does not need

No `Footing`: the beam carries 219 plf over its own 12" of bearing — **219 psf against 3,000
allowable** — so a strip under it would be concrete spent on nothing.
`FootingBedding.host_ref` takes a `FoundationWall` directly (the five `W-RG-*` beds are the
precedent), and `structural.frost_depth` iterates footing and pad *solids*, so a
`FT-SG-ARCH` would land inside the excavation and reopen the frost question ASCE 32 soil
replacement closed on 2026-08-29.

`FB-SG-ARCH` therefore carries the same NFS claim about the same stone, draining into its own
12" soakaway course (2026-09-22; no pipe since 2026-09-23).

**The excavation has two bottoms, and neither is §8's held section (2026-09-22).** The beam's
underside stays at −10'-10 7/16", but `FB-SG-ARCH`'s undercut went 42" → 33" on 2026-09-10 so
every bed's DRAINED section bottoms on one plane, −13'-7 7/16". Under `FB-SG-W2/E2/S/ARCH` the
12" soakaway course carries the dig to −14'-7 7/16"; `FB-SG-W1/E1`, which abut the house
footings, stop on the upper plane, so the dig steps 12" at y = −11'-0". `DRW-SG-MAIN`, the
5'x6' well sunk below the bed plane, and its two leads `FD-SG-LEAD-W/E` are retired: ~47 cf
of voids and ~20 sf of infiltrating bottom, against the ~388 sf course that replaces them.

### W-SG-ARCH stays plain, by design (2026-09-17)

The strut carries no steel and none is to be added. It is a soil-bedded member in pure
compression: §8's check is **plain concrete** at φ 0.60, which ACI 318-19 §14.1.3 permits for
a member continuously supported by soil, and every term above passes without a bar. The
reason to keep it that way is durability rather than cost. This beam is buried in wet
bedding stone at the bottom of a drained court for the life of the house, and corrosion of
embedded steel is the dominant long-term deterioration mode of buried concrete: a bar that
does no structural work can only ever be a place for rust to start. With no steel there is
nothing to corrode, and the 100-year life rests on the concrete alone. `Beam.reinforcement`
exists for a future cast beam that bends; this one is left `None` deliberately.

### 8b. The strut moves into the footing plane (2026-10-10, owner)

> **Supersedes §8's section, its "held" bottom and its three-reason block.** The force, the
> plain-concrete case and the λ bracket are unchanged.

`SL-SG-FLOOR` still cannot be the strut — it is a 3 1/2" rim around the 11'-0" field (§8's
first bullet stands). What the owner asked instead is the floor's north BAND thickened to
footing depth: `W-SG-ARCH` becomes **12" x 12", top on the court plane (−109 7/16"), bottom on
the footing undersides (−121 7/16")**, cast with the five strips in **placement 1**. Between
the toes it is the walking surface and `FO-SG-STRUT` voids the rim over it, exactly as the toe
voids do over the strips. It stays a cast `Beam` on N-SG-MW/N-SG-ME, because that is what
`resolve/orientation` and `retaining_system._verify` count as a loop edge.

```
Ag    = 12 × 12                                            =    144 in²
λ     = 1 − (216 / (32 × 12))²                             = 0.6836   (18'-0" axis span, as §12)
φPn   = 0.60 × 0.45 × 3,000 × 144 × 0.6836                 = 79,734 lb
Pu    = 1.6 × 25,503 (§4d, pinned corner)                  = 40,804 lb    d/c 0.512 ✓
```

**Why §8's three reasons no longer hold the old section.**

1. *Sequencing* gets **better**, not worse: the loop closes in placement 1, before a wall
   is formed, where it used to close in placement 2 with the walls.
2. *Residue*: the depth is the footing thickness by definition (`_grade_beam_bottom =
   _wall_bottom − footing_thickness`), a chosen number every strip shares, not the gap left
   between two surfaces that each move for their own reasons.
3. *Margin*: 0.512 on the full 18'-0" λ, with the strut buried in stone on three faces and
   walked on the fourth. That is not the 2% §8 refused.

**What it buys.** One dig plane: `FB-SG-ARCH`'s undercut derives to 42" and lands on
`_SG_WALL_BED_BOTTOM` with every strip; the 9" step along the beam line is gone. 0.31 cy less
concrete (26.25 → 18.0 cf billed). **What it costs**: the solid runs axis to axis, so 3'-6" at
each end lies inside FT-SG-W1/W2 and E1/E2's toes — 7.0 cf (0.26 cy) billed twice, recorded
because a `Beam` has no end trim. It is still not in the frost population (no `Footing`), and
it is still plain (§8, D9).

---

### 8c. The strut stays plain, on its fibre: the lifetime cases (2026-10-11, owner)

A review asked whether 0.512 in compression establishes a member that lives its life in
compression. The owner's position is to keep W-SG-ARCH plain on `EXPOSED_MIX`, which already
carries macro-synthetic fibre at 4 lb/cy, and to add galvanized bar only if the fibre is not
enough. Each case, and what it asks of the strut:

- **Permission.** ACI 318-19 §14.1.3(a): plain concrete is permitted in a member
  continuously supported by soil. The strut bears on FB-SG-ARCH over its full length. D9 is
  not an exception being leaned on.
- **Shrinkage and temperature cracking.** It will crack; a 17' plain member cast on stone
  does. Macro-synthetic fibre at this dose is what ACI 544.4R recognises in place of
  shrinkage/temperature mesh: it holds a crack tight. It is not a tension tie, and nothing
  here asks it to be one.
- **A crack under service.** The loop pushes the strut together whenever soil stands
  against W2/E2. A crack closes and bears on its own rough faces; strength is the 0.512
  section. Lateral buckling at a crack is not available to a member bedded in stone with
  the court floor's fill over it.
- **Winter E-W tension** (§11m.2, last paragraph). The court shrinking toward its own
  centreline puts at most 75,443 lb across x 216". W-SG-S's 23 horizontals carry all of it
  at **0.304** with the strut and the veneer beam given nothing. A strut cracked open in
  winter loses nothing the design needs.
- **Settlement.** Differential settlement along a bedded strut puts flexure in it and
  cracks it. That is the "crack under service" case again: the crack hinges, the loop
  re-seats, the strut keeps carrying compression. The bed is FB-SG-ARCH's 42" of compacted
  NFS stone, the same section as every footing in the court.

**What would make fibre not enough, and would need bar.** Any of these:

1. the strut is made the court's E-W tie, for instance if W-SG-S's horizontals are cut;
2. it loses its bedding (a void, a trench crossing it);
3. it has to resist bending in its own right, such as a load on it from above or a cantilevered
   end.

None is designed. If one ever is, the cheap answer is 2 #5 lapped into FT-SG-W2/E2, about 40 lb.

## 9. What this note does NOT do

Inherited from `sunken_garden_retaining_screening.md` §5, all still open, plus what this pass
added:

- **No hydrostatic case — and the reason has changed, so read this bullet as rewritten
  rather than as it stood** (2026-09-18). Every number here still presumes no water pressure
  develops behind these walls, and a saturated backfill roughly doubles the thrust and would
  take the system well under 1.0. What is no longer true is the sentence this bullet used to
  lead with. It read "**NOTHING IN THE MODEL MAKES THE DRAINAGE WORK** … `SUNKEN_GARDEN_WALL`
  is one bare 12" `EXPOSED_MIX` layer … no drainage course behind the stem, no filter fabric,
  no free-draining zone, no weeps", and that was accurate when it was written and went stale
  on **2026-09-16**, when the court's retaining U moved onto `SUNKEN_GARDEN_WALL_DRAINED`:
  the outboard face carries a 5/16" DELTA-MS-class **dimpleboard** full height
  (`LayerFunction.DRAINAGE`, `ControlLayer.DRAINAGE`), giving soil water a path down to
  the footing beds' stone and their soakaway course. It is modelled, it is priced, and it is
  drawn. Leaving the old
  sentence standing meant the gap register's largest single entry described a condition the
  building no longer had.

  **Three things remain genuinely open, and they are what the bullet should have said all
  along:**
  - **The groundwater basis.** Nobody has established a design water table, a perched-water
    condition or an infiltration rate for this parcel. A drained wall presumes water can
    leave faster than it arrives, and nothing here measures either side of that.
  - **Discharge continuity.** The dimpleboard delivers to the beds' stone, which drains into
    the soakaway course; `drainage.soakaway_storage` grades the course against a snowmelt,
    but on a PRESUMED soil rate, and the wall-face inflow itself is graded by nothing.
  - **The blocked-drain design case.** Every drained retaining wall is designed for the day
    the drain does not work — a partial or full hydrostatic case at some stated height — and
    that case is not run here. It is the case that decides whether the drainage is a comfort
    measure or a structural dependency, and on a 10'-4" cut it is the latter.
- **No seismic.** Minnesota is SDC A and soil and wind govern, but that is asserted here, not
  demonstrated, and no Mononobe-Okabe increment is applied.
- **No global stability, no settlement.** A 10'-4" retained cut next to a tiered apron has a
  slip-circle question this note does not open.
- **No compaction surcharge** behind the placed apron terrace, and no construction traffic.
- **No verification of the soil class.** GM comes from a soil survey for the **wrong county**.
- **Corner bar development is not checked.** The loop's corners are cold joints between
  separate pours. With the steel of §6 and dowelled corners this is ordinary practice — and
  the cancellation of §1 *depends* on those corners, so "ordinary practice" is doing real
  work in this note and nobody has drawn it.
- **No two-way action.** §4 grades overturning, bearing and eccentricity on each wall's
  **isolated** free body, which is conservative twice over: it neglects the strut's own
  restoring moment, and it neglects the horizontal spanning that carries much of the thrust
  to the corners of a 16'-4" wall tied at both ends. Both would help. Neither is claimed.
- **The apron is itself documented as un-designed** and it is what creates the terrace these
  walls retain. The two are **one coupled tiered system** and fixing either in isolation is
  guesswork. ⚠ **The embedment is no longer negative** — this bullet said "negative
  base-course embedment" until 2026-09-14 and that had been stale since the drop went to
  4'-0": the base course is buried **8"** in the authored yard, against the ~6" the guidance
  wants on a 3-foot wall. `params/raised_garden.py` says so, and says the rest in the same
  breath — 8" is "the number the arithmetic gives, not a number anyone has designed to", and
  sliding, overturning and global stability of the pair are still ungraded. The defect is
  reduced from "the toe is in the air" to "the toe is buried 8" and nobody has checked the
  wall", which is the version of it that is true. It now has an owner:
  `tiered_retaining/W-RG-*` in `engineering/deferred.py`, and it reaches
  `out/calcs/03-open-items.md`. **2026-09-20:** that item is computed now
  (`engineering/segmental_wall.py`, OVER on its own sliding), and the apron's bearing on
  these walls is carried as a surcharge (§4c). The coupled deep-seated slip is what stays
  open.
- **MN Rules 1309.0402 amends IRC Table R402.2 and adds a FOOTINGS row at 5,000 psi**
  (footnote g allows 2,500 with an approved water/vapour-resistance admixture; footnote h
  exempts deck/porch post footings, wood foundations and floating slabs — none of which is a
  retaining-wall strip footing). **ANSWERED 2026-09-03, and the model can now say so.**
  `ConcreteSpec` gives a pour somewhere to state its mix, `BURIED_MIX` states
  5,000 psi at w/cm 0.40 for every strip footing, and `stem_flexure` reads it instead of the
  presumptive 3,000. What is *not* yet changed is the arithmetic in this note: f'c below is
  still the 3,000 psi the wall row requires, which is the safe direction for a stem and is
  re-oracled when the wall assemblies take a spec of their own.

---

## 10. What a reviewer must still be told

Even at 0 FAIL these walls are **screened, not designed**, and the items stay unsealed:
presumptive values only, no geotechnical report, a soil class from a survey for the wrong
county, an unbounded 110–130 pcf band, no hydrostatic case, no seismic, no global stability,
no settlement, no compaction surcharge, corner bar development nobody has checked, **no
drained backfill behind the stem in the model at all** (§9), and **a design that depends on
the stone bed being built as specified — 1.16 without it.**

**And tell the reviewer where the margin went.** Sliding stood at 1.80 on 2026-09-09 and
stands at 1.63 now, because the court was deliberately shortened 2'-0" and the footing
narrowed 12". That is 20% over the code minimum reduced to **8.6%** over it, and the no-stone
sensitivity from 1.29 to 1.16. Both were already this design's stated exposure and both were
spent knowingly; neither was discovered. **There is a hard structural floor at 23'-11" of
clear length** — below it the base friction under the remaining run stops reaching the south
wall's unopposed thrust — so this court has about **2'-1"** of length left in it and no more.
That floor is itself a function of the strip width (it was 23'-3" at 8'-0"), so it must be
re-derived, not quoted, if either dimension moves again.

**And tell the reviewer about the apron (2026-09-20, §4c).** Its surcharge took sliding
1.63 → **1.59** (6.2% over the minimum) and the no-stone case 1.16 → 1.14. It is graded NET
of the ground the block displaces; **taken gross, the court reads 1.46 and does not clear.**
The length floor moved with it: `run = 62,826 × 1.50 / 1,899.6 = 49.61'`, so
`L = (49.61 − 20)/2 + 9.667 = 24.47'` — **24'-6"**, leaving about **1'-6"** of length, not
2'-1".

**1.60 against 1.50 is a screening that clears. It is not a stamp.** (It read 1.63 until
2026-09-20 and 1.59 until the apron became AB Classic on 2026-09-21, §4d.)

---

## 11. The thermal break — a pure isolation joint (basis 7, 2026-09-22)

Worked by hand before `engineering/thermal_break.py` was rewritten to it;
`tests/test_thermal_break.py` reproduces it. Oracle for `thermal_break_transfer/*`.

> **The graded basis is §11l (basis 9, 2026-09-22):** §11k's slab edge (FOAMULAR 1000, the 1/3
> rule graded) with a stress-capped EPDM sponge in series with every board, the thrust graded at
> its published 3.5 psi maximum. OK on all five items, the stems' floor line governing at 0.786,
> and no verdict reads the estimated modulus. §11a-§11k below are the record of how it got there.
> §11m (2026-09-23) grades the two cases basis 9 left out — the house's near footing line in
> plan, and the court's winter contraction — both OK (0.680 and 0.571 at worst).

**Basis 4 is the owner's decision of 2026-09-21:** the four closure boards go back to XPS —
**Styrofoam Highload 40 at 2.5"** (`closure_break_in` 2 → 2.5) — with **#6 Aslan 100 @ 8"**
unchanged, and **every row graded**: nothing left "not graded" or open for an engineer. The
veneer beam's own board stays 2" of the same product (`VENEER_BEAM_BREAK_IN`).

**Basis 5 (later 2026-09-21), the owner's second decision: a pure isolation joint.** All 24
GFRP dowels are DELETED. The court stands on its own closed loop (§4, system FS 1.60) and
nothing is designed to cross the break. The four closure boards are now `IsolationBoard`
elements, `TB-SG-W1`/`-E1` (footing joints) and `TB-SG-W1-STEM`/`-E1-STEM` (wall ends), and
the items are re-keyed to them. The bar rows are retired (§11e), the board and thrust rows
stand unchanged, and **the board product is open** — §11h weighs the alternatives the owner
named and picks none. Basis 4's result is kept below as the record of why the bars went.

**Basis 4 result: it did not clear.** The board rows pass. The bars failed five rows that
no board product reaches (now retired, §11e), and the new rows §11d finds are the larger story: a 2.5"
XPS board is stiff enough that the court's summer growth arrives at the house as a thrust the
house was never designed for. Per the stop rule nothing here picks a design; §11h weighs the
board.

> Superseded: basis 3 (earlier 2026-09-21, 2" Toprock DD) movement 1.065, settlement 1.051;
> basis 2 (2" XPS, #5) movement 3.73, bending 1.177; basis 1 (2026-09-20) movement 0.186" open.

**Why the thrust matters now and did not before.** The design shear across the break is still
zero by construction (§4: the court is a closed loop that holds its own thrust). What basis 1-3
never graded is that the break is a *compression* member between two structures: whatever the
board will not squash, it passes. Basis 3's wool passed almost nothing (E 109 psi); XPS at
E 1,400 psi passes thirteen times as much.

### The five boards, as authored (basis 5 — nothing crosses any of them)

```
                   board t x h x L        board face (y)     faces, house side
TB-SG-W1 / -E1     2.5" x 8" x 84"        -6.685..-4.185"    FT-B-S1/S2 (-S3/S4), bare concrete at -4.000"
TB-SG-*-STEM       2.5" x 109 7/16" x 12" -6.685..-4.185"    W-B-S1/S4's 4.185" of XPS + membrane, concrete at 0
W-SG-BRKBM         2" x 17.75" x 240"     -10..-8"           4" of bedding stone, then FT-B-S1..S4 at -4"
```

Break mid-plane y = −5.435"; `W-SG-S`'s axis y = −328.0"; **run = 328.0 − 5.435 = 322.565"**
(the court's south end does not move; only `N-SG-NW`/`-NE` follow `_y_wall_end`). **Clear gap
between concretes** — what a bar spans — is 2.685" at the footing (board + the 3/16" the house
strip's -4" toe leaves) and **6.685" at the stem**, where the bars also cross the house's own
4.185" of foundation insulation. Basis 1-3 bent the stem bars over the board alone.

### The inputs, each cited

- **Board: DuPont Styrofoam Brand Highload 40**, product information sheet 43-D100079-enNA
  (<https://www.dupont.com/products/styrofoam-brand-highload-40.html>; the PIS as reprinted at
  <https://jandssupply.com/wp-content/uploads/2024/06/styrofoam-brand-highload-40-60-and-100-pis-43-D100079-enNA.pdf>):
  compressive strength **40 psi min** (ASTM D1621, "measured at 5 percent deformation or at yield,
  whichever occurs first"), **compressive modulus 1,400 psi typical**, ASTM C578 Type VI.
- **Board strain limit — replaces the 3:1.** The sheet's "3:1 is suggested" is for *static
  loads*: a sustained stress creeps a board shut. Here the load is an **imposed, cyclic
  displacement**, and under an imposed displacement creep shows up as relaxation — the stress
  falls, the strain does not grow. What must hold is that the board stays in its recoverable
  range so it comes back every winter: **ε_lim = σ_y / E = 40 / 1,400 = 2.857%**, the strain at
  which the sheet's own linear modulus reaches its own yield (below the 5% the strength is read
  at). A yielded board does not recover, and next summer's closure starts from a thinner board.
- **Concrete service temperature, authored** (`Site.concrete_service_temperature`, not design
  AIR): **AASHTO LRFD Table 3.12.2.1.1-1, Procedure A, cold climate, concrete 0-80 °F** — the
  same 80 °F range MnDOT's LRFD Bridge Design Manual §3.10.1 uses
  (<https://www.dot.state.mn.us/bridge/pdf/lrfdmanual/section03.pdf>). **Set floor 50 °F,
  SPECIFIED**: ACI 306R-16 Table 3.1, minimum as-placed, 12"-36" section. That is the lever authored
  here: the set temperature is a job specification, and the warmest set is bounded by
  the range's own 80 °F. So the joint **closes by 80 − 50 = 30 °F** and **opens by 80 − 0 =
  80 °F**. Basis 3's 90 °F − 50 °F = 40 °F took the 1% cooling AIR temperature, which a buried,
  lagging mass never reaches.
  *Realistic, not graded:* the footing sits 9.8' down, where Kusuda's model on the site's own
  `soil_temp_f` 47 °F and `ground_surface_amplitude_f` 22 °F (soil diffusivity 0.6 ft²/day,
  damping depth √(365·0.6/π) = 8.35') swings 22·e^(−9.8/8.35) = ±6.8 °F; the University of
  Minnesota's St Paul campus records find deep soil "nearly constant at 48 °F" (Baker & Swan,
  *Climate of Minnesota Part IV*, 1966,
  <https://files.dnr.state.mn.us/natural_resources/climate/summaries_and_publications/comIV.pdf>);
  MSP's TMYx weather file (<https://climate.onebuilding.org>) gives the surface series. The stem's
  inner face sees court air. A realistic closing ΔT is ≈ 25 °F; the graded 30 is the published
  bound.
- **Bar (basis 4, deleted at basis 5): Owens Corning Aslan 100 #6** (OC Pub. 10022295): 0.442 in², guaranteed 44,200 lb,
  E 6.7 × 10⁶ psi, transverse shear > 22,000 psi. **ACI CODE-440.11-22 §20.2.2.3: C_E = 0.85
  "for concrete both exposed and not exposed to earth or weather"** — not the 0.7 of ACI 440.1R-15
  for earth contact, which the Code superseded (Hussain & Nanni, ACI Structural Journal 120-S74,
  2023, <https://par.nsf.gov/servlets/purl/10451919>; the Code,
  <https://www.concrete.org/store/productdetail.aspx?ItemID=44011U22>). Design rupture load
  `T_d = 0.85 × 44,200 = 37,570 lb`. At 0.7 every bar row below would be 21% worse.
- **House concrete**: 5,000 psi (`BASEMENT_8` / `FOOTING_EXPOSED_25` mixes); `W-B-S1`/`-S4` 8",
  **#5 @ 41" vertical at the interior face**, cover 1.25", Grade 60.

```
δ_close = 5.5e-6 × 30 × 322.565 = 0.053223"         δ_open = 5.5e-6 × 80 × 322.565 = 0.141929"
σ_board = min(E·δ_close/t, σ_y) = min(1,400 × 0.053223 / 2.5, 40) = 29.805 psi
```

### 11a. Fresh-concrete pressure — the AUTHORED placements

`AN-SG-PLACEMENTS` (named on each board as `placement_sequence_ref`): (1) footings and pads,
(2) walls and grade beams, (3) rim slab and columns, conventional forms. So each board sees the
head of the ONE placement it is cast against, not a monolithic pour. ACI 347R-14's wall formula
`p = C_w C_c [150 + 9000R/T]` (R < 7 ft/h, h ≤ 14', internal vibration; C_c = 1.2 for a blend
under 40% fly ash — `EXPOSED_MIX` carries 25% Class F) would give 1,260 psf at R = 5 ft/h and
T = 50 °F, but R is not authored, so the **cap w·h** is graded
(<https://idoc.pub/documents/aci-347-giude-to-formwork-for-concretepdf-en5kj3g6ypno>). The boom
places from the top, so no pump-from-base surge allowance applies.

```
footing board  placement (1), head = court footing top − board bottom = −109.4375 − (−117.4375) = 8"
               p = 150 × 0.6667 = 100.0 psf = 0.694 psi   vs 40      d/c 0.017   ✓
stem board     placement (2), head = 0 − (−109.4375) = 9.1198'
               p = 1,367.97 psf = 9.500 psi                vs 40      d/c 0.237   ✓
beam board     placement (2) with the walls (a Layer names no sequence — monolithic to 0'-0"),
               head 120.1875" = 1,502.3 psf = 10.433 psi   vs 40      d/c 0.261   ✓
```

### 11b. Board flotation — retired with the bars (basis 5)

Basis 4 graded the footing board's 145.83 lb of buoyancy against 10 bars' bearing (750 lb,
0.194). With no bars nothing in the model restrains a board, so there is no capacity to grade:
every board is held by the work — adhered or pinned to the cured house face and braced, as the
joint-filler makers themselves instruct (W. R. Meadows: CERAMAR "will float and must be held in
place") — sequencing trap 2 in `params/sunken_garden.py`.

### 11c. Thermal movement the board takes (closing)

The court grows north toward the break from its south end, where the retained soil is the
stiffer restraint (basis 2's argument, kept):

```
closure boards   δ 0.053223" vs t·ε_lim = 2.5 × 0.028571 = 0.071429"      d/c 0.745   ✓
beam board       run 328 − 9 = 319.0"  δ = 5.5e-6 × 30 × 319 = 0.052635"
                 vs 2.0 × 0.028571 = 0.057143"  (the 4" of stone taken rigid)  d/c 0.921   ✓
```

### 11d. The thrust the board passes into the house — graded

`F = min(E·δ/t, σ_y) × A`, the house taken rigid (the upper bound on force, which is the
conservative side for every row below). **Load factor 1.0 on T** (ACI 318-19 §5.3.6; ASCE 7-16
§2.3.4: "not less than 1.0"). Soil on the house wall is left OUT of the flexure demand, and every
capacity is the most generous the model supports, so each OVER below is a lower bound on the
real ratio.

```
σ = 29.805 psi
footing board   84 × 8        =   672 in²    F = 20,029 lb
stem board      12 × 109.4375 = 1,313 in²    F = 39,141 lb  = 34,335 on W-B-S1's concrete (−109.44..−13.44)
                                                            +  4,806 on the framed band above it (−13.44..0)
beam board      240 × 17.75   = 4,260 in²    σ = 1,400 × 0.052635/2 = 36.845 psi   F = 156,958 lb
```

**Stem items — the house wall at the patch.** `W-B-S1` spans 96" vertically, footing to floor
(`lateral_support = top_and_bottom`), and the stem patch covers that whole span 4" from the
wall's free east end. Credited: **the whole 106" wall** acting (an upper bound; the patch is 12").

```
flexure   M_u = 34,335 × 96 / 8 = 412,024 lb-in
          #5 @ 41" over 106": As = 0.31 × 106/41 = 0.8015 in²; d = 8 − 1.25 − 0.3125 = 6.4375"
          a = 0.8015 × 60,000 / (0.85 × 5,000 × 106) = 0.1067"
          φMn = 0.9 × 0.8015 × 60,000 × (6.4375 − 0.0534) = 276,299 lb-in    d/c 1.491   OVER
shear     V_u = 34,335 / 2 = 17,168 lb; φVc = 0.75 × 2 √5,000 × 106 × 6.4375 = 72,377 lb
                                                                           d/c 0.237   ✓
          (on the patch + 2d = 24.9" alone: φVc 16,985 lb, d/c 1.011 — the width matters)
          SUPERSEDED by §7g, here and in every "/ 72,377" below: 34,003 lb on the 118" panel
punching  retired: the loaded area runs support to support (96" of a 96" span), so no
          punching perimeter closes inside the panel; one-way shear at the supports is the check.
floor line  top reaction 17,168 + the band's 4,806 = 21,974 lb into the sill line; W-B-S1's
          sill anchors are three MASA (ESR-2555 Table 1, F2 perpendicular to the plate 1,095 lb,
          at C_D 1.6 and SG 0.50 — generous twice over for an SPF sill under a seasonal load)
          = 3,285 lb                                                        d/c 6.689   OVER
house XPS   the board bears on W-B-S1's 4" of foundation XPS, whose grade is stated nowhere
          (`xps` carries no compressive field); ASTM C578's weakest XPS, Type X, is 15 psi
          (<https://www.buildsite.com/pdf/atlas_eps/Atlas-Molded-Products-ASTM-C578-Comparison-EPS-vs.-XPS-1780327.pdf>)
          max(29.805 thermal, 9.500 pour) = 29.805 psi vs 15              d/c 1.987   OVER
```

**Footing items — the house strip.** The footing board bears on bare `FT-B-S1` (x 54..106) and
`FT-B-S2` (x 106..138); the stem's bottom reaction arrives on the same strip. **Dead-load
take-down, concrete only** — every framed wall, floor and roof reaction is left off, because
`wall_line_plf` cannot weigh this house's walls (materials without a density) and a lower bound
is the safe side for sliding:

```
FT-B-S1   20 × 8" footing 166.67 plf + W-B-S1 8" × 96" 800.0 plf = 966.67 plf × 8.833' = 8,538.9 lb
FT-B-S2   20 × 10" footing 208.33 plf + W-B-S2 6" × 7.25" curb 45.31 plf = 253.65 plf × 9.167' = 2,325.2 lb
D = 10,864.1 lb;  H = 20,029 + 17,168 = 37,197 lb;  μ = 0.25 (IBC Table 1806.2, class 4 — GM)
sliding   FS = 0.25 × 10,864.1 / 37,197 = 0.0730   vs 1.5                  ratio 20.54  OVER
bearing   M = 20,029 × 4" (board centroid) + 17,168 × 8" (footing top) = 217,457 lb-in
          e = 217,457 / 10,864.1 = 20.02"; Meyerhof: B' ≥ D/(q_a L) = 10,864.1/(2,000/144 × 216)
          = 3.621" → e_max = (20 − 3.621)/2 = 8.189"                        d/c 2.444   OVER
```

**2026-11-01: `FT-B-S2`/`S3` are 10" deep** (R403.1.1 P ≤ T under the 6" curb), top unchanged,
bottom 2" lower. Their self-weight went 166.67 → 208.33 plf (was D 10,482.0, ratio 21.29, d/c
2.514; beam item D 20,964, 44.92, 5.557). The moment arms stay on `FT-B-S1`'s 8" plane, which
carries 79% of D; on S2's own plane each arm is 2" longer. The board stops at S1's underside,
so S2's lowest 2" faces the court footing across the 2 11/16" slot below the board.

`FT-B-S1` bears on its washed-stone bedding (`FOOTING_EXPOSED_25`; the 2" of XPS it once bore
on is gone); 0.25 is the soil's, taken for the stone-to-soil plane below it. **The slab strut is not credited**: `SL-B-FLOOR` abuts the wall through a
1" XPS perimeter break (`perimeter_thermal_break`), 3.5" × 106" of it at ≤ 25 psi is ≤ 9.3 kip,
which would not close the row either.

**The beam item.** Its board faces `FT-B-S1`..`S4` across 4" of stone. Same take-down, all four
strips: D = 2 × 8,538.9 + 2 × 2,325.2 = 21,728.1 lb; bearing length 432".

```
sliding   FS = 0.25 × 21,728.1 / 156,958 = 0.0346                          ratio 43.34  OVER
bearing   board centroid 6.125" above the bearing plane: e = 156,958 × 6.125 / 21,728.1 = 44.25"
          e_max = (20 − 21,728.1/(13.889 × 432))/2 = 8.189"                 d/c 5.403   OVER
```

**The court side — the same force back into the court.** It pushes the court SOUTH, against the
retained soil's northward resultant (§4d: 62,456 lb at 110 pcf, 61,446 at 130) and the loop's
base friction (100,047 / 110,133 lb). It opposes §5a's shortfall while it acts, so it cannot
increase §5a; it is seasonal, so it is not credited against §5a either. Graded as sliding of the
court, passive resistance not credited (it needs ~0.5% of H ≈ 0.6" of movement):

```
ΣF = 2 × (20,029 + 39,141) + 156,958 = 275,298 lb
110 pcf   net = 275,298 − 62,456 = 212,843;  FS = 100,047 / 212,843 = 0.470   ratio 3.191  OVER
130 pcf   net = 213,852;                     FS = 0.515                        ratio 2.913
without the beam's board: net 55,885, FS 1.790, ratio 0.838 ✓
```

FS < 1 says the thrusts above are not all attainable at once: the court would walk south each
summer until passive pressure holds it. That caps the total near 162.5 kip at FS 1.0, and even
then the house wall reads 0.880 but the floor line (3.95), the strip's sliding (12.6) and
the house XPS (1.17) stay over — **a court that ratchets
south is itself this row's failure**, not a relief.

### 11e. The bar rows — retired with the bars (basis 5)

Each was graded at basis 4 (the numbers stay in git and in §11f's superseded table); with no
bar crossing the joint there is nothing for any of them to grade:

- **Shear reserve** (1.130 footing / 2.814 stem): the reserve was a what-if on the loop; the
  loop is the design (§4, §5a), and a joint with no tie reserves nothing.
- **Differential settlement** (0.686 / 0.111): the two sides settle independently; the board
  shears, and XPS takes a transverse offset of 0.015" across 2.5" (0.6%) without distress.
- **Racking drift** (2.458 / 0.397): as settlement — an E-W offset slides the board face.
- **Joint opening** (10.36 / 4.588): the joint simply opens; nothing is in tension.
- **Development** (1.420 / 2.285): no bar to develop, and no post-installed GFRP anchorage
  (which ACI 440.11-22 Ch. 17 does not address) to justify.

### 11f. The rows as graded (basis 5)

| item | 11a | 11c | house rows (11d) | court (11d) |
|---|---|---|---|---|
| TB-SG-W1 / -E1 | 0.017 | 0.745 | sliding **21.29**, bearing **2.514** | **3.191** |
| TB-SG-W1/E1-STEM | 0.237 | 0.745 | flexure **1.491**, shear 0.237, floor line **6.689**, house XPS **1.987** | **3.191** |
| W-SG-BRKBM | 0.261 | 0.921 | sliding **44.92**, bearing **5.557** | **3.191** |

> Superseded, basis 4 (the dowels, deleted): reserve 1.130 / 2.814, settlement 0.686 / 0.111,
> racking 2.458 / 0.397, opening 10.36 / 4.588, development 1.420 / 2.285, flotation 0.194.

**Verdict:** OVER on all five items, on the thrust alone. `preferences.toml` carries the five
`structural.thermal_break:TB-SG-*` / `:W-SG-BRKBM` suppressions as one numbered debt; the permit
line stays shut. §11h is the work that would close it.

### 11g. ROCKWOOL Toprock DD — rejected by the owner (2026-09-21)

Stone wool, 75 kPa (10.878 psi) at 10% (TDS 09-2026,
<https://www.rockwool.com/siteassets/o2-rockwool/documentation/technical-data-sheets/commercial-roofing/toprock-dd-flat-roof-insulation-techdata.pdf>).
It passed the board and house rows (thrust ×0.078), but it is not listed below grade (a roof
board, ASTM C726) and is hard to source. **Comfortboard 80** stays rejected: 416 psf at 10%
fails the stem's pour head and flotation.

### 11h. WIP — the board is open: the demand re-examined and the owner's candidates weighed

> **Decided 2026-09-21 — see §11i (basis 6).** The owner took Type X XPS and demand B; §11i
> builds the lateral path this section named as the next model.

**Not a design, and not graded by the engine.** Hand-worked 2026-09-21 for the owner's choice;
nothing here is picked. Two demands are carried side by side:

- **A — as graded (§11c/§11d):** the court grows toward the house over its full run, the
  house is rigid, the house strips carry their concrete only, and nothing is locked in by
  the pour.
- **B — re-examined**, three changes and one addition:
  1. **Neutral point.** The court cannot push harder than what holds it: its base friction
     and the retained soil. With friction rigid-plastic (fully mobilized), the soil at rest
     (§4d, H = 62,456 lb pushing it north) and passive resistance not credited, the part
     north of a neutral point x slides north and the rest south:
     `F = H + μw(L − 2x)` against the boards' `F = K·αΔT·x`, `μw = 100,047/322.565 =
     310.2 lb/in`. So `x = (H + μwL)/(K·αΔT + 2μw)`. For five Highload 40 boards
     `K = Σ EA/t = 5.21 × 10⁶ lb/in`, which gives x = 109.9", `δ_N = 0.0181"`,
     σ = 10.15 psi (stem) — against 29.81 on the full run. Mobilizing friction usually takes
     0.1-0.2" of slip, more than the 0.02-0.05" at stake, and a geotechnical report's passive
     stiffness would move x back north. **B is an estimate with those two caveats, not a
     bound.**
  2. **Drying shrinkage** (ACI 209R-92,
     <https://www.concrete.org/store/productdetail.aspx?ItemID=20992>): the walls are cast in
     autumn (placement 2) and moist-cured 7 days; the first summer comes t = 270 days later.
     The court face dries at RH 70% and the soil face does not dry, so v/s = 12". That gives
     `ε_sh = 780 × 270/305 × (1.40 − 0.010 × 70) × 1.2e^(−0.12 × 12) = 137 με` against the
     165 με of the 30 °F closing: **the stem's net closure is 17% of the thermal one** in its
     first summer, and less every year after. The footings and the beam are in wet soil and
     get no credit.
  3. **A proper take-down.** Every floor on this line spans E-W, parallel to the south wall.
     The south walls are BEARING for the gable's roof edge (IRC R202, 2026-12-26); only the
     framed walls' own weight is added here. ASCE 7-16 Table
     C3.1-1a gives 12 psf for 2×6 @ 16", insulated, gypsum, siding
     (<https://amplify.asce.org/asce-lookup/tab-link/tc3.1-1a/19231>):
     - above FT-B-S1: 26.7' of wall = 320 plf × 8.83' = 2,830 lb;
     - above FT-B-S2: 21.1' = 253 plf × 9.17' = 2,323 lb.

     D is 16,017 lb for the footing items (was 10,864) and 32,034 lb for the beam's four
     strips (was 21,728); 15,635 / 31,270 before S2/S3 went 10" deep (2026-11-01).
     The roof edge (26.5 plf dead) is left off: it would add 477 lb and 954 lb, taking 2.9% off
     the sliding ratios with no verdict changed. Snow is not counted as resistance. §11i's
     engine take-down omits the roof too.
  4. **Added — the pour pressure is locked in.** Every board is a form face. When the
     court concrete hardens against a compressed board, the board keeps pushing back.
     - At the stem base that is the full 9.500 psi head. Over the house wall it is a
       trapezoid, 1.17 → 9.50 psi on the 12" strip: 6,144 lb, M 74,936 lb-in (0.271),
       top reaction 2,272 + 94 (the band) lb, bottom reaction 3,872 lb.
     - At the beam it averages 9.66 psi over 4,260 in², or 41,162 lb.

     Early shrinkage relieves a stiff board a little (XPS is squeezed only 0.017" by it).
     It relieves a soft one by nothing, because a soft one is squeezed by inches. Basis 4
     and A leave this out, which is not conservative.

**The candidates (products verified; values quoted):**

- **(a) Closed-cell polyethylene joint filler.**
  - W. R. Meadows **CERAMAR**, PDS #323, July 2026 (<https://www.wrmeadows.com/data/323.pdf>):
    cross-linked closed-cell PE, 13 psi at 50% (ASTM D545; spec 10-25 psi), recovery 99.21%,
    0.246% water by volume, meets ASTM D7174-05. Sold 1/4"-1" thick, so 2.5" is three
    layers. The sheet says it "will float and must be held in place".
  - **DECK-O-FOAM**, PDS #325, April 2026 (<https://www.wrmeadows.com/data/325.pdf>): PE,
    ASTM D4819 Type II, 10 psi max at 10% and 125 psi max at 80% (ASTM D3575). It is too
    stiff early to help.
  - Neither sheet publishes the curve below 50%. The stem head (9.5 psi) is taken on the
    50% secant (26 psi): the board compresses **~37% (0.9") at the stem base** during the
    pour.
- **(b) Lower-strength XPS** — Owens Corning FOAMULAR 150/250, 15/25 psi min (Tech Bulletin
  10015703,
  <https://dcpd6wotaa0mb.cloudfront.net/mdms/dms/EIS/10015703/10015703-FOAMULAR-SI-and-I-P-Units-for-Selected-Properties-Tech.-Bulletin.pdf>).
  **No modulus is published for either grade.** E is ESTIMATED on DuPont's Highload ratio,
  E/σ ≈ 35 (1,400/40, 2,200/60, 3,700/100): 875 psi for 25 psi and 525 psi for 15 psi.
- **(c) Hybrid, 1" Comfortboard 110 + 1.5" Highload 40.** CB110 is 584 psf (4.06 psi) at 10%
  and 1,566 psf (10.9 psi) at 25% (ASTM C165,
  <https://assets-38aef284d1.cdn.insitecloud.net/21c30551b28d89f/ROCKWOOLInternationalAS_00019_1_2_DATA.pdf>).
  - At the stem head the wool crushes **~22% (0.22")** during the pour.
  - **ROCKWOOL publishes no recovery figure.** Crushed stone wool does not spring back, so
    the premise that "it re-expands in cooler weather" has no published basis, and the
    graded residual is 0.78".
  - In series the pair is soft (wool tangent 45.6 psi over the 10-25% band).
- **(d) Beam: 2" Highload 40 + 1" closed-cell EPDM sponge, ASTM D1056 grade 2A2** (5-9 psi
  at 25% deflection; grade table
  <https://www.nedc.com/sponge-gaskets-astm-d1056-types-classes-grades/>). Secant ≈ 28 psi.
  The beam's 9.7 psi average head crushes it about 35%. EPDM sponge is sold in 2A1-2A4 sheet
  from gasket houses; no EPDM product sold as a "sill gasket" was found with a published
  deflection spec.

**The table** (B demand; closure boards 2.5", the beam as authored unless its row says so; `+sh`
adds the stems' shrinkage credit). Ratios are demand/capacity, sliding as 1.5/FS:

| option | stem σ (B) | stem base (pour + σ) | wall flexure | floor line | house XPS | strip sliding | beam strip sliding |
|---|---|---|---|---|---|---|---|
| A, as graded: Highload 40 | 29.81 | 29.81 (no pour) | **1.49** | **6.69** | **1.99** | **21.29** | **44.92** |
| Highload 40 | 10.15 | 19.65 | 0.78 | **3.00** | **1.31** | **6.44** | **18.27** |
| Highload 40 +sh | 1.70 | 11.20 | 0.36 | **1.10** | 0.75 | **4.57** | **18.27** |
| XPS 25 psi (E est.) | 6.99 | 16.49 | 0.62 | **2.29** | **1.10** | **4.93** | **19.33** |
| XPS 25 psi +sh | 1.17 | 10.67 | 0.33 | 0.98 | 0.71 | **3.64** | **19.33** |
| XPS 15 psi (E est.) | 4.50 | 14.00 | 0.50 | **1.73** | 0.93 | **3.73** | **20.17** |
| XPS 15 psi +sh | 0.75 | 10.25 | 0.31 | 0.89 | 0.68 | **2.90** | **20.17** |
| CERAMAR PE | 0.39 | 9.89 | 0.29 | 0.81 | 0.66 | **1.76** | **21.56** |
| 1" CB110 + 1.5" XPS 40 | 1.28 | 10.78 | 0.34 | **1.01** | 0.72 | **2.19** | **21.26** |
| beam + 1" EPDM 2A2 (closures XPS 40) | 14.78 | 24.28 | **1.01** | **4.04** | **1.62** | **8.66** | **8.77** |
| CERAMAR + beam EPDM | 0.67 | 10.17 | 0.30 | 0.87 | 0.68 | **1.89** | **9.25** |
| CERAMAR + beam EPDM, **formed and stripped** (no pour on the house) | 0.43 | 0.43 | 0.02 | 0.10 | 0.03 | 0.20 | **1.36** |

Board survival, pour + thermal against each board's limit:
- Highload 40: 19.65/40 = 0.49, or 0.28 with the shrinkage credit.
- XPS 25: 0.66. XPS 15: 0.93.
- CERAMAR: 9.9 psi is on the plateau, ~38% compressed, and it recovers 99% by its sheet.
- Hybrid: the wool is at the end of its published curve, 10.78 against 10.9 psi at 25%.

The court row in B is moot: the neutral point IS the court sliding, and B's total stays below
friction plus soil.

**What this says — the owner's choice, not this note's:**

1. **No candidate closes every row, and the board is not what stops it.** The house strips'
   sliding fails on the **pour pressure alone**, whatever the board:
   - the stem's locked-in 3,872 lb plus the footing board's 233 lb gives FS 0.95 even on
     the proper take-down (1.58);
   - the beam's 41,162 lb gives 7.90.

   The strip-alone model — one 20" strip on 2" of XPS at μ 0.25, no slab, no rest of the
   house — is the row's real weakness. The house's actual lateral path is through
   `SL-B-FLOOR`, with a 1" perimeter XPS break, and the whole house's friction. That is the
   model that must be built next. **No board can answer it.**
2. **The thrust is the beam's.** Its 2" of XPS over 4,260 in² is the stiffest thing in the
   loop (57% of K). Softening only the closure boards moves thrust ONTO the beam, and
   softening only the beam moves it onto the stems (the EPDM row: stem σ 14.78).
3. **With shrinkage credited, even Highload 40 clears** the wall, house XPS and (nearly) the
   floor line (1.10). The shrinkage credit is real, but it is a first-summer, RH-70%
   estimate, not a guarantee.
4. **Soft boards pay at the pour.** CERAMAR is squeezed ~0.9" at the stem base and the
   hybrid's wool ~0.22", with no published recovery for the wool. A form face that dishes is
   a detailing question a sealed design has to own.
5. **Forming and stripping the court's end faces** (a gap formed, the board inserted after)
   removes the locked-in pour pressure from the house altogether. With CERAMAR and an EPDM
   beam it leaves only the beam's strip sliding over (1.36). It is a construction question —
   whether a 2.5" gap 9' deep can be formed and stripped — not a product one.

### 11i. Basis 6 (2026-09-21, owner) — Type X XPS, the refined demand, the house's real lateral path

Hand-worked before the engine; `tests/test_thermal_break.py` reproduces it. **Supersedes §11c,
§11d and §11f as the graded basis** (they stay as basis 5's record). The owner's decisions:

1. **Board: 2.5" XPS, ASTM C578 Type X, 15 psi (FOAMULAR 150 class)** on all four closure boards.
   Owens Corning Tech Bulletin Pub. No. 10015702-C, July 2025
   (<https://dcpd6wotaa0mb.cloudfront.net/mdms/dms/EIS/10015702/10015702-ASTM-C578-Types-and-Physical-Properties-for-FOAMULAR-Tech.-Bulletin.pdf>):
   FOAMULAR/FOAMULAR NGX 150 is Type X, **15.0 psi min "at yield or 10% deformation, whichever
   occurs first"** (ASTM C578-23). DuPont UtilityFit (PIS 43-D100997-enUS, 2024,
   <https://www.dupont.com/content/dam/dupont/amer/us/en/performance-building-solutions/public/documents/en/styrofoam-brand-utilityfit-xps-15-psi-insulation-pis-43-D100089-enUS.pdf>)
   is the same Type X row.
2. **The veneer beam's board is the same product**, kept at 2". `veneer_beam.py` does **not**
   read the board: it grades the 12" concrete only, spanning W-SG-W1 to W-SG-E1, and the board
   carries nothing to it (`SG_VENEER_BEAM_14`: "the beam spans ... and delivers nothing to
   it"). The 40 psi was prose; there is no beam bearing row to regrade.
3. **The house's real lateral path** replaces the isolated strip (below).
4. **The pour lock-in** is checked for early-age relief (below).
5. **The refined demand of §11h B** is the graded basis, each assumption flagged.

**No modulus is published for any Type X board** (neither sheet above gives one). **E = 525 psi,
ESTIMATED**: DuPont's Highload family holds E/σ ≈ 35 (1,400/40, 2,200/60, 3,700/100 psi), and
35 × 15 = 525. Gibson-Ashby's E ∝ ρ² on C578's minimum densities (1.30 against Type VI's 1.80
pcf) gives 1,400 × (1.30/1.80)² = **730 psi** — carried as a sensitivity row, with ×0.67, ×1.5 and ×2.
The record flags E as an estimate. ε_lim = σ_y/E = 15/525 = 2.857%, as before. (Highload's
strength is read at 5%, Type X's at 10%; the ratio does not see that difference.)

**The demand, three assumptions, each flagged in the record:**

- **Neutral point.** The court is held by its own base friction, fully mobilised
  (rigid-plastic), and by the at-rest soil (§4d: H = 62,456 lb at 110 pcf, friction 100,047
  lb). The part north of x slides north and the rest slides south. This is the subgrade-drag
  idealisation of ACI 360R-92 §6.3
  (<https://blog.twinsprings.com/wp-content/uploads/2016/03/Design-of-Slabs-on-Grade-360r_92.pdf>),
  which ACI 360R-10 dropped for slab design. Flagged: mobilising friction needs 0.1-0.2" of
  slip against the ~0.03" at stake, and passive stiffness would move x north.
  ```
  k_i = E·A_i/t_i        foot 525 x 672/2.5 = 141,120   stem 525 x 1,313.25/2.5 = 275,782
                         beam 525 x 4,260/2.0 = 1,118,250 lb/in
  x = (H + μwL) / (Σ k_i ε_i + 2μw),  μw = 100,047/322.565 = 310.16 lb/in
  ```
- **Stem drying shrinkage** (ACI 209R-92,
  <https://www.concrete.org/store/productdetail.aspx?ItemID=20992>). Moist-cured, t = 270 d to
  the first summer, RH 70%, v/s 12" (the court face dries, the soil face does not):
  `ε_sh = 780 × 270/305 × 0.70 × 1.2e^(−1.44) = 137.42 με`. So the stems close at
  165 − 137.42 = **27.58 με**, and the footings and the beam, in wet soil, at 165. Flagged: this
  is a first-summer estimate, and the wall's base restraint by its footing (placement 1)
  shortens less than a free end does.
  v/s is the stem's own cast thickness, so a thicker stem is credited less: at 16",
  `580.01 × e^(−1.92) = 85.03 με`, where the 12" figure would over-credit it by 52 με.
  ```
  Σ k ε = 2 x 141,120 x 165e-6 + 2 x 275,782 x 27.58e-6 + 1,118,250 x 165e-6 = 246.30
  x = 162,503 / (246.30 + 620.32) = 187.51"     (130 pcf: 184.66", so 110 governs)
  σ_foot = 525 x 165e-6 x 187.51/2.5 = 6.497 psi    F = 4,366 lb
  σ_stem = 525 x 27.58e-6 x 187.51/2.5 = 1.086 psi  F = 1,426 lb
  σ_beam = 525 x 165e-6 x 187.51/2.0 = 8.122 psi    F = 34,599 lb
  Σ = 46,183 lb = H + μw(L − 2x) = 62,456 − 16,273   ✓
  ```
- **A proper take-down** replaces the concrete-only strip (method below).

**The pour lock-in (added to every row).** Each board is a form face. Once the court concrete
sets against it, the board keeps its fresh-pressure squeeze (§11a heads). The lock-in forces are
the footing's 233 lb (triangle to 0.694 psi), the stem's 6,144 lb on the wall plus 94 lb on the
band, and the beam's 41,162 lb (9.66 psi average). **Total 54,105 lb**, on top of the thermal
thrust. Conservative: a south-pushed court would move x south and shed some of the thermal part.

**Does early-age cooling relieve it? No — nothing is credited.** A 12" wall heats after final
set and cools back over days (ACI 207.2R-07,
<https://www.concrete.org/store/productdetail.aspx?ItemID=207207>; ACI 231R-10,
<https://www.concrete.org/store/productdetail.aspx?ItemID=23110>). Thermal strain is
reversible, so the wall end comes back to its set position whatever the peak. The only
permanent early-age shortening is creep of young concrete relaxing a **restrained** heating
strain. ACI 231R's "zero-stress temperature" rises above the set temperature only where there
is restraint, and at the wall end the only restraint is a soft board. Autogenous shrinkage is
small at the normal w/cm here, and ACI 209R's measured shrinkage already contains it. The
fresh-pressure decay that form-pressure studies record at set is measured on stiff forms, and no
source gives it for a board squeezed 0.045". The lock-in is graded **in full**. The stems'
shrinkage credit (137 με of the 165) is already in their closure, and it relieves nothing more.

**The board rows** — locked-in pour + closing, which is what the board carries in summer.
Graded as strain `p·t/E + δ` against `t·σ_y/E`; the ratio is `(p + σ)/σ_y`:

```
footing  pour 0.694/15 = 0.046   δ = 165e-6 x 187.51 = 0.03094"   (0.694+6.497)/15 = 0.479 ✓
stem     pour 9.500/15 = 0.633   δ = 27.58e-6 x 187.51 = 0.00517" (9.500+1.086)/15 = 0.706 ✓
beam     pour 10.433/15 = 0.696  δ = 0.03094"                    (10.433+8.122)/15 = 1.237 OVER
         (at 2.5": σ 6.786, x 195.85" -> 1.148 OVER — a thicker beam board does not close it)
```

**The stems — the house wall.** Uniform 1.086 psi plus the pour trapezoid (1.17 → 9.50 psi), on
the 12" patch over W-B-S1's 96" span, simply supported:

```
W on the wall 7,395 lb; R_top 2,897, R_bot 4,497; M_max 89,753 lb-in (numeric)
flexure   89,753 / 276,299 (§11d's whole-panel φMn)                      d/c 0.325 ✓
shear     4,497 / 72,377                                                 d/c 0.062 ✓
floor     R_top 2,897 + band 269 = 3,167 lb vs 3 x MASA F2 3,285 lb       d/c 0.964 ✓
house XPS (9.500 + 1.086) = 10.586 psi vs Type X 15 (grade unstated)     d/c 0.706 ✓
```

**The house's real lateral path** (replaces §11d's strip sliding and bearing, now retired).
The total thrust is T = 46,183 + 54,105 = **100,288 lb**. It enters W-B-S1/S4 and the south
footing line. The stems' top reactions (2 × 3,167 = 6,333 lb) go to the floor line and are
graded above. **93,955 lb** goes into the south footing line FT-B-S1..S4, then into
`SL-B-FLOOR` as a compression strut 432" wide, then into the north footings FT-B-N*. It is
resisted by friction under the whole house and by the north wall's soil.

- **Slab-edge bearing — the binding link.** `SL-B-FLOOR` is 3.5" thick, with its top flush with
  the footing top (−109.44"). It meets each footing line only through its 1" XPS
  `perimeter_thermal_break` (depth = the full slab), whose grade the model never states.
  Graded at Type X 15 psi, as the house foundation XPS is, over the whole 432" edge. The south
  line's own friction is not credited (its concrete, 20.4 kip × 0.25 = 5.1 kip, would give 3.92):
  `93,955 / (15 × 3.5 × 432 = 22,680) → d/c 4.143 OVER`. The north edge carries the same load
  through the same break.
- **Slab strut compression.** 93,955 / (3.5 × 432) = 62.1 psi vs φ0.60 × 0.85 × 4,000 = 2,040 psi
  (plain concrete; ACI 318-19 Table 21.2.1, §14.5.6): **d/c 0.030 ✓**. **Buckling of a slab on
  grade is not credible.** The subgrade braces it continuously, and it is pressed down by its
  own weight over its whole length. No slenderness row is graded.
- **Take-down** — the whole house from the resolved model, a stated lower bound. Every
  `Footing` and `Slab` solid inside `SL-B-FLOOR`'s outline + 12": footings 31,731 lb, slabs
  131,675 lb (SL-B-FLOOR 56,700 and the 14.3" SL-M-DECK 74,391). Every concrete wall's
  STRUCTURE layer: 138,764 lb. Every framed wall at **8 psf** (ASCE 7-16 Table C3.1-1a, "wood or
  steel studs, 1/2-in. gypsum board each side", the lightest row with gypsum): 9,062 sf =
  72,498 lb. **Floors, roof, finishes and contents are left off.** D = **374,668 lb**. Material
  densities are not used: all but 8 of the framed walls carry a material with no density
  (`dead_load_plf` returns None).
- **Far wall's soil.** Grade −2'-10" to the footing bottom −117.44" is d = 6.953'. At rest, GM is
  60 psf/ft (IBC Table 1610.1): 1,450.4 plf. It acts on the north wall's 36', and only on
  (432 − 252)/12 = 15' of the south face, because the court's 252" opening (W-SG-W1 west face to
  W-SG-E1 east face) retains nothing. **Net southward at rest: 1,450.4 × 21 = 30,458 lb**, present
  without any motion. Passive is not credited (as in §11d).
- **Global house sliding.** `FS = (0.25 × 374,668 + 30,458) / 100,288 = 1.238` against 1.5:
  **ratio 1.212 OVER**. With no lock-in it is 2.688 (0.558).
- **Far-wall bearing on soil.** The at-rest 52,214 lb plus what friction does not take,
  max(0, 100,288 − 93,667) = 6,621, gives 58,835 lb. Against IBC Table 1806.2's lateral bearing,
  150 psf/ft, `0.5 × 150 × 6.953² × 36 = 130,534 lb`: **d/c 0.451 ✓**.

**The court** (the reaction). 100,288 − 62,456 = 37,832 lb net, against friction 100,047:
FS 2.644, **ratio 0.567 ✓**.

**Sensitivity on E** (the rows that move; flexure, shear and house XPS move by < 0.05 and stay passing):

| E | x | beam board | floor line | slab edge | global sliding |
|---|---|---|---|---|---|
| 350 (×0.67) | 207.1" | **1.094** | 0.900 | **3.625** | **1.065** |
| **525 (graded)** | 187.5" | **1.237** | 0.964 | **4.143** | **1.212** |
| 730 (ρ², ×1.39) | 168.8" | **1.373** | **1.025** | **4.637** | **1.352** |
| 788 (×1.5) | 164.2" | **1.407** | **1.040** | **4.759** | **1.387** |
| 1,050 (×2) | 146.0" | **1.539** | **1.100** | **5.238** | **1.523** |

**Verdict (basis 6): still OVER on three rows, on every item.** Slab edge **4.14**, global
sliding **1.21** and the beam board **1.24** are over. The floor line passes at the estimate
(0.964) but fails at any E above about 640 psi. By the stop rule nothing here picks a design.
The options, costed only in ratios:

- **Form and strip the court's end faces** (no lock-in): T = 46,183. Global 0.558 ✓, beam
  board 0.54 ✓, floor line 0.24 ✓, but the **slab edge is still 1.966** (44,581 / 22,680).
- **Upgrade the slab's south and north perimeter breaks** (1" Highload 60 or 100, stated in the
  model). With the lock-in the edge is 1.036 / 0.621. Without it, Highload 40 gives 0.737.
- **Drop the perimeter break at those two edges** (concrete-to-concrete bearing): the edge
  closes, and the basement slab loses its thermal cut there.
- **Beam board:** only a stiffer grade clears pour + closing at its base, and a stiffer grade
  moves thrust back onto the edge and the global row. A 2.5" board is not enough (1.148).
- **Global sliding** without removing the lock-in needs D ≈ 480 kip. That means crediting the
  floors and roof (not yet taken down) or the passive at the north wall (needs ~0.4" of motion
  against ~0.08" at stake).

> **Decided 2026-09-22 — see §11j (basis 7).** The owner took the first two options together.

### 11j. Basis 7 (2026-09-22, owner) — formed and stripped, and a stated slab-edge board

Hand-worked before the engine; `tests/test_thermal_break.py` reproduces it. **Supersedes §11i
as the graded basis** (§11i stays as basis 6's record). Two decisions, both in the model:

1. **No board is a form face.** Every court face that met a board is cast against a greased,
   pull-rodded blockout of the board's own thickness, stripped, and the board is set into the
   slot afterwards (`IsolationBoard.formed_and_stripped`). Sizes: `TB-SG-W1`/`-E1` 2.5" x 8" x
   84"; `TB-SG-*-STEM` 2.5" x 12" x 109 7/16"; `W-SG-BRKBM`'s 2.0" x 17 3/4" x 19'-0", pulled
   up out of the bedding-stone side. The beam's board is a `Layer` and names no product or
   sequence of its own; it **inherits** the statement from the authored boards on its loop, as
   it already inherits their product. **The lock-in is gone: 54,105 lb, of which the beam's
   41,162 (76%), the two stems' 12,476 (23%) and the footings' 467** — the beam blockout is
   the prize.
2. **`SL-B-FLOOR`'s 1" perimeter break is FOAMULAR 400** (Owens Corning, ASTM C578 Type VI,
   40 psi min, ASTM D1621; minimum compressive modulus 1,800 psi published; PDS 07 21 13.13.OCC),
   stated on the `SlabThermalBreak` itself. The garage slab's 1" board is the same product
   (it was already specified at 40 psi), so the order is one line.

**The neutral point does not move.** `x` reads stiffness, soil and friction, never the lock-in:

```
x = (H + μwL) / (Σ k_i ε_i + 2μw) = 162,503 / (246.30 + 620.32) = 187.51"      (unchanged)
σ_foot 6.497   σ_stem 1.086   σ_beam 8.122 psi                                   (unchanged)
T = Σ σ_i A_i = 2 x 4,366 + 2 x 1,426 + 34,599 = 46,183 lb  = 62,456 − 16,273   ✓ (§11i's identity)
```

**The board rows** — closing only; the ratio is `σ/σ_y` (the fresh-concrete pressure row is
retired: a blockout, not the board, takes the pour):

```
footing   6.497/15 = 0.433 ✓     stem   1.086/15 = 0.072 ✓     beam   8.122/15 = 0.541 ✓
```

**The stems — the house wall.** Uniform 1.086 psi on the 12" strip over W-B-S1's whole 96" span:

```
w = 1.086 x 12 = 13.03 lb/in;  W = 1,251 lb;  R = 625.6 lb;  M = wL²/8 = 15,013 lb-in
flexure   15,013 / 276,299                                                   d/c 0.054 ✓
shear     625.6 / 72,377                                                     d/c 0.009 ✓
floor     R 625.6 + band 1.086 x 12 x 13.4375 = 175.1 → 800.7 / 3,285        d/c 0.244 ✓
house XPS 1.086 psi vs Type X 15 (grade unstated)                            d/c 0.072 ✓
```

**The lateral path.** The two stems' floor lines take 2 x 800.7 = 1,601 lb; the rest crosses the slab.

```
slab edge 46,183 − 1,601 = 44,582 lb / (40 psi x 3.5" x 432" = 60,480)       d/c 0.737 ✓ GOVERNS
          (at an unstated grade, Type X 15 psi: 44,582 / 22,680 = 1.966 OVER — the statement
          is load-bearing, not decoration)
strut     44,582 / (3.5 x 432) = 29.49 psi vs 2,040                          d/c 0.0145 ✓
global    FS = (0.25 x 374,668 + 30,458) / 46,183 = 2.688 vs 1.5             ratio 0.558 ✓
far wall  52,214 + max(0, 46,183 − 93,667) = 52,214 / 130,534                d/c 0.400 ✓
```

**The court.** 46,183 − 62,456 = **−16,273 lb** at 110 pcf (46,183 − 61,446 = −15,263 at 130):
the thrust never overcomes the retained soil, so nothing pushes the court away from the house and
an FS (friction / net) has no meaning — it was printing as infinite. Graded as a FORCE: net push
`max(0, T − H) = 0` against what friction holds at FS 1.5. The governing unit weight is the one
with the larger net against its friction — 130 pcf, −15,263 / 110,133 against −16,273 / 100,047 —
so the capacity is `110,133 / 1.5 = 73,422 lb`, **d/c 0.000 ✓**; ties break on the lower pcf so
the record is deterministic. The form is the same ratio the FS row printed whenever the net is
positive (`1.5·net/friction`), so nothing else moves. At 2× E the net turns positive:
71,927 − 61,446 = 10,481 → 0.143.

**The slab-edge product's own sustained-load rule — printed, NOT graded** (retired by §11k). Owens Corning's
design guidance holds a *sustained* load to 1/3 of the compressive rating (13.3 psi for
FOAMULAR 400): `44,582 / (13.33 x 1,512) = 2.21`. Not graded, and deliberately: the rule guards
a board against creep under a dead load it must hold forever. This thrust is an **imposed
deformation** (a court growing by 0.03" each summer), and under an imposed deformation creep
shows up as relaxation — the stress falls, the strain does not grow. A row would re-shut the
permit print on a rule written for the other loading. If a PE reads it as governing,
**FOAMULAR 1000** (100 psi, Type V) closes it: `44,582 / (33.3 x 1,512) = 0.885`; the board needed
is ≥ 88.5 psi rated. That is an open owner decision (DESIGN-LOG), not this note's.

**Sensitivity on E** (the closure boards' 525 psi is still an estimate; the slab edge's E does
not enter — the house is taken rigid):

| E | x | T | slab edge | global | beam board | floor line |
|---|---|---|---|---|---|---|
| 350 (×0.67) | 207.1" | 34,012 | 0.543 | 0.411 | 0.399 | 0.179 |
| **525 (graded)** | 187.5" | 46,183 | **0.737** | 0.558 | 0.541 | 0.244 |
| 730 (ρ², ×1.39) | 168.8" | 57,804 | 0.923 | 0.699 | 0.678 | 0.305 |
| 788 (×1.5) | 164.2" | 60,657 | 0.968 | 0.733 | 0.711 | 0.320 |
| 1,050 (×2) | 146.0" | 71,927 | **1.148** | 0.869 | 0.843 | 0.380 |

The slab edge is the only row that goes over anywhere in the band, and only at 2×. Without the
stripping (the flag off) T returns to 100,288 lb and the edge reads 93,955 / 60,480 = **1.553**
even on FOAMULAR 400 — neither decision closes the item alone.

**Verdict (basis 7): OK on all five items**, slab edge governing at 0.737. What stands between
it and a seal: E (estimated), the neutral-point idealisation, the presumed soil, and the 1/3 rule's
reading. The stripping is a field sequence the model states and cannot enforce —
`AN-SG-BLOCKOUTS`, `tasks.toml`'s `boards` checkpoints and the `break_blockouts_stripped`
inspection carry it to site.

### 11k. Basis 8 (2026-09-22, owner) — FOAMULAR 1000 at the slab edge, the 1/3 rule graded

Hand-worked before the engine; `tests/test_thermal_break.py` reproduces it. **Supersedes §11j
as the graded basis**; §11j's demand, neutral point, stems and lateral path are unchanged. One
decision: `SL-B-FLOOR`'s perimeter break is **Owens Corning FOAMULAR NGX 1000**, ASTM C578
Type V, 100 psi min (ASTM D1621, at yield or 5%), minimum compressive modulus 3,700 psi
(PDS 07 21 13.13.OCC), "dead load shall not exceed 1/3 ... of the published compressive
resistance" (same PDS). It is made 1.5" and up, never 1" (Pub. 58307-Q, 06-2025), so the board
goes **1" → 1.5"**; no row reads thickness. The garage slab's edge carries no court thrust and
keeps its 1" FOAMULAR 400.

The creep-relaxation argument (§11j) is **retired**: the 1/3 rule is now a graded row, on the
reading a reviewer is most likely to take.

```
edge area  3.5" x 432" = 1,512 in²;   line  46,183 − 1,601 = 44,582 lb           (§11j)
bearing    44,582 / (100 x 1,512 = 151,200)                        d/c 0.295 ✓
sustained  44,582 / (0.3333 x 100 x 1,512 = 50,395)                d/c 0.885 ✓ GOVERNS
```

The modulus input changes (1,800 → 3,700) and moves nothing: the house is taken rigid, so the
slab edge's E is printed, never read. **Sensitivity on the closure boards' E** (still 525,
estimated — A2), line = T − 2 x floor line:

| E | line | bearing | sustained |
|---|---|---|---|
| 350 (×0.67) | 32,836 | 0.217 | 0.652 |
| **525 (graded)** | 44,582 | 0.295 | **0.885** |
| 730 (ρ², ×1.39) | 55,800 | 0.369 | **1.107** |
| 788 (×1.5) | 58,555 | 0.387 | **1.162** |
| 1,050 (×2) | 69,430 | 0.459 | **1.378** |

**The sustained row goes over at E ≈ 631 psi (×1.20)** — earlier in the band than §11j's
bearing row (×2). Grading the rule made the edge more sensitive to the one estimated input, not
less; a PE reading this row should read it beside the E band. The next board up does not exist
(100 psi is the top of the FOAMULAR line); the levers are E itself, or a thickened slab edge (more bearing depth).

**Verdict (basis 8): OK on all five items**, the slab-edge sustained-load rule governing at 0.885.


### 11l. Basis 9 (2026-09-22, owner) — a stress-capped layer, and no verdict reads E

> **LP default (2026-11-24, `court_face_lp_panel.md`).** The figures below are now variant
> `court-face-brick`'s. With no veneer beam its board leaves: ΣA = 8,230.5 − 4,260 = 3,970.5 in²,
> T = 3.5 x 3,970.5 = 13,896.75 lb, line = 13,896.75 − 2 x 2,580.375 = **8,736 lb**. Global FS
> 7.3516 (the take-down's friction numerator, 102,164.0, loses W-B-BRICK's 8 psf; engine output).
> The near line bears on both struts (313 and 321 lb); its flexure (62,147 lb·in) and shear
> (1,345 lb) are line-solver output, as for brick. Winter: 0.264 (§15j, §15n).
>
> **Amendment 2026-11-25 (basement replan).** Global FS 7.3516 -> **7.3625**. Only D moved: the
> replan re-laid the basement's framed partitions inside SL-B-FLOOR's reach, and framed walls
> weigh 8 psf x axis x height. Walls re-laid (axis in x height in = 8 psf lines): W-B-SA-W/SA-N/SA-N2
> 120 x 90 + 50 x 90 + 48 x 90 -> 95.38 x 90 + 98 x 90 (600.0 + 250.0 + 240.0 -> 476.9 + 490.0);
> W-B-CS/CS3/CS2 (x 109.44) 120/46/50 -> 95.38/60.62/60 (729.6 + 279.7 + 304.0 -> 579.9 + 368.6 +
> 364.8); W-B-HALL-W 96 -> 60 (516.3 -> 322.7); W-B-BA-E 90 -> 45.37 + new W-B-CL-E 44.62
> (484.1 -> 244.0 + 240.0); new W-B-BT-N/N2/W (304.0 + 291.8 + 326.1). Net framed walls
> 73,180 -> 73,786 lb = **+606 lb**; footings, slabs and concrete walls are unchanged (54,831 /
> 43,504 / 107,640). The footings really are: `FT-B-CS` ran on 35 9/16" (to y 171) and `FT-B-CS2`
> gave up the same 35 9/16" (from y 191), so the x=18' strip keeps its 196" and its 20" gap moves north
> with `D-B-GYM`; the line stays a stub (§11m). Friction numerator 102,164.0 + 0.25 x 606 = 102,315.5; / 13,896.75 = 7.3625
> (ratio 1.5 / 7.3625 = 0.2037). The thrust T, the line and every other row are unchanged.
>
> **Amendment 2026-12-21 (one room west, open heater niche).** Global FS 7.3625 -> **7.3452**.
> Again only D moved, by framed walls at 8 psf (axis in x height in / 18 = lb). Removed:
> W-B-CW 81 x 96.8125 (435.7), W-B-CW3 39 x 109.4375 (237.1), W-B-CW2 48 x 109.4375 (291.8), all
> on y=18'-0": **-964.6 lb**. The bath's north wall is re-split, not lengthened: W-B-BT-N/-N2
> 50 + 48 at 109.4375 (304.0 + 291.8) -> W-B-BT-NW 2 x 96.8125 + W-B-BT-N 96 x 109.4375
> (10.8 + 583.7): **-1.4 lb**. W-B-HALL-W moved west at the same 60" (322.7), and nothing left the
> zone. D -966.0 lb, friction 0.25 x 966.0 = -241.5: (102,315.5 - 241.5) / 13,896.75 = 7.3452
> (ratio 0.2042). Brick variant: (102,566.5 - 241.5) / 27,315.75 = 3.7460 (was 3.7549); basis 8,
> / 46,348.0 = 2.2078 (was 2.2130). T, the line and every other row are unchanged.
>
> **Amendment 2026-12-21 (the study under the spiral).** Global FS 7.3452 -> **7.3417**. Only D
> moved: the attic guard wall W-A-GC-S (78.375 x 44) is gone, 78.375 x 44 / 18 = **-191.6 lb**,
> friction -47.9: (102,074.0 - 47.9) / 13,896.75 = 7.3417 (ratio 0.2043). Brick variant
> (102,325.0 - 47.9) / 27,315.75 = 3.7442; basis 8, / 46,348.0 = 2.2067.

Hand-worked before the engine; `tests/test_thermal_break.py` reproduces it. **Supersedes §11k
as the graded basis.** The owner's brief: a detail that does not hinge on an estimated foam
modulus.

**Why every foam swap failed.** The thrust is an imposed displacement through springs. With
`S = Σ kᵢεᵢ` and `N = H + μwL = 162,503 lb`, `T = N·S/(S + 2μw)`; at S 246.3 against 2μw 620.3,
T moves about 0.72 as fast as E. A stronger foam is a stiffer one, and a sheet publishes E as a
minimum or typical, never the maximum a displacement load needs.

**The owner's candidate — deepen W-SG-BRKBM into a soil key — worked and set aside.** The beam
already sits beside the house footings: bottom −120 3/16" (7.18' below grade −34") against
FT-B-S1..S4's −117 7/16" (6.95'), its board 4" of bedding stone from their toes. A key's passive
force P acts on the court's moving part as the boards do, so `x = (N − P)/(S + 2μw)`.

- *Rigid-plastic* (the neutral point's own idealisation), IBC Table 1806.2 lateral bearing over
  the beam's 20'-0": `P = ½ q (d₂² − 7.18²) x 20`. P ≥ N takes the house out at **d₂ = 12.65'**
  (class 4, 150 psf/ft; 12.88' at 130 pcf's N 171,579), **14.63'** on class 5 (100 psf/ft) —
  a key 5.5'-7.5' below the beam. Only bounding the band (T ≤ 52,900 at 2x E, P ≥ 43,000 lb)
  needs d₂ = 8.96', but T is still `∝ S`: E stays in the verdict.
- *Elastic* — what the 0.053" at stake actually mobilises. Terzaghi `k_h = n_h z / B`, n_h 8.10
  pci presumed: a 21.6" key (z 86-108") is 8.10 x 97/21.6 = 36.4 pci x 5,184 in² = **0.19 x 10⁶
  lb/in**; the 5.5' key 0.23 x 10⁶ (4.63 pci submerged: 0.13 x 10⁶). The boards in parallel are
  `Σ EA/t` = 2 x 141,120 + 2 x 275,730 + 1,118,250 = **1.95 x 10⁶ lb/in** at E 525. The key takes
  ~9-11% of the closure force; the house keeps ~89%, and more at 2x E.
- And the soil it pushes is the house's: its passive wedge rises under FT-B-S1..S4, 4-8" away.

Not independent of E, not independent of the presumed soil, and it adds a torsion on the veneer
beam below its bars (§25.4 hook row 0.790) and its α 0.25 fixity credit. The drywell (by
W-SG-ARCH, retired 2026-09-22) and frost do not bind. **Rejected.**

**Decision: a compliant layer with a published MAXIMUM.** 1/2" of each 2.5" closure board, and
of the beam's 2" layer, is closed-cell EPDM sponge (Hanna Rubber 4014-E: ASTM D1056 2A0/2A1,
**1.5-3.5 psi at 25%**), bonded house side; `CompliantLayer` on the `IsolationBoard`s, inherited
by the beam's layer. D1056 grades a RANGE, so the sheet gives the upper bound a displacement load
needs. Validity is kinematic — the whole run growing toward the house, no neutral point, no
shrinkage:

```
δ_max  5.5e-6 x 30 x 322.565 = 0.05322"  / (0.25 x 0.5 = 0.125")          d/c 0.426 ✓  (beam, run 319.0: 0.421)
```

So no board stress exceeds 3.5 psi, whatever E. Graded AT the cap:

```
ΣA     2 x 672 + 2 x 1,313.25 + 4,260 = 8,230.5 in²
T      3.5 x 8,230.5 = 28,806.75 lb                                 (was 46,183 at E 525)
board  3.5 / 15 (Type X, in series)                                 d/c 0.233 ✓
stem   w = 3.5 x 12 = 42 lb/in, L 96": R 2,016, M = 42 x 96²/8 = 48,384 lb-in
       flexure 48,384 / 276,299 0.175 ✓   shear 2,016 / 72,377 0.028 ✓ (§7g: 0.059)   house XPS 3.5/15 0.233 ✓
       floor line 2,016 + 3.5 x 12 x 13.4375 = 2,580.4 / 3,285       d/c 0.786 ✓ GOVERNS
line   28,806.75 − 2 x 2,580.4 = 23,646 lb
edge   bearing 23,646 / 151,200 0.156 ✓    1/3 rule 23,646 / 50,395  d/c 0.469 ✓
strut  23,646 / 1,512 = 15.64 psi / 2,040                           d/c 0.008 ✓
global FS (93,667 + 30,458) / 28,806.75 = 4.309 vs 1.5              ratio 0.348 ✓
       (19'-0" court, deck era; now 3.4586 -- §12, 2026-11-01)
far    52,214 + max(0, 28,807 − 93,667) = 52,214 / 130,534           d/c 0.400 ✓
court  28,807 − 61,446 < 0: net push 0                              d/c 0.000 ✓
```

**Across E = 350-1,050 psi, no row moves** (the engine's sensitivity note reads so). The 1/3 rule
goes 0.652 / 0.885 / 1.107 / 1.162 / 1.378 → **0.469 flat**. Two caps would not hold: a plain
2A1 spec (5 psi max) puts the floor line at 1.122, and FOAMULAR 400 at the edge reads 1.173 even
capped, so the spec stays ≤ 3.5 psi and the edge stays FOAMULAR 1000. The stripping still stands:
all five boards cast against add 54,105 lb of pour back on top of the cap (41,162 + 2 x 6,238 +
2 x 233; T 82,911, 1/3 rule 1.449, floor line 1.506, global 1.002), and **one is enough**: the
beam's alone gives T = 28,807 + 41,162 = 69,969, line 69,969 − 2 x 2,580.4 = 64,808, 1/3 rule
64,808 / 50,395 = **1.286**; one stem's 6,238 puts its own floor line at 4,946 / 3,285 = 1.506.

**Verdict (basis 9): OK on all five items**, the stems' floor line governing at 0.786, and the
estimated modulus read by nothing graded. D1056 values are new material at 23 °C; the joint
closes warm, and a delivered-lot compression-deflection test is the cheap confirmation.

### 11m. Basis 9's two ungraded cases (2026-09-23) — the near line in plan, and winter

Hand-worked first; `tests/test_thermal_break.py` reproduces it (`engineering/thermal_break_line.py`,
`thermal_break_winter.py`). **The design does not change.** Graded at §12's 17'-0" court: T =
27,315.75 lb, the stems' floor lines 2 x 2,580.375, **line = 22,155 lb** into the house footing.
The method (not the design) is from the abandoned basis-8 branch `worktree-agent-a8c14da304490f385`,
whose §11k read the near line **8.93 OVER** at 127 kip.

#### 11m.1 The near footing line, in plan

§11l takes the house rigid. It is not: `FT-B-S1..S4` is one 432" x 20" x 8" **plain** strip
(5,000 psi), loaded on its south face and handing the load to `SL-B-FLOOR` through the slab's
1.5" FOAMULAR NGX 1000 break on its north face. It is a beam in plan on an elastic foundation
(Hetényi 1946), bending about its vertical axis:

```
E_c  = 57,000 √5,000 = 4,030,509 psi (ACI 318-19 §19.2.2.1);  I = 8 x 20³/12 = 5,333.3 in⁴
EI   = 2.14960e10 lb-in²
bed  k = E t_slab / t_break = 3,700 x 3.5 / 1.5 = 8,633.3 lb/in per in   (E the published MINIMUM)
λ    = (k / 4EI)^¼ = 0.017801 /in,  1/λ = 56.18"
```

Loads at the cap (lb/in along x), each board's own stretch: footing boards 3.5 x 8 = **28.0** over
66-150" and 282-366"; the stems' wall BOTTOM reactions 2,016 / 12 = **168.0** over 102-114" and
318-330" (tops and band go to the floor line, graded apart); the beam's board 3.5 x 17.75 =
**62.125** over 108-324". Σ = 2 x 2,352 + 2 x 2,016 + 13,419 = **22,155 ✓**.

Point springs where a N-S footing chain bears concrete to concrete on the inner face AND runs
unbroken to the far line: `FT-B-W2`→`W1` and `FT-B-E1`→`E2`, at the centres of their contact
patches on the line (x 5.95" and 425.05"), `E_c A/L` =
4,030,509 x 160 / (420.093 − 16) = 1,595,874 lb/in. **No centre strut**: `FT-B-CS` stops at
y 120" and `FT-B-CS2` starts at 166" (`D-B-GYM`), so the x = 18' line is a stub. The bed and the
struts are both **compression only** — nothing is bonded across a break.

Solved exactly (transfer matrices of `EI v'''' + k v = q` on each stretch, not FE):

- First pass: both ends deflect negative — a free-ended line under a central load rotates away
  from the slab at its ends — so the end struts would PULL (−412 / −401 lb) and the bed would pull
  over 14". Both released; four passes converge with the bed off over **63.5"** (the two ends)
  and **neither strut bearing**. The line floats on the slab edge alone.
- **M_max 46,396 lb-in** at x 111.25" (under the W stem, at the beam board's west end);
  **V_max 1,405 lb** at 330" (the E stem's east edge); **v_max 0.009184"** at 147.5", so the
  break's largest stress is **3,700 x 0.009184 / 1.5 = 22.65 psi**.
- Cross-check, infinite beam (no ends): M 40,310 at 111.25" and σ_max 22.0 psi; the free end
  1.98/λ away adds 15% to M. The stem alone, P/(4λ) = 28,313 lb-in.

Plain concrete, the 8" thickness taken 2" less (§14.5.1.7 — conservative: the strip is cast on
2" of XPS, not soil):

```
flexure  φMn = 0.60 x 5√5,000 x 6 x 20²/6 = 84,853 lb-in   46,396 / 84,853   d/c 0.547 ✓  (§14.5.2.1)
shear    φVn = 0.60 x (4/3)√5,000 x 6 x 20 = 6,788 lb      1,405 / 6,788     d/c 0.207 ✓  (§14.5.5.1)
peak     the break's 1/3 rule, 33.33 psi                   22.65 / 33.33     d/c 0.680 ✓
```

The peak is 1.55x §11k's AVERAGE (22,155 / 1,512 = 14.65 psi, 0.440): the same sheet rule, read
where the stress is. Left out, each on the safe side: the line's own base friction, the passive
soil behind its ends, and the 8" `W-B-S1`/`S4` walls standing on it (a deep beam in plan).
**The cap makes the boards' E drop out** (no row moves over E 350-1,050). The break's E is the
sheet's minimum; above it the bed stiffens — x1.5: M 40,241 (0.474), σ 23.30 (0.699); x2: M
36,199 (0.427), σ 23.91 (0.717). The peak moves only as ~E^¼. Ablations the test pins:
uncapped (basis 8, line 40,497): M 58,241 **0.686**, σ 46.14 psi **1.384 OVER** — the cap was
carrying this row too; form faces with the cap: M 119,966 **1.414 OVER**; an unstated break grade
(15 psi, E ESTIMATED 35 x 15 = 525; k 1,225, and now both struts bear, 147 / 176 lb): M 99,103
**1.168**, V 1,925 0.284, σ 22.38 / 15 **1.492**, both OVER — the stated grade is load-bearing twice.

#### 11m.2 Winter — the court contracts, the joint open

δ_open = 80 °F (§11). With the joint open no board carries anything, so the cap is irrelevant
and §11l's "no neutral point, no shrinkage" reading does not reach this case. The court slides
on its bed toward its own neutral point and base friction puts the side lines in tension.

**The bound, rigid-plastic, no mobilisation length.** Cut a side line anywhere. The part south
of the cut moves NORTH in winter; its friction resists at most F_S, and its retained soil pushes
it north too — so `T ≤ F_S − H'`. Moving off the soil, the pressure relaxes toward active:
`H' = 0.9 x (40/60) x H` (IBC Table 1610.1 GM, active 40 / at rest 60 psf/ft; 0.9 because it
resists, ASCE 7-16 §2.3.1). The loop (W2, S, E2 + ARCH) is exactly the part south of the
W1|W2 and E1|E2 joints at y −132", so there the bound is exact:

```
          F (loop, μ 0.35)   H          H' = 0.6 H   T = F − H'    per line (2)
110 pcf    97,507.67         56,210.20  33,726.12    63,781.55     31,890.77
130 pcf   107,211.13         55,301.50  33,180.90    74,030.23     37,015.11   governs
```

Inside W1/E1 it holds while the friction NORTH of y −132" is ≤ 74,030 lb: the two runs are
0.35 x 2 x 10.443' x 5,974.8 plf = 43,676 lb, which leaves ~86,700 lb of normal load for what
else stands on them — the veneer beam (~4.0 kip), its brick (~4.5 kip), four balcony columns
(~4.9 kip), the balcony and porch dead + snow (20-30 kip, estimated). Held by ~2x.

**What main actually has** (counted off the resolved bars, not the schedule text):
`FT-SG-W1`/`E1` bottom-y **6 #4** (1.20 in²); the `W-SG-W1`/`E1` stems are `#6 @ 38"` verticals
only, no horizontals. W2/E2: 6 #4 + the stem's 16 #4 = 4.40 in². **At the W1|W2 and E1|E2 joints
no bar crosses at all** — each element's bars stop at their own 3" end cover (−129" / −135").
The walls are one pour per side and the footings one placement (`AN-SG-PLACEMENTS`), so the
concrete is continuous there; the steel is not.

```
side run, cracked   37,015 / (0.9 x 1.20 x 60,000 = 64,800)                          d/c 0.571 ✓
joint, plain        the footing alone, 84" x (12 − 2)" = 840 in² (§14.5.1.7):
                    37,015 / 840 = 44.07 psi vs φ5√f'c = 0.60 x 5 x 70.71 = 212.13 psi  d/c 0.208 ✓
```

The joint row reads §14.5.2.1's stress limit for a direct tension (Chapter 14 publishes no
axial-tension strength — flagged); the stem, a later placement, and the base friction's
eccentricity are not credited. 44 psi is also far under the rupture stress 7.5√f'c = 530 psi:
base restraint alone does not crack the court. **Each side is one placement, and no cold
joint is permitted at y −132"** (`AN-SG-PLACEMENTS`; owner-confirmed 2026-09-23), so the plain
section's 0.208 governs there. A joint would leave that section with nothing; lapping the
6 #4 through would read 0.571, and no bar is lapped because none is needed.

> **2026-10-11: they are lapped now.** The 0.208 is a flexural stress limit read for direct
> tension. It keeps the joint whole only while it stays uncracked, and restraint cracking
> (this very case) does not ask. FT-SG-W2/E2's 6 #4 now each carry a splice bar across both
> of their joints (`BarSpec.continues_into`, owner): a 22.06" class B lap on the W2 side,
> through both 3" covers, and 22.06" on into W1/E1 or FT-SG-S. That is 50.1" per bar, 24
> bars, +67.0 lb. The joint is graded cracked, like the run:
>
> ```
> joint, spliced   37,015 / (0.9 x 6 x 0.20 x 60,000 = 64,800)                     d/c 0.571 ✓
> ```
>
> Into FT-SG-S the splice is developed straight in a footing that is the same placement and
> carries #5 @ 9" the same way, rather than lapped bar to bar.

**Sensitivity on μ** — the one estimated input. 0.35 is IBC Table 1806.2's sliding value, a
lower bound where sliding is the question and the wrong side of this one; T grows with μ. The
run reaches 1.0 at **μ 0.531**, the joint at **μ 1.27**; at ACI 360R-92 §6.3's subgrade-drag F =
1.5 the joint reads 1.196 and the run 3.29. That end needs full slip, which 440 με x ~200" ≈
0.09" does not reach against API's 0.1-0.3" mobilisation (the branch's §11k) — the rigid-plastic
bound is an upper bound on an upper bound there.

Not graded by the engine: **E-W**, the court shrinking toward its centreline. The west half's
friction, 0.35 x (5,974.8 x 26.776' + 6,174.8 x 9.0') = 75,443 lb, crosses x 216" through the S
wall (23 bars, 4.60 in², φAsfy 248,400: **0.304** on it alone), the veneer beam and the ARCH beam.

**Dead load, not changed:** the house take-down still omits floors and roof (the branch added
15,128 + 4,450 lb); lighter is the conservative side for sliding, so it is left.

**Verdict (basis 9 + §11m): OK on all five items**, the stems' floor line still governing at
0.786; the new rows read peak edge 0.680, side run 0.571, line flexure 0.547, line shear 0.207,
winter joint 0.208.


---

### 11n. Addendum 2026-11-02 — a layer board bears only where it faces house concrete

`thermal_break_geometry.layer_boards` took W-SG-BRKBM's board at the WHOLE wall's height.
That is right only while the wall stops under the house concrete it faces; grow the beam
into a wall and the board above the `W-B-S2`/`S3` curb faces a framed wall across air and
bears on nothing, yet would carry σ_cap × its full area. The board is now clipped station by
station along the joint to the highest house concrete it faces (its facing footings, and
cast house walls within 12"), and the faced area is kept as an equivalent height.

Today nothing clips, and the record is bit-identical: the board runs −120 3/16" to
−102 7/16" (17.75" × 216"), and every station faces concrete at or above its top —
`W-B-S1`/`S4`'s full pour (top −13 7/16") over x 108–118" / 314–324", the curbs (top
−102 3/16") over 118–314".

Were the beam raised to −13 1/3" (the concrete north wall, weighed 2026-11-02, undecided):

```
curbs  196 × (−102.1875 + 120.1875) = 196 × 18.00   = 3,528 in²
pours   2 × 10 × (−13.4375 + 120.1875) = 20 × 106.75 = 2,135 in²
faced                                                 5,663 in² → 26.22" over 216"
```

Not the 18.0" that scheme assumed: the board is drawn axis to axis, so its last 10" each end
stand before `W-B-S1`/`S4`. Those strips sit inside W1/E1's own stems, behind their own
boards — a conservatism of the axis-to-axis drawing, to settle if that wall is ever built.
Without the clip the same board reads 106.85", 6× today's thrust. Pinned by
`test_thermal_break.py::test_a_raised_layer_board_stops_at_the_house_concrete`.

### 11o. Addendum 2026-11-04 — one board plane, flush on the house strips

`W-SG-BRKBM` was bedded on stone and moved 4" north so its 2" board sits flush on
FT-B-S1..S4's −4" face (`notes/sunken_garden_veneer_beam.md` §6k). FT-SG-W1/E1 run 0.685" north
to −6", so `TB-SG-W1`/`E1` are now **2"** (not 2.5") on the same −4..−6" plane; the stem boards
stay 2.5" at −4.185..−6.685". Board heights and lengths are unchanged (ΣA 7,804.5 in²), so the
capped thrust is unchanged: **T = 3.5 × 7,804.5 = 27,315.75 lb**, line 22,155 lb, and every
near-line and slab-edge row reads as before.

| row (capped, basis 9) | before | now |
|---|---|---|
| court run off the footing/beam plane | 322.565" / 319.0" | **323.0"** (328.0 − 5.0) |
| compliant strain, footing + beam boards | 0.053223 / 0.052635 | **5.5e-6 × 30 × 323.0 = 0.053295** (0.426) |
| board strain, footing boards | 3.5/525 × 2.5 = 0.016667 / 0.071429 | **× 2.0 = 0.013333 / 0.057143** (0.233) |
| global sliding FS | 3.4586 | **3.4588** — D +16.7 lb, the 3.375" longer brick at 8 psf |

Uncapped (basis 8, the ablation): S = 2 × 525 × 672/2.0 × 1.65e-4 + 2 × 275,782.5 × 2.758e-5 +
1,006,425 × 1.65e-4 = **239.484 lb/in**; μw = 97,508 / 323.0 = 301.882; x = (56,210 + 97,508) /
(239.484 + 603.764) = **182.29"**; T = **43,656.2 lb**; a footing board's closure 0.030078" (σ
7.896 psi), the stem's 0.0050277" (σ 1.0558 psi, floor line 778.4 lb); line 42,099.5 lb
(sustained 0.835, OVER only past ×1.5 as before). The near-line rows uncapped are the line
solver's (62,320 lb·in, 0.734). **Independent cross-check (review, 2026-11-04):** a separate
finite-element solve of §11m.1's beam (Hermite elements at 1/4", the same EI, k and
compression-only bed and end struts) on these loads — footing boards 7.896 x 8 = 63.17 lb/in,
stem bottoms 608.1 / 12 = 50.68 lb/in, the beam's board 7.896 x 17.75 = 140.15 lb/in, Σ 42,100
— reads M 62,515 lb·in, V 1,534 lb, σ 46.21 psi, neither strut bearing: within 0.3% of the
solver's 62,320 / 1,529.6 / 46.17. The same script on basis 9 reads 46,966 / 1,409 / 22.75
against §11m.1's 46,396 / 1,405 / 22.65 (its moment from finite-differenced curvature).

**Two engine defects the flush board found.** (1) `facing_footings` tested the gap as `0 ≤ gap`;
a board flush on the strip is a few nanometres either side of zero after the metre-to-inch
round trip, so it read the strips as unfaced and took `FT-B-CS`'s end, 4" behind, as the line —
near-line flexure fell to zero. A 1e-6" flush tolerance fixes it. (2) `take_down` counts every
wall whose axis lies within 12" of the house slab as house dead load; the beam's axis is −11"
now, so it booked the court's own 3,994 lb as house weight. The court structure is excluded.

**One plane, drawn twice.** Where the beam runs into the toes (x 108..150" and 282..324") its
board and TB-SG-W1/E1 are the same 2" plane, so 2 x 42" x 8" (672 in²) is counted in both:
ΣA over-states T by 3.5 x 672 = 2,352 lb (the safe side) and the take-off orders that XPS twice.
Not corrected here; `solids3d_overlaps.json` records it (thermal_break|wall).

### 11p. Addendum 2026-11-05 — the house strips are 25" wide

IRC Table R403.1(1) put every house strip at 25" (`params/foundations.py`): FT-B-S1..S4 are
25" x 15", south face still on −4", and the rest are 25" x 10". The boards, ΣA and T are
unchanged (27,315.75 lb capped, line 22,155 lb). Three inputs move.

**D.** Footings 32,773 → 54,831 lb. Solve the old weight for the lengths:
32,773 x 1728 / (20 x 150) = 18,877 = 8 x 236 + 10 x 196 + 8R, where 236" is S1/S4/S1W/S4E at
8", 196" is S2/S3 at 10" and R is every other strip. That gives R = 1,878.6". The new weight
is 25 x 150 / 1728 x (15 x 432 + 10 x 1,878.6) = 54,831 lb, exact. The slab loses
3,141 lb, roughly the 5" band cut out of 3.5" concrete along 192.6 ft of strip (3,510 lb)
less the corner and tee laps. D = 267,687 + 22,058 − 3,141 = **286,605 lb**.

**Depth.** The shallowest facing strip bottom drops 8" → 15", so the far wall's soil is
6.953' + 7/12' = **7.536'**: at rest 0.5 x 60 x 7.536² = 1,703.9 plf.

| row | before | now |
|---|---|---|
| global sliding FS, capped | 3.4588 | (0.25 x 286,605 + 1,703.9 x 19) / 27,315.75 = **3.8083** |
| global sliding FS, basis 8 | 2.1642 | 104,026 / 43,656.2 = **2.3829** |
| far-wall soil bearing | 52,214 / 130,534 | 1,703.9 x 36 = **61,342** / 0.5 x 150 x 7.536² x 36 = **153,355** (0.400) |
| near-line flexure capacity | 84,853 | 0.60 x 5√5000 x 13 x 25²/6 = **287,262** lb·in |
| near-line shear capacity | 6,788 | 0.60 x 4/3 √5000 x 13 x 25 = **18,385** lb |
| near-line EI | — | 57,000√5000 x 15 x 25³/12 = 7.872e10 lb·in² |

**The near line, cross-checked.** A separate dense FE solve (numpy, 1/2" elements,
consistent Winkler bed and load, its own compression-only loop) on the engine's own loads, bed
and struts reads:

| case | engine M / peak | independent | ratio |
|---|---|---|---|
| capped | 72,809 lb·in / 0.009138" (22.540 psi) | 72,814 / 0.009138" | 0.253 / 0.676 |
| uncapped (basis 8, TB-SG-W1) | 116,276 / 46.584 psi | (solved on the stem board's loads: 181,410 vs 181,414) | 0.405 / 1.398 |
| unstated slab grade, capped | 239,446 / 20.063 psi | 239,423 / 20.063 psi, struts 1,597 / 1,640 lb | 0.834 / 1.338 |

The stiffer beam takes more moment and spreads the bed. The governing row,
peak sustained load, eases from 0.680 to 0.676. The unstated-grade fallback is still OVER, now
on bearing rather than flexure.

### 11q. Addendum 2026-11-05 — W-B-E1/E2 are a 10" pour

`BASEMENT_10` replaces the 12" east wall (`east_breast_bearing.md` amendment). Outer face still
x = 432"; the inside face moves 420" → 422". Boards, ΣA, T (27,315.75 lb) and the line load
are unchanged. Two inputs move, both from the east wall.

**D.** E1/E2 core is a trapezoid, 216" outside and 204" (was) / 206" (now) inside, x 12" / 10":
2,520 → 2,110 in² each, so −820 in² x 96" x 150 / 1728 = **−6,833.3 lb**. The strip is centred
on the wall band, so it moves 1.03" east and the slab, cast to its inside face, gains
1.03" x 386" x 3.5" x 150 / 1728 = **+120.7 lb**. §11p's 286,605 reads 286,781 on today's 12"
model (+176 lb of other drift, inside the tests' tolerance); D = 286,781 − 6,833 + 121 =
**280,067 lb**. The at-rest term is unchanged (1,703.9 plf x 19' = 32,375).

| row | §11p | now |
|---|---|---|
| global sliding FS, capped | 3.8083 | (0.25 x 280,067 + 32,375.0) / 27,315.75 = **3.7485** (d/c 0.4002) |
| global sliding FS, basis 8 | 2.3829 | 102,391.7 / 43,656.2 = **2.3454** (d/c 0.6395) |

2026-11-08: the furred tub ends (W-S-SBF, the chase wall 4 1/2" east, the floor-truss blocks)
add 203.6 lb of house D, 280,270.6 lb: the shared numerator is 0.25 x 280,270.6 + 32,375.0 =
102,442.6, so FS capped 102,442.6 / 27,315.75 = **3.7503** (d/c 0.4000) and basis 8
102,442.6 / 43,656.2 = **2.3466** (d/c 0.6392). T and the at-rest term are unchanged.
2026-11-28: W-S-SBF is gone (suite tub option R) and the 2 1/2" W-S-STE stands in; the
house D above is not re-totalled for it.

2026-11-10: the double eave plate and the walls under the raised roof add about 207 lb of house
D: numerator 102,494.3, FS capped **3.7522** (d/c 0.3998), basis 8 **2.3478** (d/c 0.6389).

2026-11-11: the take-down stops weighing wood slabs as 150 pcf concrete (a `platform`, or a slab
whose STRUCTURE layer is framed). SL-M-TUBDK's plywood cap (-487.9 lb) and SL-S-KNEE-CAP's oak
tread (-23.2 lb) leave D, and SL-A-HP1-PLATFORM (the attic air handler's, +497.6 lb as
concrete) never enters. W-S-CLN-S now runs to the ceiling: +20.75" x ~46" at 8 psf = +53.5 lb.

    D = (102,494.3 - 32,375.0) / 0.25          = 280,477.2
      - 487.9 - 23.2 + 53.5                    = 280,019.6
    numerator 0.25 x 280,019.6 + 32,375.0      = 102,379.9
    FS capped 102,379.9 / 27,315.75            = **3.7480** (d/c 0.4002; engine 3.748008)
    basis 8   102,379.9 / 43,656.2             = **2.3451** (d/c 0.6396; engine 2.345135)

**The near line.** The E footing is the strut at the line's east end; its station is the middle
of its overlap with the line, (413.97 + 432) / 2 = **422.98"** (was (412.94 + 432) / 2 = 422.47").
Strut k = 4.0305e6 x 250 / 394 = 2.5576e6 lb/in, unchanged. Stiff-bed rows do not see it
(0.01% at the cap). Unstated slab grade, capped: the dense FE solve of §11p on the engine's
loads, bed and struts reads M **238,954.5** lb·in (engine 238,953.9; 0.832 of 287,262),
struts 1,596 / 1,618 lb, peak 20.068 psi (1.338 of 15).

#### 11q.1 Addendum 2026-12-27: the corner strips are 10" deep

FT-B-S1W and FT-B-S4E (x 0..56", 376..432") do not face the court's footing. They drop the court
strips' 15" depth and south face at -4" and become ordinary perimeter strips: 25" x 10", y -8..17",
their drain tile level with the rest of the perimeter so it reaches the sump. Boards, area and T
are unchanged.

**D.** Strips -2 x 56 x 25 x 5 x 150 / 1728 = -1,215.3 lb; the slab, cast to their inside face,
gains 305.2 in² x 3.5 x 150 / 1728 = +92.7 lb. Net **-1,122.6 lb** (model -1,122.5), so
-280.6 lb of friction at mu 0.25. The at-rest depth already read the shallowest strip.

| house global sliding FS | before | now |
|---|---|---|
| LP court face | 7.3417 | 101,745.5 / 13,896.75 = **7.3215** |
| brick face, capped | 3.7442 | 101,996.5 / 27,315.75 = **3.7340** |
| brick face, basis 8 | 2.2067 | 101,996.5 / 46,348.0 = **2.2007** |

**Amendment 2026-12-28 (battery closet variant-only).** `W-B-ESS-W`/`-S`, about 9' of 8'-0" wall at
8 psf, leave the house as drawn: D -583.7 lb, friction -145.9. LP 7.3215 -> **7.3110**, brick 3.7340 ->
**3.7286**, basis 8 2.2007 -> **2.1975**. The same in variant `solar-battery` since 2026-12-30, when
the closet went from it too. `W-B-STR`'s added board (about 90 lb) is inside the 8 psf booked for that wall.

**The near line.** The corner strips are no longer flush with S1..S4, so the line is counted over
x 56..376" only (320", 25" x 15") and no end chain is a strut. That is the safe reading: the
corner pours still touch it. Every load falls inside 66..366". Same section, capacities and bed as
§11p. Independent FE (numpy, consistent bed, 1/2" elements) on the engine's loads and bed:

| case | M, lb·in | independent M | V, lb | peak on the slab edge |
|---|---|---|---|---|
| LP | 47,252 (was 62,147) | 47,253 | 1,107 (1,345) | 12.54 psi of 33.33 (7.67) |
| brick, capped | 50,354 (72,809) | 50,359 | 1,670 (1,694) | 21.63 psi (22.54) |
| brick, basis 8 | 95,017 (123,445) | 95,019 | 2,295 (2,317) | 48.23 psi, OVER as before (49.46) |
| brick, slab grade unstated | 64,415 (238,954) | 64,416 | 2,007 | 20.59 psi of 15, OVER as before (20.07) |

The FE's peaks agree to all printed figures. The LP peak rises because the line now ends at 56",
close to the side wall's load at 66..150"; it is 0.376 of the limit. The average slab-edge rows
still spread the load over 432"; over the line's own 320" LP reads 7.8 psi and brick 19.8, both
under the peak row, which governs.

## 12. The court narrowed to 17'-0" clear (2026-09-22)

The side walls came 1'-0" in each so both decks span wall to wall (DESIGN-LOG.md, "Sunken
garden court"). **Every width-driven number above that reads 20'-0" (axis) or 19'-0" (clear)
is now 18'-0" / 17'-0"**; the side walls, the stem, the strip and the at-rest thrust per foot
are untouched. The record at the model's geometry, reproduced:

```
thrust per foot (at-rest + apron surcharge, §4c)          = 3,122.79 plf, each wall
weight per foot (stem + strip + heel soil, §4)            = 5,427.5 plf,  each wall
resultant   = the south wall alone, its E-W pair cancels  = 3,122.79 × 18.0'  = 56,210 lb
friction    = μ Σ W L = 0.35 × 5,427.5 × (16.333 × 2 + 18.0)           = 96,248 lb
FS          = 96,248 / 56,210                                           = 1.712
                                                         vs 1.50  →  d/c 0.876
```

**The narrower court is safer, for the reason §4 gives**: the resultant IS the south wall's
width, so taking 2'-0" off it removes 6,246 lb of demand while the base it loses is 2'-0" of
one strip (3,799 lb of friction). FS 1.59 → 1.71.

**The structural floor on court LENGTH moves with it** (never quote it, re-derive it):
`run = 56,210 × 1.50 / (0.35 × 5,427.5) = 44.39'` with `run = 2(L − 9.6667) + 18`, so
**L ≥ 22'-10"** against the court's 26'-0".

The strut (`W-SG-ARCH`, now 18'-0" clear) reads 40,800 lb factored against 116,300 lb, d/c
0.351, and the corner shear 0.408; both follow the same arithmetic as §8 on the shorter
member and the smaller south-wall share.

**§11l's figures are the 19'-0" court's.** Re-worked at 17'-0" by §11l's own lines: board area
7,804.5 in² (the beam board is 216" now), T 27,315.75 lb, floor line 22,155 lb, the house wall
capacity ×118/106 (W-B-S1/-S4 are longer panels), global FS 4.448 on 70,634 lb of court
friction; uncapped x 184.89", T 42,124.6 lb, the beam's lock-in 37,046 lb. The unstated-grade
slab edge now reads OK capped (0.977) and still OVER uncapped (1.788).
`tests/test_thermal_break.py` carries these.

**D after the ridge walls stopped at the beam soffit (2026-09-23).** W-A-C1/C1B/C2/C2M/C2B no
longer rake through the ridge beam; they top out flat at its soffit, 123" → 107". The take-down
counts framed walls at 8 psf over axis x height, so D loses 432" x 16" / 144 x 8 = 384 lb:

```
D          = 375,794 − 384                                        = 375,410 lb
friction   = 0.25 × 375,410                                       =  93,852.6
net at rest (unchanged)                                           =  27,557.2
global FS, capped   = 121,409.8 / 27,315.75                       = 4.4447   ratio 0.3375
global FS, uncapped = 121,409.8 / 42,074.2                        = 2.8856   ratio 0.5198
```

Later the same day `FT-B-CS`/`-CS2` grew to `W-B-CS3`'s jamb packs, 15 7/16" + 10 9/16" = 26" of
20" x 8" strip: + 26 x 160 / 1,728 x 150 = 361.1 lb.

```
D = 375,771.1;  friction 93,942.8;  capped 121,500.0 / 27,315.75 = 4.4480  ratio 0.3372
                                    uncapped 121,500.0 / 42,074.2 = 2.8878  ratio 0.5194
```

2026-09-24: the stair well walls. `W-M-WELL` is new, 59.25" x 107.0" at 8 psf = 352.3 lb, and
`W-B-WELL` now runs up to the main floor, top −12.625" → +0.986", + 66" x 13.61" at 8 psf = 49.9 lb.

```
D = 376,173.7;  friction 94,043.4;  capped 121,600.6 / 27,315.75 = 4.4517  ratio 0.3370
                                    uncapped 121,600.6 / 42,074.2 = 2.8902  ratio 0.5190
```

2026-10-31: the take-down stops counting concrete twice (decision #107). `SL-B-FLOOR` stopped
at its flush strip footings (−67.7 ft³ x 150 = −10,155 lb) and `SL-M-DECK` at `W-M-E1`'s
band body (−24.2 ft³, −3,630 lb): slabs 131,579 → 117,787. `W-B-S2-FR`/`-S3-FR` stop at
their plate under `W-M-S1`/`-S2`'s band, 13.44" x 195" x 8 psf = −146 lb. As read by the
engine (which already sat 141 lb under the 376,173.7 above):

```
D = 362,095.0;  friction 90,523.7;  capped 118,080.9 / 27,315.75 = 4.3228  ratio 0.3470
                                    uncapped 118,080.9 / 42,074.2 = 2.8065  ratio 0.5345
```

2026-11-01: `FT-B-S2`/`S3` go 8" → 10" deep (R403.1.1 P ≤ T): 2 × 20" × 2" × 98" = 7,840 in³
at 150 pcf = +680.6 lb of footings. The far wall's at-rest depth stays 6.953' (grade to the
near line's SHALLOWEST bottom, −117 7/16"); the 2" step is S2/S3's alone and the far wall is
not 2" deeper for it.

```
D = 362,775.6;  friction 90,693.9;  capped 118,251.1 / 27,315.75 = 4.3290  ratio 0.3465
                                    uncapped 118,251.1 / 42,074.2 = 2.8105  ratio 0.5337
```

2026-11-01, later: `SL-M-DECK`'s cover goes 4 3/8" → 4 3/16" (decision #111), so the deck is
14 3/16". The slab inside the take-down was 74,391 − 3,630 = 70,761 lb at 14 3/8":
70,761 × 0.1875 / 14.375 = **−923.0 lb**, giving 361,852.6. The engine reads 361,672.6. The
other 180 lb comes from the same day's other edits; this change accounts only for the 923.0.
The thrust and the at-rest term are unchanged.

```
D = 361,672.6;  friction 90,418.1;  capped 117,975.3 / 27,315.75 = 4.3189  ratio 0.3473
                                    uncapped 117,975.3 / 42,074.2 = 2.8040  ratio 0.5350
```

2026-11-01, later (decision #112): `SL-M-DECK` becomes floor trusses and the three 12" pours
`W-B-CS2`/`CN2`/`CN` become framed 2x6 walls. D falls **94,002.0 lb**: deck solid
−69,829.1 (56,700 in² x 14.1875" at 150 pcf); pours −16,262.5 − 4,537.5 − 5,000.0 = −25,800.0
(1,951.5 / 544.5 / 600 in² x 96"); same axes framed +1,037.4 + 275.9 + 304.0 = +1,617.3
(8 psf x 109.4375"); W-B-CE +9.8. The thrust and the at-rest term are unchanged. The sliding
ratio is the house global row's re-pin: capped (0.25 x 267,670.6 + 27,557.2) / 27,315.75
= 94,474.8 / 27,315.75 = **3.4586**, ratio 0.4337; uncapped 94,474.8 / 42,074.2 = **2.2454**,
ratio 0.6680. Earlier figures above and §11l's printed 4.309 are deck-era history.

```
D = 267,670.6;  friction 66,917.6;  capped 94,474.8 / 27,315.75 = 3.4586  ratio 0.4337
                                    uncapped 94,474.8 / 42,074.2 = 2.2454  ratio 0.6680
```

### 12a. FT-SG-S's toe grows 1'-4" (2026-09-22) — the south strip row

The owner squared the planted field (11'-0" x 11'-0") by paving its shaded south 16" with
footing top. **FT-SG-S alone** goes 7'-0" → **8'-4"**: toe 3'-0" → **4'-4"**, heel held at
3'-0", outboard edge unmoved (offset +8" into the court). W-SG-W2/E2 keep 7'-0", so every
7'-0" figure above stands for them; this is the south wall's row beside them. Same case as
§4d (at-rest 60, 110 pcf, apron surcharge): `P = 3,122.79 plf`, `M_ot = 10,638.1 ft-lb/ft`.

```
W_stem   = 1.0 × 9.1198 × 150                     = 1,368.0 plf   unchanged
W_ftg    = 8.3333 × 1.0 × 150                     = 1,250.0 plf   (7'-0": 1,050.0)
W_heel   = 3.0 × 9.1198 × 110                     = 3,009.5 plf   unchanged — heel held
W                                                 = 5,627.5 plf

M_r      = 1,250.0 × 4.1667 + 1,368.0 × 4.8333 + 3,009.5 × 6.8333
         = 5,208.3 + 6,611.8 + 20,565.1           = 32,385.3 ft-lb/ft
FS_ot    = 32,385.3 / 10,638.1                    = 3.044      d/c 0.493  (was 0.638)
x̄        = (32,385.3 − 10,638.1)/5,627.5          = 3.8645 ft
e        = 4.1667 − 3.8645                        = 0.3022 ft  kern 1.3889  d/c 0.218 (0.729)
q_max    = 675.30 × (1 + 0.21759)                 = 822.2 psf  /3,000       d/c 0.274 (0.447)
```

The resultant walks 16" toward centre because the toe adds concrete at the far end of the
base, where the kern also grows. **Toe flexure is the row that pays** (§7a/§7b steps):

```
q_toe 822.2   q_heel 528.4   slope 35.266 psf/ft   q at the stem face (4.333') 669.4
toe M = 669.4 × 4.333²/2 + ½(822.2 − 669.4) × 4.333 × (2/3 × 4.333)
      = 6,285.1 + 956.5                          = 7,241.7 ft-lb/ft
Mu    = 1.6 × 7,241.7                            = 11,587 ft-lb/ft
#5 @ 12" (§7e, 11,865)                                        d/c 0.977   — too thin a margin
#5 @ 9":  As 0.4133, a 0.4863, φMn = 0.9 × 0.4133 × 60,000 × (8.688 − 0.243)/12
                                                 = 15,707 ft-lb/ft   d/c 0.738  ✓
shear at d (cut 3.609'): q 695.0, Vu = 1.6 × ½(822.2 + 695.0) × 3.609 = 4,381 / 11,057  0.396
```

> The shear line is superseded: §15n's longer heel moves the demand to 4,208 and §7g the strength to
> 7,000 lb/ft, 0.60.

`#5 @ 9"` bottom-x on FT-SG-S only: the same bar on the pour, toe back at the court's ~0.7.
Heel flexure (0.70) is the soil column alone and does not move. **System sliding**:

```
capacity = 0.35 × (5,427.5 × 2 × 16.333 + 5,627.5 × 18.0) = 97,507.5 lb
FS       = 97,507.5 / 56,210.2                            = 1.735   d/c 0.865  (was 0.876)
length floor: 2(L − 9.6667) × 5,427.5 = 1.5 × 56,210.2/0.35 − 5,627.5 × 18
                                                   →  L ≥ 22'-6 3/8"  (was 22'-10")
no stone (§5, μ 0.25): 0.25 × 278,593 / 56,210.2         = 1.24  ✗   (was 1.22)
§5a south shortfall: 56,210.2 − 0.35 × 5,627.5 × 18.0     = 20,757 lb (was 22,017; still governs
                     over W2/E2's 19,979), Vu = 1.6 × 20,757 = 33,211 lb vs 86,322  d/c 0.38
```

§11 reads the same friction, so two of its figures move (the capped basis-9 rows do not):

```
court friction at 130 pcf = 0.35 × (5,974.8 × 32.667 + 6,174.8 × 18.0) / 1.5  = 71,474 lb (70,634)
uncapped spring: μΣwL 97,508 over 322.565" (μw 302.29)
  x = (97,508 + 56,210) / (227.84 + 604.58) = 184.66"  T = 227.84 × 184.66 = 42,074 lb (42,125)
  line = 42,074.2 − 2 × 788.5 = 40,497 lb; unstated-grade slab edge 40,497 / 22,680 = 1.786 OVER
```

### 12b. FT-SG-S owns the south corners (2026-10-10)

**What was wrong.** Each strip stopped at its wall's axis node. FT-SG-W2 ran to y −27.333,
FT-SG-S from x 9.000, so the outer corner square — x 5.5..9.0 × y −27.333..−30.833, heel under
heel, 3.5' × 3.5' — had **no footing**, and the outer 6" x 6" of the wall corner stood on
stone. Meanwhile the two toe zones overlapped (x 9.0..12.5 × y −27.333..−22.5, 16.92 sf a
corner), billed twice and laid with one mat. The east corner is the mirror.

**What is built now.** FT-SG-S runs out to out of the side strips, x 5.5..30.5 (25'-0"), and is
the footing under W-SG-S and under the south 4'-10" of W2/E2; FT-SG-W2/E2 stop on its toe
line, y −22.5 (`Footing.end_extension`/`start_extension`, derived from the two strips' reach).
One placement, as before.

**Its E-W steel is #5 @ 12" bottom, out to out, and #5 @ 12" top over the two heels only**
(was #4 @ 18" bottom, distribution). Under W2/E2's south 4'-10" those bars ARE the walls' toe
and heel steel, so they are checked as §7 checks W2/E2's own transverse mat, on the inner
layer's d (they sit under/over the N-S #5):

```
d (inner layer)  12 − 3 − 0.625 − 0.625/2                    = 8.0625 in   (§7e: 8.6875)
#5 @ 12":  a 0.3647, φMn = 0.9 × 0.31 × 60,000 × (8.0625 − 0.1824)/12 = 10,993 ft-lb/ft
toe  (§12a's W2/E2 0.72 at 11,865)   0.72 × 11,865 / 10,993            d/c 0.78
heel (§7c's 0.70 at 11,865)          0.70 × 11,865 / 10,993            d/c 0.76
```

Both are one-way cantilever bounds for a zone that is supported on two edges (the W2 stem and
the S stem), so they are conservative.

**Where each layer stops (2026-10-11).** The bars are laid straight; x is from the west
edge of FT-SG-S, and the east side is the mirror:

```
outer edge 5.5', 3" cover → bars start 5.75'; W2 back face 8.5', court face 9.5'
ℓd #5, straight, ψt 1.0 (8.7" of concrete below), ψe 1.0 (galvanized)
        60,000 / (25 × 70.711) × 0.625                          = 21.2 in
top (heel)    BarSpec.zone 6'-6" = 84 − 2 × 3 cover, the side strips' own heel bar
              back face → bar start  (8.5 − 5.75) × 12            = 33 in ≥ 21.2 ✓
              court face → bar end   (5.75 + 6.5 − 9.5) × 12      = 33 in ≥ 21.2 ✓
bottom (toe)  out to out, 24.5' — court face → west end 45 in ≥ 21.2 ✓; continuous east
```

The top layer stops 2'-9" past the court face because the court's middle has no top tension.
The footing bears up under the stone and field and spans nothing, and the one E-W tension
the court sees (§11m.2, winter contraction) crosses at W-SG-S's horizontals, 0.304 on those
alone. The bottom layer runs through. That makes it one bar line, ties the two corner zones
into one 25' footing against differential settlement, and is distribution steel at +59 lb
over #4 @ 18" for that middle 11'. No hooks on either layer: each develops straight.

Steel: FT-SG-S 441.3 → 842.2 lb, W2/E2 250.9 → 206.8 each, net +312.7 lb. It was 976.6 lb
(+447.1) for one day, with the top layer wall to wall and hooked
(`rebar_backout.md`, addenda 2026-10-10 and 2026-10-11).

**Sliding: the engine does not credit it, and that is conservative.** `retaining_system` sums
each wall as a unit section × its axis length, so a footing extension moves nothing and the
record stays at **FS 1.735**. The reserve it leaves out, per corner:

```
concrete   12.25 sf × 1.0 × 150                              =  1,837.5 lb
soil       (12.25 − 0.25 stem) × 9.1198 × 110                 = 12,038.1 lb
stem bit   0.25 × 9.1198 × 150                                =    342.0 lb
                                                                14,217.6 lb
less the toe overlap the unit sections count twice: 3.0 × 4.333 × 150 = 1,950.0 lb
net per corner                                                  12,267.6 lb
both corners × μ 0.35                                            8,587.3 lb
FS (not graded)  (97,507.5 + 8,587.3) / 56,210.2                = 1.89    (graded 1.735)
no stone, μ 0.25 (0.25 × (278,593 + 24,535)) / 56,210.2          = 1.35    (graded 1.24)
```

The no-stone row is still short of 1.50 (§5 stands): the bed is still the margin. What changed
is that the corner squares are real concrete now, not a gap the free body happened to ignore.

## 13. Staged backfill — the court is a structure while it is being filled (2026-10-11)

> **Historical: superseded by §15e and §15h.** Every FS in this section (1.58 under the H/2
> rule, 1.31 one side empty, the table below) was worked on the old unit section: the south
> wall's thrust on its 18' axis length rather than the body's 25' projected width (§15a), with
> mu 0.35 on the stone. It is kept as the record of how the backfill rule was chosen. The
> graded value was **1.529** on the specified mu 0.43 (§15h). Since 2026-11-24 the rule is 3'-0"
> and FT-SG-S's heel is 6" longer: **1.787** (§15e, §15n).

§4's FS 1.735 is the completed court: all three retained sides full, the heel soil on all
three footings. While it is being backfilled, neither half of that is true. A review screened
E2 and S full with W2 empty at FS ≈ 1.06. The owner's brief for the answer is that it must be
safe at a hand-wavy level, "half in on one side, then the other", because a crew will not
follow a lift schedule to the inch.

**Method.** This is §4's rigid-body sum. It takes the same members and directions from the
engine (`retaining_system._members`, 110 pcf, at-rest 60 psf/ft, μ 0.35 on the bed), with
each retained side at fill fraction f of its H = 10.12':

```
thrust      ½ × 60 × (H f)²            earth only — the raised apron (§4c) comes later
weight      stem + footing whole; heel soil 3' × max(0, H f − 1') × 110
```

**What else slides with the U.** W1+W2 and E1+E2 are each one pour, now spliced through the
joint (§11m.2), with BRKBM between their north ends. W1/E1 cannot take backfill until the
porch beams brace their tops (IRC R404.1.7 — they are designed braced, #6 @ 38"), so during
the court's backfill they stand EMPTY and add weight only:

```
2 × 10.443' × (stem 1,368.0 + footing 1,050.0 = 2,418.0 plf) × 0.35     = 17,676 lb
```

Dragging W1 sideways with W2 is a shear across the W1|W2 section: the 84" x 12" footing plus
the 12" stem, about 2,300 in² of one placement. The 10.8 kip asked of it is negligible.
BRKBM and the corner squares (§12b) are not credited.

**Results** (grid of twelfths of H on each of W2, S, E2; worst stage under each rule):

| rule: no side more than … above another | loop alone | + W1/E1 empty |
|---|---|---|
| H/4, 2'-6" | 1.56 | 1.86 |
| H/3, 3'-4" | 1.47 | 1.76 |
| **H/2, 5'-0" — "half one side, then the other"** | 1.31 | **1.58** |
| anything (one side empty, two full) | 1.08 | 1.31 |

At 130 pcf the half rule reads 1.70; 110 governs, as in §4. On the site's own soil (μ 0.25,
no bed) the half rule would be ~1.13. That is §5 again: the bed is the margin, at every stage.

**The rule on the drawing (`AN-SG-BACKFILL`).**

- W2, S and E2 go up together, and no one of them stands more than half its height (5'-0")
  above another.
- W1/E1 are not backfilled until braced.
- Nothing is backfilled before the strut and footings have cured.

That is safe at **1.58**. One side left empty while the others are full is 1.31: it does not
slide, but it is not a design state, and the rule forbids it in words a crew can carry. No
temporary bracing is needed. Bracing W2 to E2 across the court would add nothing in any
case: the U already slides as one body, and a brace adds no friction.

`test_retaining_court.test_staged_backfill_holds_at_half_a_wall_of_difference` reproduces
the three key rows from the engine's members.

## 14. Five sill anchors on each house wall (2026-11-02)

The wall-top restraint (Minn. R. 1309.0404, `main_floor_truss_basis.md` §4) puts footnote-f
blocking stations on `W-B-S1` (36", 84") and `W-B-S4` (350", 398"), and `joints/sills` adds a
MASA at each station with no anchor within 8". Each wall keeps its three pitch anchors (S1 at
6/59/112", S4 at 320/373/426"), so each stem's floor line has five:

```
capacity  5 x MASA F2 1,095 = 5,475 lb (ESR-2555 Table 1, as §11l)
basis 9   2,580.4 / 5,475                                           d/c 0.471 ✓ (was 0.786)
basis 8   788.5 / 5,475                                             d/c 0.144 ✓ (was 0.240)
```

The corner anchor on the cross wall's sill is not counted: it takes this
load along its own plate, not at F2. With the floor line at 0.471 the stems' governing row is
§11m's slab-edge peak sustained load, 0.680. Every verdict above is unchanged.

## 11r. The court-to-house joint (2026-11-22, decision 29)

No structural member crosses the break. The veneer's ties and the boards' compliance do, and the
joint has to take the court's movement. The 3.5 psi cap holds only while the 1/2" EPDM stays
inside 25% (0.125"). A conservative bound on movement toward the house:

```
thermal closure, the whole run        5.5e-6 x 30 x 323.0               = 0.0533"
sliding: friction mobilised at 110    78,174 / 122,776                  = 0.637
         x the motion at which a presumptive allowable is mobilised
         (soil.MOTION_AT_ALLOWABLE_BAND_IN, 0.25-1.0")   0.159" .. 0.637"
bound (band top)                      0.0533 + 0.637                    = 0.690"
capacity, as drawn                    0.25 x 0.5                        = 0.125"   (0.072" left after thermal)
```

The foam board's own squeeze at the cap (up to 10% x 3.5/15 x 2.5" = 0.058" off its C578 rating)
would add room. No published modulus bounds it from below, so it is not credited. Slot
tolerance and the veneer ties' travel are not stated on the model yet: the ties come from the
veneer lane. Even at the band's low end, 0.212" against 0.125", the joint as drawn does not take
the bound. **Gate G8.**

## 15. The case set on one body (2026-11-22, decisions 1-3)

Supersedes §4 and §13's arithmetic. Hand-worked from the solids (`haus build` geometry). The
engine (`retaining_system_body/_cases/_rows/_staged`) is pinned against it.

### 15a. The body on the footing plane (110 pcf, mu 0.35 on the stone, class 3)

The body that moves is the cast loop: placements 1-2, every footing and stem, the strut, and
W1/E1, which are spliced to W2/E2 (`continues_into`) and have their own thrusts carried by their
braces. The retained soil on the three retaining heels moves with it, corner squares included.
W1/E1's heel soil is not credited.

```
footings  W1/E1 7 x 10.5, W2/E2 7 x 11.5, S 8.333 x 25 (out to out), x 1' x 150     77,450
strut     18' less 2 x 3.5' inside the side footings, 11 x 1 x 1 x 150             1,650
stems     27.276' per side line + 17.0' between = 71.552 sf x 9.1198 x 150       97,882
heel soil 2 x 3 x 16.833 + 3 x 25 = 176 sf x 9.1198 x 110                        176,559
drain col 53.77 sf x (−48" − −109.4375" = 5.1198') x (100 − 110)                  −2,753
W                                                                                350,788
mu W      0.35 x 350,788                                                         122,776
```

**The south face is 25'-0", not 18'-0".** The soil pushes on every soil face of the body. FT-SG-S
and its corner squares run out to out, so the net north push acts on the body's projected
width. Favourable at-rest pressure on the side heels' north ends is not credited. The old unit
section (18' of thrust against the S wall's axis) understated the demand by 7' of face. That is
why 1.735 falls even with the new credits.

```
thrust   ½ x 60 x 10.1198² = 3,072.31 + apron 54.63 (§4e) = 3,126.94 plf x 25.00'  = 78,174 lb
         (W2 3,126.94 vs E2 3,122.79 over 19.83' each: 82 lb east-west, negligible)
dry FS   122,776 / 78,174                                                       = 1.571
no stone (mu 0.25)  0.25/0.35 x 1.571                                           = 1.12
```

### 15b. Water

K0 = 60/110 = 0.5455. Below water the soil thrust is K0 γ' with γ' = 130 − 62.4 = 67.6 (the
band's top, the largest). Weights below water are γ − 62.4 (the smallest).

```
perched H/2: water 5.06' over the footing top (−48.72"), bed draining, no uplift
  above  ½ x 0.5455 x 110 x 4.0599²                          =   494.5
  below  0.5455 x (110 x 4.0599 x 6.0599 + ½ x 67.6 x 6.0599²) = 2,153.2
  water  ½ x 62.4 x 6.0599²                                  = 1,145.7
  + apron 54.63 = 3,848.1 plf x 25 = 96,201      FS 122,776 / 96,201 = 1.276
retained water to the terrace, court empty (reported): 128,448 lb  FS 0.96
flooded court: both sides at the court floor (−109.4375"), uplift on 527.33 sf
  W' = 350,788 − 62.4 x 527.33 x 1.0 = 317,883;  thrust 3,115.2 x 25 = 77,884
  FS 0.35 x 317,883 / 77,884 = 1.429
```

A drained zone is credited only the pressure change its geometry gives. A vertical column moves
a perched head from pore pressure to seepage force, and the same force reaches the body. So the
perched case takes the drain as blocked.

### 15c. Deep plane: stone and native on native, −175.4375", mu 0.25 (class 4)

The plane runs at the soakaway's bottom under the hull of the loop (25 x 30.333 = 758.33 sf).
The enclosed court core moves with the ring. The porch core is credited its base shear only,
with no frontal resistance against the house.

```
+ bed stone  W1/E1 2 x 73.5 x 3.5, W2/E2 2 x 80.5 x 4.5, S 208.33 x 4.5,
             ARCH 33 x 4.5 (net of the side beds), BRKBM 11 x 3.604 = 2,364.65 cf x 100  236,465
+ native under W1/E1/BRKBM beds (1.0')  158 cf x 110                                     17,380
+ native core 198 sf x 5.5' x 110 = 119,790; + over the ARCH bed wings 22 sf x 1' 2,420;
  + over FB-SG-BRKBM 1,084; field gravel 110 sf x 1.5' x (100 − 110) −1,650             121,644
W                                                                                     726,276
dry   0.25 x 726,276 / (½ x 60 x 14.6198² + 54.63 = 6,466.8 x 25 = 161,671)  = 1.12
lip   (−127.4375", soakaway full, both sides) uplift 4.0 x 758.33 x 62.4 = 189,280
      0.25 x 536,996 / 157,044                                               = 0.855   GRADED
flooded to the court floor                                                   = 0.75
```

### 15d. Load path rows (1.6H)

```
strut   two-span continuous over W-SG-ARCH: W2 3,126.94 plf over 16.333' (pinned at the
        corner), W1's footing ½ x 60 x 7.289² = 1,593.9 plf over 10.5'
        M_B = (3,126.94 x 16.333³ + 1,593.9 x 10.5³) / (8 x 26.833) = 72,066
        R = 25,536 + 8,368 + 72,066/16.333 + 72,066/10.5 = 45,180;  Pu 72,288
        phi Pn at the strut's own 5,000 psi: 0.60 x 0.45 x 5,000 x 144 x 0.6836 = 132,890  -> 0.54
plan bending FT-SG-W2/E2: the footing spans 11.5' from FT-SG-S to the strut, carrying the
        wall's whole thrust (its friction is spent north-south). Mu = 1.6 x 3,126.94 x 11.5²/8
        = 82,708 ft-lb; the arch rises from the stem line (42" off the toe edge) to the edge
        bar (3.25"): z 38.75", Tu 25,613 vs 0.75 x 0.20 x 60,000 = 9,000 -> 2.85 (1 #4)
        Favourable bound (tie spread over the toe half's 3 #4, hangers through the transverse
        mat, deep-beam z 0.2(L+2h) = 61.2"): 0.60.   GATE G3
corner delivery FT-SG-S: (78,174 − its own friction 61,184) / 25 = 680 plf over 18';
        Mu 44,038; z 54.7"; Tu 9,663 vs 13,950 (1 #5) -> 0.69
```

### 15e. Staged backfill on the body

**The rule is 3'-0" since 2026-11-24** (`preferences.toml [structural] retaining_backfill_step_ft`, AN-SG-BACKFILL;
§15n). Each side is stepped 2" down from its full H = 10.1198'. The search runs earth only,
with W1/E1 empty (concrete only), at 110 pcf and mu 0.43, on the current body (FT-SG-S +6").

| Rule: no side more than ... above another | Worst FS | Governing stage |
|---|---|---|
| 2'-0" | 1.892 | W2 at 8.12', S and E2 full |
| 2'-8" (four 8" lifts, as AN-SG-BACKFILL prints it) | 1.822 | W2 at 7.45' |
| **3'-0" (graded)** | **1.787** | W2 at 7.12' (worked in §15n) |
| 4'-0" (the crew 16" past the printed rule) | 1.683 | E2 at 6.12' |
| H/2, 5'-0" (the rule until 2026-11-24) | 1.584 | E2 at 6/12 |
| one side empty, two full (forbidden) | 1.324 | |

The note prints 2'-8", which leaves a 4" allowance under the graded 3'-0". Even 16" past the
printed rule, at 4'-0", the court reads 1.68.

> **History.** At mu 0.35 (the IBC class-3 presumption) on the 8'-4" FT-SG-S, the H/2 rule
> read 1.24 (1.2447). That is the same governing stage as §15h's 1.529 at mu 0.43:
> 0.35 x 317,855 / 89,375 = 1.2447. That table (H/12 1.55 ... one side empty 1.04) is in git
> history.

### 15f. Gate options (for the owner; nothing is drawn)

**G1, sliding below 1.5.** Graded cases: perched 1.28, flooded 1.43, staged at H/2 1.24.
Reported: retained full height 0.96.

* **Key under FT-SG-S, 12" x D x 25'.** Lateral bearing in the stone is IBC Table 1806.2 class
  3, 200 psf/ft from the court floor. It is combined with friction (IBC 1806.3.1, read on the
  2024 text; the 2018 wording is still to confirm). Submerged at 0.6 in the flooded case.

| D | cy | perched | flooded | staged H/2 | retained full |
|---|---|---|---|---|---|
| 2'-0" | 1.85 | 1.51 | 1.60 | 1.50 | 1.13 |
| **2'-6"** | **2.31** | **1.60** | **1.67** | **1.60** | 1.20 |
| 3'-0" | 2.78 | 1.71 | 1.75 | 1.71 | 1.28 |
| 4'-6" | 4.17 | 2.10 | 2.04 | 2.13 | 1.57 |

* **Drained zone at the wall.** Its geometry is credited only where the drained stone beyond the
  heel carries the seepage force on its own base. Perched needs 14,350 lb removed, which takes a
  zone about 6'-2" wide (about 3.2' beyond the heel) to −48": roughly 64 cy more #57. It does
  nothing for the flooded case (equal heads).
* **Tighter backfill rule** (H/6 lifts, 1.50) answers the staged row only.
* **Acceptance at excavation (draft, owner-checked, not printed).** The bed bottom at
  −14'-7 7/16" must be granular (GM/SM/GP/SW by ASTM D2488 visual-manual, not CL/ML) and firm
  under the plate. There must be no standing water or seepage into the dig 48 h after a rain.
  If either fails, the fallback is the 2'-6" key (above), detailed with 2 #5 continuous and
  cast in placement 1.

**G2, deep plane 0.855 with the soakaway full** (dry 1.12, flooded 0.75). mu 0.25 is the IBC
concrete-on-soil row applied to a native-on-native shear plane.

* **Native key under FB-SG-S**, lean, 12" x D x 25', class 4 150 psf/ft from the court floor,
  x 0.43 submerged: D 7'-0" (6.5 cy) reaches 1.51 with the soakaway full; D 4' reaches 1.82 dry.
* **Lower overflow lip.** Even with no stored water the dry row is 1.12, so the lip alone does
  not close it.
* **Whole-block mechanism.** Crediting frontal resistance against the house undoes the isolation.
  A measured phi' for the native (a boring) is the input that would close it, against the
  owner's no-geotech decision.

**G3, plan bending 2.85 on 1 #4 (closed in §15g).** Three #5 per edge, bundled at the edge, give a tie of
3 x 0.31 + 0.20 = 1.13 in² at z ≈ 38.7": 0.50. That is about 390 LF / 410 lb.

**G8, the joint (§11r).** The options are a 3/4" or 1" EPDM layer (0.1875" / 0.25" at 25%, still
short of the 0.69" band-top bound), or setting the boards after the three retained sides are
backfilled, so that only thermal closure and later creep remain. A thicker layer moves the court
line or the board plane.

### 15g. G3 and G8 closed; G1/G2 options compared (2026-11-23)

**G3 (owner approved).** 3 #5 are bundled at each edge of FT-SG-W2/E2 and lapped class B into
FT-SG-S and FT-SG-W1/E1. The tie is 3 #5 (centroid 3.94") plus the outermost #4 (3.25"):
As 1.13 in², centroid 3.82", z = 42 − 3.82 = 38.18". Tu = 82,708 x 12 / 38.18 = 25,995 against
0.75 x 1.13 x 60,000 = 50,850, so **0.51**. It is laid as a `count` row (bars at each edge) and
billed.

**G8 (owner approved).** The boards and veneer ties go in after the three retained sides are
backfilled, cut to the as-built slot. The backfill's own sliding is spent before the joint
exists. What is left is thermal closure plus the increment from the backfilled court (no apron
yet: 76,808 / 122,776 = 0.626 of its friction) to the worst graded service case (perched:
96,201 / 122,776 = 0.784). That increment is taken at the lateral anchor of the motion band:
IBC §1806.3.4 pairs twice the tabular lateral value with 1/2", so the tabular value takes 1/4".

```
0.0533 + (0.784 − 0.626) x 0.25 = 0.0533 + 0.0395 = 0.0928"  vs 0.125"   d/c 0.74
(at the band's 1.0" top: 0.0533 + 0.158 = 0.211" — the sensitivity, printed)
```

AN-SG-PLACEMENTS, AN-SG-BLOCKOUTS and AN-SG-BACKFILL print the sequence. AN-SG-BACKFILL no
longer prints FS values; its H/2 rule is G1's.

**What each G1 row needs** (extra lateral resistance at the footing plane, 110 pcf, μ 0.35 on the
stone): perched +21,526 lb; flooded +5,568; staged at H/2 about +23,500 (25,000 gives 1.52);
retained to the terrace (reported) +69,896. The equivalent bare friction on the concrete/stone
interface is μ 0.411 / 0.368 / 0.422 / 0.549.

**What G2 needs** (deep plane): μ_eff = tan φ′ of 0.334 dry (18.5°), 0.439 with the soakaway full
(23.7°), 0.503 flooded (26.7°).

**Water levels, rechecked against the drains as drawn.**

* *Soakaway full* is limited by FD-SG-OVERFLOW's lip, the field profile's underside at
  −127 7/16" on FB-SG-W1. With the overflow working this is the highest routine water, 6" under
  the footings, and it is the right graded level for the deep plane.
* *Flooded court* needs that overflow blocked. Water then rises through the stone to the court
  floor (the graded level) and on toward D-B-SUNKEN's sill, the next outlet, which is into the
  house. It is an edge case, kept graded at the floor.
* *Perched* is the drain column blinded. Its level, H/2, is a stated design case, not a drain
  limit.

**Code rows** (IBC 2018 Table 1806.2 as `soil.py` carries it; verbatim §1806 on UpCodes was read
only on the 2024 text: §1806.3.1 lets lateral bearing combine with friction, and §1806.3.2
caps the class-5 cohesion resistance at half the dead load):

| Option | perched | flooded | staged H/2 | deep dry | deep lip | Quantity | Build |
|---|---|---|---|---|---|---|---|
| As drawn | 1.28 | 1.43 | 1.24 | 1.12 | 0.85 | — | — |
| **A. Buried lean wall under FT-SG-S**, 12" x 4'-6" x 25', founded on the native bed bottom, through the stone to the footing underside; plain lean concrete, so the credit is capped by its flexure (φMn 3,600 ft-lb/ft at f'c 2,500, arm 2.77'), about 32,500 lb (the stone's class-3 passive would be 73,125) | 1.62 | 1.85 | 1.58 | ≈1.12 | ≈0.86 | 4.2 cy lean; #5 dowels or a 4" keyway into FT-SG-S | Formed with ordinary removable forms in the open bed dig, before any stone (one extra small pour and form visit); stone placed and plated both sides in lifts; FT-SG-S cast on it in placement 1. Long term: buried lean concrete in drained stone, no void, no rot. Splits FB-SG-S's soakaway lengthwise; joined round the ends. |
| A', the stone-only key the review proposed (12" x 2'-6", cast with the footing in formed stone) | 1.60 | 1.67 | 1.60 | 1.12 | 0.85 | 2.3 cy | Needs a permanent rigid form in loose stone. Expanded-metal rib lath with no compressible layer can be credited. Plywood or EPS cannot: plywood rots to a gap, EPS is a gap, and the passive only comes after the gap closes. |
| B. Native key below the deep plane, the same wall carried D into native, reinforced (plain fails at its plane moment) | (as A) | (as A) | (as A) | D 4': 1.82 | D 7': 1.51 | about 10.6 cy at D 7' | A 7' slot at −14'-7" needs shoring. Not recommended. |
| C. Excavation observation, presumptive tables only | no change: the stone is class 3 μ 0.35 whatever the native is, and at-rest 60 is the same for every granular class | — | — | class 3 native (GW/GP): 1.57 | 1.20 | — | Cannot close G1 or the graded G2 row on its own. A class-5 (CL/ML) bed bottom is WORSE: cohesion 130 x 758 sf = 98.6 kip gives deep lip 0.63, so it is the fallback trigger. |
| D. Soil report (1-2 borings at the court to about 20', groundwater, lab classification, φ′ and design friction) | needs μ ≥ 0.42 on stone | ≥ 0.37 | ≥ 0.42 | φ′ ≥ 18.5° | φ′ ≥ 23.7° (26.7° flooded) | no concrete | One visit before design is final. It also lifts "THE SOIL IS PRESUMED" off every record on the court. |

**Plausibility of D** (general knowledge, UNVERIFIED for this parcel): compacted washed crushed
stone has φ near 40° and concrete on it near 2/3 φ, about tan 27°, roughly 0.5. Twin Cities
outwash sands and gravels and sandy Des Moines-lobe till usually test at φ′ around 28-34°. Each
needed value sits below that range. A clay-loam till could fall short on the deep plane.

**Recommendation.** **D, the soil report, as the primary route**: it is the only option that can
close G2 without a 7' reinforced key, and on any granular result it closes G1 as well, with no
concrete. **Fallback, printed with the excavation acceptance check:** if the report's φ′ or
friction falls short, or the bed bottom is seen to be clay or silt (ASTM D2488 visual-manual),
build A for G1. G2 then goes back to the owner with the measured φ′ (native key depth or a
lowered lip). If the owner declines a report, **A alone** closes G1 (4.2 cy lean, one extra
pour). G2 then rests on accepting the deep plane at 1.12 dry / 0.85 soakaway full under the
presumptive μ 0.25, which is an owner decision, not a row that passes.

### 15h. Closed on specified soil parameters, with a printed fallback (owner, 2026-11-23)

The owner chose the soil report, with the lean wall as the fallback. The court follows the truss
pattern, with two statuses.

1. **Design closed on specified soil parameters.** `Site.specified_soil` holds bed friction
   **0.43** (concrete on compacted washed #57) and native φ′ **25°** (tan 0.4663) at the bed
   bottom. These are rounded up from §15g's needs of 0.422 (staged backfill) and 23.7°
   (deep plane, soakaway full). Every row grades on them:

```
sliding dry        0.43 x 350,788 / 78,173                    = 1.930   -> 2.026 (§15n)
perched H/2        0.43 x 350,788 / 96,201                    = 1.568   -> 1.644 (§15n, governs)
flooded court      0.43 x 317,882 / 77,884                    = 1.755   -> 1.791 (§15n, at the threshold)
staged at H/2      0.43 x 317,855 / 89,375 (worked below)       = 1.529   -> 1.787 at 3'-0" (§15n)
deep, lip          0.4663 x 536,996 / 157,044                 = 1.594   -> 1.652 (§15n)
retained full      reported                                   = 1.17
corner delivery    (78,173 − 0.43 x its 174,812) / 25 = 120 plf -> 0.12 -> 0.00 (§15n)
```

The left column is the design as closed on 2026-11-23. The arrows are the current values,
after FT-SG-S +6" and the 3'-0" rule, each worked in §15n.

**The staged row at H/2, worked from its governing stage** (historical: the rule and the heel
changed on 2026-11-24, and §15n works the current stage the same way). The grid of §13 (each of W2, S and E2
at a twelfth of H = 10.1198', no side more than H/2 above another, earth only, W1/E1 empty,
the apron not yet placed) is governed by **E2 at 6/12 (5.0599'), S and W2 full**:

```
thrust  E2  ½ x 60 x 5.0599² x 19.8333  = 15,233.5 lb   pushes west
        S   ½ x 60 x 10.1198² x 25.00   = 76,807.6 lb   pushes north
        W2  ½ x 60 x 10.1198² x 19.8333 = 60,934.1 lb   pushes east
        E-W 60,934.1 − 15,233.5 = 45,700.6;  H = √(45,700.6² + 76,807.6²)    = 89,375.4 lb
heel soil, each region to the lower fill line of the sides it stands beyond, above the
footing top (1.0' over the plane); the drain column is #57 at 100 pcf up to its own top
(5.1198' above the footing top):
        E2 heel    50.5 x 110 x 4.0599 − 16.333 x 10 x 4.0599  = 22,552.7 − 663.1 = 21,889.6
        S heel     57.0 x 110 x 9.1198 − 19.000 x 10 x 5.1198  = 57,181.1 − 972.8 = 56,208.3
        W2 heel    50.5 x 110 x 9.1198 − 16.333 x 10 x 5.1198  = 50,660.5 − 836.2 = 49,824.3
        SE corner   9.0 x 110 x 4.0599 −  1.052 x 10 x 4.0599  =  4,019.3 −  42.7 =  3,976.6
        SW corner   9.0 x 110 x 9.1198 −  1.052 x 10 x 5.1198  =  9,028.6 −  53.9 =  8,974.7
                                                                      W_soil = 140,873.5
concrete (§15a less its heel soil) 77,450 + 1,650 + 97,882                     = 176,982
N'_stage = 176,982 + 140,873.5 = 317,855.5;  F = 0.43 x 317,855.5             = 136,677.9
FS = 136,677.9 / 89,375.4                                                      = 1.529
```

The heel regions total 176 sf, §15a's heel soil area, and full fill gives back §15a's
173,806 lb. Friction scales the whole grid alike, so the governing stage is the same at any
mu: at 0.35 it is §15e's 1.2447. The sheet prints these terms from the search itself.

2. **Soil parameters confirmed.** This stays open until the report's values go in
   `Site.confirmed_soil`. While it is open, `structural.soil_parameters_confirmed` is UNKNOWN
   (not FAIL) and the record says "NOT YET CONFIRMED". Once values are entered, every row grades
   on them. A value below the specified one FAILs the check, and the rows go OVER.

**The restraint side reads the same friction.** The winter tension in W1/E1's side run is
(0.43 x 377,384 − 0.60 x 76,808) / 2 = 58,095 against 64,800, so **0.897**. A report friction
above about 0.466 overloads that run (6 #4), so a higher value needs the side steel rechecked.
The rows grade the entered value either way.

**Printed fallback (AN-SG-SOIL), pre-checked on the presumptions (bed 0.35).** The trigger is
the report coming in short, or the bed bottom being clay or silt at the owner's ASTM D2488
visual-manual check. The fallback is a 12" x 4'-6" x 25' plain lean wall under FT-SG-S:
- f'c 2,500, 4.2 cy;
- formed in the open dig before any stone, stone plated both sides, #5 dowels into FT-SG-S;
- credit = the lesser of 2,925 plf of class-3 lateral bearing and 1,300 plf of plain
  cantilever, x 25' = **32,500 lb**.

Fallback FS: perched **1.61**, flooded **1.85**, staged at H/2 **1.61**. G2 under the fallback
returns to the owner with the measured φ′.

**G8 field.** `IsolationBoard.set_after_backfill` replaces the text search. On the specified
friction the joint row reads 0.0533 + (96,201 − 76,808) / 150,839 x 0.25 = 0.0854" against
0.125", so 0.68 (0.665 since §15n).

### 15i. The restraint side at an upper friction (owner, 2026-11-23) — superseded by §15j

A specified MINIMUM friction cannot be what a row graded unfavourably by friction reads. The
report will likely return more. Winter contraction is the only such row: sliding, the deep
plane, the joint, corner delivery and the neutral point all improve as friction rises. Their
basis stays the design friction 0.43; the neutral point gives the larger x there.

There is no published row bounding concrete-on-#57 friction from above. The bound is
therefore written into AN-SG-SOIL as an acceptance limit, `bed_friction_max` **0.82**. The
winter row grades at the confirmed report value if one is entered, else at 0.82, and the
confirmation check FAILs a report value outside 0.43-0.82. For reference, φ 40° for washed
crushed stone gives about tan 0.84 (UNVERIFIED).

**The side-run steel (owner chose "lighter"):** 2 #5 bundled at each edge of FT-SG-W1/E1,
lapped by FT-SG-W2/E2's G3 splice bars at the joint. That is 2 x 4 x 10.0' = 80 LF, 83.4 lb.

```
side run (W1/E1)  As = 6 #4 + 4 #5 = 1.20 + 1.24 = 2.44 in²; 0.9 x 2.44 x 60,000 = 131,760 lb
T = (0.82 x 377,384 − 0.60 x 76,808) / 2 = (309,455 − 46,085) / 2 = 131,685 lb   -> 0.999
(0.82 is where T reaches 131,760: (2 x 131,760 + 46,085) / 377,384 = 0.8204, rounded down)
E2|E1 joint       6 #4 + 6 #5 splices = 3.06 in², 165,240 lb                     -> 0.797
```

### 15j. Verifier round (2026-11-23)

An independent verifier reproduced §15 within 2% and confirmed the 25'-0" face and the strut
and tie. It raised the following, acted on here.

**1. Winter tension is rigid-plastic at a section, and the 2 #5 per edge (§15i) are withdrawn.**
The tension at a section through the side lines is the smaller side's friction:
min(μ W_house, μ W_far − 0.6 T), shared by the two lines it cuts. The old row took the whole
loop's friction as one side and put it on two lines. That is twice the global maximum.

The house side of the strut, as an upper bound:

```
W1/E1 footings 22,050 + stems 27,204 (+1,368 of W2/E2 stem past the strut axis) = 50,621
heel soil to the STEM TOP (not grade) at 130 pcf: 2 x 3 x 10.5 x 9.12 x 130    = 74,691
W-SG-BRKBM, cast with W1/E1: 18 x 1 x 1.479 x 150                              =  3,994
                                                                               129,306
```

Taking the soil to the stem top rather than grade adds 23,179 lb. That stands in for the
porch, balcony and veneer dead W1/E1 carry; the verifier's own total with those was about
122,000.

At μ the per-line tension is μ x 129,306 / 2 on the existing 6 #4 (64,800 lb):

| μ | d/c |
|---|---|
| 0.43 | 0.43 |
| 0.70 | 0.70 |
| 1.00 | **0.998** (0.272 since W1/E1 carry stem horizontals, §15n) |

**The LP court face (2026-11-24, `court_face_lp_panel.md` §4).** With no veneer beam the house
side carries 129,306 − 3,994 = 125,312 lb, so T = 62,656 lb per line: 0.967 on the 6 #4 the
study read, **0.264** on §15n's 4.40 in² (237,600 lb). The brick figures above stay the oracle
for variant `court-face-brick`.

The row passes at any plausible stone friction, so **no side-run steel is added** (owner rule:
material only where a graded row clearly needs it). `bed_friction_max` = **1.00**, where the
row reaches 1.0 (1.002, rounded down); AN-SG-SOIL prints it.

**2. The fallback wall resists along one direction only.** Its credit K acts north-south, so
FS is the root of |FS T − K ŷ| = μN. Staged backfill reads **1.543** (it was 1.608 as a friction
prism); perched 1.614; flooded 1.805.

**3. Board fitting temperature.** Fitted cold, summer closes the joint from that temperature:
0.139" at 20 °F and 0.174" at 0 °F, both over 0.125". AN-SG-BLOCKOUTS now requires the boards
fitted with the concrete at or above 50 °F, the placement floor the closure is counted from.
The joint row carries it as an input.

**4. Missed cases.**

* **Ground snow on the terrace**, 50 psf as a K0 surcharge (`Site.ground_snow_load_psf`):
  graded, **1.773**.
* **Snow combined with perched water** (spring melt) reads **1.46 at μ 0.43**. The owner
  states they are not concurrent (§15k). A specified bed friction of 0.45 closes it
  (1.53). The fallback would read about 1.51.
* **The flood level is now the real overflow:** the court ponds until it overtops D-B-SUNKEN's
  threshold crest, −102.14", 7.3" over the floor; the engine finds the lowest door threshold
  opening onto the court. Flooded court **1.702**; deep plane flooded 1.37 (reported).
* **Not covered (owner):**
  - lateral frost thrust in the top 42" of retained fill against the stems;
  - seasonal thermal ratcheting of the court under its sustained thrust.
  Neither is graded. The drained stone column and the at-rest basis are the only mitigations
  claimed.

**5. Fallback dowels.**
- #5 at 24", 30" straight into the lean wall (ACI 318-19 Table 25.4.2.3: 60,000 / (25 x 50)
  x 0.625 = 30.0"), with a standard 90° hook into FT-SG-S's bottom mat (ℓdh about 7.1", §6b).
- Shear friction, not roughened: 0.75 x 0.6 x 0.155 x 60,000 = 4,185 plf against 1.6 x 1,300 =
  2,080 plf.
- The wall does not reach the deep plane. G2 returns to the owner on the measured φ′.

**6. Spans.** The plan-bending row spans 11.5' (FT-SG-E2/W2's own length, node at FT-SG-S's
face). The strut row takes 16.33' (the axis length from the corner node). Each is the
conservative span for its own row.

### 15k. Snow and perched water are not concurrent (owner, 2026-11-23)

Owner's stated basis: the full 50 psf ground snow on the terrace and perched water at H/2 are
not taken together, and each is graded alone. Snow alone gives 1.773 and perched water alone
1.568. Combined they would read **FS 1.46** at μ 0.43, 110 pcf (**1.53** since §15n: (3,820.9 + 276)
x 25 = 102,423 lb, 157,037 / 102,423); that is printed once on the
record and not graded. μ stays 0.43.

**NOT COVERED (owner):** that combination; lateral frost thrust in the top 42" of retained
fill; seasonal thermal ratcheting under the sustained thrust.

### 15l. The balcony's E-W wind on the court (2026-11-23)

Under E-W wind the four balcony columns push both side stems the same way, so their base shear
reaches the court's footings (lane L2's cantilever stems). The court record reads it from
`pier_basis.cast_piers`: ASD per column, summed over the columns standing on the court. At
this commit that is 4 x 492.8 = 1,971 lb, and it drops when L2 takes the porch curtains out of
the wind area.

The combination: IBC §1807.2.3's FS 1.5 is a service check, so the wind enters at ASCE 7
§2.4.1's 0.6W with the dead load whole, added the adverse way along the side walls' axis. Wet
and snow cases are not taken concurrent with wind.

```
sqrt(78,173² + (82 + 1,971)²) = 78,200 lb;  0.43 x 350,788 / 78,200 = 1.929   (dry 1.930)
```

**Load-path review (2026-11-23).** The case now carries both axes, read live: the E-W shear
in quadrature, and the columns' governing-axis shear (head + shaft, an upper bound for N-S)
along the soil's own resultant. After L2 took the curtains out of the wind area each is
4 x 337 = 1,348 lb:

```
sqrt((78,173 + 1,348)² + (82 + 1,348)²) = 79,533 lb;  0.43 x 350,788 / 79,533 = 1.897
```

"E-W" is this court's own: the shear in quadrature is the one along the side walls' push, V = |dx| V_x + |dy| V_y
for a push direction (dx, dy), here (1, 0), so V_x. Turned a quarter turn the same court takes V_y, and with §15n's
77,496 lb and no side-wall remainder both give sqrt((77,496 + 1,348)² + 1,348²) = 78,855 lb, 1.991 (2026-12-25).

The record and the per-wall records now fingerprint the soil basis the rows use: at-rest EFP
60, bed friction 0.43, restraint friction 1.00, native friction tan 25°, and whether the
report is confirmed. `retaining_system_cases.court_soil_basis` is the one source for a
neighbouring record that must read it.

### 15m. Bearing on the native under the stone (review A1-09)

`retaining_wall` graded the footing on the washed stone (class 3, 3,000 psf). The stone is a
42" bed (z0 -163.4375" to the footing underside -121.4375", read off the resolved bedding), and
the native at its bottom is the site's GM, IBC Table 1806.2 class 4, **2,000 psf**. The
footing's pressure is spread through the bed at 2:1 (vertical:horizontal: the strip grows by
z/2 = 1.75' each side, B_z = B + z), the stone's weight is added, and the eccentricity is kept
as at the footing (conservative: it is measured about a centre that the spread widens).

```
E2/W2: W 5,427.5 plf, B 7' -> B_z 10.5', e 0.8519'
       q_f = 5,427.5 / 10.5 x (1 + 6 x 0.8519 / 10.5) = 516.9 x 1.4868 = 768.5 psf
       q_s = 100 pcf x 3.5' = 350 psf                         q = 1,118.5 psf   d/c 0.559
S:     W 5,627.5 plf, B 8.333' -> B_z 11.833', e 0.3030'
       q_f = 5,627.5 / 11.833 x (1 + 6 x 0.3030 / 11.833) = 475.6 x 1.1537 = 548.6 psf
       q_s = 350 psf                                           q = 898.6 psf    d/c 0.449
       (FT-SG-S +6", §15n: 955 psf at 130 pcf, d/c 0.477)
```

The 110 pcf end governs both (its larger eccentricity outweighs the 130 pcf end's heavier
heel). The review's 1,225 / 1,125 psf are the average footing pressure (775 / 675 psf) plus
450 psf with no spread; spreading takes them to the figures above. Both pass the 2,000 psf
presumption. The spread is an engineering approximation, not a code row, and the class-4 value
is a presumption a site report replaces. `tests/test_retaining_court.py` pins the numbers.

### 15n. The structure fixes (2026-11-24): W1/E1 stem steel, the 3'-0" rule, FT-SG-S +6"

Three changes from the cladding study (C.5) and the sliding study
(`notes/court_sliding_levers_study.md`). Each number below is hand-worked; the engine is pinned
against it.

**1. W1/E1 take W2's stem steel.** The laid-out `#6 @ 38"` verticals started 3" above the
stem's base, so no bar crossed the cold joint into FT-SG-W1/E1. `column_support`'s "stem as a
cantilever" row still credited them at that joint. W1/E1 now carry `_RET_STEM_STEEL`: #5 @ 10"
on the retained face, run from the footing mat on a 90° foot (§6b), plus 8 rows of #4 each face.
`column_support` now credits only a vertical that crosses the joint (`hooks` "start", or a
`dowels` row). A straight vertical credits nothing and the row goes INCOMPLETE.

```
d = 12 - 3 - 0.3125 = 8.6875";  As = 0.31 x 12 / 10 = 0.372 in²/ft
a = 0.372 x 60,000 / (0.85 x 5,000 x 12) = 0.4376"
phi Mn = 0.9 x 0.372 x 60,000 x (8.6875 - 0.2188) / 12 = 14,177 lb-ft/ft
column_support row (propped soil, as drawn): wind 1,495 + soil 1.6 x 60 x 6.29³ / 15 = 1,590
                   = 3,085 lb-ft/ft  -> 3,085 / 14,177 = 0.218   (was 0.578 on #6 @ 38")
unpropped cantilever (graded below, not drawn): soil 1.6 x 60 x 6.287³ / 6 = 3,976 -> 0.28;
                   with the wind 1,495: 5,471 -> 0.39
```

R404.1.2(8) still passes: 10' wall, 7' row, and #5 @ 10" is more steel than #6 @ 38". The
porch-prop sequence (AN-SG-BACKFILL (b)) and the braced read are unchanged, so the register
holds the same 32 items.

**What the horizontals change: winter tension.** W1/E1's stems now carry 8 rows of #4 on each
face, continuous along the side run and lapped across `N-SG-MW`/`-ME`. §15j.1's section
through the side lines cuts 6 #4 in the footing plus 16 #4 in the stem:

```
T per line = 1.00 x 129,306 / 2                        = 64,653 lb   (unchanged)
side run   As = 22 x 0.20 = 4.40 in²;  0.9 x 4.40 x 60,000 = 237,600  -> 0.272   (was 0.998)
LP face    T = (129,306 - 3,994) / 2 = 62,656 lb               -> 0.264   (court_face_lp_panel.md §4)
joint      As = 3.06 + 16 x 0.20 = 6.26 in²;  338,040                -> 0.191   (was 0.391)
```

`bed_friction_max` stays **1.00**. The row would now allow a report friction of about 3.6
before it reached 1.0 (μ x 129,306 / 2 = 237,600 at μ 3.67). The owner kept 1.00 (2026-11-25): no report will return more for concrete on #57 stone, and nothing is graded on it.

**2. The backfill rule is 3'-0".** `preferences.toml [structural] retaining_backfill_step_ft = 3.0`. The search steps
each side 2" down from full height, so a whole-foot difference lies on the grid.
AN-SG-BACKFILL prints four 8" lifts (2'-8") in turn, W2 then S then E2, which leaves a 4"
allowance inside the graded 3'-0". §15e's table carries the rule set.

**3. FT-SG-S's heel grows 6" outboard, and its top-x bar becomes #5 @ 9"**
(`south_heel_extension_in` 6, `heel_top_spacing_in` 9). The toe line and the strip's north
edge stay where they are. B = 8.333 + 0.5 = 8.833', heel 3.5'. FT-SG-S still runs out to out
in E-W, 25'-0". The grown corner squares lengthen each side face by 6", so 19.833' becomes
20.333' (E-W cancels).

*What the body gains* (110 pcf):

```
footing   0.5 x 25 x 1 x 150                                      =  1,875   -> 79,325
heel soil S strip 0.5 x 19 = 9.5 sf + two corner squares 3 x 0.5 = 3.0 sf
          12.5 sf x 9.1198 x 110                                  = 12,540   -> 186,346
W (dry) = 350,788 + 1,875 + 12,540                                = 365,203
```

*The apron's surcharge on S halves.* The heel's virtual back now stands at the middle of the
apron's 1'-0" levelling pad, so only the outer 6" pushes on it. That is §4e's strip,
q 86.67 psf, h 5.787', with b = 0.5' instead of 1.0'. Rigid-wall closed form
P = q H (θ2 − θ1) / 90°:

```
theta2 = atan(0.5 / 5.787) = 4.938°;  P = 86.67 x 5.787 x 4.938 / 90 = 27.52 plf   (was 54.63)
```

The half over the heel bears on the heel soil. That vertical load is not credited, which is
conservative. W2 and E2 keep their 54.63 plf.

*The rows* (μ 0.43; FS = F / H):

```
dry        S (3,072.31 + 27.52) x 25 = 77,496;  0.43 x 365,203 / 77,496       = 2.026  (1.930)
perched    S (2,647.7 + 1,145.7 + 27.52) x 25 = 95,523;  157,037 / 95,523         = 1.644  (1.568)  GOVERNS
flooded    W' 319,614 (footing +12.5 x 87.6 = 1,095; heel soil 12.5 sf x
           (8.512 x 110 + 0.608 x 47.6) = 12,065);  H 3,070 x 25 = 76,748;
           0.43 x 319,614 / 76,748                                             = 1.791  (1.702)
snow       S (3,072.31 + 0.5455 x 50 x 10.1198 = 276.0 + 27.52) x 25 = 84,395;
           157,037 / 84,395                                                    = 1.861  (1.773)
snow + perched (not concurrent, §15k; printed) (3,820.9 + 276.0) x 25 = 102,423  = 1.53   (1.46)
wind       sqrt((77,496 + 1,348)² + (0 + 1,348)²) = 78,855;  157,037 / 78,855 = 1.991  (1.897)
deep, lip  N' 536,996 + 1,875 + 12,540 + bed stone 12.5 sf x (4.0 x 37.6 + 0.5 x 100) 2,505
           = 553,916;  H 6,255 x 25 = 156,366;  0.4663 x 553,916 / 156,366       = 1.652  (1.594)
corner     its own body 174,812 + 1,875 + 12,540 = 189,227; 0.43 x 189,227 = 81,368
           > 77,496, so q = 0 plf                                              = 0.00   (0.12)
```

*Staged at 3'-0"*. The governing stage is E2 and S full, with W2 at 7.12' (3'-0" down):

```
thrust  E2  30 x 10.1198² x 20.333 = 62,470 lb   pushes west
        S   30 x 10.1198² x 25.00  = 76,808 lb   pushes north
        W2  30 x  7.1198² x 20.333 = 30,922 lb   pushes east
        E-W 31,548;  H = sqrt(31,548² + 76,808²)                          = 83,034 lb
heel soil (each region to the lower fill line of its sides, above the footing top 1.0'):
        E2 heel   50.5 x 110 x 9.1198 − 16.333 x 10 x 5.1198 = 50,660.5 − 836.2 = 49,824.3
        S heel    66.5 x 110 x 9.1198 − 19.000 x 10 x 5.1198 = 66,710.4 − 972.8 = 65,737.6
        W2 heel   50.5 x 110 x 6.1198 − 16.333 x 10 x 5.1198 = 33,994.5 − 836.2 = 33,158.3
        SE corner 10.5 x 110 x 9.1198 −  1.052 x 10 x 5.1198 = 10,533.4 −  53.9 = 10,479.5
        SW corner 10.5 x 110 x 6.1198 −  1.052 x 10 x 5.1198 =  7,068.4 −  53.9 =  7,014.5
                                                                     W_soil = 166,214
concrete 79,325 + 1,650 + 97,882 = 178,857;  N' = 345,071;  F = 0.43 x N' = 148,381
FS = 148,381 / 83,034                                                       = 1.787
```

W2 low and E2 low are the same stage (earth only, equal heels); the search returns W2.
One side empty with two full is 1.324 (it was 1.28). The loop alone, with the spliced walls'
concrete left out, is 1.532.

*FT-SG-S's own rows* (`retaining_wall/W-SG-S`, unit strip, 110 pcf unless stated):

```
W = stem 1,368 + footing 8.833 x 150 = 1,325 + heel soil 3.5 x 9.12 x 110 = 3,511 = 6,204 plf
M_o = 3,072 x 10.12 / 3 + 27.52 x 5.42 = 10,513;  M_r = 5,852 + 6,612 + 24,870 = 37,334
overturning 37,334 / 10,513 = 3.55 (3.04);  e = 8.833/2 − 26,821/6,204 = 0.093' (kern 1.472) 0.06 (0.22)
heel  (3,511 + 525) x 1.75 x 1.6 = 11,301 vs #5 @ 9" phi Mn 15,707          0.720 (0.700 at @12")
heel at 130 pcf  (4,149.5 + 525) x 1.75 x 1.6 = 13,089 / 15,707               0.833 (§7h: 0.729)
      (at #5 @ 12", phi Mn 11,865: 1.10, OVER — why the bar is heavier)
toe   q 746.9 / 657.8 psf, M 6,876 x 1.6 = 11,002 / 15,707                   0.700 (0.738)
native under the stone, 130 pcf: 6,842 / 12.333 x (1 + 6 x 0.1858 / 12.333) + 350 = 955 psf
                                                                            0.477 (0.449)
```

`#5 @ 9"`: As 0.4133, a 0.4863, phi Mn = 0.9 x 0.4133 x 60,000 x (8.6875 − 0.2431) / 12 =
15,707 ft-lb/ft (§12a's toe bar).

**The joint (G8, §15g)** reads the backfilled court with no apron (S 76,808) against the
perched case:

```
0.0533 + (95,523 − 76,808) / 157,037 x 0.25 = 0.0533 + 0.0298 = 0.0831"  vs 0.125"   0.665 (0.683)
```

**Cost** (from `prices.toml`; rebar is priced as material only):

| Item | Quantity | Low–high |
|---|---|---|
| W1/E1 stems: #4 horizontals | +330.1 lb at $1.35–2.25 | $446–743 |
| W1/E1 stems: #5 verticals | +276.7 lb at $1.30–2.15 | $360–595 |
| W1/E1 stems: #6 @ 38" retired | −129.5 lb | −$162–272 |
| **W1/E1 subtotal** | +477 lb net | **$644–1,066** |
| FT-SG-S: concrete | +0.47 cy (`[concrete] footing`) | $135–219 |
| FT-SG-S: #57 bed | +2.09 cy (`[footing_bedding]`) | $104–157 |
| FT-SG-S: #5, heel bar @ 9" and the longer bars | +139.9 lb | $182–301 |
| FT-SG-S: excavation (cut, haul, backfill, cap) | +7.8 / +2.1 / +4.5 / +0.8 cy | $159–354 |
| **FT-SG-S subtotal** | | **$580–1,031** |
| **Total** | | **$1,225–2,096** |

**Graded, not adopted (owner kept the prop, 2026-11-25): retiring the porch prop.** In this option W1/E1 are cantilevers
retaining their own fill, backfilled with or before the court instead of after the porch is
framed. A trial run authored them `lateral_support="unsupported"` with 6.29' of
`unbalanced_fill`. It adds **2 engineered items**, `retaining_wall/W-SG-W1` and `/W-SG-E1`.
At active pressure on their own footings they read:

| Row | d/c |
|---|---|
| sliding | **0.907** (FS 1.654) |
| heel | 0.51 |
| toe | 0.45 |
| stem flexure | 0.23 |
| overturning | 0.24 |
| bearing | 0.23 |
| shear | 0.25 |
| native bearing | 0.57 |

Three things keep it a study:

- **At-rest is the honest basis, and the engine cannot grade it.** The W1/E1 footings are tied
  across the court by W-SG-ARCH and W-SG-BRKBM, so the walls cannot yield to active pressure.
  Authored `lateral_support="base"` on W-SG-ARCH, `retaining_system` refuses them: they lie on
  no common cycle with the strut. By hand, at-rest, the stem reads 0.28 on soil alone and 0.39
  with the E-W wind (part 1 above). Each wall's own-footing sliding would fall to about 1.65 x
  40/60 = 1.10. W1 and E1 push opposite ways, 16.7 kip each, and that thrust is carried in
  compression through ARCH and BRKBM. That is a load path to grade, not an assumption.
- **`base_rotation` goes INCOMPLETE on all four corner columns.** "A free-headed wall under a
  column is a stacked cantilever this model does not work." `column_support` then loses its
  flexible-base magnifier, and dowel tension reads 0.538, an unconservative drop from 0.551.
  So 4 items would need either an engine extension or a seal.
- **`column_support`'s soil term** would change from propped (H³/15) to a cantilever (H³/6),
  giving 0.39. The porch-strut rows would retire.

The material cost is **$0** over the adopted steel, which already gives W1/E1 a real base.
The cost is the engine work above, or a seal on 6 items.

**What retiring the prop gains in sequencing.** Court backfill would no longer wait on porch
carpentry. AN-SG-BACKFILL (b) goes, and the two side pairs fill with the court. Today the
order is placement 2, cure, porch ledgers and joists, then W1/E1 backfill. Without the prop,
the porch is framed after the court is full, from a backfilled grade.

If W1/E1 were filled with the court, their heel soil, 2 x 3 x 10.5 x 5.79 x 110 = 40,124 lb,
would add 17,253 lb of friction. Dry would read about 0.43 x 405,327 / 77,496 = 2.25. Staged
gains only if the rule fills W1/E1 first. This is not credited and needs the engine basis
change named in the sliding study's lever 5.

## Sources

Every standard and document this note rests on, collected from the citations above.
Citation style is the house style: issue year on first use (`ASCE 7-16 §29.3`),
section form after. A document is listed here only if a number in this note came
out of it.

- **ACI 318-19** — Table 20.5.1.3.1, Table 22.2.2.4.3, §11.6.1, §13.2.7.1, §14.5.2.1, §14.5.4
- ACI 318-19 Table 22.5.5.1(c), §22.5.5.1.3, §13.2.6.2, §11.6.2 as given in StructurePoint DE-Cantilever-Retaining-Wall-ACI-19-spMats v10.50 §5 (<https://structurepoint.org/publication/pdf/DE-Cantilever-Retaining-Wall-ACI-19-spMats-v1050.pdf>), its wall-shear flow chart for §22.5.3.1 (<https://structurepoint.org/publication/pdf/Wall-Shear-Strength-by-Concrete-Flowchart-Equations-ACI-318-19.pdf>), Bentley RAM Structural System help "ACI 318-19", and LADBS PC/STR/Corr.Lst.34; Tekla Tedds 2026 verification example, RC cantilever retaining wall, note i (1.2 on the heel's soil) — §7g
- ACI 318-19 Table 5.3.1 (Eq. 5.3.1a 1.4D, 5.3.1b 1.2D + 1.6L + 0.5Lr, 5.3.1c) as listed in StructurePoint DE-Special-Structural-Shear-Wall-Compressive-Stress-ACI-318-19-spColumn v10.10, Table 2 (<https://structurepoint.org/publication/pdf/DE-Special-Structural-Shear-Wall-Compressive-Stress-ACI-318-19-spColumn-v1010.pdf>) — §7h
- **ASCE 7-16** — §2.3.1
- ASTM A767, ASTM A780, ASTM C33, ASTM D422
- ACI 347R-14 §4.2.2 (wall formula, C_c; capped at wh), ACI CODE-440.11-22 (§20.2.2.3 C_E 0.85, §24.6.2 0.30 f_fu sustained, §25.4.2.1/§25.4.2.4 development, Table 21.2.1 φ, Ch. 17 not addressed), ACI 318-19 §5.3.6 / ASCE 7-16 §2.3.4 (T at 1.0), ACI 318-19 §22.3, §22.5.5.1, ASTM C578 (types), ASTM D7957, ACI 306R-16 Table 3.1 (50 °F minimum as-placed, 12"-36"), AASHTO LRFD Table 3.12.2.1.1-1 (concrete, cold climate, 0-80 °F), MnDOT LRFD Bridge Design Manual §3.10.1, ICC-ES ESR-2555 Table 1 (MASA F2), IBC Table 1806.2, Baker & Swan (1966) *Climate of Minnesota Part IV*, Kusuda & Achenbach (1965) — §11
- Owens Corning Aslan 100 GFRP rebar data sheet (OC Pub. 10022295; basis 4, bars deleted at basis 5); DuPont Styrofoam Highload 40 PIS 43-D100079-enNA; ROCKWOOL Toprock DD TDS (09-2026, §11g) and Comfortboard 80 TDS (07-2025); Hussain & Nanni, ACI SJ 120-S74 (2023) — §11
- Owens Corning FOAMULAR Tech Bulletin 10015702-C (07-2025, C578 Type X); DuPont UtilityFit PIS 43-D100997; ACI 360R-92 §6.3 (subgrade drag, neutral point); ACI 207.2R-07; ACI 231R-10; ACI 318-19 Table 21.2.1, §14.5.6; ASCE 7-16 Table C3.1-1a (8 psf partitions); IBC Table 1610.1 / 1806.2 — §11i (basis 6)
- Owens Corning FOAMULAR 400/600/1000 Product Data Sheet (PDS 07 21 13.13.OCC: ASTM C578 Type VI/VII/V, 40/60/100 psi min, minimum compressive modulus 1,800/2,500/3,700 psi by ASTM D1621, sustained load ≤ 1/3 of rating); ASTM D1621 — §11j (basis 7)
- Owens Corning FOAMULAR NGX 400/600/1000 Product Data Sheet, Pub. No. 58307-Q (06-2025: Type V 100 psi, 1000 made 1.5"/2"/3" only); Owens Corning Canada PDS 07 21 13.13.OCC (dead load ≤ 1/3, live load ≤ 1/5 of published compressive resistance; 1000 modulus 3,700 psi) — §11k (basis 8)
- Hetényi (1946) *Beams on Elastic Foundation*; ACI 318-19 §14.5.1.7, §14.5.2.1, §14.5.5.1, §19.2.2.1, §21.2.2; IBC Table 1610.1 (GM active/at rest), Table 1806.2; ASCE 7-16 §2.3.1 (0.9H resisting); ACI 360R-92 §6.3 (subgrade drag F 1.5) — §11m
- Hanna Rubber Co. 4014-E closed-cell EPDM sponge (ASTM D1056 2A0/2A1, 1.5-3.5 psi at 25%, <https://hannarubbercompany.com/p/sponge-rubber-closed-cell-4014-e>); ASTM D1056 grade ranges (<https://www.nedc.com/sponge-gaskets-astm-d1056-types-classes-grades/>); IBC Table 1806.2; Terzaghi (1955) n_h — §11l (basis 9)
- W. R. Meadows CERAMAR PDS #323 (07-2026) and DECK-O-FOAM PDS #325 (04-2026); Owens Corning FOAMULAR Tech Bulletin 10015703; ROCKWOOL Comfortboard 110 data sheet; ASTM D1056 grade table (nedc.com); ACI 209R-92; ASCE 7-16 Table C3.1-1a — §11h (WIP)
- Bowles, *Foundation Analysis and Design* 5th ed. (1997) Table 9-1 — presumed k_v, §11f
- PCA, *Design and Control of Concrete Mixtures* — α_c 5.5 × 10⁻⁶ /°F, §11c
- IBC Table 1610.1, IBC §1610.1 (surcharge added to earth pressure), IBC Table 1806.2
- Terzaghi (1954), "Anchored bulkheads" — the doubled (rigid-wall) Boussinesq strip; NAVFAC
  DM 7.02 Fig. 7-11; AASHTO LRFD Eq. 3.11.6.2-5; Jarquio (1981), as quoted in Das,
  *Principles of Foundation Engineering* — the closed-form resultant, §4c
- IRC R404.4, IRC Table R301.2(1, IRC Table R402.2, IRC Table R404.1.2(8
- MN Rules 1309.0301, MN Rules 1309.0402
