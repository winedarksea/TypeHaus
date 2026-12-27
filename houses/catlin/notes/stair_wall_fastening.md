# Stair boards along walls: what fastens them (N19, 2026-12-27)

Hand check for `joints/stair_ledger.py`, `structural.stair_wall_fastening` and the two billing
rows. Replaces the stand-in HUC / LUS hanger billing: none of these boards is a joist end.

## 1. Rows read

**On framed walls:** MiTek technical bulletin #2507 (5/2023), *WSWH Washer Head Interior
Structural Wood Screw, attaching ledger-to-studs with one or two layers of 5/8" gypsum*, one
page; read 2026-12-27 (woodworks.org/wp-content/uploads/MiTek_LedgerGypsum_2507.pdf). WSWH5
(5"), zinc, S-P-F/HF column, allowable shear **per stud**, C_D 1.0:

| Ledger | Screws per stud | lb per stud |
|---|---|---|
| 2x6 | 2 | 390 |
| 2x8 or 2x10 | 3 | 715 |
| 2x12 | 4 | 910 |

Conditions: single 2x ledger; direct to the studs, through one or two layers of 5/8" gypsum, or
one layer of 1/2" OSB (fn 5); screw centred in the stud, 2 1/4" into it (fn 4, 8); stud end
distance 3"; ledger end distance 6" for full values, **half from 2" to 6"** (fn 4). Under 2" none.
Catlin's boards lie on 1/2"-5/8" gypsum, inside fn 5.

**On concrete:** Simpson letter L-A-THDSSLDGR23, as read into the porch ledgers
(`params/sunken_garden.py`, 2026-09-22; its placement figure re-read 2026-12-27 from Simpson's
SE blog; the letter's own link then answered 404). THD50600H6SS through a single 2x8 or deeper,
**19" o.c.** for joists to 18 ft at 40 + 10 psf = (18/2) x 50 = **450 lb/ft**, so 712 lb an
anchor. Anchors 2" from the ledger's top and bottom, 4-8" from its ends, rows 3-5" apart; wall
6 1/4" or thicker, anchor 2" below its top. **Ledger Hem-Fir, DF-L or southern pine** (fn 1).

SPF is not in fn 1, and IRC R317.1 item 7 wants treated wood fastened straight to a concrete
wall below grade. So a stair board on concrete is resolved in **treated southern pine**
(`pt-syp`), which answers both.

## 2. Loads (D 12 + L 40 = 52 psf)

A landing board along a wall takes its own deck strip and every end that frames into it
(`stair_landing_post_hangers.md` §4, §8). A stringer along a wall takes its tread strip. Loads
go to the studs by the lever rule between the two studs either side. A stud within 2" of the
board's end takes no screws and its share goes to the next.

**Worst framed board: ST-M2S `landing-rim-upper-0` on W-M-STRW**, y 383.12..424.62 (41.5").
- Own strip: 52 x 0.125 x 3.458 = 22.5 lb.
- Header `upper-000` wall end (§8): 340 lb at y 383.875.
- Joist 001: strip 6.625 + 8 = 14.625", 42.56" long: 52 x 1.219 x 3.547 / 2 = 112.4 lb at 397.125.
- Joist 002: strip 8 + 5.75 = 13.75": 105.7 lb at 413.125.
- Total **581 lb**. Studs y 392, 408, 425.25 (the last is past the board: no screws).
- Stud 392: 340 + 112.4 x (408 - 397.125)/16 + strip (383.12..400) 9.2 = 340 + 76.4 + 9.2 =
  **426 lb**, 8.9" from the end: 426 / 715 = **0.60**.
- Stud 408: the rest, 581 - 426 = 155 lb (0.22).

Screws: 3 at each of the 2 studs.

**Also near the line: ST-B2M `landing-rim-upper-0`**, stud at y 376, 2.6" from the board's end,
so half value: the header's 307 lb and its share of the strip = 333 of 358 (**0.93**).

**Concrete: ST-B2M `landing-joist-upper-004` on W-B-N2**, x 123.25..168 (44.75").
- Own strip: (423.25 - 414.31)/2 + 0.75 = 5.22"; 52 x 0.435 x 3.729 = 84 lb.
- North end of `landing-rim-upper-1-seg1` at x 168: the check's floor for a rim end, half the
  longest joist smeared along it: 52 x (44.75/24) x 3.115 / 2 = 152 lb (above §4's lever sum).
- Total **236 lb**, 63 lb/ft against 450.
- Anchors: ends 6" in, 32.75" between: two spaces of 16 3/8" ≤ 19", **3 anchors**. The worst
  takes about 180 lb of 712.

Both joists 004: **6 anchors**.

## 3. Not graded

A raked stringer on concrete (none in Catlin): the letter's row is a level ledger, so it reads
UNKNOWN. A skirted stringer on its spacer is billed by `stair_skirt_basis.md` §6.
