# Residential rules the Cape starter is graded against: 2018 IRC as amended by Minn. R. 1309 and 1303

> Independent engineering notes for Type:Haus. Not published, endorsed or reviewed by the
> International Code Council or the State of Minnesota. This file contains no code text.
> Each entry is a summary in our own words, limited to what a check needs. It does not
> substitute for the code: read the edition your jurisdiction has adopted before relying on
> anything here.
>
> Summaries of rules the engine does not grade, and whole code tables, are kept out of the
> public repo; such an entry keeps its citation and Engine note, marked *(summary kept local)*.

Read 2026-12-17 for the starter Cape plan (decisions #159–#164). Base text: the MN-adopted 2018
IRC on UpCodes ("up.codes/viewer/minnesota/irc-2018/chapter/<n>/…", chapters 3, 4, 7, 8, 9);
amendments: revisor.mn.gov/rules/<part>/. Minn. R. 1309.0010 subp. 3 deletes IRC chapters 11
(→ 1322), 12–24 (→ 1346), 25–33 (→ 4714) and 34–43 (→ 1315). Whole tables and the MN text read
are in `docs/local-code-notes/mn-irc-2018-cape-paraphrase.md`. "Planned" names the check and
phase from the plan; nothing here is graded yet unless it says so.

## Design criteria — Minn. R. 1309.0301 (Table R301.2(1), amended)

- **Ice barrier (fn h).** MN marks the ice-barrier column *Yes* statewide, keyed to R905.1.2. So the ice barrier is a code requirement in Minnesota, not a
  house choice. Planned: `code.R905_1_2_ice_barrier` (P3) reads it as on.
- **Roof snow (fn f).** MN states the flat roof snow load as 0.7 x ground snow, ground snow
  from Minn. R. 1303.1700 by county. At Pg 50 (decision 12) that is 35 psf. Used to pick maker roof-beam rows
  keyed on roof (not ground) snow.
- **Wind.** The MN table prints 115 mph. Decision 12 uses V_ult 115, Exp B.

## R305 ceiling height — 1309.0305 (amended, same core)

Habitable rooms, halls, baths and laundries need 7 ft. A sloped-ceiling room passes if at
least half its required floor area has 7 ft and none of it is under 5 ft. A bath needs 6'-8"
at the centre of each fixture's front clearance and over a 30x30 area at a shower head. MN
adds 6'-8" for basement areas that hold none of those spaces, with beams and ducts allowed
down to 6'-4". Planned: P1 review lens; areas to be hand-worked in P7's `cape_basis.md`.

## R310 emergency escape — 1309.0310 (R310.1 amended)

- **R310.1 as amended.** Basements, habitable attics and every sleeping room need one
  operable escape opening. A basement is exempt only if it is a storm shelter or houses only
  mechanical equipment and is no more than 200 sf, or if it is sprinklered (exceptions 2–3).
  **An unfinished basement over 200 sf needs one.** Engine: `code.R310_1_storey_egress`
  (`egress.py`) reads R310.1 as applying to a basement holding habitable space. That is
  narrower than the MN text (open read 6).
- **R310.2.1–.2.3 (unamended).** 5.7 sf net clear (5.0 sf at grade-floor or below-grade
  openings), 24" high, 20" wide, sill ≤ 44"; a well ≥ 9 sf with ≥ 36" projection and width,
  a ladder past 44" deep (rungs ≥ 12" wide, ≥ 3" off the wall, ≤ 18" o.c.), and drained.
  Graded: `egress.py` (`_MIN_EGRESS_*`).

## R311.7 stairs — 1309.0311 (R311.7.1, R311.7.2 replaced, same numbers)

36" clear width (31½" at one handrail, 27" at two), 6'-8" headroom with the 4¾" nosing
allowance, risers ≤ 7¾" and treads ≥ 10" (R311.7.5, unamended), each within 3/8" in a
flight. MN R311.7.1.1 brings exterior and deck stairs in and leaves out stairs serving only
attics, crawls or equipment. Graded by the existing stair checks.

