# The study's hoist on one rafter — hand-worked basis

**House:** catlin
**Structure:** `APPL-A-HOIST` (VEVOR PA200, corded) under `RF-HOUSE`'s added rafter at y = 30"
**Written:** 2026-12-21, by hand; moved 6" south 2026-12-25, clear of ST-S2A's new rail. Nothing in the engine grades it.
**Companions:** `roof_rafter_span_read.md` (the rafter's own span), `study_void.md` (the nook
where loads land), `spiral_stair_basis.md`.
**What is asked of the reviewer:** agree that a load may hang from an I-joist's web this way.

> ⚠ **No maker publishes a rule for a load hung from a TJI's web.** Weyerhaeuser's TB-808 covers
> a load hung from the bottom FLANGE: 500 lb in any 5 feet, 250 each side. It is not used here,
> and the 525 lb below would exceed it. This mount rests on this note's arithmetic alone.

> ⚠ **200 lb posted limit. One line only, never the doubled hook.** Doubled is 2 × 440 + 24 = 904
> lb, which puts the rafter at 1.05 in bending with no snow at all.

> ⚠ Materials only. Never a person, and nobody in the study below the load.

---

## 1. Load

| term | working | value |
|---|---|---|
| Rated single line | maker | 220 lb |
| Doubled for a jerk or a snag | the hoist has no overload cut-out | 440 lb |
| Hoist | maker | 24 lb |
| Subtotal | | 464 lb |
| **Design P on the rafter** | tube, straps, blocks and some room | **525 lb** |

## 2. The rafter

One 11 7/8" TJI 230 like the rest, same seats and stiffeners. Its twin on the west slope takes the
other end of the ridge strap, so the added line is two rafters. Lines at 24 and
48 stand 6" and 18" away, so it still carries (6 + 18)/2 = 12" of roof. Horizontal span 17.96'; the hook is at x = 296,
6.67' from the ridge and 11.29' from the eave.

| term | working | value |
|---|---|---|
| M, hook | 525 × 6.67 × 11.29 / 17.96 | 2,200 lb-ft |
| M, rope hangs 1.25" down-slope of the tube | 440 × 1.25 / 12 | 46 lb-ft |
| Roof dead, 15 psf of slope at 6:12 | 15 / 0.894 | 16.8 psf on the flat |
| M at the hook, roof dead | 16.8 × 6.67 × 11.29 / 2 | 632 lb-ft |
| M at the hook, snow 35 psf (below) | 35 × 6.67 × 11.29 / 2 | 1,318 lb-ft |

| case | working | value | allowable | ratio |
|---|---|---|---|---|
| **Dead + hook** | 632 + 2,246, C_D 1.0 | 2,878 | 4,215 | **0.68** |
| Dead + 0.75 (hook + snow) | 632 + 1,685 + 989, C_D 1.15 | 3,306 | 4,847 | 0.68 |
| Dead + hook + full snow | not a code case, C_D 1.15 | 4,196 | 4,847 | 0.87 |
| Ridge reaction, that case | 525 × 11.29/17.96 + 51.8 × 8.98 | 795 lb | 1,485 with stiffeners | 0.54 |
| Ridge thrust, LSTA18 | 795 × 0.5 | 398 lb | 687 | 0.58 |
| Shear at the hook | 525 at worst | 525 lb | 1,655 | 0.32 |

Snow is 0.7 × 50 psf ground (MN Rules 1303.1700, `plan/site.py`) = 35, this roof being over heated
rooms, C_t 1.0. The canopies' 42 is the same snow with C_t 1.2, for a roof open to the cold below.

## 3. The mount

Both sides of the web: a plywood block 12" long, 1 1/8" thick (3/4 + 3/8, glued), 1/8" shorter
than the clear web, glued and nailed to it. Over each block a 4" × 1/4" flat steel strap. Two
1/2" bolts on the joist's mid-depth, 2" apart, through strap, block, web, block and strap. The straps
pass down beside the bottom flange and through the ceiling, and a level 1 3/4" square × 1/8"
steel tube is welded across them, running north-south. The hoist's 2" × 1.8" clamps take the tube.
**No hole, screw or cut in either flange.**

