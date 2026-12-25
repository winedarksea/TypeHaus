# Attic and roof

House facts that must stay true. Reasons and rejected options: `DESIGN-LOG.md`, same section titles.

## Roof

RF-GARAGE is the RDM vented peak under the same 7" 52131XX as the canopy (one cap
ring, no step); R806.2 passes 873/553 in2: 562 ridge on Profile Vent's 23.4 in2/ft + 311 eave intake
(48 LF x 6.48). Rake soffits are not intake. Coplanar abutting roofs
share the longest roof's seam datum. Open ridge ends take field-formed closures. House leaders
are Metal Sales 4 x 3 1/2 with a rect-to-round adapter into the 4" PVC.

## The eave water chain (`params/roof_trim.py`)

- `params/roof_trim.py` — the eave water chain on RF-HOUSE's west/east eaves, stacked bottom
  to top on the deck: field membrane → PBR 5 x 4 box gutter 58079XX (level, back behind the
  eave face, 3-1/2" flange up under the eave leg) → Image II Extended Eave 52124XX (catalog
  legs-and-bends section, `resolve/roof_image_ii.py`, gated by `Material.roof_edge_trim_kit`)
  → membrane strip-in (GCP IWSDET-102 opt. 2, TL-15; 9" is provisional) → Image II pan hemmed
  round the eave lip → downspout. The gutter's place is derived, none typed: `EaveStack`
  (`resolve/roof_image_ii_eave.py`) gives its origin from the roof layers, and the engine
  sweeps it as one piece with end caps (`resolve/gutter_formed.py`). Rakes are stock
  Residential Rake 52126XX, its foot on the eave leg. The catalog lips are FORTIFIED §4.5's
  drip, graded on the **resolved** deck bearing (2.036" vs 2", thin and provisional); a fascia
  edge (canopy, garage eaves) keeps the derived formed drip (`resolve/roof_drip_edge.py`).
  RF-HOUSE has **no fascia**, so every offset is measured off the eave face. "Continuous" is
  `Material.skin_family`, not tag equality — the walls are exposed-fastener PBR and the roof
  is mechanically seamed, and they read as one skin because both declare
  `skin_family="standing-seam"`. Drop that on either and the flush edge silently reverts to
  a fascia-and-drip-edge detail nobody has drawn. The lap order is enforced by
  `packages/engine/tests/test_catlin_eave_water.py` — read it before moving any of these
  numbers. Hanger, splices, outlet fitting and snow protection are open (`plans/TODO.md`).
  Every exposed eave rib end is filled with 64032XX, the hem beaded and the leg taped per the
  2026 guide (`notes/roof_eave_rib_end_sealing.md`, `resolve/roof_eave_rib_ends.py`); the eave
  is sealed with **no secondary outlet, by decision**; the membrane holds that water, mock-up
  pending. Do not cut weeps.
  The chain is ordered in `_CHAIN_MATERIAL`, the house's one exterior dark. See
  `notes/roof_wall_eave_detail.md`.

## Attic and roof

- Attic is a hot-roofed cathedral space: rafter plates E/W (not knee walls), gables N/S,
  ridge N-S, 6:12, zero overhang.
- **Eave blocking is a 2x6 on edge on the plate, tight to the sheathing** (`eave_blocking="2x6"`
  on RF-HOUSE; 36 blocks, one per bay). Lower bay only, so ccSPF fills over it, the heel
  foamed solid to the plate's inside face; the air barrier is the sheathing band plus that
  foam, not the block. It is also what the gutter girt screws into. See `notes/roof_wall_eave_detail.md` K3.
- **The line every attic station answers to**: roof underside is `1 1/2" + x/2` above the 3/4"
  attic subfloor top (240.75"; decision #109, amended 2026-11-10 by the double eave plate),
  mirrored past x=18'-0" — 9'-1 1/2" at the ridge line, 7'-0" at x=13'-9", 5'-0" at x=9'-9",
  3'-0" at x=5'-9". Every height quoted in `plan/` (window
  head, can light, receptacle, door, duct, furniture, vent riser) is measured from this
  line — **and since 2026-09-19 the seven attic partitions answer to it too**: their raked
  top plates stop 3/4" under it, where they used to rake to the roof DECK plane and run
  11-7/8" of plate through the rafter above (`notes/partition_top_deflection.md`). Corollary for an opening: a head at `h` needs `h + 2"` of rake: `x_outer_jamb >= 2
  x (head + 2")`. (→ log4.md, "Attic and roof" — the 6:12/knee-wall history and cost
  delta)
- `FS-ATTIC` is also the 2nd storey's ceiling: authors `ceiling_below` (5/8" gypsum)
  inline, since `plan/storeys/attic.py` is `# haus: editable` and can't import `params/`.
  Exception: `RM-S-PLANT` uses `Room.ceiling_lining` instead.

- `RM-A-WEST-UNFIN` is now four rooms (was 598 sf unused loft):
  - `FO-A-HALL` (x 10'-0"..18'-0", y 22'-6 3/8"..35'-5 3/8"): stair well + hall run open
    to the roof underside. `purpose=STAIR` must be explicit — `code.R312_1_guard` filters
    on it and `code.R312_1_guard_height` never walks a void, so `CHASE` would drop
    fall-protection checking entirely. Never add x=10' to `FS-ATTIC.joists.bearing_refs`
    for this void — the field is global to the deck and would cut all ~34 joist lines
    including the 17 over the suite.
  - `RM-A-STUDIO`: `Occupancy.HOBBY` (the owner's craft room, 2026-11-11; a bedroom only
    maybe later), `floor_finish="catlin-vinyl-gatsby"` over `plywood-subfloor`, uid
    `CAR401AAAA` (retagged in place). `RM-A-STUDY` next door is oak. HOBBY is habitable
    (R303/R304/R305, receptacle spacing) but not sleeping. **Retyping it BEDROOM adds 15 cfm
    to R403.5** (199.4 delivered vs 203.0, a FAIL) and brings back R310 and the R314 pair;
    `WIN-A-S-JUL-W` and `AL-A-STUDIO` are kept so that conversion needs no rework.
    - 13.6 sf glazing, none addable (south gable mirror about x=18' is fixed; dormer/roof
      penetration excluded). R303.1 has passed on daylight since 2026-09-10 via
      `ResolvedRoom.head_limited_area_m2` (146 sf, area under the roof UNDERSIDE per
      R304.3) rather than the whole 356 sf — needs 11.7 sf glazing (has 13.6).
      `code.R305_ceiling_height` now reads to the gypsum too (`roof_underside_depth_m`,
      2026-11-02): 125 sf at 5'-0", 85% at 7'. RM-A-STUDY is a `STUDY_CLOSET` (not habitable,
      out of R304/R305); RM-A-STUBATH passes on Exception 2. Revert lives in `_r303_floor_area`
      (`checks/code/residential/ventilation.py`). (→ log4.md, literal-reading risk)
    - Exception 1's lumen floor no longer binds this room while it passes on daylight —
      `plan/lighting_attic.py` claims of R303.1-required fittings are stale (room carries
      2,327 rated lm over 146 sf). `REG-A-HP-WEST` stays regardless (heat, and
      `mep.ventilation_distribution`'s fresh-air supply).
  - **The studio eave's services are exposed by choice** (owner, 2026-10-29: "a little
    rustic"): the three lav lines along `W-A-STU-W` and the four west-deck ducts, declared by
    `RM-A-STUDIO.exposed_services`. UPC 312.4 / IMC 603.15 ask protection only where damage is
    likely, never concealment (code basis at the Room). Boxing them into the pocket by moving
    `W-A-STU-N` was rejected (DESIGN-LOG, "Studio eave services").
  - `RM-A-STUBATH` (x 9'-10 7/8"..17'-8 5/8", y 17'-6 3/8"..22'-1 5/8", catlin-vinyl-gatsby). Tag
    must stay `RM-A-STUBATH`, never `RM-A-STUDIO-BATH` — `electrical.room_lighting`
    matches `ED-{room.tag[3:]}-*` and the longer tag would prefix-match the studio,
    merging luminaire sets. x=9'-7 1/2" is `W-S-DC2`'s axis (no stud to bore); y=17'-4" is
    a joist line under `W-A-BATH-S`'s sole plate. The shower's own vent is
    `PR-A-STUBATH-SH-VENT`, 1 1/2" in the 2x4 `W-A-HALL-S` (a 2" bores 68%) into the lav
    revent; `PR-A-STUBATH-VENT` is the 2" wet-wall riser from (9'-7 1/2", 20'-8"). The bar's
    supplies run inside `W-A-BATH-S` and stub out: the SUNNERSTA is open-frame, and
    `mep.run_in_finished_volume` grades the attic against its roof (#94). No `humidity_class` set (NORMAL like every other bath) —
    WET would pull ROOF into the humid-room condensation walk for nothing.
  - `RM-A-POCKET` (x 0..9'-7 1/2", y 22'-4"..36', STORAGE). Door `D-A-POCKET` is in the
    SOUTH wall of `W-A-STU-N`, not the x=10' wall (far side is the void/shaft). A 24x36
    access leaf under the rake (H = 1 1/2" + x/2), flat 2x4 head (R602.7.4): a built-up
    header runs into the raked plates, which `structural.member_interference` grades since
    2026-10-29. Door not scuttle: ERV manifold, OA hood, `VR-M-STACK` head
    sit inside, so IRC M1305.1.3 wants the passageway plus its light and receptacle
    (`ED-A-POCKET-LT1`, `ED-A-POCKET-RC1`). `ResolvedRoom.head_limited_area_m2` is what the plan label
    and `haus build` report beside `area_m2` (whole attic: 496 of 1,171 sf built); every
    takeoff still reads `area_m2`.
  - Walls split for this void: `W-A-C2` (×2), `W-A-N2`, `W-A-W1` — a mid-span tee leaves
    `resolve/topology.py`'s junction solver without a shared endpoint; TAG/UID stay on the
    piece keeping a hosted opening. Exception: `W-A-STU-W`'s north end dies short into
    `W-A-STU-N`'s face, so `N-A-WW-N` carries `open_end=True`. `RB-HOUSE.bearing_refs`
    names all five segments; `test_ridge_beam_depth.py` pins the tuple.
  - ERV hoods: the DISCHARGE is on the NORTH face, +17'-0" at x=2'-0" (second). **The INTAKE is
    on the WEST wall of the mud closet since 2026-11-27** (`W-M-W1C`, y=27'-6", +1'-0"; IMC 401.4
    wants 10 ft from the garage, 17 ft here; the duct drops through `FO-M-ERV-OA-DROP`, one bay,
    no joist cut; `mep.erv_terminal_lot_lines:DU-ERV-OA` is suppressed on the placeholder
    parcel, re-grade when the survey lands). The rest of this bullet is the north-wall history —
    off the attic GABLE (where the leg crossed both gable windows' ROs) and, since
    2026-09-15, off the WEST facade too (`plan/mep_erv_outdoor.py`). The gable objection is about
    W-A-N* at +23'-0" and never applied to W-M-N3B/W-S-N3B. (→ log4.md, why the gable failed)
  - `CD-A-DATA-NE` routes SOUTH — the only option, since
    `FO-A-HALL`'s maxy is `W-A-N2`'s gwb face, severing every west→east route north of the
    studio. `DU-S-ERV-HP-FEED` (92 cfm) sets the chase section, turning east at y=21'-10 5/8"
    in the bay and up through `FO-A-ERV-HPFEED-E` onto the deck into `EQ-S-ERV-MIX`.
  - **The west chase is lanes, not one line** (D2, 2026-09-19). At x=1'-0" the 6:12
    underside is 7 1/2" over the deck and there is no second tier, so five runs drawn on that
    one station were fourteen `mep.run_interference` pairs. It widens to x 9"..38" and each
    radial takes its own lane — HP-FEED 1'-0", STUBATH 2'-0", ATTIC 2'-4 1/2"; 3'-0" is free
    since BED3's radial was retired (2026-11-11); BATH1 drops where it stands. Lane order is fixed: the collar turning west FURTHEST NORTH
    takes the WESTMOST lane, or west legs cross their neighbours' south legs.
  - **FS-ATTIC is I-joist with NO web opening**, so a duct rides ALONG a bay or on the deck —
    there is no crossing bays as there is on `FS-S-WEST`. That is why all north-south attic
    travel is on the deck, and why each radial's east leg is a bay assignment: STUBATH
    21'-8 1/2" (stacked over HP-FEED, the only free tier there), ATTIC 20'-8"; the 18'-0" bay
    is free. STUBATH came down 34.1 -> 27.8 LF.
  - **`RM-S-BED3` has no ERV pickup; it returns to System 1** (owner, 2026-11-11). The 55 LF
    attic radial `DU-A-ERV-R-BED3` is gone; `REG-S-HP-BED3-RET` (12x12 filter-back ceiling
    grille at (26'-5 1/2", 32'-8"), 6'-7" north of the supply) rises a 12x6 through
    `FO-A-HP1-BED3-RET` and runs south on the deck into `EQ-S-ERV-MIX`;
    `D-S-BED3` is back at the stock 1/2", and BED3's 5 cfm went to the kitchen (11).
    `DU-A-ERV-R-ATTIC` is RETURN, like every stale-air pickup, and it is what serves
    `EQ-A-ERV-MAN-EXH`'s return port. `notes/system1_return_path.md`.
  - `DU-A-ERV-R-STUBATH`'s riser is at y=21'-8 1/2" in `W-A-STU-W` — the bath's ONLY 5 1/2"
    cavity, and the suite's wet wall. Both drains hold the axis south of 21'-4 5/8", so that
    station is the first one north of them; it lands between the 21'-4" and 22'-0" studs and
    bores nothing. The two VENTS run that axis end to end at 3'-5"..3'-9" above the attic
    floor, so the grille (`REG-A-STUBATH-EXH`) sits at 3'-0" and the riser stops under them
    (2026-09-26). Raising it again re-opens the crossing.
  - **Level-2 extract is a FLAT trunk in J12's D pockets** (owner 2026-11-07, routed 2026-11-08):
    an 8x4 at x=27" (the one x where every truss's 9x4 R2 lines up) off a 6x4 neck from
    `EQ-M-ERV-MAN-EXH`'s top collar, capped 6" past BATH2's take-off (2026-11-20); five 4" takeoffs
    on shop-made side taps, each in its own bay, plus MUD's on the neck. **Shared legs:** LIVING off BED's 83 3/4" lane at y=12'-8"; the parent
    carries the branch's flow (`plan/erv_balance.py`). Supply lanes on the upper tier: BED
    83 3/4", STUDY 106 7/8"; the 42 1/4" lane is free. One run per D pocket
    (`mep.open_web_panel`). Pressure: §10.14, §10.20.
  - **The static budget charges a path only the trunks on its own route** (2026-11-11,
    `checks/mep/erv_routes.py`), every plenum it passes THROUGH (riser air expands into
    the basement boxes too), and a trunk it leaves at a tap only to that tap
    (`erv_segments.py`, 2026-11-12, note §10.21): supply via `DU-B-ERV-R-SAUNA-SUP` governs
    at 0.579" -> 199.4 cfm (note §10.30). A same-size tee is a branch when its FIRST vertex lies on the
    parent. Junction losses are still ungraded.
  - `AL-A-COMBO` is in `RM-A-STUDY`, `AL-A-STUDIO` in the studio. `AL-A-STUDIO` is beyond
    code while the studio is a craft room. If it becomes a bedroom again, swapping the two is a hard FAIL:
    `code.R315_co_every_sleeping_area` fails if every CO alarm on a storey is inside a bedroom.
  - `code.N1103_6_whole_house_ventilation` grades the DELIVERED 199.7 cfm against **186.5**
    required (five bedrooms since 2026-11-11): MN 1322 R403.5 on 4,824 sf of conditioned floor area,
    measured to the outer face of the structure (sheathing / foundation concrete, not the
    ccSPF, girts or cladding), each stair well deducted once on the storey above
    (`resolve/conditioned_area.py`, `notes/conditioned_floor_area.md`). +13.2 cfm (§10.30). With the
    studio as a bedroom it was −3.0 (a FAIL, with R303.1 Exception 1 in four rooms); 2 cfm or
    less short would be UNKNOWN. RM-A-POCKET and RM-A-EAST-UNFIN stay conditioned (inside the
    hot roof, holding ducts) and leave only the FINISHED area (`resolve/finished_area.py`).

- **`FO-A-STAIR` is the study's opening to the roof (2026-12-21)**, x 246"-425.5", y 5.25"-105.75", less
  the nook (x to 282", y to 42", `FS-A-NOOK`). `ST-S2A` is a Mylen Condor 60 spiral centred on
  (277", 74"), 12 treads, 13 risers at 9.23", platform in the nw quadrant. **Do not move the centre**:
  the sloped ceiling holds it west (78" at x=276.08"), the 27 3/4" way in holds it east, the kit rail's
  1 3/4" to `W-S-SS2` holds it south. `FURN-A-STUDY-CURB` keeps feet off the platform's last strip.
  The two trimmer packs are one length, wall to wall: the south one spans the wall for wind, the
  north one spans clear over `W-S-SS1`/`-SS2` (deflection gap, nothing bears). `notes/study_void.md`,
  `spiral_stair_basis.md`, `spiral_column_load.md`; the hoist is `attic_hook.md`.
  The study and attic study light, heat and ventilate as one volume.
- **`P-M-STRWELL-SS` is the third well post** (`y=31'-2 1/8"`), under ST-B2M's
  half-landings, whose corner is a rim end no host wall reaches. **Every well post stands
  under its landing with its face on the flight's last riser line**, against the partition's
  end stud (2026-11-20): the partition, `W-M-WELL`'s end, both skirts and the head riser
  boards stop on that one plane (`bearing._against_partition_end`). Since 2026-11-16 both well
  posts are concealed SPF 4x4s (`POST_CONCEALED_SPF`) inside `W-B-WELL`, standing on
  `PD-B-WELL`, one 16x24x8" thickened-slab pad cast with `SL-B-FLOOR`
  (`notes/stairwell_post_pad.md`; nothing in the engine grades it). `bearing.py` derives no
  landing post where an authored post rises through the corner, so ST-B2M has none. **Every landing edge and
  stairhead header stands one head riser board past the last riser line** (plus the carpet
  on ST-B2M), so the last tread is a full going; the posts and upper-flight rails follow
  (2026-09-28, `notes/stair_nosing_basis.md`). Over `FO-M-STAIR`'s hole, so
  full-height to `SL-B-FLOOR` like `P-M-STRWELL-S`. See `notes/u_stair_split_landing.md`; move
  ST-M2S and both move. ST-M2S's lower landing rim needs no third post: its ledger runs through
  the `W-M-C5`/`-C5B` split (2026-11-09).
- **The study edge is a stepped conventional partition plus separate casework.** `W-A-SN`
  retains the purchased door on the front y=9'-0" segment; west/rear/east returns enclose
  the explicit `PC-A-STAIR-BOOKCASE` pocket. Only its validated wall geometry can satisfy
  the named north-edge interval of `FO-A-STAIR`; furniture never supplies guard coverage.
- `FURN-A-STUDY-BUILTIN` is one wall-attached fixed run, x=22'-8"..30'-8 3/4", front at
  y=8'-9 3/4", with its back on `W-A-SN-REAR`'s south finish. `SB-A-STUDY` is rehosted to
  it and keeps the 9 7/8" owner-stock oak shelf depth. A 2 5/8" filler closes the west end.
- **`D-A-STUDY` is a Murphy flush mount sitting in its framing** (2026-10-14): face frame on
  W-A-SN's study finish (y=8'-9 3/4"), body through the 32x82 RO, back 3 3/4" proud on the
  loft (swing) side, nothing over `FO-A-STAIR`. Red oak casing (TRIM-STANDARD's `DoorTrim`, derived) on
  the study face only, lapping the face frame 1/2" (`BookcaseDoorSpec.casing_lap`); the
  factory casing ships unused. The 4 9/16" jamb stands 1/16" proud of the 4 1/2" wall: flush it to
  the study face, ease the loft side.
- `FURN-A-STUDY-BRIDGE-FRONT` is one 13 3/4 x 60 x 3/4" owner-stock oak infill in the casing
  plane, x=255 5/8"..269 3/8", from the east leg to the bookcase filler; one 4/4 oak row in
  `haus millwork`. `ED-A-STUDY-SW` is on W-A-C1, clear of the door.
  Cut list and allowance: `notes/study_bookcase_bridge.md`.
- `D-A-STUDY` keeps its uid and wall-hosted semantics but uses `DT-INT-BOOKCASE30`: a
  custom-width Murphy (owner 2026-11-01; sold by the inch of RO), 30x80 nominal, 32x82 RO from
  the finished floor, 28 3/4 x 78 1/2 x 8 1/4 body, 36 1/2 casing, 24 1/4 passage (scaled from
  the 36" chart; Murphy to confirm), 1 1/2 hinge-side clearance. RO x=18'-6 1/4"..21'-2 1/4",
  as far west as framing allows (west king on the wall's end): W-A-SN's raked plate falls
  1/2"/" east and clears the header by 1/8" — don't widen it or move it east. It is west-hinged in-swing and uses the explicit flat 2x4
  nonbearing header. Published clearance envelopes are not a calculated pivot sweep; verify
  threshold anchorage, jamb fastening and floor blocking against the delivered unit.

- **Roof is flash-and-batt in the joist bay**: 11-7/8" TJI 230 @ 24" o.c., 5" ccSPF
  against the deck underside + R-30C batt in the remaining 6-7/8", 5/8" CDX plywood,
  self-adhered butyl membrane, standing seam. R-53.2 at 13.1" deep; interior is paint on
  gypsum only. Oracle: `notes/roof_flash_and_batt.md`. (→ log4.md, prior nailbase stack +
  cost delta)
  - Legal with ZERO above-deck foam under IRC/MSRC R806.5 item 5.1.3 (air-impermeable
    insulation at the sheathing meets Table R806.5, air-permeable insulation directly
    under it): 5" ccSPF = R-32.5 against R-25 (zone 6)/R-30 (zone 7). Graded by
    `code.R806_5_unvented_roof`. NO interior Class I vapour retarder, ever — item 2 makes
    a ceiling poly or vapour-barrier primer a code-FAIL, not just a preference.
  - Condensation check reports NOT_APPLICABLE on this roof by design — a steady-state
    Glaser walk can't grade a stack sealed cold-side by a 0-perm metal panel.
    `condensation._r806_5_deferral` defers ONLY where `code.R806_5_unvented_roof` passes.
  - Do not restore a permeable underlayment/vent mat — the impermeable panel above now
    leaves no gap to dry into. The butyl membrane replacing both self-seals ~1,160
    standing-seam nail-flange screws, this roof's real water risk (counted since
    2026-10-31: Metal Sales 8243100 at 16" x 12" o.c., 1,159 here, 1,822 on all three roofs).
  - 24" o.c. closes as a table read: TJ-4000 p.13 18'-4" against the 17'-11 1/2" run, with the
    joists bearing at the high end (`notes/roof_rafter_span_read.md`). Eave and ridge both take
    H8s on SPF: NW-D217 bars the H2.5A above 3:12.
  - The roof deck oversails the last rafter and spans the wall girts, clipping at the
    cladding's back face — that cantilever is graded by nothing in the engine. Stack depth
    reaches the gutter through `params/roof_panel` (`EAVE_DECK_IN`, `ROOFING_BASE_IN`,
    `PITCH`) and `EaveStack`, so moving a layer moves the gutter; nothing is transcribed.

- **Supported ridge, not a rafter-tie roof**: `RB-HOUSE` is a 5-1/2" x 3-1/2" LSL plate milled to a
  6:12 double bevel (TJ-4000 R14W), bearing continuously on the `W-A-C*` wall (`Roof.ridge_seat=
  "bearing"`). The joists run to the centreline and bear 2-3/4" a side against 1-3/4".
  `structural.ridge_bearing` grades it. The centre walls stop at its soffit, 16.78" under the
  peak (derived, never authored).
  - Hardware: 76 H8s through 7/8" beveled web stiffeners ripped 6-1/2" (NW-D217: 1" past the
    plate), 19 LSTA18 with twelve 10d, primary for ~490 lb of thrust per joist (687 lb, d/c 0.71),
    18 closures of 1-1/2" LSL, 36 SDWS22600DB plate screws, two per bay.
  - The eave is a double 2x6 for the H8's row, so the deck plane rose 1-1/2" (ridge 363.53").
  - Bought as three 12s: `FramedMember.continuously_supported` sends it to the stock ladder.
  - **Revert to hangers** is a data edit: `notes/ridge_beam_detail.md`, "Swap-back".
