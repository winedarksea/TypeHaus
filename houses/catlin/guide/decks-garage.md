# Decks and the garage

House facts that must stay true. Reasons and rejected options: `DESIGN-LOG.md`, same section titles.

## Decks and the garage

- **Every exterior deck's plank is the floor system's own sheet, no exception.**
  `FS-SG-PORCH` (composite, 3bf2f48) and `FS-SG-BALCONY` (aluminium) carry their boards as
  `subfloor=DeckLayer(...)`; the old `SL-SG-PORCH`/`SL-SG-DECK` slabs beside the framing are
  gone, and both planks bill by the square foot in `[sheet_goods]`, not by the cubic yard out
  of `[concrete]`.
  - **`FloorSystem.subfloor_outline`** is an authored sheet polygon that can replace a floor
    system's derived joist-field corners (for a plank that oversails its rim). Bound it
    against `[framing] bearing_plan_tolerance_in` (8") with `structural.subfloor_oversail` —
    past that the uplift pass FAILs members under the deck, reported nowhere near it.
    `sheet_goods_takeoff` reads `deck_outline` for sheet area; `ceiling_below` keeps the
    framed extent. (→ DESIGN-LOG.md, "Decks and the garage")
- **`PT-BW-1..4`, `SL-BW-DECK`, `GL-BW-ROOF`, the polycarbonate canopy glazing, `RL-BW-WEST`, `RL-BW-SCREEN`, `BM-BW-FW`, `PT-BW-CE`/`-CNE`
  and `_EW_FT`/`_GLAZING_CENTER_X` no longer exist.** `BM-BW-RW`/`-RE` DO — the tags are
  deliberately reused for the canopy's two roof headers, on the same bearing lines. The
  landing is `FS-BW-FLOOR` on six piers. **`PT-BW-T1W..T4E` and their
  footings are gone too** (2026-09-10): eight 42" piers laid out running EAST from the stair
  foot while the flight runs WEST, so every one stood under open ground. The tiers are
  `carriage="cast"` — four `Slab` tiers, `SL-BW-TIER1..4`, wedding-caked on a compacted base
  and cast as one stepped placement in the flatwork visit (concrete kept over wood/brick,
  2026-11-03) — so **no member of `ST-BW-ENTRY` is a stringer or a rim**; only its treads resolve, and
  they exist because every code rule grading a flight measures them, not because anything
  bills them. See `notes/north_entry_structure.md`.
- **The garage wall was rebuilt; both the garage wall and its roof are current.**
  `GARAGE_WALL_2X6` is **2x6 @24" o.c. / 2" ccSPF in the bays / 7/16" taped ZIP / 7/8" corrugated
  exposed-fastener panel**, trusses at 24" o.c. to match (`GARAGE_ROOF`, framing factor
  0.0625 = 1.5/24 — the two must move together or the R-38 blow is under-credited).
  `RM-GARAGE` is `conditioned=False`, exempt from `code.energy_prescriptive`,
  `building_science.condensation`, and the MN prescriptive table.
  - Whole-wall value is **R-13.2** with `CavityFill` present — a bare SPF-over-cavity read
    of R-14.3 is a modelling bug, not the real wall. (→ DESIGN-LOG.md, "Decks and the garage")
  - **The taped 7/16" ZIP is the WRB and air barrier (2026-11-18).** Minn. R. 1309.0703 subp. 2a
    rewrites R703.2 with no accessory exception, so the old "IRC exception" never applied here.
    The `sheathing` layer carries `{AIR, WATER}`; the cavity ccSPF `{AIR, VAPOR, THERMAL}`.
    `TR-CATLIN-GARAGE-OPENING`/`-WINDOW` name `sheathing-ext` for air and water and `stud-cavity`
    for vapour and thermal; bucks still go in before foam. GP ForceField 7/16" is the framer's
    alternate (own tape, never mixed). OSB behind ccSPF is a deliberate garage-only exception:
    unconditioned, low drive, the facer keeps wetting out and it dries into the flutes.
  - **No furring; the 7/8" corrugation is the rainscreen itself**, drained by ~192 LF of
    closures (`[allowances] envelope-garage-corrugated-closure-strips`), vented at the base,
    solid at the head, priced there and not through `bug_screen:GARAGE_WALL_2X6` (reads 0 SF
    for a corrugated wall). Do not author a 7/8" airgap layer to "activate" that row — it
    would add 7/8" on top of the existing cladding and move both wall faces.
  - `GARAGE_GAP_FT` is **4.71875** (was 4.6875) — do not recess the sheathing to hold the
    cladding face still, since the wall's `alignment` always puts whichever sheathing it
    carries on the node line.
  - **No 16" stud zone at the overhead door.** The ridge runs N-S (`W-G-E`/`-W` bearing); the 16'-0" opening is
    carried by its own 2-ply 14" LVL on solver-sized jamb packs — `FramingSpec.spacing` lives
    on the assembly, so a closer-spaced zone would need a whole second assembly.
  - Openings re-stationed onto the 24" grid: `WIN-G-N1` 1'-5" -> 2'-5", `WIN-G-S1`
    21'-5" -> 20'-5", `SERVICE_DOOR_OFFSET` 5'-10" -> 6'-6" (leaf centre x=8'-0"). `D-G-OVERHEAD`
    stays at 4'-0" — every legal station makes the two brick piers 5'-0" and 3'-0", so its
    `structural.door_framing_module` suppression stays in `preferences.toml`.
  - The 16 garage-wall `S-5-N` seam clamps are gone — a corrugated panel has no nail-strip
    seam; corner uplift is the panel's own 640 face screws. The garage ROOF keeps its 12
    `S-5-N` clamps (still nail strip). `GARAGE_WALL_WIND_CLAMPS` survives as an empty list,
    and `standing-seam-nailstrip-26`/`zip-r` keep $0 price rows (the `glazed-green-brick`
    convention).
