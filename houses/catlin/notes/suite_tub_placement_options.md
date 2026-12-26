# Suite bath tub placement: options (2026-11-28)

> **Superseded 2026-12-26 (owner).** The tub is on the west wall, its valve end north at a 4 1/2" `W-S-STE`, and a 60"
> vanity has W-S-C2C. See DESIGN-LOG, "Suite bath turned round a 60 in. vanity". The Sterling 71370126 facts below still hold.

## Built: option R (owner, 2026-11-28)

The owner chose R to lose the furring and the tiny shelf. What went into `plan/`:

| Item | Built |
|---|---|
| Tub | `FX-TUBSHOWER-60-DIVERTED-RH` (new, `plan/fixture_types.py`): Sterling Ensemble Medley **71370126**, right drain = wall set 71374106 + bath 71171120. Spec sheet [71370126](https://techcomm.kohler.com/techcomm/pdf/71370126_spec_US-CA_Sterling_en.pdf) (11-24-2026, p.2): drain 8 1/4 off the end, 14 5/8 off the back, 1/4 drain bottom to floor, 74 1/4 to the flange top, 60 1/8..60 1/4 rough. The 71370116 sheet is the mirror. Valve assembly `TUB_SHOWER_ASSEMBLY_RH` (`plan/shower_assemblies.py`) |
| Placement | (182.615, 249.625), rotation 0, back on W-S-SN3, valve end on W-S-C2C; w-and-o (204.365, 250.0), 3.06 / 4.25 clear of trusses 240 / 256 |
| Walls | W-S-SBF and its nodes deleted. West end **W-S-STE**, 2 1/2" (`INT_2X2_TUB_END_HALF` in `plan/assemblies/interior_wet.py`: 2x4 laid flat, modelled 2x2), x 150.1..152.6. WC centre to its face 15.3" |
| Flange nailers | `BK-S-SN3-TUB-NAILER`, `BK-S-STE-TUB-NAILER`, `BK-S-C2C-TUB-NAILER` (north two bays); C2C's south bay is `BK-S-C2C-HIGH` (mirror course, 72") |
| Shelf (TODO b) | Gone with the layout: `FURN-S-SUITEBATH-RETURN`, `SB-S-SUITEBATH`, `FT-SUITEBATH-SHELF-0730` deleted. No shelf remains, so (b) is moot |
| Access panel | `FURN-S-SUITEBATH-AP` and `BK-S-SN3-AP` deleted; trap reached from RM-M-STUDY-CLOSET's ceiling (TODO a closed) |
| Tub DWV | The hand route below, re-graded: 1/4"/ft or more on every leg (arm 116.875 -> 116.47 -> 116.1; 114.45 at (155.75, 228)). Vent `PR-S-SUITEBATH-TUB-VENT` at (185.5, 266.25) in SN3. Trap arm 40" of 60" |
| PR-B-HW-SUITE | Its plate-level leg could not slide north (sister-0-0 at y 269 leaves 0.06"). It now climbs on a 45 to 118.5" and runs west on y=262.25", over the arm, then north to the riser west of the vent |
| Lav | On W-S-C2C at (201.53, 219), rotation -90, its north side against the tub apron |
| Lav DWV | Squash blocks fill C2C's floor under every bay, and the 1-014 cheek gap holds `PR-M-KITCH-VENT`. So: 3" arm to a tee in C2C, drain down the cavity to 3" over the plate, out into the vanity base, down through the subfloor inside it (`PR-M-S-SUITE-LAV-DRAIN`), then `PR-M-S-SUITE-LAV-BRANCH` west in the 209.75..222.25 bay on y=219.75 onto the WC collector's x=144 leg (114.3", upper-half entry). Vent `PR-S-SUITEBATH-LAV-VENT` plumb in C2C to 207" (over the head and mirror backing), north in C2C and west in SN3 onto the tub vent. `haus route --fixture` found no below-floor lane: its three proposals ran 3" over the deck through the east room (FAIL `run_in_finished_volume`) |
| Supplies | Tub pair east in SN3 (hot off the riser head at 150", cold at y=270, 144") and south in C2C to the R10000; lav pair tee off them in C2C's east half to stubs at y 222 / 216 |
| Accessories | Hand towel and its pad on the vanity's south side; TP on W-S-STE beside the bowl's front (`BK-S-SUITEBATH-TP`; cabinet pad deleted; W-S-DC2 holds PR-A-COND-HP1's drop and the bath towel); mirror, light bar and `BK-S-C2C-MID/HIGH` on C2C over the lav |
| Electrical | `ED-S-SUITEBATH-RC1` on C2C south of the vanity (bracket box), 5" to the lav (E3901.6 PASS), 36" from the tub. `ED-S-SUITEBATH-CAN2` (wet) over the tub at (182.6, 251.6), between PR-A-STUBATH-SH-DRAIN and the 256 I-joist; `ED-S-SUITEBATH-LT` at (165, 232) |
| Score | `haus check`: 0 FAIL; the suite's non-PASS rows are the three approximate-station UNKNOWNs it had before |

The rest of this note is the study as written before the decision.

Owner brief (the study): reconsider `FX-S-SUITEBATH-TUBSH` as a whole. Move it south, drop `W-S-SBF`'s
furring, rotate it if that helps, and lose the access panel (`FURN-S-SUITEBATH-AP`,
`BK-S-SN3-AP`). This note is a decision aid; nothing in `plan/` has changed. Trials ran on
`git archive HEAD` copies (scratch); `haus check` baseline is 0 FAIL.

## The fixed constraints

All values are inches in plan coordinates.

| Item | Value |
|---|---|
| Room clear face | x 118.75..212.75, y 193.25..264.75 (94 x 71.5) |
| Floor (FS-S-WEST) | TrimJoist J12 trusses span in x and sit at y = 192, 208, 224, 240, 256, 272 (each ±1.75) |
| Bays | 193.75..206.25, 209.75..222.25, 225.75..238.25, 241.75..254.25, 257.75..270.25 |
| 2" trap riser (OD 2.375) | must stand at least 1.19 inside a bay |
| 1 1/2" vent riser (OD 1.9) | must stand at least 0.95 inside a bay, *and* inside a wall cavity |
| Sterling 71370116 | drain 8 1/4 off the plumbing end, 14 5/8 off the back. LEFT drain (`FX-TUBSHOWER-60-DIVERTED`, same unit as BATH1) |
| W-S-SBS (south) | 2x4 partition. Stud cavity y 189.25..192.75 sits **entirely on truss 192** (top chord 190.25..193.75) |
| W-S-C2C (east) | bearing 2x6 on x=216. Squash blocks at x 214.25..215.75 fill every bay; TJI blocking east of x 216.75 |
| W-S-SN3 (north) | 6.5" staggered wet wall. Cavity y 265.24..270.74, over the 257.75..270.25 bay. Holds the suite risers and `PR-S-SUITEBATH-VENT` |
| Door D-S-SUITEBATH | RO x 130.5..166.7 on SBS; the leaf sweeps x 133.5..163.5, y 191..221 |
| WC | centre x 134.81; needs 15 to each side, so a side face must be at x ≥ 149.81 |
| Lav (Chulton 30) | 30.9 wide x 22.4 deep, centre x 165.5 on SN3 |
| Below | the current drain sits over RM-M-STUDY-CLOSET; the y≈201 bay is over RM-M-CLOSET (`closed_to_services`) |

The furring exists because a left-drain tub seated on SN3 puts its drain at y 256.5, on
truss 256 (`framing_bore_limits.md` §12). The 4.5" end wall moved the drain to 251.875
(1.19 clear). Any layout without furring has to land the drain *and* a vent riser in a bay,
with the riser inside a wall.

## Option 0: keep the 11-08 layout, delete only the access panel

- Tub, SBF and the 6.75" south shelf stay as they are.
- Delete `FURN-S-SUITEBATH-AP` (placeables.py) and `BK-S-SN3-AP` (backing.py). TODO (a)
  already shows the panel reaches neither the tee nor the riser, since the tee is 3.7" under
  SBF's plate.
- Access: solvent-weld waste-and-overflow and trap, reached through RM-M-STUDY-CLOSET's
  ceiling below. This is BATH1's pattern.
- Checks: no check reads either element, so the score is unchanged.
- Edit: 2 files, about 15 lines deleted, plus a comment in placeables.py and the TODO line.
- The furring stays.

## Option A: slide south onto SBS, plumbing end SOUTH (flipped)

| Item | Value |
|---|---|
| Tub | y 193.375..253.375, back on C2C, centre (197.615, 223.375) |
| Unit | needs the **right-drain** twin of 71370116 (SKU to confirm), a new fixture type. BATH1 stays left |
| Drain | (197.615, 201.625) in the 193.75..206.25 bay: 6.7 / 3.4 clear of the trusses |
| Shelf | the return moves north: y 253.375..264.625 = **11.25** (clear bay 9.75, was 5.25), +4.5 |
| Removed | W-S-SBF and its 2 nodes, BK-S-SBF-TUB-NAILER, the panel and its backing |
| Moved | a flange nailer on SBS (new) and on C2C (shortened) |
| `haus check` | clearances clean. The only new FAILs are artefacts of the trial: port drift from the left-hand type, and the supplies and drain I deleted |
| Drain route | `haus route --fixture` laid a drain north through truss 208 at x≈164.7 onto the suite stack top `PR-M-S-SUITE-DRAIN` at (150, 216): 8.8 ft developed, but with a U-turn (east 18" to C2C and back) |
| **Vent** | **blocked.** (1) SBS's cavity is on truss 192, so no riser can leave the bay into it. (2) C2C has squash blocks on both sides of the bearing line in that bay. The router's only find runs a riser at x=216 through the block (0.6" overlap) and then 17.4 ft through the attic floor, and it still does not close (`mep.trap_arm_length` UNKNOWN, 27" short). (3) W-S-DC2 would need an 81" arm west past the stack, then a double-back to the stack, through the ERV/attic-drain wet wall |
| Moving SBS north instead | the riser needs SBS to move ≥ 2.90 north; the drain needs ≤ 3.56. A 0.66 window with 0.05..0.3 margins, and it moves bearing node N-S-C2B. Not buildable |
| Supplies | cannot rise into SBS (same truss). The run is about 100" per line in-wall: down C2C from the SN3 corner, then west in SBS |
| Edit | about 11 files, 120+ lines, a new fixture type, and a vent design that does not exist yet |

## Option B: slide south onto SBS, plumbing end NORTH (end wall moves with the tub)

| Item | Value |
|---|---|
| Tub | y 193.375..253.375, the same left-drain unit, drain (197.615, 245.125): 2.2 / 7.9 clear |
| End wall | SBF moves 6.75 south (axis y 255.625) and now stands **on truss 256** (254.25..257.75) |
| Shelf | the same 6.75 x 30 return, moved to the cubby between SBF and SN3. Net 0 |
| Router | refused. All 11 take-offs under SBF rise into truss 256's top chord (0.43..0.70 above the arm) |
| Hand route | the arm runs north through D13 (x 185.5) to y 266.25 and the vent rises in SN3. Trap arm passes and no floor-member hit. Two FAILs remain, both fixable: a 0.18"/ft segment (re-grade it) and `PR-B-HW-SUITE`'s plate-level leg on y=268, 0.37 into the drain and vent (shift it about 1/2" north) |
| Supplies | the stub sits on a truss, so they must cross the cubby from SN3, boxed under its bottom shelf |
| Result | the furring is not dropped (the wall just moves 6.75), there is no shelf gain, and the plumbing gets longer. **Rejected** |

## Option R: rotate 90°, back on SN3, plumbing end EAST on C2C

| Item | Value |
|---|---|
| Tub | x 152.615..212.615, y 234.625..264.625, `rotation=0`, needs the **right-drain** twin |
| Drain | (204.365, 250.0) in the 241.75..254.25 bay: **3.06 / 7.06 clear**, no furring at all |
| Vent | rises in SN3's cavity at (185.5, 266.25), directly behind the tub, onto `PR-S-SUITEBATH-VENT`'s east end |
| Hand route | arm 36", tee 0.8 under the weir. Trap arm passes, no floor-member hit, no web pocket over-subscribed. The same two fixable FAILs as B: a 0.21"/ft segment, and HW-SUITE 0.37 into the drain and vent |
| West end | a 2.5" flat-2x4 stub (x 150.1..152.6). WC centre to its face = **15.3** (a 4.5" stub gives 13.3, which FAILs; so does a left-drain unit, whose valve end would be west) |
| Lav | it no longer fits on SN3 (WC 30 + lav 31 + tub 60 = 121 > 94). It moves to C2C at y≈214 (front clear 21 → x 169, outside the door sweep). On SBS it gets 18.8 front clear, under 21 |
| Lav plumbing on C2C | the squash blocks force the drain to jog in the wall to the cheek gap of bearing-block-1-014 (y 229.8..234.2). The vent goes up C2C. Not routed |
| Checks (trial) | WC, lav and tub clearances clean. Follow-ups this trial shows: hand towel, TP and pads ride the lav (4 wall-mount and 4 backing FAILs); the lav needs a receptacle within 36" (E3901.6); `ED-S-SUITEBATH-MIRROR` and the mirror end up behind the tub (`bath_luminaire_zone`); RC1 is 1.9 ft from the tub (`bath_receptacle_zone`); CAN2 moves to about (182.6, 249.6) |
| Shelf | **lost** (−6.75 return) |
| Supplies | from the SN3 risers east in SN3 to the C2C corner, then about 18" south to the valve. Plus the lav pair |
| Edit | about 15 files, 200+ lines: tub, lav, a new west stub, a new fixture type, both drains, both vents, supplies, mirror, light, receptacle, accessories |

## Footnote: option D, a different tub seated on SN3 (not "south")

Kohler K-1121 Underscore, drain 12 5/8 off the end, so y 252.1 (0.94 clear) with no furring.
The valve and vent stand in SN3, and the south return goes back to 11.25. The cost: the tub
moves 4.5 north, not south; it is a bare tub needing a site surround; and it breaks the
2026-11-08 "both tubs one Sterling" decision. Not trialled.

## Comparison

| | 0 keep + drop AP | A flip south | B slide south | R rotate | D Underscore |
|---|---|---|---|---|---|
| Furring gone | no | yes | no (moves) | yes | yes |
| Access panel gone | yes | yes | yes | yes | yes |
| Tub y (n-s) | 200.1..260.1 | 193.4..253.4 | 193.4..253.4 | 234.6..264.6 (e-w) | 204.6..264.6 |
| Drain clear of truss | 1.19 | 3.44 | 2.19 | 3.06 | 0.94 |
| Vent | works today | **no buildable path found** | in SN3, hand route | in SN3, hand route | in SN3 |
| Return shelf | 6.75 | **11.25** | 6.75 | none | 11.25 |
| Other fixtures moved | none | none | none | lav + accessories | none |
| New SKU / type | no | right-drain | no | right-drain | Kohler + surround |
| Matches BATH1 | yes | handed | yes | handed | no |
| Edit size | ~15 lines, 2 files | 120+ lines, 11 files, vent unsolved | ~60 lines, 7 files | 200+ lines, 15 files | ~50 lines (est.) |

## Recommendation

**Option 0: keep the tub and SBF, and delete the access panel and its backing.**

- "Move south" does not free the furring. A south-seated tub puts its plumbing end on SBS
  (truss 192 under the whole cavity, so no vent) or on a stub that lands on truss 256 (B).
  The 4.5" wall is the cheapest way to land a left-drain 8 1/4" drain in a 16" truss
  module.
- The panel is useless as drawn (TODO (a)). The study-closet ceiling below is the access,
  as for BATH1. That alone meets the "no access panel" ask with a 2-file deletion.
- If the furring must go, **R** is the only layout tested where the tub drains and vents
  cleanly without it. But it costs the shelf, a handed tub, and a lav moved into a bearing
  wall full of squash blocks. That is more work and less storage for a 4.5" wall, against
  practical, cheapest and consistent.
- A gives the owner's picture (tub south, an 11.25" shelf) but has no buildable vent. Revisit
  it only if a vent route through the attic floor is designed and checked first.

Not evaluated: supply routes (judged from geometry only); R's lav drain and vent; a full
`--group RM-S-SUITEBATH` re-lay; the Sterling right-drain SKU and its rough-in; TODO (b),
the shelf head at 84 vs the 74 1/4 flange.
