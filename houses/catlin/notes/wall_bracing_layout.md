# Wall bracing — the R602.10 layout, and the readings behind it

**2026-09-22. A READING, not an oracle.** Nothing here is hand-worked arithmetic verifying a
calculation: every number below is a TABLE LOOKUP, and the code that reads the table is a
transcription of the table itself (`checks/structural/_r602_bracing_table.py`). A second
hand pass over a lookup would only re-read the same row. So this note carries no
`oracled_by`, and none should be added — the PBR cladding precedent
(`board_batten_girt_span.md` before it became a published read) is the same shape. What it
DOES carry is the judgement: the story count, the factors taken and not taken, the panel
layout, and the three places a reviewer should push back.

---

## 1. The basis, measured

| Input | Value | Where it comes from |
|---|---|---|
| Ultimate design wind speed | 115 mph | `Site.design_wind_speed_mph`, MN statewide |
| Exposure category | B | `Site.wind_exposure` |
| Seismic design category | A | `profile.py` — MN statewide, no amendment |
| Method | **CS-WSP** everywhere | continuous structural sheathing, above and below every opening |
| House wall height | 8'-11 3/8" (107 3/8") | the line's own plates, main and second: the wall stands on the 3/4" subfloor and its top plate meets the joist soffit at 108 1/8" (decision #110) |
| Garage wall height | 8'-4" (100") | ditto |
| Braced wall line spacing | 36'-0" house / 24'-0" garage | line to line, measured |
| Braced wall lines per direction | 2 | counted |
| Eave-to-ridge height | 11'-3" house / 4'-3 3/4" garage | ridge less the TOP STOREY'S PLATE (§3) |

Minnesota adopts IRC R602.10 through Minn. R. 1309 **without amendment**, which is why this
is a prescriptive path at all and why Tables R602.10.3(3)/(4) — the seismic pair — are not
implemented: SDC A never reaches them (decision #79).

## 2. The story count is DERIVED, and the dwelling is two stories

The tables are indexed on where a story sits in the stack, so the count is the first
decision and the engine makes it from the model rather than from an authored number: a
storey is a story for R602.10 when it carries a `braced` braced wall line.

- **Basement — not a story.** Its perimeter is an 8" R404 concrete box. Concrete braces by
  being concrete and R602 is the light-frame chapter.
- **Main — first story of two.**
- **Second — the top story.**
- **Attic — not a story, and graded** (2026-11-22, review D-R1; `checks/structural/habitable_attic.py`).
  IRC 2018 R325.6 (read 2026-11-23 at up.codes/s/habitable-attic, which prints it as "2018 R325.6
  Habitable Attic" under the Texas State Residential Code 2018 — a republication, not the ICC's own
  page: codes.iccsafe.org returns 403, and the UpCodes chapter-3 viewer truncates before R325; a
  primary-text read of the ICC 2018 book is still owed. WABO's 2019 comment to the Washington
  council independently calls these "the existing specifications"): "A habitable attic shall not be considered a story where
  complying with all of the following": (1) occupiable floor area >= 70 sf per R304; (2) that area's
  ceiling height per R305 — graded as R305.1's sloped-ceiling exception reads it (Minn. R. 1309.0305
  Exception 1: half of the REQUIRED floor area, R304.1's 70 sf, at 7'-0" and none under 5'-0"), the
  same arithmetic as `code.R305_ceiling_height`; (3) enclosed by the roof assembly above, knee walls (if applicable) on the
  sides and the floor-ceiling assembly below; (4) the floor does not extend beyond the exterior
  walls of the floor below. Catlin: (1) RM-A-STUDIO 134 sf at 5'-0" head; (2) 65 of its 70 required
  sf at 7'-0" (93%, the sloped-ceiling exception needs half); (3) the studio follows RF-HOUSE over
  FS-ATTIC, whose east and west sides are 3" rafter plates; (4) the attic deck is 1,293 sf and lies
  wholly inside the second floor's 1,293 sf, 0 sf beyond. `braced_storeys` now counts the attic as a
  story the moment any of the four fails (then main reads "first of three", Table R602.10.3(1)),
  and each line's report prints the reading. **There is no area fraction in the 2018 text.** The
  one-third (one-half sprinklered) cap is the 2021 IRC R326.3, which Minnesota has not adopted
  (Minn. R. 1309.0010 adopts the 2018 IRC and ch. 1309 has no part amending R325, read
  2026-11-23 at revisor.mn.gov);
  if it does, the habitable attic's aggregate area against one third of the 1,293 sf second floor
  (431 sf) is the next question, and it turns on whether "aggregate area" counts the 514 sf of
  finished attic rooms (studio 330 + study 150 + bath 34) or the 239 sf at 5'-0" head.

The attic's wind area does not vanish with the story count — it rides the **eave-to-ridge
factor**, §3.

## 3. Eave-to-ridge is measured from the top plate, not the eave

Table R602.10.3(2) item 2 adjusts for "roof eave-to-ridge height". RF-HOUSE's own eave is at
+20.948' and its ridge at +30.250' — 9'-4", which reads as the 10-foot row at a factor of
1.00. This engine measures from the **top of the topmost braced story's wall** instead:
30.250' − 19.000' = **11'-3"**, which rounds up to the 15-foot row.

Everything between that plate and the ridge is wind area the second storey's bracing
carries: 10 feet of attic gable wall and the roof above it. Taking the 10-foot row would
credit this house for a roof that starts at its top plate, which is not this building. The
cost is honest and small: main ×1.15 instead of ×1.00 (12.56 ft required against 10.93), and
second ×1.30 instead of ×1.00 (7.41 against 5.70). Every line clears either way.

The garage is measured the same way: 11.649' − 7.333' = 4.316' (4'-3 3/4"), the ≤5-foot row at
×0.70. By hand: 12'-0" of half-span at 4:12 is 4'-0", plus the standard truss heel's 3 3/4". This
note read 12.396' and the 10-foot row (×1.00) until 2026-12-22; that was the raised-heel truss,
which left on 2026-10-08.

## 4. Required against provided, line by line

Base length from Table R602.10.3(1), CS-WSP column, at 115 mph. Factors from Table
R602.10.3(2): exposure B ×1.00, eave-to-ridge per §3, story height 9'-0" ×0.95, two lines
×1.00. Item 6's ×1.40 is on no line: every panel carries gypsum inside (below).

Garage, by hand: one story, 115 mph, 24'-0" spacing read at the 30-foot row, CS-WSP = 4.5 ft;
4.5 × 1.00 (exposure B) × 0.70 (≤5 ft, roof only) × 0.95 (9-foot story) × 1.00 (two lines) =
**2.99 ft**. The 4.28 ft this table held is the same product at the old ×1.00 roof row.

| Storey | Line | Base | Factors | **Required** | **Provided** | Margin |
|---|---|---|---|---|---|---|
| main | BWL-W-A-E1 | 11.5 | 1.15 × 0.95 | **12.56'** | 14.75' | 1.17× |
| main | BWL-W-A-N1 | 11.5 | 1.15 × 0.95 | **12.56'** | 27.93' | 2.22× |
| main | BWL-W-A-S1 | 11.5 | 1.15 × 0.95 | **12.56'** | 19.28' | 1.53× |
| main | BWL-W-A-W1 | 11.5 | 1.15 × 0.95 | **12.56'** | 26.79' | 2.13× |
| second | BWL-W-A-E1 | 6.0 | 1.30 × 0.95 | **7.41'** | 26.83' | 3.62× |
| second | BWL-W-A-N1 | 6.0 | 1.30 × 0.95 | **7.41'** | 21.71' | 2.93× |
| second | BWL-W-A-S1 | 6.0 | 1.30 × 0.95 | **7.41'** | 16.78' | 2.26× |
| second | BWL-W-A-W1 | 6.0 | 1.30 × 0.95 | **7.41'** | 26.79' | 3.62× |
| garage | BWL-W-G-N | 4.5 | 0.70 × 0.95 | **2.99'** | 8.00' | 2.67× |
| garage | BWL-W-G-S | 4.5 | 0.70 × 0.95 | **2.99'** | 20.29' | 6.78× |
| garage | BWL-W-G-E | 4.5 | 0.70 × 0.95 | **2.99'** | 24.00' | 8.02× |
| garage | BWL-W-G-W | 4.5 | 0.70 × 0.95 | **2.99'** | 21.67' | 7.24× |

Second N1 was 31.42' and 4.24× until its row of windows went from two to four (2026-12-27).

Since the dining triad (2026-11-16) main E1 has two qualifying runs: 34 1/4" from the SE
corner to E1's RO, and 142 3/4" from the triad's north jamb to the kitchen window. The 32"
pier between E2 and the triad is under the 32.2" interpolated minimum, so it is not a panel.
It is the smallest margin, at 1.17×. The NE hold-down stays in place.

**The ×1.40 is one liner change away.** Table R602.10.3(2) item 6 charges it where interior
gypsum board is omitted from the inside face of a panel, and it names CS-WSP explicitly
(R602.10.4.3 exception 3 is the companion text). `W-S-S1` and `W-S-W4` are the plant room, whose
PVC liner is not gypsum and has no tested in-plane shear. They pass without the penalty because
the walls now carry gypsum on the studs behind the membrane and the liner. Take that board out
and the second storey's south and west lines go back to 10.37'.

### Factors NOT taken, and why

- **Item 5, ×0.80 for an additional 800-lb hold-down at each panel end.** Published for the
  intermittent methods (DWB, WSP, SFB, PBS, PCP, HPS) and for the top story only. A
  continuously sheathed line cannot have it, which is why the four devices at the NE corner
  buy an END CONDITION and never a shorter required length.
- **Item 8, ×2.00 where horizontal blocking is omitted** (companion: R602.10.4.4 exception
  1). It applies to WSP and CS-WSP, and it would double every number in the table above.
  Whether a panel HAS a horizontal joint is read off each sheathing layer's own
  `sheet_length` against its wall's plates (107 3/8" house, 100" garage) — the same number the
  sheet order bills — and an unstated length is UNKNOWN, not a pass. **At 8-foot sheets
  TWO lines fail**: main E1 0.59 and main S1 0.77 (a 96" sheet joints the 100" garage wall too,
  and its lines still clear). At 4x9 or 4x10 no panel has a joint and
  none of them is close. That is the single most expensive thing anybody could change about
  this wall.
- **Item 7, ×0.70 for gypsum fastened 4" o.c.** — Method GB only.

### The sheet sizes (owner, 2026-09-22)

**4x10 on the house (`EXT_2X6`, `PLANT_EXT_2X6_HUMID`), 4x9 on the garage
(`GARAGE_WALL_2X6`)**, stated as `Layer.sheet_length`. The check and the order both read it.

| Line | Wall, plate to plate | Band above | 8' | 9' | 10' |
|---|---|---|---|---|---|
| main E1 / N1 / S1 / W1 | 107-3/8" (on the subfloor, #110) | 11-7/8" rim + 3/4" upper subfloor (to 120-3/4") | **0.59** / 1.11 / **0.77** / 1.07 | 1.17 / 2.22 / 1.53 / 2.13 | same |
| second E1 / N1 / S1 / W1 | 107-3/8" | 11-7/8" attic rim + 3/4" attic subfloor | 1.81 / 1.46 / 1.13 / 1.81 | 3.62 / 2.93 / 2.26 / 3.62 | same |
| garage N / E / W / S | 100.0" | none (trusses) | 1.34 / 4.01 / 3.62 / 3.39 | 2.67 / 8.02 / 7.24 / 6.78 | same |

