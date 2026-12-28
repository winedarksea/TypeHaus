# Foundation aggregate, the wall drain column and the over-dig — hand-worked basis

**House:** catlin
**Structure:** `FB-B-*` (house beds) and `FB-SG-*` (court beds), their `wall_column`s, the
court rim base course under `SL-SG-FLOOR`, and `EX-HOUSE` (`plan/earthwork.py`).
**Written:** 2026-10-28, by hand, before the takeoff test it oracles was pinned; §7 re-worked 2026-10-29 for the Type A cut.
**Oracle for:** `resolve/wall_column.py`, `resolve/excavation.py` and `takeoff/excavation.py`,
reported by the takeoff's `[excavation]` rows and graded by `code.R405_1_foundation_drainage`;
reproduced by `tests/test_earthwork.py`.
**Companions:** `notes/sunken_garden_court_free_body.md` — the court's drained stone as a
STRUCTURAL relief; `notes/basement_to_framed_wall_detail.md` — why there is no dimple mat.
**What is asked of the reviewer:** whether §1's verdict on the footing bed holds, and the
arithmetic of §6 (the column) and §7 (the dig).

> ⚠ The side slope (OSHA Type A, 3/4:1 with a 3 1/2' plumb toe where the dig is 8' or less),
> the swell and the shrink are PRESUMED for a stiff clay till. The structure is graded on a
> presumed `GM` (Group I, well drained) soil; the infiltration on HSG D till. Those disagree,
> and this backfill is designed for the till. BLD-12, the soils report, settles all of it.
>
> ⚠ Type A is the steepest class OSHA allows, and it was chosen to keep the lip inside the
> 50' lot (§7a): 1:1 (Type B) ran ~4' past both side lot lines. If BLD-12 or the competent
> person on site reads B or C (fissured, previously disturbed, seeping, or shaken by traffic),
> the fallback is shoring or a temporary easement: no flatter slope fits.

---

## 1. The footing bed — keep as designed

| term | working | value |
|---|---|---|
| drained #57, k | published range for open-graded crushed stone, dry to damp | 0.4-0.7 W/m·K |
| moist glacial till, k | published range | 1.2-1.8 W/m·K |
| 7" bed as resistance | 0.178 m / 0.4..0.7 | R(SI) 0.25-0.44 = **R-1.4 to R-2.5 ft²·°F·h/Btu, say R-1 to R-1.5 effective** |
| the clay it replaces | 0.178 m / 1.5 | R(SI) 0.12 = **R-0.7, ~R-0.4 effective** |
| saturated #57, k | water fills the voids | 1.8-2+ W/m·K — **no better than clay** |

"Slight" is the right word. The benefit exists only while the stone is drained: the bed-bottom
tile and `SM-B-RADON` are what earn it, which is why Form-A-Drain was rejected (DESIGN-LOG).
Air convection in #57 is negligible at this size — a porous Rayleigh number of about 1 against
the ~40 onset — as long as the stone is capped and never vented to outdoor air.

The larger real benefits are not thermal: a **capillary break** (rise of inches in stone,
about 20 ft in clay), **frost-heave immunity** (non-frost-susceptible gradation), and a
**stiff working surface**. Stone gets **no `r_per_inch`**: code credits no aggregate, and the
value would leak into the energy checks.

## 2. Wording: seated, not Proctor-compacted

Open-graded #57 is **seated** with a vibratory plate in ≤8" lifts. It is not compacted to a
Proctor density and no density test applies. Before any stone: **proof-roll the native
subgrade**; **over-excavate soft spots and replace them with #57**. `capillary-break-stone`'s
name and the bed comments now say "consolidated/seated"; `prices.toml` says the same.

## 3. Under the slabs

Basement and garage: 4" #57, 10-mil poly, 2" XPS (basement). That meets IRC R506.2.2 and is
the gas-permeable material Minn. R. 1303.2402 subp. 1 requires ("A gas-permeable material
shall be placed on the prepared subgrade under all floor systems" — re-read 2026-10-28; the
rule names no aggregate depth). The court rim gains 4" of #57 (§6c).

