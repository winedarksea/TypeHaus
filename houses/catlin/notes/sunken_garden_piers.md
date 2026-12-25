# Sunken-garden piers — the two cast columns and their belled footings

> ## ⛔ RETIRED FROM THE MODEL, 2026-09-22 — KEPT AS AN ORACLE.
> The court went to 17'-0" clear and both decks span wall to wall, so `PT-SG-COL`, `PT-SG-FCOL`
> and their pads no longer exist (DESIGN-LOG.md, "Sunken garden court"). The arithmetic below
> is unchanged and still checks the `deck_post` and `spread_footing` kinds: the tests rebuild
> these two columns from this note's own inputs rather than from the live plan.

> ## ⚠ A SCREENING — AND IT NOW REACHES BOTH ENDS OF THE PIER.
> `PT-SG-COL` and `PT-SG-FCOL`, **both 12" round**, carry the porch's two beam lines onto
> augered, belled piers. **The ground checks out** — 1,603 and 1,159 psf against the 2,000 psf
> IBC Table 1806.2 presumes for this site's GM. **And so do the columns:** (4) #5 each, a hair
> over ACI 318-19 §10.6.1.1's 1% floor, at d/c 0.056 against §22.4.2's tied-column axial cap.
>
> **What changed on 2026-08-30 is the MODEL, not the concrete.** `Post` grew a
> `vertical_reinforcement` field. Until it had one, §14.1.5 — which does not permit a plain
> concrete COLUMN at any stress — left `deck_post/*` with nowhere to record an answer, so it
> reported INCOMPLETE however well the section did. The bars in §4 are the minimum the Code
> permits, which is also the cheapest.
>
> **REVISED 2026-09-03 for the balcony redesign** (`notes/balcony_moment_columns.md`), and
> two things moved:
> * **`PT-SG-FCOL` fell from 20" round to 12".** It was 20" only because `PT-SG-BF2`, a
>   balcony pillar, stood on its top and one pour had to span from the front beams' north
>   face to that pillar's south face. BF2 moved north onto the porch deck, so this column
>   seats two collinear beam ends and nothing else, and sits ON the beam axis. Its cage came
>   down from (8) #6 to the same (4) #5 the other four cast columns carry.
> * **`PT-SG-COL`'s tributary rose from 82.33 to 120.83 ft².** That is a FIX, not a change of
>   design: `PT-SG-BR2` has always stood on the porch deck 3" from the back-beam line, and
>   `pier_basis` only handed load down post-to-post, so a third of the balcony was landing on
>   this column and being counted nowhere. Both centre pillars now hand their share through
>   the deck's beams — and, since later the same day, that share is the centre beam's own
>   reaction rather than a sixth of the deck (§2). Bearing rose from 1,245 to 1,651 psf and
>   still clears.
>
> The four balcony corner columns `PT-SG-B{R,F}{1,3}` are the same product at the same cage
> and are graded in **`notes/balcony_moment_columns.md`**, not here — they stand on wall tops
> rather than on their own belled piers, and bending, not bearing, is their question.

**House:** catlin, Ramsey County, Minnesota (MN Residential Code 2020, adopting the 2018 IRC).
**Written:** 2026-08-30, by hand, before the calculations it oracles were encoded; revised
2026-09-03 for the balcony redesign (see the box above).
**Oracle for:** `engineering/pier_basis.py`, `engineering/spread_footing.py` and
`engineering/deck_post.py`, reported by `structural.deck_post_size` and
`structural.deck_footing_size`; reproduced by `tests/test_pier_calcs.py`.
**Companion:** `notes/sunken_garden_court_free_body.md` — same structure, same missing boring,
and its §2 geotechnical table is the one used here.

---

## 1. What is built, and what stands on it

```
                        porch deck FS-SG-PORCH, 164.67 ft2
        BM-SG-BKW  ====================================  BM-SG-BKE      y = -2.25'
                              ||  PT-SG-COL
                              ||  12" round, 10'-8 3/16"
                              ||  SUNKEN_GARDEN_COLUMN_12 — one concrete layer
        BM-SG-FRW  ====================================  BM-SG-FRE      y = -9.50'
                              ||  PT-SG-FCOL
                              ||  12" round, 10'-8 3/16"
                              ||  SUNKEN_GARDEN_COLUMN_12 — one concrete layer
   court surface ------------ || ------------------------------------  -9'-1 7/16"
                          +---++---+
                          |  bell   |   36" dia x 12", augered (both, 2026-09-10)
        -12'-7 7/16"      +---------+   to frost depth on undisturbed soil
                          | 7" levelling course (NOT a soil replacement) |
```

Both columns are **10'-8 3/16" (128.1875")**, both are 12" round, and both are **one concrete
STRUCTURE layer**

**They grew 7 1/4" on 2026-09-03 and gave it back on 2026-09-05, and the bells never moved
relative to the beam soffits.** The court surface dropped 7 1/4" so heavy rain would pond
outside `D-B-SUNKEN` rather than cross its threshold, and `_pier_bell_bottom_ft` is measured
from the court — 42" below it, by excavation — so the bells followed the ground down and the
shafts made up the difference. Then the court came back flush and the bells came back with
it. **In between, `_pier_bell_bottom_ft` was PINNED at the dropped elevation for a day** on
the argument that 49 1/4" of cover is more conservative than 42" and that re-opening this
note was not worth 0.1 cy of shaft; the owner's instruction reverses that, and the constant
is derived from the 42" rule again rather than held. Every self-weight, slenderness and
pressure figure below is back at the height it had before any of this — the shaft is
128.1875" again, exactly — and the geometry of the bell, the cage and the mix are untouched — the assemblies state a thickness and a material and nothing else. They
now carry the **same** assembly. `PT-SG-COL` moved onto `SUNKEN_GARDEN_COLUMN_12` on
2026-09-10 — one tag for all six cast columns in the court — and that tag names `EXPOSED_MIX`,
the 5,000 psi F3+C2 galvanized-bar mix. **What `PIER_CONCRETE_12` named before the migration
was a mix that did not exist:** its source string said "4,000 psi ... ACI 318-19 class F2",
and Table 19.3.2.1 asks 4,500 psi of class F2. Nothing could see that while the numbers were
sentences.

