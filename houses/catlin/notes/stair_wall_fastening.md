# Stair boards along walls: what fastens them (N19, 2026-12-27)

Hand check for `joints/stair_ledger.py`, `structural.stair_wall_fastening` and the two billing
rows. Replaces the stand-in HUC / LUS hanger billing: none of these boards is a joist end.

## 1. Rows read

**On framed walls:** MiTek technical bulletin #2507 (5/2023), *WSWH Washer Head Interior
Structural Wood Screw, attaching ledger-to-studs with one or two layers of 5/8" gypsum*, one
page; read 2026-12-27 (woodworks.org/wp-content/uploads/MiTek_LedgerGypsum_2507.pdf). WSWH5
(5"), zinc, S-P-F/HF column, allowable shear **per stud**, C_D 1.0:

| Ledger | Screws per stud | down, lb per stud | up, lb per stud |
|---|---|---|---|
| 2x6 | 2 | 455 | 340 |
| 2x8 or 2x10 | 3 | 750 | 625 |
| 2x12 | 4 | 900 | 790 |

(Corrected 2026-12-27: this note first read the DF/SP uplift column, 390 / 715 / 910.)

Conditions: single 2x ledger; direct to the studs, through one or two layers of 5/8" gypsum, or
one layer of 1/2" OSB (fn 5); screw within **3/16" of the stud's center** (fn 4), 2 1/4" into it
(fn 8); stud end distance 3"; ledger end distance 6" for full values, **half from 2" to 6"**, and
**predrill 5/32" from 2" to 4"** (fn 4). Under 2" none. Details: 1 1/2" from the ledger's top,
3/4" from its bottom. Catlin's boards lie on 1/2"-5/8" gypsum, inside fn 5. A stud too short to
keep its 3" past the whole screw group takes none (the head cripple at y 331 behind ST-B2M's
upper stringer ledger).

**A raked ledger on studs is read on the same row.** The row loads the stud along its grain and
the ledger across its grain (fn 8). On a rake the stud's load is the same and the ledger's turns
toward its grain, which is the stronger way (NDS 12.3.4: bearing at an angle lies between the
two). Worst: ST-B2M `stringer-upper-0`, **0.62**. The door head's short cripples and jacks take
no screws, so studs 350.74 and 360 carry it and 37.4" of ledger runs past: 3.97 lb/in x 37.4 =
148.4 lb x (1 + 18.7/9.26) = 448, + between 18.4 = **466 lb** at 350.74.

**On concrete:** Simpson letter L-A-THDSSLDGR23, as read into the porch ledgers
(`params/sunken_garden.py`, 2026-09-22). **It is expired: valid to 12/31/2024.** Its successor
L-A-THDSSLDGR25 is linked from Simpson's SE blog (May 2025), where the placement figure is the
same, but the link answers 404 (2026-12-27), so its table is not read. Get it before the submittal. THD50600H6SS through a single 2x8 or deeper,
**19" o.c.** for joists to 18 ft at 40 + 10 psf = (18/2) x 50 = **450 lb/ft**, so 712 lb an
anchor. Anchors 2" from the ledger's top and bottom, 4-8" from its ends, rows 3-5" apart; wall
6 1/4" or thicker, anchor 2" below its top; board tight to the concrete. **Ledger Hem-Fir, DF-L or southern pine** (fn 1).

SPF is not in fn 1, and IRC R317.1 item 7 wants treated wood fastened straight to a concrete
wall below grade. So a stair board on concrete is resolved in **treated southern pine**
(`pt-syp`), which answers both.

## 2. Loads (D 12 + L 40 = 52 psf)

A landing board along a wall takes its own deck strip and every end that frames into it
(`stair_landing_post_hangers.md` §4, §8). A stringer along a wall takes its tread strip. Loads
go to the studs by the lever rule between the two studs either side. A load **past the last stud**
overhangs: with the last two studs `b` apart and the load `a` past, the last takes P (1 + a/b)
and the next is pried up by P a/b. That relief is not subtracted from the next stud's own load
(the live load past the end may be absent), but it is graded against the uplift column. A stud
within 2" of the board's end takes no screws. Two screwed studs 3" to 4" apart are one station,
worth twice the weaker.