**The load is not centred.** The rope walks about 2.6" along the drum, and the hoist's own weight sits
about 5.5" to the motor side. The straps stand 2.88" apart, centre to centre.

| term | working | value |
|---|---|---|
| Couple across the joist | 440 × 2.6 + 24 × 5.5 | 1,276 lb-in |
| Motor strap | 464/2 + 1,276/2.88 | 675 lb down |
| Far strap | 464/2 − 1,276/2.88 | 211 lb **up** |
| Share of the rope's pull on the motor strap | 0.5 + 2.6/2.88 | 1.4 × |

So size each strap and bolt for 1.4 times the load, not for half of it.

| part | working | value | allowable | ratio |
|---|---|---|---|---|
| Strap, tension on the net section | 675 / ((4 − 0.5625) × 0.25) | 786 psi | 21,600 | 0.04 |
| Bolts, centred load | 1/2" bolt, 2 5/8" of wood, F_e 2,450 psi (G 0.42), mode I_m: 0.5 × 2.625 × 2,450 / 5 = 643 lb each; load 464/2 | 232 lb | 643 | 0.36 |
| **Bolts, with half the couple and the rope's 1.25"** | V = 232 + 440 × 1.25/2 = 507 lb a bolt; M = 319 lb-in; bearing 614 psi | 614 psi | 490 × 1.6 (shock) | **0.78** |
| **Straps bent the weak way, other half** | 638 lb-in on the net strap at the bolts: S = 2.875 × 0.25²/6 = 0.030; 0.75 F_y | 21,300 psi | 27,000 | **0.79** |
| Tube, over the motor strap | 1,276 / 0.411 at most | 3,100 psi | 21,600 | 0.14 |
| Glue line, block to web | 464 / (2 × 12 × 9) | 2 psi | — | small |

The bolts' bearing: with q on the wood, a one-sided length a and the other b, a + b = 2.625,
q(a − b) = V and qab = M, so 1.72q² − Mq − V²/4 = 0; q = 307 lb/in, or 614 psi on 1/2".

**The couple also twists the rafter.** Two solid blocks at the hook, to the rafters at y = 24 and
48, take it as 1,276/24 = 53 lb up and down. The south gap is only 3 11/16" clear: a solid 2x rip
on end. They are required, not optional, and are not in the model yet (`plans/TODO.md`).

## 4. Using it

- The raised hook stops about **51" above the attic floor** (ceiling 68" there). A load on a short
  sling clears the 36" guard line only when the guard is out.
- `RL-A-HOIST` is the removable guard, x = 277, y 9 to 39.5. **Take it out only while lifting,
  with the person on the nook tied back or standing west of x = 252, on the gallery, and refit both bases
  before anyone else comes up.** Fitted, it is a full 36" guard.
- The hook is at (296, 30). ST-S2A's rail, a 30" circle about (311, 69), passes 41.8 − 30 = 11.8"
  from it. Guide a wide load by hand so it does not catch the rail.
- Carry the desk (x 220 to 268, y 7 to 31) out first: loads land there.
- Pull loads in by hand, west over the nook edge. The maker gives no side-pull rule; a hand pull of
  40 lb adds 40 lb to the tube and nothing worth computing to the bolts.
- Keep it unplugged or switched off when idle. No safety listing was found for this hoist.
- The attic air handler does not go up on it (`attic_appliance_access.md`).

## 5. What is NOT graded here

- The hoist, its rope, clamps and limit switch: the maker's.
- Welds (fillets all round a 1 3/4" tube at these loads are far under capacity).
- The web's own bearing in OSB, taken as part of the 2 5/8".
- Any lift with full design snow on the roof: 0.87 above, but there is no reason to do it.

## Sources

- Weyerhaeuser TJ-4000 (July 2025) pp.6, 13, 32; TB-808 (July 2025); ESR-1153 Table 3
- AWC NDS 2018 §12.3 (bolt yield modes, F_e⊥ = 6,100 G^1.45/√D), §11.3.2 (impact limited to 1.6
  for connections)
- VEVOR PA200 product page, SKU YKGSS440-110VNJ3CV1, and its manual, read 2026-12-21
- `library/symbols/electric_hoist.py` for the drum, rope and clamp positions (scaled from
  the maker's picture, ±1/4")
