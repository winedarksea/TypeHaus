# 60" spiral stair, level 2 to the attic: hand-worked basis

**House:** catlin
**Structure:** the proposed spiral in place of ST-S2A, its platform and its column
**Written:** 2026-12-21, by hand from the maker's sheets and the framed ceiling, not from the
engine's output.
**Oracle for:** `checks/code/residential/spiral_stair.py` and
`checks/structural/spiral_column.py`; reproduced by `tests/test_spiral_stair.py`.
**Companions:** `notes/stair_riser_basis.md` and `notes/stair_stringer_basis.md` cover the
straight and U flights.
**What is asked of the reviewer:** agree with the headroom method in section 3. The code states
the height and not how to measure it.

> ⚠ Three layouts are worked here. **Layout C is built** (owner, 2026-12-25; section 3a). A does not
> pass. B arrived at the attic floor, and was built in the model from 2026-12-21 until C replaced it.

> ⚠ The drawn kit differs from section 1 in one figure: the maker's drawings scale the platform to
> about 3.9" deep, not 2". Section 3a uses 3.9. The base plate is 6" diameter (owner), and Catlin's column stands on three plies:
> `spiral_column_load.md` replaces section 4 for this house.

---

## 1. Inputs

Lengths are in inches unless a unit is given. Plan angles are counter-clockwise from east.

| term | value |
|---|---|
| Finished floors | level 2 at 121.5, attic at 241.5; rise 120 |
| Kit | 60 diameter, 3.5 column, 30° treads 2 thick, 1.5 round rail |
| Published clear path | 26 |
| Platform | 31 x 31 x 2, one corner on the column's centre, filling the northwest quarter |
| Turn | clockwise going up; the last tread ends at the platform's south edge (180°) |
| Study ceiling above the attic floor | H(x) = 216.04 − x/2 |
| North wall's finish face | y = 105.75; column centre y = 74 |

Layout A: 13 treads, 14 risers, centre x = 278. Layout B: 12 treads, 13 risers, centre x = 277,
with a fixed box over the platform's strip x 275 to 277.

## 2. Size (R311.7.10.1)

| term | working | value | limit |
|---|---|---|---|
| Riser, A | 120 / 14 | 8.571 | 9.5 max |
| Riser, B | 120 / 13 | 9.231 | 9.5 max |
| Walkline radius | 3.5/2 + 12 | 13.75 | 24.5 max |
| Tread depth, chord | 2 × 13.75 × sin 15° | 7.12 | 6.75 min |
| Tread depth, square to the nosing | 13.75 × sin 30° | 6.875 | 6.75 min |
| Clear width as drawn | 30 − 1.5 − 1.75 | 26.75 | 26 min |
| Rail to the north wall | 105.75 − 74 − 30 | 1.75 | 1.5 min (R311.7.8.3) |

R311.7.10.1 says "at the walkline" and gives no way to measure the depth. The chord is the
winder method (R311.7.5.2.1: between the nosing planes where they cross the walkline). The square
figure is the general tread method (R311.7.5.2). Both pass. R311.7.4 places a winder's walkline
12 out from the inside of the turn; the same is assumed here.

The hub's outside diameter is not published, so the column stands in for it. The published 26
governs the clear width. A larger hub adds tread depth and takes clear width.

## 3. Headroom, 78 minimum

Method: plumb from the sloped line through the nosings, as R311.7.2 measures.

**Under the platform.** A clockwise climb arrives at 180°. The platform's east edge is at 90°,
which the climber last crossed 270° earlier: 270 / 30 = 9 risers below the attic floor. That edge
stands over the ninth nosing, so the headroom is 9 risers less the 2" plate.

| layout | working | value | result |
|---|---|---|---|
| A | 9 × 8.571 − 2 | 75.14 | **fails by 2.86** |
| B | 9 × 9.231 − 2 | 81.08 | passes by 3.08 |

**Over the platform.** The ceiling falls to the east, so the east limit of the walking surface
governs. The box takes the plate's strip off that surface, but the last nosing still starts at the
column's west face, on the platform's south edge.

| place | working | value | result |
|---|---|---|---|
| A, east edge, x = 278 | 216.04 − 139 | 77.04 | **fails by 0.96** |
| A, column's west face, x = 276.25 | 216.04 − 138.125 | 77.92 | fails by 0.08 |
| B, no box, x = 277 | 216.04 − 138.5 | 77.54 | **fails by 0.46** |
| B, at the box, x = 275 | 216.04 − 137.5 | 78.54 | passes by 0.54 |
| B, column's west face, x = 275.25 | 216.04 − 137.625 | 78.42 | passes by 0.42, governs |

