# What holds the two outside stairs' stringers (2026-12-24)

`ST-SG-PORCH` and `ST-G-SERVICE`: five risers each, treated 2x12 stringers at most 9" on center.
Model: `Stair.head_ledger` / `Stair.foot_cleat`, `resolve/stairs/straight_ends.py`. Graded inside
`structural.stair_stringer`. Test: `tests/test_stair_stringer_ends.py`.

## 1. Steel stringers were looked at first

The owner likes the starter's court steps (Pylex 13904). That stringer has fixed 7 1/2" steps, four
treads and 37 1/2" of rise. These flights climb 33.94" (porch) and about 32 7/8" (garage), so one riser
would be about 4" short, and IRC R311.7.5.1 allows 3/8" between risers. Clips and anchored cleats are
the owner's other choice.

## 2. What each end has

| End | Porch | Garage |
|---|---|---|
| head | 2x8 treated ledger on W-SG-E1, x 330 3/4"-332 1/4"; one LSCZ per stringer | on the wall's 1 3/4" of core, a shim pack each (`garage_service_door_outswing.md` §3) |
| foot | on SL-SG-STAIRPAD, notched over a flat 2x4 | on SL-G-FLOOR, notched over a flat 2x4 |

## 3. Head loads

40 psf live + 12 dead. Porch stringer: 9" x 42 1/2" x 52 psf / 2 = **69 lb**. Add a 300 lb point load
wholly on one head: **369 lb**. LSCZ, 650 lb in SPF/HF: 0.57 (Simpson C-C-2026 p. 321; IAPMO UES
ER-280 Table 2). The ledger is 7 1/4" deep against the 4 1/8" the figure wants; the stringer's lowest cut
is 0.11" below it (2 5/8" allowed); the ledger runs 2" past the outer stringers' faces, so the outer
connectors' tabs are 3 1/2" from its ends.

## 4. Ledger to wall

Simpson letter L-A-THDSSLDGR23, as the porch's own ledger uses it: Titen HD THD50600H6SS through a
single 2x8, 19" on center for joists to 18 ft at 40 + 10 psf.

| Letter | Here |
|---|---|
| 19" o.c. at 18 ft of joist, about 9 ft x 50 psf = 450 lb/ft of ledger | 17 5/8" o.c.; (3.54 ft / 2) x 52 = 92 lb/ft |
| 2" from the ledger's top and bottom | 2" |
| 4" to 8" from its ends | 6 7/8" |
| rows 3" to 5" apart | 3 1/4" |
| wall 6 1/4" thick or more; anchor 2" below its top | 12"; top anchor about 9" below |

The three anchors stand mid-bay, clear of the connectors: `CN-SG-STLDG-1..3`.

## 5. Feet

Bearing left on the slab past the notch: 7.7" porch, 8.3" garage, against R502.6's 1 1/2". The cleat
only stops the foot sliding. The 1/4" stainless concrete screws, one between each two stringers, are a
placement detail: no published slab row was read, no load is claimed, and they are not billed.
