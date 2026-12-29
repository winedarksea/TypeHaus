# Finished floor area — hand-worked basis

**House:** catlin
**Written:** 2026-11-11, by hand, from element dimensions.
**Oracle for:** `resolve/finished_area.py`, reproduced by `tests/test_finished_area.py`.
**Why:** the owner wants RM-A-EAST-UNFIN and RM-A-POCKET kept out of the taxed and quoted
square footage. Both stay **conditioned**: they sit inside the hot roof, behind uninsulated
partitions, and hold the air handler, ducts and ERV manifold, so the energy code calls them
indirectly conditioned (`notes/conditioned_floor_area.md` is unchanged). They leave the
*finished* area instead, which is what an assessor counts (ANSI Z765 style).

## 1. Rule

Start from each storey's CFA region (structural face, stair wells out). Cut every room with
no floor finish AND `unpainted=True` (only RM-A-EAST-UNFIN and RM-A-POCKET). Cut the floor
under 5'-0" of clear head. A storey 2' or more under the grade datum is below grade.

The one deliberate difference from Z765 is the measuring line: Z765 measures to the exterior
finish face; this measures to the structural face so it lines up with the CFA.

## 2. The attic strip with 5'-0" of head

RF-HOUSE's deck plane: eave 251.902" at x = −7.25", ridge 363.527" at x = 216", so the slope
is 0.5. Clear head is measured off the storey datum (240", top of joists, the line R304.3 and
`room_head_limited_area_m2` use) to the roof underside, which is the plane less the 13.277"
plumb structure depth:

    240 + 60 + 13.277 = 313.277 = 251.902 + 0.5 (x + 7.25)   ->  x = 115.5"
    mirrored: 432 − 115.5 = 316.5"
    strip x 115.5..316.5 (201") x y 0..432"  = 86,832 in2 = 603.00 sf

(From the subfloor top it would be the guide's 9'-9", 117". The datum reading is 1 1/2"
generous per side and matches the code check.)

## 3. What the strip loses

| cut | inside the strip | in2 | sf |
|---|---|---|---|
| FO-A-HALL (stair well) | 89.5 x 154.25 | 13,805.4 | 95.87 |
| FO-A-STAIR (open to the study) | x 252.75..316.5 = 63.75 x 99.25 | 6,327.2 | 43.94 |
| less FS-A-NOOK, floor again | x 252.75..279.5 = 26.75 x 62.5 | -1,671.9 | -11.61 |
| less FS-A-LAND, the stair landing's wood floor | 9.5 x 36.75 + 31 x 5.75 | -527.4 | -3.66 |
| RM-A-EAST-UNFIN | 97.25 x 315.25, less the bookcase pocket 44.63 x 10.63 | 30,184 | 209.61 |
| RM-A-POCKET | x 115.5..117.75 = 2.25 x 155.25 | 349.3 | 2.43 |

None of the cuts overlap: EAST-UNFIN starts at y = 110.25", north of FO-A-STAIR's 105.75",
and the pocket stops at x = 117.75", short of FO-A-HALL's 123.25". The chases stay as floor.

    attic finished = 603.00 − 95.87 − 43.94 + 11.61 + 3.66 − 209.61 − 2.43 = 266.42 sf

Check: attic CFA 1,096.34 − unfinished clear faces (449.33 + 120.48 = 569.81) − 266.42
= 260.11 sf of finished floor under 5'-0". The 569.81 is carried as written; the note does not show
how it is built, so if it includes the well or the nook it moves too.

## 4. The house

No roof comes within 5'-0" of the main, second or basement floors, and none of their rooms
is unfinished (the mechanical rooms all carry a floor finish), so each keeps its CFA row.
Grade is −34" (2'-10" under main): basement −109.44 + 23.62 = −85.8 ≤ −34 is below grade;
main 0 + 23.62 > −34 is not.

| storey | CFA | finished | grade |
|---|---|---|---|
| basement | 1,296.00 | 1,296.00 | below |
| main | 1,226.47 | 1,226.47 | above |
| second | 1,225.59 | 1,225.59 | above |
| attic | 1,096.34 | 266.42 | above |
| **total** | **4,844.40** | **4,014.5** | 2,718.5 above + 1,296.0 below |

The engine reports 266.4 attic and 4,014.5 total (258.6 and 4,006.7 before the attic wells were redrawn, 2026-12-28).
