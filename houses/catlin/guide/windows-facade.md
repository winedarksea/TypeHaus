# Windows and facade

House facts that must stay true. Reasons and rejected options: `DESIGN-LOG.md`, same section titles.

## Outie reveal

Gypsum returns run on the buck's lining to the frame. The stud zone is furred with 3/8" ply rips
(`buck-fur-*`, billed as buck rips) and the field board laps the 0.395" step.

## Windows and facade

### Rough openings and widths

- **Window RO ladder** (`structural.window_framing_module`, `preferences.toml [framing]`):

  | RO | studs broken | clear width | head framing |
  |----|---|---|---|
  | 14" | 0 | one bay, 14.5" | none |
  | 30" | 1 | 30.5" | NONBEARING: single flat 2x4 header, no jack (R602.7.4) |
  | 27½" | 1 | 30.5" less a jack each side | BEARING: header on jacks against kings (R602.7.5) |

  The 30/27½ split is only the wall's bearing status. R602.7.5's framing-anchor alternative is
  **declined** (cost per opening). Every "27" unit is a 27½" RO; tags keep their 27xx names.
- **Modelling gap:** `needs_jamb_pack` keys off breaking a stud, not `structural_role`, so
  a nonbearing 30" window draws a full pack. Widening the cap is not the fix.
- **The south face's nine 30" windows stand in BEARING walls** past the 27½" cap (the gable's roof edge):
  accepted one by one in `preferences.toml`, each on a 2-2x6 on edge with a jack a side.
- **RO position follows the RO width**: resize windows to the grid, never move the grid
  (`test_catlin_contract_m3.py::test_catlin_window_openings_follow_their_walls_framing_module`,
  exception list **empty**; keep it empty).