## R404.1 / R406 foundation — 1309.0404, 1309.0406

- **R404.1 (amended).** Adds an alternative set of top-and-bottom lateral-support conditions
  (3½" slab tight to the wall; listed joist-to-sill connectors per Table R404.1(1); bolts;
  blocking) and a cantilevered-wall path. *(summary kept local)* Graded by
  `foundation_unbalanced_fill` (the R404.1.2 rows).
- **R406 (amended).** R406.1 (damp-proofing) is deleted. Exterior walls that retain earth
  around below-grade space must be **waterproofed**, footing top to finished grade, by one of
  eight listed materials; 40-mil polymer-modified asphalt is one; membrane laps sealed
  (open read 3). Planned: P5 foundation assembly.

## R702.7 vapour retarder — 1309.0702 (replaced)

In CZ 6 and 7, frame walls need a Class I or II retarder on the interior side. A Class II
retarder counts **only if the construction documents specify it**. The amendment rewrites
R702.7's two sentences only. R702.7.1 and its Class III table survive (MN Residential Code
2020 as integrated, read 2026-12-19): a Class III warm side (latex paint) is allowed where the
table's continuous insulation is met. In CZ 6 that is about R-7.5 over a 2x4 or R-11.25 over a
2x6, and cavity spray foam at a low enough permeance may count. Graded by
`code.MN_1309_0702_vapor_retarder`. A kraft facing is Class II, so a wall without ci needs the
drawing note.

## R703 exterior covering — 1309.0703 (R703.2, R703.4 amended)

- **R703.2 (MN).** The WRB laps over the R703.4 flashings by ≥ 2" and runs continuous up to
  the underside of the rafter or truss top chord. On the Cape that means the taped ZIP face
  runs to the rafter on gables and knee walls. Planned: P2 assembly.
- **R703.4 / R703.4.1.** Flash heads and jambs per the window maker's instructions; pans per
  the maker or, without instructions, at every sill. Wall-roof intersections and where a
  roof stops inside a wall plane (kickout) are listed locations. Planned:
  `integrity.siding_roof_clearance` and the P2 opening readers.
- **R703.11 (unamended).** Vinyl must be labelled to ASTM D3679 and installed per the maker.
  Default fasteners are 0.120" shank with a 0.313" head, at ≤ 16" for horizontal siding, with
  1¼" total penetration into the nailable substrate. R703.11.2 (wind pressure over foam
  sheathing) applies only where vinyl sits on foam plastic sheathing, so on the
  `2x4-ci-vinyl` variant, not on ZIP. Planned: `structural.siding_attachment` (P2).

## R802 / R806 roof framing and venting (unamended)

- **R802.4.2–.6.** Rafters frame to a ridge board within 1½", or opposite each other with a
  collar tie, gusset or ridge strap. Collar ties go in the upper third, ≥ 1x4, ≤ 4 ft o.c.
- **R802.5.2.** Ceiling joists tie rafters only at the plate or in the bottom third of the
  rafter height. Above that, **the ridge must be designed as a beam** (decision 9's
  Hc/Hr ≈ 0.56). The Table R802.5.2 heel nailing is kept local.
- **R802.9.** Roof and ceiling openings are framed with headers and trimmers. A header span
  over 4 ft doubles the header and trimmers; over 6 ft it hangs on approved hangers. Tail
  joists over 12 ft need anchors or 2x2 ledgers. Planned: `structural.roof_opening_framing` (P4).
- **R806.1–.3.** Each enclosed attic and enclosed rafter space is cross-ventilated by itself.
  Vents are 1/16"–1/4" (or screened). The net free area is 1/150 of the vented space, or
  1/300 if both: (1) in CZ 6–8, a Class I/II retarder on the warm side of the ceiling; and
  (2) 40–50% of the area is upper vents within 3 ft of the ridge, with the rest in the bottom
  third. Keep ≥ 1" between the insulation and the deck at the vent. Graded:
  `attic_ventilation.py` at 1/150. Planned per-bay venting in P3 (open read 5).

