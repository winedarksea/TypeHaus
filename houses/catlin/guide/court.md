# The court (sunken garden, porch, balcony)

House facts that must stay true. The story and the rejected options are in `DESIGN-LOG.md`; live
ratios come from `haus engineering houses/catlin --item retaining_wall/W-SG-E2` and siblings, hand
passes from `notes/sunken_garden_court_free_body.md` (§ numbers below).

## Naming

The freestanding structure south of the house is the **court** (building `court`, tag prefix `SG`).
Its levels are the **sunken garden** (`court-low`), the **porch** (`court-main`) and the **balcony**
(`court-upper`). A tag naming a space spells `SUNKEN` / `PORCH` / `BALCONY` (`D-B-SUNKEN`,
`FS-SG-PORCH`, `RL-SG-BALCONY`). "Deck" is a floor build-up or product, never a space; "patio" is
only the retired east side patio.

## Geometry that is fixed

- The court is 26' x 17' clear, with a structural floor on that length near 22'-6". Shortening it
  removes base friction and no demand (the E-W thrusts cancel, so the south wall's width sets it).
  Re-derive the floor before quoting it (free body §12).
- **One plane falls south (owner, 2026-12-26).** `SL-SG-FLOOR` falls 1/8"/ft (`sunken_garden.
  FLOOR_FALL`) from the house to the strut's north face, where it is flush with the basement floor
  datum, the strut and the grass. Top: +1 1/4" at the house (-9'-0 3/16"), +1/16" at the drain.
  The pour stays 3 1/2"; drain, strut, grass and door threshold did not move.
- The step at `D-B-SUNKEN` is **6.3"** down from the threshold (7 1/2" before); the curbs still stand 7 1/4" over the low edge, where
  water ponds (`building_science.flood_step_threshold` reads a pour falling away from a wall
  there). Do not lower the court: R311.3.2 caps a non-required inward-swinging door's riser at
  7 3/4", and any lower step needs a landing.
- **The flush footing tops beside the slab** (FT-SG-W1/E1 toes) are struck to the same plane in
  the footing pour (placement 1), never topped later, stopping at the footing boards; not drawn.
  The wall seat and everything south of the strut stay level. FL-SG-W1/E1-COVER bear on that
  concrete and on a 1 1/4" strip of the board's own offcut set on each board (not drawn or
  billed). `AN-SG-COVERS` prints both.
- **All five court walls top out on the porch datum** (`SPEC.retaining_top_ft` = `porch_top_ft`),
  one form height. The 36" exposure was a maximum band, not a target; the exposure is now a result
  (`RETAINING_EXPOSURE_ABOVE_LOCAL_GRADE_IN`), pinned by `test_retaining_court`. Keep the terrace
  name separate from the porch-floor name.
- `plan/site.py`'s two garden spot elevations (-9'-1 7/16") are a structural input: the wind height
  comes from the lowest ground within 30 ft. Move them only with `notes/balcony_moment_columns.md`
  and `test_pier_calcs`.
- `space_summary` counts both bays of a floor split by `W-SG-ARCH` (area overlap, not a point).

## Way out

- The way out is a ladder over `W-SG-E2` onto the terrace (`plan/court_ladder.py`,
  `notes/court_escape_ladder.md`): `LAD-SG-ESCAPE`, 10 rungs at 12", `exit="side_step"`
  (step off rung 9, rung 10 is the hand hold), ending on `PB-TER-E`'s ground as a yard (decision #158). `code.R310_1_storey_egress` follows it.
- The terrace takes no guard and there is no gate or hatch: `RL-SG-PORCH` is whole. (The gate's and
  hatch's uids are spent.)
- Do not move the ladder out of the terrace's 0.6 m reach (the check FAILs). The south side step is
  the clear one; `PT-SG-BF3` stands 15 1/2" past the north rail. Climbing holds alone do not meet R310.3.2.1.

## Walls and pours

- **Three court notes print, and no other `Annotation` does** (owner, 2026-12-26): `AN-SG-COVERS` and
  `AN-SG-TOP-BAR` on the basement plan, `AN-SG-LEDGER-DOWELS` on the main floor plan, each cut to what
  the crew does at the spot. The rest are records (`on_plan` unset); the reasons behind the three are in
  `notes/court_face_lp_panel.md`, `notes/rebar_layout_basis.md` (2026-12-26) and
  `notes/balcony_moment_columns.md` §21.
- **Three placements, in the order the note sets** (`AN-SG-PLACEMENTS`): footings and the
  `W-SG-ARCH` strut (the loop closes here); all five walls and `W-SG-BRKBM` at one form height, after
  the house basement wall is poured, cured and surveyed (every break blockout sets against it); the
  rim slab with the four corner columns. `AN-SG-MIX` allows `EXPOSED_MIX` for the whole court; do not
  retype `PIER_BASE_12`, the north entry shares it. `AN-SG-COLDWEATHER`: placement 3 by 1 November.
- **`W-SG-W1`+`W2` and `E1`+`E2` are each one pour but stay two elements**: restraint changes at
  `N-SG-MW`/`ME` (braced top and bottom north, R404.4 base-restrained south) and the schema cannot
  vary `lateral_support`, fill or steel along one wall. Merging would mis-state the engineering.
- **The court cannot be made prescriptive as a basement**: nothing braces the tops of W2, E2 and S
  (the porch beams brace only W1/E1). That would need new top struts across the open court.
- Stem steel: `#5 @ 10"` hooked into the footing mat on all four side halves, 8 rows of `#4` each
  face (`_RET_STEM_STEEL`). **The top row stays 6" below the wall top**: at cover it lands in the porch
  ledgers' upper anchor holes, so author it by `count`, never `spacing`
  (`structural.anchor_hole_clear_of_bars`). `#5`, not `#6`: only 7.875" of hook development is available. Two-way plate
  action would allow `#5 @ 18"`; not adopted (`plans/TODO.md`).
- `W-SG-W1`/`E1` bottom on `_wall_bottom` like every other wall; IRC Table R404.1.2(8)'s 10' row
  passes them.
- **A washed wall's faces are not `axis ± thickness_m/2`** (`thickness_m` includes the coating and
  dimpleboard). Read the STRUCTURE layer's polygon (`_pour_faces` in
  `test_catlin_outdoor_structures.py`). A `FootingBedding`'s band centres on STRUCTURE layers only.