**Worst framed board: ST-M2S `landing-rim-upper-0` on W-M-STRW**, y 383.125..424.625 (41.5").
- Own strip: 52 x 0.125 / 12 = 0.542 lb/in.
- Header `upper-000` wall end (stair_landing_post_hangers.md §8): 340 lb at y 383.875.
- Joist 001: strip 6.625 + 8 = 14.625", 42.56" long: 52 x 1.219 x 3.547 / 2 = 112.4 lb at 397.125.
- Joist 002: strip 8 + 5.75 = 13.75": 105.7 lb at 413.125.
- Studs y 392 and 408 (425.25 is past the board).
- Stud 392: 340 x (1 + 8.125/16) = 512.6; 112.4 x 10.875/16 = 76.4; strip past it 4.8 x (1 +
  4.44/16) = 6.1, between 4.3. **599 lb** of 750 = **0.80**, 8.9" from the end. (With every load
  on at once it is 561.)
- Stud 408: 112.4 x 5.125/16 = 36.0; 105.7 x (1 + 5.125/16) = 139.6; strip 4.3 + 13.7. **194 lb**.
  Up: 340 x 0.508 = 173 of 625.

Screws: 3 at each of the 2 studs.

**ST-B2M `landing-rim-upper-0`**, y 373.375..423.25: stud 376 is 2.6" from the board's end, so 375.
Header 307.3 lb at 374.125, joist 119.9 at 389.375, studs 376 / 392: 307.3 x 17.875/16 = 343.3, +
119.9 x 2.625/16 = 19.7, + strip 6 = **369 of 375 (0.98)**, no margin. The board cannot run
further south: the upper stringer's foot stands there. So one 2x6 stud is added at **y 379.75**
(P-B-STR-LAND), 6 3/8" from the end. The pair 376 / 379.75 is one station at 377.875, worth
2 x 375 = 750. Next stud 392, 14.125" away: 307.3 x (1 + 3.75/14.125) = 388.9; 119.9 x 2.625/14.125
= 22.3; strip past 2.4 x 1.16 = 2.8, between 3.8. **418 lb of 750 = 0.56.** P-B-STR-TRIM at
399.75 is a stud this board crosses too, so it takes screws: 5 studs.

**ST-M2S `landing-rim-lower-1`**: the LVL's 351 lb lands at y 384.0, 13" before the first screwed
stud (384 is 0.9" from the end). Studs 397 and 400 are one station at 398.5 (1,500 lb), the next
416: 351 x (1 + 14.5/17.5) = 641.8; 119.6 x 16.875/17.5 = 115.3; strip 8.3 x 1.44 = 12.0 + 4.7.
**774 lb of 1,500 = 0.52.** Up at 416: 351 x 0.829 = 291 of 625.

**Concrete: ST-B2M `landing-joist-upper-004` on W-B-N2**, x 123.25..168 (44.75").
- Own strip: (423.25 - 414.31)/2 + 0.75 = 5.22"; 52 x 0.435 x 3.729 = 84 lb.
- North end of `landing-rim-upper-1-seg1` at x 168: the check's floor for a rim end, half the
  longest joist smeared along it: 52 x (44.75/24) x 3.115 / 2 = 152 lb (above §4's lever sum).
- Total **236 lb**, 63 lb/ft against 450.
- Anchors: ends 6" in, 32.75" between: two spaces of 16 3/8" ≤ 19", **3 anchors**. The end one: 151 x (1 + 6/16.375) = 206, +
  strip 11.3 x 1.18 + 15.4 = 28.8: **235 lb** of 712 (0.33).

Both joists 004: **6 anchors**.

## 3. Not graded

Uplift on a concrete anchor: the letter prints a downward line load only, so the check compares uplift with that
same row. The worst here is 59 lb of 712.

A raked stringer on concrete (none in Catlin): the letter publishes a spacing for joists on a
level ledger, not an anchor's load, so nothing carries over to a rake and it reads UNKNOWN. A skirted stringer on its spacer is billed by `stair_skirt_basis.md` §6.
