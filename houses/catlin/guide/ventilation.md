# Ventilation, ducts and soffits (and the plumbing they share)

House facts that must stay true. Reasons and rejected options: `DESIGN-LOG.md`, same section titles.
Live cfm, static and capacity figures: `haus check houses/catlin --only all`.

## W-M-STOS is a staggered 2x6 wet wall

It carries the hall-bath 3" stack at y=26'-8" (powder face held, mud closet 29 1/2"); `haus route`
found no lane into HS1 or the chase. `mep.trap_arm_length` walks trap arms in 3D and
`mep.vent_connection` grades each tee; BATH2-WC is the one open vent.

## Radon fan (MN 1303.2402 subp. 5.D/6)

- `ED-A-RADON-RC` (WR GFCI) on `CKT-RC-ATTIC`, on W-A-N2's 22' girt course with the PV box (in the
  solar variant its SPD hangs from the box's bottom knockout).
- The radon pipe is `VR-M-RADON`, separate from the plumbing vent (decision #198): out through
  `W-S-N3B` at the northwest corner, up the north gable at x=7 1/2" to 24'-7", clear of WIN-A-N1. Its
  strap block lands on the 20' girt course; the variant's `BC-A-PV-DOWN` clears it at 252 1/2".
- `VR-M-STACK`'s vent leg is 4" above its 3x4 increaser at 20'-6" (UPC 904.1,
  `mep.vent_aggregate_area`), exit 23'-8".
- Gable fixings land on girt courses or the rake nailer, below the rake trim's hem.

## ERV

Read `notes/erv_static_budget.md` §10.31 before moving any of this.

- `EQ-B-ERV` (Broan B210E75RT) stands by the workshop sink, `rotation=deg(90)` (box south, door east,
  13" off W-B-STR3B), case y 24'-0 5/8"..26'-1 3/8", south of D-B-CLOSET's swing, bottom 40". It hangs
  on a strut trapeze from FS-M-MECH joists (`EQ-B-ERV.hangers`); a wall's blocking is no host.
- The outdoor pair stands north-south on the east half: `DU-ERV-EA` drops onto the north port,
  `DU-ERV-OA` comes in from the west (x=5'-10.8") onto the south one, so they never cross. The supply
  trunk turns at 89" over its port and the return's south of OA's row; each carries straight on into its
  chase riser, down the west band. Branches leave on stock tees (§10.35).
- **`DU-ERV-EA` falls back from its riser foot (82 1/2" AFF, the high point) to a drain tee by the
  machine**; `PR-B-ERV-EA-DRAIN` (trapped) runs to `FX-B-UTIL-SINK`. The foot is capped by the supply trunk, the
  sump discharge and `PR-B-KITCH-DRAIN`.
- OA and EA wear 1" AP Armaflex (10" OD).
- `FO-M-ERV-OA` is lidded, so RM-M-MECH's LVP runs across it.
- `HP-FEED` (damper locked) leaves the riser head on a 30 degree skew to x=12"; head 230 1/4".

## Ventilation, ducts and soffits

### ERV ducts and terminals (`plan/mep_erv_l1.py`)

- **No proprietary tube anywhere (owner).** Standard galvanized parts: 4" snap-lock radials, 6"/8"
  trunks and risers, 100 mm steel disc valves (125 mm on `REG-B-SUP2`; both basement supplies are
  sidewall valves; 2 1/4x10 aluminium grilles in the floors; types in `plan/air_terminal_types.py`,
  products in `notes/air_distribution_products.md`).
- One manifold is left, the attic's. The basement and level 2 use stock 6x6x4 and 6x6x6 tees with an
  in-line damper on each branch (`notes/erv_static_budget.md` §10.35: parts, fit, where to reach each).
- It is shop-fabricated galvanized (collars with butterfly dampers, mastic
  sealed), like `EQ-T-ERV-MIXING-BOX`. Price rows and goldens key on the `EQ-T-ERV-MANIFOLD-*` tags.
  4" not 3" is a catalogue choice: 3" dampers and grilles are thin.
- **A ceiling valve takes its run's end on a derived stock elbow; a run ends level >= 2" over the
  collar** (`resolve/terminal_drops.py`). Under the stamped elbow's 6" it is `mep.fitting_pattern`
  UNKNOWN unless the run names that vertex in `adjustable_elbows`; a collar mid-run or under the run
  FAILs `mep.duct_connectivity`.
- `ventilation_cfm` stays 210 as design intent; the requirement is MN 1322 R403.5
  (`code.N1103_6_whole_house_ventilation`). Delivered is close to it, so **commissioning must verify**
  (`notes/erv_static_budget.md` §8: a TSI Alnor LoFlo-class hood is required; ordinary flow hoods
  read 25-30% low). The 10" hood is the margin option.
- The fan curve is typed on `EQ-T-BROAN-B210E75RT.fan_curve`; `fan_curve_max_static_in_wg=1.3` is a
  hard ceiling above which the core deforms. `mep.erv_static_budget` computes the system against it.
- Both outdoor legs are 8", per Broan's manual above 200 cfm.
- `mep.erv_manifold_ports` blocks. Oracles: `notes/erv_static_budget.md`,
  `notes/room_heat_loss_baths.md` (radiant arithmetic, `mep.room_heat_source`).
- `DuctProductType` is keyed like `prices.toml`'s `[ducts]` (material, nominal diameter); a pair with
  no row is UNKNOWN.
- The trunks map to cavities, not storeys: basement ceiling; RM-M-MECH (main ceilings and
  second floors, one FS-S-WEST/EAST cavity); the FS-ATTIC deck. Moving a terminal between cavities is a
  new radial.

### Basement routes

- No plenums (§10.35). `DU-B-ERV-SUP-HEADER` (6", 89" up, y=26'-8 1/2") feeds GYM and PLAY off a double
  tee; the return's cross tee at (5'-10", 24'-4 1/2") takes SAUNA-EXH west and BATH east. The supply tee has
  10.7" between two elbows and needs 8": use the short-pattern tee.
- **FS-M-WEST's bays are not available**: they run east-west and every basement radial travels
  north-south.
- Clear corridors: SAUNA-EXH on x=1'-7" at 82 1/4"; east of the machine in the workshop, GYM on x=9'-0"
  at 84" and PLAY on x=9'-6" at 83 1/8", BATH east over both at 89". Both chase risers come down the
  west band (x 2'-3"/2'-8") and turn east south of the outdoor rows.
- **Nothing crosses `ST-B2M`** (R311.7.2's 6'-8"; `code.R311_7_2_stair_headroom` counts runs and the
  router refuses the flight). GYM goes through the workshop to the hall's x=17'-0" lane and over the
  bath's ceiling cavity to `REG-B-SUP1` in `W-B-CS3`; PLAY crosses the lobe (`routing=CHASE`), up the
  hall at x=16'-9" and into `W-B-CN2`'s 240"-256" bay to `REG-B-SUP2`; BATH ends at a ceiling valve.
  Framed-wall crossings are clear stud bays or over a plate: nothing is bored or headed.
- **East of x=18' everything rides `FS-M-NE`'s webs** (decision #112, no cast sleeves).
  `PR-B-KITCH-DRAIN` runs west in its own 34'-35' bay and bores the `W-B-N1` restraint blocks at 27'
  and 21' (2 1/2" at mid-depth; UNKNOWN, the fabricator's chart), then jogs on a 45 pair through the
  web opening at x=240" to cross the plate. No field cleanout. If the fabricator refuses the bores:
  south into the unblocked 31'-32' bay, west, back north at x=240", plus a ceiling access cleanout.
- `PR-B-SAUNA-VENT` (x=9'-0", y=7'-9" to 34'-6", rising) shapes all of it, so the sauna radials come
  east along y=1'-8 1/2" and 3'-2", south of its corner.
- `DU-B-ERV-R-SAUNA-EXH` is at x=1'-7", out of the panels' NEC 110.26(E) space; `-BENCH` and
  `-SAUNA-SUP` are tees. `DU-B-ERV-R-GYM` passes through `W-B-BT-W`'s stud bay. Pass between cripples,
  never through one (`stud_bore` reads a short member UNKNOWN).

### Basement plumbing

- **A vent must grade to drain back (P3104.1) and no check reads that**, so set a vent end to end,
  never crossing by crossing. `PR-B-BATH-VENT` drops 2 1/2" and `PR-B-SAUNA-VENT` rises early to stay
  off one line into the chase.
- Supply crossings in the cold band step **up**, not down: it rides in FS-M-WEST's web
  (-10 1/2"..-1 3/8"). The hot band hangs below and has no such limit.
- `mep.run_interference` is unsuppressed and ratcheted at zero (`test_catlin_erv_clearance.py`). Three
  hot runs (`PR-A-HW-STUBATH`, `PR-B-HW-SUITE`, `PR-B-HW-KITCH`) wear a 1/2" fiberglass sleeve (R-3.1;
  R403.5.3 asks R-3); do not upgrade to 1" without re-running the check.

### NW chase and deck holes

- **The NW chase is the only riser and is full**: the two 6" ERV risers (bare) at y=33'-10.8",
  `DU-ERV-EA` (8", wrapped), `VR-M-STACK`, `VR-M-RADON` (leaves at the second floor through `W-S-N3B`)
  and three conduits. No branch vent enters it. Nothing else goes in.
- Every ERV and System 1 riser through a deck stands in a drawn hole (`FO-M-ERV-OA`,
  `FO-S-ERV-CHASE`, `-LAUNDRY`, `FO-A-ERV-*`, `FO-A-HP1-*`), each listed in `FS-ATTIC.openings` where
  it is in that floor. A hole that cuts a joist gets header and trimmers bearing to bearing; the joist
  maker's table governs. `test_catlin_erv_clearance.py` pins it.
- Holes through floor members are graded (decision #117, ESR-1153 Table A in
  `typehaus/library/joists.py`). The attic vents are one lane set; move one and re-grade all three
  (`notes/framing_bore_limits.md` §11).

### ERV outdoor hoods (`plan/mep_erv_outdoor.py`, legs in `mep_erv_outdoor_legs.py`)

- **Intake** `EQ-M-ERV-HOOD-OA` on the **west** wall of the mud closet (`W-M-W1C`, y=27'-6", centre +1'-0"),
  because IMC 401.4 wants 10' from the garage and no north-face point has it. The duct runs inside the
  closet and drops through `FO-M-ERV-OA-DROP` (one bay, no joist cut); the closet's exposed duct is
  allowed. `mep.erv_terminal_lot_lines:DU-ERV-OA` is suppressed on the placeholder parcel: re-grade when
  the survey lands.
- **Discharge** `EQ-S-ERV-HOOD-EA` on the **north** face (`W-S-N3B`), +17'-0" at x=2'-0".
- **Exhaust stays the upper hood** (`mep.erv_outdoor_terminals`; `test_catlin_erv.py` pins the order).
  Neither duct may travel inside a wall: 12" OD, 5½" cavity. The attic north gable is not a route.
- Holes are 9" `RoughOpening`s `AO-M-ERV-OA` / `AO-S-ERV-EA`, each naming its duct in `penetration_for`
  (`mep.duct_penetration_fit`); no header. Neither cuts a girt course or a stud.
- The discharge is at y=34'-0" in its wall (a bay centre; 34'-8" bores a bearing stud).
- Seals: one 1" Armaflex layer; wrap stops in the stud bay; low-expansion foam in the sheathing annulus,
  ccSPF outboard (`SP-M-ERV-OA-SEAL`, `SP-S-ERV-EA-SEAL`, `resolve/duct_wrap.py`;
  `notes/air_distribution_products.md` §9).

### Soffits

- **A duct or machine inside a `Soffit` names it via `soffit_ref`; never author a clear width**
  (`mep.duct_soffit_occupancy` derives it).
- A box's long plan dimension is its axis, occupants are measured across the other: order a
  near-square soffit deliberately.
- **A hatch through a soffit is authored as `Soffit.openings`**, or the ladder is never cut and an
  unopenable panel passes (`structural.soffit_opening`, `notes/soffit_rung_deflection.md`).
- `routing=CHASE` is unchecked: do not rely on it for clearance.
- `SF-S-DUCT` is the trunk's box (north end on `W-S-CLN-S`'s hall face); `SF-S-STUDY-DUCT` is the low
  box over the way in to the study.
- A retired soffit's exposed run is stated in `Room.exposed_services` (`RM-B-STAIR`, `RM-B-GYM`), not
  boxed for `mep.run_in_finished_volume`'s sake.
- A run never passes through its own terminal. `DU-S-HP-SUITE` is `EXPOSED` with an authored
  centreline (100 1/8"), else `_derived_base_z` falls to the storey datum; it ends on the box behind
  `REG-S-HP-SUITE` in W-S-C2B's cripple bay. `REG-A-HP-WEST` has its own run, `DU-S-HP-WEST-BOOT`.

### Heat pumps

- Every heat pump carries its published ratings table (`EquipmentType.heating_ratings`, decision #76),
  cited row by row. NEEP's ccASHP listing is the only public source with a minimum column;
  `mep.heat_pump_turndown` is advisory (#77, `notes/heat_pump_turndown.md`). System 1 cycles in mild
  weather.
- System 1 is `EQ-T-GREE-FLEXX-ULTRA-24-AH`/`-OD`. 21,000 Btu/h at -15 F, COP 1.57 is Gree's extended
  ratings (FXU24); **AHRI 215213329 certifies only the 47 F and 17 F points**, so say so at plan
  review. NEEP id 504980 is the conservative quote at -22 F. Block load:
  `notes/block_load_basis.md`. 760 cfm at 0.5" ESP (speed 3); only the top speed reaches 1.0". The heat
  kit is a field-installed accessory (5/6/10 kW). Warranty (10/10 needs a Gree Select Dealer) is the
  owner's call.
- **A `# TODO verify datasheet` type makes every clearance, lane and velocity downstream
  provisional**; re-check them all when it is replaced.

### System 1 in the attic

The air handler is on `RM-A-EAST-UNFIN`'s deck, because no closet soffit gave its service zone
(`notes/flexx_ultra_geometry.md`). Horizontal: return east, discharge west, front panel south with 24"
clear (checked by hand; `mep.air_handler_coordination` stays UNKNOWN).

- `EQ-S-ERV-MIX` is the return plenum on the east face, **4" off the case** (closer and the neck is
  credited to the box, making `mep.erv_blower_interlock` N/A). `DU-S-HP-RET`, `-SUITE-RET-UP`,
  `-BED3-RET` and `DU-S-ERV-HP-FEED` end in it. `DU-A-HP1-RET-NECK` is 20x16 and that opening is
  **inferred: measure the delivered cabinet**.
- The ERV interlock stays; no dedicated upper ERV supplies (owner). Commission the fan-only speed to
  the lowest that meets room airflows.
- `EQ-A-HP1-SUP-BOX` takes the 11 5/8 x 16 3/4 aperture and drops 12x12 (`DU-S-HP-SUP-DROP`) into the
  18x8 trunk. Its floor is Gree's solid first 6".
- The heat kit sits in the cabinet; `blower_interlock_ref` pardons the overlap.
- The cabinet stands on `SL-A-HP1-PLATFORM`, 4 1/4" up, so the condensate trap clears the deck. Its
  emergency pan (IMC 307.2.3) is declared (`secondary_drain_pan`, `float_switch_ref`), not drawn.
- The attic floor boots stand on 6" rises (`plan/mep_hvac_branches.py`); each neck must be within 4" of
  its run's section.
- Condensate goes to `FX-B-UTIL-SINK` (`plan/mep_condensate.py`): `PR-A-COND-HP1`,
  south of the battery closet's spot; **never `W-M-STRW`** (open mudroom bays).
  `PR-B-COND-HP2-GYM` runs by gravity (owner), 28" exposed on the gym face over `D-B-SAUNA`.

### Returns and second floor

- `REG-S-HP-RET` is a ceiling filter grille in `SF-S-DUCT`'s underside: `AO-S-DUCT-RET` is exactly its
  24x12 neck and **the return duct, not the soffit cavity, is behind it** (IMC 601.5; no check catches
  a cavity return). Filter is a stock 12x24x1 (14x25x1 does not fit);
  `notes/air_distribution_products.md` §5. `RM-A-EAST-UNFIN` returns through `REG-A-HP-EAST-RET`,
  damper-locked at 35 cfm.
- **RM-S-PLANT is sealed and takes no System 1 or ERV air** (owner; `notes/plant_room.md`,
  `plant_room_moisture_budget.md`). A hand-set high/low transfer pair through W-S-C1 to Study 2 is the
  humidity control; `D-S-PLANT` is a sealed steel prehung on a hold-open closer; heat is a 1500 W fan
  heater on `CKT-PLANT-HEAT`; every box through the membrane is air-sealed.
  `mep.ventilation_distribution` is suppressed with that reason. Study 2 takes the 75 cfm from
  `REG-S-HP-STUDY2-S`, washing past `D-S-PLANT`.
- BED1-3 use straight 6" side collars. BED3's (y=27'-6", 100 1/8") passes through W-S-BW3 over
  D-S-BED3's header; close the shadow gap and cut the resilient channel as for BED1/2.
- **A wall grille on `W-S-C4B` is not buildable; do not re-propose it** (x=18' bearing line under
  `RB-HOUSE`; a cut stud overstresses the plate).
- `REG-S-HP-STAIR` is a sidewall grille in `SF-S-DUCT`'s west lining (96 1/4", between ladder studs),
  not a ceiling grille over the return.
- The study branch is one straight 10x6, `DU-S-HP-SOUTH` (`notes/system1_study_supply.md`,
  `mep.takeoff_collar_fit`). It cannot travel in `FS-ATTIC` (joists run in x; near x=19'-6" every hole
  is in `W-S-C1`'s no-hole zone).
- `REG-A-HP-STUDY` is a floor boot under the desk, clear of the chair. **Nothing grades a placeable
  against a register**: check by hand when moving one.
- `Mount.elevation` is above finished floor; duct elevations are storey-relative. Author ceiling
  terminals off their own room's ceiling. `mep.terminal_neck_fit` grades each boot or collar.

### Return path (door undercuts)

Undercuts held to 1/2"-3/4" (owner, #21): stock prehungs cut on site (`DoorType.undercut`,
`TRIM-STANDARD.door_undercut`; A-601, `advisory.door_undercut`). At 3/4" the bedrooms, suite, studio,
plant and east loft miss 3 Pa; accepted without grilles or jump ducts
(owner, 2026-11-12, `notes/system1_return_path.md`). `D-S-PLANT` stays 1/2". Sealed doors depend on makeup through
another: `D-S-BATH1` (through `REG-S-XFER-BATH1`/`-VANITY`), `D-B-SHOP` (through `D-B-CLOSET`, keep
its 1/2"), `D-M-BED2` (through `D-M-BATH2`, keep its undercut), `D-B-SAUNA` (balanced). `D-B-PLAY` and
`D-M-BATH1` keep 3/4".

### BATH2 and showers

- **`REG-M-EXH2` stays outside the shower** (4'-4", 15'-4"). The front glass stops at 90" and the open
  top is the steam path; the ERV has no headroom to boost, so position is the only lever. **Do not
  glass to the ceiling, add a transom or move the grille back by the tub** without
  `notes/bath2_shower.md`.
- The stall-drying loop is removed (owner); its library types remain (§7 is historical).
- **Every shower is a wet wall; nothing goes through an integral insert.** Behind panel or tile:
  glass-mat or cement backer, bonded liquid membrane lapped over the base flange, then finish; never
  paper-faced gypsum. Factory panels (owner) follow their maker with no membrane: BATH2's Swanstone on
  primed glass-mat, STUBATH's DreamLine QWALL-2 on greenboard; RM-B-BATH's QWALL-2 is glued to
  glass-mat. A one-piece insert takes only valve and spout knockouts: no niche, screw or accessory.
  Spec: the fixture types' `source` and price rows (`notes/bath2_shower.md` §6).

### Lighting rules

- **One schedule mark per working CCT** (owner). A selectable module is set once to its mark's `cct_k`;
  a tunable one records `cct_k` and `cct_range_k`. BATH2 is 5000 K day / 2700 K evening
  (`notes/bath2_lighting.md`); a bath's night light is its vanity receptacle's guide light.
- **Recessed cans are one replaceable-lamp housing**, Nora NSIC-401QAT, tiered by trim and lamp
  `parts` (A, A1-A4, B wet); mark C (Juno wafer) only where 6" cannot fit. Every can sits in a clear
  joist bay (`electrical.ceiling_can_framing`).

## W-M-HS4 pocket wall and the pantry

- **Nothing may ever go in `W-M-HS4`**: no outlet, switch, pipe, register, blocking or towel bar between
  13'-1 1/2" and 16'-4" on the y=22'-4" datum. `D-M-LAUN`'s 3'-0" leaf parks there
  (`mep.pocket_occupancy`). The switch is in the strike jamb; the washer box and standpipe are on
  `W-M-CLN`.
- The pocket's strike king and jack (x 118 1/2..121 1/2") stand under `BM-S-BATH-E`'s south end, which bears on `W-S-SN3`;
  the header reads Boise's Floor - 1 Story row (`notes/header_spans_r602_7.md` §4). `W-S-SN3` above is
  bearing, through a 1 1/4" LSL rim sistered to the y=272 truss (§4b, `params/second_deck.py`).
- A split stud must never reach the top plate (it destroys the `W-M-LS` tie).
- The closing pack must clear `N-M-C2`, where `W-M-C3` corners in and `BM-M-HALL` starts 1" south of it; 1" fastener
  limit (`notes/pocket_door_at_laundry.md`).
- **Pockets are Eclisse steel cassettes** (`pocket_frame="eclisse"`, RO 74 1/2"):
  `notes/pocket_frame_eclisse.md`.
- `D-M-PANTRY` is a 36x80 Eclisse EKC3680 pocketing west (the fridge blocked a bypass approach), with
  `frame_end_supports` on `W-M-C5B`/`W-M-PAN-E` and full-height west backing.
- **Pantry shelves**: an open 71 3/4" bay between maple-ply uprights, six oak boards on end cleats and
  a bracket each off `FURN-M-PANTRY-STRUT` (P1000 lagged to `W-M-N1B`'s x=21'-4" stud, its only
  exterior-wall fastener). Types in `plan/pantry_shelf_types.py`; climbing:
  `notes/pantry_climbable_shelving.md`.