## 4. Backfill practice (Twin Cities geotechnical reports, GBA, BSC)

A free-draining zone against the wall; a clay or topsoil cap of about 12"; **no backfill until
the main deck braces the wall tops (IRC R404.1.7)** — a schedule matter, in `tasks.toml`;
lifts ≤8"; only light plates within ~3' of the membrane and XPS. Taking the column to 12"
under grade also keeps frost-susceptible clay off the foam and coating in the frost zone. The
cap falls ≥6" in 10' away from the house (R401.3).

## 5. IRC R405.1 geometry

Stone ≥12" beyond the footing's outside edge, ≥6" above its top, under a filter membrane;
the pipe on ≥2" of stone with ≥6" over it.

| wall | footing past the foam | column width needed | authored |
|---|---|---|---|
| BASEMENT_8 (N, W) | 20" footing on a 12 1/8" band: (20 - 12.19)/2 = 3.9" | 12 + 3.9 = 15.9" | **16"** |
| BASEMENT_12 (E) | (20 - 16.19)/2 = 1.9" | 13.9" | 16" |

**The plan's 12" column did not reach R405.1's 12" past the footing edge** on the
BASEMENT_8 walls (8.1"), so the house columns are 16" wide; the code check reads 12.09" on
N1-N4/W1/W2. The court's 12" columns stand on their heels and are outside R405.1's scope
(they enclose no below-grade space).

The tile: the model's invert sits 2" over the bed floor since 2026-10-28 (`PIPE_BEDDING_M`).
The derived tile band straddles the bed edge; physically the EXTERIOR run lies in the column
foot, with the column as its cover — a remark, not a change to the tile path.

## 6. The drain column, by hand

Elevations: house excavation floor -124 7/16", footing top -109 7/16"; tops 12" under each
wall's strip grade: E, W, N1, S1 -48"; N2-N4 -52"; S4 -49". Main column heights (from the
floor): 76.44" = 6.370', 72.44" = 6.037', 75.44" = 6.287'. Ledge heights (from the footing
top): 61.44" = 5.120', 57.44" = 4.787', 60.44" = 5.037'.

a. **House, 16" (1.333') wide** off the foam face (x/y -4.19"..436.19"); outside corners go
to the first bed by uid; over the 1.9"/3.9" footing ledge the stone starts on the footing.

