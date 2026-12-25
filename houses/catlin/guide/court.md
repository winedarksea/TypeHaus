# The court (sunken garden, porch, balcony)

House facts that must stay true. Reasons and rejected options: `DESIGN-LOG.md`, same section titles.

## Naming

**Court naming (2026-11-04).** The freestanding structure south of the house is the **court**
(building `court`, tag prefix `SG` for every element of it). Its three levels are the **sunken
garden** (`court-low`), the **porch** (`court-main`) and the **balcony** (`court-upper`); a tag
naming a space uses `SUNKEN` / `PORCH` / `BALCONY`, spelled out: doors `D-B-SUNKEN`,
`D-M-PORCH`, `D-S-BALCONY`; floors `FS-SG-PORCH`, `FS-SG-BALCONY`; guards `RL-SG-PORCH`,
`RL-SG-BALCONY`. "Deck" is a floor build-up or decking product, never a space; "patio" is
only the retired east side patio. Old tags: `D-B-PATIO`, `D-M-BALC`, `D-S-DECK-E`,
`FS-SG-DECK`, `*-BALC-HYD`, `CN-[MB]-HD-BALC-*` (now `-PORCH-`), `*-LIV-BALC`, `*-STUDY-DECK`.

## Sunken garden court

- **The court's way out is a ladder over W-SG-E2 onto the terrace (2026-12-13, `plan/court_ladder.py`,
  `notes/court_escape_ladder.md`).** D-B-SUNKEN opens 75" below grade into a walled court, so
  `code.R310_1_storey_egress` follows the door to a route (`checks/.../egress_route.py`):
  `LAD-SG-ESCAPE` (Tri-Arc WLA6SS, 9 rungs at 12", 18" wide, `exit="top"`) on E2's court face at
  y -12'-6", over the wall top onto `PB-TER-E`'s ground, which ends the route as a yard
  (decision #158). The terrace is crossed only to escape and takes no guard
  (`params/raised_garden.py`). No gate, no hatch: `RL-SG-PORCH` is whole (uids 31R1ETB0WV, the
  gate's, and the hatch's 3K6XQFVY2T/6C1Y6393XW/X035EWSVB9 are spent). Move the ladder out of the
  terrace's 0.6 m reach and the check FAILs; north of the E1/E2 joint, BF3 blocks the climb-over
  though no check sees it. Climbing holds alone do not meet R310.3.2.1's 12" rung rule.

- **Every interior face of the court is washed white, and that is a daylighting device.** An
  untinted white mineral silicate wash (`silicate-wash-white` in `library/materials/`, LRV 90)
  on: the five court walls' **court face**, full height (`SUNKEN_GARDEN_WALL` layer 0); all six
  12" cast columns, full round; and — as `silicate-wash-white-block` — the **outboard (yard)
  face** of the three raised-garden perimeter legs, banded to the exposed 3'-4". Bare grey
  concrete reflects ~23-35%, so the court absorbed most of the daylight it was supposed to
  deliver to the basement's south glazing. **Nothing in the engine grades any of this** — no check
  reads reflectance, albedo, LRV or SRI — so a 0-FAIL report says nothing about whether it works
  (→ DESIGN-LOG.md, "Sunken garden court").
- **Deliberately NOT washed**, and each for a reason: `W-B-BRICK` (a colour accent wall, see
  below), `SL-SG-FLOOR` and the porch stair treads (a mineral coating on a walked surface wears,
  and it is a slip question), the court wall **tops** (`W-SG-E1`'s is a walked threshold, same
  reason), and the two raised-garden **balcony returns** (they face no lawn — layer 0 on them
  lands in the terrace fill).
- **The silane is GONE on every washed surface and must not come back.** `SUNKEN_GARDEN_COLUMN_12`
  used to specify "silane/siloxane repellent at 28 days, re-applied ~10-yearly". A silane makes
  concrete hydrophobic and non-absorbent — the one condition a potassium silicate cannot bond to.
  They are alternatives, never a stack; the wash is itself vapour-open weather protection, and the
  10-year recoat obligation went with the silane.
- **The wash layer's side is held by ONE thing: the closed walk through `W-SG-ARCH`.** The
  `N-SG-*` component resolves to outward sign **-1.0** only because `W-SG-ARCH` supplies the
  N-SG-MW/N-SG-ME leg. It is a concrete `Beam`, not a wall, since 2026-09-16:
  `resolve/orientation` counts a cast beam between two wall nodes as a loop edge
  (`assembly_material.is_cast_beam`). Delete it, retype it to wood, or rename either node, and the
  sign falls to +1 and the wash moves to the outboard, buried face of all five walls — **silently,
  at 0 FAIL**. `test_masonry_finish.py::test_court_wash_faces_the_court` is the guard.
- **The POUR DOES NOT MOVE, and `alignment` is what holds it.** The wash is a coating and takes
  no depth (`resolve/coatings.py`), so only the five court walls carry an offset:
  `_COURT_AXIS_SHIFT`, half the 5/16" dimpleboard outboard. Without it the concrete slides off the
  grid, which broke `SP-SG-W1-CD-SPA` (a FAIL) and, at 0 FAIL, the corner columns' flush faces and
  the raised garden's closure. **If the board thickness changes, the offset changes with it.**
- **The court walls' outboard face is DIMPLEBOARD, not membrane + composite (2026-09-16).** A
  plain 5/16" DELTA-MS-class sheet (`dimple-board`, library material): full height on
  W-SG-W2/E2/S (`SUNKEN_GARDEN_WALL_DRAINED`), below grade only on W-SG-W1/E1
  (`SUNKEN_GARDEN_WALL`, `extent` top at GRADE in `slot="retained-face"`, so the exposed face
  above the yard is bare concrete and ED-M-HP2-DISC / ED-M-STAIR-LT stay on it). Both walls are
  exterior on both faces, the steel is galvanized, and `engineering/retaining_wall` reads only
  the DRAINAGE layer, so the 60-mil membrane was dropped. Keep the slot: an unslotted band still
  occupies its row full height.
- **`W-SG-ARCH` is a concrete `Beam` (`GRADE_BEAMS`), not a `FoundationWall`, so plans and the UI
  draw it as a hidden grade beam instead of a cut wall.** Uid, tag and the item id
  `retaining_system/W-SG-ARCH` are unchanged; `retaining_system` reads its section from `size` and
  its axis from the resolved solid. It keeps `SUNKEN_GARDEN_GRADE_BEAM_12` (no wash: nothing of it
  shows) and bills in `prices.toml` `[concrete] "beam:SUNKEN_GARDEN_GRADE_BEAM_12"` at the court
  walls' rate. `size` keeps a decimal point (`12.0x12`) so `cross_section` reads actual
  dimensions. `W-SG-BRKBM` stays a wall because a `Beam` has no layers for its XPS break.
- **FT-SG-W2/E2's #4 longitudinals are spliced across both of their joints** (into W1/E1 and
  FT-SG-S; `BarSpec.continues_into`, 2026-10-11). The joint is graded cracked at 0.571, like
  the run, not as plain concrete at 0.208. Do not take the splices out on the strength of
  "one pour": restraint cracking is exactly the case they are for.