## The grade beam and the strut

- **`W-SG-ARCH` is a plain 12" x 12" concrete `Beam`** (`GRADE_BEAMS`, `SUNKEN_GARDEN_GRADE_BEAM_12`,
  no wash) in the footing plane, cast in placement 1: its depth is the footing's. No steel needed
  (pure compression). It bills as `beam:SUNKEN_GARDEN_GRADE_BEAM_12`; `size` keeps a decimal point
  (`12.0x12`) so it reads actual dimensions. The rim is cut off it by `FO-SG-STRUT`; never reuse
  `FO-SG-ARCH`'s uid. It needs bar only if it becomes a tie, loses its bed or must bend.
- **`W-SG-BRKBM` stays a wall** (a `Beam` has no layers for its XPS break). It carries no court load;
  it is the veneer's thermal foundation. `_veneer_beam_bottom` is held at -120 3/16": that puts its
  ends inside `FT-SG-W1`/`E1`'s toes and makes it an 11' span. Raised to the slab underside it sits
  on a 7" lip, spans 17' and needs its torsion cage back (veneer note §6j).

## Footings and rim

- One footing type, `COURT_FOOTING_12`, 12" of `EXPOSED_MIX`. `SPEC.footing_width_in` is the one
  width: 7'-0" centred on the wall axis, zero offset, `#5 @ 12"` mat. **Never cut the heel** (a foot
  of heel costs four times the system FS of a foot of toe). `#4 @ 12"` fails flexure and the minimum.
  **Keep the mat on `FT-SG-W1`/`E1`**: as plain concrete the heel is d/c 2.05, and nothing grades it.
