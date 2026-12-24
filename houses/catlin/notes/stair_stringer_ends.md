# What the main stair's stringers hang on and stand on (2026-12-24)

Model: `resolve/stairs/stringer_ends.py` (boards and end cuts), `joints/hung.py` (the
connectors), graded inside `structural.stair_stringer` (`checks/structural/stair_stringer_ends.py`).
Tests: `tests/test_stair_stringer_ends.py`. Each flight has three 2x12s: one ledgered to a wall
its whole length and two free. This note is the free ones, both flights of ST-B2M and ST-M2S.

## 1. What was there

Nothing. A 2x12 cut at 7.3642:10 is 11.25 × √(7.3642² + 10²) / 10 = **13.97" deep plumb**, and
at 7.5297:10 **14.08"**. The head stood against a 2x8 whose bottom was above most of the cut, the
upper head of ST-M2S against an open-web truss, and ST-M2S's lower foot over the well's edge.

## 2. What each end has now

| End | ST-B2M | ST-M2S |
|---|---|---|
| lower foot | basement slab | runs 6 5/8" down past the subfloor, on a 2x4 ledger nailed to FO-M-STAIR's LVL trimmer |
| lower head | landing edge board is a 1 3/4 x 11 7/8 LVL; LSCZ | same |
| upper foot | notched over a 2x4 ledger on the landing's 2x8 edge joist | same |
| upper head | FO-M-STAIR's LVL trimmer; LSCZ | 1 3/4 x 4 7/8 LVL block on the doubled truss beside FO-S-STAIR; LSCZ |

FO-S-STAIR's trusses are unchanged. The block is ripped from the landing LVL's stock: a
full-height one would stand where the last riser board is. It is 1 3/4", not a 1 1/4" rim, because
the connector's nails are 1 1/2" long (§3).

ST-M2S's corner 4x4 is slotted 1 3/4 x 1 3/4 x 4 5/8 for the LVL, which bears in the slot. Beside
P-M-STRWELL-SS ST-B2M's LVL hangs on a HUCQ1.81/11-SDS (`stair_landing_post_hangers.md` §3).

## 3. What the documents say

- **Simpson C-C-2026 p. 321, LSC/LSCZ.** (8) 0.148 x 1 1/2 in the rim, (8) in the stringer's wide
  face, (1) in its narrow face, "second-to-last hole". Standard installation, floor (100): **650 lb
  SPF/HF**, 755 DF/SP. Rim bottom to connector top **4 1/8" min.**; connector below the rim
  **2 5/8" max.** Fn. 4: "When LSC is installed at end of rim board over support framing, use
  standard load."
- **IAPMO UES ER-280 (10/24/2023) Table 2** fn. 5: "A minimum distance of 3½ inches measured from
  the LSCZ adjustable stringer connector tabs to the end of the rim joist is required." Fn. 4: 3/4"
  from the lowest fastener to the rim's edge. §3.2.2: the main member is at least as thick as the
  fastener is long.
- **AWC DCA 6-2015 Fig. 31**: "sloped joist hanger, minimum vertical capacity of 625 lbs". 650 clears it.
- **IRC 2018 Table R602.3(1) item 28**, ledger strip supporting joists or rafters: **3-16d common**
  (3 1/2" x 0.162") at each joist, face nailed. R502.6.2: a ledger strip not less than nominal 2x2.
  R502.6: 1 1/2" of bearing on wood.

The item 28 row is for joists. A stringer foot is read as one: same strip, same bearing.

## 4. Loads by hand (40 live + 12 dead = 52 psf)

End load = 52 × strip × run / 2. A strip reaches half way to the next stringer, or to the tread's end.

| Stringer | strip | run | end load |
|---|---|---|---|
| ST-B2M lower, inner | 182.0 − 170.25 = 11.75" | 61.0" | 52 × 0.979 × 5.083 / 2 = **129 lb** |
| ST-B2M lower, center | 201.75 − 182.0 = 19.75" | 61.0" | 52 × 1.646 × 5.083 / 2 = **218 lb** |
| ST-B2M upper, center | 20.5" | 61.625" | **228 lb** |
| ST-M2S lower, center | 19.66" | 71.375" | 52 × 1.638 × 5.948 / 2 = **253 lb** |
| ST-M2S upper, center | 18.66" | 69.625" | 52 × 1.555 × 5.802 / 2 = **235 lb** |
| ST-M2S upper, inner | 11.64" | 69.625" | **146 lb** |

Governing head 253 / 650 = **0.39**. The end of a strip shared with a wall-held stringer takes no
credit for the wall.

## 5. Fit

| Head | carrier behind it (4 1/8" min.) | below it (2 5/8" max.) | tab to end (3 1/2" min.) |
|---|---|---|---|
| ST-B2M lower | 4.51" | 1.36" | 3.50" |
| ST-B2M upper | 4.29" | 1.12" | over 3.5" |
| ST-M2S lower | 4.85" | 1.14" | 3.50" |
| ST-M2S upper | 4.85" | 1.99" | 3.50" |

Two inner stringers stood 3/4" from the partition, where the tab was too near the end of its
board. ST-B2M's lower one moves 1 1/2" and ST-M2S's upper one 2" into the flight.

Free runs, carrier to carrier: 61.0, 61.625, 71.375 and 69.625", all under DCA 6's 72".

## 6. The truss order

The doubled truss beside FO-S-STAIR (y = 310") carries ST-M2S's upper heads: **235 lb at x = 144.4"
and 146 lb at x = 162.2"** (`params/truss_orders.py`). The maker must accept the block, 3-16d
common into the 1 1/2" bottom chord at each stringer, and the two loads. Until then the truss row
stays open; the block's nailing into a truss chord is this note's reading of item 28, not the maker's.

## Open

- The wall-held stringers' own ends: no end carrier. Their ledger and the partition spacers' screws
  hold them (`stair_skirt_basis.md` §6).
- The landing LVL's wall-side end frames into a rim end-on, ungraded, like every other landing
  joist (`stair_landing_post_hangers.md`, Open).