| bed | main plan (in²) | ledge plan (in²) | working | cf |
|---|---|---|---|---|
| E1 | 16 x 236.19 - 1.9 x 216 = 3368.6 | 1.9 x 216 = 410.4 | 23.39 x 6.370 + 2.85 x 5.120 | 163.6 |
| E2 | same (NE corner) | same | | 163.6 |
| N1 | 220.19 x 16 - 216 x 3.9 = 2680.6 | 842.4 | 18.62 x 6.370 + 5.85 x 5.120 | 148.5 |
| N2 | 96 x 12.1 = 1161.6 | 96 x 3.9 = 374.4 | 8.07 x 6.037 + 2.60 x 4.787 | 61.2 |
| N3 | half of N2 | | | 30.6 |
| N4 | 76.19 x 16 - 72 x 3.9 = 938.2 | 280.8 | 6.515 x 6.037 + 1.95 x 4.787 | 48.7 |
| W1 | 16 x 236.19 - 842.4 = 2936.6 | 842.4 | 20.39 x 6.370 + 5.85 x 5.120 | 159.9 |
| W2 | 220.19 x 16 - 842.4 = 2680.6 | 842.4 | as N1 | 148.5 |
| S1 | 86.19 x 16 + 35.69 x 2.5 = 1468.3 | over FT-SG-W1's heel: 35.69 x 13.5 + 16 x 1.96 = 513.2 | 10.20 x 6.370 + 3.564 x 5.120 | 83.2 |
| S4 | 70.19 x 16 + 89.2 = 1212.3 (SE corner is E1's) | 513.2 | 8.42 x 6.287 + 3.564 x 5.037 | 70.9 |

b. **Court, 12" wide on the heels**, from the heel top -109 7/16" to 12" under each wall's
strip grade, like the house: W -48" (5.120'), E -49" (5.037'), S -52" (4.787').
W2: 12 x 208.31 = 2499.7 in² = 17.36 SF x 5.120 = 88.9 cf; E2 17.36 x 5.037 = 87.4 cf;
S: 228.62 x 12 = 19.05 SF x 4.787 = 91.2 cf. (Authored first as 7'-0" off the bed top, the
top sat at -37 7/16": inside the cap on W and E, and 2 1/2" ABOVE the S wall's -40" grade.
`integrity.excavation` now refuses a column that rises into the cap.)

**Total: 1,346 cf = 49.9 cy of #57** (house 1,079 cf, court 268 cf). The two retired
allowances priced 18.6 + 13.6 = 32.2 cy; the modelled column is ~18 cy more, from the 16"
width, the drop to the excavation floor and the column up to 12" under grade.

c. **Court rim base course:** 94 SF net x 4/12 = 31 cf = **1.2 cy**, billed with the other
`capillary-break-stone` in `[envelope_layers]`.

d. **Geotextile**, soil-side face x the column's full height, plus the top:

| bed | soil face (in) | working | SF |
|---|---|---|---|
| E1, E2, W1 | 236.19 + 16 = 252.19 | 21.02 x 6.370 + 26.24 | 160.1 each |
| N1, W2 | 220.19 | 18.35 x 6.370 + 24.47 | 141.4 each |
| N2 / N3 / N4 | 96 / 48 / 76.19 | x 6.037 + top 10.67 / 5.33 / 8.47 | 59.0 / 29.5 / 46.8 |
| S1 | 105.88 + 16 + 1.96 + 16 = 139.84 | 11.65 x 6.370 + 13.78 | 88.0 |
| S4 | 89.88 + 1.96 + 16 = 107.84 | 8.99 x 6.287 + 12.0 | 68.5 |
| W2 / E2 (court) | 208.31 + 12 + 12 = 232.31 | 19.36 x 5.120 / 5.037 + 17.36 | 116.5 / 114.9 |
| S (court) | 228.62 | 19.05 x 4.787 + 19.05 | 110.2 |

**Total: 1,396 SF.**

## 7. The over-dig, by hand

### 7a. The cut face, and why Type A

Re-worked 2026-10-29 (owner): model a steeper cut so the dig stays inside the 50' lot. The
lot lines are x = -7' and 43' (`plan/basemap.geojson`); the house's foam faces are x = -0.349'
and 36.349'; the column's outer face is 1.333' past them. That leaves **5.318'** to the lot
line on each side, of which 2'-0" is working space: **3.318' of run for a 7.370' rise** (floor
-124 7/16" to the -36" strip grade).

| cut (OSHA 1926 Subpart P App. B) | run at the lip | lip x (west) | inside the lot? |
|---|---|---|---|
| Type B, 1:1 | 7.370' | -11.05' | no, 4.05' past |
| Type A, 3/4:1 simple | 5.528' | -9.21' | no, 2.21' past |
| Type A, 1/2:1 short-term (open <= 24 h, <= 12' deep) | 3.685' | -7.37' | no, and a foundation dig is open for weeks |
| **Type A, 3 1/2' unsupported vertical lower portion, 3/4:1 above (dig <= 8' deep)** | 0.75 x (7.370 - 3.5) = **2.903'** | **-6.584'** | **yes, 0.416' = 5" inside** |