- **Not 4x9 on the house.** A "4x9" is sized for spacing, 107-7/8" actual (Menards 7/16
  OSB), against a 107-3/8" plate height since the walls stand on the subfloor (decision
  #110; 108.0" before): 1/2" of tolerance, but the sheet then stops 1/2" up the rim and the
  band takes a rip anyway, so the 4x9 still buys nothing.
- **4x10 laps the rim exactly.** The stack is 3/4" seat + 1-1/2" sole + 102-7/8" stud + 3"
  double top = 108-1/8" to the joist soffit, then 11-7/8" of rim and the 3/4" subfloor above:
  120-3/4" - 3/4" = 120", so one sheet runs from the sole plate's underside to the top of
  the upper subfloor on both storeys, where the next wall's plate sits, and the upper band
  needs no rip. (Before #110: 108" + 11-7/8" + 1/8" gap = 120" to the top of the rim.) The
  main floor's lower band (sill + rim, 13-7/16", plus the 3/4" subfloor edge) still takes
  its own strip.
- **The lap is not code-required.** R602.10.8.2 is *Connections to Roof Framing*; the
  wall-to-floor figures are R602.10.8(1)/(2), and those tie by plate nailing per Table
  R602.3(1). Uplift across the bands rides the CS16 straps, not the sheet. 4x10 is chosen
  for tolerance and one fewer strip, not for compliance.
- **Grade: 15/32" (1/2") 4- or 5-ply CDX plywood, Exposure 1** (owner, 2026-11-04; was
  Structural-1). Method CS-WSP asks only for a wood structural panel, so Structural I buys
  no bracing length. OSB is not the fallback: the sheathing must dry below 16% before the
  ccSPF and can then dry only inward, and plywood dries faster and swells less.
