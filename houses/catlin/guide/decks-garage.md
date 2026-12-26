# Decks and the garage

House facts that must stay true. Reasons and rejected options: `DESIGN-LOG.md`, same section titles.
The north entry is in `site-north-entry.md`.

## Decks

- Every exterior deck's plank is the floor system's own sheet (`subfloor=DeckLayer`, billed in
  `[sheet_goods]`); `subfloor_outline` for a plank past its rim, bounded by
  `structural.subfloor_oversail` (8").
- The landing is `FS-BW-FLOOR` on six piers. `ST-BW-ENTRY`'s tiers are cast `Slab`s
  (`SL-BW-TIER1..4`): no member of it is a stringer (`notes/north_entry_structure.md`).

## Garage walls and roof

- `GARAGE_WALL_2X6`: 2x6 @24", 2" ccSPF in the bays, 7/16" taped ZIP, 7/8" corrugated; trusses at 24"
  (**framing factor moves with spacing**). Unconditioned, so exempt from energy and condensation checks.
  Whole wall R-13.2.
- **The taped ZIP is the WRB and air barrier** (Minn. R. 1309.0703 subp. 2a); cavity ccSPF is air/vapour/
  thermal. Bucks go in before foam. GP ForceField 7/16" is the alternate (own tape).
- **No furring**: the corrugation is the rainscreen, drained by closures (`[allowances]`), vented at base,
  solid at head. **Do not author a 7/8" airgap layer.**
- Do not recess the sheathing to hold the cladding face: `alignment` puts it on the node line.
- **All four garage walls are BEARING.** The truss reactions land on `W-G-E`/`-W`; the gable-end trusses stand
  on `W-G-S` (97 plf, with the canopy deck's last bay) and `W-G-N` (118 plf), and IRC R202 sets no lower limit.
  So no flat header in either (R602.7.4); `notes/header_spans_r602_7.md` §7.
- No 16" stud zone at the overhead door (2-ply 14" LVL on jamb packs).
- The garage is white (`corrugated-panel-24` Linen White, 34⅔" wall coverage); the green nail-strip tag
  stays unreferenced. Roof keeps S-5-N clamps; walls have none (face screws carry corner uplift).
- `Wall.layer_materials` swaps one layer's material, appearance only
  (`integrity.wall_layer_material`). Metal skin colour is `Material.paint_color`. Shared linings are
  `plan/linings.py` rows; door sill packages and header hole charts are `OPENING_DATA` rows (#217).

## Openings and the service door

- The overhead door faces north, garage x 6'..30' (`GARAGE_X_WEST`/`_EAST`). Revert recipe:
  `notes/garage_orientation_lot.md` (a south-lot revert also flips `SetbackSpec` edges 0 and 2).
- `D-G-OVERHEAD` stays centred at 12'-0" (owner, 2026-10-26), so its `door_framing_module` suppression stays. Its 4'-0" piers exceed R602.10.5's 35"; under
  35" the garage needs CS-PF portal framing.
- `D-G-SERVICE`: east jamb x=9'-7", stock 32" leaf in a 34" RO (#96); the only hard bound is the corner
  pack. Header 3-2x4 on edge, tight under the plates and flush outside, 1" packed inside. Sweep needs a hinge inset of ½..2" (flush fails). **Do not move the garage to solve anything
  here.** `D-M-ENTRY` cannot move (`N-M-N2` tee).
- **No interior landing** (swings out, R311.7.6 exception, AHJ to confirm;
  `notes/garage_service_door_outswing.md`). `FS-BW-GARAGE`, `PT-BW-IC`/`-IE`, `BM-BW-FC` are retired
  (uids spent). The stem's finished face is x=6'-11⅝" (`gwb-stem`); `LANDING_EAST_FT =
  SERVICE_RO_EAST_FT` moves with the door.
- `ED-M-ENTRY-LT`/`-SW` light `ST-BW-ENTRY` (the pantry's wall light used to satisfy R303.8 through a
  wall). `ED-G-SW`/`-EXT-SW` sit 76" over the slab (mounts are off the slab).
- The SW corner takes an HTT4 hold-down (`D-G-SERVICE` leaves no return); `W-G-E`/`-S` are two braced
  panels each (R602.10.2.3).

## Heat pumps on this side

- `EQ-M-HP3-OD` on `SL-M-HP3PAD` in the open north yard, 12" off the cladding
  (`params/hp3_pad.py::_BACK_CLEAR_IN`, `notes/hp3_north_relocation.md`).
  **Nothing grades equipment against decks or clearances: check moves by hand.**
- `EQ-M-HP1-OD` under the canopy's open end (owner assumes Gree accepts it): north discharge, 6" rear,
  12" to `PT-BW-PE`; defrost onto the walk, 42¾" passage.

## Garage base band and stem

- **No wainscot** (deleted; revert from git): a uniform 24" band on the ICF stem, all four walls, with
  flashing at its top. Stock sheet 48x120 at 0.040-0.050" (rips without waste); **never 0.019"**.
- `STEM_TOP_Z_FLASHING`: `DRIP_FLASHING` runs, broken only at the overhead door, every run
  `back_side="left"`. **Nothing grades `back_side`**; pinned by
  `test_garage_base_skin_is_the_stem_band_alone_and_its_top_is_flashed`.
- **Band and Z are aluminium, panel is steel** (chlorides at the apron): sealant/EPDM between panel and Z,
  aluminium never on concrete or mortar.
- Inside: 5/8" gwb from grade up (R316.4). Outside: Una-Clad aluminium from 2" below grade on a **¼"
  vented standoff** (316 SS screws into ICF webs). **The standoff is not optional** (flat paint is a Class
  I retarder; condensation FAILs without it). **Band and Z stay two pieces** (owner): one folded piece seals
  the vent; a clean check is no reason to reopen it. **Do not recess the EPS.**
- `W-GF-S3`/`N2` and `W-GF-S-DR` are kept fossils (tests pin the count; `S-DR` nodes pinned so `SP-GF-S-HYD`
  keeps its host).

## Garage edge and soffit

- Fascia (2 eaves, 4 rakes; on `FasciaBoard` in `_GARAGE_EAVE_TRIM`) and ridge cap
  (`Roof.edge_trim_material`, also the drip edge) are both `metal-dark-exterior`. **Changing the accent
  is a two-place edit** (`test_model_json.py`).
- Fascia is formed metal over a nailer (dark PVC can't be coated dark enough). Soffit is white aluminium
  (Gibraltar 4PVS16-WH). No engine or UI table names a catlin tag.
- A-580.3 is `TR-CATLIN-GARAGE-EAVE`, listed **before** `TR-CATLIN-EAVE` (first match;
  `notes/garage_eave_detail.md`).