## R903 / R905 roofing (R903.2.1 restated by 1309.0903; R905.2.1 restated, R905.2.8.5 deleted by 1309.0905)

- **R903.2.1.** Flash every wall-roof intersection, slope change and roof opening. A kickout
  ≥ 2½" long goes wherever an eave meets a sidewall. Metal flashing is ≥ 0.019" (26 ga
  galvanized). Planned: `code.R903_2_1_wall_roof_flashing` (P4).
- **R905.1.2 ice barrier.** Two cemented underlayment plies or a D1970 self-adhered sheet,
  from the eave to ≥ 24" inside the exterior wall line. From 8:12 up it must also reach
  ≥ 36" up the slope from the eave edge. Detached unconditioned accessory buildings are
  exempt. Planned: `code.R905_1_2_ice_barrier` (both clauses, P3).
- **R905.2.2 slope.** Shingles only at 2:12 and steeper; 2:12 to under 4:12 takes double
  underlayment. Planned: `code.R905_2_2_shingle_slope`.
- **R905.2.4 / .4.1.** ASTM D3462 shingles, wind-classed by ASTM D7158 (or D3161) against
  Table R905.2.4.1 for V_ult, and labelled. Planned: `code.R905_2_4_shingle_wind_class`.
- **R905.2.5 / .6.** Corrosion-resistant nails: 12 ga (0.105") shank, 3/8" head, ASTM F1667.
  Each goes ≥ 3/4" into the deck, or through a thinner deck. Use the maker's count, never
  under 4 per strip shingle. Planned: `code.R905_2_5_shingle_fasteners`.
- **R905.2.8.1–.4 flashing.** Base and cap metal ≥ 0.019". An open metal valley lining is
  ≥ 24" wide, of a Table R905.2.8.2 metal. Sidewall base flashing is ≥ 4" high by ≥ 4" wide,
  with its vertical leg under the siding. **Front-wall (apron), stack and chimney flashing go
  by the shingle maker's printed instructions (R905.2.8.4); no dimension in the code** (open
  read 8). Drip edge (R905.2.8.5) is deleted in MN, so it is a house standard. Planned:
  `code.R905_2_8_2_valley_lining` (P4).

## Radon — Minn. R. 1303.2400–.2402

- **Scope (.2400).** Every new one-family dwelling with a basement slab on earth.
- **Materials (.2401).** Gas-permeable layer: ≥ 4" clean aggregate passing 2", retained on
  1/4" (or sand with matting, or an engineered system). Membrane: ≥ 6-mil poly or 3-mil
  cross-laminated. Vent pipe: 3" or 4" ABS/PVC.
- **System (.2402).**
  - Subp. 2: membrane over the whole floor, laps and patches ≥ 12".
  - Subp. 3: a tee with ≥ 10 ft of perforated pipe, or tied to the interior tile.
  - Subp. 4: joints and penetrations sealed; a gasketed sump may be the collection point,
    with a backflow preventer on its discharge.
  - Subp. 5: the vent ends ≥ 12" above the roof and ≥ 10 ft from openings into conditioned
    space. It is R-4 in unconditioned space only, keeps a 24" x 3 ft fan space, and is
    labelled per storey.
  - Subp. 6: the fan box sits outside conditioned space and the basement (the attic).

  Planned: the derived termination (decision 37, P3).

## Sources

- UpCodes, Minnesota Residential Code 2020 (2018 IRC as adopted), chapters 3, 4, 7, 8, 9:
  https://up.codes/viewer/minnesota/irc-2018/chapter/9/roof-assemblies (and /3/building-planning,
  /4/foundations, /7/wall-covering, /8/roof-ceiling-construction), read 2026-12-17.
- revisor.mn.gov/rules/1309.0010, .0301, .0305, .0310, .0311, .0404, .0406, .0702, .0703,
  .0903, .0905; /1303.2400, .2401, .2402 (read 2026-12-17).
