# Ease-of-construction review — catlin, 2026-11-28

**Scope.** The final catlin design, read for what a crew finds hard to build. It does not cover
repair or cleaning (separate reviews). Read against the owner's rules: practical first, fewest
differences, no cantilevers, shop-made duct last, retail parts and table rows over seals, one
off-the-shelf truss, layout movable (except the Bask area), exposed pipe OK in the mech room and
workshop.

**Sources.** `haus build/check/takeoff/engineering/millwork/schedule/inspections` on the
2026-11-28 working tree, plus counts read off the resolved model, `DESIGN-LOG.md` and the
house `CLAUDE.md`. `haus check`: 0 FAIL, 174 UNKNOWN, 16 advisory. All counts below are as
resolved on that date.

**Effect key.** **T** fewer trades or visits on site · **P** fewer custom parts/SKUs ·
**S** fewer sequencing dependencies · **W** less shop or field-fabricated work.

---

## 0. Headline numbers

| Measure | Value | Comment |
|---|---|---|
| Walls / wall assemblies | 188 / **45** | 29 assemblies serve 1-2 walls each |
| Connector solids / SKUs | 610 / **45** | three finishes of H2.5A, two of LTP4 and LS30 |
| Fastener SKUs (takeoff) | 31 | SDWS in four lengths |
| Window types / units | **19 / 40** | six width/height families plus T/TT/FIX/HP suffixes |
| Door types / leaves | **27** / ~40 | 13 swing variants across 24/30/32/36" |
| WC models / WCs | **5 / 6** | one wall-hung on a carrier |
| 36" shower kits | 3 different | for 3 showers |
| `WallBacking` bands | **144** | each one a different purpose and height |
| Girt standoff blocks | **1,215** three-ply 2x4 stacks | 1,287 TLOK08 screws |
| Floor joist products | 3 | TJI 230, TRIFORCE open-web, TrimJoist J12 |
| Header sizes | 9 | 2x4/2x6 flat, 2-2x6/8/10, LVL 9.5/11.875/14, 5.25x7 LVL |
| Engineered register | 31 items | 21 at the court (SG), 10 at the north entry, canopy and garage roof |
| Fabricated duct parts | 15 `DuctPartRow(fabricated=True)` + 4 plenums + mixing box + 2 rect elbows | |
| Cast-in items | 110 embedded connectors, 25 cast sleeves, Ufer | every one is a pre-pour hold |

Most of the house's difficulty sits in four places: the **court**, the **girt wall**, the
**fireplace** and **SKU sprawl** (connectors, doors, windows, WCs, backing). The rest is a long
tail of single-use details.

---

## 1. Do now (cheap, low-risk, mostly order-level or a re-type)

### 1.1 Connectors: one finish per exposure — P
- **Found.** `H2.5A` (26) + `H2.5ASS` (10) + `H2.5AZ` (8); `LTP4` (195) + `LTP4Z` (7);
  `LS30` (22) + `LS30Z` (32); four LUS variants (`LUS210SS`, `LUS210-3Z`, `LUS26-2Z`, `LUS28Z`).
  Each finish needs its own nail (SSA/SSNA vs HDG vs bright), so the nail list multiplies too.
- **Change.** Two finishes only: **interior/dry = G90**, **exterior or treated contact = SS**
  (ZMAX only where Simpson publishes no SS part). Collapse `LTP4Z` → `LTP4` where interior, or
  → SS where exterior; same for LS30/LS30Z and the H2.5A trio.
- **Effect.** About 6 fewer connector SKUs and 2-3 fewer nail SKUs. Fewer mix-ups at the
  framer's bucket, which is where wrong-finish failures start.
