# Shell: framing module and envelope

House facts that must stay true. Reasons and rejected options: `DESIGN-LOG.md`, same section titles.
Live numbers: `haus check houses/catlin --only all`.

## Shell: framing module and envelope

36'x36' at sheathing, everything on the 16" o.c. module, exterior walls datumed on
`face("sheathing-ext")` (#43). One `EXT_2X6` on main, second and attic. Main exterior and x=18'
centreline studs are LSL (`layer_materials` `stud` -> `lsl`); upper storeys 2x6 SPF.

### Wall bracing (IRC R602.10, CS-WSP every line; decision #79)

`plan/braced_walls.py`, `notes/wall_bracing_layout.md`. **Two stories** (the basement is an R404 box,
the attic an R325.6 habitable attic with rafter-plate E/W sides); eave-to-ridge is measured from the
second storey's top plate.

- Item 6's x1.40 stays off only because `W-S-S1`/`W-S-W4` carry gypsum behind the plant-room liner:
  **do not take that board out**.
- Item 8: **`sheet_length` unstated is UNKNOWN**, and 8' sheets fail two lines. The house is **4x10
  15/32" CDX** (not OSB: it dries only inward once foamed), the garage 4x9 7/16" taped ZIP (owner).
- The hold-down credit (item 5) cannot be taken (intermittent methods only).
- The main NE corner carries `CN-M-BWHD-NE-N`/`-E` STHD14RJ (R602.10.7 condition 5), because
  WIN-M-KIT-E and WIN-M-KITCH-N sit 2'-7" off. Alternative: move them 16" **inboard**. **Never move
  them toward the corner.**
- A `RoughOpening` <= 24"x24" does not split a panel (no code states this; the two ERV hoods' and the
  porch hydrant's holes depend on it).

### Catlin truss wall

One girt tier outboard of the sheathing: 4" ccSPF crossed only by blocks, a 1/2" vent gap, flat
KDAT 2x4 girts at 24" o.c., then panel. Each crossing: three 3½x3½x1½ KDAT offcuts (4½") over every
**other** stud, one 8" TimberLOK (TLOK08) through girt + block + sheathing into the stud; a door sill
beam seats on HeadLOK HLGM10 into the floor's LSL edge rim and backer. **Do not add an inner tier**
(ER-859 §3.3.4.2.2).

- **The screw is chosen on thread, not length.** The 6" clamped stack must be plain shank: TimberLOK
  threads 2" (ESR-1078 Table 1A); **SDWS22 5"+ threads 3" and jacks the girt off**. Never substitute
  without reading thread length; the part is authored on `standoff_fastener_*`.
- The screw is the only load path. `structural.girt_fastening` reads ESR-1078 (head pull-through
  governs). **Mark the stud line on the girt face, drive on it (not on the block's
  centre), and inspect the pattern before the sprayer.** Head
  seats flush; a head that won't pull down means the wrong screw.
- **Girts run through wall joints** and stop only at a corner, an opening's jamb post or the end of a
  20 ft stick. Cut one on the stud **midway between two blocks**: the joint takes no block of its own.
  Every board has a screw within 17¾" of each end (`structural.girt_block_backing`).
- Blocks phase on 32" from the wall's **layout line** (not the stud phase); crossing tributary 32"x24"
  (`notes/catlin_truss_engineering.md`).
- Girt course module counts from the **sill datum, phase zero** (`course_datum="framing-base"`,
  `course_offset=0`; 23¼"+24k off the plate, #110). One module runs from base to rake, breaking only at
  the starter, a top course and the rake nailer.
- **New-opening rule:** head on a 24" multiple above storey datum (24/48/72/96"), or sill 3½" above
  one (`structural.girt_course_spacing`).
- Windows are outie, mount plane derived on the outermost furring face;
  `structural.truss_wall_opening_support` keeps jambs on wood.
- Everything outboard of sheathing is KDAT. Block and girt: one BOM row plus `3-2x4:kdat`.
- Swinburne revert: `EXT_2X6_SWINBURNE` and `notes/outie_window_truss_detail.md`.

### Partition tops

- **A nonbearing partition has one top plate** (owner, 2026-12-26; IRC R602.5): assign the
  `*_SINGLE_PLATE` variant. **A bearing wall keeps two** and stays on the base assembly.
  `W-S-WELL-KNEE` (guard) and `W-B-WELL-HEAD` (under a
  trimmer pack) keep two.
- **Tying a single plate.** IRC 2018 R602.5 asks only "not less than a single top plate" and states
  no tie. Shop practice, for the inspector to confirm: at corners, tees and end joints use Table
  R602.3.2's single-plate detail (3"x6"x0.036" galvanized plate, six 8d box each side; in a straight
  run 3"x12", twelve each side).
- **A partition's framing stops ¾" clear of whatever is over it** (braced laterally, released
  vertically) with Simpson **SDPW14500** (single plate; T-25, 3/8" predrill through the plate
  only). A gapped two-plate wall (`W-S-SS2`, `W-B-WELL-HEAD`) takes **SDPW19600** (T-40). The blocking between joists
  for it is billed nowhere.
