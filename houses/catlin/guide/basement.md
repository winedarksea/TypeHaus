# Basement

House facts that must stay true. Reasons and rejected options: `DESIGN-LOG.md`, same section titles.

## Concrete

GARAGE_ICF_6 is BuildBlock BB600. Mudsill and gasket are drawn
(`resolve/sill_solids.py`), billed on the return; a wall framed on a pour bills its sill
once, as its `pt-syp` sole plate in [framing] (2026-11-18). The 8 band-centred house strips sit 1/16"
inboard so 2" <= P <= T holds (live in `bearing_wall_footing`); every FT-B-* is 25" (IRC Table
R403.1(1), `structural.footing_size`, 2026-11-05): 25x10, 25x15 under S1..S4 (tops held). PT-BW-W/-GW/-PE/-PNE are `PIER_CONCRETE_14` (`east_posts.pier_assembly`) on a (6) #5 cage (`PIER_CAGES`, 1.21%).

## Basement

- **Slabs.** Basement slab: 2" XPS at **>=25 psi** (R-11.1 whole-assembly against an owner
  target of R-10; PASSes `code.energy_prescriptive`'s R-10 slab row). Detached garage slab:
  1" at **40 psi** — a loaded wheel is a contact patch, not a distributed floor load.
  `RM-GARAGE` is `conditioned=False`, so nothing grades the garage number.
  - Do not assume a psi change is priced: `library/materials/`'s `xps` tag has no
    compressive field and `prices.toml` keys XPS on **thickness only**, so 25 psi and 40 psi
    board bill identically here though 40 psi runs ~20-35% over in the yard. XPS price rows
    ARE qualified by `thickness_in` (`cli/prices.py`'s `envelope_layers`), or any
    foam-thickness change would price at $0. `test_catlin_reference_parity.py` carries no
    `DECLARED_DIVERGENCES` entry for the basement slab; catlin matches the reference detail.

- **Foundation wall assemblies** compose `library/FOUNDATION_WALL_{8,12}_XPS4_CORE` plus a
  house-local skin — the core must not drift between the variants.
  - **Minnesota requires WATERPROOFING, not dampproofing, and there is no rung below it.**
    Minn. R. 1309.0406 subp. 1 deletes IRC R406.1 in its entirety; subp. 2 names eight
    acceptable materials, with no high-water-table precondition. The `waterproofing` layer
    is a **60-mil self-adhered rubberised-asphalt sheet at 0.05 perm** (Bituthene 3000;
    Polyguard 650 / MiraDRI 860 as equals) — subp. 2's item 5.
    `code.MN_1309_0406_waterproofing` grades the layer's MATERIAL against that list, so
    repointing it at anything
    else is a FAIL, not a silent downgrade; it was `air-barrier` (Tyvek, 54 perm) until
    2026-09-12 and PASSed on presence alone. Insulation goes OVER the membrane.
  - **The wall dries INWARD only, so the interior face must stay vapour-open.** No poly, no
    vinyl wallpaper in the basement. Both walls PASS the cold-snap screen only since the
    membrane tightened (→ DESIGN-LOG.md, "Basement").
  - **No dimple mat and no below-grade protection course, by decision.** Nothing outboard of
    4" of mastic-bonded XPS can take a mechanical fastener. Free-draining stone against the
    wall does the drainage: since 2026-10-28 it is MODELLED, `FootingBedding.wall_column`
    (`DrainColumn`, 16" of #57 on the house from the excavation floor to 12" under the strip
    grade; 12" on the court's W2/E2/S heels, to the same line), and the over-dig around it is
    `plan/earthwork.py` `EX-HOUSE`. Both bill in `prices.toml [excavation]` (cut, haul-off,
    backfill, cap, drain-column stone and fabric); the two old allowances are retired.
    **16", not 12"**: the width is off the foam face and R405.1 wants 12" past the FOOTING
    edge, which projects 2-4" — `code.R405_1_foundation_drainage` grades it. **Backfill in
    ≤8" lifts, light plates within 3' of the foam, and only once the deck braces the wall
    tops (R404.1.7)** — an `insp/foundation_backfill` item. Do **not** author a perimeter
    `FrenchDrain` for it: it would bill the stone twice. **The cut is a presumed OSHA Type A**
    (2026-10-29): a 3 1/2' plumb toe and 3/4:1 on the ≤8'-deep house sides, 3/4:1 on the
    court, so the lip stays 5" inside the 50' lot; `integrity.excavation` fails a lip past the
    parcel, and a B or C soils report means shoring, not a flatter slope. Hand oracle:
    `notes/foundation_aggregate_and_backfill.md`.
  - **No Form-A-Drain (2026-09-23).** Its inlet sits at the footing base, which here is the
    TOP of the 7" stone bed; the bed-bottom tile is what keeps that bed dry, and a dry bed is
    the point of it. No XPS under a footing either (creep). (→ DESIGN-LOG.md, "Basement")
  - **No membrane on the sunken-garden court walls (`W-SG-*`), and that is deliberate** —
    subp. 2 reaches only walls that also enclose below-grade interior space, and none of
    them does. They get drained backfill instead, which relieves the thrust that a coat
    would not. It does not change their R404.4 case either way — sliding is graded on the
    closed court loop at FS 1.73 (`retaining_system/W-SG-ARCH`), not on these walls
    individually (→ "Sunken garden court").
  - Skin: `BASEMENT_12`/`_8` cover the XPS with a 1/8" `foundation-coating-acrylic-tinted`
    (Styro Industries Tuff II, stock Concrete Grey over Sticky Mesh HD; darkest stock
    colour, owner 2026-11-12, independent of `METAL`; legacy tag retained) banded from 6"
    below grade to the wall top, `Layer.extent` off the `GRADE`
    datum so a grade lift grows it with no edit. Do not revert to the old
    `foundation-protection-panel` alternate (kept, priced, as a named alternate only) — its
    joint permeance is unpublished and makes `building_science.condensation` report UNKNOWN,
    where the coating PASSes (→ DESIGN-LOG.md, "Basement"). **That coating is the
    above-grade exposed-XPS band only**, ~276 SF of a ~1,016 SF face: a UV and impact skin,
    not a below-grade protection board. There is no below-grade protection course.
  - `W-B-S1`/`W-B-S4` use `BASEMENT_8` (no stucco) for ~37 SF of coating. Court segments
    carry **no skin at all** (XPS sits inside `W-B-BRICK`'s ventilated cavity).
    `BASEMENT_8_GARDEN`/`_GARDEN_PARGE` were **deleted 2026-09-12** (#72: a tag nothing
    references is deleted); the revert is in git, pointed at from `plan/assemblies.py`.
  - Pour thickness: only `W-B-E1`/`E2` are `BASEMENT_12`. **`W-B-E1` cannot thin**: the
    fireplace brick bears on its pour's inside face (`notes/east_breast_bearing.md`); E2
    matches it. 10" was weighed and declined 2026-10-11. The other nine segments are 8" with `#5 @ 41" o.c.` vertical steel
    per IRC Table R404.1.2(8). `W-B-STR`/`W-B-STR3` and the whole x=18' line (`W-B-CS`/`-CS3`/
    `-CS2`/`-CN2`/`-CN`, decision #112) are 2x6 bearing **stud** walls: no interior pour is
    left. Do not retype any of the nine to 12" without
    cause — `structural.foundation_unbalanced_fill` FAILs correctly otherwise.
  - Cladding: `N-B-BRICK-W`/`-E` sit on the backup's bare XPS face, `inch(-4.06)`; the
    veneer's clear cavity is **1.94"** (IRC R703.8.4 min 1"), brick to studs 6 1/2" (2026-11-04,
    no EPS). Never re-strike this node off a parge finish face — it must sit on the foam
    itself (→ DESIGN-LOG.md, "Basement"). Walls align on
    `face("concrete-ext")`: the workshop gained 4" of clear on the inside
    face, and `clear_face` (the finish face) shows it (`notes/basement_to_framed_wall_detail.md`).

- **Sauna (`RM-B-SAUNA`), re-laid 2026-11-25** when it gave its north 2' to the bath:
  clear box x 122 1/2"..210", y 9 1/4"..90 3/4" (7'-4 3/8" x 6'-9 1/2"), ceiling underside
  **84 1/16" AFF**. Seating in `plan/sauna.py`, sizes in `plan/sauna_types.py`; construction:
  `notes/sauna_seating.md`.
  - Two full-depth decks against the west wall, both **80 9/16 x 28**: upper lying bench at
    **42"**, lower deck at **24"** carrying the armless recliner and its 26 x 80 x 4" mattress
    at its south end (feet to the window). Access step **14 x 10, 12"** at x 179 1/4"..193 1/4",
    y 68"..78". The reading platform is catalog-only. The east aisle holds the step, the
    floor drain and the heater (US Harvia HPCS11U1H/PC110E, 10.5 kW, SE corner, x 192..207",
    y 12 1/2..28 1/2"). No shower: the rinse is the bath's (`FX-B-BATH-SH`).
  - `D-B-SAUNA` is on `W-B-CS` (y 51"..75"), swinging out to the gym. `W-B-SA-N` (2x6 sauna
    liner wall, y=95 3/8") is the bath's wet wall: its bath face carries glass-mat board, the
    shower, WC and lav, and every drain, vent and the condensate drop rise in its bays.
  - Condensate (`PR-B-COND`, `PR-B-COND-HP2-GYM`) drops in `W-B-SA-N`'s 198 3/4"-211 3/4" bay
    and ends in a 9" air gap over the floor drain, which keeps its trap wet.
  - Vents: `REG-B-SUP3` is a ceiling hatch over the heater (199 3/4", 20 1/2"), fed by
    `DU-B-ERV-R-SAUNA-SUP`; `REG-B-EXH2` low on the west wall (38/38 cfm, sealed door). Both are
    house-local `REG-T-SAUNA-VENT-SUP`/`-EXH` (ProSaunas aspen sliding hatch on a 4" boot).
  - Lighting: `LR-B-SAUNA-WEST`/`-SOUTH` along the lower deck's exposed edge at 16" AFF, split
    at the recliner's head, one switch; PSU on `W-B-SA-W`.

- **Bathroom (`RM-B-BATH`), north of the sauna since 2026-11-25, mirrored 2026-12-21.** Clear x 120 1/4"..212 3/4",
  y 100"..153 3/4" (34.5 sf), ceiling 84 3/16" under a 12 3/4" service cavity (R305 7'-0").
  One door, `D-B-BATH` (32" privacy swing at `W-B-BT-N`'s west end, RO x 127 1/4"..161 1/2"), hinged
  on its west jamb and swinging OUT into the hall's lobe, off the stair-to-gym path. **Open, the leaf
  crosses `D-B-SHOP`'s RO: owner accepts.** Its king stands 1/4" west of `DU-B-ERV-R-BATH`: move
  neither alone. On the south wet wall, west to east: a SEKTION 24 lav (centre 132 1/2"), the Drake WC
  (160 1/2"; 16" to the lav, 16 1/4" to the pan), and a 36x36 neo-angle pan in the SE corner
  (`FX-SHOWER-36-NEO-B-COMBO`, rotation 270: 16" cut NW, pivot door hinged LEFT at the north end,
  opens 90 degrees; 408.6 by hand 1,059 sq in.). The WC corner stands 1.1" in the door's 24" front
  zone (advisory). The valve (x=201 3/4") shares the 198 3/4"-211 3/4" bay with the condensate drops:
  hot drops at 206 1/4" (lagged, 0.4" clear of `PR-B-COND`'s pipe); cold drops one bay west and bores `stud-005`.
  Drains: one 3" `PR-B-SAUNA-DRAIN` under the wall from x=172" west; the floor drain and shower reach its
  head on 2" (`PR-B-SAUNA-FD-DROP`). Individual vents onto `PR-B-SAUNA-VENT`'s 2" header over the plates.
  `CO-B-SAUNA-HEAD` is a floor cap at (172", 141 1/2"); keep 24" clear round it. QWALL-2 acrylic
  surround `WP-B-BATH-SURR` (36" on `W-B-SA-N` and on `W-B-CS3`, both glass-mat). Mirror and VALLMORA over the
  lav, GFCI and hand towel on `W-B-BT-W`, TP on the vanity's east side, shower towel bar on
  `W-B-BT-N` east, switch at the door's latch side, can `ED-B-BATH-CAN1` over the open floor. Exhaust
  `REG-B-EXH1` is a ceiling valve on its own radial at (184", 145"), by the shower door and across the
  room from the door's undercut.

- **Water heater niche (2026-12-21).** `EQ-B-WH` stands at (143 1/2", 243") in the old bath's
  footprint, part of `RM-B-STAIR` and open to its lobe on the whole south side: not ducted.
  **Never put a door on the niche, the stairhead or `D-B-GYM`** without re-reading
  `notes/basement_winter_heat.md`: Rheem's 700 ft3 is met only by counting
  connected air (`ST-B2M`'s well, the leafless `D-B-GYM`), our reading; Rheem has no doorless-niche rule. `ED-B-WH-RC` behind
  the tank at 78"; a keyless light and switch (`ED-B-WH-ALCOVE-*`, tags kept) on `W-B-STR2`. Both risers
  are in `W-B-BA-E`; `PA-B-WH-XTANK` (11" across, drawn 4") stands in the SE corner 6" off the heater, so
  the cold drop stays at y=18'-2 1/2".

- **Hall and circulation.** The hall runs from the stair foot south, west of `W-B-CN2`, the
  full way to the bath's door (`D-B-BATH`) at y=13'-0", and widens west into a lobe since
  2026-12-21: `W-B-HALL-W` stands on x=10'-0", collinear with `W-B-STR2` and flush with its hall
  face (x=10'-3 1/4"). Its `vertical_datum` keeps it OUT of the stair line's stud module, whose
  phase the `W-B-STR*` ducts and `W-M-STRW`'s backing are set to. `W-B-BT-NW` is the 2" stub to the
  bath's west-wall line. `W-B-BA-E` (niche east side, free end at y=18'-0", holds the heater's two
  risers) is aligned 1" west of the x=14'-0" node line, so its hall face (x=14'-2 1/4") is flush
  with `W-B-WELL`'s 4 1/2" (2026-11-16). All part of `RM-B-STAIR`'s loop. Circulation is stair -> hall -> gym (`D-B-GYM`) -> `D-B-PLAY`, and
  stair -> hall -> `D-B-SHOP` -> workshop, which is also the equipment route (3'-0" leaf). There are now **no doors through a
  concrete pour** — `prices.toml`'s `concrete-window-bucks-and-blockouts` row drives to zero
  and is kept there under the `glazed-green-brick` convention.
  - `D-B-GYM` is on the hall (not the workshop), same uid. Since 2026-11-25 it is a 36"
    doorless RO (no leaf) with a mat reducer on `W-B-CS2`, 7" north of `N-B-C1`; `FT-B-CS2` stops short of it
    with a 20" slab bridge (`params/foundations._START_EXTENSION`).
  - The workshop is a room (not a corridor) with `D-B-SHOP` (3'-0", in `W-B-HALL-W`, RO
    y 13'-7".."16'-9", leaf swings west). **Furnace room and workshop are one room since 2026-12-21**
    (`RM-B-WORKSHOP`, UTILITY, painted, 500 lx): `W-B-CW`, `W-B-CW3`, `D-B-FURN` and
    `RM-B-FURNACE` are gone, their crossings run in free air, and its nine Q1 strips are one
    3-way group (`ED-B-WORKSHOP-SW` / `ED-B-FURNACE-SW2`).
  - `W-M-CLN2` (upper storey) and `W-M-CLN` stack on nothing (`W-B-CW2` went 2026-12-21; both
    nonbearing). `W-M-CLN2`'s load routes into the deck instead via two `JoistReinforcement` blocking entries
    in `params/main_deck.py` at x=14'-6"/16'-9", `at` y=**217"** (not 216" — equidistant
    between the 208"/224" joist lines). These two entries must stay **LAST** in
    `_WEST_FLOOR_REINFORCEMENT`.
  - `RM-B-STAIR` (not a `EXPOSED_SERVICE_OCCUPANCIES` room, unlike the workshop) covers the
    hall's ceiling, so `mep.run_in_finished_volume` (3" tolerance) grades pipes there.
    Any route between the sauna and the ERV crosses this space (`DU-B-ERV-R-GYM` does so at
    its south end, on x=17'-0"; `PR-B-SAUNA-VENT` at y=10'-6"). **They were boxed out by `SF-B-HALL` until
    2026-09-13; that bulkhead is RETIRED and `RM-B-STAIR.exposed_services` carries the room
    instead** — the owner accepts exposed services down here, the same call `RM-B-GYM` makes.
    Both runs are still held to the 6'-8" headroom line (duct bottom 87 1/8", vent 85 1/4"),
    and the declaration also takes `DU-B-ERV-R-BATH` and `PR-B-HW-SUITE` — two shallow
    crossings the 3" allowance had been tolerating silently — out of the ceiling comparison.
    Do not re-box either run without re-reading the declaration. `PR-B-HW-SAUNA`
    crosses the hall at x=14'-8", `PR-B-CW-SAUNA` at x=17'-2 1/2".
  - Lighting/outlets: three `ED-T-LT-CAN4` on `CKT-LT-BSMT` (off backup) at x=190",
    y=19'-6"/15'-0" and, in the lobe, `ED-B-STAIR-CAN4` (`ED-B-BATH-CAN1` in the bath, at x=160", y=10'-4"). Keep
    the middle one at **15'-0"**, clear of the supply lanes.
    `ED-B-WORKSHOP-SW` (workshop face) and `ED-B-HALL-RC1` (hall face, `CKT-RC-BSMT`, NEC
    210.52(H)) share `W-B-HALL-W`'s bay north of `D-B-SHOP`; note `electrical.receptacle_spacing` only walks
    {BEDROOM, LIVING, KITCHEN, DINING, OFFICE}, so nothing enforces it if it moves.
    `ED-B-GYM-RC1`/`RC2`/`RC8` are on the gym face of `W-B-CS`/`W-B-CS3` — verify a device's
    side by eye: `electrical.receptacle_spacing` accepts one within 0.5 m of a room's clear
    face regardless of which side it's drawn on. `EQ-B-HP2-GYM` mounts at **6'-10" AFF** on
    `W-B-CS`'s gym face (y 20 1/2"..53 3/8", owner 2026-12-23), its plate on
    `BK-B-CS-HP2-GYM` and the door's LVL header, top 3 3/8" under the gypsum (Gree's top/side
    clearances are a field hold).

- **ST-B2M's handrails are the owner's titanium** (`RAILING-INT-TI-HANDRAIL-42`,
  `plan/titanium_types.py`): 42 mm tube on stock 316 fittings for 42.4 mm tube, 70 mm
  wall-to-centre, both ends of both rails returned to the wall (R311.7.8.2: an end cap alone
  does not pass). The 5 tubes cover this stair only; ST-M2S needs ~4.5 m more. **Every wall
  handrail stands 2 3/8"+ off its finish face** — `code.R311_7_8_2_handrail_wall_clearance`
  grades the drawn rail, and the old 2" stand-off FAILed it everywhere. The W rail stops at
  26'-7 1/4", 4 5/8" short of the upper flight's top nosing, so its square return lands on
  W-M-STRW's end and corner studs at the W-M-STOS2 L (owner, 2026-10-13). Cut
  plan, fitting fit and the R301.5 span: `notes/titanium_handrail_backsplash.md`.
- **Under-stair space.** No `RM-B-UNDERSTAIR` room exists; the storage under the arriving
  stair flight (and on under the landing deck) is part of `RM-B-STAIR`'s single polygon.
  `D-B-CLOSET` (32" leaf, 6'-0" head, opens 90 since the ERV moved, standard 1/2" undercut) is its only way in,
  from the workshop, and the full-height way to `PA-B-MAIN-SHUTOFF`. Two Q3 lampholders
  (Leviton 9726-C, with a receptacle) light it, one per bay (2026-11-15): `ED-B-CLOSET-LT` on
  `W-B-STR3` (west), `ED-B-CLOSET-LT2` on `W-B-CN` under the lower landing (east). Both are on
  `ED-B-CLOSET-SW` outside the door and the blank-face `ED-B-CLOSET-GFCI` beside it, whose load
  side covers the receptacles (210.8(A)(5)); no check sees a lampholder's receptacle. Plain storage. Its gypsum underside is derived from `ST-B2M.underside_*` (5/8"
  Type X, taped, unpainted; `notes/stair_underside.md`).
  The flight's lights are two recessed cans over the half-landings in ST-M2S's landing
  underside (`ED-B-STAIR-LAND-CAN1`/`2`, owner 2026-11-25); the railing tape is retired.
  - `W-B-WELL` gives the well partition its faces only — `resolve/stairs/u_split.py`
    generates the 2x4 plates and studs between the two flights, and
    `resolve/stairs/well_wall.py` frames the rest of the wall past the landing corner (the
    6" slot between the two posts, above and below the landing rims). Never add a
    `FramingSpec` to `STAIRWELL_PARTITION_4H`'s structure layer or
    `structural.member_interference` FAILs (it did, twelve times). The sticks bill once,
    in [framing] as `partition:2x4`; [wall_structure] skips a stair-framed wall.
    `W-B-WELL-HEAD`, the stub under the deck south of the opening, is outside the stair and
    frames itself (`INT_2X4_PARTITION_HALF`). Its thickness must stay locked to
    `StairFramingStandard`'s `partition_stud` plus two `partition_face` (4 1/2"). Its north end is open
    (`open_end=True` on `N-B-CL-NE`) — the only honest way to model a partition dying
    mid-well; `integrity.wall_loop_open` reads it. Since 2026-11-20 that end is at y=32'-1 7/8",
    `P-M-STRWELL-S`'s north face: the stud layer wraps both well posts, the free end takes its
    board and beads (`resolve/wall_ends.py`), and the landing decks die into its faces.
  - `W-B-STR3` is `STAIRWALL_INT_2X6_BRG_UNDERSTAIR` (5/8" Type X in place of 5/8" painted stair
    plywood, per R302.7) — costs the exposed-plywood stair face on this segment. **Do not
    retype it back**: `code.R302_7_under_stair_protection` now passes on "no enclosed usable
    space" (`STAIR` is not in `_UNDER_STAIR_OCCUPANCIES`), but the Type X's reason didn't go
    away with the room label. `FO-M-STAIR`'s west edge is at `ft(10, 3.25)`.
  - Do not author `Room.ceiling` or a `Soffit` under the arriving flight — the real head
    rakes 96.7" -> 54.8" and no field represents that; `_clear_head` reads only decks/soffits
    (a stringer is neither), so `clear_height_m` resolves to the main-floor deck and passes
    R305.1.1 honestly. An authored ~53" ceiling would be taken verbatim and FAIL.
  - `DT-INT-CLOSET24` is **2'-0" x 6'-0"**: at y=28'-4" there is 76.5" of head, a 6'-8" leaf
    plus header wants 82", a 6'-0" leaf wants 74".
  - **Dry-fire lane (required):** `CZ-B-DRYFIRE` reserves x=40.5–68", y=8 1/16–411 5/8",
    slab to **72" AFF**: 10.25 m usable, over the owner's 10 m x 6' minimum. The target
    hangs on the south concrete face; the lane crosses one open room, no door in it; keep fixed
    furniture out of the inverter working space. Anything crossing the lane keeps its
    envelope (with wrap) above 72". `PR-B-ERV-COND` falls by gravity to `FX-B-UTIL-SINK`.

- **Engine behaviour to rely on.** `illumination._gypsum_finishes` matches `gwb*`/`gwb`/
  `gwb-x` (every gypsum layer in this catalog), not the literal string `"gyp"`.
  `topology._through_pair` prefers a continuous bearing pair at a four-way node, tag order as
  tie-break. `test_upper_storey_studs_stand_over_studs` sits at 112/247; `W-M-C1`'s studs are
  invisible to it because `W-B-CS3` shares the x=18' layout line but `stacks_on` names a
  different basement segment. S-100's ARCH D scale is **3/16"**, with only **0.18"** of
  vertical margin left in the FOUNDATION WALL SCHEDULE column (already carrying all three
  schedules, no width for a fourth) — the next new `FoundationWall` assembly tag anywhere in
  this house steps it down to 1/8" again.