- **The garage is 7/16" ZIP System, taped, at 4x9** (2026-11-18; 5/8" CDX before): 8" spare on a 100" wall, where a
  4x10 would waste 20". 7/16" is the ZIP thickness sold in 4x9. It is OSB behind ccSPF, a deliberate exception to
  the rule above: the garage is not a heated room (occasional spot heat only), and the taped facer is its WRB (`garage_wall_detail_side.md`).

## 5. The panels

Every panel is a full-height run of wall between openings, measured off the resolved model,
and no run under Table R602.10.5's minimum is authored: it would contribute nothing and only
put a zero on the drawing. The minima here are 27"-35", read on the adjacent clear opening
height (the taller of the two openings a panel stands between, R602.10.5). A wall between two
tabulated heights is read by footnote a's linear interpolation: at 107 3/8" and an 84"
opening, 35 + (32 − 35) × (107.375 − 96) / 12 = **32.2"**, so main E1's and second W4's 34.2"
panels and S1's 33.3" pair still count. Taking the larger column (35") instead dropped all
four to zero the day the walls went onto the subfloor.

Not authored, and each is deliberate: main E1's two 9-1/2" slivers beside the fire niche
(since 2026-10-16); the two 17" ends
beside WIN-M-KIT-E and WIN-M-KITCH-N;
second S1's 19" beside the deck door; the garage's 11" beside D-G-SERVICE.