- `plate_top_z_m` is framing (`resolve/partition_top.py`); `z1_m` is the body (gypsum, stair
  enclosure, wet wall; `resolve/platform.py`). **Do not collapse them** (`test_partition_top.py`).

### Fasteners into treated wood and schedules (decisions #105, #147)

KDAT and treated glulam take 304 SS S10ACN; `pt-syp` sills HDG A153; connectors bill their schedule's
nails; RF-HOUSE deck RSRS-01 ring-shank at 4"; garage/canopy decks 8d HDG 6"/12" (canopy blocked
edges from `DiaphragmSpec`); W-BW-SCREEN's ZIP 304 S8ACN at 4". Every authored schedule is counted
(`plan/framing_standards.py`, `notes/hl_site_bolts.md`); S-001 lists only the special ones.

### Ventilated cavity (decision #99; `notes/metal_trim_kit.md`)

**Breathes at the base, outlet at the N/S band, drains at every head.** All derived
(`resolve/rainscreen_closures.py`, `rainscreen_strips.py`, `opening_head_cap.py`), graded by
`integrity.rainscreen_cavity`.

- Base: K2 Z, perforated aluminium inverted U, steel base trim raised 1" (EPDM where it laps the U),
  panel end hung 1/8" over its foot; starter girt at S+2¼" so no KDAT touches aluminium.
- Heads: steel cap floors the cavity over each metal-wall window; heads are **not** outlets. Band: 1"
  outlet strip under the Transition Trim at +10'-5½". Sills, eaves, rakes and corners stay closed; jamb
  buck returns are a hold point.
- **The top stays closed: the roof deck oversails to the girt face**
  (`test_rainscreen_closures.py`).

### Foam and water

