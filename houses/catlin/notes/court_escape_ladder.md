# Court escape ladder (D-B-SUNKEN), hand oracle, 2026-12-06

Independent of `code.R310_1_storey_egress`; every figure is from the authored numbers.
Supersedes the 2026-11-27 side-step ladder through `RL-SG-PORCH-GATE`. The gate stood in
the porch's required south guard 110" over the court floor, the curtain crossed its exit, and
its rails stopped short. Rejected options: `DESIGN-LOG.md`, "Court escape: ladder through a
porch hatch".

## Why a route is needed
- Court floor `SL-SG-FLOOR` top -109.4375"; site grade -34"; yard -40" (`params/sunken_garden.py`).
  Well depth = 109.4375 - 34 = **75.4375"** to grade. Over R310.3.2.1's 44".
- The court is walled on all sides. Minn. R. 1309.0310 amends R310.1: the opening must lead to
  a public way or a yard/court that opens to one. It adopts R310.3/R310.4 unamended.
- Minn. R. 1309.0310 exceptions 2/3 (sprinklered basement) are not used: the owner chose a ladder.

## Code read (IRC 2018, UpCodes 2026-11-27)
- **R310.3.2.1**: an area well deeper than 44" takes a permanently affixed ladder or steps,
  usable with the door fully open, exempt from R311.7. Rungs: inside width >= 12", projection
  >= 3" from the wall, <= 18" o.c. for the full height.
- **R310.4**: a bar, grille, cover or similar device over the route releases from inside
  without key, tool or special knowledge, and no more force than normal operation. The hatch
  is such a device: it has a slam latch with an inside release handle and a spring assist.
- **R310.2.4-style path**: the well's roofed part (under the porch) is still the well. Headroom
  under FS-SG-PORCH from the court floor: plank 0.94" less 1" board and 11 1/4" joist = -11.3"
  soffit, **98.1"** clear.
- The 2024 IRC (Minnesota's pending adoption) moves this to R319.4, "not obstructed by the
  opening". The ladder stands 2.3 m south and 0.6 m east of the door's swing. It still passes.

## Ladder (Acudor LAD-AL, cut to 108", `plan/court_ladder_types.py`)
- Published (submittal sheet, read 2026-12-06): 15/16" square aluminium rungs at 12" o.c.;
  3/8" x 2 1/2" aluminium side members; **7" stand-off brackets**; 300 lb at midspan; custom
  lengths. Drawing: 18" overall, 17" between side members, 8 1/4" deep.
- Rise to the plank: 0.94 - (-109.4375) = **110.375"**.
- Rungs 12" first, 12" o.c.: 12, 24, ..., 108" (9 rungs). Top rung 108" = -1.4375" abs; the
  plank is **2.375"** above it (<= 18"). First rung 12", spacing 12", both <= 18".