- **`FT-SG-S` is 8'-10"**: a 4'-4" toe (`SPEC.south_toe_extension_in`, `#5 @ 9"` bottom-x) and a 3'-6"
  heel (`south_heel_extension_in`, `#5 @ 9"` top-x). The toe squares the planted field and paves the
  shaded strip; the longer heel keeps the backfill rule comfortable when the crew slips (at
  `#5 @ 12"` it goes over). It runs out to out of the side strips, owns both south corners, and
  `FT-SG-W2`/`E2` stop on its toe line (`_EXTENSIONS`).
- `FT-SG-S`'s E-W steel is the side strips' transverse mat carried round: `bottom-y` out to out and
  `top-y` in 6'-6" zones over the heels only. **Do not complete the top layer** wall to wall.
- `FT-SG-W2`/`E2`'s #4 longitudinals are spliced across both joints (`BarSpec.continues_into`). Keep
  the splices: restraint cracking is the case they are for. No bar crosses the W1|W2 or E1|E2 element
  joint, so a construction joint there needs bars lapped through.
- `FO-SG-TOE-N-W`/`-N-E`, `-W`, `-E`, `-S` void the rim over the toes (`-W`/`-E` cut to
  `_y_ax_mid`). **The net rim polygon must intersect no `FT-SG-*` footprint**;
  `structural.concrete_interference` grades only isolated pours and will not catch a re-lap.
- `Dowel` z is derived off the shared 8" joint face. Nothing grades a `Dowel` against the two footings
  it names: check both elevations by hand after any change.

## Backfill and the sliding case

- **Backfill is a stage of the structure** (`AN-SG-BACKFILL`, free body §13, §15e): W2, S and E2 go up
  together in 8" lifts, no one more than four lifts (2'-8") above another; `preferences.toml`
  `retaining_backfill_step_ft = 3.0` is what is graded. W1/E1 stand empty until the porch braces them
  (IRC R404.1.7). One side empty with two full is the bad case. `test_retaining_court` holds the numbers.
- The raised-garden apron's bearing is in every retaining figure, **net of the soil the block
  displaces** (`engineering/tier_surcharge.py`, free body §4c). Gross, the court does not clear.
- **Every record rests on presumed soil.**

## Drainage

- **No drywell.** The soakaway is a 12" flood course of the same #57 under the drained 42" of
  `FB-SG-W2`/`E2`/`S`/`ARCH` (`FootingBedding.soakaway_depth`). `z0_m` stays the drained bottom frost
  reads; the course is never frost section. W1/E1 are 42" only and discharge to W2/E2 through the
  stone (`discharge_ref`). No court bed runs a pipe: the stone is the drain, and
  `structural.frost_depth` takes ASCE 32's "well-drained" from that continuity, so a bed that loses
  it loses its frost credit.