The garage's blind east wall and its south wall are each drawn as **two** panels rather than
one. R602.10.2.3: a braced wall line over 16 feet carries not less than two braced wall
panels. The sheathing is continuous either way; the designation is not.

## 6. The NE corner: three options, and the one taken

> **2026-11-16: the second storey no longer needs this.** WIN-S-BED3 moved to 32'-0" and
> WIN-S-BED3-N was deleted, so both upper lines run sheathed into the corner (a 34 1/4"
> return on W-S-E4, W-S-N1 from 0). The DTT2Z pair and its DF-L posts are gone. What follows
> still holds for the main floor's two STHD14RJs.

Both lines at the NE corner end in a 17" sliver — WIN-M-KIT-E and WIN-M-KITCH-N sit 2'-7"
off the corner on the main floor, WIN-S-BED3 and WIN-S-BED3-N on the second (until
2026-11-16) — so **there was no 24" return to turn** at that corner on either storey.
Figure R602.10.7's options:

1. **Move the four windows 16" inboard.** Buys the returns on both storeys, deletes all four
   devices, costs nothing in hardware. It moves four windows off the facade grid and out of
   the two-storey column WIN-S-BED3/WIN-S-BED3-N make with WIN-M-KITCH-N (the house guide's
   "Columns" rule). **This is the standing alternative** and is recorded as one.
2. **A 48" panel at each line's end (end condition 3).** Impossible: the windows are 2'-7"
   off the corner.
3. **An 800-lb hold-down at the end of the panel nearest the corner (end condition 5).**
   Four devices, two per storey. **Taken** (owner, 2026-09-22).

Never move those four windows TOWARD the corner — that is the one direction with no answer
at all.

