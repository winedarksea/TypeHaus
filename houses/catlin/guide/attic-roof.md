# Attic and roof

House facts that must stay true. Reasons and rejected options: `DESIGN-LOG.md`, same section titles.
Live numbers: `haus check houses/catlin --only all`.

## Roof

- `RF-GARAGE` is the RDM vented peak under the same 7" cap (52131XX) as the canopy, one ring, no step.
  R806.2: ridge vent plus eave intake (rake soffits are not intake). Coplanar abutting roofs share the
  longest roof's seam datum; open ridge ends take field-formed closures. House leaders are 3x4 black
  aluminium with an adapter into 4" PVC.

## The eave water chain (`params/roof_trim.py`)

`RF-HOUSE`'s west/east eaves, bottom to top: field membrane, Image II Extended Eave 52124XX (gutter apron behind its face), membrane strip-in (9" provisional), Image II pan
hemmed round the eave lip, 6" black K-style gutter (lip 1/2" below the roof line), 3x4 downspout. Rakes are stock Residential Rake 52126XX.

- **Geometry is derived** (`EaveStack`, `resolve/roof_image_ii_eave.py`, `gutter_formed.py`); layers move
  the gutter. `RF-HOUSE` has no fascia, offsets come off the eave face. Catalog lips are FORTIFIED §4.5's
  drip on a thin, provisional bearing.
- **`Material.skin_family="standing-seam"` on walls and roof** keeps the flush edge; dropping it on either
  silently reverts to fascia-and-drip-edge.
- **Read `test_catlin_eave_water.py` before moving any of these numbers.**
- Eave sealed with **no secondary outlet** (decision; mock-up pending): **do not cut weeps.** Every exposed
  rib end is filled (64032XX), hem beaded, leg taped (`notes/roof_eave_rib_end_sealing.md`).
- Gutter: one seamless piece a side, hangers 12" o.c., optional perforated guard (`notes/box_gutter_sizing.md`).
  Open: no tested hanger rating (`plans/TODO.md`).
- `notes/roof_wall_eave_detail.md`.

## Attic and roof

### Shape and structure

- Hot-roofed cathedral attic: rafter plates E/W (not knee walls), gables N/S, ridge N-S, 6:12, zero
  overhang.
- **A flush gable wall carries the roof's edge; no I-joist stands in or beside it** (owner, 2026-12-25;
  decision 240). Each gable's double raked plate takes the deck edge, nailed 4" o.c.; 36 joists. Do not
  author end joists back. Only past an eave or rake overhang does one stay, against the gable's inner face.
- **The gables and every N/S wall under them are BEARING** (IRC R202; owner). Their windows author
  `header_spec="2-2x6"` on edge; without it the house minimum makes them 2-2x8.
- **Eave blocking is a 2x6 on edge on the plate, tight to the sheathing** (`eave_blocking="2x6"`), lower
  bay only; ccSPF fills over it and solidly to the plate's inside face. The gutter girt screws into it
  (`roof_wall_eave_detail.md` K3).