**The migration is finished, and the artefact it caused is gone.** There was a window in
which `SUNKEN_GARDEN_COLUMN_12` carried only prose, so §4's calculations graded `PT-SG-FCOL`
at the presumptive 3,000 psi while `PT-SG-COL` read the 5,000 both are actually poured from
— the front column reading *weaker* than the back one, which was the opposite of the truth.
Both now read 5,000 from the same `ConcreteSpec`. `PT-SG-COL`'s exposed grout island is
retired too (2026-09-12): the assembly says CAST TO LINE, NO GROUT ISLAND.

**BOTH columns carry a balcony pillar's share.** `PT-SG-BR2` stands on the porch deck 3"
south of the back-beam line, and `PT-SG-BF2` stands on it 3" north of the front-beam line —
each a mirror of the other, each a third of the balcony, and each delivering that load into
the beam line beside it and so into the column under it. `structural.deck_footing_size`
reports N/A on both pillars and says in as many words that "this item's bearing design has
to include this post's share"; `pier_basis._piers_below` is what makes that true, and it did
not exist for the deck-borne case until 2026-09-03.

---

## 2. Loads

IRC Table R301.5 via R507.1: **40 psf live, 10 psf dead.**

**Tributary is BEAM-WEIGHTED as of 2026-09-03, not an even split among the posts.** The old
rule was `deck area / post count`, which is exact only where every post carries the same bay,
and neither of these decks is that. `FS-SG-BALCONY`'s centre beam runs the deck's full depth
onto two posts while its two edge beams share four; `FS-SG-PORCH`'s four beams each run from
a bearing WALL to one of these columns. The rule now is a beam's own strip — the joist span
it carries, the same width `glulam_beam.py` puts under its 500 plf — times that beam's length,
divided among the supports it names and kept where a support is a post. Each beam takes the
FULL joist span, so overlapping strips are counted twice; that is the conservative direction
and the number is printed on every record so a reviewer can disagree with it.

| | `PT-SG-COL` | `PT-SG-FCOL` |
|---|---|---|
| own deck share: 2 porch beams × 7.25' strip × 9.77' ÷ 2 supports each | 70.84 ft² | 70.84 ft² |
| handed down by a centre pillar: `BM-SG-BLC`, 10.00' strip × 9.67' ÷ 2 | 48.33 ft² (BR2) | 48.33 ft² (BF2) |
| **tributary** | **119.17 ft²** | **119.17 ft²** |
| column self weight | 1,258 lb | 1,258 lb |
| the pillar's own 6x6, 35 pcf | 79 lb | 78 lb |
| **D** = trib×10 + self + carried | **2,528 lb** | **2,527 lb** |
| **L** = trib×40 | **4,767 lb** | **4,767 lb** |
| **service** D+L | **7,295 lb** | **7,294 lb** |
| **P_u** = 1.2D + 1.6L (IBC §1605.2) | **10,662 lb** | **10,660 lb** |

### 2026-09-14 — the porch share fell 72.50 → 70.84, and it is an ARTEFACT

The two centre pillars came off the porch framing and back onto these column tops
(`PT-SG-BF2` on `PT-SG-FCOL`, `PT-SG-BR2` on `PT-SG-COL`, ABU66SS bases). A 12" round cannot
seat a beam end and a pillar at once, so each porch beam now **stops 2 3/4" short of the
column axis and hangs off the pillar's face** on an HU212-3. Its node-to-node length goes
10.00' → 9.77', and `pier_basis._weighted_shares` computes `share = strip_ft × length_ft`, so
the porch half of the tributary falls 1.66 ft² and every demand below it falls 1.04%.

**The deck did not shrink and the load did not go anywhere.** Each pillar passes down through
a framed 9" chase in `FS-SG-PORCH` (`FO-SG-BF2` / `-BR2`); the joist at x = 18'-0" is cut and
headed off the two lines 16" either side, and that header carries the 2 3/4" at the beam end
into the neighbouring joists and so into the same beams. The real tributary is still 120.83
ft².

**So this table is a ~1.4% UNDER-count, which is the wrong direction for a demand**, and it
is recorded rather than corrected: `length_ft` is the proxy the whole module rests on, and a
special case for "a beam that stops at a post face" would be a second opinion about load
paths in the one module that must not have one. Nothing turns on it here — bearing is the
governing state at d/c 0.59 (it was 0.60), and the section states below are all under 0.15.
A reviewer wanting the conservative number should read 120.83 ft², P_u 10,774 lb, and scale
every demand in §3 by 1.010.

The pillars' own 6x6 rides down heavier than it did (67 → 79 lb): each is 19 1/2" longer now
that it starts on the column top rather than on the plank, less the 1 3/16" the ABU66SS's
standoff and the CCQ46SDS2.5's 7 ga seat take off the wood.

**What the change was worth, per column: 116.97 → 120.83 ft², +3.3%.** It moved in two
directions at once and they nearly cancelled. The porch share FELL, 82.33 → 72.50, because
each porch beam gives half its load to the foundation wall at its far end and the even split
had been giving the column all of it. The balcony share ROSE, 34.64 → 48.33, because a
sixth of the deck was never what a pillar under the centre beam carried. **The second is the
one that matters**: it is the same error, seen from the pier end, that
`post_bearing/PT-SG-BR2` found at the pillar end (`notes/centre_pillar_bearing.md`).