- Three widths carry the house: 14" (WT-1424), 27½" in heights 30 (variant only)/36/48/54", and 30" (WT-3048, south,
  head 6'-8"). The bearing cap bounds width, so **height is the only dimension left to spend**: the
  extra heights are each that. Before moving a width cap for an R303.1 failure, check height (area is width x height).
- Catalog-only, still priced (revert options): WT-2764, WT-1448, WT-1436, WT-2464, WT-2736-FIX,
  `glazed-green-brick`, `EXT_2X6_SWINBURNE`.
- `WIN-S-BED1`/`BED2` are WT-2748 on purpose: short of R303.1 glazing, both rooms use Exception 1.
  `WIN-S-SUITE1`/`2` (and `-HP` `WIN-S-PLANT3`) are WT-2754 for R310 escape.
- `WIN-M-DINING-E` is `WT-8448-FIX`, a mulled triad of three fixed 27½" lites (`WindowType.lites`).
- **Tempered twins** (`-T`) match their parents except glass, for R308.4 locations: adding one is a
  retype, never a move. All glazed door types are tempered.

### Fixed or operable

`WIN-S-STAIR-N`/`N2`, `WIN-S-LINEN-N`, `WIN-A-N1`/`N2`, `WIN-M-BATH2` and every 14x24 outside the
kitchen and mudroom are fixed, except `WIN-M-BATH1-W` (opens: the powder room's second ventilation
path); the variant-only `WIN-A-S2`/`S3` are fixed too. The kitchen pair opens; the mudroom is fixed. Bedroom windows are operable. On the
north face above the main floor only `WIN-S-HALL-N` (Bedroom 3) opens (owner); on the south gable the 54" pair
opens (owner).

### Products (house-local, `plan/window_types.py`, `plan/door_types.py`)

- Drutex IGLO Energy Alucover (tilt-turn and fixed units). Aliplast Max Light Modern tilt-turns for
  the operable 14x24s, the R310 escape windows (`WIN-M-BED-S1`/`S2`, `WIN-S-BED1`/`BED2`,
  `WIN-S-BED3`, `WIN-S-SUITE1`/`2`, `WIN-A-S-JUL-W`/`E`). Andersen 400 is the documented revert.
- Doors: Therma-Tru Smooth-Star full-lite / Endura French pairs (laminated triple and pair label
  pending); **an opaque Smooth-Star for `D-M-ENTRY` (owner: solid insulated front door)**; MMI
  Z0364688R steel for `D-G-SERVICE`; Clopay overhead.
- Charcoal outside until the dealer confirms Black at R-12.9 (`notes/exterior_darks.md`), white inside.
- The house redefines every tag it hangs, each with its NFRC CPD row, and `plan/manifest.py` drops
  the library preset. **Edit the house file, never `library/windows.py`.**
- Escape types author `net_clear_width_deduction` (154 mm) and `net_clear_height_deduction` (100 mm,
  incl. a PROVISIONAL 30 mm sill adaptor): 27½" nets about **20.15" clear, an ESTIMATE** until the
  maker's written figure. Before retyping one, read `notes/egress_window_review.md` and
  `notes/window_and_door_procurement.md` §2 (open quote items §2.6).
- Each product type authors `frame_face_width`/`sash_face_width`.

### Facade grid: one per facade

- `EXT_2X6`/`PLANT_EXT_2X6_HUMID` set `layout_origin="line"`: walls lay out from the collinear,
  stacked layout line (`resolve/layout_lines.py`). Stud lines at x ≡ 0 mod 16", bay centres at
  8 mod 16", off the house origin. A node may move freely; a window off the grid stays off it.
- **A 14" RO sits on a bay centre, a 27½"/30" RO on a stud line**, so a 14" unit can never column
  with a wider one; retyping is the only fix.
- At a tee where two segments share a grid, `framing/solver.py::continuation_roles` drops their end
  studs; horizontal girt courses continue through the seam. Girt blocks are on every other stud on a
  32" grid. Pinned by `test_each_facade_block_grid_is_one_grid_on_every_storey` and
  `test_no_facade_stud_stands_off_the_module_except_at_a_corner`. Only corner and jamb packs are off.
- Interior bearing walls opt in too (STRUCTURE layer only): the x=18'-0" centreline
  (`INT_2X6_BRG`, `PLANT_INT_2X6_BRG_HUMID`) and the stair line (`INT_2X6_BRG_EXPOSED_PLY`,
  `STAIRWALL_INT_2X6_BRG_TYPEX`/`_UNDERSTAIR`). No code asks it; the centreline carries `RB-HOUSE` to
  the footings. Pinned by `test_the_centreline_bearing_wall_is_one_stud_grid_on_every_storey` and
  `::test_upper_storey_studs_stand_over_studs` (its count is a ceiling). `LL-W-B-STR` sits 8" off the
  house grid.
- **Do not opt in partitions or staggered assemblies** without `plans/TODO.md`: a non-zero phase would
  collapse staggered studs onto one face.

### Wall tags (decision #72)

A tag is **one geometry stack** (same detail, IFC type, takeoff row, condition keys). Before adding
one: a material is `Wall.layer_materials`; base or height is `Wall.base_elevation`/`top`/
`FoundationWall.top_elevation`; a room finish is `Room.wall_lining`; a mostly shared stack is
`variant_of` + `substitute`. Delete an unreferenced tag unless it is a named revert with a note.
`advisory.assembly_variety` must stay clean. The UI refuses to edit a variant's layers
(`edit/assembly_ops.py`): duplicate first. `PLANT_EXT_2X6_HUMID` is deliberately not a variant
(`plan/assemblies/interior_wet.py`).

### Columns, rows, head lines

- South: columns at x 4'-0"/32'-0" (main and second); second adds 9'-4"/26'-8"; main 4'-0"/14'-8"/
  21'-4" (door)/32'-0"; second 4'-0"/9'-4"/14'-8" (door)/21'-4" (door)/26'-8"/32'-0". All mirror about
  x=18'-0". Gables do not join them.
- West stacks five (y 4'-0", 10'-8", 20'-0", 24'-8", 31'-4"): 27" units on a 3'-0" sill (main) and
  2'-3½" (second), tempered 14" pairs on 3'-6". `WIN-M-BATH2` is WT-2736-FIX-T to reach column three.
- **Head lines.** West: main 27" heads 6'-0"; second 6'-9½". **A 14" unit on this face is dimensioned
  from the 4'-6" centre line, not the head** (owner): sill 3'-6". Pinned by
  `test_the_west_facade_stacks_five_two_storey_window_columns`. South shares a 2'-8" sill.
- North, mirrored about the ridge, all 27½" x 48": four on the second storey at 12'-0"/16'-0"/20'-0"/
  24'-0" (STAIR-N, STAIR-N2, LINEN-N, HALL-N), and the attic pair over the middle two. `from_node` resolves to the near jamb, so shift offsets when retyping.
  `WIN-M-KITCH` stands alone on the sink run. `RM-S-BED3` is lit by `WIN-S-HALL-N` and `WIN-S-BED3`.
- North second storey is a **row**: WT-2748 on a 3'-4" sill (a 48" unit cannot meet
  both NEW-OPENING RULE halves on a 24" girt module; `test_truss_girt_courses.py`).
- East second storey: 4'-0"/13'-4"/22'-8"/32'-0", mirrored about y=18'-0", 3'-0" sill, 7'-0" head.
  East main: E1/E2 4'-0"/10'-8", `WIN-M-DINING-E` 18'-0", `WIN-M-KIT-E` 34'-0" (14", 3'-6" sill).
  All but KIT-E share a **2'-10" sill, 6'-10" head**. **Check `out/render/elev_east.png` before
  touching this row.** The fireplace group cannot move 32" (E1 would break the SE corner's bracing).
  E1 is at 4'-0" to column with `WIN-S-STUDY3`, which moved there so `FO-A-STAIR`'s trimmer lands outside
  its header span.
- Kitchen: B12 + DW24 + SINK-36 + B18, no filler; the sink sits 5/8" east to centre under the window
  (`notes/kitchen_stock_cabinet_details.md`). `CT-M-KIT-N` and `-NE` are seamed: **do not merge** (no
  slab fits the L; `advisory.countertop_fabrication`).
- Knee-wall windows are gone (rafter plates); `RL-A-STAIR` turns south at x=277" for `code.R312_1_guard`.

### Gables (symmetry about the ridge governs)

- **Every attic sill is 26"** (owner), the lowest that holds: R312.2 wants an operable sill 24" above the
  *finished* floor, and 26" over the joists is about 24½" there.
- **The rake sets each head**: an outer jamb needs 2 x (head + 2") of run from its eave.
- North: `WIN-A-N1`/`N2` WT-2748-FIX at 16'/20', head 6'-2"; 26¼" of rake to spare. Before moving,
  recheck the PV box and the radon vent (`electrical.py`, `mep_venting.py`).
- South (owner): **two** in the house as drawn, `WIN-A-S-JUL-W`/`E` WT-2754 at x 16'/20', head 6'-8", 14¼" of
  rake to spare, a 20½" bearing pier under `RB-HOUSE` (14" required). Both `JUL-E` jambs land on `D-S-BALCONY`'s
  header (`notes/header_spans_r602_7.md`). The wall either side is plain: nothing framed for a later window.
- **Variant `attic-four-windows`** (`plan/attic_south_flankers.py`) adds `WIN-A-S2`/`S3`, WT-2730-FIX fixed, at
  x 12'/24', head 4'-8", so all four sit on 4'-0" centres. `WIN-A-S3`'s west jamb also lands on that header.
  Tags skip S1/S4 (GlobalIds).
- The piers beside the ridge have no stud on some girt-block stations: flat 2x6s there take the screws
  (`BK-S-N2-GIRT-*`; with the variant, `BK-A-S2-GIRT-*` and `BK-A-S3-GIRT-*`).

### Dining window and counter

`WIN-M-DINING-E`: RO 173¾"..258¼", untempered (33" AFF sill). Carries the house's one named
`structural.window_framing_module` suppression and a 2-ply 11⅞" LVL header on double jacks
(`notes/dining_window_header.md`; alternatives in `DESIGN-LOG.md`). Under the glass, countertop
receptacle spacing relies on NEC 210.52(C)(1) Ex 2 ("as close as practicable"): **the AHJ must agree,
else add a listed pop-up**.

### Fireplace

The pier sits between `WIN-M-LIV-E1`/`E2`, surround 45½", centred y=7'-4" on a bay centre.
`notes/east_breast_bearing.md` carries bearing and joist pockets. **`haus check` grades only
`structural.through_deck_clearance`**; nothing grades ties, lintel, mantel hold-down or heights
(Minnesota coverage disclaims R1001-R1004). No device on the brick.

- **Seven walls** (`W-M-FIRE-STUB-S`/`M`/`N`, `-PLINTH`, `-JAMB-S`/`N`, `-HEAD`), NONBEARING,
  `FIREPLACE_BRICK_WYTHE`, own `open_end` node pairs. Opening 29½" x 24" (sill 24" AFF, owner; do not
  restore 32" without asking). Head 48" AFF is 18 courses. Panel top stays at 64 15/16" absolute so
  the mantel lands on brick: change the opening by changing `-HEAD`.
- **Pocket 9 5/8"** from brick face to sheathing (3⅝" brick, ½" gwb, 5½" cavity; brick tight on the
  gwb, ties screw through). **Deeper is refused** (it would put the panel off the pour onto joists).
  `AO-M-FIRE-NICHE` is a blind `RoughOpening` 34" x 25" x 6"; the width is the appliance's, so
  `structural.door_framing_module` is suppressed for it.
- A blind RO is skipped by `wwr`, `energy_load`, `reveal_alignment`, `truss_wall_opening_support`,
  takes no sheathing deduction, still removes studs; a depth through the wall is a load ERROR. The
  elevation shows a recess, not a void.
- **Buried stub is three piers** with 4" joist pockets on joists 005 and 006 (no floor opening;
  subfloor cut derived, decision #78). Keep pockets **open, un-mortared, plinth with a bond break**,
  and **not wider than about 4½"** (TMS 402 pier/column line).
- Lintel is `BM-M-FIRE-LINTEL`, a `Beam` `L3.5x3.5x0.25` A36 HDG (the decimal spelling parses as an
  angle), 8" bearing each jamb; billed by the foot from `[steel_members]`. Do not re-rate the brick
  $/SF down for it.
- **Appliance: ClassicFlame 28II042FGL infrared (owner: infrared), cord-only. Never hardwire it** (its
  safety is the Safer Plug). The pocket has a J-box **and** recessed `ED-M-FIRE-RC` on `CKT-FIREPLACE`
  (owner), not GFCI. **`ED-M-FIRE-RC` is not a 210.52 outlet**; the check cannot tell. Innoflame 28"
  is the alternate if hardwire is ever required. **Confirm the cutout against the delivered body before
  the mason lays the jamb piers.**
- **The surround is brown-brick washed white** (one blend house-wide; do not re-rate to book a saving).
  **The wash is the last layer** `(brick, wash)` and only
  `test_masonry_finish.py::test_fireplace_wash_faces_the_room` guards its side. `LayerFunction.FINISH`,
  no vapour control. Wash before the appliance is set; mantel after the wash cures (hold-down blocking
  before brick). Flat render is accepted; do not use `Wall.layer_materials`.
- Mantel `FURN-M-FIRE-MANTEL` / `FT-MANTEL-ELM-46` (45½" x 11½" x 2¼", elm), priced under
  `[placeables]`. **`Mount.elevation` is off the room's finished floor** (authored `inch(64.1875)`;
  nothing grades a mantel floating off the brick). `work_surface` stays unset (NEC 210.52(A)).