- No WRB: the foam is air/water/vapour/thermal (`spray-foam-ext`, `plan/transitions.py`). **Enverge
  OnePass HFO, IAPMO ER-859** (owner; lists WRB §3.5 at >= 1.5"), a performance spec
  (`notes/ccspf_spec.md`). **Required: >= 4" per pass by the evaluation report**, or the wall needs a
  cooling wait. Spray at 60-80 F on sheathing < 16% MC: two back-to-back passes (1" picture frame, then
  3"); **never a sub-1" flash coat**. **A substitute reopens the WRB item** (Minn. R. 1300.0110);
  fallback WALLTITE LWP (ESR-2642).
- Screws go in on the flat wall before tilt; fillet the foam to block sides.
- **No membrane laps onto the foam at an opening** (#102): a "raccoon" membrane goes on the buck side,
  edge and 4" sheathing band **before** the posts; posts banded 2" outer face only; pan drip coat runs
  the sill course. Never wrap a girt. Metal stands on the membrane, never behind it
  (`resolve/opening_raccoon.py`, `notes/opening_flashing_spec.md` §3).
- Stud bay is fibreglass except tub deck, saunas, plant rooms and `_GARDEN_FRAMED_STUD` (list in
  `plan/assemblies/walkout.py` among them).
- R-value: the card reads R-43.5; honest is about R-39.8 wood-only, R-37.9 with screws. `wall_r=40` is
  met wood-only, 2.1 short with fasteners; do not quote one as the other (engineering note §7).

### Cladding faces

Derived off sheathing in `params/cladding.py`: E-W 7.25" (`_WALL_OUTBOARD_IN`), N-S 6.75"
(`HOUSE_NS_OUTBOARD_IN`, read by `HOUSE_CLADDING_Y_FT` and `sunken_garden`). Court north line = brick
face less 3/8". **Thickness 1¼" is load-bearing** for those, `house_ext_layers_in` and exterior
devices in `plan/electrical.py` (check by hand).

### Panels and trim

- North and south walls: `board-batten-24`, **Metal Sales BBD75-1212**, 24 ga PVDF, 12" coverage,
  concealed direct-fastened (`plan/assemblies/board_batten.py`); east and west `pbr-panel-24`;
  `corrugated-panel-24` is the garage and the entry screen. **All metal on the property is 24 ga PVDF Linen White** (PVDF is 24 ga at
  Metal Sales). The 26 ga tags stay at 0 SF as reverts; tags read the gauge.
- **North/south to PBR is not a one-line revert** (tried 2026-12-28). The radon, vent, lineset and
  hydrant mounts there are sized for BBD75's 12" flats and leave PBR's (5 north, 5 south); four device
  blocks by the French doors meet PBR's wider jamb; D-M-ENTRY's casing meets the entry screen.
  Redraw those first.
- Keep `skin_family="standing-seam"` on both panels (flush edge). `exposed_fastener` is absent on
  purpose.
- The panel look is registered in ten places (materials.ts, palettes, `DetailCanvas.tsx`,
  `emit/draw/elevation_finish.py` `_BATTEN_PITCH_M` = 12", etc.; list in `DESIGN-LOG.md`): each silent
  if missed.
- **Panels max 20'**: gables joint with Transition Trim at +10'-5½" (`BBD_BAND_JOINT`), over the
  balcony (`TR-SG-BAND-W/E`, braked longer). It cannot go below ~123.5" nor move without the upper
  limit (`integrity.cladding_trim_fit`). PBR and corrugated run to 45'.
- **Trim is a derived kit**: a material's `trim_kit` (`library/trim/kits.py`) names profiles per
  condition, swept by `resolve/cladding_trim/`; `TR-G-STEMZ-*` stays authored. Darks come from
  `plan/exterior_palette.py`. `takeoff/cladding_trim.py` bills; prices are estimates.
- Garage ridge is the vented peak (52131XX over Profile Vent 6441899 on 6540000 clips); its NFA is the
  open Metal Sales question. House rake is stock 52126XX; jamb/sill/head brakes are site bends
  (`notes/metal_trim_kit.md`).

### Wind and support (a manufacturer read, not engineered)

`structural.cladding_wind` grades BBD75 from the guide's p.13 row
(`Material.published_cladding`) both ways; inward governs. Fastener values are the advisory
`structural.cladding_fastener`. Guards refuse the row if girts exceed 2'-0", coverage, screw, member
or gauge change, or wind basis rises (screw length is increase-only). East and
west PBR reads its own library row (314 out / 330 in at 2'-0", sheet only: face screws are not graded).

- The guide's 24" spacing and R703.1.2 close the substrate question; no tech letter needed.
- 58 psf is kept though a newer sheet says 75 (irreconcilable; ask when quoting).
- **ESR-4729 is a roof-panel report: do not reintroduce it.** Only Western States (no load data) and
  Metal Sales permit open girts; substituting needs a second girt course or a deck.

### Screws and washers

- B&B: **304 SS #10-12 x 1½"**, one per panel per girt (`10A150TQPSSN`; no 316 stocked). **Nothing
  longer than 1½"** (2" tips stand off the foam by a hair); no drill point. PBR face screw 1½".
- **The EPDM washer is the 100-year limiter** (15-40 yr): annual look, washer campaign ~yr 30-40,
  order painted heads. Capped-head screws rejected. Confirm bonded stainless washer, 24 ga rating and
  **non-conductive EPDM** (Steelscape bars conductive carbon-black washers on 55% Al-Zn);
  drive with a depth-setting nosepiece, **never an impact**. Sidelaps: 304 bi-metal ¼-14 x 7/8"; screw
  corrugated in the valleys.
- Also watch the base-of-wall salt zone, treated-wood contact (keep the girts; upgrade the backer coat,
  `notes/board_batten_girt_span.md` §7.10), sealants, paint.

### Corners and sheets

- Corners are 4-stud (`corner_style="4-stud"`, `preferences.toml [framing] corner`); the garage wall is
  3-stud (no exterior foam). Girt courses butt at corners.
- Sheathing meets edge to face at an L (`framing_owner` runs through,
  `ResolvedJunction.sheathing_through`); other layers mitre.
- **Sheathing is laid sheet by sheet** (#146, `SHEET-LAYOUT-STANDARD`, `plan/framing_standards.py`):
  vertical joints on a member centre with 7/16" of face (`structural.sheathing_edge_support`,
  `notes/sheet_layout_oracle.md`); moving a stud or opening moves joints and count.

### Wall board policy

- Walls are **1/2" regular** (not lightweight) (`*_HALF` in `library/assemblies/partitions_half.py`);
  ceilings 5/8". Keep 5/8": `W-B-STR` (Type X both faces, for the battery) and `W-B-STR3` (Type X, R302.7, **do not
  retype back**), garage walls, `gwb-stem`, the `gwb-well` linings at `FO-S-STAIR`/`FO-M-STAIR`.
- Upgrades are 1/2" material swaps only: `gwb-ar` (hall, stair, mudroom, RM-S-BED1/2/3 faces; standard
  1/2" regular or Type C accepted if not stocked), `gwb-mr` (bath, laundry; BATH2's shower walls
  `gwb-glass-mat`), `gwb-c` (solid acoustic and `_X_HALF`).
- STC upgrades only where `advisory.acoustic_adjacency` finds a sleeping room on a noisy wall with no
  door. Channel is dropped on door walls. Bath ceilings 5/8" MR via `Room.ceiling_lining`.
  `W-S-BD1`/`BD2` keep 5/8" `INT_2X4_RC_SINGLE_PLATE` (STC 48; the 1/2" channel cites 42, under 45). Reasons:
  `DESIGN-LOG.md`, "Wall board policy".

### Partitions and sound

- `INT_2X4_PARTITION_HALF_SINGLE_PLATE` has no insulation; `W-S-SS2` uses `INT_2X4_RC_HALF`, channel on the **north**
  face (the south face carries the spiral landing's ledger). Rated STC 34 at 16"; **the card over-reports
  its R** (no `CavityFill`): never quote it.
- Left uninsulated on purpose: `W-A-BATH-S`, `W-M-HS3` (a decision). `W-S-SBS`, `-BW1`..`BW4` are plain
  1/2" (undercut doors). `W-M-BDN1` is `INT_2X4_PARTITION_HALF_SINGLE_PLATE` (ensuite).
- `INT_2X6_BRG_HALF` has an empty cavity and no channel; `W-S-C2C` and `W-M-C2` are accepted gaps (a
  channel would step a face in the open).
