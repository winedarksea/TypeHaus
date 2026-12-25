# Exterior colour, balcony and veneer

House facts that must stay true. Reasons and rejected options: `DESIGN-LOG.md`, same section titles.

## Band girt is DERIVED from the BBD75 joint

(123.5-127" at the 125.5" joint: joint - 1" slot - 1" backing);
lap graded 1.59" vs 1.50"; `cladding_trim_fit` requires a girt behind every metal panel top.
B&B heads keep 58114XX (58720XX does not fit the window-first outie).

## Exterior colour, balcony and veneer

- One exterior dark, `METAL` (`plan/exterior_palette.py`; Metal Sales Matte Black 106 `#2c2829`
  since 2026-11-07, windows `WINDOW` = RAL 9017), on every dark metal element on the envelope:
  opening casings, roof rake/eave/ridge trim coil, eave water chain (drip edge,
  box gutter, downspouts), guards, and since 2026-09-23 the four wall corners
  (`TR-H-CORNER-*`) and the basement's coated XPS band (`foundation-coating-acrylic-tinted`).
  The garage stem band + Z are the exception: a fixed Una-Clad Matte Black
  (`aluminum-flat-pvdf`, aluminium, never retag it) that `METAL` does not recolour.
- Windows/doors in a clad wall draw casing (resolve/geometry_openings.py
  `exterior_trim`) in this tone. Recolor only via `window_trim` in
  emit/gltf/palette.py + ui/src/three/members.ts `CATEGORY_COLOR.window_trim`.
- Roof edge/water chain/guards get the colour by *material*
  (`metal-dark-exterior`), named by `RF-HOUSE.edge_trim_material`,
  `params/roof_trim.py::_CHAIN_MATERIAL`, and `RAILING_DARK_METAL`. Both
  renderers read the colour authored on that `Material`.
- A gutter/downspout is a solid: `ResolvedSolid.material` wins over category
  palette only when it *states* a colour; a generic ref like `"aluminum"` still
  falls to category.
- Author colours under the tone wanted on screen, not the tone typed: the
  viewer's lighting (0.8 hemisphere + 0.9 key + 0.6 IBL) lifts a dark albedo
  well above itself (→ DESIGN-LOG.md, "Exterior colour, balcony and veneer").
- Guards are `RAILING_DARK_METAL`, split off `POST_WHITE_PAINT`. The stairwell
  posts are concealed `POST_CONCEALED_SPF` since 2026-11-16; `POST_WHITE_PAINT` is gone.