- **Tradeoff.** None structurally: loads are the same part's. Edit the `Connector.model` (and
  the derived-tie defaults) in the plan, and keep the treated-wood rule (decision #105).

### 1.2 Roof sheathing: one SKU — P
- **Found.** `RF-HOUSE` is 19/32" CDX (49 sheets). `RF-GARAGE`/`RF-BW-CANOPY` are 19/32"
  Structural I (28 sheets; the canopy/garage diaphragm needs it,
  `notes/canopy_garage_diaphragm.md` §3). That is two piles of the same-thickness panel on site.
- **Change.** Order the house roof as Structural I too, by swapping `material_ref` on the
  house roof assembly's deck layer.
- **Effect.** One roof panel SKU; no sorting at the drop. The upgrade only increases capacity,
  so no check moves. It costs a few dollars a sheet.

### 1.3 Stop specifying unstocked gypsum — P
- **Found.** Eight board SKUs: 1/2" regular, `gwb-ar`, `gwb-mr`, `gwb-c`, glass-mat; 5/8"
  regular, `gwb-x`, 5/8" MR. The log already says 1/2" paper-faced AR **is not stocked at
  retail** (DESIGN-LOG "Wall board policy").
- **Change.** Retire `gwb-ar` → 1/2" regular (or 5/8" regular where abuse matters: stair and
  mudroom). Check whether `gwb-c` buys anything now that STC is spent only on door-less walls.
- **Effect.** 1-2 fewer board SKUs, and no supplier hunt for a board nobody stocks.
- **Tradeoff.** AR is a durability upgrade, not code. The repair review may weigh it
  differently; on stair and hall faces, 5/8" standard-weight is a stocked middle ground.

### 1.4 Close the three point-load UNKNOWNs with a stud, not a calc — S
- `structural.point_load_on_plate`: `D-S-SUITE`'s jack (`W-S-C2B`) lands 8.1" off a stud in
  `W-M-C1`, and `D-A-HALVES`'s jacks (`W-A-C1B`) land 6.0" and 9.7" off studs in `W-S-C1`.
- **Change.** Add a stud or squash block under each jack in the wall below (the check's own
  hint). This is the `DU-M-ERV-R-LIVING` precedent (2026-11-19).
- **Effect.** Three permit-gate UNKNOWNs become PASS on a 2x6 offcut each. The framer would
  probably do it anyway, so the model should say so.

### 1.5 Name the 5.25x7 LVL out of the bill — P
- **Found.** `W-B-CS` (`D-B-SAUNA`) and `W-B-CS2` (`D-B-GYM`) carry a 5 1/4 x 7 LVL, the
  house's only member of that section. Every other interior bearing door header is
  `2-1.75x9.5 LVL` (7 of them).
- **Change.** If the basement head height allows the 2 1/2" deeper header (both doors are
  under TJI/truss fields with 8'-0 15/16" clear), re-type to `2-1.75x9.5 LVL`. Otherwise
  keep it, and note why at the element.
- **Effect.** One fewer engineered-lumber SKU on the order. One LVL size for interior heads.

### 1.6 Fastener lengths — P
- `SDWS22300DB/400/500/600` are four lengths for 458 screws. Where a joint's ER-192 row allows
  it, unify on 4" and 6". Read thread length first: the girt `TLOK08` lesson applies to every
  substitution.

---

## 2. Consider (real gains, needs an owner call or a design pass)

### 2.1 Fireplace: thin brick on board, not a bearing wythe — T, S, P
- **Found.** The surround is seven `FIREPLACE_BRICK_WYTHE` walls (`W-M-FIRE-*`). It bears on
  `W-B-E1`'s pour, which is why `W-B-E1`/`E2` are **`BASEMENT_10`** while the other nine
  segments are 8". It stands on three buried piers through `FS-M-EAST`'s deck, with a steel
  lintel `BM-M-FIRE-LINTEL`. The `framing/frame` visit is split around
  `task/masonry/building/masonry#piers` (framer → mason → framer). The insert is a cord-only
  **infrared** unit (`EQ-M-FIREPLACE`), so the brick does no fire-safety work.
