# Exterior colour, balcony and veneer

House facts that must stay true. Reasons and rejected options: `DESIGN-LOG.md`, same section titles.
The court (walls, footings, rim, drainage) is in `court.md`.

## Band girt is derived from the BBD75 joint

(123.5-127" at the 125.5" joint). `cladding_trim_fit` requires a girt behind every metal panel top.
B&B heads keep 58114XX (58720XX does not fit the window-first outie).

## Exterior colour

- One exterior dark, `METAL` (`plan/exterior_palette.py`, Metal Sales Matte Black 106; windows
  `WINDOW` = RAL 9017), on casings, roof rake/eave/ridge trim, the eave water chain, guards and the
  basement's XPS coating. The garage stem band and Z are a fixed Una-Clad Matte Black
  (`aluminum-flat-pvdf`): **never retag it**; `METAL` does not recolour it.
- Casing colour: `window_trim` in `emit/gltf/palette.py` + `ui/src/three/members.ts`. Edges, water chain
  and guards take the `metal-dark-exterior` **material** (`RF-HOUSE.edge_trim_material`,
  `_CHAIN_MATERIAL`, `RAILING_DARK_METAL`). A generic ref like `"aluminum"` falls to category colour.
- Author colours darker than the tone wanted: the viewer's lighting lifts dark albedo.

## Decks and columns

- **The court is 17'-0" clear with no centre support line.** Both decks span wall to wall on 2x12 KDAT
  SYP at 12" (R507.6, 18'-0"; `deck_snow_psf` 35).
  - **Balcony:** glulams `BM-SG-BLW`/`-BLE` 18'-0" apart, `"3.5x11.875"` 24F-V5M1 (**author decimally**:
    a nominal-looking string resolves 1¼" short); joists on top with a 9" drip cantilever; `H10ASS` at
    every crossing, `H2.5ASS` on end joists; spare joist at -9'-0" for the enclosure track. At 9'-9"
    (`court-upper`, owner); the porch fan and three enclosure tracks are hand-transcribed.
  - **Porch:** 2x12 ledgers `BM-SG-LDGW`/`-LDGE` on the side walls, joists on `LUS210SS`; ledger runs 2"
    past end joists with 9 316SS Titen HD each, 4 more at the daybed's west hangers
    (`structural.deck_ledger`). Joist fields inset ¾" at carrier ends.
- **Every exterior deck plank is the floor system's own sheet** (`subfloor=DeckLayer`, `subfloor_outline`;
  `structural.subfloor_oversail`, 8" tolerance).
- **Four 12" round cast columns**, fixed at the base, doweled into `W-SG-W1`/`E1`: the balcony's entire
  lateral system. 2" cover on a #5 cage.