- **The overhead door faces north; the garage sits at x 6'-0"..30'-0" (centre x=18'-0"),
  2026-09-07.** `GARAGE_X_WEST`/`GARAGE_X_EAST` are published beside the two y lines; stem,
  slab, and landing derive from them. Footprint did not rotate — windows stay on `W-G-W`,
  `D-G-SERVICE` on `W-G-S`. (→ DESIGN-LOG.md, "Decks and the garage")
  - `D-G-SERVICE` keeps its east jamb at **x=9'-7"** since 2026-10-25 (`SERVICE_DOOR_OFFSET`
    0'-11"): the stock 32in leaf is in a 34in RO at 6'-9"..9'-7". **The
    "24-inch steps" rule that held it there was the house's own invention** — the engine
    grades how many studs an opening interrupts, and the only hard bound is the corner pack
    (x 6'-0"..6'-3 5/8"). The selected MMI unit uses its published 34 x 81.5in RO; frame it
    to that size and set the unit by normal prehung practice. The leaf sweep passes for a
    hinge-pivot inset of 1/2..2in off the west RO edge; flush fails. `DoorType.width` is the
    32in nominal leaf and `rough_opening` the published 34in RO (decision #96; outswing note §2).
    `D-M-ENTRY` still cannot move (its east jamb is 6" west of `N-M-N2`, the
    bearing tee). `code.R311_3_exterior_landing` passes both on a 3'-7" deck (x 6'-0"..9'-7").
    **Do not answer anything here by moving the garage back.**
  - **No interior landing since 2026-10-13.** `D-G-SERVICE` swings OUT, hinged on the west
    jamb, so R311.7.6's exception waives the top landing (no door swings over the stairs).
    `FS-BW-GARAGE`, `BM-BW-FC`, `BM-BW-LAND-HDR`, `PT-BW-IC`/`-IE` and their ABU44s,
    `CN-BW-HGR-FC`/`-FE` and `RL-BW-GARAGE-E` are all retired (uids not reused). `BM-BW-FE`
    is now a short 3-ply edge beam ending at the garage seat beam, so nothing crosses the stem.
    The reading, the AHJ confirmation item and the stringer-seat hand check are in
    `notes/garage_service_door_outswing.md`.
  - **The stem's finished inside face is x=6'-11 5/8", not 6'-11"** — GARAGE_ICF_6's 5/8"
    `gwb-stem` board is on the ICF from grade up. `ST-G-SERVICE`'s start in
    `plan/storeys/garage.py` carries it. The ledge on the stem
    top under the framed wall's gyp face (6'-6 3/4") is 4 7/8", accepted (owner).
  - **`LANDING_EAST_FT = SERVICE_RO_EAST_FT` (9'-7") had to move in the SAME commit as the
    door**, not the separate one the plan asked for: `FS-BW-FLOOR`'s 12" o.c. joist grid puts
    a joist at 9'-3 3/4", inside the new east carrier, until the field's east edge follows the
    deck edge in. Seat beams span 3'-7"; `STAIR_FOOT_X_FT` is 15'-7", and walk leg C's
    west edge derives from it. (The 9'-3 3/4" joist conflict was with the retired east carrier.)
  - **`ED-M-ENTRY-LT`/`-SW` exist because the narrowing exposed a false PASS**:
    `code.R303_8_exterior_stairway_illumination` had been satisfied for `ST-BW-ENTRY` by
    `ED-M-PANTRY-LT` — a wall light INSIDE the pantry, 3'-10" from the tiers in plan through a
    wall. The sconce is on `W-M-N2`'s bay centre at x=11'-4", 6'-4" up; its switch is the
    east gang of the mudroom's 3-gang plate on `W-M-MECH-S` (R303.8.1 wants it inside the
    dwelling, not in the garage).
  - `EQ-M-HP3-OD` sits at x 12'-4"..15'-2 3/8", `SL-M-HP3PAD` at x 12'-1"..15'-5", clearing
    12 11/16" to the nearest glass (Gree's 12" lesser-side minimum); the front walk's west
    edge is x=15'-9". Nothing grades an Equipment against a deck or clearance envelope, so
    check any future move by hand. **HP3's y-axis clearances are short and it's a deferred
    owner decision** — Gree wants 12"/6'-6", this position has only 8"/25 11/16", and the
    48 1/2" slot can never give more. `params/hp3_pad.py::_BACK_CLEAR_IN` is the only record;
    no check flags it. (→ DESIGN-LOG.md, "Decks and the garage")
  - `EQ-M-HP1-OD` moved 7'-10" west under the open-ended canopy on 2026-10-02 (owner assumes
    Gree accepts that configuration). Centre x 26'-9 1/2", north discharge, 6" rear gap,
    12" service gap to PT-BW-PE and 57 15/16" to the garage wall. Its pad, stand, anchors
    and drainage outline follow; walk C meets the pad on its west, north and east edges as
    one continuous pour. Defrost drains north onto the walk, with 42 3/4" of paved passage
    beyond the pad. ED-M-HP1-DISC stays at x 32'-5", with its 30" × 36" working strip now
    clear. `plans/hp1-canopy-siting-study.md` records the assumption and geometry.
  - `ED-G-SW`/`ED-G-EXT-SW` are at x=10'-8"/10'-2", east of the king, at 76" over the slab
    (a garage device's `Mount.elevation` is off the SLAB), so they can be reached from the top
    tread. They were at 80" while the landing stood 34" up. `ED-G-LT3` is over the flight.
  - `notes/garage_orientation_lot.md` is the revert recipe; a south-lot revert must also flip
    `SetbackSpec` edges 0 and 2 (deliberately untouched here).
- **The 16' overhead door needs no portal frame, and `OVERHEAD_DOOR_OFFSET` is a GRADED
  fact now** (2026-09-22). Its two 4'-0" piers are 48" against Table R602.10.5's **35"**
  (CS-WSP, 84" adjacent clear opening, read at the more onerous of the 8' and 9' columns for
  an 8'-4" wall). At 3'-0" the piers would still clear by 1"; below that the garage adopts
  Method CS-PF (R602.10.6.4) and its portal-frame straps and anchorage. The door's
  suppression of `structural.door_framing_module` is untouched and unrelated.
  - **The SW corner takes a third hold-down.** `D-G-SERVICE` sits 11" off it, so `W-G-S` has
    no 24" return to give `W-G-W`'s 29" end panel and that end meets R602.10.7's end
    condition **2** instead: `CN-G-BWHD-SW`, an STHD14 cast into the ICF-6 core (ESR-2920's
    6" stem row, 3,065 lb). The alternative is moving the service door another 13" east, which drags
    the landing, both carriers, two backing bands, three lighting stations and a section cut
    with it. The same 29" panel IS the return the SOUTH line's end uses — the corner is
    short in one direction only.
  - `W-G-E` and `W-G-S` are each drawn as **two** panels: R602.10.2.3 asks a line over 16'
    for not less than two, and the sheathing is continuous either way.
- **The garage has no wainscot; its base skin is a uniform 24" band on the ICF stem, all
  four walls (2026-09-03 deletion).** `GARAGE_BRICK_WAINSCOT`, `GARAGE_ICF_6_BRICKLEDGE`,
  `off-white-brick`, and both `_BRICKLEDGE` dicts in `params/foundations.py` are deleted
  outright (not kept unreferenced) — revert via git history, not a one-line `assembly=` swap.
  - `GARAGE_ICF_6`'s `coil-gap`+`coil-ext` band always ran behind the former wainscot, so the
    deletion cost nothing structural: **156.2 SF unchanged** that day (162.7 SF since
    2026-09-11 — the service door's stem gap closed, which is added band, not restored
    wainscot). (→ DESIGN-LOG.md, "Decks and
    the garage")
  - Stock sheet stays **48"x120" at 0.040-0.050" gauge** — a 48" sheet rips into two 24"
    bands with no waste, so the heavier sheet costs nothing extra per SF over 24" trim coil.
    Second best on supply failure: 0.024" heavy-gauge 24" trim coil. **Never 0.019"** — takes
    a permanent shovel dent. (→ DESIGN-LOG.md, "Decks and the garage")
  - `STEM_TOP_Z_FLASHING` (`plan/storeys/garage.py`) is five `DRIP_FLASHING` runs, 80 LF,
    broken only at the overhead door's stem gap (the service door's gap closed 2026-09-11;
    `TR-G-STEMZ-S2`/uid `8JZR6X0A4X` retired). One counter-clockwise loop, every run
    `back_side="left"` so each wall's inboard normal puts the turn-down outboard. **Nothing grades
    `back_side`** — get one wall wrong and the drip points at the wall at 0 FAIL.
    `test_garage_base_skin_is_the_stem_band_alone_and_its_top_is_flashed` pins it; confirm in
    the viewer too.
  - **Steel over aluminium; no check grades it.** `corrugated-panel-24` is PVDF Galvalume;
    the band and the stem-top Z under it (`aluminum-flat-pvdf`) are Una-Clad aluminium in
    Matte Black, 0.050" and 0.040". Never let the panel touch the Z metal-to-metal
    (sealant/EPDM between), and never let the aluminium touch concrete or mortar. They are
    aluminium for chloride resistance at the plowed apron (`notes/exterior_darks.md`).
    `aluminum-flat-pvdf` on the Z, not `metal-flat-sheet`, is the whole enforcement.
  - `OVERHEAD_DOOR_OFFSET`'s 4'-0" has lost its defence (the asymmetric-pier argument died
    with the wainscot) and is now an open question — moving it drags the stem gap,
    footings, Z break stations, and a water-service sleeve. Left suppressed while undecided;
    **do not quietly re-decide it either way**. (→ DESIGN-LOG.md, "Decks and the garage")
  - `W-GF-S3` / `W-GF-N2` are a kept fossil (plain `GARAGE_ICF_6`, nothing stands on them) —
    the wall/room census tests pin the count so a cleanup can't un-split them by accident.
    `W-GF-S-DR` joined them on 2026-09-11: the service door's grade beam is full stem now, its
    two nodes PINNED at x 8'-3"/11'-9" (`_FOSSIL_SERVICE_OFFSET`) so `FT-GF-S-DR` stays over
    the hydrant crossing `SP-GF-S-HYD` names. Eight stem segments, no grade beam (`W-GF-N-DR`/`FT-GF-N-DR`, uids CGF105/CGF205, retired 2026-09-23).
- **The garage is white again** (all four walls `GARAGE_WALL_2X6`, `corrugated-panel-24` —
  24 ga PVDF Linen White since 2026-09-14, the same colour and gauge as the house; 412 psf at
  2'-0", and the wall coverage is **34-2/3"**, not the 32" roof figure the drawings used).
  `standing-seam-nailstrip-26-green` stays in the catalog, referenced by nothing — going
  green again is a one-line `layer_materials=` change. (→ DESIGN-LOG.md, "Decks and the
  garage")
  - **`Wall.layer_materials`** (`model/refs.py::LayerMaterial`) swaps ONE named layer's
    material on ONE wall, appearance only — thickness/function/framing/banding stay the
    assembly's. A typo in either half is otherwise silent; `integrity.wall_layer_material`
    FAILs on an unknown layer name or material tag.
  - Both renderers read a metal skin's colour from **`Material.paint_color`**; a bare `color=`
    is the drawing-hatch tone, not the paint.
  - Shared wall linings are rows in `plan/linings.py`; a door's sill package and a header's hole
    chart are `OPENING_DATA` rows (decision #217).
  - The gable triangle above a wall comes for free: `resolve/roof_edge.py` builds the
    wall→roof closure from the host wall's own layers.
- **The garage roof edge — fascia and ridge cap — is `metal-dark-exterior` (`METAL` in `plan/exterior_palette.py`), the
  house's exterior dark, across seven members: six fascia pieces plus the vented ridge cap.
  The two are named through DIFFERENT fields, kept in step only by this line and one
  assertion (`test_model_json.py`).**
  - Fascia (6 pieces: 2 eaves + 4 rakes) is named on `FasciaBoard` inside `_GARAGE_EAVE_TRIM`
    (`plan/storeys/garage.py`). Ridge cap is `Roof.edge_trim_material` on `RF-GARAGE`, which
    also drives the formed drip edge (`resolve/roof_trim.py::_edge_trim_material`) — so the
    garage's and canopy's `EaveDripEdge` legs (24 each) take the same dark as the cap and
    the fascia they lap. A spec'd `EaveDripEdge.material` would override it.
  - **Changing the accent colour is a two-place edit** — miss one and the cap and fascia
    drift apart, reading as a mistake.
  - Fascia substrate is formed metal over a wood nailer, not 5/4 cellular PVC — dark colour on
    PVC forces a solar-reflective coating that caps the LRV below a true dark. **The soffit is
    white pre-finished aluminium** (Gibraltar 4PVS16-WH) so the overhang doesn't read as a
    shadow; cheaper and more durable than cellular PVC. Vinyl at ~$18/12' is the fallback.
  - The colour is authored on the house `Material` (`color`/`hatch`); both renderers read it
    through `authored_colors` / `model.json`. No engine or UI table names a catlin tag.
- **The garage ICF stem is covered on both faces above grade.**
  - Inside: 5/8" gypsum banded from `GRADE` up (`code.R316_4`), continuing the board
    `GARAGE_WALL_2X6` already lines with.
  - Outside: `coil-gap`+`coil-ext`, Una-Clad PVDF aluminium, Matte Black (`aluminum-flat-pvdf`) from 2"
    below grade to stem top on a **1/4" vented standoff**, 316 stainless gasketed screws into
    the ICF webs. 162.7 SF, $813-1,627 (156.2 SF until 2026-09-11, when the service door's
    stem gap closed and 3'-6" of bare wall gained the band), the garage's entire base skin, flashed at the top by
    `STEM_TOP_Z_FLASHING`.
  - **The band and the Z stay two pieces** (owner, 2026-11-18): a one-piece band folded onto
    the ZIP and taped seals the standoff's only vent, under the Z's drip. The Glaser walk
    cannot see the difference, so do not reopen it on a clean check (→ DESIGN-LOG.md).
  - **The standoff is not optional and is not about drainage.** A painted sheet laid flat is
    0 perms — a Class I retarder on the cold side of the stem — and produces a real
    `building_science.condensation` FAIL. The 1/4" gap restores outward drying; delete it and
    the FAIL returns. (→ DESIGN-LOG.md, "Decks and the garage")
  - Both bands are banded, not full height; the band pushes the stem's exterior face 0.30"
    east (inside `_axis_match`'s 1/2" tolerance). **Do not recess the EPS to hold the face
    still** — that re-opens the old rain shelf.

- **A-580.3 is `TR-CATLIN-GARAGE-EAVE`** (derived details pack six to a shared sheet per
  condition kind, starred first, since 2026-12-05, `emit/draw/callouts.py`) (overlay `overhang-eave`, `notes/garage_eave_detail.md`),
  listed BEFORE `TR-CATLIN-EAVE` because transition matching is first-match. The sheet only
  names the derived fascia, soffit, drip edge and K-gutter the cut draws — no schematic metal.