- **Change.** A full-size brick-slip (thin brick, ~1/2") surround in the same brown blend and
  white wash, set by the tile setter on cement board over `W-M-E1`'s framing after drywall. The
  aperture stays, made as a framed return. Basement walls go all `BASEMENT_8`.
- **Effect.**
  - **T:** the masonry trade leaves the job (it is the only `masonry` takeoff line).
  - **S:** the framing pause and the pier/joist-pocket clearances (`through_deck_clearance`)
    go.
  - **P:** one form width for the whole basement, no lintel, no ties, no bond breaks, and
    `notes/east_breast_bearing.md` retires.
- **Tradeoff.** The look of a laid wythe at the reveal returns (slips come with corner pieces).
  The 11 1/2" pocket depth is unaffected: the panel is framed now. Read
  `east_breast_bearing.md` §§ on why the pour was thickened before deleting anything.

### 2.2 Girt standoff: one solid block, not three loose offcuts — W
- **Found.** Each girt crossing stacks three 3 1/2 x 3 1/2 x 1 1/2" KDAT offcuts to 4 1/2",
  clamped by one TLOK08. That is 1,215 stacks (about 3,600 loose pieces) across the
  `EXT_2X6*` walls, each placed by hand on a flat wall and held while the screw goes in.
- **Change.** Keep the detail (it is graded prescriptively, `structural.girt_fastening`) but
  make the block **one piece**: KDAT 4x6 (3 1/2 x 5 1/2) ripped to 4 1/2", crosscut at
  3 1/2" on a stop. The geometry is the same, so the model change is the `3-2x4:kdat` profile
  → a solid 4.5x3.5.
- **Effect.** About two-thirds fewer pieces to handle. A block that cannot shuffle while the
  screw is driven. One cut list.
- **Tradeoff.** It no longer burns offcuts: buy about 180 LF of 4x6 KDAT. Check that the
  ESR-1078 read does not depend on laminated plies (it should not: the screw clamps the stack).

### 2.3 Floor decks: two joist products, not three — P, S
- **Found.** TJI 230 (`FS-M-WEST/MECH/STAIR/EAST`, `FS-S-EAST`, `FS-ATTIC`); TRIFORCE OJ
  open-web (`FS-M-NE`); TrimJoist J12 (`FS-S-WEST`). That is three suppliers, three hanger and
  bearing rule sets, and two of them have a web layout still **assumed** (J12 panel pitch;
  TRIFORCE Warren pitch).
- **Change.** Put `FS-M-NE` and `FS-S-WEST` on **one** open-web product from one fabricator.
  Both are 11 7/8" at 16" o.c. on 18'-0" bearings, so a single shop drawing set covers both.
- **Effect.** One truss order, one shop review (`insp/truss_mep_review` runs once), one set of
  web-opening rules for the plumber and duct installer.
- **Tradeoff.** Re-read the published row for whichever product wins (TRIFORCE OJ418S at
  L/480, or J12's table). The TrimEnd trimmability is why J12 was picked for `FO-S-STAIR`'s
  clipped lines, so confirm the alternative can be cut at a stair opening, or header off it.

### 2.4 Doors: one interior slab width — P
- **Found.** 13 swing variants (`DT-INT-SWING24/30/32/36` × PRIV/SOLID/SEALED/TRIMLESS/GLAZED),
  plus three steel types (`STEEL24-LITE`, `STEEL30-SEALED`, `STEEL36-KEYED`). That is 7 doors
  at 30", against the owner's ≥32" door preference.
- **Change.** Every ordinary interior swing becomes 32", keeping function as hardware
  (privacy, passage) and core (solid, hollow). Where a 30" opening cannot grow, record why at
  the door.
- **Effect.** One slab and jamb width for most of the house; two trimless jambs remain the
  only hand-built ones (D-M-BED2, D-M-STUDY: kerfed hardwood, DESIGN-LOG). Consider dropping
  trimless to standard casing: it is the one interior detail that needs a finish carpenter
  rather than a hang-and-case crew.
- **Tradeoff.** Each widening moves a king and possibly the sheet layout; run `haus check` per
  door.

### 2.5 Water closets and shower kits: fewer models — P
- **Found.** Six WCs, five models: `FX-TOTO-AP-WH` (wall-hung, DuoFit carrier in `W-M-HS1`),
  `CARLYLE-II`, `AQUIA-IV`, `AQUIA-IV-FLOOR`, `DRAKE`×2. Three showers on three different 36"
  kits (`NEO-B-COMBO`, `NEO-COMBO`, `THERMO-COMBO`).
- **Change.**
  - Upstairs and the basement/attic: one floor-mount model (Drake or Aquia IV).
  - The carrier is the only in-wall frame in the house and must be set and plumbed before
    drywall; `HS1`'s washlet boxes share one 6 7/8" bay because of it. If it is not already
    bought, a floor-mount bidet-ready bowl (Carlyle-class) removes it.
  - Showers: `NEO-B-COMBO` and `NEO-COMBO` are one DreamLine family. Check they are the same
    SKU in two rotations.
- **Effect.** One rough-in sheet for the plumber, one wax/flange and supply kit, one spare.
- **Tradeoff.** `plan/circuits.py` says both main-floor bowls "were bought". If so, this item
  is upstairs-only.

### 2.6 Windows: fold height suffixes — P
- 19 types for 40 units. Tempered twins (`-T`) are code and must stay. Candidates are
  `WT-2736` vs `WT-2748` vs `WT-2754` (three heights of the 27" family) and `WT-3048` vs
  `WT-3048-HP`. Each merge is a retype, never a move (house CLAUDE.md "Width/height families").
  Lower value than §2.1-2.4: windows ship pre-built, so variety costs order risk, not field
  labour.

### 2.7 Backing: standard courses, not 144 bands — W
- **Found.** 144 `WallBacking` elements, each with its own purpose and height ("PAX wall rail
  (93 in.)", "K-26052 rail about 67 in.", towel posts, mirror bottoms, hood at 66", ...).
- **Change.** In kitchens, baths, closets and the pantry: full-height backing at fixed course
  heights (e.g. 2x blocking at 34", 48", 66", 84" AFF), or 3/4" ply let in the wet-wall bays.
  The odd heights then become screws into a course, not a band each. The model's
  `WallBacking` can stay per item for the check; the framer gets one story pole per room type.
- **Effect.** The framer stops reading 144 heights off a schedule. Later accessory moves need
  no new blocking.
- **Tradeoff.** A little more lumber. Grab-bar courses (`datum="finished-floor"`) still need
  their true heights.

### 2.8 Staggered-stud walls — W
- 13 walls: 8 `INT_2X6_STAGGERED_PLUMBING_HALF`, 5 `INT_2X4_STAGGERED_X_HALF`. Staggered
  framing doubles studs and makes the plumber snake pipe between rows. Keep it where
  `advisory.acoustic_adjacency` needs it (sleeping room vs noisy room, no door). Elsewhere
  re-type to plain 2x6 + mineral wool, with drain noise handled by the pipe (cast-iron or
  wrapped PVC at the stack). Audit each of the 13 against the advisory first.

### 2.9 Fabricated duct beyond the accepted plenums — W
- The four plenums and the mixing box are accepted (owner). (The four plenums became stock tees
  2026-12-27, `erv_static_budget.md` §10.35.) What remains is shop work:
  - the 18x8 trunk's takeoff, reducer and cap;
  - the 8x4/6x4 flat trunk in J12 D-pockets with shop side taps;
  - about 10 fabricated boots (e.g. `boot-6x4-12x12`, `boot-12x12-none`);
  - two rect elbows (`elbow-90-12x10`, `12x6`; four fitting patterns still UNKNOWN,
    DESIGN-LOG L8560);
  - the custom 12x28 filter box.
- **Change.** Re-pick terminals so a stock boot exists (6" collar to 4x10/4x12/6x10/6x12 is
  stock), and route the level-2 extract as round 4" in the J12 R1 chase if the static budget
  allows (`notes/erv_static_budget.md`).
- **Effect.** Every remaining shop part leaves the drawing list, and the sheet-metal sub can
  buy off the shelf.
- **Tradeoff.** Static budget margin is thin (199.4 vs 188.0 cfm). Re-run `haus route
  --alternatives` before proposing any reroute, per the shop-duct rule.

### 2.10 Exterior skin: three wall profiles and three trim kits — P, W
- **Found.**
  - Wall cladding: `board-batten-24` (BBD75, N/S), `pbr-panel-24` (E/W), `corrugated-panel-24`
    (garage, entry screen), plus `lp-smartside` (court face), MDO (screen) and aluminium flat
    (ICF band).
  - Roof: standing seam on the house, Image II on the garage (vented and unvented SKUs).
  - Trim: three trim kits (`PBR_KIT`, `BBD_KIT`, `CORRUGATED_KIT`), with about 270 LF of
    site-braked jamb, sill and head (`WINDOW_JAMB_CUSTOM`, `WINDOW_SILL_CUSTOM`,
    `DOOR_HEAD_CUSTOM`). The four mixed BBD/PBR corners need a 1/16" corner-closure fit.
- **Change (largest).** One wall profile on the house. PBR all round removes the BBD75 band
  joint (the 20' panel limit, the band girt, the Transition Trim) and the mixed corners. BBD75
  has a published table too, so either is prescriptive.
- **Change (smaller).** Garage on PBR over furring, the house's profile, instead of
  corrugated. That drops a closure family (192 LF of flute closures) and a trim kit.
- **Tradeoff.** Appearance (the N/S board-and-batten is a design intent). The garage's
  furring-less rainscreen would need a 7/8" airgap layer and moves the garage faces.
  Owner's call; this note only prices the complexity.

### 2.11 Court: the hardest structure on the lot — T, S
- **Found.**
  - 21 of the 31 `haus engineering` items are here: four fixed-base moment columns
    (`base_rotation/PT-SG-*`, `deck_post/*`, `column_head_joint/*`, `column_support/W-SG-*`),
    three cantilever retaining stems (`retaining_wall/W-SG-E2/S/W2`), sliding at 0.91 on
    **staged backfill** and **presumed soil**, glulam bearing, and
    `thermal_break_transfer/W-SG-ARCH`.
  - Pour sequencing couples it to the house: greased pull-rod blockouts in the house footings
    and walls, boards set only after strip at ≥50 F (`task/concrete/basement/walls`
    checkpoints), then three court placements.
  - Twelve custom HDG column cages.
- **Options, cheapest first.**
  1. **Separate the court from the house by a clear gap** (its own footings outside the house
     footing's 45° line, a capped and drained joint) so no blockout or thermal-break board is
     cast into house concrete. Removes `thermal_break_transfer`, the blockout hold and the
     `insp/break_blockouts_stripped` dependency from the house's concrete visits.
  2. **Retaining walls as SRW** (the raised garden's Allan Block, `RETAINING_BLOCK_12`, already
     on site) where height allows a published gravity-wall row: prescriptive, no stem steel,
     no seal.
  3. **Balcony lateral by bracing, not base fixity.** This was rejected 2026-09-03
     (`balcony_moment_columns.md` §0) because the knee-brace joints were UNKNOWN. Revisit only
     if a published brace connector row exists. Owner prefers no cantilevers, and fixed-base
     columns are cantilevers in sway.
- **Tradeoff.** Each option re-opens settled design (court levels, the sunken-garden datum,
  `D-B-SUNKEN`). Commission the geotech first: it is the one input every court calc rests on
  (`structural.soil_parameters_confirmed`), and a measured soil may close sliding outright.

### 2.12 North-entry piers: one diameter — P
- `PT-BW-W/-GW/-PE/-PNE` are `PIER_CONCRETE_14`; `PT-BW-RE/-RNE` are `PIER_CONCRETE_12`. One
  tube size (14") and one cage for all six means one sonotube order and one cage pattern.
  Pad sizes are already one row (house CLAUDE.md, "All six north-entry pier bases").
  It is a re-type with a re-grade of `column_base`.

### 2.13 Partition deflection gap only where a deck deflects — W
- 58 partitions stop 3/4" short of the framing above, on 188 `SDPW19600` screws, with blocking
  that is "billed nowhere". It is warranted under the open-web fields and the 24" o.c.
  rafters. Under short TJI spans framed tight to a parallel joist it is optional. Limit it to
  partitions under `FS-M-NE`, `FS-S-WEST` and `RF-HOUSE`, and bill the blocking.
- **Tradeoff.** Drywall cracking risk where dropped. Measure the TJI fields' live-load
  deflection first.

---

## 3. Sequencing hot spots (inform the schedule, no design change)

| Hold | Where | Note |
|---|---|---|
| P/E/M on site at forming | `task/concrete/basement/walls` | 25 cast sleeves, the Ufer tie and stub (`FT-B-W1`), 110 cast-in connectors (MASAZ, STHD14RJ, HETA20Z, CBSTQ66Z, SSTB16, anchor bolts) |
| Truss order waits on MEP review | `insp/truss_mep_review` → `site/long-lead-orders` | §2.3 halves it |
| Mason mid-frame | `framing/frame#sheathing` after `masonry#piers` | §2.1 removes it |
| Girt screws inspected before foam | `insp/girt_screws` → `foam-and-girts` | blind 8" screws; mark stud lines across the girts |
| ccSPF weather window | 60-80 F, sheathing <16% MC, ≥4" per pass | one qualifying product lists WRB; a substitute reopens approval |
| Backfill only after deck braces wall tops | R404.1.7 | membrane is not UV-stable: backfill within 30 days |
| Court staged backfill | `W-SG-W1/E1` stay empty until the porch braces them | sliding FS rests on it |

---

## 4. Rejected, and why

- **Outie windows on ply bucks** (283 buck pieces). This is inherent to windows in the foam
  plane. Moving to innie windows needs a new air/water plane at every opening and loses the
  derived trim kit. Keep.
- **A35Z at every joist end + 5 per blocking station** (126 A35Z). Minn. R. 1309.0404 wall-top
  restraint; no cheaper prescriptive path exists.
- **Flash-and-batt roof.** It already replaced a 539-screw nailbase stack and is the simple
  option.
- **Balcony joist tips 9" past the beams** (`params/sunken_garden.py` `joist_cantilever_in`).
  This is a conventional deck overhang inside IRC R507.6 (≤ L/4), not a structural cantilever
  detail. It carries the rim band and fascia. Not worth a beam move.
- **Window header sizes.** Already one per storey (main 2-2x10, second 2-2x8, attic 2-2x6), and
  the dining triad and garage door need their LVLs. Only the 5.25x7 (§1.5) is an outlier.
- **ERV plenums and mixing box.** These are accepted fabricated parts (owner).
- **Main-floor WC carrier.** Kept if already bought (§2.5).
- **Garage ZIP vs house CDX.** The garage is unconditioned, its ZIP is the WRB, and the house
  foam is the WRB. Unifying either way moves an approval or a dew-point read.

---

## 5. Suggested order of work

1. §1.1-§1.6: order-level and re-types, an afternoon each, no layout change.
2. §2.1 fireplace: the largest single trade/sequence removal on the house proper.
3. §2.3 one truss product, and §2.2 solid girt blocks, before the truss order and framing bid.
4. §2.4/§2.5 door and fixture consolidation, before the rough-in bids.
5. §2.11: geotech first, then decide on the court.

Re-run `haus takeoff` against HEAD for each taken item and log the delta in `DESIGN-LOG.md`.
