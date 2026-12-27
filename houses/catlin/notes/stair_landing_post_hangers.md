# Landing framing on the well posts and the rims (2026-11-20)

Hand check for `resolve/stairs/post_cuts.py`, `resolve/stairs/landing_joists.py`,
`joints/column_hung.py`, `joints/landing_hung.py` and `structural.landing_rim_support`. Owner-approved: a landing rim meeting an authored column
stops at its faces and hangs there; a rim running past a column is split at the faces.

> **2026-12-24:** `landing-joist-lower-000` is a 1 3/4 x 11 7/8 LVL (the lower flight hangs on it,
> `stair_stringer_ends.md`) on a **HUCQ1.81/11-SDS**, so seven LUC26Z on the posts, not eight.
>
> **2026-12-25:** every landing joist stops at its rim's face and hangs there: §8. The joists are
> shorter, so §4's loads are reworked.

## 1. What the columns are

| Column | Size | Plan box (in) | Height |
|---|---|---|---|
| P-M-STRWELL-SS | SPF 4x4 (`POST_CONCEALED_SPF`) | x 166.25..169.75, y 372.375..375.875 | PD-B-WELL top (-108.26") to main floor (0) |
| P-M-STRWELL-S | SPF 4x4 | x 166.1875..169.6875, y 382.375..385.875 | same |

Both stand through ST-B2M's two half-landings (lower framing -66.39..-59.14", upper
-59.02..-51.77"); ST-M2S's corner post (`landing-post-000`) stands on S's top.

## 2. What met them before, and what does now

Before: `landing-rim-lower-0` and `landing-rim-upper-1` (2x8, x=168", y 373.375..423.25")
started 2 1/2" inside SS and passed straight through S; `landing-joist-lower-000` /
`-upper-000` (y=374.125") ended on SS's centreline, 1 3/4" inside it. No connection.

Now (each piece hung at a post face on an LUC26Z):

| Member | Run | Ends |
|---|---|---|
| landing-rim-lower-0-seg0, -upper-1-seg0 | y 375.875..382.375 (6.5") | SS north face / S south face |
| landing-rim-lower-0-seg1, -upper-1-seg1 | y 385.875..423.25 (37.375") | S north face / frames into `landing-joist-*-004` (hung on W-B-N2) |
| landing-joist-lower-000 | x 169.75..211.25 (41.5") | SS east face / W-B-CN rim's face |
| landing-joist-upper-000 | x 124.75..166.25 (41.5") | W-B-STR rim's face / SS west face |

Eight LUC26Z: four on SS, four on S. The seg0 pieces are the slot's stud seats
(`well_wall.py` cuts the slot studs round them).

## 3. The part

C-C-2026 p. 110: LUC is the concealed-flange hanger "ideal for end of ledger/header or post
conditions". An LUS28's 1" outside flanges make it 3 9/16" wide (p. 112), wider than a 4x4's
3 1/2" face. LUC26Z is the 2x8 joist-size row: W 1 9/16", H 4 3/4" (66% of 7 1/4"), B 1 3/4",
(6) 0.162x3 1/2 header, (4) 0.148x1 1/2 joist. SPF/HF, p. 119: uplift 630, **floor (100) 610 lb**.
Side-grain fastening into the post, so the p. 110 end-grain factor 0.67 does not apply. Floor
(100) is the column for D + L floor/stair live load (C_D = 1.0).

**Screwed, not nailed (review 2026-11-20).** S carries a hanger on its south AND north face at
each seat (seg0 / seg1), and SS one on its north and one on its east (or west) face at a seat.
A 0.162x3 1/2 header nail goes ~3 7/16" into a 3 1/2" post, so opposite faces' nails would meet.
p. 26 (load adjustment for optional fasteners, face-mount hangers, straight download/uplift):
0.162x3 1/2 -> #10x1 1/2 SD screw **1.00**; 0.148x1 1/2 -> #9x1 1/2 SD screw **1.00**; fn. 5, no
mixing nails and screws in one connection. So each LUC26Z takes (6) SD10112 into the post and
(4) SD9112 into the member, at the table's 610 / 630 lb. Each side reaches ~1 7/16" into the
post: opposite faces stay ~5/8" apart. On SS the north (rim) and east/west (joist) hangers at
one seat can only reach the same ~1/2" x 1/2" column by the corner. Drive the second hanger's
screws clear of the first's. The fastener schedule is `connector_schedules.py`.

**The LVL's hanger.** C-C-2026 p. 158, 1 3/4 x 11 7/8 row: HUCQ1.81/11-SDS, 14 ga, W 1 13/16",
H 11", B 3", (10) + (4) SDS 1/4 x 1 3/4, screws provided; SPF/HF floor (100) **1,800 lb**, uplift
1,310. P. 113: "Designed and tested for installation at the end of a beam or on a post". Its header
screws reach 1 3/4" into SS; drive them clear of the rim hanger's on the north face.

## 4. Loads (D 12 + L 40 = 52 psf, `stair_stringers.py`'s basis)

**Rim seg1 at S.** Run 37.375" (y 385.875..423.25). Joists 001/002/003 (42.5" = 3.542' between
rim faces) hang on it at y 389.375 / 405.375 / 414.313. Their tributaries are 15.56 / 12.47 / 8.94"
(half the gap each side: 15.125, 16, 8.94, 8.94"). End reactions are 52 x (15.56/12) x 3.542 / 2 =
119.4, then 95.7 and 68.6 lb. Lever to S's face: 1 - 3.5/37.375 = 0.906, 1 - 19.5/37.375 = 0.478,
1 - 28.44/37.375 = 0.239, giving 108.2 + 45.8 + 16.4 = 170.4 lb. The deck over the rim itself is
52 x 0.125 x 3.115 / 2 = 10.1 lb: **181 lb** vs 610, **0.30**. Smearing half the joist length along
the rim under-reads it, because joist 001 lands 3 1/2" off the post. The check takes the larger.

**Rim seg0.** No joist lands on its 6.5" run. The smeared strip is kept as a floor:
52 x 1.865 x 0.542 / 2 = **26 lb** (0.04), on half the longest joist, 004's 44.75".

**joist-lower-000 (the LVL).** 41.5" (3.458'); tributary 15.125"/2 + 7/8" = 8.44": uniform end
52 x 0.703 x 3.458 / 2 = 63.2 lb. The lower flight's heads bear on it at x 172.5 / 191.5 / 212":
129.4, 217.5 and 119.2 lb.
- SS end (x 169.75): levers 0.934, 0.476, 0: 120.8 + 103.5 + 63.2 = **288 lb** vs 1,800: 0.16.
- Wall end (x 211.25): 0.066, 0.524, 1.018: 8.6 + 114.0 + 121.3 + 63.2 = **307 lb**. The stringer at
  212" stands 3/4" past the joist's end, so its lever is over 1. It is held along W-B-CN; its head
  is counted here all the same.

**joist-upper-000 (2x8).** Tributary 15.25"/2 + 3/4" = 8.375": uniform 62.7 lb. Feet at x 165 /
144.5 / 124": 122.4, 228.1, 119.2 lb. SS end 118.7 + 108.5 + 62.7 = **290 lb** vs 610: 0.48. Wall end
(x 124.75, the foot at 124" past it, 1.018) 3.7 + 119.6 + 121.3 + 62.7 = **307 lb**: **0.50** (governs
the LUC26Z).

Uplift: none (no net upward load on a stair landing). Per post, at 52 psf: SS carries 288 + 290 +
26 + 26 = 630 lb, S carries 26 + 26 + 181 + 181 = 414 lb. `stairwell_post_pad.md` §2 keeps the
earlier 647 + 412 lb, 15 lb more, at 55 psf.

## 5. Rim ends elsewhere

ST-B2M's wall-side rims are fastened along W-B-CN / W-B-STR full length; the north rim ends
frame into the wall-hung `landing-joist-*-004`. ST-M2S's partition rim bears 2.5" on
`landing-post-000` and its cleat (§9; R502.6: 1 1/2"), its north end on the W-M-N2 joist. The check reads the
wall-side rims geometrically; `structural.stair_wall_fastening` grades their fastening
(`stair_wall_fastening.md`).

## 6. Landing ledgers (Task B, 2026-11-20)

Each wall-side landing rim / end joist was drawn coincident with a 2x10 "ledger" board, its
top flush, so the board hung 2" below the 2x8 framing and the landing soffit board ran
through it. One board cannot occupy that place twice: the rim (or end joist) lying on the
wall face IS the ledger, fastened to the studs. Removed (member now carries the
`framed-wall-ledger:` tag alone):

| Stair | Board removed | Member that is the ledger |
|---|---|---|
| ST-B2M | ledger-W-B-CN-landing-rim-lower-1 | landing-rim-lower-1 |
| ST-B2M | ledger-W-B-STR-landing-rim-upper-0 | landing-rim-upper-0 |
| ST-M2S | ledger-W-M-C5B-landing-rim-lower-1 | landing-rim-lower-1 |
| ST-M2S | ledger-W-M-STRW-landing-rim-upper-0 | landing-rim-upper-0 |
| ST-M2S | ledger-W-M-N2-landing-joist-lower-003 | landing-joist-lower-003 |
| ST-M2S | ledger-W-M-N2-landing-joist-upper-003 | landing-joist-upper-003 |

A landing ledger off the face (none in catlin) now takes the member's own depth, bottom
flush. The concrete hanger bands on W-B-N2 (`hanger-W-B-N2-landing-joist-*-004`, 8") are
clipped at the joist underside (3/4" was below it). Stringer ledgers (2x10 inside 2x12
stringers, W-B-CN, W-B-STR3, W-S-SS2) are unchanged: none projects below its stringer.

## 7. Deck and riser at the posts (review 2026-11-20)

`riser-landing` stood on the post line (x 167.75..168.5) through both posts, and both decks
lapped the posts' halves. `post_cuts.py` now cuts a riser board at the post faces the way it
cuts the rims (`riser-landing-seg0` y 375.875..382.375, `-seg1` 385.875..423.25, one nosing
lip each). It also notches each landing deck round a post standing through it (the deck's
`plan_outline`; a post wholly inside a deck would need a hole and is left alone). Nothing of
ST-B2M overlaps either post now.

## 8. Joists into the rims (2026-12-25)

IRC R502.6 wants 1 1/2" of bearing or a joist hanger, and a landing joist frames end-on into a rim.
Each is now cut to the rim's near face and hangs there, in every house with a U-stair landing.
Joists fastened along a wall (ST-B2M's 004, ST-M2S's 003) and ends with 1 1/2" on a landing post stay.

**The part is the LUC26Z of §3**, screws and all. An LUS28 on a single 2x is cut to 0.77 of its load
(C-C-2026 p. 112), and its outside flanges meet the post hangers. The header screws are 1 1/2" long in
a 1 1/2" rim.

**Two stations moved so the hangers go in.**
- ST-B2M joist 003 stood 3/8" from the wall joist 004: no room to screw its hanger. It stands
  halfway between 002 and 004 (y 414.31).
- ST-M2S's halves hang on opposite faces of one 2x8. At one station the screws would meet, so the
  upper half's joists stand 2" south of the lower half's (y 397.125 / 413.125).

**The LVL's wall end.** It is 11 7/8" deep on a 7 1/4" rim, so a hanger's flanges would hang under
the rim. One **L70Z** goes upright in the corner instead, on the landing side: 16 ga, 7" long, wide
leg on the LVL, (8) SD9112. C-C-2026 p. 313, L70, SPF/HF floor (100): F1 **415 lb**, drawn there as the
vertical load at a joist end; fn. 6 gives the SD9112 the nail's load. Seven inches fit the 7 1/4" rim.
The HUCQ or the slotted post at its other end keeps the LVL from rolling.

| Worst end | Load | Part | Ratio |
|---|---|---|---|
| ST-B2M interior joist 001: 15.56" x 3.542' | 119 lb | LUC26Z, 610 | 0.20 |
| ST-B2M upper-000, wall end (§4) | 307 lb | LUC26Z, 610 | 0.50 |
| ST-B2M LVL, wall end (§4) | 307 lb | L70Z, 415 | **0.74** |
| ST-M2S upper-000, wall end | 340 lb | LUC26Z, 610 | 0.56 |
| ST-M2S LVL, wall end | 351 lb | L70Z, 415 | **0.85** |

ST-M2S by hand, both 43.31" (3.609') long. LVL: uniform 52 x 0.703 x 3.609 / 2 = 66.0 lb; heads at
x 171.69 / 191.47 / 211": 137.1 x 0.087 + 253.3 x 0.543 + 136.1 x 0.994 = 284.8; **351 lb**. 2x8:
52 x 0.615 x 3.609 / 2 = 57.7; feet at x 162.19 / 144.41 / 124.88": 146.3 x 0.133 + 234.5 x 0.543 +
136.1 x 0.994 = 282.1; **340 lb**.

Count: ST-B2M 13 LUC26Z + 1 L70Z, ST-M2S 9 + 1. With §2's seven, 29 LUC26Z in the house. The check is
`structural.landing_rim_support`; a profile or part with no published row is UNKNOWN.

## 9. ST-M2S's partition rim over the corner post (2026-12-27)

`landing-post-000` is a 4x4, x 166.19..169.69, y 382.375..385.875. Three boards were drawn in the
same corner: the LVL (from x 167.94) and `landing-joist-upper-000` (to x 167.94) meet end to end on
the post, 1.75" of bearing each, and `landing-rim-lower-0` ran through both from y 383.125.
- The rim now starts at the LVL's north face, **y 384.875**, and has 1.0" left on the post.
- A flat 2x4 nailed to the post's north face (y 385.875..387.375) adds 1.5": **2.5"** of 1.5".
- Rim end load: joists 119.6 / 112.4 / 98.0 / 105.7 lb at y 399.1 / 397.1 / 415.1 / 413.1, levers to
  the north end over 39.75", + own 10.8 = **220 lb**; on 2.5 x 1.5 = 3.75 sq in, 59 psi of 425.
- The well below is open, so nothing stands under the 2x4: its nails carry it. 10d common (0.148 x
  3) into S-P-F by NDS mode IV: 0.148^2 / 2.2 x sqrt(2 x 3364 x 90,000 / 6) = 100 lb. (6) = 600 lb
  against the whole 220 (**0.37**). Penetration 1.5" = 10D.
- The rim is toe-nailed to the LVL, (3) 8d common (IRC Table R602.3(1), joist to girder).

This is the resolver's rule wherever edge joists keep a corner post under a rim's end. A rim on a
wall, or hung on an authored column (ST-B2M's), is not touched.

## Open

- **A rim's far end on the end joist.** At W-B-N2 and W-M-N2 the partition rims butt the end joist
  fastened along the wall, with no hanger. The check passes that corner as framed in.