- **Every attic station answers to this line**: roof underside = 1½" + x/2 above the attic subfloor top
  (240.75"; #109), mirrored past x=18'. Partitions' raked plates stop ¾" under it
  (`notes/partition_top_deflection.md`). An opening head at `h` needs `x_outer_jamb >= 2 x (h + 2")`.
- `FS-ATTIC` authors its ceiling inline (`plan/storeys/attic.py` can't import `params/`); `RM-S-PLANT`
  uses `Room.ceiling_lining`.
- **Roof build-up**: 11⅞" TJI 230 @ 24", 5" ccSPF against the deck + R-30C batt, 5/8" CDX, self-adhered
  butyl membrane, standing seam (`notes/roof_flash_and_batt.md`).
  - Unvented under R806.5 item 5.1.3 (`code.R806_5_unvented_roof`): **no interior Class I vapour retarder,
    ever** (no ceiling poly or vapour-barrier primer).
  - Condensation is N/A by design (`r806_5_deferral_message` defers only where R806_5 passes). **Do not restore a
    permeable underlayment or vent mat.** The butyl self-seals the seam screws, the roof's real water risk.
  - 24" is a table read (`notes/roof_rafter_span_read.md`). H8s on SPF at eave and ridge (H2.5A barred
    above 3:12).
  - The deck overhang spanning the wall girts is graded by nothing. Stack depth reaches the gutter through
    `params/roof_panel`.
- **Supported ridge, not a rafter-tie roof**: `RB-HOUSE`, a 5½"x3½" LSL plate on a 6:12 double bevel,
  bears continuously on the `W-A-C*` wall (`ridge_seat="bearing"`, `structural.ridge_bearing`). Hardware
  is H8s through beveled web stiffeners, LSTA18, SDWS22 plate screws. The eave is a double 2x6. Bought as
  three 12s. Revert to hangers: `notes/ridge_beam_detail.md` "Swap-back".

### Rooms

- **`FO-A-HALL`** (stair well + hall run open to the roof): `purpose=STAIR` must be explicit (else no
  guard check at all). Both attic wells are drawn to the finished faces and lined (`gwb-well`). **Never add x=10' to `FS-ATTIC.joists.bearing_refs`** (global; it would cut every
  joist line).