- **The cage is a part**: 8" out to out, (4) #5, #3 rings @ 10", 2" cover, six identical house-wide
  (four here, two north entry; the four 14" entry piers take a 10" (6) #5 cage), tied not welded; **not** the stock #4 cage (under the ACI minimum).
  Quote by name (Rebarfab, New Brighton MN, or Bolsinger).
- **Durability (owner):** ACI 318 F3+C2 baseline (w/cm <= 0.40, 5,000 psi, 6±1.5% air, 2" cover);
  galvanized bar is margin. Either ASTM A767 (after fabrication; welded cage A123) or A1094, fabricator's
  choice named on the order. Black bar only as a written exception. **Epoxy and stainless refused.**
- Beam seats are cast to line with `SS316-SHIM-35` packs, never a grout island; `HETA20Z` pair is the
  tie. At each rear column install the straps before the `H10ASS` (1/8" clear).
- A post is the wood: connector standoffs come out of its length (`envelope._post_connector_insets`).
- `SPEC.balcony_fall_in_per_ft` = 1/4 (authored).
- Front-row column line did not move with the corner change; re-solving moves deck edge, fascia, drip,
  gutter and `BALCONY_FRONT_AXIS_Y_FT` together. Column-fallback: HDG 6x6 steel post (needs a saddle
  shop drawing).

## Guards

- All guards: Williams Colonial black, ESR-3485 (alternate Fortress Al13). 42" outdoors, **36" indoors**
  (R312.1.2; indoor model unconfirmed), measured off finished oak; 3" posts, 0.5" pickets.
- `RL-A-STAIR` screws to the nook's LVLs and 2x12 blocks on their faces. ST-M2S's partition side is `W-S-WELL-KNEE`
  (36" knee wall with oak cap), not a guard.
- **Porch guard** (`params/porch_guards.py`): **the cast columns are its posts** (owner), one
  `RL-SG-PORCH-*` per span, ending on a column face; side legs on wall tops (rows >= 3" off a face);
  posts at house ends. The south leg's base screws land on the edge joist and a block.
- `ST-SG-PORCH` 45" wide (**do not widen north**: HP2 disconnect working space), one raked bay per side,
  head post shared with the porch guard; handrail `RL-SG-PSTAIR-HR` is the ADA pipe rail (the top rail is
  no handrail). `notes/porch_stair.md`.
- **`RL-SG-BALCONY` stays fascia-mounted** (the aluminium plank is the porch roof; no other
  penetrations). Backing is `FS-SG-BALCONY.reinforcements`; a screw that misses is refused. Posts stand
  1.518" outboard; `TR-SG-GUTTER`/`-APRON` derive (`test_catlin_balcony_guard_gutter.py`,
  `notes/balcony_fascia_mounts.md`). Height 40⅛" (stock tube). Rear flashing is the braked BBD75 band
  (`TR-SG-BAND-W/E`), nothing across the movement gap.

## Court house face: LP panel, brick as a variant

- Default: LP SmartSide 38 smooth panel on `W-B-S2-FR`/`S3-FR` (`EXT_2X6_LP_PANEL`), painted Black
  Beauty with a Stuart Gold stencil (`plan/court_stencil.py`). Girts are at 16" (owner), so
  `structural.cladding_wind` PASSes. `notes/court_face_lp_panel.md`; `test_court_face_variants.py`.
- **Variant `court-face-brick`** (`sunken_garden.cladding = "brick"` plus two assembly swaps). The bullets
  below describe it.
- `W-B-BRICK` (top -13⅓" so porch 2x12s pass with 2" air, ungraded) stands on `W-SG-BRKBM`, a 12"x17¾"
  grade beam **bedded on stone** (`FB-SG-BRKBM`; owner): a footing, not a span
  (`notes/sunken_garden_veneer_beam.md` §6k; §6j's cage is nominal; its bearing is ungraded). It is the
  brick's footing and break only, not reinforcement of `W-SG-W1`/`E1`. `SG_VENEER_BEAM_14` = 12" pour +
  2" 40 psi XPS; it takes the fallback outward sign, so verify against
  `test_the_veneer_beam_isolates_the_house_footing`.
- **Flush on the house strips:** `FT-B-S1..S4` south face -4" (`_GARDEN_END_TOE_TRIM`; keep it), board
  -4..-6", concrete -6..-18", brick -6.0..-9.625" (fixed by the beam; `N-B-BRICK-*` at -4.06", 1.94"
  gap). **Brick is 6½" off the studs, margin ⅛"** (R703.8.4(1) W2.8 stops at 6⅝");
  `structural.veneer_cavity_width`.
- Ties are W2.8 wire, an R104.11 alternate (`veneer_anchor/W-B-BRICK` is the AHJ request).
- x 9'-6½"/26'-5½": two ½" Class 50 silicone soft joints (Class 25 fails); reveals are
  `from_node("N-B-BRICK-W")`: move both offsets with it (`integrity.reveal_concentric`). **Do not anchor
  to `W-SG-W1`/`E1`.**
- No EPS on the backup (membrane + 4" XPS; EPS would leave no cavity).
- **`D-B-SUNKEN`'s approach** is one Trex tread on a 60 psi foam bed (owner; `support_kind="foam_bed"`):
  nothing fastened to `W-SG-BRKBM`. Default LP face: the nose drips onto `SL-SG-FLOOR` 0.77" in from its
  edge (`drain_slab_ref`). Brick option: the slot drains down the joint, its outlet an open UNKNOWN
  (`notes/french_door_catalog_installation.md` §6; `integrity.doorway_assembly`).
- A `Footing` has no polygon, so no check grades break continuity: verify gaps by eye.
