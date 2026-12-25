# Shell: framing module and envelope

House facts that must stay true. Reasons and rejected options: `DESIGN-LOG.md`, same section titles.

## Shell: framing module and envelope

- **Wall bracing is prescriptive IRC R602.10, Method CS-WSP on every line** (2026-09-22,
  decision #79; `plan/braced_walls.py`, `notes/wall_bracing_layout.md`). 67 panels — 26
  main, 32 second, 9 garage — each one a full-height run between openings, measured off the
  resolved model. **The dwelling is TWO STORIES and the count is derived**: the basement is
  an R404 concrete box and the attic is an R325.6 habitable attic whose east and west sides
  are rafter plates, so neither carries a braced wall line. **The attic still costs
  something** — the eave-to-ridge factor is measured from the second storey's top plate to
  the ridge (11'-3", the 15-foot row at x1.15 / x1.30), not from the roof's own 9'-4" eave.
  Since the dining triad (2026-11-16), main E1 has 14'-9" provided against 12'-7" required
  (the smallest margin); every line clears.
  - **Two factors are the ones to watch.** Table R602.10.3(2) item 6's **x1.40** is off
    every line only because `W-S-S1`/`W-S-W4` carry gypsum behind the plant room's PVC liner —
    take that board out and the second storey's south and west lines go from 7.41' to 10.37'.
    Item 8's **x2.00** (horizontal blocking omitted) turns on the sheathing layer's
    `sheet_length` against the plates: **unstated is UNKNOWN**, and at 8-foot sheets TWO
    lines FAIL (main E1 0.59, main S1 0.77). **The house
    is 4x10 15/32" 4- or 5-ply CDX (not OSB: it dries only inward once foamed), the garage 4x9 7/16" taped ZIP**
    (owner, 2026-09-22; `notes/wall_bracing_layout.md` §4). Item 5's x0.80 hold-down credit cannot be taken at all — it is published for the
    intermittent methods, so the NE corner's devices buy an end condition, never length.
  - **The main NE corner carries two 800-lb devices** (owner, 2026-09-22; R602.10.7 end
    condition 5): `CN-M-BWHD-NE-N`/`-E`, STHD14RJ cast into the basement wall top, because
    WIN-M-KIT-E and WIN-M-KITCH-N sit 2'-7" off the corner and leave a 17" sliver instead of
    a 24" return. **The standing alternative is to move those two windows 16" INBOARD.**
    **Never move them toward the corner** — that is the one direction with no answer. The
    second floor's DTT2Z pair (and its DF-L posts) went with WIN-S-BED3-N on 2026-11-16:
    both upper lines now run sheathed into the corner.
  - A `RoughOpening` no larger than **24" x 24"** is a service penetration and does not
    split a panel. No code section states that threshold; AO-M-ERV-OA, AO-S-ERV-EA and
    AO-M-PORCH-HYD depend on it.
- 36'x36' at sheathing; everything on the 16" o.c. module; exterior walls carry
  `alignment=face("sheathing-ext")` as the vertical datum (#43). Side-wall stack is 2x6
  throughout — one `EXT_2X6` on main, second and attic. Main-storey exterior and x=18'
  centreline studs are LSL via `layer_materials` `stud` -> `lsl` (stud line only, bills
  `2x6:lsl`); upper storeys dimensional 2x6 SPF.
- It is a CATLIN TRUSS WALL outboard of the sheathing, ONE girt tier: 4" ccSPF crossed only
  by the blocks, then the block's proud 1/2" as a continuous vent gap, then one tier of flat
  horizontal KDAT 2x4 girts at 24" o.c. in free air, then the panel. Each crossing: three
  loose 3-1/2"x3-1/2"x1-1/2" KDAT offcuts stacked to 4-1/2" over every OTHER stud, clamped
  by one 8" FASTENMASTER TIMBERLOK (TLOK08) through girt + block + sheathing, 1-1/2" into
  the stud (a door's sill beam seats: HeadLOK HLGM10 into the floor's LSL edge rim and its backer). There is only ONE tier — do not add a second inner one; the foam needs no
  backing (ER-859 §3.3.4.2.2, 7-1/2" vertical) (→ DESIGN-LOG.md, "Shell: framing module and envelope").
- **AN INTERIOR PARTITION'S FRAMING STOPS 3/4" CLEAR OF WHATEVER IS OVER IT** (2026-09-19) —
  the rafter soffit in the attic, the joist or SIP soffit everywhere else — and a Simpson
  **SDPW19600 DEFLECTOR** screw spans that gap: braced laterally, RELEASED VERTICALLY, so the
  deck deflects onto nothing and no partition becomes a prop. 58 walls, 188 screws, one per
  crossing (24" o.c. under a parallel member; one blocked bay per module between them — and
  **that blocking is billed nowhere**). The part is the 6"/0.195" one and NOT because 6"
  reaches: Simpson publish the 5" SDPW14500 for a single 2x or a built-up plate to 2-1/4"
  and the SDPW19600 for the DOUBLE 2x this house frames. T-40, not T-25; 3/8" predrill
  through the plate only.
- **TWO TOPS, AND ONLY THE FRAMING ONE MOVED.** `plate_top_z_m`/`top_z*_m` are the framing
  and belong to `resolve/partition_top.py`; `z1_m` is the BODY — the gypsum bill, the stair
  enclosure, the wet wall a riser climbs — and stays with `resolve/platform.py`. Cutting the
  body at the joist soffit too costs FAILs (`code.R312_1_1_stair_open_side`,
  `mep.wet_wall_occupancy` x3). Do not re-collapse them; `tests/test_partition_top.py` says
  so out loud.
- THE SCREW IS CHOSEN ON THREAD, NOT LENGTH (2026-09-12). The CLAMPED STACK is 6.0" — girt
  1-1/2" + block 4-1/2"; the 1/2" ply is nailed to the stud and is NOT a member being drawn
  together — and plain shank has to span it. TimberLOK threads 2" (ESR-1078 Table 1A) and
  clears it exactly. The SDWS22800DB this wall carried until 2026-09-12 does NOT: every
  SDWS22 of 5" and longer threads 3" (IAPMO UES ER-192 Table 1), so 1" of thread stood
  inside the stack and jacked the girt off its blocks. **Never substitute a screw here
  without reading its thread length.** The part is authored on the girt band's `FramingSpec`
  (`standoff_fastener_*`), and the takeoff bills exactly it.
- THE SCREW IS THE ONLY LOAD PATH per crossing, no second tier, no nail. Since 2026-11-23 a
  PRESCRIPTIVE read of ESR-1078 (`structural.girt_fastening`, every girt wall; no engineered
  item left on these walls): D + 0.6W with prying, girt wet (C_M 0.70) at C_D 1.6, head
  pull-through governing at 0.842; LSL walls read withdrawal by NDS 12.2-2 at ESR-1387's SG. Mark the stud line across
  the girt face as it's laid: the screw is blind through 6" of wood into a 1-1/2" target,
  invisible once the foam is on — inspect the pattern before the sprayer arrives. Head seats
  FLUSH; a head that will not pull down means the wrong screw.
- There is no WRB — the foam is air/water/vapour/thermal; `plan/transitions.py` names
  `spray-foam-ext` as the water/thermal plane. **THE FOAM IS ENVERGE ONEPASS HFO, IAPMO
  ER-859** (owner, 2026-10-21), selected because its report lists WRB (§3.5, ≥ 1.5"), which
  closes the water-plane approval. It stays a PERFORMANCE SPEC (owner, 2026-09-16):
  `notes/ccspf_spec.md` §1 is the requirement, §2 the qualifiers (also Heatlok HFO High
  Lift, SealTite PRO HFO; OPTIMAXX unread), §2a everything rejected. The one that cannot
  slip: **≥ 4" per pass by the evaluation report**, or the wall needs a cooling wait or a
  second visit. Heatlok HFO *Pro* (2"/pass) and Corbond IV (ER-146 lapsed 2026-07) do not
  qualify. Spray only at
  60-80 F on dry (< 16% MC) sheathing, as two back-to-back passes in one visit (1" picture-
  frame pass, then 3"); one 4" pass is acceptable. **Never a sub-1" flash coat** — Huntsman
  and JM both say it under-cures and loses adhesion. **A substitute reopens the WRB item**:
  no other qualifier lists WRB in its report (ESR-4073 and ER-565 do not, whatever Huntsman's
  literature says), so its water plane is a Minn. R. 1300.0110 alternate-approval request
  (notes/catlin_truss_engineering.md §9). WALLTITE LWP (ESR-2642 §4.5) IS WRB-listed but
  2"/pass: the fallback if OnePass is unavailable (ccspf_spec.md §2b).
  Wood and the screw pass happen on the FLAT wall before tilt; fillet the foam against the
  block sides (BSI-048), never butt square.
- Everything outboard of sheathing is KDAT — one BOM row, plus `3-2x4:kdat` for the block.
- **Treated-wood fasteners are counted** (decision #105): KDAT and treated glulam take 304 SS
  `S10ACN` (`Project.treated_framing_fasteners`, an allowance off R602.3(1)), `pt-syp` sills the
  HDG A153 default; every ZMAX/HDG/stainless connector bills its schedule's nails (SSA8D,
  SSNA10D, SSA10D, HDG 8d/10d/16d, SD9112); RF-HOUSE's deck is RSRS-01 ring-shank at 4" o.c.,
  the garage/canopy decks 8d HDG 6"/12" (the canopy's blocked edges too, off its `DiaphragmSpec`)
  and W-BW-SCREEN's 7/16" ZIP 304 `S8ACN` at 4" edges.
  **Every authored schedule is counted (decision #147):** walls bright 8d at 6"/12" off
  `plan/framing_standards.WALL_SHEATHING_NAILING`, subfloors glued + WSV212S off `SUBFLOOR_FASTENING`,
  PVC trim and the Trex box sides off `Material.trim_fastening`, the HL angles' bolts and lags
  derived from the grip (`notes/hl_site_bolts.md`). S-001 lists only the special ones.
  Blocks are on the STUD module, every OTHER stud, at 32" from the wall's LAYOUT LINE (girts
  run their own 24" module) — 32"x24"=5.33 ft2 is the crossing tributary in
  `notes/catlin_truss_engineering.md`. Block phase is solved for 32", not 16" — reusing the
  stud phase puts half a facade's segments on the wrong parity.
- **The 2" cavity breathes in at the base, out at the N/S band, and drains at every head**
  (2026-10-29, decision #99; `notes/metal_trim_kit.md` "Wall base stack", "Band outlet",
  "Closure inventory"). Base: K2 Z → a 2"x2" perforated aluminium inverted U on the pan →
  steel base trim with its foot raised 1" (S+1", EPDM where its leg laps the U) → the panel
  end on a perforated strip (no pads); the starter girt and blocks start at S+2-1/4", so no
  KDAT touches aluminium. Net free area 83 cm2/m (DIN 18516-1: 50). Heads: a steel K6 cap
  floors the cavity over every metal-wall window and laps the 58114XX by 1"; the panel end sits
  on a strip; heads are NOT outlets. Band: a 1" outlet strip under the Transition Trim at
  +10'-5 1/2" (77 cm2/m); the upper panel hangs 1/4" over the trim's shelf on no strip (BBD75 p.40). At the four mixed corners the band ends 1/16" short of the BBD75 side's C-Closure, under the corner leg that rides the C (`resolve/cladding_trim/corner_closures.py`). All DERIVED (`resolve/rainscreen_closures.py`, `rainscreen_strips.py`,
  `opening_head_cap.py`), graded by `integrity.rainscreen_cavity`, billed in `[bug_screens]`.
  Sills, eaves, rakes and corners stay closed; jamb buck returns are a hold point. **The top
  stays closed: the roof deck oversails to the girt face**, pinned by
  `test_rainscreen_closures.py`. Clip it back to the sheathing and the whole cavity opens into
  the eave.
- Girt course module counts from the SILLS' datum (the storey datum), phase ZERO
  (`course_datum="framing-base"` + `course_offset=inch(0)`), not the wall base and not the
  plate, which stands 3/4" higher on the subfloor (decision #110): the story pole reads
  23-1/4" + 24k off the plate. One module
  runs unbroken from wall base through the gable rake, breaking only at a starter (band
  bottom), a top course (level wall), and a rake nailer (gable's raked top, field one board
  clear).
- NEW-OPENING RULE: head on a 24" multiple above the storey datum (24/48/72/96"; 3/4" less
  above the sole plate), or sill 3-1/2" above one — this phase is the only one keeping every bay ≤24.00"
  (`structural.girt_course_spacing` FAILs otherwise) (→ DESIGN-LOG.md, "Shell: framing
  module and envelope").
- Windows are OUTIE, mount plane 6" out from sheathing on the outermost furring layer's
  outer face (derived, never authored, so unaffected by cladding-depth changes).
  `structural.truss_wall_opening_support` keeps every RO jamb within a flange's bearing of
  wood.
- **No membrane laps onto the foam at an opening** (2026-10-30, decision #102): the foam face
  there is the back of the 1/2" slot behind the KDAT posts. A pre-foam "raccoon" on the buck's
  wall side, front edge and a 4" sheathing band goes on before the posts, and the foam laps it;
  posts take a 2" band on the outer face only; the pan's drip coat runs the sill course face and
  underside (`resolve/opening_raccoon.py`, `notes/opening_flashing_spec.md` §3). Never wrap a girt.
  Metal stands on the membrane, never behind it: the trim sweeps off its bearing face, the sill
  upstand rises to the unit, and every window pan (garage too) tucks behind the sill trim (2026-11-16).
- Cladding faces are derived off sheathing in `params/cladding.py`: E-W (PBR) 7.25"
  (`_WALL_OUTBOARD_IN`), N-S (board-and-batten) 6.75" (`HOUSE_NS_OUTBOARD_IN`, read by
  `HOUSE_CLADDING_Y_FT` and `sunken_garden`'s `house_ext_layers_in`). The court's north line
  is the brick face less 3/8" (-10"), not a gap off the cladding. Exterior devices in
  `plan/electrical.py` still need checking by hand.
- The Swinburne truss (vertical `laid="edge"` framing) is one swap away:
  `resolve/framing/truss_frame.py` sits behind its own predicate, the girt frame is a
  sibling on `standoff="block"`, and the old layer tuple survives verbatim as
  `EXT_2X6_SWINBURNE` (referenced by nothing) — revert steps in
  `notes/outie_window_truss_detail.md`.
- R-value card reads R-43.5; honest is ≈R-39.8 wood-only / ≈R-37.9 with girt screws counted
  (blocks are framed, not a `CavityFill`; girt credited its own R though outboard of the
  vent gap). `wall_r=40` is met wood-only (39.85) and 2.1 short with fasteners in — don't
  read either number as the other. See engineering note §7, §7.1.
- Stud bay is FIBREGLASS, not mineral wool, EXCEPT tub deck, saunas, plant rooms, and
  `_GARDEN_FRAMED_STUD` — do not sweep those next time (list in `plan/assemblies.py` above
  `EXT_2X6_SWINBURNE`).
- **Wall board policy (2026-10-23).** Walls are 1/2" regular (`INT_2X4_PARTITION_HALF` and its
  siblings, `*_HALF` in `library/assemblies/partitions_half.py`). Ceilings stay 5/8" (rafters
  and trusses at 24" o.c.). The walls that keep 5/8" are the ESS closet (advisory owner rule),
  `W-B-STR`/`W-B-STR3` (Type X, R302.7, "do not retype it back"), the garage walls and the
  `gwb-stem` band, and `FO-S-STAIR`/`FO-M-STAIR`'s `gwb-well` linings (the joist clip is struck behind them).
  "Regular" means standard weight, never lightweight (UltraLight) board.
  Upgrade boards are all 1/2" and are swapped by material only: `gwb-ar` on hall and stair faces
  and in the mudroom, plus RM-S-BED1/2/3 faces (2026-11-28: lower 48" on BW1-BW4, full height on SS2 and the exterior linings, where a band breaks window returns; not BD1/BD2) (a supply-yard item: 1/2" standard-weight regular or Type C is an accepted
  substitute where it is not readily stocked at a reasonable price); `gwb-mr` on bath faces and the laundry (BATH2's two closed shower walls are DensShield glass-mat, `gwb-glass-mat`, 2026-11-06); `gwb-c` (Firecode C) on solid acoustic walls and the staggered `_X_HALF` partitions.
  STC upgrades go only where `advisory.acoustic_adjacency` finds a sleeping room sharing a wall
  with a noisy room and no door between them. Resilient channel is dropped on the door walls
  (undercut doors leak more than a channel saves). Bath ceilings are 5/8" mold-resistant via
  `Room.ceiling_lining`. Owner's rule and the reasons: DESIGN-LOG.md, "Wall board policy (2026-10-23)".
  W-S-BD1/BD2 stay 5/8": IR-761's 1/2" Type X + channel build tests 43-46, under 45 at its lowest run (2026-11-28 amendment).
- `INT_2X4_PARTITION` has NO insulation. Exception: `W-S-SS2` uses `INT_2X4_RC_HALF` (resilient
  channel, STC 42 cited) instead of a batt.
  - Rated STC 34 (USG SA924/UL U305/U314) at 16" o.c. — do not difference against the old
    insulated 36; different test series. Card over-reports it too: no `CavityFill` means
    `analysis._layer_rsi` bills the stud layer as solid SPF (R-6.4 vs honest ~R-2.5-3),
    harmless only because `INT` excludes it from `mn_energy` — never quote the card here.
  - Knowingly left uninsulated (fix, if wanted, is a retype to `INT_2X4_RC`, not a batt):
    `W-A-BATH-S`, `W-M-HS3`. `W-M-HS3` (laundry ↔ living) is a decision, not an oversight
    — see DESIGN-LOG.md, "The laundry is not acoustically treated".
  - **`W-S-SBS`, `W-S-BW1`, `W-S-BW2`, `W-S-BW3` and `W-S-BW4` are plain 1/2" partitions
    (2026-10-23).** Each has an undercut door into the hall, so the channel's STC does not
    reach the room. `W-S-BD1`/`W-S-BD2` keep the 5/8" `INT_2X4_RC` (cited STC 48), the only
    cited channel wall that clears 45; the 1/2" channel cites 42.
  - **`W-M-BDN1` returned to `INT_2X4_PARTITION` on 2026-09-30.** The ensuite serves this
    bedroom's occupants; removing the channel avoids a 1/2" face step where it meets
    `W-M-BDN2`. Its bathroom face and the 3 1/2" plumbing cavity remain in place.
- `INT_2X6_BRG` (now `INT_2X6_BRG_HALF`) has an EMPTY cavity and no channel. Two segments of
  it stand between a sleeping room and something noisy: **`W-S-C2C`** (RM-S-SUITE ↔ the second
  storey's east rooms) and **`W-M-C2`** (RM-M-BED's line continued north past N-M-C1). Both are
  accepted gaps (2026-10-23): their faces carry `gwb-mr`/`gwb-ar` swaps, not a channel, because a
  channel would step a face in the open where neither has tees at both ends (see DESIGN-LOG,
  "Wall board policy (2026-10-23)").
  - On `W-S-SS2` the channel is on the NORTH face, BATH1's; the south face is the study void's
    north edge and the spiral rail's 1 3/4" clearance is measured to it.
- Cladding split by orientation: `board-batten-24` (1,678.3 SF, Metal Sales **BBD75-1212**,
  24 ga concealed DIRECT-fastened PVDF, **12" net coverage**) on the 20 east-west-facing
  walls; **`pbr-panel-24`** (1,416.6 SF) on the rest. The north and south walls select
  BBD75 assembly variants in `plan/assemblies/board_batten.py` (→ DESIGN-LOG.md,
  "Shell: framing module and envelope").
  - **Every metal face on the property is 24 ga PVDF Linen White (81) since 2026-09-14**, and
    the gauge is not a preference: at Metal Sales PVDF *is* a 24 ga product (the 24 ga colour
    guide is the PVDF palette; the 26 ga guides are MS Colorfast45, which is SMP), so the
    authored "26 ga PVDF" on the E/W walls and the garage was probably not a purchasable
    combination. Secondary reasons: hail (Twin Cities corridor, insurers exclude cosmetic
    denting, 24 ga dents and oil-cans less — gauge has ZERO corrosion effect) and one colour
    on every face, which also neutralises St Paul §63.110's advisory on street-facing
    materials. Linen White is the highest SRI in the Metal Sales line — SR 0.73 / TE 0.86 /
    **SRI 89** — which is the point: bounce daylight into the tree-shaded rear gardens.
    Caveat: SRI is NIR-weighted, no visible LRV is published, and it is NOT a low-gloss
    colour. **Two new house-local tags, `pbr-panel-24` and `corrugated-panel-24`**; the 26 ga
    rows stay at 0 SF as documented reverts. Tags read the GAUGE, which is why they had to
    move and `board-batten-24` did not.
  - Thickness stays 1-1/4" — LOAD BEARING for the same four consumers listed above
    (`_WALL_OUTBOARD_IN`, `HOUSE_CLADDING_Y_FT`, `house_ext_layers_in`, `plan/electrical.py`).
    `skin_family="standing-seam"` must stay on BOTH panels or the flush zero-overhang edge
    reverts to fascia-and-drip-edge on all four edges. `exposed_fastener` is deliberately
    ABSENT (`T09150HWAM` is 1,634 field: 1,009 E/W PBR, 604 garage, 21 entry screen, plus 427 sidelap
    stitches as `SL2 #14 Bi-Met 300`; skin above the plate included).
  - Ten separate registrations render the appearance across `ui/src/three/materials.ts`,
    `ui/src/nordic/palette.ts`, `emit/gltf/palette.py`, `emit/draw/palette.py`,
    `ui/src/components/DetailCanvas.tsx`, and `emit/draw/elevation_finish.py`'s
    `_BATTEN_PITCH_M` — each silent if missed; full list (→ DESIGN-LOG.md, "Shell: framing
    module and envelope"). The `elevation_finish.py` one is the trap: without its
    finish-first branch it draws 16" seam pitch, not 12" battens. Both `_BATTEN_PITCH_M`
    and `ui`'s `BATTEN_PITCH_M` carried **20"** until 2026-09-14 — authored against no named
    panel and never re-struck when one was named — and `_CORRUGATED_LAP_M` carried 32", which
    is the ROOF coverage where the wall is 34-2/3". Both drew a line where no joint is. The
    ui's `ribHalfWidth` is a FRACTION of the module, so it had to be re-struck with the pitch
    (0.05 -> 0.0833) to keep the drawn cap at 2".
  - **Metal trim is a derived kit, not authored runs** (2026-10-27; basis and counts in
    `notes/metal_trim_kit.md`). A material's `trim_kit` (`model/cladding_trim.py`: `PBR_KIT`,
    `BBD_KIT`, `CORRUGATED_KIT`) names a `TrimProfile` per condition, and `resolve/cladding_trim/`
    sweeps it from the published section: base, wide/corrugated outside corners, the BBD75 band
    (one run per N/S wall segment, at +10'-5 1/2", Linen White like the panel, cut at
    D-S-BALCONY; over the balcony the authored `TR-SG-BAND-W/E` stands in for it), window/door/small-RO opening trim (every door takes the kit head), and the
    W-BW-SCREEN ends. The `TR-H-CORNER-*` runs are gone; `TR-G-STEMZ-*` stays (Metal Sales PVDF
    flat on the stem band). Every exterior dark is coloured from `plan/exterior_palette.py`
    (`METAL`, `WINDOW`; `notes/exterior_darks.md`). `takeoff/cladding_trim.py` bills it by part and stock length with closures,
    sealant and fasteners, and the roof's eave/rake/closed ridge as Image II pieces; prices are
    `prices.toml [cladding_trim]` (estimates) and the panel $/SF rates were cut 12% (an assumption, no source).
    A window frame box stops at the mount plane (`test_cladding_trim_frame_box.py`); a hydrant
    bore under 6 in takes no trim. The garage ridge is the vented peak (52131XX over Profile Vent 6441899
    on 6540000 clips, 2026-11-01); Profile Vent's NFA under the clip is the open Metal Sales question. The house rake is stock 52126XX; the jamb, sill and head
    brakes are site bends from 24 ga flat (`notes/metal_trim_kit.md`).
  - The panel is **Metal Sales BBD75-1212**, 12" coverage, 24 ga (re-named 2026-09-14; the
    tag `board-batten-24` reads as the GAUGE and does not change). **BB75-1111, named
    2026-09-11, is the CLIP-fastened sibling** — its wall-base detail wants a clip and two
    screws where BBD75's wants one screw at the nail strip, which is the model §6 of the note
    has always used. Structurally identical (both guides publish 43/58 psf at 2'-0"); BBD75
    is cheaper to install (~9% fewer panels, ~840 screws and no clips against ~2,000 and
    ~1,000). 12" is 3.0x PBR's panel count, which is why `prices.toml` labour sits near the
    top of its band. **Panel length maxes at 20'** (recommended, p.13), so the 31.4' gables
    joint with Transition Trim 55536XX at +10'-5 1/2" (`BBD_BAND_JOINT`; +19'-0" until
    2026-11-19): the lower panel is 11'-4 15/16", the upper 19'-9 3/4" to the gable peak, so the
    joint cannot drop below ~123.5". It sits just over the balcony, where the trim, braked
    longer (`TR-SG-BAND-W/E`, `params/sunken_garden.py`), oversails the deck edge as its rear
    flashing; the band girt lands on the 120" course. Never move it without both limits.
    `integrity.cladding_trim_fit` measures that run up the whole facade. PBR and corrugated run
    to 45'.
  - A MANUFACTURER READ, not an engineered item, since 2026-09-22 — `wall_panel/W-A-N1` is
    RETIRED (DESIGN-LOG; note §8). The guide's p.13 row is authored as
    `Material.published_cladding` on `board-batten-24` and `structural.cladding_wind` grades
    it BOTH ways: bending d/c **0.315** outward (18.27 psf ASD vs 58) and **0.317** inward
    (13.64 psf ASD vs 43 — **inward governs**, by 0.7%; note §5b). Footnote 2's exclusion
    ("does not address web crippling, fasteners, support material or load testing") is
    printed on every finding and answered by the guards: the maker's NAMED screw at the
    maker's spacing into wood thicker than "1x". The NDS §12.2 withdrawal (**0.182**, 1-1/2" screw) and
    AISI S100 pull-through (**0.118**) are the `structural.cladding_fastener` ADVISORY — no
    item, no seal. Permit line: "Exterior wall covering — wind pressure" (blocking). The
    drift guards refuse the row if the girts widen past 2'-0", the coverage, screw, member or
    gauge change, or the wind basis rises — the screw's LENGTH is increase-only. PBR stays prescriptive on Metal Sales' own PBR CTR
    (1/2026): **318 psf** at 2'-0" in 24 ga, 236 in 26.
  - **The substrate question is closed by the CODE, not by a letter.** IRC R703.1.2 asks for
    a wind-load path by ASTM E330 test or by design analysis and says nothing about a solid
    substrate; BBD75-1212 lists an ASTM E 330 Load Test; and the allowable table is indexed
    on FASTENER SPACING from 2'-0" (narrowest) to 6'-0", so a 24" girt is at its strong end.
    The 07/2026 CTR's sheathing-only summary badge is a copy artifact — the same row says
    `10" & 12" COVERAGE` on a sheet showing ONE panel at 11". No Tech Services letter needed.
  - **58 psf is kept although a newer sheet publishes 75.** The 07/2026 CTR re-publishes this
    panel at 42/75 off a LOWER section, which is not reconcilable in either limit state
    (scaling 58 by the section ratio gives ~25-29, not 75). Recorded, not adopted; a question
    for the Rogers branch when quoting, not a gate. **BBD75-1212 also carries no product
    approval at all** — the CTR scopes FL47647.1 to "BBD75-1010 only", and BB75's is "over
    Sheathing". Florida approval is not a Minnesota requirement.
  - ESR-4729 DOES NOT COVER THIS WALL — Western States' ROOF-panel report, 24 ga min over
    16 ga steel. Do not reintroduce it. Of eight surveyed, only Western States and Metal
    Sales permit open girts, and Western States publishes no load data at all (doc 4209-22,
    read in full) — substituting another forces a second girt course or a continuous deck.
  - **The B&B screw is 304 SS and a counted part** (owner, 2026-10-31; decision #105): 842 ea,
    `panel_fastener_part` on `board-batten-24` with no pitch, so one per panel per GIRT at the
    girt band's own 24" (the tributary `cladding_wind` grades), `[hardware]` "10A150TQPSSN"
    (ST Fastening, stocked; no stocked 316 was found). The A153-D option is dropped.
  - Cladding screw is **#10-12 x 1-1/2"** since 2026-09-22 (owner, D3): withdrawal 0.334 →
    **0.182**, tip still inside the girt. Metal Sales stocks only the 1" (8243100, plated).
    Before that the stocked **1"**, wood-point (Type 17), 316 stainless or
    ASTM A153 Class D HDG — **REVERSED from the 2" specified 2026-09-11 to 2026-09-14.** That
    2" rested on one clause, "fasteners should extend 1/2" or more past the inside face of
    the support", and the clause does not carry it: the GIRT is the support and the tip
    emerges into a vent gap and then ccSPF, buying nothing; the same rule yields 0.034" of
    thread on the guide's own 7/16" OSB row against 0.596" here; and the load table footnotes
    fasteners out by name, so NDS §12.2 governs the fastener and every length passes it.
    **2" is affirmatively rejected** — its tip stands 0.476" into a 0.500" vent gap, 0.024"
    off the ccSPF, so ~840 tips are one thin girt or one overdrive from the foam. Nothing
    longer than 1-1/2", ever. A drill point would ream its
    own thread out of the nailer. PBR's face screw stays 1-1/2".
  - **The EPDM washer is the 100-year limiter, not the screw** — 15-40 yr against 300-series
    stainless in painted Galvalume "matching the expected life" of the cladding (MCA 09/2025)
    and painted AZ50 at 50-375 yr. Annual look, washer campaign ~yr 30-40, painted heads on
    the order. **Capped-head screws were reviewed and rejected (2026-10-27)**: the ones
    offered have carbon shanks (into treated KDAT) and the domed-washer ones are 304 and too
    long. Instead the order confirms a stainless bonded washer and a 24 ga steel rating, and
    the crew drives with a depth-setting nosepiece, never an impact. Sidelaps are a 304
    bi-metal 1/4-14 x 7/8" lap screw (no wood behind a lap); corrugated is screwed in the
    VALLEYS. Record: `library/hardware/fasteners.py`, `prices.toml` [hardware].
    Ranked after it: base-of-wall salt zone (ungraded here), treated-wood contact
    (KEEP THE GIRTS — `notes/board_batten_girt_span.md` §7.10; read the end tag before
    ordering and upgrade the BACKER coat), sealants, then paint.
  - Revert = select the corresponding PBR assemblies on the twenty walls; `pbr-panel-24` and its
    `prices.toml` row stay live on the other elevations. The `pbr-panel-26` /
    `corrugated-panel-26` rows sit at 0 SF as the gauge revert.
- Every exterior corner is construction-correct, 4-stud. Layout grid is struck from the
  building's outside sheathing corner: all four facade lines origin `+0.0000"`; 217 of 241
  exterior module studs land on exact 16" multiples (24 exceptions are the corner posts);
  all 31 exterior windows centre on that grid.
  - `EXT_2X6` and `PLANT_EXT_2X6_HUMID` carry `corner_style="4-stud"` (`preferences.toml`'s
    `[framing] corner` states it once) — valid because the continuous exterior foam, not the
    post cavity, is the primary insulation. `resolve/framing/solver.py::frame_model`
    resolves a corner's style from BOTH incident walls (→ DESIGN-LOG.md, "Shell: framing
    module and envelope"). `GARAGE_WALL_2X6` stays 3-stud (no continuous exterior foam);
    `structural.corner_style_matches_preference` is scoped accordingly.
  - The corner box is RETIRED for the girt band (courses butt at the corner, nothing
    full-height to cap); `FramingSpec.corner_cap`/`TrussFrame.corner_box` still fire for any
    band that asks (`EXT_2X6_SWINBURNE` still does).
  - Sheathing meets edge to face at an L, never overlapping: the `framing_owner` wall's panel
    runs through the corner and the other's edge butts its back
    (`ResolvedJunction.sheathing_through`); every other layer mitres 45°.
  - **Sheathing is laid sheet by sheet** (decision #146, `SHEET-LAYOUT-STANDARD` in
    `plan/framing_standards.py`): every vertical joint lands on a member centre with 7/16"
    of face under each edge (`structural.sheathing_edge_support`); collinear walls are one
    run. Moving a stud, king or opening moves the joints and the sheet count
    (`notes/sheet_layout_oracle.md`, W-G-S by hand).