Every house side is 8' deep or less (W, E, N1, S1 7.370'; S4 7.286'; N2-N4 7.036'), so each
stands its 3 1/2' toe. The court is not: W1/E1 are 10.620'/10.536' deep and W2/E2/S
11.620'/11.536'/11.286', and Type A's 8-12' row allows a toe only under a 1:1 face. So the
court lays back 3/4:1 from its floor: W2's lip is 2 + 0.75 x 11.620 = 10.715' past its bed
edge at x = 5.5', so x = -5.215', 1.785' inside the lot; S's lip is 2 + 8.465 = 10.465' past
y = -30.833', so y = -41.30', 7.2' inside the rear line.

Type A means cohesive soil of unconfined compressive strength >= 1.5 tsf — stiff clay till
— and App. A excludes any soil that is fissured, previously disturbed, subject to traffic
vibration, layered dipping into the cut, or seeping. It is presumed, like everything here,
and `integrity.excavation` now fails any dig whose lip leaves the parcel.

### 7b. The ring

Working space 2'-0" off the column's outer face (off the bed edge in the court, whose beds
reach 35.69" = 2.974' past the court wall). At height h over a bed's floor the dig reaches
d = 1.333 + 2 + 0.75·max(h - 3.5, 0) past the outline (house) or 2.974 + 2 + 0.75·h (court).
Each SIDE is one strip from its own floor to its own strip grade (court W -36", E -37",
S -40"). ∫d dh = c·H + 0.75·(H - t)²/2, t the toe:

| side | L along the outline (ft) | c | H | lip d | ∫d dh | L·∫d dh (cf) |
|---|---|---|---|---|---|---|
| house W, E | 36.698 each | 3.333 | 7.370 | 6.235 | 30.179 | 1,107.5 each |
| house N1 / N2-N4 | 18.349 each | 3.333 | 7.370 / 7.036 | 6.235 / 5.985 | 30.179 / 28.142 | 553.8 / 516.4 |
| house S1 / S4 | 8.823 each | 3.333 | 7.370 / 7.286 | 6.235 / 6.173 | 30.179 / 29.662 | 266.3 / 261.7 |
| court W1 / E1 | 10.651 each | 4.974 | 10.620 / 10.536 | 12.939 / 12.876 | 95.115 / 94.040 | 1,013.1 / 1,001.6 |
| court W2 / E2 | 16.859 each | 4.974 | 11.620 / 11.536 | 13.689 / 13.626 | 108.429 / 107.291 | 1,828.0 / 1,808.8 |
| court S | 19.052 | 4.974 | 11.286 | 13.439 | 103.908 | 1,979.7 |
| **sides** | | | | | | **11,444** |

Corners, ∫d² dh = c²H + 0.75·c·(H - t)² + 0.5625·(H - t)³/3: the house's four at 130.2 each
(520.8), the court's SW and SE at 1,085.3 and 1,069.8: **+2,676**. Less the overlaps, taken in
1" levels: the house S strips against the court W/E strips at the two re-entrant corners,
and the W1/W2 (E1/E2) step: **-626**. **Ring 13,494 cf.**

### 7c. Cut, fill, cap, haul

| piece | working | cf |
|---|---|---|
| perimeter ring | 7b | 13,494 |
| house interior | 1296 SF x 9.5/12 (stone to slab) + 1346.8 SF x 75.44/12 (outline to grade) + sump 2.25 x 1.5 | 9,496 |
| court interior | 524.1 SF x 75.44/12 + 442 SF x 7.5/12 (rim + stone) + 121 SF x 10.5/12 (field) | 3,677 |
| beds below the interiors | house 291.8 SF x 5.5/12 + 49.8 SF x 9.5/12; court inner parts 42.04 x 2 x 46.5/12 + (46.3 x 2 + 102.1 + 33) x 58.5/12 - 11 x 10.5/12 | 1,599 |
| **cut (bank)** | | **28,266 = 1,046.9 cy** |

The interiors and the beds under them do not move with the slope.

Fill = ring less what stands in it: columns 1,346; court beds and footings outside the outline
(W1/E1 31.06 SF x 4.5' x 2 = 279.5, W2/E2 34.2 SF x 5.5' x 2 = 376.2, S 106.2 SF x 5.5' =
584.3) 1,240; house bed/footing overhang 29.1 SF x 1.25' = 36; and, read off each element's
own prism inside the 7b strips, the walk bases 183 and walk slabs 43, the raised-garden
walls 70 and their beds 75, the terrace fill 44, the north-entry piers and pads 28, slab bases
and a thermal break at the court rim 13 — 456. **Fill 13,494 - 3,078 = 10,416 cf = 385.8 cy.**

Cap = each strip's top 12" under its own grade, 2,157 cf, less what stands in that band
(walk bases and slabs 226, raised-garden walls and beds 94, terrace fill 44, the rest 15;
379; every column stops under it): **1,778 cf = 65.9 cy**. Native = 10,416 - 1,778 = 8,638
cf = 319.9 cy; **backfill placed = native + column = 319.9 + 49.9 = 369.8 cy**.

Haul-off: spoil for the fill 10,416 / (1 - 0.15) = 12,254 cf bank; (28,266 - 12,254) x 1.30
= **20,816 cf = 771.0 cy loose**, ~55 tandem loads. Against 1:1: cut -183 cy, fill -193 cy,
haul +57 cy — the narrower hole leaves less room to put spoil back.

**Against the model** (cut 1,055.9, backfill 370.8, cap 72.0, haul 771.7 cy): cut +0.9%,
backfill +0.3%, haul +0.1%, cap +9.3%. One cause. The model digs each bed's slope as its own
mitred cone, topped at THAT bed's strip grade, and unions them; this hand ring gives each
side its own strip. Where a -36" side meets a -40" one (N1/W1 against N2-N4; the court W/E
against S), the higher side's cone wraps the corner and is dug up to -36" over ground at
-40", and the lower side's cap, which starts 4" deeper, wraps back over the higher side's
native. The model's gross ring is 28,508 - 14,772 = 13,736 cf, +1.8% on 7b; its fill is
10,608 cf, +1.8% likewise; haul nets the two. It is a known approximation of a flat
per-side grade, not a billing error: ~6 cy moves between two placement rows priced alike. A
cap that followed a graded surface would close it, and would need the site's grade as a
surface rather than as stations.

### 7d. Amended 2026-11-05: the house strips 2" deeper

The 25" x 10" strips (IRC Table R403.1(1)) keep their tops, so the house excavation floor drops
-124 7/16" -> **-126 7/16"** and every house column, ring strip and the interior stone gain 2"
(0.1667'). Outboard faces are held, so no plan dimension above changes.

- Column: house main plan 20,396 in² = 141.64 SF x 0.1667 = +23.6 cf -> **1,369.6 cf = 50.7 cy**.
- Geotextile: house soil faces 1,664.8 in x 2" = +23.1 SF -> **1,419 SF**.
- Ring: d(∫d dh)/dH = the lip d, 6.235' x 0.1667 = 1.039 SF/ft over 127.74 LF of house side =
  +132.7 cf; corners 4 x 6.235² x 0.1667 = +25.9 cf; **ring 13,653 cf**. Each house lip moves
  out 0.75 x 2" = 1 1/2" (west lip 3 1/2" inside the lot line, was 5").
- Cut: + ring 158.6 + interior stone 1,296 SF x 0.1667 = 216 -> **28,641 cf = 1,060.8 cy**.
- Fill 13,653 - 3,102 = 10,551 cf (390.8 cy). Cap: the 1 1/2" wider lip band, 127.74 x 0.125 +
  corners = +16.5 cf -> **1,794.5 cf = 66.5 cy**. Native 8,756.5 cf = 324.3 cy; **backfill
  324.3 + 50.7 = 375.1 cy**. Haul (28,641 - 10,551 / 0.85) x 1.30 = **21,096 cf = 781.3 cy**.

Against the model (cut 1,070.9, backfill 375.6, cap 72.6, column 50.9, haul 784.7): cut +1.0%,
backfill +0.1%, cap +9.1%, column +0.4%, haul +0.4% — the same per-bed-cone gap as 7c.

### 7e. Amended 2026-11-23: the raised-garden bases drop 4"

All five raised-garden legs now read off AB Table 1.3 (`notes/raised_garden_srw.md` §10): base
4" lower, top held at 0'-0", so each wall body runs 4" deeper and its bed's top drops -48" ->
**-52"**. Cut is unchanged (the beds are not hosted digs).

- Cap: the lowest cap band is the court S strip's, -40" - 12" = -52", so the beds now sit wholly
  under every band. Before, they stood 4" into the S band and 1" into the E (-37") band; read off
  each bed's own prism there, **43.1 cf** of deduction leaves. The walls take the depth the beds
  vacated, and each wall body is half its bed's plan (BLOCK 2.415 on 4.831 m², the side legs
  1.935 on 3.871), so they add back about half of it: walls 71.9 -> 93.5 cf, **+21.5 cf**.
  Net -21.6 cf of deduction -> **cap 1,794.5 + 21.6 = 1,816.1 cf = 67.3 cy**.
- Fill: wall bodies 2.415 + 2 x 1.935 + 2 x 0.325 = 6.935 m² = 74.65 SF, x 4/12 = 24.9 cf more
  standing; the beds keep their volume. Fill 10,551 - 24.9 = 10,526.1 cf (389.9 cy).
- Native 10,526.1 - 1,816.1 = 8,710.0 cf = 322.6 cy; **backfill 322.6 + 50.7 = 373.3 cy**.
- Haul (28,641 - 10,526.1 / 0.85) x 1.30 = **21,134.5 cf = 782.8 cy**.

Against the model (cut 1,070.9, backfill 373.8, cap 73.3, haul 786.0): cut +0.9%, backfill
+0.1%, cap +9.0%, haul +0.4%. The cap gap is still the per-bed-cone gap of 7c.

### 7f. Amended 2026-11-24: FT-SG-S's heel grows 6"

`sunken_garden_court_free_body.md` §15n lengthens the south court footing's heel 6" outward, so
the court S strip's working face and its two corners move out 0.5'; its depth and grade hold.

- Ring: the S side 0.5 x H x L = 0.5 x 11.286 x 19.052 = 107.5 cf; each corner widens by half
  its neighbour's ∫d dh, 0.5 x (108.429 + 107.291) = 107.9 cf. **+215.4 cf.**
- Cut 28,641 + 215.4 = **28,856.4 cf = 1,068.8 cy**.
- Fill: the heel and its bed stand 0.5' x 26.4375' x 5.5' = 72.7 cf more in the ring, so
  10,526.1 + 215.4 - 72.7 = 10,668.8 cf (395.1 cy).
- Cap: the S band 0.5 x 19.052 x 1' plus its corners 0.5 x (13.689 + 13.626) x 1' = +23.2 cf,
  so **1,839.3 cf = 68.1 cy**.
- Native 10,668.8 - 1,839.3 = 8,829.5 cf = 327.0 cy; **backfill 327.0 + 50.7 = 377.7 cy**.
- Haul (28,856.4 - 10,668.8 / 0.85) x 1.30 = **21,196.3 cf = 785.0 cy**.

Against the model (cut 1,078.8, backfill 378.2, cap 74.2, haul 788.3): cut +0.9%, backfill
+0.1%, cap +8.9%, haul +0.4%. The model's own step is +7.96 cy of cut, against 7.98 here.
Brick and LP court faces dig the same hole.

### 7g. Amended 2026-12-27: the stone beside the footings is dug too

Each house footing's drain pipe runs beside it, in stone 6" wide past the footing's face. The dig
now holds that stone; it dug only the footing's own 25" before. Outside the building line the
working space already covers it, so only the inside is new. It is cut from the underside of the
slab's stone (-118 15/16") down to each bed's floor.

| new trench | plan | depth | volume |
|---|---|---|---|
| beds at -126 7/16" | 93.4 SF | 7 1/2" | 58.4 cf |
| south ends S1W, S4E, at -131 7/16" | 3.2 SF | 12 1/2" | 3.3 cf |
| deep south beds S1 to S4, house side, at -151 7/16" | 12.3 SF | 32 1/2" | 33.3 cf |
| their two ends, under S1W and S4E | 2.1 SF | 20" | 3.5 cf |
| their court side, x 150" to 282", from -116 15/16" | 5.5 SF | 34 1/2" | 15.8 cf |
| the 2" by the thermal breaks | 1.3 SF | 34" | 3.8 cf |

- The 93.4 SF: the 6" band inside the four walls (394" and 397" between footings, less three strips
  crossing it) and both sides and ends of the CS, CN and STR strips, less the south band's own rows.
- Cut 28,856.4 + 118.1 = **28,974.5 cf = 1,073.1 cy**.
- Fill: outside the building line the deep beds' stone displaces 2.3 SF x 20" = 3.8 cf, so
  10,668.8 - 3.8 = 10,665.0 cf; native 8,825.7 cf; **backfill 326.9 + 50.7 = 377.6 cy**.
- Haul (28,974.5 - 10,665.0 / 0.85) x 1.30 = **21,355.7 cf = 791.0 cy**.

Against the model (cut 1,083.2, haul 794.4): cut +0.9%, haul +0.4%; its own step is +4.40 cy, against
4.37 here. The thin gap between this stone and the slab's stone (about 1/2 cy) is not billed as fill.

### 7h. Amended 2026-12-27: the south corner strips rise 5"

FT-B-S1W and S4E are 10" deep now, not 15", so their beds sit at -126 7/16" with the rest of the
perimeter, and their outside face stands 4" further south. In §7g's table the S1W/S4E row falls to
the common 7 1/2" depth.

The model's own step, old strips against new: cut -1.0 cy, backfill -0.8, column stone -0.4,
haul -0.7. That is under 1% of each total, so the hand totals of §7g are kept, not re-dug.

## 8. What is NOT graded here

The slope's stability and the soil's OSHA class (no soils report; Type A is presumed, §7a);
shoring; depth is read off the design strip grade, and the existing grade is unsurveyed;
the silt fence, whose side legs run on the W and E lot lines (`plan/site.py`, 2026-10-29)
because 1'/2' inside them they stood inside the lip;
the garage trench and the north-entry pier holes (in the residual allowance); the 4" PVC
tile's own bedding beyond the 2" seat; dewatering.

## Sources

- IRC 2018 R405.1 — foundation drainage: 12" beyond the footing, 6" above, filter membrane.
- IRC 2018 R404.1.7 — backfill only after the wall is braced or the floor is in place.
- IRC 2018 R401.3 — grade falls 6" in the first 10'.
- IRC 2018 R506.2.2 — the 4" base course under a slab-on-ground.
- Minn. R. 1303.2402 subp. 1 — gas-permeable material under all floor systems (revisor.mn.gov, read 2026-10-28).
- OSHA 29 CFR 1926 Subpart P, Appendix A — soil classification: Type A cohesive, qu >= 1.5 tsf, and its exclusions.
- OSHA 29 CFR 1926 Subpart P, Appendix B — sloping: Type A 3/4:1 (Table B-1); Fig. B-1.1, a 3 1/2' unsupported vertical lower portion where the dig is 8' or less, under 1:1 where 8-12'.
- MnDOT 2025 Average Bid Prices (eDOCS 39047465) — the price floors in `prices.toml [excavation]`.
- Caterpillar Performance Handbook — swell factors, clay natural bed; Peurifoy, *Construction
  Planning, Equipment and Methods* — bank-to-compacted shrinkage for clay.
- Building Science Corporation / Green Building Advisor guidance on drained backfill, caps and
  light compaction near foam.
