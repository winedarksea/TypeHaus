> **North-entry update 2026-09-10, second pass.** The engineered north entry adds THIRTEEN
> 12" cast piers -- five at the canopy and landing, eight under the rebuilt tiers -- each
> `(4) #5 vertical with #3 ties @ 10" o.c.`, galvanized. Column rows go to **118.6 lb #3 and
> 504.5 lb #5**, total authored steel to **4,244.7 lb**, and the ratio in §3 to **28.0 lb/cy**
> against the 26.8 recorded below.
>
> ⚠ **The first pass of that change billed the concrete and none of the steel**, because the
> cages were authored only as free-text `vertical_reinforcement`. `reinforcement_takeoff`
> reads the structured `ReinforcementSpec` and nothing else, so 3.18 cy went in with zero
> pounds against it and the ratio SAGGED to 25.74. `test_rebar_backout.py` is what noticed.
> **Author both spellings on every new cast column**: a drawing string nobody bills and a
> takeoff row nobody draws are the two halves of the same mistake.
>
> **The gate below stays closed regardless.** 4,244.7 lb at $1.05-1.35/lb is $4,457-5,730
> against a $10,000-18,000 register -- still well under half, so the rate cut is still not
> authorised and §3's conclusion is unchanged. Historic tables below describe the former
> pier scheme.

# Rebar back-out — the reconciliation, and the rate cut (TAKEN 2026-10-11)

**House:** catlin, Ramsey County, Minnesota.
**Subject:** the reinforcing-steel back-out out of the `[concrete]` and `[wall_structure]`
$/cy rates.
**Written:** 2026-09-03, by hand in a separate pass.
**Oracle for:** `takeoff/reinforcement.py`'s back-out. The steel §4 named is authored as of
2026-09-17 and billed as laid-out pieces; the rate cut is **taken** (§3, 2026-10-11).