- **`RM-A-STUDIO`**: `HOBBY` (owner's craft room), `catlin-vinyl-gatsby`, uid `CAR401AAAA`. **Retyping it
  BEDROOM** raises the R403.5 requirement and brings back R310 and the R314 pair; `WIN-A-S-JUL-W`,
  `AL-A-STUDIO` are kept for it. If so, do not swap the two CO alarms (`R315_co_every_sleeping_area`).
  As drawn its glass is 10.3 sf against 10.7 (head-limited area, R304.3), so it passes on R303.1 Exceptions 1
  and 2 (rated fixtures); variant `attic-four-windows` passes it on glass. Lumen claims in
  `plan/lighting_attic.py` are stale. `REG-A-HP-WEST` stays.
- Studio eave services are **exposed by choice** (owner), declared in `RM-A-STUDIO.exposed_services`.
  Boxing them was rejected.
- **`RM-A-STUBATH`**: the tag must stay (never `RM-A-STUDIO-BATH`: it would prefix-match the studio's
  luminaires). `x=9'-7½"` is `W-S-DC2`'s axis. Shower vent `PR-A-STUBATH-SH-VENT` is 1½" (2" bores 68%).
  No `humidity_class` (WET would pull ROOF into the condensation walk).
- **`RM-A-POCKET`** (storage behind `W-A-STU-N`): `D-A-POCKET` in its south wall, a door not a scuttle
  (manifold, hood and vent head inside; IRC M1305.1.3 wants a passage, light, receptacle): a stock 24x36 steel
  access door on the sole plate (`sill_height` 1½"), flange on the studio face, flat 2x4 head.
- **`RM-A-STUDY`** is a `STUDY_CLOSET` (not habitable). `AL-A-COMBO` there.
- Walls split at tees (`W-A-C2`, `W-A-N2`, `W-A-W1`), tag/uid stay on the piece with the opening;
  `N-A-WW-N` is `open_end`; `test_ridge_beam_depth.py` pins `RB-HOUSE.bearing_refs`.
- Built area (label) is `head_limited_area_m2`; takeoffs read `area_m2`. RM-A-POCKET and RM-A-EAST-UNFIN
  are conditioned but not finished area (`resolve/conditioned_area.py`, `finished_area.py`,
  `notes/conditioned_floor_area.md`; the R403.5 requirement is read from them).

### Attic services

- ERV hoods: see the ventilation guide.
- **`CD-A-DATA-NE` routes south**, the only way (`FO-A-HALL` severs west-east north of the studio).
- **West chase is lanes** (x 9"..38"): HP-FEED 1'-0", STUBATH 2'-0", ATTIC 2'-4½", 3'-0" free. The collar
  turning west furthest north takes the westmost lane.
- **FS-ATTIC has no web openings**: ducts ride along a bay or on the deck.
- `DU-A-ERV-R-STUBATH` riser at y=21'-8½" in `W-A-STU-W` (the bath's only 5½" cavity): the grille sits at
  3'-0" and the riser stops under the vents. Raising it re-opens the crossing.
- `RM-S-BED3` has no ERV pickup; it returns to System 1 (owner) through `REG-S-HP-BED3-RET`
  (`notes/system1_return_path.md`). `DU-A-ERV-R-ATTIC` is RETURN and serves the manifold's return port.
- **Level-2 extract is a flat trunk in J12's D pockets** (owner): 8x4 at x=27", off a 6x4 neck from
  `DU-M-ERV-EXH-FEED`, five 4" side taps, one run per D pocket (`mep.open_web_panel`). LIVING shares BED's
  lane (`plan/erv_balance.py`). Supply lanes: BED 83¾", STUDY 106⅞". `notes/erv_static_budget.md` §10.14,
  §10.20-10.21, §10.30, §10.35 (the static budget charges each path its own trunks and every tee on it).

### Study void, spiral stair and posts

- **`FO-A-STAIR` is the study's opening to the roof**; `ST-S2A` is a Mylen Condor 60 spiral centred on
  (311", 69"), 10 treads. It ends at `FS-A-LAND`, 19.6" under the attic floor; the kit's platform is that landing's
  southeast corner and `ST-A-STEPS`, three risers, goes on west. `BM-M-SPIRAL`, one 4-ply LVL, carries the
  column and both posts; the study floor stops at x=279½" (**no further**: headroom over the top tread). **Do not move the centre east**: 1/4" of
  headroom is left under the platform. No post at the landing's east end (it would stand on the base plate).
  Two answers are owed before permit or order (`tasks.toml`). Trimmer packs: south spans the wall for wind, north
  spans clear over `W-S-SS1`/`SS2`; `SS2` carries the landing's ledger. `notes/study_landing.md`, `study_void.md`,
  `spiral_stair_basis.md`, `spiral_column_load.md`, `attic_hook.md`. Study and attic study are one volume for
  light/heat/vent.
- **Well posts**: `P-M-STRWELL-S`/`-SS` stand under the landings with their face on the flight's last riser
  line; partition, skirts and risers stop on that plane. Concealed SPF 4x4s in `W-B-WELL` on `PD-B-WELL`
  (16x24x8" thickened slab; ungraded, `notes/stairwell_post_pad.md`). Landing edges and stairhead header
  stand one riser board past the last riser line (`notes/stair_nosing_basis.md`,
  `u_stair_split_landing.md`). Move ST-M2S and both move.
- **The study edge is a stepped partition plus casework**: `W-A-SN` keeps the door on the y=9'-0" segment;
  only its wall geometry satisfies `FO-A-STAIR`'s north guard edge (furniture never does).
- `FURN-A-STUDY-BUILTIN`: one 60" bay, x=22'-5⅜"..25'-4¾", front y=8'-9¾"; `SB-A-STUDY` keeps the 9⅞" oak shelf.
- **`D-A-STUDY`** is a Murphy flush-mount bookcase door (owner; `DT-INT-BOOKCASE30`, sold by RO inch):
  30x80, RO 32x82, x=18'-6¼"..21'-2¼", west-hinged in-swing, flat 2x4 head. **Do not widen or move it
  east** (header clears W-A-SN's raked plate by ⅛"). Red-oak casing on the study face only, lapping ½";
  flush the jamb to the study face. Verify threshold, jamb and floor blocking against the unit.
- `FURN-A-STUDY-BRIDGE-FRONT` is one oak infill (`notes/study_bookcase_bridge.md`); `ED-A-STUDY-SW` on
  `W-A-C1`.
