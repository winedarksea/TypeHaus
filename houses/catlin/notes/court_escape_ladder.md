# Court escape ladder (D-B-SUNKEN), hand oracle, 2026-12-25

Independent of `code.R310_1_storey_egress`; every figure is from the authored numbers.
Hung as sold (owner, 2026-12-25). Supersedes the 2026-11-27 side-step through `RL-SG-PORCH-GATE` and the 2026-12-06 porch
hatch (`DESIGN-LOG.md`, "Court escape: ladder through a porch hatch" and "Court escape: back
to a plain ladder").

## Why a route is needed
- Court floor `SL-SG-FLOOR` top -109.4375"; site grade -34"; yard -40" (`params/sunken_garden.py`).
  Well depth = 109.4375 - 34 = **75.4375"** to grade. Over R310.3.2.1's 44".
- The court is walled on all sides. Minn. R. 1309.0310 amends R310.1: the opening must lead to
  a public way or a yard/court that opens to one.
- Minn. R. 1309.0310 exceptions 2/3 (sprinklered basement) are not used: the owner chose a ladder.

## Code read (IRC 2018 R310.3.2.1, UpCodes 2026-11-27)
Area wells for escape doors deeper than 44" take a permanently affixed ladder or steps usable
with the door fully open; they are exempt from R311.7. Rungs: inside width >= 12", projection
>= 3" from the wall, <= 18" o.c. for the full height. **Climbing holds alone fail the rung
text.** No cover, grille or gate stands on this route, so R310.4 has nothing to grade.

## Ladder (Tri-Arc WLA6SS, `plan/court_ladder_types.py`)
- Rise to W-SG-E2's top (0'-0"): **109.4375"**.
- Read off the listing: 10 rungs at 12", side-step exit, 10'-2" (122") overall, 18" step width.
  Inferred, no drawing found: first rung 12" up, so rungs at 12, 24, ..., 120" (10), and the
  rails ending 2" over the tenth.
- The climber steps off the highest rung at or below the wall top: rung 9, 108" (-1.4375" abs);
  the wall top and terrace ground are **1.4375"** above it (<= 18"). First rung 12", spacing 12".
- Rung width 18" inside (21-1/16" overall), 7" stand-off (assumed, **confirm before
  ordering**): >= 12" and >= 3".
- Hand hold: rung 10 at 120" is **10-9/16" over the wall top**; the rails end at 122",
  **12-9/16"** over it. `integrity.wall_mount_below_ceiling` allows a side-step ladder's top
  past its host by what stands over the rung stepped from (122 - 108 = 14" >= 12-9/16").

## Location
- Host `W-SG-E2` court face (x 26'-6"), left face of the S->N wall, 178" from its south node
  (y -27'-4"), so the centre is **y -12'-6"**. Footprint x 25.792'..26.5', y -13.378'..-11.622'.
- A side is the strip from the rail out 0.6 m (23-5/8"), back over the wall into the bed.
  The 0.6 m is the engine's exit reach, not a code figure.
- **South** (y -13.378' to -15.347'): W-SG-E2's top and `PB-TER-E`, no wall, post, guard or
  equipment: the side step the check credits. Plants are not graded. `PB-TER-E` is staked
  tomatoes (`PT-SOL-TOMATO`, 42" mature, 24" spread) at 36" o.c. on x 29.0'.
  **Nothing is planted in the first 24" south of the ladder** (y -13.378' to -15.378', the bed's
  `keep_clear`; owner, 2026-12-25). The row's north station (y -13.42') is left out: four
  plants, the nearest at y -16.43', its spread stopping at -15.43'. Soil and fill run on.
- **North** (y -11.622' to -9.654'): the E1/E2 joint (y -11'-0") is 7-1/2" past the rail, both
  wall tops at 0'-0", so it is no step. `PT-SG-BF3` (on E1, y -10.333'..-9.333') stands
  **15-1/2" past the north rail**, inside the strip, so the check counts that side blocked.
  A climber still has those 15-1/2" to the post.
- Nothing is overhead: the porch plank ends at -9'-6" and the balcony at -10'-5 1/4".
- The foot stands on FT-SG-E2's toe, flush with the court floor (`FO-SG-TOE-E` voids the slab
  rim there).
- Door swing: D-B-SUNKEN swings IN (leaf x 6.52..7.28 m, y +0.09..0.86 m). The ladder is 3.6 m
  south of it, so it is usable with the door fully open.

## Route chain
court floor -> `LAD-SG-ESCAPE` (rungs 1-9) -> holding rung 10 and the rails, step off to the
south onto W-SG-E2 (12 1/4" wide, 0'-0") -> `PB-TER-E` ground (0'-0", x 27.53'..30.5') — open
ground, the yard the route ends in. Onward to the lower yard is over the terrace's W-RG-EAST
apron (capped at 0'-0", yard -40") or north to the stair pad (-33") past the return.

**No guard at the court edge (decided, #158).** `PB-TER-S/-W/-E` are planted ground, crossed only
to escape and not a walking surface, so none is drawn over the 9'-1 1/2" drop
(`params/raised_garden.py`). The official has not agreed: C-101 and A-101 print it as an open
item (confirm it is planted ground nobody walks on, or add a guard, IRC R312.1).

The porch's south guard (`RL-SG-PORCH`) is whole: no gate, no hatch.

## Cost (retail, before tax and labour)
Ladder $241-399 (`prices.toml [placeables]`); wall anchors unpriced. Install: a few hours,
4-6 stainless wedge anchors into E2.

## AHJ asks (record, do not resolve here)
1. The terrace as the "yard ... that opens to a public way" (Minn. R. 1309.0310's R310.1
   amendment), with the 40" apron and the 33" drop to the stair pad beyond it.
2. No guard where the planted terrace meets the court (decided above): confirm it, R312.1.1
   governing walking surfaces, or a guard is added.
3. The side step at the top: rung 10 and the rails, 10 9/16" and 12 9/16" over the wall top, as
   the hand hold (no IRC length is published).
