# Windows and facade

House facts that must stay true. Reasons and rejected options: `DESIGN-LOG.md`, same section titles.

## Outie reveal

gypsum returns run on the buck's lining to the frame; the stud zone is furred
with 3/8" ply rips (`buck-fur-*`, billed as buck rips) and the field board laps the 0.395" step.

## Windows and facade

- **Window RO ladder.** Three caps, arithmetic on the 16" module and 1.5" stud, enforced by
  `structural.window_framing_module` (`preferences.toml [framing]`):

  | RO | studs broken | clear-width math | head framing |
  |----|--------------|-------------------|--------------|
  | **14"** | 0 | one bay: `16 - 1.5 = 14.5"` clear | none — the bay's own two studs carry sill/head nailer |
  | **30"** | 1 | `32 - 1.5 = 30.5"` clear | R602.7.4 NONBEARING: single flat 2x4 header, no jack |
  | **27½"** | 1 | 30.5" less a jack each side (jack to jack) | R602.7.5 BEARING: header on a jack each end, packed against kings |

  - **Every "27"" unit in this guide is a 27½" RO since 2026-10-23** (one buck pattern, and
    R310 clear width; tags keep their 27xx names). Each centre held; adjoining braced panels
    gave up ¼" a jamb.
  - The 3" between the 30" and 27½" caps IS the pair of jacks — the cap is purely a function
    of the wall's bearing status, same module/stud/broken line both ways. R602.7.5's
    approved-framing-anchor alternative would buy the 3" back but is declined deliberately
    (per-opening hardware/detail costs more than it saves); raise `max_window_ro_bearing_in`
    deliberately if ever needed.
  - **Modelling gap:** `needs_jamb_pack` keys off whether the RO breaks a stud, not
    `structural_role`, so it frames a full king/jack/header pack on nonbearing 30" windows
    too — the 30" cap is correct about what's buildable, conservative about what the model
    draws; widening the gap is not fixing it.
  - RO position is a property of the RO **width**, not the wall — resize windows to the grid,
    never move the grid to fit a window
    (`test_catlin_contract_m3.py::test_catlin_window_openings_follow_their_walls_framing_module`).