- **The court is 17'-0" clear and has no centre support line** (2026-09-22). Both decks
  span wall to wall on 2x12 KDAT southern pine at 12" o.c. (IRC Table R507.6, 18'-0"; the
  house states 35 psf deck snow, under the table's 40 live — `preferences.toml [structural]
  deck_snow_psf`). **Balcony:** four cast corners, two glulams `BM-SG-BLW`/`-BLE` 18'-0"
  apart, joists on top with the 9" drip cantilever (39 AridDek boards), ties authored —
  `H10ASS` at every crossing, `H2.5ASS` on each beam's two end joists — plus one spare joist
  at -9'-0" (`JoistSpec.extra_lines`) for the enclosure's front track. **Porch:** two treated
  2x12 LEDGERS `BM-SG-LDGW`/`-LDGE` (`Beam.ledger_on`) on the side walls' court faces, joists
  hung on stainless `LUS210SS` (20, two JOIST_HANGER spec connectors), 16'-9" face to face. Each
  ledger runs 2" past its end joists and takes 9 Type 316 Titen HD `THD50600H6SS` (18), rows 5"
  apart mid-bay; `structural.deck_ledger` PASSes on Simpson letter L-A-THDSSLDGR23 via
  `Beam.published_span` (widest gap 1.08' vs 19"). Both joist fields are inset 3/4" at the
  carrier ends so the end joists sit flush; the plank keeps its outline (`subfloor_outline`,
  porch to the wash faces). The permit print opens (2026-09-22). The
  centre columns, their pads, the four porch beams, both centre pillars, `BM-SG-BLC`, the
  pillar chases and the beam caps are retired (spent uids in `params/sunken_garden.py`).
- Four CORNER pillars: 12" round reinforced concrete, FIXED at the base,
  doweled into the 12" wall tops of `W-SG-W1`/`E1` — the balcony's entire
  lateral system in both plan directions.
- **Durability intent (2026-09-12, BLD-02).** The goal is long-term durability of
  exposed concrete in ACI 318-19 exposure **F3 + C2**, not any one coating. The
  code baseline meets it on its own: w/cm <= 0.40, f'c >= 5,000 psi, 6% ±1.5 air,
  2" cover. Galvanized bar is the owner's margin on top of that, not a code
  requirement — which is what lets the spec flex without losing the goal.
- **Bar ladder.** Galvanized, **either** ASTM **A767** (galvanize AFTER
  fabrication — A767's classes are COATING WEIGHTS, not a bend-order distinction,
  so naming cl. 1 never settled the sequence; A780 repair at any field cut or
  bend; a WELDED cage leaves A767 for ASTM **A123**) **or** ASTM **A1094**
  (coated stock, bends and fabricates after coating without repair). ACI 318-19
  §20.2.1.7.2 lists both and ψ_e = 1.0 either way. **Fabricator's choice, named
  on the order.** Black bar at the stated cover and mix is accepted only as a
  **written exception**, when neither route can be supplied on schedule. Epoxy
  (ψ_e 1.2–1.5 lengthens every lap ~50%; delaminates) and stainless (4–6×,
  austenitic thermal mismatch) stay **refused**. Sources: AZZ Galvanizing,
  Winsted MN and NE Minneapolis (the A767 after-fab route); CMC GalvaBar,
  Catoosa OK (A1094, stocked). (→ `plans/buildability.md` BLD-02.)
- **The cage is a part, not a field-bent detail.** 8" out-to-out of ties — a
  6-5/8" bar circle + 0.625" (one #5 dia.) + 2 × 0.375" (a #3 ring each side) =
  8.0", which is also 12" less 2 × 2" cover — (4) #5 verticals, #3 rings @ 10"
  o.c., 2" cover, in a 12" round. **TEN identical sections house-wide**: the four
  court columns and the six north-entry pours (`params/north_entry_frame.py`
  `ENTRY_PIER_CAGE`), lengths per pour, **tied not welded**. It is NOT the
  catalog stock 8" cage (4 #4, #3 @ 12"): 0.80 in² is under §10.6.1.1's 1.131 in²
  floor, and 12" ties exceed §25.7.2.1's 16d_b = 8" for #4. The authored #3 @ 10"
  is exactly 16d_b for #5. Quote it by name, ten off — Rebarfab (720 First St
  SW, New Brighton MN, 651-633-3337) or a Bolsinger custom against their PASC
  stock format.
- 12", not 10": 2" cover on a #5 cage inside #3 ties needs a 6-5/8" bar circle,
  flush with both wall faces. `SUNKEN_GARDEN_COLUMN_12` serves the court's four
  cast columns; `_COLUMN_20` is retired.
- Beam seat is CAST TO LINE, no grout island: screed the wash/drip lip, take
  tolerance in the `SS316-SHIM-35` shim pack (`CN-SG-STDF-*`), a cast-in HETA20Z
  pair as the tie. `PIER_CONCRETE_12` says NO GROUT ISLAND too
  since 2026-09-12; retyping `PT-SG-COL` did not close that follow-up, it rode
  the island over to the north entry's own seats.
- **Field fit at each rear column (y = -2'-6")**: the joist's `H10ASS` sits beside the
  `HETA20Z` seat straps on the beam face (straps ±5/8" of the joist centre, tie leg from
  ±3/4") — they clear by ~1/8". Install the straps first.
- **A post is the WOOD, not the clear span between its bearings** (2026-09-14).
  `resolve/envelope.py::_post_connector_insets` takes the `ABU66SS`'s 1-3/16"
  standoff (Simpson's 1" over the stirrup's own 7 ga plate) off the bottom and
  the `CCQ46SDS2.5`'s 7 ga seat off the top, from the catalog record. Without it the
  retired `PT-SG-BR2` read 121-3/8" against IRC Table R507.4's 120".
- **`SPEC.balcony_fall_in_per_ft` = 1/4 in/ft** — authored; the rise is derived.
- **The balcony is at 9'-9", 3" under `second`** (owner, 2026-09-23): `SPEC.balcony_level_ft`
  is the `court-upper` datum (`level="second"`), so beams, columns, trim and guard follow; the
  porch fan (7'-3 1/2", its box under a joist) and the three enclosure tracks (104.75") are
  hand-transcribed. Lands
  `D-S-BALCONY` (R311.3, 0.58" under the study floor). `notes/balcony_moment_columns.md` §15.
- `structural.deck_post_bearing` is now NOT_APPLICABLE house-wide and
  `post_bearing/*` has left the engineering register — no post in catlin stands
  on a floor system. `notes/centre_pillar_bearing.md` is KEPT (registered kinds
  must name a live note) and carries a dated section saying so.
- Two beams: treated SYP glulam, `"3.5x11.875"` (24F-V5M1/SP), clear-finished. Author
  DECIMALLY — `_RE_NOMINAL` silently resolves a nominal-looking string 1-1/4" short.
  Engineered items `glulam_beam/BM-SG-BLW`/`-BLE`, each loaded with its own strip (half the
  18' bay plus the overhang, `glulam_beam` basis 3). No supplier row is authored.
- Front-row beam/column line did NOT move with the corner change; its 12"
  column top runs 3-1/4" past the beam end. Re-solving it moves the deck edge,
  fascia, drip, gutter and `BALCONY_FRONT_AXIS_Y_FT` together.
- Fallback: New Castle Steel HDG 6x6x3/16" post w/ welded base plate
  (~$458/10'), still needs a fabricated saddle with no shop drawing made.
- Every guard (porch, balcony, interior stairs): Williams Architectural Products Colonial
  black, ICC-ES ESR-3485 (Ultralox; Menards; Eagan MN); alternate Fortress Al13 Home. 42"
  outdoors (CP262406B); **36" indoors** (R312.1.2; model CP252306B unconfirmed), measured
  off the finished oak (+1 1/2" over the joists). Library types carry the real sections: 3"
  posts, 0.5" pickets. RL-A-STAIR's bases screw to the trimmer pack's LVL and a 2x12 block
  on its south face. ST-M2S's partition side is `W-S-WELL-KNEE`, a 36" framed knee wall
  with a ripped oak-tread cap (`SL-S-KNEE-CAP`), not a guard.
- The porch guard is surface-mounted (`RAILING-EXT-ALUMINUM-SURFACE`,
  `params/porch_guards.py`): **the cast columns BR1/BF1/BR3/BF3 are its posts** (owner
  2026-11-04), so it is one `RL-SG-PORCH-*` per span, ending on a column face by
  `start_post_ref`/`end_post_ref` (a rail bracket per rail, no post). Side legs on the
  W-SG-W1/E1 tops (ESR-3485 anchors through the cast 4.99" base, rows >= 3" off a face),
  a post at each house end, not a wall bracket. Every base sits wholly on one substrate.
- `ST-SG-PORCH` is 45" wide (y -9'-0"..-5'-3", widened north 2026-10-30) so the cast bases
  fit, 2 3/4" in (`code.R311_7_1_stair_width`). Each raked guard is ONE bay (2026-11-04):
  foot base on `SL-SG-STAIRPAD`, head base on W-SG-E1, no tread post (Williams planner's
  55.68" is horizontal, ~59.3" at 31.7 deg against 52 3/4");
  each head post IS `RL-SG-PORCH-SE`/`-NE`'s (`end_post_ref`, one post per junction;
  `notes/porch_stair.md`). Its two raked guards are
  guards only (the Colonial top rail is no handrail, ESR §5.7); `RL-SG-PSTAIR-HR` is the
  Williams ADA pipe rail, `mount="post"` on the south guard's posts
  (`notes/porch_stair.md`). Do not widen further north: HP2's disconnect working space. The south leg
  (`RL-SG-PORCH`, the only one on the plank) runs 2 5/8" inside the plank edge; each base's
  outer screw row lands on the edge joist, the inner on a block (8 in `FS-SG-PORCH`).
- `RL-SG-BALCONY` stays fascia-mounted (SD04964 5/16" x 6" screws through the PVC fascia
  and the 2x12 KDAT rim into 4 1/2" of SYP backing, Ultralox Guide p.37) because
  `FS-SG-BALCONY`'s aluminium plank is the porch roof and carries no other
  penetrations — do not switch to surface mounting. The backing is
  `FS-SG-BALCONY.reinforcements` (flank block pairs, front sisters, the doubled north edge
  joist); the resolver refuses a screw that misses it. The rear edge's flashing is the
  house's BBD75 band trim braked over the deck (`TR-SG-BAND-W/E`), nothing fastened across
  the movement gap. Height is what the stock 48" tube
  gives, 40 1/8" (`notes/balcony_fascia_mounts.md`). Its posts stand in the brackets 1.518" outboard of the fascia
  face (`RailingType.fascia_post_offset`, ESR-3485 Fig. 10). `TR-SG-GUTTER` hangs 1" under
  the bracket bottoms (derived from them, 2026-10-31) and `TR-SG-APRON` laps from behind the
  drip's face into the trough; `test_catlin_balcony_guard_gutter.py` holds the clearance.
- **The court's house face is LP SmartSide 38 Series smooth panel since 2026-11-24**, on
  `W-B-S2-FR`/`W-B-S3-FR` (`EXT_2X6_LP_PANEL`, `SAUNA_LINER_ON_EXT_2X6_LP`: the house's girt
  stack, field-painted Benjamin Moore Potters Clay; `notes/court_face_lp_panel.md`). The girts
  stay at 24", off LP's 16" table, by the owner's call (sheltered, small, cheap to replace), so
  `structural.cladding_wind` is an UNKNOWN carrying the scaled estimate, not a PASS. **Brick is one
  switch away**: variant `court-face-brick` (`sunken_garden.cladding = "brick"` plus the two
  assembly swaps back to `GARDEN_FRAMED_2X6`/`SAUNA_LINER_ON_GARDEN_FRAMED`). `params/court_face.py`
  builds the wythe set and `OPTION.has_brick_face` gates the beam side in place. The brick
  bullets below describe that variant. Its fingerprints are pinned to main's pre-switch house
  except the 7 court records the structure lane re-derived (`test_court_face_variants.py`).
- Veneer `W-B-BRICK` (variant `court-face-brick`; both faces exposed; top at -13 1/3" since 2026-09-22 so
  `FS-SG-PORCH`'s 2x12s pass over it with 2 1/12" of air — nothing grades that gap) stands on
  `W-SG-BRKBM`, a 12" x 17-3/4" grade beam **bedded on stone** (`FB-SG-BRKBM`, drained NFS
  on the wall-bed plane): a soil-supported veneer footing, not a span (owner, 2026-11-04;
  `notes/sunken_garden_veneer_beam.md` §6k). `engineering/veneer_beam` skips a wall a
  bedding hosts, so `veneer_beam/W-SG-BRKBM` is retired; §6j's cage is kept as nominal and
  `bearing_tolerance` is no longer authored. Nothing grades its ~0.5 ksf bearing.
- **Flush on the house strips:** board -4..-6" on FT-B-S1..S4's face, concrete -6..-18",
  brick -6.0..-9.625". FT-SG-W1/E1 run 0.685" north to -6" so TB-SG-W1/E1 (now 2") share
  the beam board's plane; the stem boards stay at -6.685..-4.185" and stand on the extension.
  **The brick is 6 1/2" off the studs** — IRC 2024 Table R703.8.4(1)'s W2.8 row stops at
  6 5/8", so the margin is 1/8". Anything that moves the strip face, the board, the beam or
  the stud line spends it; `structural.veneer_cavity_width` measures it.
- **The ties are W2.8 adjustable wire, an R104.11 alternate.** MN 2020 is the 2018 IRC,
  whose table stops at 4 1/2", so the check reports `veneer_anchor/W-B-BRICK` (the AHJ
  request, no seal). It retires with no house edit when the profile adopts the 2021/2024 IRC.
- Nothing in the engine grades a thermal break for continuity — a `Footing`
  resolves to one blob with no polygon, so verify an adjacent gap directly (→
  DESIGN-LOG.md, "Exterior colour, balcony and veneer").
- `SG_VENEER_BEAM_14` = 12" pour + 2" of 40 psi XPS `Layer`. The beam is its
  own open wall-graph chain and takes the FALLBACK outward sign — do not trust
  it; verify against
  `test_catlin_contract_m3.test_the_veneer_beam_isolates_the_house_footing`.
- `FT-B-S1`..`S4`'s south face is **-4"** (`_GARDEN_END_TOE_TRIM`, via `offset`, keeping all
  25" of bearing); the beam's board and the footing boards sit flush on it. Anything
  re-centring these footings must keep that face (`_HOUSE_STRIP_FACE_IN` transcribes it).
- Brick's y is fixed at -6.0"..-9.625" by the beam; `N-B-BRICK-W`/`-E` sit at -4.06" with
  a 1.94" `air-gap`. x: **9'-6 1/2" / 26'-5 1/2"**, 1/2" off W-SG-W1/E1's clear faces — the
  two soft joints, both 1/2" Class 50 neutral-cure silicone over 5/8" rod (`params/court_face.py`,
  d/c 0.365, 0.731 if one takes the whole run; a Class 25 sealant FAILs that case). The 4"
  Emseal is gone. The reveals are `from_node("N-B-BRICK-W", ...)`, so moving that node means
  moving both offsets with it; `integrity.reveal_concentric` is the guard.
- **No EPS on the backup since 2026-11-04.** `_GARDEN_CURB_CORE`/`_GARDEN_FRAMED_OUTBOARD` are
  membrane + 4" XPS again; the 2" EPS would leave no cavity at all.
- **D-B-SUNKEN's approach is one Trex Tide Pool tread on a 40 psi foam bed** (owner,
  2026-11-03; `support_kind="foam_bed"`, `notes/french_door_catalog_installation.md` §6): no
  AridDek, no cross bearers, no concrete cantilever, nothing fastened to W-SG-BRKBM. Two blind
  recesses (`AO-B-SUNKEN-TREAD-BED` in the curb's tail, `AO-SG-BRKBM-TREAD-BED` in the beam's
  board) make room; Trex fascia box sides close the cavity at the reveal. The tread's back
  sits at the sill nose (6.6" above the court), ~1/2" under the beam top: its slot's outlet
  is an open UNKNOWN. (LP court face, the default: no beam; the nose drips onto SL-SG-FLOOR
  0.77" in from its edge, `drain_slab_ref`, graded in `resolve/exterior_door_foam_bed.py`; brick keeps
  the joint drain.) `integrity.doorway_assembly` tests the sections against every nearby
  solid, so a tread that grows into the beam is a FAIL.
- Do not anchor the wythe to `W-SG-W1`/`W-SG-E1` to cut anchor count:
  unreinforced brick can't span 18'-8" horizontally, and both ends want a soft
  joint — authored and graded since 2026-09-22, both 1/2" since 2026-11-04 (→
  DESIGN-LOG.md, "Exterior colour, balcony and veneer").
- Do not describe this beam as reinforcing `W-SG-W1`/`E1` — those walls already
  PASS `structural.foundation_unbalanced_fill` independently; the beam is the
  brick's footing and its thermal break, nothing more.
- Two engine bugs fixed here: `local_grade_elevation_m` now uses whole-polygon
  containment, not centroid, for footing shelter; `_exterior_shells_by_storey`
  now keeps holes over an open excavation floor rather than filling every
  interior ring once the court connects to the house.