**Over the other treads.** The first nosing below the platform is at 210°. Its inner end is
1.75 × cos 30° = 1.52 west of the centre. The headroom there is H plus one riser: A 77.80 + 8.57 =
86.37; B 78.30 + 9.23 = 87.53. The treads further down gain a riser faster than the ceiling falls.

## 3a. Layout C: up to a landing, then three steps

The kit ends at a landing 19.6" under the attic floor. Its platform is that landing's southeast corner,
and three ordinary risers go on west (`study_landing.md`). Column centre (311, 69), 10 treads, 11 risers.

| term | working | value | limit |
|---|---|---|---|
| Landing | 241.5 − 19.6 | 221.9 | |
| Kit's rise | 221.9 − 121.5 | 100.4 | the 10-tread kit's 93.5 to 104.5 |
| Riser | 100.4 / 11 | 9.127 | 9.5 max |
| Rail to the north wall | 105.75 − 69 − 30 | 6.75 | 1.5 min |
| Under the platform, 3.9 deep | 9 × 9.127 − 3.9 | **78.25** | 78, passes by 0.25 |
| Over the platform's east edge, x = 311 | 216.04 − 155.5 + 19.6 | 80.14 | 78, passes by 2.14 |
| The landing's three risers | 19.6 / 3 | 6.53 | 7.75 max |

The tread and walkline figures of section 2 do not change. **The 0.25 is the one to watch**: a platform
4.15" deep, or a finished rise 1/4" short, uses it up. Measure the finished floor to floor and the
platform before ordering.

## 4. The column on the floor

| term | working | value |
|---|---|---|
| Treads, one full circle | π × 2.5² | 19.6 sf |
| Platform | 31 × 31 / 144 | 6.7 sf |
| Live load, 40 psf on all of it | 26.3 × 40 | 1,052 lb |
| Kit weight | a reseller's figure for a 60" kit | 528 lb |
| **P on the column** | the platform's own lags to the deck are ignored | **1,580 lb** |

Take a new joist line at y = 74, two plies of TJI 230 11 7/8, spanning its full 213.4 length
(longer than the real clear span). P stands 60.2 from the west end. The neighbouring joists are
at y = 64 and y = 80, so the added line carries half of the 10 gap and half of the 6 gap: 8 of
floor. At 50 psf (40 live, 10 dead) that is 50 × 8/12 = 33.3 plf.

| term | working | value | allowable, 2 plies | ratio |
|---|---|---|---|---|
| West reaction | 1,580 × 153.2/213.4 + 33.3 × 17.78/2 | 1,430 lb | 2 × 1,655 = 3,310 | 0.43 |
| Moment at P | 1,134 × 5.02 + 33.3 × 5.02 × 12.77/2 | 6,760 ft-lb | 2 × 4,215 = 8,430 | **0.80** |
| Deflection from P | Pa²b²/(3EIL), EI = 2 × 347e6 | 0.30 | | |
| Deflection from the floor load | 5wL⁴/(384EI), w = 2.775 lb/in | 0.11 | | |
| Deflection, both | 0.30 + 0.11, taken at one point | 0.41 | L/360 = 0.59 | 0.69 |

Bending of the pack governs. One ply fails (1.60). The whole plate must bear on the two plies and
blocking tight under it, so centre the pack, not the first joist, under the column. Solid squash
blocks go beside the webs, and the pack must be blocked to the joists at y = 64 and y = 80.

## 5. What is NOT graded here

- The kit's own steel, its lags, its baluster strength and its guard loads: the maker's.
- The base plate's size and hole pattern, which are not published.
- The walls and beams that carry the joist line's ends.
- The header over the opening and the platform's lags to it.
- Today's duct soffit and ducts under the study floor, which cut the stair's headroom and must move.
- The hoist and its rafter.

## Sources

- IRC 2018 R311.7.2, R311.7.4, R311.7.5.2, R311.7.5.2.1, R311.7.8.3 (handrail clearance; .2 is
  projection), R311.7.10.1, as adopted by Minn. R. ch. 1309
- Mylen Reroute 60" planning guide (tread angle, platform, clear path); Condor 42"/60"
  installation instructions (spacers, lags, rise range 110.5 to 123.5 for 12 treads)
- Weyerhaeuser TJ-4000 (July 2025) p.6 and ICC-ES ESR-1153 Table 3: TJI 230 11 7/8, 4,215 ft-lb,
  1,655 lb, EI 347 × 10⁶ lb-in²