- **Width/height families.** Five widths carry the house: WT-1424, WT-2736, WT-3036 (north
  gables/hall), WT-3048 (south glazing, head 6'-8"). The 27" family carries FOUR heights
  (36/48/54/64"); the 14" family THREE (24/36/48"). **WT-2764, WT-1448 and WT-1436
  are CATALOG-ONLY** (superseded by WT-2754, then WT-1436, then WT-1424 on 2026-09-22 when
  the flankers moved out a bay); WT-2464 is also
  catalog-only. Retired sizes stay priced (same convention as `glazed-green-brick`,
  `EXT_2X6_SWINBURNE`). The bearing cap bounds width, so when an opening needs more
  area/head-line/composition, **height** is the only dimension left to spend — hence the
  exceptions below, not drift from "one type per width family."
  - **Every window is on its ideal station; the exception list is empty**
    (`test_catlin_contract_m3.py::test_catlin_window_openings_follow_their_walls_framing_module`).
    Keep it empty — see **ONE GRID PER FACADE** before concluding a window can't reach its
    station.
  - **Six height exceptions** (an extra height on an existing family, cheaper than a new one):
    - **WT-1448** (south flankers, catalog-only): 14" takes no header, so only the glass
      answers to the rake; any wider unit's header is what the rake won't take.
    - **WT-1436** (south flankers, catalog-only since the 2026-09-22 move out to
      11'-4"/24'-8", where only WT-1424's 4'-8" head clears the rake): third height on the 14" family — 5'-8" head fits the
      6:12 rake's clearance (`2 x (head+2")`) at 12'-8"/23'-4" with 4" to spare, where
      WT-1448's 6'-8" head does not fit anywhere a mirrored pair could use. Also keeps
      `RM-A-STUDY` daylit (13.625 sf of glass), though as a `STUDY_CLOSET` R303.1 no longer
      grades it.
    - **WT-3048** (south glazing): the 30" family's committed 36" height would drop the
      south head off the house's 6'-8" door-head line.
    - **WT-2748** (`WIN-M-LIV-E1`/`-E2`; `WIN-M-EAST-MID` until 2026-10-16; the second
      storey's east row, `WIN-S-BED3` since 2026-11-16): bearing cap forced 30"→27"; 48" is
      a pure retype — the cheapest of the six. **WT-8448-FIX** (`WIN-M-DINING-E`) is three
      of these lites mulled into one RO (`WindowType.lites`), not a new width family.
    - **WT-2754** (`WIN-S-SUITE1`/`2`; `WIN-S-PLANT3` as `-HP`): 27" cap, 54" for the suite's
      R310 escape. `WIN-S-BED1`/`BED2` went back to WT-2748 on 2026-08-27, by decision:
      27x48 is short of R303.1's glazing and both rooms lean on Exception 1 (second.py).
    - **WT-2764→WT-2754** (`WIN-A-S-JUL-W`/`-E`, catalog-only, NONBEARING walls W-A-S2/S3):
      the only composition-choice exception and the only nonbearing one. Growing the pair
      closes the gap between the units to a 21" clear bearing pier (14" required) without
      moving either centre off its stud line.

- **Fixed picture selection (2026-10-21).** `WIN-S-STAIR-N`, `WIN-A-N1`, `WIN-A-S2`,
  `WIN-A-S3` and `WIN-M-BATH2` are fixed. All 14x24 units outside the kitchen and mudroom
  are fixed too, including the garage pair
  and the tempered wet-room units, except `WIN-M-BATH1-W`, which opens since 2026-10-31 (the
  powder room's second ventilation path, `WT-1424-TT-T`). The kitchen pair opens
  (`WT-1424-TT`); the mudroom stays fixed. Larger bedroom windows, `WIN-S-HALL-N` and
  `WIN-A-N2` remain operable. Bedroom 3's two fixed 14x24s are gone (2026-11-16): one
  operable 27 1/2x48 (`WIN-S-BED3`) replaces them; `WIN-M-DINING-E` is a fixed triad.

- **Named products; window and door types are HOUSE-LOCAL (2026-10-21).** Drutex IGLO
  Energy Alucover (aluminium-capped uPVC) for the 11 tilt-turn and 16 fixed units; Aliplast
  Max Light Modern tilt-turns (NFRC STO-M-20, U 0.20, 35 + 35 mm faces) for the three operable
  14x24s since 2026-10-31, the 9 R310 escape windows since 2026-11-13 (`WIN-M-BED-S1`/`S2`,
  `WIN-S-BED1`/`BED2`, `WIN-S-HALL-N`, `WIN-S-SUITE1`/`2`, `WIN-A-S-JUL-W`/`E`; Andersen 400
  retired, the documented revert) and `WIN-S-BED3` (WT-2748, 2026-11-16); Therma-Tru Smooth-Star full-lite / Endura
  for the French pairs (2026-10-25; laminated triple and pair label pending); an OPAQUE Therma-Tru Smooth-Star for
  `D-M-ENTRY` (owner: a solid, insulated front door, at most a tiny lite); MMI Z0364688R
  six-panel insulated steel for `D-G-SERVICE` (`DT-EXT-SWING32-G`); Clopay for the overhead. Charcoal outside until the dealer confirms Black at R-12.9 (open, `notes/exterior_darks.md`), white inside.
  `plan/window_types.py`/`plan/door_types.py` redefine every tag the house hangs, each with
  its NFRC CPD row, and `plan/manifest.py` drops the library preset of that tag; catalog-only
  sizes stay presets. **Edit the house file, never `library/windows.py`.** The escape types
  author a turn-sash `net_clear_width_deduction` (154 mm: two 35 mm frames + the 84 mm sash at
  90°) and `net_clear_height_deduction` (100 mm: two frames + the PROVISIONAL 30 mm sill
  adaptor that lifts the stool over the pan's back dam, 2026-11-15) on the resolved unit: at 27½" a 26.21" unit
  nets **20.15" clear, an ESTIMATE** (0.15" margin) until Słowińscy's written figure replaces
  it. Before retyping an escape window, read `notes/egress_window_review.md` and
  `notes/window_and_door_procurement.md` §2; open quote items are §2.6.
  Each product type authors its visible faces (`frame_face_width`/`sash_face_width`: Drutex
  75/50 mm off Phius W-102033, Max Light 35/35).

- **Facade alignment — ONE GRID PER FACADE.** `EXT_2X6`/`PLANT_EXT_2X6_HUMID` set
  `layout_origin="line"`, so a wall segment lays out from its **layout line** (the derived
  chain of collinear, stacked walls, `resolve/layout_lines.py`), not its own start node.
  Every facade segment, every storey, sits on one 16" grid off the house origin: a stud line
  at `x ≡ 0 mod 16"`, a bay centre at `x ≡ 8" mod 16"`. A window's legal stations are a
  property of the facade, not any one node — moving a node no longer re-phases anything.
  `test_catlin_contract_m3.py::test_catlin_window_openings_follow_their_walls_framing_module`
  asserts an EMPTY exception list. Keep it empty.
  - **The 8" rule is the only phase rule left.** A 14" RO sits on a bay centre, a 27"/30" RO
    on a stud line — 8" apart — so a 14" unit can never column with a 27"/30" unit anywhere
    in the house (e.g. `WIN-M-BATH2`); retyping the narrow unit is the only fix.
  - **A node move is cheap; a window move is global.** A node may move freely, but a window
    off the grid stays off it, and a facade whose windows disagree with the grid can't be
    blamed on authoring order.
  - **A tee is not a wall end.** Where two collinear segments provably share one grid,
    `framing/solver.py::continuation_roles` drops both segments' end studs so the module
    runs through, one `"owner"` claiming the seam. The **stand-off band**
    (`framing/furring.py`, where cladding lands) reads the same way — a HORIZONTAL band
    (the catlin truss girt courses) also continues through a seam via
    `_furring_module_signature`'s `direction`, or every tee would notch every course. The
    girts' **blocks**, one under every course on every OTHER stud, phase-lock to the layout
    line on a 32" grid instead. Pinned per facade by
    `test_catlin_contract_m3.py::test_each_facade_block_grid_is_one_grid_on_every_storey` and
    `::test_no_facade_stud_stands_off_the_module_except_at_a_corner`. Only corner packs and
    jamb packs (which sit where their ROs put them) are off this grid.
  - **Interior bearing walls opt in too**, STRUCTURE layer only (no liner-band phase-lock,
    unlike the exterior pair): `INT_2X6_BRG`/`PLANT_INT_2X6_BRG_HUMID` (the x=18'-0"
    **centreline**, `W-M-C1..C5B`/`W-S-C1..C4B`/`W-A-C1..C2`) and
    `INT_2X6_BRG_EXPOSED_PLY` and its two variants `STAIRWALL_INT_2X6_BRG_TYPEX`/
    `_UNDERSTAIR` (the **stair line**, `W-B-STR/STR2/STR3` under `W-M-STRW`). **No code compels this**
    (R602.3.3 is the bearing-stud rule; R602.3.2's single-top-plate exception is about
    rafters/joists centred over studs within 1"; in-line framing is an APA technique) — done
    because the centreline carries `RB-HOUSE` continuously to the footings. Pinned by
    `test_catlin_contract_m3.py::test_the_centreline_bearing_wall_is_one_stud_grid_on_every_storey`
    and `::test_upper_storey_studs_stand_over_studs` — 94 of 237 stacked upper-storey studs
    still stand over nothing (down from 113), a **ceiling, not a target** (correct framing
    never reaches zero). Caveat: a line's grid phase is set by `layout_lines._orient` off its
    own extreme member end, not the house origin — the centreline matches the house's 16"
    grid by luck (it ends at y=0); `LL-W-B-STR` starts at y=216" and sits 8" off.
    **Not opted in, deliberately:** `INT_2X4_PARTITION`/~46 other non-bearing partitions, and
    the *staggered* assemblies — never widen into the latter without reading `plans/TODO.md`
    first (`framing/solver.py`'s face-parity rounding at a 4"/12" phase would collapse runs
    onto one face and destroy the acoustic decoupling; it can't fire at the staggered walls'
    universal phase 0.0, and a non-zero phase is exactly what opting in would hand it).

- **Minting a wall tag** (decision #72). A tag is ONE geometry stack: same detail drawing,
  same IFC wall type, same takeoff row, same condition keys. Before adding one, check
  whether the difference is already sayable. A **material** is `Wall.layer_materials` (the
  mudroom's DF studs on `INT_2X6_BRG_EXPOSED_PLY`). What the wall **lands on, or its
  height**, is `Wall.base_elevation`/`top`/`FoundationWall.top_elevation`. A **room-side
  finish** over a base with a `default_lining` is `Room.wall_lining`. A stack that **shares
  most of a base** is `variant_of` + `substitute` — the card prints "variant of X" and the
  shared layers track the base forever. A tag **nothing references** is deleted unless it is
  a named revert with a note (`EXT_2X6_SWINBURNE` is one). Stars curate the *permit* set and
  are not a reason to keep a tag. `advisory.assembly_variety` flags a material-only twin and
  prints the inventory; catlin must stay clean.
  - The UI's assembly inspector **refuses to edit a variant's layers**
    (`source/assembly_ops.py`): duplicate first, and the duplicate is flat.
  - `PLANT_EXT_2X6_HUMID` is deliberately NOT a variant — see its own note in
    `plan/assemblies.py`.

- **Columns.** South face stacks columns at x 4'-0"/32'-0" (main+second); second adds
  9'-4"/26'-8" (none on main); both mirror about x=18'-0" (main: 4'-0"/14'-8"/21'-4"(door)/
  32'-0"; second: 4'-0"/9'-4"/14'-8"(door)/21'-4"(door)/26'-8"/32'-0" — every pair sums to
  36'-0"). Attic gables do not join these (see **Gables**).
  West face stacks FIVE (y 4'-0", 10'-8", 20'-0", 24'-8", 31'-4"): first three 27" family on
  a 3'-0" sill on main, and on the second storey 27x54 on a 2'-3 1/2" sill (`WIN-S-PLANT3`,
  `WIN-S-SUITE1`/`2`, grown for the suite's R310 escape, 2026-10-21); fourth pairs tempered 14" picture units (`RM-M-BATH1`/`RM-S-VANITY`) on a 3'-6"
  sill; fifth pairs `WIN-M-MUD`/`WIN-S-BATH-W`, also 3'-6". The 27" units share one 6'-0"
  head line; the two 14" pairs share the 4'-6" centre line instead (see **Head lines**).
  `WIN-M-BATH2` is WT-2736-FIX-T (formerly WT-2736-T) at a 3'-0" sill to reach the third
  column (the 8" rule); mechanical exhaust provides bathroom ventilation. West attic pair:
  4'-8"/31'-4", symmetric about y=18'-0" (→ DESIGN-LOG.md for the chase/backing history).
  **The north face has no column, a deliberate trade** (→ DESIGN-LOG.md): the upper facade
  reads as one rectangle instead — `WIN-A-N1`/`WIN-S-STAIR-N` at **12'-0"**,
  `WIN-A-N2`/`WIN-S-HALL-N` at **24'-0"**, each attic unit over its second-storey partner,
  mirrored about the ridge. Since 2026-09-10 **all four are 27" wide** (attic WT-2736,
  second WT-2748), so the two stacks are columns of one width and one rough opening rather
  than four squarish 30x36s. `from_node` resolves to the near JAMB, so every one of those
  four offsets grew 1 1/2" to hold its centre — do the same on any future retype here. `WIN-M-KITCH` stands alone below, dead-centred on the sink run.
  The NE corner pair (`WIN-S-BED3-N` over `WIN-M-KITCH-N`) is gone (2026-11-16): the north
  upper storey is the pure 12'/24' mirror, and `RM-S-BED3` is lit by `WIN-S-HALL-N` and its
  east `WIN-S-BED3` (~18 sf against ~10.3 sf required).
  The current kitchen counter run is B12 + DW24 +
  SINK-36 + B18, without a filler. The 32-inch single bowl sits 5/8 inch east inside its
  base to centre under the fixed window (`notes/kitchen_stock_cabinet_details.md`).
  Its quartz is `CT-M-KIT-N` (90") seamed to `CT-M-KIT-NE` at the NE carousel's west face:
  do not merge them, the 128" L fits no quartz slab (`advisory.countertop_fabrication`).

- **Rows.** Where a column is impossible, the storey's rhythm must be centred, not merely
  even. East second storey (2026-11-16): 4'-0"/13'-4"/22'-8"/32'-0", an exact mirror about
  y=18'-0" on a 9'-4" beat, all four 27" wide on a 3'-0" sill with 7'-0" heads. STUDY3
  columns with WIN-M-LIV-E1 (→ DESIGN-LOG.md, "East facade rebalance").
  East main row (2026-10-16): E1/E2 at 4'-0"/10'-8", `WIN-M-DINING-E` at 18'-0", `WIN-M-KIT-E`
  at 34'-0". All but KIT-E sit on one **2'-10" sill, 6'-10" head** (the stool top sits on the
  ash slab top: RO sill 34 9/32" + 0.55" pan rise + 2.953" frame rail = 37.78" above datum,
  36.76" over the LVP). `WIN-M-KIT-E` is a 14"
  unit at a 3'-6" sill (bay centre, 408" off `N-M-SE`) — a service window closing the row.
  The fireplace and its flanking E1/E2 moved **16" south** onto the LVP, a whole module, so
  every grid-locked station survives: brick centre on a bay centre, joist pockets on joists,
  niche kings on the module. **32" was rejected**: E1's RO would stand 18 1/2" off the SE
  corner and lose the corner's bracing return. E1 columns with `WIN-S-STUDY3` again (4'-0",
  moved back 2026-11-08 so FO-A-STAIR's trimmer lands outside its header span). The study chess table/chairs moved 30" west; the 23.62" Frailey corner
  shelf keeps both south windows. Its catalog is `plan/study_bookcase_types.py`; RC5 moved to
  the east-wall pier at y=3'-4". **Check `out/render/elev_east.png` before touching this
  row.**
  `WIN-M-DINING-E` (`WT-8448-FIX`, plan/window_types.py, 2026-11-16) is a mulled triad of
  three fixed 27 1/2" lites in an 84 1/2" RO (173 3/4"..258 1/4"), centred on the dining
  table at 18'-0"; its outer jambs land on BED1's north and BED2's south jambs. Untempered
  (33" AFF sill). It carries the house's one named `structural.window_framing_module`
  suppression (the 27" bearing cap stays house-wide) and a **2-ply 11 7/8" LVL header on
  double jacks read off Boise's VERSA-LAM table** as `header_spec` + `published_span`
  (`notes/dining_window_header.md`). Standing alternatives (two 27 1/2x48s at 16'/20', or the
  priced 63" picture): DESIGN-LOG.md, "Dining window: standing alternatives". RC4 is retired
  (E1's RO took it). RC15 + RC18 (one 2-gang at 165") and RC16 (267") cover the ash counter.
  The glass leaves 84 1/2" of slab with no wall for a box, so that space is graded under NEC
  210.52(C)(1) Ex 2, "as close as practicable" (count met; an outlet beside each glass edge). The exception does not name windows, so the AHJ
  must agree; if it refuses, add a listed countertop pop-up. RC13/RC3 (22"/152", 16" AFF) cover the open
  wall south of the slat partition. The dining thermostat is at 14', 54" AFF.
  The fireplace pier sits between `WIN-M-LIV-E1`/`E2`: a 45 1/2" facebrick surround
  centred y=7'-4", elm mantel at 5'-4". The brick centre is a bay centre on `W-M-E1`'s
  grid, and E1/E2 are mirrored about it at 4'-0"/10'-8", each RO 3 1/2" off the brick.
  No device sits on the brick (RC14/RC17 retired 2026-10-20). **The firebox sill NO LONGER shares the east row's 2'-8" line**
  (2026-09-11): the owner reversed that morning's decision to raise it and it is back at
  **24" AFF**, so the one-datum-four-openings argument is retired and the fire does not
  column with `WIN-M-LIV-E1`/`-E2`. That is a preference call overruling a design argument,
  not a correction of one — the record and the cost are in `plan/electrical.py`'s
  `EQ-M-FIREPLACE` block and `plan/storeys/main.py`'s `W-M-FIRE-*` block; do not restore 32"
  without asking. `notes/east_breast_bearing.md` carries the bearing and the joist pockets —
  **`haus check` grades ONE thing about this panel and only one**,
  `structural.through_deck_clearance` (the pier/joist gaps and the bearing under the piers).
  Nothing grades the ties, the lintel, the mantel hold-down or the heights
  (`jurisdictions/minnesota/coverage.py` disclaims R1001-R1004).
  - The firebox is **seven walls, not one**: `W-M-FIRE-STUB-S`/`-M`/`-N`/`-PLINTH`/`-JAMB-S`/
    `-JAMB-N`/`-HEAD`, all `FIREPLACE_BRICK_WYTHE`, NONBEARING, stacked on x=35'-1 11/16" with
    **its own `open_end` node pair each** (a shared node collapses every junction polygon it
    touches). Masonry opening **29 1/2" x 24"** (sill 24" AFF, head 48" AFF) is the
    gap between elements, not a subtraction from one; elevations off the +15/16" finished
    floor: STUB -13 7/16"→+15/16", PLINTH →24 15/16", jamb piers →48 15/16", HEAD →64 15/16".
    - **2026-11-05: THE POCKET IS 9 5/8" NOW.** `W-B-E1/E2` are a 10" pour (`BASEMENT_10`) and
      the wythe lies tight on W-M-E1's 1/2" gwb (axis x=35'-3 11/16", face 35'-1 7/8"), still
      on the pour bar 1/8". The tie gap is gone; ties screw through the gwb. The insert must be
      INFRARED (owner) and no deeper than 9 5/8": the ClassicFlame 042 family (28"/26"/23")
      and TURBRO INF23/26 fit; none found is fanless. Read the bullet below with that in mind.
    - **THE OPENING IS 24" HIGH AND THE POCKET BEHIND IT IS 11 1/2" DEEP, BOTH SINCE
      2026-09-20, AND THE DEPTH IS THE REASON FOR THE HEIGHT.** `AO-M-FIRE-NICHE` is a BLIND
      `RoughOpening` (the schema's first — `RoughOpening.depth` + `depth_from`) 34" x 25"
      x 6" into `W-M-E1`, centred on y=7'-4"; 6" past the gwb face is 11 1/2" off the brick
      face, which is the building's hard ceiling (3 5/8" brick + 1 7/8" tie gap + 1/2" gwb +
      5 1/2" cavity, stopping at the sheathing's inner face). **Deeper means moving the panel
      west off `W-B-E1`'s pour and onto the joists at 236 plf against a 50 plf limit —
      REFUSED.** What the depth buys is SUPPLIERS: at 4 1/2" of recess every unit on the
      market that fits was an Amantii, at 11 1/2" it is roughly ten brands and the infrared
      tier is among them. **Depth buys brands; width buys nothing** (brand coverage is flat
      from 29 1/2" to 36"), which is why the width did not move and the 8" whole-brick piers
      survive. Height followed so the hole and the appliance agree, and 24" is the value that
      lands the head on a course line — **18 courses exactly**, retiring the deliberate cut
      course, with the spandrel to the 64" mantel exactly 6 more.
    - The pocket is 34" wide against the appliance's 29 1/4" RO **on purpose**: the 2 3/8"
      strip each side is where `ED-M-FIRE-RC` goes, and the 29 1/2" masonry aperture laps the
      framed edge 2 1/4" a side so none of it shows. It costs no extra stud — 30" and 34"
      both break the studs at 96" and 112" and leave the kings at 80"/128" —
      and `structural.door_framing_module` is suppressed for it in `preferences.toml`
      because the station is the PANEL's, which sits on a bay centre by design.
    - **A blind RO is invisible to four checks by design** (`wwr`, `energy_load`,
      `reveal_alignment`, `truss_wall_opening_support`) and takes no sheathing or cladding
      deduction. It still REMOVES STUDS, so the stud solver frames it normally.
      `integrity.blind_opening_depth` is a load-time ERROR on a depth that reaches through.
    - **The ELEVATION no longer punches a hole for a blind bore, and that is correct but not
      obvious.** A wall's elevation silhouette is the union of every layer's projection, so a
      recess whose back layer is whole closes up: what a viewer sees is a recess, not
      daylight. The two hydrant bores reach the south elevation through their own symbols
      now rather than through a void. The outermost layer IS still cut — `test_e11_wall_
      penetrations` pins both halves.
    - **The buried stub is THREE PIERS since 2026-09-19 and the joist pockets are the gaps
      between them** — the same idiom one level down. `FO-M-FIRE` is RETIRED: the premise it
      was framed on ("the brick cuts the joists short of their bearing") was never true, the
      brick is 3 5/8" thick and stands 2 1/2" clear of a 5 1/2" mudsill, and `FS-M-EAST`'s
      joists run CONTINUOUS through the panel. Piers at y 65 7/8"–78" / 82"–94" /
      98"–110 1/8" (since the 2026-10-16 move), two 4" pockets on joists 005 (y=80") and 006 (y=96"). Clearances
      5/8" / 3/4" / 3/4" / 5/8", graded by `structural.through_deck_clearance` against a 1/2"
      threshold; the 5/8" pair is residue of a 44 1/4" panel on a 16" module, not a chosen
      margin. Gone with the opening: a 2-ply LVL header, four full-span 17'-11" trimmer plies,
      two LUS, two HHUS410 and the I-joist web stiffeners — and with them the joist maker's
      header table, the one outstanding document in the detail. **The subfloor cut round the
      piers is DERIVED** (`resolve/through_deck.py`, decision #78); nobody authors it. The
      pockets stay **open and un-mortared** and the plinth wants a **bond break** over each.
      **Do not widen them past ~4 1/2"**: TMS 402's pier/column line is 3t = 10 7/8" and the
      12" middle pier has 1 1/8" of room.
    **The 8" the plinth lost went into the HEAD, not into the panel** — `W-M-FIRE-HEAD` went
    11 3/8" -> 19 3/8", and **back to 16" on 2026-09-20** when the opening took 3 3/8" of it.
    The rule is the same both times and it is the one to hold: the panel TOP never moves. It
    is 64 15/16" absolute, so the mantel stays on the brick. Brick 20.4 -> 19.6 SF (the pier split, 8" of width out of the buried
    course) -> **18.9 SF** (the taller opening). Sill is 9 modular courses exactly; zero cut
    closers on the visible 45 1/2" opening; the head is **18 courses exactly** at 48" AFF.
    Steel angle lintel, not a rowlock, and since 2026-09-20 it bills by the foot of its
    section out of `prices.toml`'s `[steel_members]` instead of $0. **The $/SF brick rate
    deliberately does not drop** — a mason bills the panel on a job this small; re-rating down
    would deduct twice. It no longer claims to contain the lintel, which with a real steel row
    would have been a double-count.
    - It was a deliberate CUT COURSE at 16.7 courses until then, and the reason is worth
      keeping: the opening was 20 5/8" and sized to a TRIMLESS appliance set FLUSH in a 4 1/2"
      recess, so the brick opening WAS the appliance's frame and a course line would have left
      ~1" of daylight over it with nothing to hide it. In an 11 1/2" pocket the unit sits
      BEHIND the aperture, so the same difference reads as a shadow inside a four-sided brick
      reveal. **An aperture that reveals is more forgiving than an aperture that frames** —
      that is what the depth bought, and it is why the coursing became reachable.
  - **The surround is laid in the court's BROWN blend and WASHED WHITE, since 2026-09-13.** It
    ordered `white-brick` until then, which was never a designed choice — the Material was
    sourced to the retired porch parapet and `brief.md` says only "white metal skin". One blend
    house-wide removes a third cube of special-order brick against ~21 SF of need (~53 SF never
    laid), its 1.5-2x premium and lead time, and a second colour for the mason to lay to a line.
    **The estimate moves $0 on brick** — both rows price $/SF of face laid, so the cube arithmetic
    is off-model; do NOT re-rate the material half down to "book the saving".
    - **The wash is the LAST layer, and this is the trap.** These five walls are their own
      `open_end` node pairs, find no closed walk, take outward sign +1, and are authored S->N — so
      layer 0 lands EAST, against `W-M-E1`'s studs. `layers=(brick, wash)`. Nothing grades it:
      `advisory.cladding_side_mismatch` inspects CLADDING layers and this assembly deliberately
      has none. `test_masonry_finish.py::test_fireplace_wash_faces_the_room` is the only guard.
    - `LayerFunction.FINISH`, **not** CLADDING — CLADDING would drag a brick panel standing inside
      a conditioned room into the Glaser scope. Both are in `_BILLABLE`, so billing is identical.
      **No `ControlLayer.VAPOR`**: a silicate wash is ~80 perms, the opposite of a retarder.
    - Accepted render loss: the washed face reads as a flat near-white plane, not coursed brick
      (the wash is not in the masonry family). Coursing still shows on the 3 5/8" reveal returns.
      Do **not** reach for `Wall.layer_materials` to fix it — `resolve/topology.py` substitutes on
      the *resolved* layer, so the BOM row would follow it back to `white-brick`.
    - Sequencing, and it is real — and it got EASIER on 2026-09-20 rather than harder. The
      wash stops at the reveal returns and goes on **before the appliance is set**, or is
      masked. That used to be tight because the Amantii BI-30-XTRASLIM was **trimless** and the
      brick ran to its glass edge; the appliance now sits 1 7/8" BEHIND the aperture in an
      11 1/2" pocket, so the wash line and the appliance no longer meet at all. The mantel goes on **after the wash cures**; its hold-down
      blocking is still pre-brick. Mineral silicate on brick is non-combustible, so no clearance
      number moves.
    - Geometry: the wash is a coating and takes no depth, so the panel is the 3 5/8" brick,
      centred where `notes/east_breast_bearing.md` worked it.
  - **The appliance is a ClassicFlame 28II042FGL infrared insert since 2026-09-20, and it is
    CORD-ONLY on purpose.** It replaced the Amantii BI-30-XTRASLIM, which was fan-forced and
    sole-source at the old 4 1/2" recess. The pocket carries **both** a hardwire J-box and
    `ED-M-FIRE-RC`, a recessed receptacle, on the one dedicated 20 A `CKT-FIREPLACE` — owner's
    call, and the thing that makes "can it be hardwired" stop being a selection criterion.
    **Never convert this unit**: its safety story IS the Safer Plug thermal-sensing plug, so
    hardwiring it removes the listed device. Its genuine CSA certification is the other half
    of why it was picked over the cheaper Innoflame 28" (kept as the named alternate, and the
    route back if a hardwire connection is ever required) — that one says "CSA" with no file
    number, which is the one thing in this selection that could fail at plan review.
    **Confirm the published cutout against the delivered body before the mason lays the jamb
    piers.** `ED-M-FIRE-RC` is **not** a 210.52 wall-space outlet and must never be credited as
    one — `electrical.receptacle_spacing` cannot tell, because it accepts a device within 0.5 m
    of a room's clear face regardless of side, and this one is inside a firebox.
  - **The lintel is `BM-M-FIRE-LINTEL`, a `Beam`, since 2026-09-11** — it was prose in three
    files and an element in none. There is no lintel type in the engine and
    `FIREPLACE_BRICK_WYTHE` carries no `MasonrySpec`, so a `Beam` (free-string `size`, two
    ends, a span) is the closest honest schema. It runs `N-M-FIRE-JS-S`→`N-M-FIRE-JN-N`, the
    whole 45 1/2" panel, so 8" of bearing lands on each jamb pier and no node had to be
    invented; `top_elevation` puts the horizontal leg on the jamb tops at the opening head,
    with the vertical leg in `W-M-FIRE-HEAD`'s bed joints. Piece is an
    **L3-1/2 x 3-1/2 x 1/4 A36 HDG angle**, `size="L3.5x3.5x0.25"`: the AISC decimal spelling
    `cross_section` parses as an angle (`"L3-1/2x..."` falls through to a rectangle). It bills
    by the LINEAL FOOT from `prices.toml`'s `[steel_members]`, keyed on that section string;
    `takeoff/steel.py` takes it OUT of `structural_solids` so nothing bills twice.
  - `FO-M-FIRE` is **RETIRED (2026-09-19)** — see the pier split above. Its two live engine
    traps are salvaged onto `FO-M-ERV-OA`'s note. The first (a trimmer ply centred on the
    opening edge, half inside the hole) is fixed since 2026-09-25 — framing stands outboard
    of the outline, and a `FloorOpening.lining` steps it back further. **`header_size` branches
    on `w_ft <= 4.0`**, so 48.0" arriving as `4.0000000000000009` after a metre round trip
    takes the wrong branch silently. (`haus check` grades floor-opening headers at EIGHT feet,
    gated on a sawn-joist profile, so an I-joist opening draws the same header at any span.)
  - The mantel is `FURN-M-FIRE-MANTEL`/`FT-MANTEL-ELM-46` (American elm, `elm-mantel-12q`,
    since 2026-10-16; walnut before), a wall-mounted placeable
    (`FURN-B-PLAY-TV` idiom), 45 1/2"x11 1/2"x2 1/4", meant to sit 64"–66 1/4" AFF on
    `W-M-FIRE-HEAD`'s top (`depth` DELETED so `_carcass_depth_m` inherits from the type).
    **`Mount.elevation` IS OFF THE ROOM'S FINISHED FLOOR, and the guide said the opposite
    until 2026-09-11.** `resolve/placeables.py::_floor_elevation` returns
    `room_finished_floor_elevation(...)` and `resolved_mount_elevation` adds the mount to it;
    the subfloor plane it also resolves is only what a CEILING mount hangs from. So the
    authored `inch(64.9375)`, written for the old subfloor reading, resolves to **65 7/8"
    absolute — the mantel would float 15/16" OFF the brick, at 0 FAIL**. **Fixed the same day:
    `plan/placeables.py` now authors `elevation=inch(64)`**, and the comment block there that
    argued for the subfloor reading is rewritten rather than deleted. `EQ-M-FIREPLACE`
    was always authored on the correct reading (`inch(24)` = 24" AFF, landing exactly on the
    plinth top), which is how the two were told apart. `work_surface` is UNSET, not False, to stay out of NEC 210.52(A)'s
    wall-space rule. `[allowances] finish-fireplace-mantel-walnut` is **deleted** (not
    zeroed) and `[placeables] "FT-MANTEL-ELM-46"` carries the scope instead — an unpriced
    type is silently dropped from the bill.

- **Knee band — GONE.** East/west knee walls are 1 1/2" rafter plates now with no glazing,
  so `WIN-A-W-S`/`-N` and `WIN-A-E-S`/`-N` are deleted; those facades stop at the second
  storey (two storeys there, three on the gables, per
  `test_each_facade_block_grid_is_one_grid_on_every_storey`). The stair well's east edge
  lost its guard with the wall, so `RL-A-STAIR` gained a 3'-0" east leg (`code.R312_1_guard`).

- **Head lines.** West face: the main storey's 27" units head on one 6'-0" line off a 3'-0"
  sill; the second storey's three head at 6'-9 1/2" (27x54 on 2'-3 1/2", centre 1/2" over
  4'-6", the nearest a 24" girt module allows).
  **The 14" family does NOT — it holds the 4'-6" CENTRE line instead (owner, 2026-09-12).**
  Four leaves (`WIN-M-BATH1-W`, `WIN-M-MUD`, `WIN-S-VANITY-W`, `WIN-S-BATH-W`) came off a
  4'-0" sill onto **3'-6"**, so they head at 5'-6". The arithmetic is exact and is the whole
  reason: a 27" unit spans 36"..72" and is centred at 54"; a 24"-tall unit at a 3'-6" sill
  spans 42"..66" and is centred at 54" too. At 4'-0" they shared the head and stood 6" high
  of that centre, leaving a deep blank sill under each small unit. **A 14" unit on this face
  is dimensioned from the centre line, never from the head line** — and the 27" units did not
  move. Pinned by `test_the_west_facade_stacks_five_two_storey_window_columns`.
  South face shares a 2'-8" sill.
  **The north second storey is a ROW, not a head line**, and this entry claimed otherwise
  until 2026-09-10. `WIN-S-HALL-N`/`WIN-S-STAIR-N` are **WT-2748 at a 3'-4" sill**, heading
  at 7'-4" — the highest heads on the storey, 4" over the east row. (They were never on the 6'-0" line: commit `5487fd79` had put them at a
  3'-6" sill and a 6'-6" head with no note.) **A 48" unit cannot satisfy either half of the
  NEW-OPENING RULE on a 24" module** — the head half wants a 24" or 48" sill, the sill half
  wants 27 1/2" or 51 1/2", and they never meet, so every exact hit on offer drags a sliver
  with it for no net board saving. The rule's real intent is no redundant board, so this
  pair sits CLEAR of the courses instead, in the 2'-10 1/2"..3'-5" band; 3'-4" is its top
  even inch and it took `test_truss_girt_courses.py` from 33 slivers to 31.

- **Gables** read symmetric about the ridge before answering to anything below. The north
  gable is symmetric at **12'-0" / 24'-0"** (144"/288", both stud lines, mirrored about the
  18'-0" ridge — see **Columns** for why those stations also stack the second storey).
  **The rake is binding here and holds by 6 1/4"**: outer jambs land 130 1/4" from their
  eaves against the 124" a 5'-0" head needs; `structural.truss_wall_opening_support`
  confirms both jamb pairs bear on an outrigger within 1", and there is no third bay
  outboard — **this pair cannot move out again without a shorter unit.** The pair is
  **WT-2736** since 2026-09-10 (30x36 read too square), matching the second storey's new
  27" width so the stack is a column of one width, the attic unit simply 12" shorter under
  the rake. It could not grow taller with the pair below: a 48" unit here needs 148" of run,
  and buying the height off the sill instead lands under R312.2's 24".
  Recheck before any further move: the vent riser is 11 1/8" clear of `WIN-A-N1`'s west
  jamb (`mep_venting.py`), the PV junction box 6 1/2" clear of its framing bumper
  (`electrical.py`) — both widened by the narrowing, and a rewidening spends them back.
  `WIN-A-N1` (hosted on `W-A-N2B`) has RO 10'-10 1/4"..13'-1 3/4", clearing the x=10'-0"
  split by 10 1/4";
  at x=12'-0" it fronts `FO-A-HALL`, daylighting the stair void rather than a room — an
  amenity, not a code problem.
  **The south gable carries FOUR openings**, mirrored about x=18', reading west→east S2,
  JUL-W, JUL-E, S3. Tags gap at S1/S4 rather than renumber (would break the surviving units'
  GlobalIds):

  | station | tag | type | head | outer jamb | allowed | margin |
  |---|---|---|---|---|---|---|
  | 11'-4" / 24'-8" | `WIN-A-S2` / `WIN-A-S3` | **WT-1424-FIX** (14x24) | 4'-8" | 129" / 128" | 116" | ✓ 12" |
  | 16'-0" / 20'-0" | `WIN-A-S-JUL-W` / `-E` | **WT-2754** (27½x54) | 7'-2" | 178 1/4" | 176" | ✓ 2 1/4" |

  One 2'-8" sill under all four, heads stepping with the rake. Juliets hold a 20½" clear
  bearing pier under `RB-HOUSE`'s south bearing point (14" required).
  **The corner pair (`WIN-A-S1`/`S4` at 3'-4"/32'-8") is deleted, and its 8" column miss**
  (against the 4'-0"/32'-0" column below) **is permanent** — at 6:12 there's 21 1/2" of roof
  over the floor there, a 14" RO must sit on a bay centre, and every south column below is
  on a stud line. **Do not "fix" that 8" by moving these two** — it trades a clean framing
  module for a header the rake will not take.
  The mirror about x=18' is the rule that actually governs a gable, and the one thing that
  has survived every position tried here.

- WT-1424 is still used wherever a bigger unit won't fit — chiefly the mudroom. Under the
  south rake it handed off to WT-1448, then WT-1436, and is back on WT-1424 (→ DESIGN-LOG.md).

- **Tempered twins.** `WT-1424-FIX-T`, `WT-2736-FIX-T`, `WT-2748-FIX-T`, `WT-2748-T`,
  `WT-3036-T`, `WT-3048-T` match their parents
  in every dimension, differing only in glass, for the ten R308.4 units (wet room, within
  24" of a door, within 60" of a stair). Not width families — no facade/framing rule sees
  them; adding a tempered unit is a retype, never a move. All three glazed *door* types are
  tempered outright (R308.4.1 has no location test).

- The east bearing wall (`WIN-S-BED1`/`BED2`) takes the standard bearing cap — 27½"
  (`WT-2754`/`WT-2754-T`), same rule as every other bearing wall. An earlier 30" exception
  here was tried and reversed (→ DESIGN-LOG.md). Lesson: when a width cap looks like it
  forces an R303.1 area failure, check height before moving the cap — area is width x
  height.