**Status (2026-10-11): the quantity AND the dollar ship.** `[reinforcement]` prices the
laid-out bar by the pound, black and A767 apart; `[rebar_inclusive]` is `false` for both
sections; and every $/cy row that held steel had its material half re-anchored without it
(decision #86, superseding #75's closed gate). Re-anchored, not netted to zero: the total rose
by about $8,000-12,900, because the old rates under-read both the 5,000 psi mix and the steel
(§3). Everything below §3's new head is the record of how the gate stood until then.

Worked by hand in a separate pass, in the discipline every calculation in this repo is held
to: *a back-out that only agrees with itself is not verified.*

---

## 1. What is billed today

**2026-11-20b: 843 pieces, 5,241.0 lb** (addendum 2026-11-20b). The garage's five STHD bars
leave with its straps; the two SSTB16 anchors take C-C-2026 p. 43's bar: foundation wall #4
**297 → 294 pieces, 1,654.7 → 1,644.8 lb**; every other row as pinned on 2026-11-10. 45.0 lb/cy
over §2's re-read 116.54 cy.

**2026-11-20: 846 pieces, 5,250.9 lb** (addendum 2026-11-20). One derived #4 bar per cast-in
STHD (ESR-2920 §4.2): foundation wall #4 **283 → 297 pieces, 1,610.1 → 1,654.7 lb**; every
other row as pinned on 2026-11-10. 45.1 lb/cy over §2's re-read 116.54 cy.

**Active KDAT variant, 2026-09-30.** The east roof supports are 6x6 KDAT posts on
`PT-BW-PE`/`-PNE`, not continuous cast columns `PT-BW-RE`/`-RNE`. The pinned-pier
scheme removes 21 #3 ties and 18.7 lb from the column tie row; the #5 row keeps
80 pieces but loses 73.0 lb of cut length. All other schedule rows are unchanged
from the immediately preceding 6,471.4 lb takeoff. `tests/test_rebar_backout.py`
pins the current row values: **1,127 pieces, 6,379.7 lb** (45.1 lb/cy against the
141.45 cy concrete denominator). The price back-out gate remains closed
by the decision in §3.

**2026-10-31 (decision #107):** `SL-B-FLOOR` stops at its flush strip footings (−2.51 cy,
billed twice before) and `SL-M-DECK` at `W-M-E1`'s band body (−0.90 cy), so its 65 beam bars
each lose 6" at the east bearing: slab #4 576.9 → **562.5 lb**, #5 410.1 → **398.6 lb**,
total **6,560.2 lb** over **137.39 cy** (§2, the engine's own filter), **47.7 lb/cy**. The
same day its 22 rib bars took 180° hooks into both bearings (`rebar_layout_basis.md` §5):
44 × 6.872" = +26.3 lb, slab #5 → **424.9 lb**, total **6,586.5 lb** (47.9 lb/cy). The
table below is the older 6,717.9 lb schedule.

The detailed layout table below records the earlier cast-column pass; its pieces and
weights are historical and must not be read as the active KDAT purchase schedule.

`haus takeoff houses/catlin`, section `reinforcement`, **as laid out** (decision #75,
2026-09-17). Lengths are **cut** lengths — placed + laps + hooks, by counted piece — so laps
no longer ride in `[waste]`; chairs, bolsters and tie wire still ride inside the $/lb rate.
Pieces are what gets cut; bars are runs (a lapped run is one bar in two pieces).

| scope | bar | coating | pieces | bars | placed | lap | hook | cut | weight |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| column | #3 | hdg-a767 | 144 | 144 | 287.5 | 0.0 | 182.2 | 469.7 LF | 176.6 lb |
| column | #5 | hdg-a767 | 88 | 88 | 490.1 | 91.9 | 28.1 | 610.1 LF | 636.3 lb |
| footing | #4 | hdg-a767 | 30 | 30 | 407.3 | 0.0 | 0.0 | 407.3 LF | 272.1 lb |
| footing | #5 | hdg-a767 | 154 | 154 | 949.0 | 0.0 | 0.0 | 949.0 LF | 989.8 lb |
| foundation wall | #3 | hdg-a767 | 49 | 49 | 171.5 | 0.0 | 37.5 | 209.0 LF | 78.6 lb |
| foundation wall | #4 | hdg-a767 | 311 | 311 | 2,089.4 | 505.0 | 3.4 | 2,597.9 LF | 1,735.4 lb |
| foundation wall | #5 | hdg-a767 | 145 | 145 | 1,330.4 | 13.8 | 70.3 | 1,414.5 LF | 1,475.3 lb |
| foundation wall | #6 | hdg-a767 | 10 | 10 | 86.2 | 0.0 | 0.0 | 86.2 LF | 129.5 lb |
| | | | **1,216** | | | | | | **6,717.9 lb** (before the three black slab rows left, see 2026-11-01) |

**Checked by hand, not only by the machine.** Three elements in these rows are laid out bar
for bar in `notes/rebar_layout_basis.md` and reproduced by `tests/test_rebar_layout_oracle.py`:
`FT-SG-S`'s mat (142.37 + 142.37 lb of #5, 78.16 lb of #4 — part of the footing rows),
`W-SG-S`'s stem (383.10 lb of #5 verticals continuous from the footing, 266.64 lb of #4
horizontals and SW corner bars in 32 pieces) and `PT-SG-COL`'s cage (40.66 lb #5, 15.94 lb #3).

**2026-09-20, +27.1 lb: 6,608.0 → 6,635.1 lb.** Both canopy columns' bases went onto one
plane at -10'-2" (`entry_column_base_fixity.md` §6a), which is 5'-5 9/16" more 12" round shaft
between the two — five more #3 ties (139 → 144 pieces) and 21 lb on the #5 verticals, which
stay 80 pieces and simply get longer. 0.15 cy of concrete came with it, so the ratio is
unmoved at 46.1 lb/cy.

**2026-09-20, +32.5 lb: 6,635.1 → 6,667.6 lb — and it is 8 PIECES, not a length.** `PT-BW-W`
and `PT-BW-GW` joined `north_entry_frame._MOMENT_PIERS`, so each takes `ENTRY_MOMENT_CAGE`'s
base dowel at every vertical — four #5 apiece, 80 → 88 pieces — where it had `ENTRY_PIER_CAGE`
and no dowels at all. They had carried the same base moment as their east twins since
`pier_basis._base_moments` began splitting the landing's lateral case over four fixed columns;
nothing had made them dowel it, and nothing said so because `BM-BW-SCSILL`'s unpriced line load
kept both records in `deck_post._detailing_only`, which never reaches dowel anchorage (see
`entry_column_base_fixity.md` and `north_entry_piers.md`). The 12" pads that develop the dowels
are **0.073 cy** of concrete and move no row here. Ratio 46.1 → 46.3 lb/cy.

**2026-09-21 (second pass), −18.3 lb, no pieces: 6,736.2 → 6,717.9 lb.** `W-SG-BRKBM`'s
bottom row stops at the `FT-SG-W1`/`-E1` court faces (u 42"/198") where the dowels take over,
instead of running on to u 2"/238", 40" into footings poured a placement earlier: 3 × 2 × 40"
= 20.0 LF of #5 (−20.9 lb) that could never have been placed. Its top row now reaches the far face
of `W-SG-W1`/`-E1` less their 3" cover (u −3"/243"), where the note's ℓdh 9.00" is measured,
instead of stopping 2" past each wall's axis: 3 × 2 × 5" = +2.5 LF (+2.6 lb). The hooks turn
UP into the walls (`BarSpec.hook_turn`); a hook's cut length does not depend on its turn.

**2026-09-21, +64.8 lb and 10 pieces: 6,671.4 → 6,736.2 lb.** `W-SG-BRKBM` closed its end
anchorage (`sunken_garden_veneer_beam.md` §6e/§6g): two closed #4 hook ties at each hooked
top-y end (4 pieces, +11.6 lb) and three straight #5 dowels per end cast into
`FT-SG-W1`/`-E1` with a class B lap (6 pieces, +53.2 lb, the 13.8 LF of #5 lap).

**2026-09-20, +3.8 lb: 6,667.6 → 6,671.4 lb.** The four balcony corner columns' dowels now
author `embedment=24"` into `W-SG-W1`/`-E1`, and the layout lays that rather than ld: 16
dowels × (24 − 21.21)" = 44.6" = 3.7 LF of #5 at 1.043 plf (`balcony_moment_columns.md` §11c).

**Revised on 2026-09-17 after a detailing review: 6,730.3 → 6,608.0 lb, −122.3 lb**, row by row:

* **Court stems (−296.7 lb across #5/#6):** #6 @ 10" with lapped #6 dowels became #5 @ 7"
  continuous from the footing on a foot (`sunken_garden_court_free_body.md` §6b — a #6
  could not develop in the 12" footing). The #6 row keeps only `W-SG-W1/E1`'s braced #6 @ 38".
* **Wall horizontals (+273.5 lb #4):** hooks into the neighbour gave way to 101 corner and
  splice bars (360.2 lb, the 505.0 LF of lap), laps at the IRC R608.5.4(1) length; 40' stock
  removed the stock laps on the court rows.
* **Overlapping footings (−67.2 lb):** `FT-SG-W2/E2` no longer lay a second mat in the 42"
  squares `FT-SG-S` already reinforces.
* **A767 tie bends (+6.1 lb #3 hdg):** ties bent before galvanizing bend at 6 db.
* **Deck (−47.7 lb black):** stirrup tops sit under the cap's top mat; 40' stock removes the
  top-y laps.
* **Pier dowels (+9.7 lb #5):** each now laps a full lap above the underside of the verticals
  it laps, and rests on the base's bottom mat.

**What moved from 3,514.7 lb to the first layout's 6,730.3, and why: +3,215.6 lb in three parts.**

* **Newly authored steel (§4 closed): +2,899.9 lb.** The basement's R404.1.2(1) horizontal
  rows and the 12" east walls (`notes/basement_wall_horizontal_steel.md`); the garage ICF
  stems at #4 @ 16" each way; `W-SG-BRKBM`'s beam cage (`sunken_garden_veneer_beam.md`
  §3–§4a); `SL-M-DECK`'s BuildDeck schedule — the whole `slab` scope, black bar because
  `DECK_CAP_MIX` says so; and dowels on the three retaining stems and the eight moment
  columns. Every dowel is counted here, laps and feet included.
* **Laps and hooks on the steel that was already authored: +110.5 lb** (24.8 lap, 85.7
  hook). They rode in `[waste]` before. Most of it is the columns' 135° tie hooks and the
  6" overlap on every circular tie.
* **The fencepost, on the same steel: +205.2 lb** of placed length. Spacing is a maximum, so a
  run of `L` takes `ceil(L/s) + 1` bars where `area / spacing` read `L/s` — up to two bars a
  run, which `tests/test_rebar_layout_vs_area.py` holds the layout to. The retaining
  horizontals' move to #4 @ 16" each face (D11, same area/spacing pounds as #4 @ 8") is
  inside this figure: two faces take two end rows.

### History: the area/spacing era (2026-09-03 → 2026-09-17)

The table below and every paragraph down to §2 describe the takeoff as it was billed
**before** the layout — `area / spacing`, net of laps. Kept as the record of how each row
moved; the numbers are superseded by the table above.

| scope | bar | coating | length | weight | elements |
|---|---|---|---:|---:|---|
| column | #3 | hdg-a767 | 277.5 LF | 104.3 lb | all twelve cast columns, ties |
| column | #5 | hdg-a767 | 430.4 LF | 448.9 lb | all twelve cast columns, verticals |
| footing | #4 | hdg-a767 | 343.6 LF | 229.5 lb | all five `FT-SG-*` strips, longitudinal |
| footing | #5 | hdg-a767 | 1,030.9 LF | 1,075.2 lb | all five `FT-SG-*` strips, mat top + bottom |
| foundation wall | #4 | hdg-a767 | 720.5 LF | 481.3 lb | `W-SG-W2/E2/S` horizontal |
| foundation wall | #5 | hdg-a767 | 210.0 LF | 219.0 lb | the eight 8" basement runs |
| foundation wall | #6 | hdg-a767 | 636.8 LF | 956.5 lb | `W-SG-*` verticals |
| | | | | **3,514.7 lb** | **1.76 ton** |

**The footing mat row gained 37% on 2026-09-10 and then changed bar size, later the same
day, for -1,164 lb.** `FT-SG-W1`/`E1` were 84" and plain, and the engine grades a footing's
own flexure only on the retaining set, so their 3'-0" plain cantilever — under the two walls
carrying the balcony's four moment-fixed columns — had never been run at all. Run, it does
not pass: the HEEL alone is Mu 7,265 against a plain 12" strip's 3,536, **d/c 2.05**
(`sunken_garden_court_free_body.md` §7h; 8,303 and 2.35 until 2026-12-25), and
that row needs no assumption about the bracing credit because §7c's convention drops the
upward pressure under the heel. **The mat is still owed.** What changed is the bar: all five
strips narrowed 96" → 84" centred, which took 22% off the toe moment and brought `#5 @ 12"`
from d/c 0.90 to 0.70, so the mat came down from `#6 @ 10"`. `#4 @ 12"` is not available
below it — it fails flexure and falls under ACI 318-19 §7.6.1.1's `0.0018 Ag`.

**Note the row is keyed on the BAR**, so this reads as a schedule *shape* change rather than
a value one: the `footing #6` row is gone and a `footing #5` row is new. It does not merge
with the `foundation wall #5` row; scope keeps them apart.

**The court also shortened 28'-0" → 26'-0" in the same pass**, which is where the rest of the
-1,313 lb comes from: `W-SG-W2`/`E2` lose 2'-0" each, so 4'-0" comes off the retaining run
and off two of the five footing strips.

**Both `foundation wall` rows moved again on 2026-09-05 — the slot closure — and again no
schedule changed.** `W-B-S4` grew 10" west when the south wall's split came off the retaining
wall's axis and onto 27'-2" (`storeys/basement.py`, N-B-S3): 10" of `#5 @ 41" o.c.` 8" wall
where there had been 10" of unreinforced curb, +2.0 LF / +2.1 lb. And `W-SG-W1`/`W-SG-E1` each
ran 3 13/16" north to close the slot against the house (`params/sunken_garden._y_wall_end`),
which is 1.9 LF more `#6 @ 38" o.c.` on the two porch side walls, +2.8 lb. Same bars, same
spacings, more wall — the arithmetic is `area / spacing` in both directions.

**The two `foundation wall` rows have now lost 186.0 lb across three moves, and no schedule
changed.** First the three retaining footings rose 9" so their tops could become the
court's walking surface (`params/sunken_garden._wall_bottom`), shortening the stems above them
10.37' -> 9.62'; then the run was capped at 36" out of the yard (`SPEC.retaining_top_ft`,
derived from site grade), taking another 4" off the top and the stem to 9.2865'. Then on
2026-09-10 all five court walls came flush with the porch datum at 0'-0" — one form height
— taking the last 2" and the stem to 9.1198', which is a further -9.5 lb on the #4 row and
-17.1 lb on the #6. Steel authored as a SPACING is `area / spacing`, so a foot off a 57'-0"
run of wall is 4.75 sf of plane gone from both the horizontal (#4) and the vertical (#6)
mats. The bar sizes and
spacings are exactly what §6 and §7 of `sunken_garden_court_free_body.md` selected — and both
are still the selection at the new demand, which that note's §6 works through; there is simply
less wall.

`column #5` gained 4.9 LF / 5.1 lb on 2026-09-03 and gave it back on 2026-09-05. The court
dropped 7 1/4" and `_pier_bell_bottom_ft` followed it down, so both belled piers' shafts — and
the four #5 verticals in each — grew by exactly that step; when the court came back flush the
bells came back with it. The bells have never moved relative to the beam soffits they carry;
the ground moved, twice.

**Nine rows became seven on 2026-09-03, and not one pound moved.** `PIER_CONCRETE_12` was
given a real `ConcreteSpec`, and `bar_coating` is a property of the POUR, so the 149 lb in
`PT-SG-COL` and the four breezeway piers went from black to A767 with it. **Every bar in this
house is now galvanized**, which is the 2026-09-02 owner call reaching the last exterior cage
that black steel was still specified for.

**"Galvanized" means either standard, as of 2026-09-12.** The BOM key stays `hdg-a767` — the
model states the heavier baseline and `[reinforcement]` is empty, so no pound and no dollar
moves — but the spec now accepts **ASTM A1094** (coated stock, bent after coating) equally
with A767 after fabrication, the fabricator naming the route on the order
(`notes/balcony_moment_columns.md` §7). A backout reading this table should not treat the
key as a purchase decision.

That is a durability result and not only a tidier table. Black and galvanized bar in
electrical contact inside one pour is a dissimilar-metal couple — an anode, a cathode, and an
electrolyte as soon as moisture reaches them — and the standard advice is to use one material
throughout rather than to detail the isolation. The couple did not exist here yet, because the
black cages happened to sit in unreinforced pours with nothing to lap to. It would have
existed the day somebody authored a dowel.

The derivation for a spaced bar is `length = area / spacing`, which is the whole of it: a
bar every `s` inches across a plane of area `A` is `A/s` of bar whichever way it runs,
because the run length cancels. Column cages are `count x height`; ties are
`ceil(height/spacing) x pi x (d - 2 cover - tie diameter)`.

## 2. The concrete it sits in

Taken by the machine's own filter rather than by hand, so it is reproducible and so a
later reader gets the same number: every `structural_solids` row of category
footing/slab/pad/column **whose STRUCTURE layer material is `concrete`**, plus every
`wall_structure` row of material `concrete`. `tests/test_rebar_backout.py` recomputes it.

```
beam     SUNKEN_GARDEN_GRADE_BEAM_12            0.67
column   PIER_CONCRETE_12                       0.36
column   PIER_CONCRETE_14                       1.09
column   SUNKEN_GARDEN_COLUMN_12                0.89
footing  COURT_FOOTING_12                      19.12
footing  FOOTING_25                            10.07
footing  FOOTING_EXPOSED_25                     3.47
pad      PIER_BASE_12                           0.80
pad      SLAB_THICKENED_PAD                     0.07
slab     ENTRY_STEP_TIER                        1.86
slab     GARAGE_SLAB_ON_GRADE                   5.43
slab     GARDEN_COURT_SLAB                      1.06
slab     HP_PAD_ON_GRADE                        0.73
slab     SLAB_FLOOR                            10.69
                                     solids   56.31 cy

BASEMENT_8                                    18.11
SUNKEN_GARDEN_WALL_DRAINED                    17.11
BASEMENT_10                                    8.89
GARAGE_ICF_6                                   7.90
SUNKEN_GARDEN_WALL                             7.06
SG_VENEER_BEAM_14                              0.99
GARDEN_CURB_6 + SAUNA_LINER_ON_GARDEN_CURB     0.17
                                      walls   60.23 cy

                                      TOTAL  116.54 cy
```

**Re-read 2026-11-20, and it had been stale since 2026-11-05:** `W-B-E1`/`-E2` went to a 10"
pour the evening the strips widened (`a754a0c7f`), `BASEMENT_12` 10.67 -> `BASEMENT_10` 8.89
(−1.78), and the slab that stops at them gained 0.03 (10.69 -> 10.72): 116.50. On 2026-11-16
`PD-B-WELL` (`SLAB_THICKENED_PAD`, 16" x 24" x 8", 0.07) went in under the well posts and took
its 4" of slab footprint back out (−0.03): **116.54 cy**. Within the test's 2% all along, so
nothing flagged it until the STHD bars pushed the ratio past its own 2%.

**Re-read 2026-11-05 (IRC Table R403.1(1)):** the house strips went 20" x 8" -> 25" x 10"
(15" under the four garden-end strips); `FOOTING_25`/`_EXPOSED_25` 8.09 -> 13.54 cy, and the
slab, which stops at them, 11.45 -> 10.69. 113.49 -> **118.25 cy**.

**Re-read 2026-11-01 (decision #112):** `DECK_EPS_INT` (17.24 cy, the whole 56,700 in2 x
14.1875" prism) and `FOUNDATION_WALL_12_INT` (6.57 cy; `W-B-CS2`/`CN2`/`CN` are framed 2x6
walls now) left; 137.30 -> **113.49 cy**. The older figures in this section are history.

**Re-derived 2026-09-15, and the table above had gone badly stale — most of it was not this
change.** `PORCH_FOOTING_84`, `RETAINING_FOOTING_96`, `GARAGE_STEP_6` and the footing-hosted
`PIER_BASE_12` are all gone as assembly names; the court's retaining work split
`SUNKEN_GARDEN_WALL` into a drained and an undrained assembly and added a grade beam; the
entry's four cast stair tiers arrived as `ENTRY_STEP_TIER`. Re-read off the machine's own
filter rather than patched row by row, which is the only way a table like this stays true.

**Of the 5.20 cy that left the total, 3.95 is the garage going to STONE.** 2024 IRC R403.5
permits a consolidated crushed-stone footing under a nonretaining cast-in-place foundation,
and catlin's nine garage strips are now built that way (`params/foundations.py`,
`code.R403_5_crushed_stone_footings`). They leave this denominator **because they are no
longer concrete**, and they took no steel with them: `_GARAGE_FOOTING` never carried a
`ReinforcementSpec` and was graded plain under ACI 318-19 §14.1.4. So this is 3.95 cy of
unreinforced concrete leaving the bottom of the ratio, which moves it UP — the first change
in this note's history to improve the ratio by removing concrete rather than by finding
steel, and the one direction that is not a hiding place.

**2.32 cy came out on 2026-09-05's second pass, and every yard of it was concrete poured on
top of something.** `SUNKEN_GARDEN_WALL` -1.20 (4" off five wall tops at the 36" cap, 8" off
the two porch walls' bottoms); `GARDEN_COURT_SLAB` -0.64 (`FO-SG-TOE-N-W/E` void the rim over
the porch strips, which are the court's walking surface now like the other three, and the
W/E toes were extended 6" north to the footings they are cut for); `PORCH_FOOTING_84`
-0.44 (FT-SG-W1/E1 back to the shared 12" from a one-off 13"); the two column rows -0.04
(shafts 7 1/4" shorter as the bells came back up to 42"). The excavation fell further than
the pour did: 9" across the whole under-porch footprint, and the same 9" off `DRW-SG-MAIN`.

**`GARDEN_COURT_SLAB` is 1.32 cy and the court has moved four times under it.** It fell
5.75 -> 3.96 on 2026-09-03 when the court dropped 7 1/4" for a flood step and the floor
became a **rim** around an open field, with `GARDEN_STOOP` adding 0.53 back as the
door's landing. On **2026-09-05 the court came back flush** (`court_step_down_in` -> 0, one
riser at D-B-SUNKEN instead of two): the stoop is retired, `FO-SG-ARCH` is retired with it —
`W-SG-ARCH`'s top is now the rim's underside, so the slab bears on the beam rather than
being cut around it — and only `FO-SG-FIELD` and `FO-SG-BRKBM` still void the pour. The
belled piers did NOT follow the court up; they are pinned at their augered elevation and
simply carry 49 1/4" of cover instead of 42" (params/sunken_garden `_pier_bell_bottom_ft`).

**Then, later on 2026-09-05, it halved: 3.92 -> 1.95 cy.** The three retaining footings rose
9" so that their tops ARE the court's walking surface, and `FO-SG-TOE-W/E/S` void the rim
over all three. What is left of the pour is the porch bay and the beam's own line. The SLAB
ITSELF was deliberately NOT deleted: `resolve/site_earth`, `egress._landing_surfaces`,
`server/space_summary` and `_frost_protection_footprints` all gate on `category == "slab"`,
and voids are invisible to the first two, so `SL-SG-FLOOR`'s outline still spans the whole
court while its volume bills net. The 1.97 cy that came off is concrete that was being poured
on top of footings, over fill, for nothing.

**On 2026-09-10 the court went 28'-0" → 26'-0" and the strips 96" → 84", and the rim went
UP.** Those two move the rim in opposite directions and the second wins: the court's outline
loses 38 sf, but each toe void's reach falls from 4'-6" to 3'-6" a side, which hands back more
rim than the shortening takes: **1.11 → 1.32 cy**. The court is now **494 sf** with a
**160 sf** field and a 3'-0" concrete walking rim on three sides where it was 4'-0". The net rim polygon's intersection
with every `FT-SG-*` footprint is still 0.000 sf, and since this pass that is **asserted**
(`test_retaining_court.py::test_the_net_rim_laps_no_footing`) rather than measured by hand.

`SG_VENEER_BEAM_14` (1.10 cy) is the veneer's grade beam, new 2026-09-05, and
`FOUNDATION_WALL_12_INT` grew 5.25 -> 6.57. `SL-SG-FIELD` — now **8.91 cy** of sand, gravel
and fabric, the USGA profile having gone from 12" to 18" the same day — does **not** appear
above and must not be added to it: this filter takes a STRUCTURE layer of material
`concrete`, and `GARDEN_PUTTING_GREEN` has neither.

**Two things the filter tells you that a hand count would have hidden.**

`DECK_EPS_INT` is in there at **18.37 cy** — the largest single pour in the house, and
one whose steel is billed at zero (§4 item 3). It is 12% of the concrete and it is exactly
the hole.

And **the denominator grew by 6.54 cy on 2026-09-03 without a cubic inch of concrete being
added to the building.** This filter can only count a pour whose assembly confirms it is
concrete, and three sets of real pours named no assembly at all: the two court porch
strips `FT-SG-W1/E1` (5.71 cy), the two belled pier footings (0.57), and the four breezeway
pads (0.26). They now name `PORCH_FOOTING_84` and `PIER_BASE_12`, so they are
counted — and **the rebar ratio in §3 got worse, 28.2 to 27.0 lb/cy, which is the honest
direction.** What was found was more unreinforced concrete, not more steel. A gap that
flatters a ratio by hiding from it is the worst kind.

(Giving those 13 pours their mixes moved the estimate by **+$4.50** on a $15,867 footing
line — per-group rounding as one group split into three — and changed no quantity anywhere.
A specification change should cost nothing, and this one did.)

## 3. The rate cut — OPEN since 2026-10-11

Decision #86 reverses #75 D14 on purpose. The owner's two rules: **re-anchor, don't net to
zero** — rebuild each row's material half from what is actually sourced, minus the bar — and
**$/lb is material only** (fabricated bar + chairs + tie wire); placing labour stays in the
labour residuals.

**Where the steel sits** (`reinforcement_by_host` joined to the price rows, 6,586.0 lb):

```
row                                   cy      lb     lb/cy   bar
footing (COURT_FOOTING_12 only)     19.09   1,700.8   89     #4/#5 HDG
column:PIER_CONCRETE_12              1.45     332.3  229     #3/#5 HDG, moment-pier dowels incl.
column:SUNKEN_GARDEN_COLUMN_12       0.90     261.1  290     #3/#5 HDG
slab:DECK_EPS_INT  (414 SF)         18.37*  1,224.3   —      #3/#4/#5 BLACK, 2.96 lb/SF
BASEMENT_12                         10.67     101.5   9.5    #4 HDG
BASEMENT_8                          18.11     554.0  30.6    #4/#5 HDG
GARAGE_ICF_6                         7.90     604.8  76.6    #4 HDG
SUNKEN_GARDEN_WALL                   7.06     129.5  18.3    #6 HDG
SUNKEN_GARDEN_WALL_DRAINED          17.11   1,599.2  93.5    #4/#5 HDG
SG_VENEER_BEAM_14                    0.99      78.5  79.3    #3/#4/#5 HDG
                                           -------
                                            6,586.0          (* gross prism; billed per SF)
```

No steel: `pad:PIER_BASE_12` (the moment piers' dowels into it are hosted by the column, and
bill there), `beam:SUNKEN_GARDEN_GRADE_BEAM_12`, the bare `slab` row and every FRC flatwork
row (fibre only), `FOUNDATION_WALL_12_INT` and the two curbs (merged, steel-free). Those rows
are untouched; the pad and the grade beam lost the "same band as" link to rows that moved.

**The $/lb rates** (`[reinforcement]`, sources dated there): black #3 $1.15-1.65, #4
$1.00-1.40, #5 $0.95-1.30, #6 $0.90-1.25; A767 HDG +$0.35-0.85 on each. The old "+$0.30/lb"
was a mill-list premium; galvanizing after fabrication is $0.20-0.50/lb at the kettle (AGA)
plus round-trip freight and a lot minimum spread over a few small lots.

**The reconciliation** (`scripts/price_delta.py`, section subtotals, before tax ladder):

```
                                     low          high
[reinforcement]  6,586 lb        +8,322.85    +13,486.06
  black  1,224.3 lb              +1,239.39    + 1,732.34
  HDG    5,361.7 lb              +7,083.46    +11,753.72
[concrete]                         −883.97     −1,633.85
  column:SUNKEN_GARDEN_COLUMN_12   −544.50     −  954.00   cage out
  column:PIER_CONCRETE_12          −245.05     −  464.00   cage out
  slab:DECK_EPS_INT                −310.50     −  621.00   bar out, placing stays
  footing                          +216.08     +  405.15   5,000 psi mix re-read
[wall_structure]                   +515.64     +1,085.01   5,000 psi mix + ties re-read
                                 ---------    ----------
net                              +7,954.52    +12,937.22
every other section                   0.00          0.00
```

**Why the total rises.** The old material halves were "Twin Cities ready-mix $180-200 plus
rebar". The house pours 5,000 psi with macro fibre (and air on EXPOSED_MIX), which sources
at $193-235, so the mix was under-read by about what the implied steel was worth. Netted the
other way, the implied steel was ~$15-50/cy in the split rows (~$1,200-4,000 over their
81 cy), plus the column cage lines (~$600-1,000) and the deck's bar line. That is perhaps
$2,500-6,500 in all, against $8,300-13,500 of bar actually billed. The difference is the 6,586 lb nobody priced
until the layout counted it, plus the HDG premium. It is not a new cost. The register's
$10,000-18,000 (`[allowances]` note) brackets the result's upper half.

**The gate history**, kept for the record:

```
billed          5,241 lb / 116.54 cy   =  45.0 lb/cy   (2026-11-20b, garage STHD bars out, two SSTB bars in)
  was           5,251 lb / 116.54 cy   =  45.1 lb/cy   (2026-11-20, ESR-2920 STHD bars; §2 re-read)
  was           5,206 lb / 118.25 cy   =  44.0 lb/cy   (2026-11-10, Ufer bar; 44.7 over the true 116.54)
  was           6,718 lb / 143.93 cy   =  46.7 lb/cy   (2026-09-21, veneer beam bottom row stops at the dowels)
  was           6,736 lb / 143.93 cy   =  46.8 lb/cy   (2026-09-21, veneer beam hook ties + dowels)
  was           6,668 lb / 143.93 cy   =  46.3 lb/cy   (2026-09-20, west landing pair doweled)
  was           6,635 lb / 143.86 cy   =  46.1 lb/cy   (2026-09-20, canopy bases deepened)
  was           6,608 lb / 143.71 cy   =  46.0 lb/cy   (2026-09-17, detailing review)
  was           6,730 lb / 143.58 cy   =  46.9 lb/cy   (2026-09-17, laid out, §4 authored)
  was           3,515 lb / 143.58 cy   =  24.5 lb/cy   (2026-09-15, garage to stone)
  was           3,515 lb / 147.64 cy   =  23.8 lb/cy   (2026-09-10, second pass)
  was           4,828 lb / 152.69 cy   =  31.6 lb/cy   (2026-09-10, first pass)
  was           3,992 lb / 148.78 cy   =  26.8 lb/cy
register ~5 t  10,000 lb / 143.58 cy   =  69.6 lb/cy
```

**2026-09-17: the ratio nearly doubles, 24.5 → 46.9 lb/cy, with no concrete moved.** §1 says
where the 3,215.6 lb came from — mostly steel that existed in the building and was authored
nowhere, plus laps and hooks leaving `[waste]`. 46.9 now sits inside the 40–80 lb/cy a lightly
reinforced residential foundation runs, which is the sanity check this section asked for.

At $1.05–1.35/lb, **6,718 lb is $7,054–9,069** (6,668 lb was $7,001–9,001) (6,730 lb was $7,067–9,086 before the
2026-09-17 detailing review): still under the register's $10,000–18,000,
though no longer by half. **The gate stays closed, and from today that is a DECISION rather
than an arithmetic result** (decision #75 D14; reversed by #86 on 2026-10-11, above). The price back-out is out of the layout's
scope: `[reinforcement]` stays empty, `[rebar_inclusive]` stays `true`, and
`tests/test_rebar_backout.py` pins that as a closed-by-decision constant tied to this
section. It no longer asserts a dollar figure, so a future authoring pass that lifts the
tonnage into the register's band does not open the gate by accident. Opening it is §5's
one-commit rate cut, taken on purpose.

The paragraphs below are the area/spacing era's record and keep their numbers.

**+0.7 lb/cy on 2026-09-15, and the numerator did not move at all.** 3.95 cy of the garage's
unreinforced footings stopped being concrete (§2), so the same steel now sits in less of it.
Worth saying plainly because every other movement in this note came from finding or losing
STEEL: this one is the denominator alone, it is arithmetic rather than a discovery, and it
must not be read as the gap in §4 closing.

**The second pass took the ratio DOWN 7.8 lb/cy, and it is the one sag in this note that is
not a hiding place.** -1,313 lb against only -5.05 cy, because the larger half of it is a bar
size coming down (`#6 @ 10"` → `#5 @ 12"` on five strips) and a bar size removes steel and no
concrete at all. The 25.74 sag below was steel that existed and the takeoff could not see.
This is steel that is not there, because §7e of `sunken_garden_court_free_body.md` re-ran the
toe at its new 3'-0" length and found the bigger bar carrying 43% of unused capacity.

At a black-bar material price of $1.05-1.35/lb, **3,515 lb is $3,691-4,745.** The allowance
register (the cost-options study, `prices.toml` `[allowances]`) carries rebar at
**$10,000-18,000**, and the plan's acceptance condition is explicit:

> If the new section's subtotal lands outside $10,000-18,000, either the takeoff or the rate
> is wrong.

It lands at less than half. **So the rate cut is not authorised, and this is the check
working rather than failing.** Cutting the full embedded rebar out of the $/cy rates while
billing 42% of the steel would make the estimate FALL by the difference — the "an unpriced
type drops from the BOM and the saving looks real when it is an artifact" hazard, arriving
from the other direction and for about $6,000.

24.5 lb/cy is also low on its own terms, and lower than it has been. A lightly reinforced
residential foundation runs 40-80 lb/cy; the register's ~67 sits inside that and this house
— with three retaining walls at `#6 @ 10"` vertical and a mat both ways under five strips —
has no business being below it. The 2026-09-05 footing rise moved the ratio 27.3 -> 26.8 and
it moved BOTH terms: 119 lb of steel and 3.5 cy of concrete came out together, and the ratio
fell because the concrete that left (the rim's voided 2 cy) carried no steel at all.

**The gap is still the unauthored steel §4 lists and not this cut** — the basement walls'
horizontals, `GARAGE_ICF_6`'s bar size, `SL-M-DECK`'s cap schedule (since gone with the deck,
decision #112). But the cut has eaten the
margin this figure had, and the next DESIGN reduction in steel is the one to look at twice
rather than wave through. **The saving is also invisible in `haus takeoff`**, by design:
`[reinforcement]` in `prices.toml` is empty and `[rebar_inclusive]` declares the $/cy rates
already contain the steel, so pricing a bar is a hard error. The 1,313 lb is real in the yard
and worth nothing in the estimate until §5's rate cut happens.

## 4. Where the missing ~2.9 tons is

> **CLOSED 2026-09-17 (decision #75).** Items 1–3 are authored, and item 4's dowels bill
> wherever they are authored as role `dowels`: the three retaining stems and the eight moment
> columns. The rest of this section is the record of the gap as it stood.
> 1. Basement horizontals: `_B8_STEEL` / `_B12_STEEL`, three #4 rows each
>    (`notes/basement_wall_horizontal_steel.md` §1–§2).
> 2. `GARAGE_ICF_6`: `_ICF_STEM_STEEL`, #4 @ 16" each way; `MasonrySpec.rebar_spacing` retired
>    (same note, §3).
> 3. `SL-M-DECK`: the BuildDeck row's schedule, with the rib module read off detail sheet 5E
>    (`params/main_deck.py`).
> 4. Dowels: L-bars, hooked below and lapped class B above (`rebar_layout_basis.md` §3). The
>    plain pours in item 5 and 6 are unchanged, and `W-SG-ARCH` joins §7's plain-by-design list.

Every item here is a **modelling** gap, not a design one. The steel exists in the building;
the model has nowhere to state it, or states it in a form nothing can read.

1. **Horizontal temperature-and-shrinkage steel on the basement walls** — 8 runs of 8" wall
   and the 12" east wall, ~28 cy. None is authored anywhere in this house, and none was
   invented when the vertical steel was migrated to `ReinforcementSpec`: adding a schedule
   nobody wrote would put tonnage into the estimate on a judgement rather than a decision.
   At ACI 318-19 §11.6.1's rho 0.0020 this is roughly as much again as the vertical.
   **Probably the single largest item.**
2. **The garage ICF stems' vertical steel**, `GARAGE_ICF_6`, 8.82 cy. Stated only as
   `MasonrySpec.rebar_spacing = 16"` — a spacing with **no bar size**, which is not a
   readable schedule. That field is marked superseded and read by nothing.
3. **`SL-M-DECK`'s cap steel — MOOT 2026-11-01 (decision #112): the deck and its bars are
   gone; see the last addendum. The record follows.** This item
   used to read "the model carries no rib width or spacing for the EPS T-beam form, so the
   flexural schedule cannot be derived and was not guessed". It no longer has to be derived:
   **BuildDeck publishes the schedule with the row**. The BuildDeck Design, Engineering and
   Installation Manual (BuildBlock, 2022), 10" deck / 4" cap, 2-#5 beam-bar row names
   **2-#5 in each beam rib, #3 stirrups over 4'-0" at each end at 5" o.c., and slab
   reinforcement as a 12"x12" grid of #4**. That row is quoted verbatim onto
   `SL-M-DECK.published_span` (`params/main_deck.py`) and graded by
   `structural.slab_published_span`, so it is in the model as a *read* already.
   **What is still open is the AUTHORING.** Turning the schedule into a `ReinforcementSpec`
   on the slab moves real tonnage into the estimate and lands in the middle of §3's back-out
   arithmetic, which is why it was deliberately left to a later commit rather than folded
   into the finish change. The rib width and spacing the flexural check would want are still
   not in the model — but they no longer have to be, because nobody is deriving the schedule
   any more.
4. **Dowels** — deliberately not billed, and it is **two** distinct laps, separated here on
   2026-09-11 because a reviewer counting rebar in the column rows could not tell from one
   line which of them was accounted for:
   - **wall-to-footing**, at the base of every `FoundationWall`, and
   - **column-to-wall**, at the top of `W-SG-W1`/`E1` under the four balcony corner
     columns, and column-to-footing under the two garden columns and the six north-entry
     shafts.

   The mechanism is one and the same. `takeoff/reinforcement.py` zeroes a dowel's length
   on purpose: a dowel's length is a lap into the pour **below**, and billing it at the
   member's own height would be inventing a number. `Dowel` elements are excluded twice
   over, carrying no `reinforcement` attribute at all.

   **The column CAGES do bill**, and that is the distinction worth being clear about. The
   solids loop has a `category == "column"` branch honouring bar count times height — the
   one place in the takeoff a count rather than a spacing is read — so a 12" round's
   (4) #5 vertical and its #3 ties are in the 3,515 lb. It is only the lap that is not.

   It is also moot for dollars while the flag below stands: `[reinforcement]` in
   `prices.toml` is deliberately empty and `[rebar_inclusive]` sets `concrete = true`, so
   every `$/cy` rate absorbs its own steel. Pricing that table while the flag stands is a
   hard error in `pricing/price_file.py`, by design. The two column rows in `prices.toml`
   point back here.
5. **`PD-SG-COL`/`FCOL` bells and the four breezeway pads** state no reinforcement. All six
   now name `PIER_BASE_12` and so have a mix, but no steel: the bells are graded as
   PLAIN concrete and pass (`notes/sunken_garden_piers.md` §5), which ACI 318-19 §14.1.4
   expressly permits in a footing. Correct rather than missing.
6. **`FT-SG-W1`/`E1`** and the 26 house/garage strip footings are plain by design (IRC Table
   R403.1), so they are genuinely zero and not a gap. `FT-SG-W1/E1` gained an assembly on
   2026-09-03 (`PORCH_FOOTING_84`) and remain deliberately unreinforced.

**Not a gap, and worth saying so:** the slabs-on-grade carry no mesh any more. Fibre replaces
it, and `[basis_notes] concrete` prices "wire mesh $0.20-0.50/SF" inside the $/cy rate.
**Mesh is not bar**, it stays in the rate, and it must not be swept out with the rebar when
the cut is finally made.

**That sentence used to name the wrong mix, and the correction is a real one.** It read
"(`CATLIN_INTERIOR_MIX`, `EXPOSED_MIX`)". `EXPOSED_MIX` carries MACRO-synthetic
fibre at 4 lb/cy, which ACI 544.4R does recognise as a mesh replacement for drying-shrinkage
and thermal crack control, so the garage and garden slabs were correctly described. The
interior mix carried MICRO-monofilament at 1.5 lb/cy, which targets plastic shrinkage in the
first hours, carries no post-crack residual and **replaces nothing** — `SL-B-FLOOR`, 14 CY of
basement slab on grade, had neither mesh nor a fibre that does the job the mesh was deleted
for. Split into `DECK_CAP_MIX` (micro, `SL-M-DECK`) and `INTERIOR_SLAB_MIX`
(macro, `SL-B-FLOOR`) on 2026-09-03. Control joints are still required on that slab and are
not modelled anywhere.

## 5. What has to happen before the cut

> **DONE 2026-10-11** (decision #86): the cut is taken, in one commit, material half only, with
> `[rebar_inclusive]` flipped. §3 holds the reconciliation. The list below is the record.
>
> **2026-09-17:** the first three bullets are done (§4). The re-run of §3 lands at
> $6,938–8,921 and the gate is held closed by decision, not by that figure. What remains is
> the cut itself, below, whenever it is chosen.

In order, and the first is most of the money:

- author horizontal T&S steel on the basement walls (and the retaining walls already have
  it: `#4 @ 8"`, `_RET_STEM_STEEL`);
- give `GARAGE_ICF_6`'s stems a real `ReinforcementSpec` with a bar size, and retire
  `MasonrySpec.rebar_spacing`;
- decide `SL-M-DECK` — either author the BuildDeck schedule, or record the cap's steel as a
  deliberate hole with a dollar figure attached so the back-out can subtract it explicitly
  (moot since decision #112: no deck);
- **re-run §3.** If the billed subtotal lands inside $10,000-18,000, cut the rates. If it
  does not, this note says why before anyone touches a dollar.

Then, and only then, the cut itself — in ONE commit, per the standing condition
`prices.toml` states in two places and the cost-options study in a third:

- **cut the MATERIAL half only.** `[basis_notes] concrete` is explicit that material is an
  independently sourced number (Twin Cities ready-mix $180-200/cy plus rebar) and that
  **labour is the residual**. Subtracting a rebar placer's wage out of a residual is
  judgement dressed as arithmetic; subtracting a sourced rebar material price out of a
  sourced material price is arithmetic. Hence `[basis] reinforcement = "material"`, on the
  doctrine `[hardware]` already uses — the labour to drive a screw is inside the `[framing]`
  labour rate;
- flip `[rebar_inclusive] concrete` and `wall_structure` to `false` in the same commit.
  Until they are, `pricing/price_file._check_rebar_not_double_billed` **refuses to load a
  priced `[reinforcement]` table at all** — the standing condition is enforced now, not
  merely written down.

## 6. Proving it, when the day comes

Three independent mechanical checks. Two are already runnable.

1. **Nothing else may move.** `scripts/price_delta.py <base> <head>` diffs every section's
   subtotal between two refs in throwaway worktrees. Acceptance:
   `Δconcrete + Δwall_structure + Δreinforcement ~= 0`, **and every other section's Δ is
   exactly 0.00.** The second clause is the real protection.
   *Already earned its keep:* run against `eb740e9a`, it reported drainage, edge_trim,
   hardware, member_protection and railings all moving — correctly, and not from this work.
   It bisects to `f149aedf`, the first commit that staged `params/sunken_garden.py` and so
   carried another session's `joist_cantilever_in` 6" -> 9" balcony change. From `f149aedf`
   forward the report is clean.
2. **Quantities must be identical.** Same two refs, `haus takeoff --csv`, `diff`. The only
   permitted new rows are `reinforcement:*`. Anything else moving means an assembly-naming
   pass silently re-grouped a pour.
3. **This note.** `tests/test_rebar_backout.py` pins §1's rows (pieces and pounds) and, since
   2026-10-11, that `[reinforcement]` is priced, both `[rebar_inclusive]` flags are false, and
   every billed (bar, coating) resolves to its own black or HDG key.
4. **The layout.** `tests/test_rebar_layout_oracle.py` reproduces three elements of §1 bar for
   bar against `rebar_layout_basis.md`, and `test_rebar_layout_vs_area.py` holds every spaced
   role to within a bar of `area / spacing`.

---

## 7. The permit-set question: is the unreinforced concrete unreinforced *by design*?

**Written 2026-09-09**, when the permit set grew an S-100 reinforcement schedule and the
question "what does this sheet say about the footings and the basement slab" had to have an
answer that was not silence. §4 already sorts every unreinforced pour in this house into two
lists; this section states which list is which, so nobody reads a blank schedule row as a
gap and authors steel to close it.

**PLAIN CONCRETE, DELIBERATELY — nothing to add, and adding it would be wrong:**

- **The 26 house and garage strip footings** and `FT-SG-W1`/`E1`. IRC Table R403.1 sizes a
  plain-concrete wall footing for a one- or two-family dwelling from wall load and soil
  bearing alone; no bar is prescribed and none is required. These are §4 item 6.
- **`PD-SG-COL`/`FCOL`, the two belled piers, and the four breezeway pads.** Graded as
  plain concrete and passing — **ACI 318-19 §14.1.4** expressly permits plain concrete in a
  footing — with the working shown in `notes/sunken_garden_piers.md` §5. These are §4 item 5.
- **`SL-B-FLOOR` and the other slabs on grade.** No mesh and no bar: macro-synthetic fibre
  at 4 lb/cy replaces the mesh (ACI 544.4R recognises it for drying-shrinkage and thermal
  crack control), which is why `INTERIOR_SLAB_MIX` exists as a separate mix from
  `DECK_CAP_MIX`'s plastic-shrinkage-only micro-monofilament. Control joints are still
  required on that slab. **Owner, 2026-12-22:** fiber only is the intent wherever it is
  sufficient, and the crew lays the joints out; they are not modelled. S-100 prints the limits
  (30 x the slab's thickness, one quarter deep) and one hold: `SL-B-FLOOR` is the strut for the
  court's thrust, so no full-depth or filled joint crosses it. A quarter-depth cut leaves
  2 5/8", which scales `sunken_garden_court_free_body.md`'s 62.1 psi to 82.8 of 2,040 psi.
- **`W-B-S2` / `W-B-S3`, the 7 1/4" court curbs.** 6" thick, no unbalanced fill, fiber mix:
  plain by the same decision.

- **`W-SG-ARCH`, the court's buried grade-beam strut.** Plain by design for a 100-year life:
  a soil-bedded compression member (ACI 318-19 §14.1.3) sitting in wet bedding stone, where
  embedded-steel corrosion is the main long-term deterioration mode and a bar that does no
  structural work is only a place for rust to start. §8 of
  `sunken_garden_court_free_body.md` grades it plain and says why it stays that way.

So S-100's reinforcement schedule prints the walls, the retaining footings and the column
cages that carry bar, and prints nothing for the pours above, correctly. What it must not do
is invent a `#4 @ 16" O.C. E.W.` for a slab whose specification is fibre.

**The gap this section left open is closed.** §4 items 1-2 were authored (decision #75) and
item 3, `SL-M-DECK`'s cap schedule, became moot when the deck left (decision #112). None of
them was closed here by authoring a number.

**Why this is a note and not a model field.** "Plain by design" and "not yet authored" are
different claims and the model has one spelling for both — an absent `ReinforcementSpec`.
Until it can tell them apart, the record has to, and this is the record.

---

## Sources

Every standard and document this note rests on, collected from the citations above.
Citation style is the house style: issue year on first use (`ASCE 7-16 §29.3`),
section form after. A document is listed here only if a number in this note came
out of it.

- **ACI 318-19** — §11.6.1, §14.1.4
- **ACI 544.4R**
- IRC Table R403.1

## Addendum 2026-09-22 — the court narrowed to 17'-0"

Total **6,475.8 lb / 1,165 pieces** (was 6,717.9 / 1,216). The −241.7 lb, host by host: the two
retired porch columns −113.2; the four corner columns 4" shorter −10.5; FT-SG-S −35.1; W-SG-S
−63.9; W-SG-BRKBM 2' shorter −23.2; W-B-S1/-S4 1' longer each +4.0.

## Addendum 2026-09-22 — FT-SG-S's toe grows 1'-4"

Total **6,570.5 lb / 1,172 pieces** (was 6,475.8 / 1,165). FT-SG-S's own mat
(`rebar_layout_basis.md`, its addendum) adds 6 #5 / +101.86 lb and 1 #4 / +11.69 lb. The
larger pour keeps an overlap's mat (`resolve/rebar/build.py`), and FT-SG-S now laps 16" more
of each leg strip, so FT-SG-W2/E2 give some back: per leg, the 3 inboard bottom-y #4 stop at
y = −22.5 instead of −23.833 (3 × 16" × 0.668 = −2.67 lb), and the one transverse #5 at
y = −23.11 in each face drops from 78" to its 39" outboard stub (−39.1" × 1.043 = −3.40 lb a
face). Rows: footing #5 150 → 156 pieces, 962.7 → **1,051.0** lb
(+101.86 − 4 × 3.40); footing #4 30 → 31, 263.7 → **270.1** lb (+11.69 − 2 × 2.67).

## Addendum 2026-09-23 — the balcony 3" lower

Total **6,566.3 lb / 1,172 pieces** (was 6,570.5). `balcony_level_ft` 10.0 → 9.75' shortens
the four corner columns 3": 4 columns × 4 #5 verticals × 3" = 48" = 4.0 LF × 1.043 plf =
−4.2 lb. Column #5 **545.3** lb, 80 pieces (was 549.5); no tie is lost (column #3 unchanged).

## Addendum 2026-09-23 — the overhead door's grade beam retired

Total **6,471.4 lb / 1,148 pieces** (was 6,566.3 / 1,172). `W-GF-N-DR` is gone with its 21
bars of `_ICF_STEM_STEEL` (#4 @ 16" each way), and `W-GF-N` lays 14 where it laid 17: its
east end is an open end now, not a junction the horizontals ran through. Foundation wall #4
311 → **287** pieces, 1,715.4 → **1,620.5** lb. No other row moves.

## Addendum 2026-10-10 — the veneer beam on the toes; FT-SG-S owns the south corners

Total **6,667.1 lb / 1,099 pieces** (was 6,379.7 / 1,127). Two design changes, host by host:

- **W-SG-BRKBM 251.2 → 91.9 lb** (`sunken_garden_veneer_beam.md` §6j). It bears on
  FT-SG-W1/E1's toes and spans 11'-0", so torsion is under §22.7.4.1's threshold and the cage
  is a simple span's: 2 #5 bottom (was 3), 2 #4 straight hangers (was 3 #5 hooked), #3 ties @
  12" (19, was 44 closed hoops @ 5"), 2 #5 dowels per end at 12" + 30" (4, was 6 at 66" + 30");
  the 2 #4 side bars and the 4 #4 hook ties are gone. Foundation wall #3 44 → **19** /
  **30.5** lb; #4 287 → **283** / **1,610.1**; #5 141 → **135** / **1,311.1**.
- **FT-SG-S 441.3 → 976.6 lb, FT-SG-W2/E2 250.9 → 206.8 each** (free body §12b). FT-SG-S runs
  out to out, 25'-0", and its E-W steel is #5 @ 12" top and bottom wall to wall (was #4 @ 18"
  bottom only); W2/E2 stop at its toe line, 4'-10" shorter. Footing #4 31 → **24** / **167.9**;
  #5 156 → **170** / **1,600.3**.

Net **+287.4 lb**: −159.3 in the beam, +447.1 in the footings. The steel moved to where the
model had been missing it — two corner squares with no footing under them — and out of a
beam that was graded on a span it does not have.

## Addendum 2026-10-11 — FT-SG-S's top bars over the heels only; the beam at 3" cover

Total **6,527.9 lb / 1,108 pieces** (was 6,667.1 / 1,099). This is a value-engineering review
of the day before. The design is unchanged; the steel follows the demand more closely.

- **FT-SG-S 976.6 → 842.2 lb** (free body §12b). Its E-W top layer ran wall to wall as "the
  south tie", but the court's middle 11' has no top tension, and the court's E-W tension
  crosses at W-SG-S's horizontals. It is now `BarSpec.zone` 6'-6" at each end: the side
  strips' own heel bar carried round the corner, 18 pieces where there were 9 long ones. The
  bottom layer still runs out to out and is now straight, since 45" of embedment develops it
  without a hook.
- **W-SG-BRKBM 91.9 → 87.1 lb** (veneer note §6j). The cover went 2" → 3" because the soffit
  between the toes is cast on the bed, and the closed ties shrink with it.

Footing #5 170 → **179** pieces / **1,465.9** lb; foundation wall #3 **25.7** lb. Net from
before 2026-10-10: **+148.2 lb** (+312.7 in the footings, −164.1 in the beam).

### Same day, after review — splices, and the beam cage as placed

Total **6,586.0 lb / 1,125 pieces** (+58.1 / +17):

- FT-SG-W2/E2's 6 #4 each carry a 50.1" splice bar across both of their joints, into
  FT-SG-W1/E1 and FT-SG-S (free body §11m.2): 24 bars, footing #4 24 → **48** / **234.9** lb.
- W-SG-BRKBM's ties stay out of the toes, 19 → 12, foundation wall #3 **16.2** lb (veneer
  note §6j).
- Its dowels are laid at the authored 30" projection, and W2/E2's south verticals foot on
  FT-SG-S's #5 mat: foundation wall #5 **1,311.7** lb.

## Addendum 2026-10-31b — eight cast columns one pack shorter (C3-E13)

Total **6,581.8 lb / 1,123 pieces** (was 6,586.5 / 1,125). The four landing piers and the
four garden corner columns stop 3/4" under their soffits for the SS316 pack:

- **#5 verticals**: 8 columns x 4 bars x 0.75" = 24" = 2.0 LF x 1.043 plf = **−2.1 lb**, no piece
  lost (column #5 470.3 lb, 80 pieces).
- **#3 ties**, `fence(z0 + 5", z1 − 5", 10")` = ceil((L − 10)/10) + 1: `PT-BW-W`/`-E` 91.998" →
  91.248" stay at ceil(8.12) + 1 = 10; the garden columns (93.875/95.708" → 93.125/94.958")
  stay at 10; `PT-BW-GW`/`-GE` 60.56" → 59.81" go ceil(5.056) + 1 = 7 → ceil(4.981) + 1 = **6**.
  One 14" ring (r 7 − 2 − 0.1875 = 4.8125", 30.24" round) and one 12" (r 3.8125", 23.96")
  plus the D5 6" overlap and two hooks each: **−2 pieces, −2.6 lb** (column #3 118.5 lb, 91).

## Addendum 2026-11-01 — SL-M-DECK's cap 3/16" thinner (decision #111)

Total **6,579.2 lb / 1,123 pieces** (was 6,581.8). The cast cap came down 4 3/8" → 4 3/16"
to the subfloor plane (`params/main_deck.py`), and each rib stirrup's two legs shorten with
it: placed 26.25" → 25.875", 220 × 0.375" = 82.5" = 6.875 LF × 0.376 plf = **−2.6 lb**, no
piece lost (slab #3 234.7 lb, 220). The hooks and the rib bars are unchanged
(`rebar_layout_basis.md`: the 180° return sits in the rib, below the cap).

## Addendum 2026-11-01 — the deck and the three 12" pours leave (decision #112)

`SL-M-DECK` is `FS-M-NE`, wood floor trusses, so its three black `slab` rows (285 bars,
**1,222.1 lb**) are gone and every billed bar is A767: **eight rows, 838 pieces, 5,357.1 lb**
(`tests/test_rebar_backout.py` pins each row). Concrete the steel sits in: 137.30 -> **113.49 cy**
(deck 17.24 + `FOUNDATION_WALL_12_INT` 6.57 removed, §2), so **47.2 lb/cy**. The §1 history table
above keeps the other rows' older weights; the pinned schedule is the test's. The decision #111
addendum above is moot (no cap). `DECK_CAP_MIX` and the BuildDeck schedule are the named revert only.

## Addendum 2026-11-02 — the court stems at `#5 @ 10"`

`_RET_STEM_STEEL`'s verticals go `#5 @ 7"` → `#5 @ 10"` (owner; `sunken_garden_court_free_body.md`
§6c). W-SG-S 32 → 23 (−95.7 lb), W2/E2 29 → 21 each (−85.1 lb each): foundation wall #5
**135 → 110 pieces, 1,311.7 → 1,045.8 lb**. Total **5,091.2 lb / 813 pieces** over the same
113.49 cy, **44.9 lb/cy**. Billed `#5:hdg-a767` 3,247.9 → 2,982.0 lb, −$346–572.

## Addendum 2026-11-05 — the house strips to IRC Table R403.1(1)

Every FT-B-* strip 20" x 8" -> 25" x 10", 15" under FT-B-S1..S4 (geometry review C2 E1;
`structural.footing_size`). Plain strips, no steel added: concrete 113.49 -> **118.25 cy**
(§2), steel 5,091.6 lb, **43.1 lb/cy**.

## Addendum 2026-11-05b — the 14" north-entry piers at (6) #5

`PT-BW-W`/`-GW`/`-PE`/`-PNE` go (4) #5 → (6) #5 for ACI 318-19 §10.6.1.1's 1% on the gross
area (`north_entry_piers.md` §13b, F5-106), and each takes six dowels: column #5 **80 → 96
pieces, 470.3 → 558.8 lb**. Total **5,179.7 lb / 829 pieces** over the same 118.25 cy,
**43.8 lb/cy**. Round-column dowels now lap beside their verticals on the bar circle, which
moves no length.

## Addendum 2026-11-10 — the Ufer bar (decision #123)

One #4 HDG `electrode` bar on the bottom of FT-B-W1 and FT-B-W2 (210" each) plus the splice
across their joint: footing #4 **48 → 51 pieces, 234.9 → 261.5 lb** (+26.6; the hand sum in
`grounding_bonding.md` §3 is 26.2 off placed length, the rest is the splice's cut length).
Total **5,205.9 lb / 832 pieces** over the same 118.25 cy, **44.0 lb/cy**.

## Addendum 2026-11-20 — one #4 bar per cast-in STHD (ESR-2920 §4.2)

Figure 1's bar, 4" below the pour top, laid wherever the host's own bars put none in the band
past the strap (`resolve/rebar/strap_bars.py`; geometry in `sthd_esr2920.md`). Lengths by hand
off that note's stations, 2 le = 28", a corner's return 24", 3" cover at a concrete end:

```
garage NE, SE, NW (W-GF-E, -S3, -N)  28 + 1.9375 to the corner + 24  3 x 53.9375  161.8125
garage SW, BWHD-SW (W-GF-W)          (554.0625 - 524.125) 29.9375 + 24    53.9375
garage S-DR (W-GF-S-DR)              2 x 28                              56.0
house SW, NW (W-B-S1, -N4)           28 + (7.5 - 4) 3.5 + 24           2 x 55.5   111.0
house SE (W-B-S4)                    427 - 396.5 = 30.5 + 24              54.5
NE-E (W-B-E2)                        28 + 27 + 24                         79.0
NE-N (W-B-N1)                        28 + (427 - 401) 26 + 24             78.0
ENTRY-E, -W (W-B-N3)                 2 x 56                              112.0
PORCH-W (W-B-S3)                     2 x 28                               56.0
PORCH-E (W-B-S3)                     28 + (311 - 293.656) 17.344          45.344
                                                          14 bars       807.594 in
```

807.594 / 12 = 67.30 LF x 0.668 plf = **44.96 lb**, straight bar, no laps or hooks: foundation
wall #4 **283 → 297 pieces, 1,610.1 → 1,654.7 lb** (the engine's 44.6 against the hand 44.96
is the 2026-11-10 row's rounding). Total **5,250.9 lb / 846 pieces** over §2's re-read
**116.54 cy**, **45.1 lb/cy**.

The house corners' 8" walls put the corner at their mid-thickness, 4" in; the 10" `W-B-E1`/`-E2`
put it at x = 427. NE-N turns because its east reach is exactly 432 - 401 - 3 = 28.0, not more.
NE-E's return stops at x = 403 and NE-N's at y = 404, each 2-3" short of the other's strap, so
the two are separate bars, not one counted twice.

**BWHD-SW's return was 18.5" until this pass, and that was a bug.** The leg stopped 3" short of
the `W-GF-S1`/`W-GF-S-DR` seam at x = 99, a split in one pour, not an end of concrete. It now
runs to where the pour union ends, as the strap's own end distance always did: 24", x 77.5 ->
101.5. +5.5" (+0.31 lb).

## Addendum 2026-11-20b — the garage straps leave; two SSTB bars come in

The three derived garage corner STHDs are gone (no plumb Figure 1 entry: `sthd_esr2920.md`,
"The garage, 2026-11-20"), and BWHD-SW / BWHD-S-DR are HTT4s on cast-in SSTB16s. Their bar is
C-C-2026 p. 43's: one #4 3-5" from the top, 2 le = 2 x 12 5/8 = 25.25" each side, a 16" return
at a corner, laid 4" down on the core's mid-thickness as before.

```
out  garage NE, SE, NW STHD bars           3 x 53.9375   161.8125
out  BWHD-SW STHD bar (W-GF-W)                             53.9375
out  BWHD-S-DR STHD bar (W-GF-S-DR)                        56.0
                                                5 bars    271.75 in
in   BWAB-SW (W-GF-W): rod y 527.375 + 25.25 = 552.625 north, to the
     corner at y 524.125 (28.5), 16 east to x 93.5          44.5
in   BWAB-S-DR (W-GF-S-DR): 2 x 25.25, x 95.5625 -> 146.0625 50.5
                                                2 bars     95.0 in
```

Net -176.75 in = -14.73 LF x 0.668 plf = **-9.84 lb**, -3 pieces: foundation wall #4
**297 → 294 pieces, 1,654.7 → 1,644.8 lb** (engine -9.9). Total **5,241.0 lb / 843 pieces**
over the same 116.54 cy, **45.0 lb/cy**.


## Addendum 2026-11-24 — W-SG-W1/E1 take W2's stem steel; FT-SG-S's heel +6"

Court free body §15n. W1/E1's `#6 @ 38"` started 3" above the base, and is now
`_RET_STEM_STEEL`. FT-SG-S grows 6" outboard, and its heel bar goes from #5 @ 12" to @ 9".
Each row below is laid by hand and read against the takeoff.

```
W1 (and E1 the same)
  out  5 #6 @ 38"  43.10 ft x 1.502                                        −64.73 lb
  in   13 #5 @ 10" verticals, 114.0" placed + 8.44" foot = 122.44" each:
       13 x 122.44 = 1,591.7" = 132.64 ft x 1.043                        +138.34 lb
  in   #4 @ 16" each face, 8 rows x 2 = 16 lines at 119.32", plus 16 splice bars
       of 66" across N-SG-MW (a class B lap each side):
       16 x 119.32 + 16 x 66 = 2,965.1" = 247.09 ft x 0.668              +165.05 lb
                                                         per wall        +238.66 lb
FT-SG-S, 300" x 106" (bar region 100" x 294")
  bottom-x @ 9": 34 at 100" (was 94")      3,400" = 283.33 ft            +17.73 lb
  top-x    @ 9": ceil(293.375/9) + 1 = 34 at 100" (was 26 at 94")         +83.09 lb
  bottom-y @ 12": ceil(99.375/12) + 1 = 10 at 294" (was 9)                +25.55 lb
  top-y    10 lines x 2 zones of 78" = 20 (was 18)                        +13.56 lb
                                                                        +139.93 lb
```

The rows: footing #5 **215 → 226 pieces, 1,731.2 → 1,871.1 lb**; foundation wall #4
**294 → 358, 1,644.8 → 1,974.9**; foundation wall #5 **110 → 136, 1,045.8 → 1,322.5**; and the
foundation wall #6 row leaves (10 pieces, 129.5 lb). The total is **6,156.9 lb / 970 pieces**
over 116.20 cy, **52.99 lb/cy**. FT-SG-S's 0.46 cy is the only concrete that moved.

**2026-11-24, LP court face (`court_face_lp_panel.md`).** W-SG-BRKBM leaves the default with its
12 #3 ties, 2 #4 hangers and 2 #5 bars plus 4 dowels: **6,078.5 lb / 950 pieces**. The figures
above are variant `court-face-brick`'s (6,156.9 lb / 970).