- Inside width 17" (>= 12"), projection 7" (>= 3"). R310.3.2.1 passes on every term.
- Rails end at the top rung: rail top 108 15/32" = -0.97" abs. The lid sits flush with the plank
  (+0.94"). **Order:** rails cut so they clear the lid's underside by at least 1/2" on the shop
  drawing.
- Hand hold: Bilco **LU-4** LadderUP post (aluminium) on the top two rungs. It locks up 42" over
  the plank and retracts under the lid. `rail_extension` = 42 + 2.375 = 44.375" over the top rung.

## Location
- Host `W-SG-E1` court face (x 26'-6"), left face of the S->N wall, centre 37 1/8" from its
  south node (y -11'-0"): y = **-7'-10 7/8"**, the hatch's centre line.
- Footprint x 25.8125'..26.5', y -8.656'..-7.156'. Rung line x = 26.5 - 7/12 = **25.917'**
  (25'-11"), y -8.615'..-7.198' (17").
- Toe clearance: 7" to the wall face below `BM-SG-LDGE` (soffit -11 1/4"). The 96" rung is at
  -13.4" abs, below it. Only the top rung sits beside the ledger, 26.375 - 25.917 = **5.5"**
  off its face. That is a step-off, not a climbing rung.
- Brackets: three pairs, the top one below the ledger soffit, clear of the Titen HD rows
  (3 1/8" and 8 1/8" below the plank top). Stainless anchors into the wall; aluminium
  brackets on isolation tape.
- Door swing: D-B-SUNKEN swings IN (leaf x 6.52..7.28 m, y +0.09..0.86 m). The ladder is
  2.3 m south and 0.6 m east of it, so it is usable with the door fully open.

## Hatch (Bilco J-AL special size, `FURN-SG-ESCAPE-HATCH`; hole `FO-SG-HATCH`)
- Framed (rough) opening = frame outside: x 23'-0" to 26'-4 1/2" (`BM-SG-LDGE`'s face),
  **40 1/2"**; y -9'-0 3/4" to -6'-9", **27 3/4"**.
- North-south it is boxed by what may not move. South: the SE guard post's 4.99" base, centre
  (26.281', -9.281'), north edge -9.073'. The rough edge at -9.0625' is 1/8" clear of it.
  North: daybed line 003 (3-2x12, south face -6.625'), which must stay on its authored line
  (`notes/court_daybed_anchor.md`). The north trimmer packs flush to it.
- Clear opening (2 1/8" channel assumed, **confirm on the shop drawing**): 40.5 - 4.25 =
  **36 1/4" E-W**, 27.75 - 4.25 = **23 1/2" N-S**. Lid x 23.177'..26.198', y -8.885'..-6.927'.
  23 1/2" runs across the climber's shoulders (they face east), more than R807.1's 22"
  scuttle minimum, used here only as a size reference.
- Rungs inside the clear: east 26.198 - 25.917 = **3 3/8"**, north and south **3 1/4"** each.
  Climbing side, rung line to the lid's west edge: 25.917 - 23.177 = **32.9"** (OSHA 1910's
  30" is met, though nothing here requires it).
- Curtains (`notes/porch_enclosure.md`): the front run's hem, y -8.9375', is 5/8" south of the lid
  edge, on the south channel. The east flank moved 26'-0" to **26'-3"**, 5/8" east of the lid
  edge, on the east channel. Neither hem lands on the lid.
- Order: 300 psf, aluminium, compression-spring assist, automatic hold-open arm, slam latch
  with an inside release handle (R310.4), hinged on the WEST edge so the open lid stands
  behind the climber, recessed pan for the composite plank if offered. The frame sits on 2x2
  KDAT ledger strips on the four faces at the frame's depth (shop drawing), with isolation
  tape between aluminium and the treated wood.

## Framing (`resolve/floor_openings.py`, IRC R502.10)
- Joist lines 001 (y -8.4375') and 002 (-7.4375') are cut. They are tail joists from
  `BM-SG-LDGW`'s face (9.625') to the header's west face (22.875'): **13.25'**. R502.10: tail
  joists over 12' hang on framing anchors at the header, so **2 x LUS210SS** (the spec
  `CN-SG-LUS-HATCH` in `params/court_escape.py`; the takeoff bills them).
- Header: one 2x12 at x 22.875'..23.0', spanning between the trimmer centrelines
  (-9.125' to -6.6875') = **2.44'**. That is under R502.10's 4', so a single header and single
  trimmers. Its ends are end-nailed to the trimmers (hangers are needed only past 6').
- The trimmers run ledger to ledger, bearing to bearing (y -9.125' and -6.6875'). Each end
  hangs in a ledger: **4 x LUS210SS more, which the engine does not bill** (a `trimmer` is
  not a hangable category in `hardware/config.py`; widening it re-bills three other decks).
  Add them to the order by hand. The south trimmer cuts the guard's eight inner-row
  blocks in two. The SE post's inner screw row (y -9.125') lands on the trimmer itself.
- East edge: `BM-SG-LDGE`'s face (`bearing_refs`). The cut lines' 3" stubs are not laid.
- Header check (SP No. 2 2x12, wet, Fb 750 psi, S 31.6 in3): each tail joist delivers
  13.25/2 x 1' x 50 psf = 331 lb at 0.69' and 1.69' from the south support. R_s = 331 x
  (1.75 + 0.75)/2.44 = 339 lb; M = 339 x 0.69 = 233 lb-ft; fb = 233 x 12/31.6 = **88 psi**.
- South trimmer (16.75' span): the header reaction of 339 lb plus half the lid's load (40 psf
  live + 10 dead over 2.31' x 3.375' = 390 lb, so 195 lb) together act at about 2.5' from
  `BM-SG-LDGE`. R_w = 535 x 2.5/16.75 = 80 lb; M = 80 x 14.25 = 1,140 lb-ft. Its own strip,
  about 0.16' x 50 psf = 8 plf, adds 280 lb-ft. fb = 1,420 x 12/31.6 = **539 psi, 0.72**.
  Nothing in the engine grades this; `structural.deck_joist_span` reads only the span.

## Route chain
court floor -> `LAD-SG-ESCAPE` (9 rungs, under the porch, out of the rain) -> push the lid up
(spring assist, auto hold-open; it swings west) -> step forward off the top rungs onto the
hatch's east channel, holding the LU-4 post -> the east-flank magnetic walk-through
(passive, at y ~ -7'-6", the stair-head centre) -> `BM-SG-LDGE`'s top and E1's 12 1/4" top ->
`ST-SG-PORCH` head (arrival +0.94", x 27.5') -> 5 risers of 6.788" to `SL-SG-STAIRPAD`
(-33", 7" over the -40" yard, under R311.7.5.1's 7.75").
The porch's south guard (`RL-SG-PORCH`) is whole again: no gate, and R312 reads a continuous 42".

## Cost (estimates, before tax and labour; no price was read, `prices.toml [placeables]`)
Ladder $350-700, LU-4 post $450-800, hatch $1,800-3,500: **$2,600-5,000**. The header, two 17' trimmers and two
header hangers bill through framing; the four trimmer-end hangers do not (see Framing). Install: about a day to cut and head the
porch framing before the plank, and a half day for the ladder and its anchors.

## AHJ asks (record, do not resolve here)
1. The court, the porch and its stair as the "yard or court that opens to a public way"
   (Minn. R. 1309.0310's R310.1 amendment).
2. The hatch as a device on the route under R310.4: spring assist, hold-open, inside release.
3. The ladder in the roofed part of the well, under the porch.