The parts, and what they publish:

| Device | Part | Published | Report |
|---|---|---|---|
| `CN-M-BWHD-NE-E`, `-N` | STHD14RJ cast in the basement wall top | 4,935 lb (midwall, 6" row as cast 2-4" in from the inside face, cracked, wind/SDC A&B; `structural.strap_hold_down_embedment`, `notes/sthd_esr2920.md`) | ICC-ES ESR-2920 Table 1 |
| `CN-S-BWHD-NE-E`, `-N` (retired 2026-11-16) | DTT2Z pair on a 1/2" rod through the floor | 1,825 lb (1-1/2" member) | ICC-ES ESR-2330 Table 4 |
| `CN-G-BWHD-SW` | HTT4 on W-G-W's end stud, on a cast-in SSTB16 (`CN-G-BWAB-SW`; an STHD14 until 2026-11-20, retired for its jog) | 2,580 lb (HTT4, SPF/HF), the SSTB16's 3,465 corner row the lesser not governing (`structural.anchor_rod_hold_down`, `notes/sthd_esr2920.md`) | Simpson C-C-2026 pp. 63, 43 |

All of them cleared the 800 lb the figure asks for by three times or more. Two caveats belong to
the reader and not to the arithmetic: the **RJ** strap is the one long enough to cross the
main floor's 13-1/2" band (its unnailed clear span limit is 17"), and ESR-2330 published the
DTT2Z for **SG ≥ 0.50 lumber only**, which is why the retired second-floor pair wanted DF-L posts.

## 7. The garage SW corner takes a third device

`D-G-SERVICE` sits 11" off that corner, so `W-G-S` has no 24" return to give `W-G-W`'s end
panel, and the 29" panel at that end therefore meets end condition **2** (panel at the end
of the line with a hold-down) rather than 1. The alternative is to move the service door another 13"
east, which `plan/storeys/garage.py` warns drags the landing, both carriers, two backing
bands, three lighting stations and a section cut along with it. One cast-in strap is
cheaper. Note the asymmetry that makes this corner odd: the same 29" panel IS the return
that satisfies the SOUTH line's own end (condition 4), so the corner is short in one
direction only.

## 8. The 16' overhead door needs no portal frame

Its two piers are 4'-0" wide. Table R602.10.5, CS-WSP, adjacent clear opening height 84",
read at the more onerous of the 8-foot and 9-foot columns for an 8'-4" wall: **35"**. The
piers clear it by 13". `OVERHEAD_DOOR_OFFSET` is therefore a graded fact rather than an
undefended constant — at 3'-0" the piers would still clear (36" against 35"), and below that
the garage would have to adopt Method CS-PF (R602.10.6.4), whose own minimum is 16"-18" but
which brings a portal frame's straps, header and anchorage with it.

## 9. The three places this can go wrong

1. **The transcription.** 90 cells of Table R602.10.3(1), the whole of R602.10.5, and eight
   adjustment rows. Four independent renderings agreed on every numeric cell (the module
   header lists them), so what remains is the risk that all four render the same edition
   wrongly. A printed ICC copy would settle it.
2. **The citation strings.** The 2018 text was read end to end before the first `code=`
   shipped, which is how `R602.10.2.2`'s "within 10 feet" survived its own SI erratum
   ("3810 mm" = 12.5 ft, a fossil of the 2012 edition's deleted "total combined distance"
   rule) and how `R602.10.11` — which does not exist in the 2018 IRC — never got quoted.
3. **The 24" × 24" service-penetration threshold.** `resolve/braced_walls.py` treats a
   `RoughOpening` no larger than that as a service penetration that does NOT split a panel.
   **No code section states it.** Three holes in this house depend on it: AO-M-ERV-OA (9"),
   AO-S-ERV-EA (9") and AO-M-PORCH-HYD (2-1/2"). The reasoning is that an ERV port or a hose
   bibb is not an opening a panel is bounded by, and that the sheathing is continuous across
   it; a reviewer who disagrees would split BWP-M-N3B-0000 (78" → 27" + 42") and
   BWP-S-N3B-0000, both of which still clear their minima. It is the softest number in this
   whole pass and it is stated rather than buried.