**`FS-SG-BALCONY` went 203.00 → 207.83 ft² on 2026-09-03**, when `joist_cantilever_in` went
6" → 9" so the balcony plank would drip clear of the 12" rounds' outer faces rather than
onto them (3" per side is the smallest step that keeps the deck width a whole number of
6" AridDek boards). That is +0.81 ft² of tributary on each of these two piers, and §3c is
where it is felt.

The two differ by a pound, and only because `PT-SG-BR2` is 2" taller than `PT-SG-BF2` (the
rear pillar row runs proud for the deck's drainage crown), so its 6x6 weighs a pound more.

Column self weight, worked once: 12" round is `π×6² = 113.1 in²` = 0.7854 ft², × 10.682' ×
150 pcf = **1,258 lb**. (It was 1,329 lb at the 11.287' height the flood step gave it; 7 1/4"
of 12" round is 71 lb of concrete, and it lands in D on both. The figure is 1,258 again
because the shaft is the length it was before the step, not because anything was rounded
back to it — `_pier_bell_bottom_ft` is derived from the 42" rule and the court is flush.) (`PT-SG-FCOL` was a 20" round until 2026-09-03 — `π×10² = 314.2 in²`
= 2.182 ft², × 10.682' × 150 = **3,496 lb** — which is where its old 4,735 lb dead load and
13,117 lb factored load came from. The column shrank; the deck did not.)

---

## 3. Bearing — and the two places the model's shape is not the pier's

### 3a. The bell is a CIRCLE, and the plan says so

`Footing.plan_shape` is "square" (a formed footing) unless the plan says "round" (an augered
bell, whose `width` is its diameter). Since 2026-12-25 the calculation, the drawing and the
concrete takeoff all read it; before, the shape was taken from the COLUMN and a formed square
under a round post was graded as a circle. The difference is not cosmetic:

```
30" square  = 2.5 × 2.5     = 6.250 ft²
30" circle  = π × 1.25²     = 4.909 ft²      27% less
```

These two are bells, so they are marked round: the square would credit bearing area that does
not exist.

### 3b. The bells bear on the SITE's soil, not on a replacement section

This is the one judgement in the bearing module, and it goes the opposite way to the
retaining walls'. Those sit on **42"** of ASTM C33 #57 washed stone, and
`retaining_basis._base_interface` correctly reads IBC Table 1806.2 **class 3** (3,000 psf,
μ 0.35) off `FootingBedding.non_frost_susceptible` because a 42" section *is* the bearing
material. These two are different: `params/sunken_garden.py` augered both bells to frost
depth on 2026-08-29 **precisely so they would bear on undisturbed soil**, and what they carry
is a **7" levelling course** (`SPEC.pier_levelling_bedding_in`). A 7" course spreads load into
the native soil within inches of the bell.

**So the site's own class 4 governs: 2,000 psf, not 3,000.** Crediting the stone's number
here would be reading a 42" section's allowable off a bedding one sixth as deep.

### 3c. The numbers

**Net bearing, since 2026-09-18.** A presumptive allowable in IBC Table 1806.2 is what the
soil may carry *over and above* the overburden it already carried. The bell occupies a hole
that was full of soil before it was augered, and charging the ground for both the soil that
came out and the concrete that went in counts the same cubic feet twice. So the soil the
bell displaced is credited: 7.069 ft² × 1.0 ft × **110 pcf** = 778 lb, the LOW end of the
110–130 pcf band, because a credit is conservative at its smallest (the mirror of a demand,
which is why this band is not run at both ends here). At a 12" bell it works out to a flat
110 psf off the gross pressure.

```
q = (service + bell self weight − displaced soil) / bell area

PT-SG-COL    bell 36" = 7.069 ft², 12" thick → 1,060 lb concrete, 778 lb soil
             (7,295 + 1,060 − 778) / 7.069 =  1,072 psf  vs 2,000   d/c 0.54   ✓
PT-SG-FCOL   bell 36" = 7.069 ft², 12" thick → 1,060 lb concrete, 778 lb soil
             (7,294 + 1,060 − 778) / 7.069 =  1,072 psf  vs 2,000   d/c 0.54   ✓
             (gross, the convention before 2026-09-18:   1,182 psf   d/c 0.59)
```

** ⚠ THE 30" BELL IS GONE. BOTH ARE 36" SINCE 2026-09-10, AND THE ROW ABOVE IS THE MOVE
THIS SECTION USED TO RECOMMEND AND DECLINE. ** Everything below in §3c is preserved as the
reasoning that led here — it reads as a live warning about a tight pier and it is now
history. What was taken, and why: the 36" was a fossil sized for a 20" column that shrank
to 12" on 2026-09-03, and the 30" was never set by anything at all, so the court carried
two under-reamer settings, two schedule rows and two widths for no reason either number
could give. One diameter costs ~0.09 cy of concrete, about $27-43, and takes the pier with
the least margin in this structure from 0.83 to 0.60.

Both clear, and **the two swapped places on 2026-09-03**. `PT-SG-FCOL` used to be the one to
watch at d/c 0.74; it fell to 0.58 when the column shrank from 20" round to 12" and shed
2,238 lb of its own concrete, and sits at 0.60 on the beam-weighted tributary. `PT-SG-COL`
rose from 0.62 to 0.80 when `PT-SG-BR2`'s share of the balcony was finally handed to it, to
0.81 when the deck grew to 21'-6" later the same day, and to **0.83** when that share stopped
being a sixth of the deck and became the centre beam's own reaction. It is the pier with the
least margin in this structure — on a 30" bell against `PT-SG-FCOL`'s 36".

**Any growth in the balcony's loading lands here first, and that is now a live number rather
than a warning.** The deck's 4.83 ft² of new plank cost this pier 8 psf; the tributary fix
cost it 40 psf; the court's 7 1/4" step cost it 14 more, in 71 lb of extra shaft — and gave
those 14 back on 2026-09-05 when the court came flush and the shaft came with it, which is
the only reason this row reads 1,651 rather than 1,665.
**Widening the bell to 36" takes it to 1,192 psf**, and it was taken on 2026-09-10 — not
for the margin, which at 0.83 against a presumptive allowable with no boring was a
screening margin either way (§6), but because two bell diameters on a two-pier job is two
of everything for nothing. The margin is the side effect. Two more 3" steps of
`joist_cantilever_in` would now reach roughly 1,205 psf rather than 1,667.

---

## 4. The columns — the cage, and why this one and not a cheaper one

### 4a. Both are COLUMNS, not pedestals, and the ratio is the whole question

ACI 318-19 §2.3 defines a **pedestal** as a member whose height-to-least-lateral-dimension
ratio is **not more than 3**, and §14.3.3.1 restates it as a design limit ("ratio of
unsupported height to average least lateral dimension shall not exceed 3"). It matters
because §14.1.3(d) permits a plain concrete **pedestal** and **§14.1.5 does not permit a
plain concrete COLUMN** — *"plain concrete shall not be permitted for columns and pile
caps"*. R14.1.5 gives the reason: a column lacks the ductility it should have, and a random
crack in an unreinforced one endangers its structural integrity. (ACI 318-11 carries the same
prohibition in §22.2.1's closing sentence.)

```
PT-SG-COL    128.1875 / 12  =  10.68         }  both far past 3.
PT-SG-FCOL   128.1875 / 12  =  10.68         }  both are COLUMNS.
```

**One escape a reviewer will reach for, and it does not reach.** §14.1.2 excludes
*"cast-in-place piles and piers embedded in ground"* from Chapter 14 altogether, and these
are augered piers. But only the **bell** is embedded: the shaft stands free in an open court
for its whole 11'-3", which is the condition §14.1.2 is not describing.

So these two take cages, and the rest of this section designs them.

### 4b. What the Code demands of a cage, before any load is considered

Six limits, none of them a function of the load. This is the part that decides the bars:

| | clause | `PT-SG-COL` | `PT-SG-FCOL` |
|---|---|---|---|
| gross area `A_g` | — | π×6² = **113.10 in²** | π×6² = **113.10 in²** |
| minimum steel `0.01 A_g` | §10.6.1.1 | **1.131 in²** | **1.131 in²** |
| maximum steel `0.08 A_g` | §10.6.1.1 | 9.05 in² | 9.05 in² |
| minimum bar count | §10.7.3.1(b) | **4** within circular ties | **4** |
| tie bar size | §25.7.2.1 | **#3** (verticals are #10 or smaller) | **#3** |
| tie spacing, least of `16 d_b` / `48 d_t` / `h` | §25.7.2.2 | min(10.0, 18.0, 12.0) = **10.0"** | min(10.0, 18.0, 12.0) = **10.0"** |

Since 2026-09-03 the two columns are the same section, so the two columns of this table are
the same numbers twice. It is kept as two columns anyway: the reason they agree is that
`PT-SG-FCOL` shrank, and a table that quietly merged them would lose the fact that they were
ever different.

§10.7.3.1's floor is **four** within rectangular *or circular* ties — six is the spiral case,
not the circular-tie case, and the two get confused constantly. Neither of these piers is
spirally reinforced.

### 4c. The cages, and the cheaper ones that were rejected

**`PT-SG-COL`: (4) #5 vertical, #3 ties @ 10" o.c., 2" cover, galvanized.**
`A_st` = 4 × 0.31 = **1.24 in²**, ρ = **1.096%**, clearing the 1.131 in² floor by 9.6%.
The only other cage that clears is 6-#4 at 1.20 in² — 4.01 lb/ft against 4.17, about a nickel
of steel, and two extra bars to cut, bend and tie. Four #5 is both the Code's own floor for a
circular tie and the cheaper cage once labour is counted.

**`PT-SG-FCOL`: (4) #5 vertical, #3 ties @ 10" o.c., 2" cover, galvanized.**
The same cage, since 2026-09-03 — the column is the same section now, so the same six limits
give the same answer. It carried **(8) #6 @ 12"** while it was a 20" round, against a
3.142 in² floor, and two lighter cages were rejected then: **4-#8 = 3.16 in²** cleared by
0.6% with four bars 11" apart in a 20" circle (rejected on margin, not arithmetic), and
**6-#6 = 2.64 in²** looked reasonable and was **16% SHORT**. Both are recorded because
anyone reverting to a 20" round will re-derive them.

The galvanizing and the 2" cover come with the balcony redesign's F3+C2 durability case and
are specified for every cast column in this structure; see `notes/balcony_moment_columns.md`
§7 for the accepted ladder (A767 after fabrication **or** A1094 stock; black bar only as a
written exception; epoxy and stainless refused). `PT-SG-COL` was aligned onto `EXPOSED_MIX`
on 2026-09-03 (§2) and its exposed grout island was retired on 2026-09-12.

**And this cage is a PART, not a field-bent detail.** Out-to-out of ties it is **8.0"**
(6.625" bar circle + 0.625" + 2 × 0.375", which is also 12" less 2 × 2" cover) — the trade's
**"8-inch cage"**. One cross-section serves **twelve pours house-wide**: the six court
columns and the six north-entry pours, which carry the identical `ENTRY_PIER_CAGE`. Lengths
per pour, **tied not welded**, quoted by name twelve off. The catalog **stock** 8" cage is
(4) #4 with #3 ties @ 12" and is **not** a substitute: 0.80 in² is 29% under the 1.131 in²
floor above, and 12" ties are 50% over §25.7.2.1's 16d_b = 8.0" for a #4 — where the
authored #3 @ 10" is *exactly* 16d_b for a #5. See `notes/balcony_moment_columns.md` §7 for
the comparison and the fabricators.

Both cages are the **minimum the Code permits**, which is the answer the "cheapest concrete"
brief asks for. There is no spare capacity being bought here — see §4d for how little of it
the load actually uses, and §4f for why that is not an argument for less steel.

### 4d. Axial capacity — and the 0.80 is doing more work than it looks

```
phi P_n,max = phi x 0.80 x [ 0.85 f'c (A_g - A_st) + f_y A_st ]
              §22.4.2.1 and Eq. 22.4.2.2; alpha = 0.80 for TIED (Table 22.4.2.1);
              phi = 0.65, compression-controlled tied (Table 21.2.2).
              f_y = 60,000 psi. f'c is now READ PER POUR, and the two differ — see §2.

COL   f'c 5,000 (EXPOSED_MIX, via PIER_CONCRETE_12)
             0.85 x 5,000 x 111.857 = 475,392  +  60,000 x 1.24 =  74,400
             P_o = 549,792 lb
             phi P_n,max = 0.65 x 0.80 x 549,792 = 285,893 lb
             P_u = 10,859 lb                            ->  d/c 0.038

FCOL  f'c 3,000 PRESUMPTIVE (SUNKEN_GARDEN_COLUMN_12 states no ConcreteSpec)
             0.85 x 3,000 x 111.86 = 285,236  +  74,400
             P_o = 359,636 lb
             phi P_n,max = 0.65 x 0.80 x 359,636 = 187,011 lb
             P_u = 10,858 lb                            ->  d/c 0.058
```

**`PT-SG-FCOL`'s 187,011 is not this column's capacity; it is the capacity of the mix the
model can prove.** Both are poured at 5,000, both would read 285,893, and the gap is the
unfinished migration in §2 rather than anything about the concrete. Grading the front column
on the lower number is the conservative direction and is left standing on purpose: an
UNSTATED mix should cost the design something, or nobody ever states it.

(`PT-SG-FCOL` at 20" round was `phi P_n,max` = 521,732 lb against P_u 13,117 lb, d/c 0.025.
Shrinking it to 12" more than doubled its d/c and left it at a factor of eighteen.)

**The 0.80 is not a safety factor; it is an eccentricity.** R22.4.2 records that the 0.80
(tied) and 0.85 (spiral) caps were introduced to replace the explicit minimum-eccentricity
design ACI 318-71 carried, and that they correspond to **e = 0.10h and 0.05h**. So the cap
above already has a **1.20"** eccentricity built into both of these 12" columns (and had
2.00" on the 20" round `PT-SG-FCOL` was). That is not trivia — §4e spends it.

### 4e. Slenderness — not neglectable on either, and still not binding

`r` = `d`/4 for a circular section, and `k` = 1.0 because **these are leaning columns**.
`structural.lateral_racking` reports both of them as carrying no knee brace, with every pound
of storey shear handed to the braced bays on the deck-and-rail diaphragm claim. A leaning
column is designed non-sway for its own load; the P-Δ it sheds belongs to the bays that brace
it, and **that** is the open question, reported where it belongs rather than smuggled in here.

```
                          PT-SG-COL          PT-SG-FCOL
r = d/4                     3.00"               3.00"
k l_u / r                    42.7                42.7
§6.2.5 non-sway floor          34                  34
                        NOT neglectable     NOT neglectable
```

(`PT-SG-FCOL` was at 25.6 and neglectable outright while it was a 20" round. Shrinking a
column is the one edit that makes slenderness *appear*, which is why it is checked here
rather than assumed to have stayed benign.)

So both get magnified (§6.6.4.4.4(a), §6.6.4.5.2):

```
                                COL (5,000)      FCOL (3,000 presumptive)
E_c = 57,000 sqrt(f'c)          4,030,509 psi     3,122,019 psi
I_g = pi d^4 / 64                 1,017.9 in^4      1,017.9 in^4
beta_dns = 1.2 D / P_u                 0.2879            0.2878
EI = 0.4 E_c I_g / (1+beta)     1,274.3e6         987.1e6 lb-in^2
(k l_u)^2 = 128.1875^2            16,432 in^2       16,432 in^2
P_c = pi^2 EI / (k l_u)^2         765,405 lb        592,910 lb
delta_ns = 1/(1 - P_u/0.75 P_c)     1.019             1.025
```

**A 1.9% magnifier on the back column and 2.5% on the front**, because both are at a few per
cent of capacity. (They were 2.2% and 2.8% while the flood step had these shafts 7 1/4"
longer: `P_c` goes as `1/(k l_u)^2`, so that much shaft is worth 10.5% of the buckling load
either way. It is the one place the court's elevation is felt as a stiffness rather than as
a weight, and it was never near binding in either state.) The split is `E_c`, which goes as `sqrt(f'c)`: a stiffer column magnifies
less, so the pour that can prove its mix is rewarded twice — once in §4d's capacity and again
here. Neither figure is near binding. Now spend §4d's
eccentricity. §6.6.4.5.4 sets a minimum moment `M_2,min = P_u (0.6 + 0.03h)`, i.e. a minimum
eccentricity of `0.6 + 0.03h`:

```
                          PT-SG-COL          PT-SG-FCOL
e_min = 0.6 + 0.03h         0.960"              0.960"
magnified by delta_ns       0.978"              0.984"
e already in the 0.80 cap   1.200"              1.200"
                            COVERED             COVERED
```

**The magnified minimum eccentricity is inside the eccentricity the axial cap was calibrated
for, on both piers.** That is why §4d's single axial comparison is the whole check and no
interaction diagram is needed: the moment case the Code would make us carry is smaller than
the one already priced into the number we compared against.

### 4f. What the spare capacity is NOT an argument for

Both columns land at d/c 0.056 — a factor of eighteen. **Nobody should read that as room to
shrink them, and the cage is not what is holding them at this size.**

* Both are 12" because 12" is what 2" of cover needs on a #5 cage, which is the durability case the
  balcony redesign made house-wide (`notes/balcony_moment_columns.md` §1).
* `PT-SG-FCOL` was 20" for a **bearing-width** reason and is not any more: it seated
  `PT-SG-BF2` on its top as well as the two front beams, and that is what took it from 16" to
  20". BF2 moved onto the porch deck on 2026-09-03 and the reason went with it.
* And the steel is already at the Code minimum, so there is nothing to remove from it. The
  1% floor is not a strength requirement — it is there for creep, shrinkage and the accidental
  moment no analysis names, all of which are indifferent to how lightly the column is loaded.

---

## 4g. The four balcony corner columns are graded elsewhere

`PT-SG-BR1`, `PT-SG-BR3`, `PT-SG-BF1` and `PT-SG-BF3` are the same 12" round, the same
(4) #5 galvanized cage and the same `SUNKEN_GARDEN_COLUMN_12` assembly as `PT-SG-FCOL`.
They are **not** in this note, and the split is not filing: they stand on the 12" tops of
W-SG-W1/E1 rather than on their own belled piers, so there is no bearing question here to
answer, and what governs them is BENDING at a fixed base — they are the balcony's entire
lateral system since the knee braces were deleted. That is
**`notes/balcony_moment_columns.md`**, which works the base moments, the P-M interaction and
the dowel lap by hand. `engineering/spread_footing.py` deliberately declines to grade the
wall footings under them (`_Pier.shared_wall_footing`) for the reason §3 gives about two
authorities on one number: those footings are graded as `retaining_wall/*`.

---

## 4h. What holds the head decides k (2026-12-25)

§4e's k = 1.0 is a LEANING column's: something else holds its head. It is read only where the model shows what
does. Where nothing does, the record is INCOMPLETE and says so; no k is assumed. By hand, a lone 12" round 10'-0"
tall on its own pad, r = 12/4 = 3.0":

```
head held     k 1.0   k lu / r = 120 / 3.0         = 40     over the 34 floor of §6.2.5
head free     k 2.1   k lu / r = 2.1 x 120 / 3.0   = 84     (k 2.0, the ideal value: 80), and a base moment
```

What counts as holding it, read from the post up through its beams (`engineering/head_restraint.py`): a wall of the
building, which is one joined into a run that closes a loop, where the post stands in it or a beam, floor or roof on
the post reaches it; a deck tied to such a wall; or knee braces in BOTH plan directions, each on the frame that ties
this head along it. A guard, a wall standing alone, a platform or roof on columns alone and a brace in one direction
hold nothing.
A post standing on the column, pinned at its foot, holds nothing.

A deck standing on its cast columns alone is the other gap: with no guard on its own sheet more than 30" above
the ground (IRC R312.1.1) its guard load and wind height are not known, and its columns are INCOMPLETE too.

## 5. The bell as a SECTION — flexure and the two shears

§3 asked whether the ground can carry the pressure. It never asked whether the **concrete**
can, and that is half a footing check: soil pressure is a demand on the bell as much as on
the soil, and a bell thin enough to punch through fails at a pressure the ground would have
carried without complaint. Added to `engineering/spread_footing.py` on 2026-09-03
(`BASIS_VERSION` 1 → 2); this section is its oracle, worked by hand in a separate pass.

### 5a. Plain concrete, and that is legal

Neither bell authors reinforcement, and neither needs to. **ACI 318-19 §14.1.4 permits plain
concrete in a footing.** That is a different sentence from §14.1.5, which does not permit a
plain concrete *column* at any stress — the reason `PT-SG-COL` would report INCOMPLETE if its
cage went missing while its bell does not. So the question here is simply whether the plain
section is enough.

Three Code decisions carry the whole derivation, and each is easy to get wrong:

- **The 12" round column becomes an equivalent SQUARE** of the same area (§13.2.7.3):
  `a = sqrt(pi x 12^2 / 4) = 10.635"`, half-side **5.3175"**. Every critical section is
  measured from that square's face.
- **`h` is 10", not 12"** (§14.5.1.7). A plain footing cast against soil gives up 2" of its
  thickness — the Code's allowance for an unformed bottom face poured against dirt. Flexural
  capacity goes as `h²`, so skipping this overstates the section by **44%**.
- **The bell's own weight is EXCLUDED**, unlike in §3. A footing does not punch itself: its
  self-weight goes straight down into the soil directly beneath it, crosses no critical
  perimeter and turns about no column face. §3 includes it because bearing is exactly the
  question of what the soil feels; here it would inflate every demand by about a tenth.

`f'c` is **5,000 psi**. Both bells name `PIER_BASE_12` as of 2026-09-03 — the 12"
plain pour shared with the four breezeway pads — which carries `BURIED_MIX`. Until
then neither `Footing` named an assembly at all and every capacity below was worked at the
presumptive 3,000; **each one in §5c-§5e is therefore 29.1% larger than the figure this note
previously carried**, because every one of them goes as `sqrt(f'c)` and
`sqrt(5000)/sqrt(3000) = 1.291`. The demands did not move: soil pressure does not care what
the concrete is. `sqrt(5000) = 70.711`. `phi = 0.60` throughout, ACI Table 21.2.1.

F0 rather than the court's F3 is earned, not inherited: these two bells carry 42" of true
cover and do not freeze (§5a's levelling-course diagram, and `BURIED_MIX`'s own note).

### 2026-09-14 — the bells became formed 30" square pads, and §5 lost three limit states

Owner's call. Both bases are `Pad`s now — 30" square, 12" thick, bearing at the same
`_pier_bell_bottom_ft` — and `spread_footing/PT-SG-COL` and `-FCOL` have left the
engineering register with them. The reason is grading, not capacity: IRC Table R507.3.1
publishes FLAT-PAD rows, a 36" bell has no row, and so its bearing was a design against the
site's own allowable pressure rather than a lookup. A 30" square has a row.

**What is kept.** The depth, exactly — 42" below the court on undisturbed soil, the
`bottom_elevation` still the derived expression and never a pinned number. So §5a's frost
argument, the 7" levelling bed rather than a 42" replacement section, and the "dig with the
open basement excavation" rule all stand unchanged. Bearing: **6.25 ft² provided against
3.97 ft² required** on the mn-2020 profile's 1,500 psf, d/c **0.64**.

**What is lost, and this is the price of the retirement.** A `Footing` carried
`spread_footing`'s three SECTION states — flexure at the column face, one-way shear and
two-way punching shear — and **nothing grades a `Pad`'s own section.** §5c, §5d and §5e below
therefore describe a calculation the engine no longer performs. They are kept because the
arithmetic is still the arithmetic and the pad is a squatter version of the same problem: a
12" round on a 30" square is a 9" cantilever against a 12" thickness, where the 36" bell was
a 12" cantilever against the same 12", so every one of the three states moves the safe way.
The largest was flexure at d/c 0.145. **But the engine no longer says so**, and a reader who
wants it said has to work §5c–§5e by hand on a 30" square, or author the bases back as
`Footing`s and read the record.

**And the method changed with the shape.** There is no auger and no under-reamer on this job
now: the pit is dug and the pad is formed in the bottom of it. `AN-SG-PLACEMENTS` and the
`params/sunken_garden.py` block above carry that; the under-reamer sentences that survive in
§1 are the record of what this was, not instructions.

Volume falls 0.10 cy each. The 36" `Footing` DREW as a 36" square (9.00 ft²) — that is what
`resolve/envelope.py` does with a post-hosted footing — so the pour was always square and
this takes 3" off each side of it rather than changing its shape.

### 5b. Net pressure

> **REVISED 2026-09-14.** `P_u` fell 1.04% with the tributary (§2 — the porch beams stopping
> at the centre pillars' faces), and **every demand in §5c–§5e is a linear function of `q_u`,
> so all of them fall by the same factor** and no ratio changes by more than 0.002. The table
> below carries the new values; the worked arithmetic that follows is written at the old
> `q_u` and is scaled by **0.98957** to reach them, which is stated here rather than
> re-multiplied through forty lines.
>
> | state | was | is |
> |---|---|---|
> | `q_u` | 10.585 / 10.583 psi | **10.474 / 10.473 psi** |
> | punching `V_u` (§5c) | 6,267 / 6,266 lb | **6,202 / 6,201 lb** |
> | one-way `V_u` (§5d) | 364 lb | **360 lb** |
> | flexure `M_u` (§5e) | 17,856 / 17,854 lb-in | **17,670 / 17,668 lb-in** |
>
> Capacities are untouched — they are section and material, and neither moved. The governing
> ratio is still flexure at **0.145**.
>
> Two things in §5c–§5e below are stale for a reason older than this revision and are left
> alone deliberately: `PT-SG-COL` is worked at `R = 15"` in places, from the days when its
> bell was 30". Both bells have been 36" since 2026-09-10 and the table above is computed on
> that; the 30" lines survive as the record of what the change was worth.

```
                        PT-SG-COL          PT-SG-FCOL
bell diameter               36"                36"      (both, since 2026-09-10)
bell area  pi R^2     1,017.88 in^2       1,017.88 in^2
P_u (§2)                 10,662 lb           10,660 lb
q_u = P_u / A            10.474 psi          10.473 psi   (1,508 psf each)
```

### 5c. Two-way (punching) shear — ACI §14.5.5.1(b)

Critical perimeter at `h/2` from the equivalent square's face, i.e. a square of half-side
`5.3175 + 5.0 = 10.3175"`:

```
b_o = 8 x 10.3175                     =  82.54"
area inside = (2 x 10.3175)^2         = 425.79 in^2

V_u = q_u x (A_bell - 425.79)
  COL   15.242 x (706.86 - 425.79)  =  15.242 x 281.07  =  4,284 lb
  FCOL  10.583 x (1,017.88 - 425.79) =  10.583 x 592.09 =  6,266 lb

V_n = (4/3 + 8/3beta) lambda sqrt(f'c) b_o h,  capped at 2.66 lambda sqrt(f'c) b_o h
beta = 1.0 for a square, so the bracket is 4.0 and THE CAP GOVERNS.
phi V_n = 0.60 x 2.66 x 70.711 x 82.54 x 10  =  93,150 lb        (both bells)

  COL   4,284 / 93,150  =  d/c 0.046   OK
  FCOL  6,266 / 93,150  =  d/c 0.067   OK
```

### 5d. One-way shear — ACI §14.5.5.1(a)

Critical section at `h` from the column face, i.e. `5.3175 + 10 = 15.3175"` from the centre.

**Both bells have a section to check since 2026-09-10.** At 30" `PT-SG-COL` did not: a 30"
bell has only 15" of radius, the critical section landed 15.32" out, and the record
published the state at a zero demand rather than omitting it — a limit state silently
absent reads as one nobody thought of. That behaviour is still guarded
(`test_pier_section_calcs.test_a_degenerate_one_way_section_is_published_and_not_omitted`,
which narrows a copy of this pier to 30" precisely because the house no longer has one),
and the arithmetic below now applies to both.

On a 36" bell (R = 18"):

```
half-chord = sqrt(18^2 - 15.3175^2) = sqrt(324 - 234.63) = 9.454"   ->  b = 18.91"
segment beyond = R^2 acos(x/R) - x sqrt(R^2 - x^2)
               = 324 x acos(0.85097) - 15.3175 x 9.454
               = 324 x 0.55396 - 144.81  =  179.48 - 144.81  =  34.67 in^2
V_u     = 10.583 x 34.67                        =    364 lb
phi V_n = 0.60 x (4/3) x 70.711 x 18.91 x 10    = 10,697 lb
                                                    d/c 0.034   OK
```

### 5e. Flexure at the column face — ACI §13.2.7.1 / §14.5.2.1(a)

The critical section is the equivalent square's face, `x = 5.3175"` from the centre. The
demand is the soil pressure on the circular segment beyond it, about that section:

```
segment area   A = R^2 acos(x/R) - x sqrt(R^2 - x^2)
segment centroid, FROM THE CENTRE:  xbar = (2/3)(R^2 - x^2)^1.5 / A
arm = xbar - x                     <- about the CUT, not the centre

PT-SG-COL   R = 15"
  sqrt(225 - 28.276) = 14.026 ;  acos(0.35450) = 1.20853 rad
  A    = 225 x 1.20853 - 5.3175 x 14.026  =  271.92 - 74.58  =  197.34 in^2
  xbar = (2/3)(196.72)^1.5 / 197.34 = (2/3)(2,759.2)/197.34  =    9.322"
  arm  = 9.322 - 5.3175                                      =    4.005"
  M_u  = 15.242 x 197.34 x 4.005                             = 12,046 lb-in
  b    = 2 x 14.026 = 28.05"    S_m = b h^2/6 = 28.05 x 100/6 = 467.5 in^3
  phi M_n = 0.60 x 5 x 70.711 x 467.5                        = 99,172 lb-in
                                                                 d/c 0.121   OK

PT-SG-FCOL  R = 18"
  sqrt(324 - 28.276) = 17.196 ;  acos(0.29542) = 1.27078 rad
  A    = 324 x 1.27078 - 5.3175 x 17.196  =  411.73 - 91.44  =  320.29 in^2
  xbar = (2/3)(295.72)^1.5 / 320.29 = (2/3)(5,085.4)/320.29  =   10.585"
  arm  = 10.585 - 5.3175                                     =    5.268"
  M_u  = 10.583 x 320.29 x 5.268                             = 17,855 lb-in
  b    = 2 x 17.196 = 34.39"    S_m = 34.39 x 100/6           = 573.2 in^3
  phi M_n = 0.60 x 5 x 70.711 x 573.2                        = 121,594 lb-in
                                                                 d/c 0.147   OK
```

### 5e-bis. The same sections on a formed SQUARE footing (2026-12-25)

No Catlin pier: `PT-SG-COL`'s column (`P_u` 10.474 x 1,017.9 = 10,661 lb, 12" round, `s/2` 5.317") on a 36" x 36" x 12"
footing in 5,000 psi, `h` 10". The strips beyond each cut are rectangles, so no segment formulas.

```
A    = 36^2 = 1,296 in2 = 9.0 ft2     q_u = 10,661 / 1,296            =  8.226 psi
bearing   (7,295 + 1,350 - 990) / 9.0                                 =    851 psf
punching  8.226 x (1,296 - 20.63^2 = 870.3)                           =  7,159 lb   vs  93,150
one-way   8.226 x 36 x (18 - 15.317 = 2.683)                          =    795 lb
          0.60 x 4/3 x 70.71 x 36 x 10                                = 20,365 lb
flexure   8.226 x 36 x (18 - 5.317 = 12.683)^2 / 2                    = 23,818 lb-in
          0.60 x 5 x 70.71 x 36 x 10^2 / 6                            = 127,280 lb-in
```

### 5f. What this says

**Bearing still governs both bells, and by a wider margin than before** — 0.60 on each
(0.83 and 0.60 until both went to 36") against a worst section d/c of 0.15, where the same
comparison at the presumptive 3,000 psi read 0.19. Giving the bells their real mix moved the section states further from governing,
which is the useful direction for a negative result to move: the conclusion below did not
depend on the 29% it gained. The bells are thick relative to their projection (a 9.68" cantilever on
an effective 10" section on `PT-SG-COL`), which is exactly the shape that makes flexure and
shear irrelevant and soil the whole question.

That is a useful negative result rather than a formality. It says the answer to a bearing
problem here is **width, not thickness**, and it is what let §3c's widening be taken
without re-opening the section: `PT-SG-COL` at 36" reads bearing 0.60 and flexure 0.147,
where at 30" it read 0.83 and 0.121. Both piers are a 36" bell at 12" thick, which is a
sound section, and nobody had to re-check it after the fact.

---

## 6. What this note does NOT do

- **No moment BEYOND the Code minimum.** §4e carries `M_2,min` and magnifies it, and shows
  it is inside the eccentricity §22.4.2's 0.80 cap already embeds. What is *not* carried is
  the real bending from the beams landing eccentrically on the column tops: no beam reaction
  is resolved to an offset, so no interaction diagram is drawn. On this loading that is a
  small omission and it is still an omission.
- **No lateral case, and this is the one that matters.** The porch's own east-west path is
  open (`plans/TODO.md`). §4e takes `k` = 1.0 on the strength of the leaning-column
  assumption, and `structural.lateral_racking` reports that assumption as UNKNOWN in as many
  words: every pound of storey shear was given to the braced bays on a diaphragm claim this
  model does not check. **If that claim fails, these two columns are cantilevers, `k` goes to
  2.0, and §4e is re-run against a sway frame's threshold of 22 rather than 34.** Nothing
  here carries wind or seismic into the shafts.
- **No uplift.** `notes/uplift_load_path.md` covers what holds the beams down; nothing here
  checks the pier against net uplift, and a belled shaft is good at resisting it — an
  argument nobody has made in numbers.
- **No settlement and no group effect.** Both would need the boring this site does not have.
- **And there is no depth or width bearing bonus to claim.** IBC §1806.3.3's "increase for
  depth" raises **lateral** bearing only, and all of §1806.3 is scoped to resistance to
  lateral loads; the 2018 IBC has no provision raising presumptive **vertical** pressure for
  a deeper or wider footing. (The +20% per foot to a 3× cap that some references remember is
  1997 UBC Table 18-I-A and did not carry forward.) The only sanctioned escalators are
  §1806.1's one-third with the alternative wind/seismic combinations and §1806.2's *"data to
  substantiate the use of higher values"* — which means a boring, not a table adjustment.
- **No frost check** — `structural.frost_depth` owns that and passes both bells on 42" of
  true cover since 2026-08-29.
- **The tributary rule is a distribution, not an analysis.** As of 2026-09-03 it is
  beam-weighted rather than an even split, which answers the objection this bullet used to
  raise — `FS-SG-PORCH`'s four beams run from a bearing WALL to a column, and the wall now
  takes its half instead of the column taking all of it. What replaces the objection is a
  smaller one in the other direction: every beam is given the FULL joist span as its strip,
  so where two beams' strips overlap the deck is counted twice. **That leaves these numbers
  conservative**, which is worth saying rather than quietly banking. A real analysis would
  distribute by continuous-beam reactions at the joist level; nothing here does.
  **Superseded 2026-09-23**: every beam now carries half of each adjacent bay plus its
  overhang (`engineering/deck_tributary.py`), so the double count is gone. The numbers above
  are this note's history; the live balcony is `balcony_moment_columns.md` §13.
- **No development, splice or dowel detail.** §4 sizes a cage; it does not lap it into the
  bell, hook it, or check the tie hooks and the bar's clear cover against §20.5.1.3. That is
  drawing work and it is not here.
- **`f'c` was presumptive, and now only where a pour states nothing.** 3,000 psi from IRC
  Table R402.2 was hardcoded for the whole engine; since 2026-09-03 a `ConcreteSpec` on the
  pour's assembly is read instead, and every limit state's prose says which of the two it
  used. `f_y` is still 60,000 psi Grade 60, authored in the cage string and assumed by the
  calculation. MN Rules 1309.0402's **5,000 psi FOOTINGS row** is stated for the strip
  footings and, since 2026-09-03, for the two bells as well (`PIER_BASE_12` ->
  `BURIED_MIX`); whether an augered pier BELL is a "footing" for that amendment is
  still not a question this note answers, and at 5,000 psi either way the answer cannot bind.
  **The one pour still graded on the presumptive value is `SUNKEN_GARDEN_COLUMN_12`** — see
  §2 and §4d.

---

## Sources

Every standard and document this note rests on, collected from the citations above.
Citation style is the house style: issue year on first use (`ASCE 7-16 §29.3`),
section form after. A document is listed here only if a number in this note came
out of it.

- **ACI 318-11**
- **ACI 318-19** — §10.6.1.1, §14.1.4, §2.3
- **ACI 318-71**
- ASTM C33
- IBC Table 1806.2
- IRC Table R301.5, IRC Table R402.2
- MN Rules 1309.0402