- The dig has two planes (-13'-7 7/16" drained, -14'-7 7/16" soakaway, step at y = -11'). `FB-SG-ARCH`
  is 36" wide so `AD-SG-COURT`'s riser drops north of the beam.
- **Relief is `FD-SG-OVERFLOW`**, a level trench on W1's west heel into FB-B-S1's bedding. It is not
  one invert: court and sump pit share the house footing tile, so `SM-B-RADON` relieves first and the
  tile surcharges 3-4"; the frost section floods before relief. **Owner accepted**;
  `drainage.soakaway_storage` reports it as UNKNOWN. A dedicated pit-to-court pipe is the fix if ever
  wanted.
- `drainage.soakaway_storage` grades snowmelt over a frozen field, the governing case
  (`notes/court_soakaway_storage.md`); go to an 18" course only if the credit fails. Cite the
  rain ponding **ratio** (about 1.7x), not the volumes.
- `SM-B-RADON` sits in the NW corner at (2'-2 1/2", 33'-9 1/2"), outside both pours
  (`mep.pit_footing_clearance` is a clash check, not UPC 314.1). The pit voids `SL-B-FLOOR`; the
  W1/N4 tile runs into it. `PR-B-RADON-LEG` and `PR-B-SUMP-DISCH` rise out of its lid; the discharge
  exits `W-B-N4` 1'-2" above grade into `TR-RF-LEADER-W`'s riser. `RG-W-BASIN` also takes pumped water.
- `FB-SG-ARCH`'s undercut derives to 42", so all six beds bottom on `_SG_WALL_BED_BOTTOM` and the
  strut bottoms with the footings. `FT-B-S2`/`S3` cover below `SL-SG-FLOOR` is 8".

## Thermal breaks

- **Every court-to-house joint needs one continuous 2.5" XPS board, house-footing underside to
  porch-wall top. Nothing checks that continuity**: verify it by hand after any footing or wall-top
  move. Lap the upper board at the butt joint (on the court floor plane); no board has a positive tie,
  so adhere/pin and brace each. The beam and footing boards depend on `FT-B-S1..S4`'s -4" south face,
  a **hold point** before the house footing pour (trap notes in `params/sunken_garden.py`).
- **Three thicknesses, two products** (free body §11j, §11k). Court boards are C578 Type X XPS,
  15 psi: 2.5" on the four closure boards (`TB-SG-*`), 2" on the beam's. The house slab edge is
  FOAMULAR NGX 1000 (Type V, 100 psi, 1.5"), carried on `SlabThermalBreak`
  (`params/foundations.SLAB_EDGE_BREAK`, repeated in `plan/storeys/basement.py`). The garage slab edge
  keeps 1" FOAMULAR 400. No Type X sheet publishes E, so the court boards' modulus is an estimate
  and each record carries a sensitivity note.
- **No board is a form face** (`IsolationBoard.formed_and_stripped`): cast against a greased,
  pull-rodded blockout, strip, then set the board. Without this the edge goes over. The beam's board
  is a layer and inherits it from the loop's authored boards. The field sequence cannot be enforced
  by the model: `AN-SG-BLOCKOUTS` draws it, `tasks.toml` sets the boards on the walls visit's
  `boards` checkpoint, and `inspections.toml`'s hold `break_blockouts_stripped` is the walk.
- Every board carries 1/2" closed-cell EPDM sponge (`CompliantLayer`, D1056) and is graded at that
  cap. **The spec must stay <= 3.5 psi** (5 psi fails the floor line). A deeper soil key under
  `W-SG-BRKBM` was rejected (free body §11l).
- Nothing crosses the break and nothing holds a board; there are no dowels in it.
- **Do not merge the two closure blocks**: the narrow one lands flush with both faces of the 12" pour,
  which is what makes its slot a blockout the form can strip.
- The break does not go on one order: closure blocks bill by volume into concrete, the beam's board
  by area into insulation, the slab edge bills nothing. `test_catlin_contract_m3` pins every site.
  `prices.toml`'s `thermal_break` row bills the four closure boards, which differ in size (compare SF).
- A stem block derives as `max(row_span + 8*dia, 12")`; a footing block is `Dowel.foam_length`, which
  must span the whole footing-to-footing joint. The closure block is centred on the footing
  (`_RETAINING_FOOTING_WIDTH_IN`), not on the wall axis.
- `test_the_veneer_beam_isolates_the_house_footing` pins the beam's board: full 8" depth, no plan lap
  against any house strip. It is separate from the wall-joint boards.
- **`SG_VENEER_BEAM_14`'s layer order is load-bearing for a fire check**: `code.R316_4` reads the
  innermost layer as facing a room.
- All four court footings read 8" below `SL-SG-FLOOR` on the R403.3 frost branch. Re-check after any
  footing move: moving a footing north can buy a false pass.

## Surfaces: wash, dimpleboard, columns

- **Every interior court face is washed white to daylight the basement** (`silicate-wash-white`, LRV
  90): five wall court faces full height, the six cast rounds, and the outboard face of the three
  raised-garden perimeter legs (`silicate-wash-white-block`, the exposed 3'-4"). **No check reads
  reflectance**, so a clean report says nothing about it; there is no note because there is no
  calculation.
- **Not washed, on purpose:** `W-B-BRICK` (the accent wall), `SL-SG-FLOOR` and porch treads (wear and
  slip), wall tops (`W-SG-E1`'s is walked), the two raised-garden balcony returns (face no lawn).
- **No silane on washed concrete**: hydrophobic concrete cannot bond a potassium silicate. The wash
  is itself vapour-open weather protection.
- **The wash faces the court only because of the closed loop through `W-SG-ARCH`**: delete or retype
  it, or rename either node, and the wash silently moves to the buried face.
  `test_masonry_finish.py::test_court_wash_faces_the_court` guards it.
- The pour does not move: the wash is a coating with no depth, so only the five walls carry
  `_COURT_AXIS_SHIFT` (half the 5/16" dimpleboard). **Change the board and change the offset**, or
  the corner columns move. `CD-B-SPA` is cast in the middle of `W-SG-W1` with a movement joint at
  the foam gap to the house.
- Outboard is DIMPLEBOARD (`dimple-board`): full height on W2/E2/S (`SUNKEN_GARDEN_WALL_DRAINED`),
  below grade only on W1/E1 (`SUNKEN_GARDEN_WALL`, keep the `retained-face` slot), so the face above
  the yard is bare for `ED-M-HP2-DISC` / `ED-M-STAIR-LT`. No membrane.
- **Band the raised-garden wash off `LayerDatum.WALL_BASE` (+8"), never `GRADE`**: `GRADE` is the one
  site grade and this terrace is lower.
- **Test-panel the SRW block before 245 SF**: dry-cast units often carry integral repellent. Use
  Beecko-SOL and follow the maker's trial.
- Viewer: a coating is a skin (`COATING_SKIN_M`, `WALL_COATING_POLYGON_OFFSET`); `_WASH_FILM` changes
  nothing. The wash has a mottled texture (`createMineralWashMaterial`, `finish == "silicate-wash"`);
  SRW legs use `SILICATE_WASH_BLOCK_STYLE`. Give no other masonry style a depth offset.
- The four cast balcony-corner rounds are `SUNKEN_GARDEN_COLUMN_12` (`EXPOSED_MIX`).

## Raised garden

- `params/raised_garden.py`'s `RETAINING_WALL_TOP_FT` is the apron's top and `drop_ft = 4.0` (six 8"
  Allan Block courses, base buried 8"); base = top - drop. Nothing grades a freestanding wall's base
  against the ground, so a wrong constant goes to 0 FAIL.
- **The apron's `unbalanced_fill` is the differential (3'-4"; 36"/37" on the balcony returns), never
  `drop_ft`**: 4'-0" trips R404.1.1's 48" and sends five landscape walls to a cantilever analysis they
  have no footing for.
- **Unit: Allan Block AB Stones, 12° setback, on 12" of AB wall rock (owner).** All five
  `tiered_retaining/W-RG-*` pass (`notes/raised_garden_srw.md` §3b, §4); the 6° AB Classic is over.
  Sliding rests on AB's 36° rock: **specify it, not generic crushed stone**. The lean puts the top
  course 10" toward the court; the model draws it plumb. Fill over the wall makes the record
  INCOMPLETE.

## The brick (variant `court-face-brick`)

The LP panel is the default. The variant adds `W-B-BRICK`, `W-SG-BRKBM` and its board, a masonry
anchor item no prescriptive table reaches, weeps, two soft joints and a slab void. Edit both sides of
`OPTION.has_brick_face` together; `tasks.toml` cannot branch, so the variant note lists its lines.

- One field of unglazed `brown-brick` (C216 Grade SW), about 112 SF, **bare on purpose**: the one
  accent against the white court. Do not wash it. No glazed brick: BIA Tech Note 13 rules it out
  where it can saturate. Mortar `#cfc8ba`. Scaffold-inclusive rate $19-30/SF.
- Keep the unused `glazed-green/lapis/gold-brick` materials, their `MasonryStyle`s and their commented
  price rows, for a scheme revert.
- `haus render` shows only the flat colour and east/west elevations: judge the brick in the viewer.
- One STRUCTURE layer, no `slot`/`extent` (a CLADDING layer would fail `integrity.assembly_layers`).
- The door reveal is 80" high at the crown, the window reveal 20". **A reveal stays concentric with its
  opening**: edit them together (`integrity.reveal_concentric`). The arched rings are viewer-only.

## For the engineer, not taken

Trimming the wall beddings' surplus stone would save real money, but the whole sliding margin rests on
the μ = 0.35 friction argument (free body §5). Do not take it off a takeoff reading.