- **W-SG-W1/W2 and E1/E2 are one pour each but stay two elements.** The halves differ in
  `lateral_support`, `unbalanced_fill`, reinforcement, `base_restraint_ref` and how far the
  dimpleboard runs, and nothing in the schema varies those along one wall. Merging would
  mis-state the engineering (a false fill on the braced half, an inflated court FS). The layout
  lines already chain each side as one run on the drawings. **Nor can the court go prescriptive
  by treating it as a basement:** with W2/E2/S relabelled `top_and_bottom`, Table R404.1.2(8)
  passes them easily (#5 @ 10" vs #6 @ 38" required), but nothing braces their TOPS — the porch
  beams brace W1/E1 only, and ARCH, BRKBM and the corners act at the base and ends — so R404.4
  governs. Prescriptive would need new top struts across the open court.
- **A wall's faces are NOT `axis ± thickness_m/2` any more.** That shorthand is only right while
  every layer bears and the stack straddles the node line. On a washed wall `thickness_m` is
  12 1/8" while the pour is 12" exactly where it always was. Read the STRUCTURE layer's polygon
  (`_pour_faces` in `test_catlin_outdoor_structures.py`). For the same reason a `FootingBedding`'s
  band is now centred on STRUCTURE layers only (`resolve/envelope.py`): a levelling pad is placed
  by what bears on it, and the wash had been dragging it 1/16" off the block.
- **Band the raised-garden wash off `LayerDatum.WALL_BASE`, NEVER `GRADE`.** `GRADE` resolves to
  `plan.project.site.grade` — the single global site grade at **-2'-10"** — and the yard this wall
  actually stands in is **-3'-4"**, so a GRADE band sits 6" too high. `WALL_BASE + 8"` is exact.
  This is the "grade cannot see a terrace" problem; a later reader will want to "simplify" it.
- **The SRW block is the weakest substrate in the scope and wants a test panel before 245 SF.**
  Dry-cast integrally-coloured units are far less absorbent than cast-in-place and frequently
  carry an **integral water repellent**. Beecko-SOL (silica-sol modified) is the answer, the open
  dry-stacked joints will take it unevenly, and efflorescence out of the backfill can lift or
  stain it. The manufacturers' own instructions require the trial.
- **The wash takes no depth; the viewer draws it as a skin.** A coating's resolved ring sits on
  its host face, served as a ~0.5 mm skin (`COATING_SKIN_M`), and `WALL_COATING_POLYGON_OFFSET` in
  `ui/src/three/materials.ts` wins the depth test. `_WASH_FILM` (1/8") is the authored film the
  legend quotes; changing it moves nothing.
- **The wash has a procedural texture, like the metal skins and the masonry do.**
  `createMineralWashMaterial` builds one shared 4-ft-module tile of low-frequency mottle with a
  matching roughness map, world-scaled by `applyMineralWashUv` so a 10' court wall and a 20 SF
  fireplace panel show the same cloud at the same size. It is declared by `Material.finish ==
  "silicate-wash"`, checked BEFORE the masonry branch (the fireplace's wash sits on a brick wall
  and is not masonry). The SRW legs take the other path: `silicate-wash-block` →
  `SILICATE_WASH_BLOCK_STYLE`, a `CMU_STYLE` clone on the 18"×6" SRW module, because there the
  dry-stacked unit really does telegraph. Both carry the depth offset; no other masonry style
  does, and none should — pushing a real wythe toward the camera would let it win against things
  legitimately in front of it.
- **No new `notes/` entry, deliberately.** `notes/` holds hand-worked **oracles** for
  calculations, and there is no calculation here — no check reads reflectance — so a note would
  name no oracle and the lint would have nothing to bind. Do not add one.
- **The court is one surface, one riser.** `SPEC.court_step_down_in = 0`; `SL-SG-FLOOR` is
  flush with the basement floor plane and the 442 sf court reads as one floor. The only step
  is the 7 1/4" riser at `D-B-SUNKEN`. `SL-SG-STOOP` is retired — never reuse uid `SGS503AAAA`.
  `code.R311_3_exterior_landing` reads "D-B-SUNKEN lands on SL-SG-FLOOR, 7.3" below threshold".
- **Do not lower the court below the flush plane** — 7 1/4" is the legal ceiling, not a
  preference: R311.3.2 caps a non-required, inward-swinging door's riser at 7 3/4"
  (`_MAX_NONREQUIRED_STEP_DOWN`), and any lower step needs its own landing (→ DESIGN-LOG.md,
  "Sunken garden court").
- Ponding over the court is ~267 cf (7 1/4" over 442 sf) against ~158 cf of 100-yr/24-hr
  rain (~1.7x); the volumes scale with the court's area, **the 1.7x ratio does not**. Cite the
  ratio, not the volumes, unless the volumes are what is being asked for. The governing case
  is **snowmelt over a frozen field**, and `drainage.soakaway_storage` grades it: 170 cf of
  course voids (425 sf) + 102 cf of 48 h infiltration (presumed HSG D) = 272 cf against 222 cf of melt
  off 278 sf (`notes/court_soakaway_storage.md`). Go to an 18" course only if the credit fails.
- **`W-SG-ARCH` is a 12" x 12" plain strut in the FOOTING plane (2026-10-10, owner;
  free body §8b).** Its top is the court top and footing top (-109 7/16"), and its depth IS the
  footing thickness, so it is no longer a residue of some other surface. It is cast in
  **placement 1 with the footings**, which closes the loop before a wall is even formed. Strut
  d/c is **0.512** (φPn 79,734 vs Pu 40,804, λ 0.684); sliding FS 1.735 is unchanged, because
  the loop edge did not move. The rim is cut off it by `FO-SG-STRUT` (net rim ∩ strut = 0 sf).
  **Never reuse `FO-SG-ARCH`'s uid** — that void retired with the stoop. It has no steel and
  needs none (D9: pure compression). It was 12" x 17 1/2" and hung 9" below the footings
  until 2026-10-10; §8's three-reason block records why that section was held then.
  `W-SG-BRKBM` carries no court load — it is the veneer's thermal foundation only.
  **It stays plain on `EXPOSED_MIX`'s macro fibre** (owner, free body §8c): ACI 318-19
  §14.1.3(a) (continuously soil-supported), a crack closes under the loop's compression,
  and the winter E-W tension rides W-SG-S's horizontals (0.304) with nothing from the strut.
  It needs bar only if it becomes a tie, loses its bed, or is asked to bend.
- **Backfill is a stage of the structure (`AN-SG-BACKFILL`, free body §13, §15e).** W2, S and
  E2 go up together in 8" lifts in turn, no one more than four lifts (2'-8") above another; the
  engine grades 3'-0" (`preferences.toml` `retaining_backfill_step_ft`, 2026-11-24): worst FS **1.787**,
  crediting W1/E1's concrete (H/2 read 1.584; one lift past the rule 1.683). W1/E1 stand empty
  until the porch braces them (IRC R404.1.7). One side empty with two full is 1.32, the loop
  alone at the rule 1.53. `test_retaining_court` holds the numbers.
- **FT-SG-S's heel is 6" longer, with a `#5 @ 9"` top-x (2026-11-24, free body §15n,
  `sunken_garden.south_heel_extension_in`):** it is what keeps the backfill rule comfortable when
  the crew slips, and lifts every sliding row (dry 2.026, perched 1.644 governs, flooded 1.791).
  At `#5 @ 12"` the 130 pcf heel goes OVER (1.10). The heel runs under the apron pad's inner
  half, which halves the pad's surcharge on W-SG-S (27.52 plf).
- **`W-SG-W1`+`W2` are ONE pour, and so are `E1`+`E2`** — one 12" section, one form height,
  placement 2. They are two elements because the restraint condition changes at `N-SG-MW` /
  `N-SG-ME`: braced top-and-bottom north, R404.4 base-restrained south. **The steel does not
  change (2026-11-24, free body §15n):** W1/E1 take `_RET_STEM_STEEL`, #5 @ 10" hooked into the
  footing mat and #4 @ 16" each face. The old `#6 @ 38"` started 3" above the base, so nothing
  crossed the joint `column_support`'s cantilever row credited (now 0.218); the stem
  horizontals also took the winter side-run row 0.998 → 0.272.
- **One footing type in the court, `COURT_FOOTING_12`** (was `RETAINING_FOOTING_96` +
  `PORCH_FOOTING_84`). Identical stacks — 12" of EXPOSED_MIX — split on a width an Assembly
  does not carry, and the porch card declared **13"** where every strip is built at 12". The
  merge removed the lie and a row off the S-100 FOUNDATION SCHEDULE.
- **The court's four 12" cast rounds (the balcony corners) are `SUNKEN_GARDEN_COLUMN_12`**,
  which names `concrete=EXPOSED_MIX` (corner φM_n 24,700 lb-ft, notes/balcony_moment_columns.md
  §4). The two porch centre columns that also used it retired on 2026-09-22.
- **One excavation plane, strut included**: `FB-SG-ARCH`'s undercut derives to 42", the
  footings' own, so all six beds bottom on `_SG_WALL_BED_BOTTOM` with the drywell's top and
  the strut bottoms with the footings.
- **Three placements, not four**, and the order is on the drawing (`AN-SG-PLACEMENTS`):
  footings + the `W-SG-ARCH` strut in one placement (the loop closes here); then all five
  walls + `W-SG-BRKBM` at one form height (house basement wall poured, cured and surveyed
  FIRST — every break blockout is set against it); then the rim slab with the four corner columns. `AN-SG-MIX` permits EXPOSED_MIX for the
  whole court so it comes off one ticket — **do not retype PIER_BASE_12**, it is shared with
  the north entry. `AN-SG-COLDWEATHER` puts a hard 1 November milestone on placement 3.
- **`_veneer_beam_bottom` stays held** at -120 3/16", not flush with the slab underside.
  Since 2026-10-10 the reason is **bearing**: that bottom is what puts the beam's ends inside
  `FT-SG-W1`/`E1`'s toes and makes it an 11'-0" span (veneer note §6j). Raise it to the slab
  underside and the beam sits on a 7" lip, the span is 17'-0" again, and the torsion cage
  comes back. (Until 2026-09-22 the reason was Table 9.3.1.1's L/16; until 2026-10-10 it was
  the ℓ/600 row at 17'-0".)
- `FT-B-S2`/`S3` cover below `SL-SG-FLOOR` is 8".
- `plan/site.py`'s two garden spot elevations are -9'-1 7/16"; they are a structural input,
  not drafting annotation — `engineering/ground.wind_ground_ft` takes the lowest
  ground within 30 ft and these two set it (h 22.7', q_h 18.6 psf, wind base moment 1,385 lb-ft; the
  2,502 lb-ft guard case still governs). Move them only alongside
  `notes/balcony_moment_columns.md` and `test_pier_calcs`'s schedule.
- `space_summary`'s interior-hole filter is an area-overlap test, not a single
  representative-point containment check — a floor spanning two bays (as `W-SG-ARCH` splits
  this court) needs both bays counted.
- **All five court walls top out on the porch datum. One form height.** `SPEC.
  retaining_top_ft` is `porch_top_ft` since 2026-09-10, not `(site_grade_in + 36)/12` — the
  36" was recorded as a MAXIMUM when the owner's call was a band (around 36" out of the
  yard, up to about 48", because the wall may be read as a guard). The exposure is a RESULT
  now: `RETAINING_EXPOSURE_ABOVE_LOCAL_GRADE_IN` is 40" against the -3'-4" yard
  `plan/site.py` authors, pinned by `test_retaining_court`. Keep the terrace name separate
  from the porch-floor name so a future divergence is a one-line change.
  - It doubles as `params/raised_garden.py`'s `RETAINING_WALL_TOP_FT` apron TOP, with
    BASE = TOP - drop_ft — moving one moves both. **`drop_ft` is 4'-0" now, six whole 8"
    Allan Block AB courses**, which buries the apron's base course 8" in the authored yard; at 3'-0" off
    the new top it would have stood 4" in the air, the same negative embedment as before
    arrived at the other way. Nothing grades a freestanding wall's base against the ground
    plane, so a wrong constant here goes to 0 FAIL (→ DESIGN-LOG.md, "Sunken garden court").
  - **The apron's `unbalanced_fill` is the DIFFERENTIAL (3'-4"), never `drop_ft`.** It
    tracks `RETAINING_EXPOSURE_ABOVE_LOCAL_GRADE_IN`: the terrace stands that far above the
    yard and below the yard both faces are in the same ground. Writing the 4'-0" run there
    hits IRC R404.1.1's 48" threshold exactly and sends five segmental landscape walls into
    an R404.4 cantilever analysis they have no footing for — five UNKNOWNs, and the wrong
    model of the wall. It is the differential at THAT leg: the two balcony returns face the
    north bench (−3'-0"/−3'-1"), so they author 36"/37", not 40". Fill that overtops the wall
    makes the record INCOMPLETE (`notes/raised_garden_srw.md` §4).
  - **The unit is Allan Block AB Stones, 12° setback, on 12" of AB wall rock (owner,
    2026-09-21), and all five `tiered_retaining/W-RG-*` pass**: sliding 1.54 / 1.81,
    overturning 2.02 at both ends of the soil band (`notes/raised_garden_srw.md` §3b). AB
    Classic (6°) was OVER at 1.38 / 1.44. Same 8×12×18, 75 lb unit — only the setback moved.
    **Loose-end sliding is 2.5% clear and rests on the rock at AB's 36°** (1.47 at 34°, 1.30
    with none): specify AB's clean wall rock, not generic crushed stone. The 12° lean puts
    the top course 10" back toward the court; the model draws it plumb.
- `W-SG-W1`/`E1` bottom on `_wall_bottom` like every other wall. IRC Table R404.1.2(8)'s 10'-0" row still passes at 9'-1 7/16".
- `FO-SG-TOE-N-W`/`-N-E` void the rim over them, as `W`/`E`/`S` do over the other three toes.
  `FO-SG-TOE-W`/`-E` are cut to `_y_ax_mid`. **The invariant to hold**: the net rim polygon's
  intersection with every `FT-SG-*` footprint must be 0.000 sf — `structural.concrete_
  interference` only grades ISOLATED pours and will not catch a re-lap.
- **No drywell (2026-09-22).** `DRW-SG-MAIN` and `FD-SG-LEAD-W`/`-E` are retired (uids
  SGDR01AAAA, SGFD03AAAA, SGFD04AAAA spent). The court's soakaway is a 12" flood course of
  the same #57 under the drained 42" of `FB-SG-W2`/`E2`/`S`/`ARCH`
  (`FootingBedding.soakaway_depth`); `z0_m` stays the drained bottom frost reads and the
  course is never frost section. W1/E1 stay 42"-only and hand their water to W2/E2 through
  the stone (`FootingBedding.discharge_ref`) — one body of six beds, flood water ~10' off the
  basement. **No court bed runs a pipe (2026-09-23)**: the open-graded stone is the drain, and
  `structural.frost_depth` reads the ASCE 32 "well-drained" half off that continuity
  (`drainage_evidence`), so a bed that loses it loses its frost credit.
- **The dig has two planes:** drained sections all bottom at `_SG_WALL_BED_BOTTOM`
  (-13'-7 7/16" = `SOAKAWAY_TOP`), the four soakaway beds at `_SG_SOAKAWAY_BOTTOM`
  (-14'-7 7/16"); the step is at y = -11'-0". `FB-SG-ARCH` is 36" wide so `AD-SG-COURT`'s
  riser drops into the 12" strip north of the beam.
- **Relief is at `FB-SG-W1`, -127 7/16" (2026-09-23).** `FD-SG-OVERFLOW` is a short level
  trench on W1's west heel (x 7'-0") across the closure joint into FB-B-S1's bedding; the
  centre-line trench and its grade-beam sleeve are retired. **It is NOT one invert**: court and
  pit share overflow through the house footing tile (bed floor -124 7/16", pit inlet -123
  7/16"), so `SM-B-RADON` relieves at its inlet and the tile surcharges 3-4" first. That lip is
  36" inside the drained section — the frost section floods before relief;
  `drainage.soakaway_storage` says so as an UNKNOWN, **accepted by the owner (2026-09-26)**:
  storage passes on volume, and a dedicated pit-to-court pipe is the one-invert fix if it is
  ever wanted.
- **`SM-B-RADON` is in the NW corner at (2'-2 1/2", 33'-9 1/2") (2026-11-05)**, ~1/2" off the
  25" FT-B-W1 and FT-B-N4 and outside both pours. `mep.pit_footing_clearance` is an INTEGRITY clash (the pit
  may not cut footing concrete), not UPC 314.1's trench line. The pit voids `SL-B-FLOOR` and
  the W1/N4 tile runs into it (subp. 4.E). Both lines rise out of its lid:
  `PR-B-RADON-LEG` to the radon riser's foot, and `PR-B-SUMP-DISCH` at x=2'-8 5/16" (between
  DU-ERV-EA's and DU-ERV-OA's risers), north through W-B-N4 in `SP-B-N4-SUMP` 1'-2" above
  grade, west along the foundation face into `TR-RF-LEADER-W`'s extension riser.
  `CO-B-SEWER` moved to (3'-6", 34'-0") with the main drain's jog, out of the pit's way.
  `RG-W-BASIN` also takes pumped water (a `rain_garden_capacity` UNKNOWN); the pump's
  `check_valve`/`freeze_relief` are graded by `drainage.pump_discharge`.
- `Dowel` z is derived off the shared 8" footing-to-footing joint face (mid-way through it);
  the foam block matches that 8". **Nothing in the engine grades a `Dowel` against the two
  footings it names** — check both footing tops/bottoms by hand after any elevation change.
- **The court is 26'-0" x 17'-0" clear (19'-0" until 2026-09-22) and there is a structural floor at 22'-6 3/8".**
  Shortening it removes base friction from the capacity and **nothing** from the demand: the
  E-W thrusts cancel identically, so the resultant is the south wall's alone and the south
  wall is the court's WIDTH. Court length is not the cheap lever it looks like — about $700
  to $1,300 a foot, against ~0.07 of system FS per foot, and **3'-5"** of it is left.
  **Re-derive that floor, never quote it**: it is `run = 56,210 x 1.50 / F` with
  `run = 2(L - 9.6667) + 18` (free body §12), so it moves with the strip width, the apron's
  surcharge and the court's width. It was 22'-10" before FT-SG-S's toe grew (§12a), 24'-6"
  at the 19'-0" court, 23'-3" at 8'-0", and 23'-11" before the surcharge (2026-09-20).
- Current stem/toe state: system FS **1.735** (d/c 0.865), stem flexure **0.866** (governs, by 0.001), toe
  flexure **0.72** on W2/E2 and **0.74** on S (§12a), heel flexure **0.81** / **0.83** and heel
  shear **0.58** / **0.68** (W2, E2 / S, at 130 pcf soil), stem length **9.1198'**. **The raised-garden
  apron's bearing is in every one of those** (2026-09-20, `engineering/tier_surcharge.py`,
  free body §4c): +69 plf of thrust per wall, NET of the soil the block displaces — taken
  gross the loop read **1.46 and did not clear** at the 19'-0" court, so netting is a
  load-bearing argument.
  **The stem is `#5 @ 10"` since 2026-11-02** (owner took §6's margin; free body §6c, −266 lb
  HDG #5). Two-way plate action would allow `#5 @ 18"` and is NOT adopted (`plans/TODO.md`).
  **It is `#5`, not `#6 @ 10"` (2026-09-17)**:
  the vertical runs continuous on a 90° foot on the footing mat, 7.875" is available, and
  ACI 318-19 §25.4.3.1(a) ldh is 9.35" for a #6, 7.11" for a #5 (free body §6b).
- **FT-SG-S is 8'-10": a 4'-4" toe with a `#5 @ 9"` bottom-x mat (2026-09-22,
  `SPEC.south_toe_extension_in`, free body §12a) and a 3'-6" heel with a `#5 @ 9"` top-x
  (2026-11-24, §15n)**: the toe squares the planted field to 11'-0" (121 sf) and paves the
  strip W-SG-S shades; at `#5 @ 12"` the toe read 0.98. Its closure board needs none of this: `TB-SG-*` sit on W1/E1 only.
- **FT-SG-S owns the two south corners (2026-10-10, free body §12b).** It runs out to out of
  the side strips, 25'-0", and `FT-SG-W2`/`E2` stop on its toe line (`_EXTENSIONS`, derived
  from the strips' reach). Before that, each corner square had no footing, and the toe overlap
  was billed twice. Its E-W steel is the side strips' transverse mat carried round the corner:
  **`bottom-y` #5 @ 12" straight, out to out, and `top-y` #5 @ 12" with `zone` 6'-6" at each
  end, over the heels only** (`BarSpec.zone` on a mat role, 2026-10-11). There is no top
  layer across the middle: nothing puts top tension there, and the court's E-W tension rides
  W-SG-S's horizontals (§11m.2). Do not "complete" it to wall to wall; that was 134 lb of
  nothing.
- **The other four court strips are 7'-0" x 1'-0" CENTRED on the wall axis, zero offset, with a
  `#5 @ 12"` mat (2026-09-10).** They were 96" with a 6" court-side offset for one revision
  and the 96" was a fossil: §3 widened the strip because the resultant fell outside the
  kern, which was true at `H` 11.3698' and is not at 10.1198' (e 0.800' against a kern of
  1.167', a 31% margin). **The outboard edge does not move either way** — 96/24 − 6/12 and
  84/24 are both 3.5' — which is what `params/raised_garden.py`'s 3'-0" apron clear needs.
  The whole 12" comes off the TOE, so the planted field GREW 147 → 160 sf as the court got
  shorter. **Never cut the heel**: a foot of toe costs 0.05 of system FS, a foot of heel
  0.21, for the same yard of concrete.
- **The mat and the width are one decision.** Narrowing removed 22% of the toe moment, which
  is what lets `#5 @ 12"` read 0.70 where it read 0.90 at 8'-0". `#4 @ 12"` is NOT the next
  step down: it fails flexure and falls under ACI 318-19 §7.6.1.1's `0.0018 Ag = 0.259`.
  FT-SG-W1/E1 keep the mat they gained — their 3'-0" plain HEEL is Mu 8,303 against a plain
  12" strip's 3,536, **d/c 2.35**, and nothing in the engine grades a footing's own flexure
  except on the retaining set. Rebar 4,828 → 3,515 lb; the ratio 31.6 → 23.8 lb/cy, and
  **that sag is a bar-size cut, not a hidden row** (a bar size removes steel and no
  concrete). `SPEC.footing_width_in` is the one width and `_RETAINING_FOOTING_WIDTH_IN`
  reads it — there is no second 84 meaning something else.
- **THE CLOSURE BOARD IS THE JOINT, AND THE JOINT IS THE FOOTING.** `foam_length` reads
  `_RETAINING_FOOTING_WIDTH_IN` and the block is centred on the FOOTING, not the wall axis.
  The two coincide at a zero offset; they did not while the strips carried a 6" inboard
  offset, when a board on the axis hung 6" past one end and left 6" of bare
  footing-to-footing concrete at the other. Keep the expression, not the coincidence.
- **TWO thermal-break products and THREE thicknesses, and every one is stated in the model
  (basis 7, 2026-09-22; free body §11j).** The COURT's boards are ASTM C578 Type X XPS at
  15 psi (`THERMAL_BREAK_PSI`): `THERMAL_BREAK_IN` 2.5" on the four closure boards,
  `VENEER_BEAM_BREAK_IN` 2" on the beam's. The HOUSE SLAB's perimeter break is a second
  product — **FOAMULAR NGX 1000, Type V, 100 psi, E 3,700 published, 1.5"** (basis 8, §11k;
  1000 is not made 1") — carried on `SlabThermalBreak` itself
  (`params/foundations.SLAB_EDGE_BREAK`, spelled out again in `plan/storeys/basement.py`
  because an editable file cannot import `params/`). The garage slab's edge carries no court
  thrust and keeps its 1" FOAMULAR 400 (`GARAGE_SLAB_EDGE_BREAK`). No Type X sheet publishes E: the
  court boards' 525 psi is an ESTIMATE (`modulus_estimated`) and every record carries a
  sensitivity note on it.
- **NO BOARD IS A FORM FACE (`IsolationBoard.formed_and_stripped`), and that is what opened
  the draft permit print.** Each court face is cast against a greased, pull-rodded blockout
  of the board's thickness, stripped, and the board set into the slot afterwards. What that
  removes is the pour lock-in — 54,105 lb, of which the veneer beam's board alone was
  **41,162 (76%)**; the beam's board is a `Layer` and names no product or sequence of its
  own, so it INHERITS both from the authored boards on its loop. `thermal_break_transfer`
  grades all five items OK through the house's lateral path in `SL-B-FLOOR`. Since basis 9
  (§11l) every board carries 1/2" of closed-cell EPDM sponge (`CompliantLayer`, D1056, 3.5 psi
  MAX at 25%; the beam's layer inherits it) and is graded AT that cap: T 28,807 lb, stems'
  floor line 0.786 governing, slab-edge 1/3 rule 0.469, global sliding 0.348 — and no row moves
  across the estimated E band. The spec must stay <= 3.5 psi (a 5 psi 2A1 puts the floor line
  at 1.12). Deepening W-SG-BRKBM into a soil key was weighed and rejected (§11l: soil ~8x softer
  than the boards at 0.05", its wedge is the house's own bearing soil).
  The five `preferences.toml` suppressions are deleted.
  **§11m (2026-09-23) grades what basis 9 took rigid or left out**, on every item: `FT-B-S1..S4`
  as a PLAIN beam in plan on the slab break's bed (flexure 0.547, shear 0.207, the break's PEAK
  stress on the 1/3 rule 0.680 — governing on the footing and beam items; no strut bears, and the x = 18'
  line is no strut while `D-B-GYM` gaps it), and the court's WINTER contraction (0.571 on the
  6 #4 of `FT-SG-W1`/`E1`). **No bar crosses the W1|W2 or E1|E2 element joint** (each element's
  bars stop at its own end cover): it holds as one pour, 0.208 plain; a construction joint
  there needs bars lapped through. Uncapped, the peak row reads 1.384 — the cap carries it too.
  - The statement is a FIELD SEQUENCE the model cannot enforce: `AN-SG-BLOCKOUTS` is the
    drawing's copy, `tasks.toml` sets the boards on the WALLS visit's `boards` checkpoint
    (not the footings' forms), and `inspections.toml`'s owner hold
    `break_blockouts_stripped` is the walk. Drop the flag and the edge goes 1.553 even on
    FOAMULAR 400; leave the flag and drop the slab edge's stated grade and it reads
    **1.966** at the C578 Type X floor. Neither decision closes the item alone.
  - The slab-edge board's own sheet holds a DEAD load to 1/3 of its rating, and since basis 8
    that rule is a **graded row** (FOAMULAR 400 read 2.21; 1000 reads 0.885). The old
    creep-relieves-an-imposed-deformation exemption is retired. Uncapped it went over at ~x1.2
    of the ESTIMATED E; capped (basis 9) it is 0.469 flat, and FOAMULAR 400 would read 1.173.
  - The unstated-grade fallback is a conservative FLOOR, never an open input: an ungraded row
    can never read OVER, which is how the 4.14 stayed visible through basis 6.
- **The break cannot go on one purchase order today** — the two closure blocks bill by VOLUME
  into concrete, the beam's board by AREA into insulation, and the slab edge bills NOTHING at
  all (`perimeter_thermal_break` never reaches `takeoff/`) — so `test_catlin_contract_m3`
  pins every site against the constants. A comment is not a guard; the retaining top's spot
  elevations proved that.
- **Nothing crosses the break (2026-09-21, basis 5).** The 24 GFRP dowels are deleted; the
  closure boards are four `IsolationBoard`s (`TB-SG-*`), so a board no longer needs bars to
  exist. Nothing holds a board and nothing needs to: since basis 7 no board is in a pour at
  all (sequencing trap 2 in `params/sunken_garden.py`).
- **Do not merge the two closure blocks.** Per end it is already one continuous board on
  one plane; two objects only because the joint is T-shaped in elevation. Widening the
  upper one buys foam standing in backfill, and destroys the property that makes it work —
  the narrow block lands flush with both faces of the 12" pour, which is what makes its slot
  a blockout the form can hold and strip.
- **`SG_VENEER_BEAM_14`'s layer order is load-bearing for a fire check.** `code.R316_4`
  reads the innermost layer as facing a room; reversed, a bare 2" of XPS fails it. The
  tuple order is now pinned as well as the faces, so a sign flip and a tuple flip cannot
  cancel into a drawing that looks right.
- **Every wall-to-house joint here needs one continuous 2.5" XPS board, house-footing-underside
  to porch-wall-top, and nothing checks that continuity** — verify by hand after any footing
  or wall-top move. Three sequencing traps are written into `params/sunken_garden.py` above
  the boards: the butt joint lands on the court floor plane (lap the upper board); no board
  has a positive tie any more (adhere/pin and brace every one); and the beam's board depends
  on the FT-B-S2/S3 toe trim, which is a HOLD POINT before the house footing pour.
- **The brick is a switch, and five other things ride on it** (variant `court-face-brick`). With
  `W-B-BRICK` come `W-SG-BRKBM`, that beam's isolation board, an engineered masonry-anchor item
  no prescriptive table reaches, the weeps, two soft joints and a slab void; on the LP default
  none of them exists. Keep both sides live: anything edited on one side of
  `OPTION.has_brick_face` gets a look on the other, and `tasks.toml` cannot branch, so the
  note's switch-back recipe lists its lines.
  - Stem blocks and footing blocks are sized by different rules and must stay that way: a
    stem block derives as `max(row_span + 8*dia, 12")` off the bar row (right for a 12" wall
    end); a footing block is `Dowel.foam_length` (default derives the old way) because it
    must span the full width of the footing-to-footing joint, not the bar row.
  - All four south strips (S1-S4) sit on one face at -4"; `_TOE_TRIMMED` is empty and
    `_SOUTH_TOE_TRIM` is superseded.
  - The beam's own isolation board (2" XPS across 4" bedding stone, at `W-SG-BRKBM`'s north
    face, -10") is a separate detail from the wall-joint boards above and is unaffected by
    them — it isolates the veneer pour from the house pour, not the wall.
  - All four footings read "8" below SL-SG-FLOOR" on the R403.3 frost branch (not the ~86"
    `sheltered_by` answer) — re-check this after any footing move, since moving a footing
    north is exactly how a frost check buys a false pass.
  - `test_the_veneer_beam_isolates_the_house_footing` pins the 84" board, full 8" depth, and
    zero plan lap against every house strip.
  - `prices.toml`'s `thermal_break` row bills the four closure boards (2.5" Type X XPS) — the
    four boards are not the same size, so check totals against SF, never against
    count. (The two footing boards went 84" → 96" → 84" on 2026-09-10, with the strips.)
  - **FLAGGED FOR THE ENGINEER, NOT TAKEN: trimming the wall beddings' surplus stone.**
    Worth $835-1,250 and the only four-figure item in the simplification pass, and the one
    that touches a load-bearing claim. It collides with the drywell top, with a 5"
    clearance the model already flags as the one to watch, and with the μ = 0.35 friction
    argument that carries the ENTIRE sliding margin (`notes/sunken_garden_court_free_body.md`
    §5 — at μ = 0.25 the court is at FS 1.16 against 1.50). Do not take it on a takeoff
    reading.
- **`W-B-BRICK` (variant `court-face-brick`) is one flat field of unglazed `brown-brick` (`#a07c5c`)**, ASTM C216 Grade SW,
  full height (plinth to top), **112.5 SF** (18'-8" x 94 7/16" = 146.9 SF gross, less
  `AO-B-BRICK-WIN` 1.94 and `AO-B-BRICK-DOOR` 32.5), one BOM row
  `BASEMENT_BRICK_VENEER:brown-brick`. The 129.2 SF this line and `prices.toml` used to claim was
  stale and is reconciled (2026-09-13); no dollar moved.
  - **It stays BARE brown ON PURPOSE, and it is the one court surface that does.** Every other
    interior face of this court is washed white; this wall is the deliberate colour accent
    against them. Do not "finish the job" by washing it.
  - **`brown-brick` is the only brick blend in the house since 2026-09-13** and carries a live
    per-material row under **two** assembly keys — this one and
    `FIREPLACE_BRICK_WYTHE:brown-brick`. The fireplace surround was `white-brick` and is now this
    blend, washed white. `[basis_notes] wall_structure`'s old "one live per-material row"
    phrasing is amended accordingly.
  Glazed brick is unsuitable here: [BIA Tech Note 13](https://www.gobrick.com/media/file/13-ceramic-glazed-brick-exterior-walls.pdf)
  says not to use it where it can saturate, and this court is a rain sump with walls.
  - **Do not delete** `glazed-green-brick`, `glazed-lapis-brick`, `glazed-gold-brick` from the
    catalog, or their `MasonryStyle`s in `ui/src/three/materials.ts` — none is referenced now, but a
    scheme revert needs both intact (the colour itself is authored on the `Material`). Their `prices.toml` rows are commented
    out, not removed, for the same reason.
  - `BROWN_BRICK_STYLE.jitterHSL = [0.008, 0.035, 0.09]` — deliberately between a glaze's
    near-zero and `BRICK_STYLE`'s `[0.02, 0.08, 0.16]`; either extreme misreads on a 129 SF
    unglazed field (→ DESIGN-LOG.md, "Sunken garden court"). Mortar is `#cfc8ba` (tan).
  - **`haus render` cannot judge this material** — its CLI emitters carry only the flat
    de-jittered `_FINISH_BASE` hex, and `--view elevation` emits east/west while this wall
    faces south. Judge jitter/albedo in the headless viewer, or compute the extremes directly:
    `new THREE.Color(base).offsetHSL(±j[0]/2, ±j[1]/2, ±j[2]/2)`.
  - The wythe is one plain full-height STRUCTURE layer — no `slot`, no `extent`. It must stay
    a STRUCTURE layer, not CLADDING, or `integrity.assembly_layers` finds none (same
    precedent as `RETAINING_BLOCK_12`). `Layer.slot` itself is still live and is exercised by
    the synthetic fixture in `packages/engine/tests/test_emitter_band_parity.py`, not by
    catlin.
  - Rate is `$19-30/SF` (scaffold-inclusive, for the full 8'-5" field) — do not reuse the old
    `$15-28/SF` no-scaffold rate.
  - `AO-B-BRICK-DOOR` reveal height is 80" (headroom is measured at the crown); `AO-B-BRICK-WIN` reveal height is 20". Neither opening is a daylight or egress
    subject; reveal overlap onto the opening is deliberate.
  - **A reveal must stay concentric with the opening it reveals** — width and position are
    not free, only height is. Edit a reveal and its opening together.
    `integrity.reveal_concentric` grades every rough opening with a wall behind it against the
    nearest door/window in that wall, at 1" tolerance; `test_catlin_contract_m3` pins both
    pairs.
  - Both arched reveals are a voussoir ring (`ui/src/three/builders/archRing.ts`), one header
    deep (3 5/8"), 3/16" proud each face. Door extrados crowns at 81 5/8", window's at
    52 5/8". **Viewer-only** — an exported `.glb` still shows a plain spandrel.
