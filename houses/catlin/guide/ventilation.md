# Ventilation, ducts and soffits (and the plumbing they share)

House facts that must stay true. Reasons and rejected options: `DESIGN-LOG.md`, same section titles.

## W-M-STOS is a staggered 2x6 wet wall

carrying the hall-bath 3" stack at y=26'-8" (powder
face held, mud closet 29 1/2"); `haus route` found no lane into HS1 or the chase.
`mep.trap_arm_length` (CODE) is the 3D trap-arm walk; `mep.vent_connection` (ADVISORY) grades each tee; BATH2-WC is the one open vent.

## Radon fan (MN 1303.2402 subp. 5.D/6)

`ED-A-RADON-RC` (WR GFCI outlet) on `CKT-RC-ATTIC`, on W-A-N2's 22'
girt course with the PV box (its SPD hangs from the box's bottom knockout). The radon pipe is
`VR-M-RADON` since 2026-12-24 (#198), apart from the plumbing vent: it leaves through `W-S-N3B` at the
northwest corner, 17'-9", stands on the north gable at x=7 1/2" and ends at 24'-7", 10'-2.9" straight from
WIN-A-N1. Its strap block lands on the 20' girt course; `BC-A-PV-DOWN` clears that block at 252 1/2".
`VR-M-STACK`'s vent leg is 4" above its 3x4 increaser at 20'-6" (UPC 904.1, `mep.vent_aggregate_area`),
exit 23'-8". Gable fixings land on girt courses or the rake nailer, below the rake trim's hem.

## ERV

EQ-B-ERV stands by the sink since 2026-11-21 (`notes/erv_static_budget.md` §10.31):
`rotation=deg(90)` (box south, door east, 13" off W-B-STR3B), case y 24'-0 5/8"..26'-1 3/8",
south of D-B-CLOSET's swing, bottom 40". All four Broan ports are EXACT. The outdoor pair
stands north-south on the east half: DU-ERV-EA drops straight down the strip onto the north
port, DU-ERV-OA comes in from the west (south on x=5'-10.8") onto the south one, so the legs
never cross. MAN-SUP sits straight over the supply port (no trunk bend); MAN-EXH is south of
OA's row. Both chase risers come down the west band. **DU-ERV-EA falls BACK from its riser
foot (82 1/2" AFF, the high point) to a drain tee by the machine** and `PR-B-ERV-EA-DRAIN`
(trapped) runs to FX-B-UTIL-SINK; the foot is capped by MAN-SUP, the sump discharge and
`PR-B-KITCH-DRAIN` (dropped to one step for it). OA's drop moved 3/4" south for EA's foot leg.
OA/EA wear 1" AP Armaflex (10" OD). Delivered 199.7 cfm against 188.0, extract via SUITEBATH
governing (sauna 38/38, BED 20, HP-FEED 92). The case hangs on a strut trapeze
(`EQ-B-ERV.hangers`, 4 rods from FS-M-MECH joists; a wall's blocking is no host). Read §10.31
before moving any of it. `FO-M-ERV-OA` is lidded (ledgers), so RM-M-MECH's LVP runs across
it. HP-FEED (92 cfm, damper locked) leaves the riser head on a 30 degree skew to x=12"; the
head is 230 1/4".

## Ventilation, ducts and soffits

- **Holes through floor members are graded (decision #117).** Every TJI 230 crossing reads ESR-1153
  Table A (`typehaus/library/joists.py`): drilled hole = OD + 1/4", edge to support face >= 6"/12"/18"/24"
  by size, 2 x the larger hole clear between holes. The attic vents are one lane set (suite x=7'-6",
  WC 8'-1.8", BATH1 on x=3'-4"; a cut end's face is its plate or beam edge, 117.25"); move one and re-grade all three (`notes/framing_bore_limits.md` §11).
- **ERV: Broan B210E75RT, home-run distribution in STANDARD PARTS** (`plan/mep_erv_l1.py`).
  Redesigned 2026-09-12 (BLD-08): the topology did not change, what it is built from did.
  - **A ceiling valve takes its run's end on a derived stock elbow; a run ends level >= 2" over
    the collar** (`resolve/terminal_drops.py`, 2026-11-10). Under the stamped elbow's 6" it is
    `mep.fitting_pattern` UNKNOWN unless the run names that vertex in `adjustable_elbows`
    (the 4.75" adjustable; STUDY, notes §10.16); a collar mid-run or under the run FAILs `mep.duct_connectivity`.
  - **No proprietary tube anywhere.** The 160 mm/75 mm radial manifold and its semi-rigid
    tube had three US sellers and no Minnesota dealer, and the owner's decision is not to
    buy one. Every radial is **4" galvanized snap-lock** (`material="galvanized"`), every
    trunk and riser **6"/8" galvanized**, every terminal a **100 mm steel disc valve** on a 4"
    collar (125 mm on `REG-B-SUP2`; both basement supplies are sidewall valves since
    2026-11-10; 2 1/4x10 aluminium grilles in the five floors; one white
    family with System 1's aluminium since 2026-10-31, `notes/air_distribution_products.md`,
    types in `plan/air_terminal_types.py`), and every manifold a **fabricated galvanized plenum** — 8" inlet
    collar, N x 4" start collars each with a butterfly damper, mastic-sealed — from any
    sheet-metal shop, exactly as `EQ-T-ERV-MIXING-BOX` already is. Tags did not change
    (`EQ-T-ERV-MANIFOLD-6/-6-EXH/-10`); five `type_ref`s, the price rows and the goldens key
    on them. **4" and not 3" is a CATALOGUE decision, not a pressure one**: 3" pipe and
    collars are stocked but 3" dampers and grilles are a thin Amazon-grade catalogue.
  - **The fan curve is typed data now, and it closes `plans/buildability.md` open question
    3.** `EQ-T-BROAN-B210E75RT.fan_curve` carries all ten published points (214 cfm @ 0.1"
    w.g. down to 176 @ 1.2") plus `fan_curve_max_static_in_wg=1.3` — a HARD CEILING above
    which the core deforms, a different statement from the curve's last point. The old
    "0.2" vs 0.4"" argument was never a disagreement: they are two stations on one curve.
    **`ventilation_cfm` stays 210** and it is a design INTENT, not a promise the curve can
    keep — no real duct system lands under 0.2" w.g. The number that governs is MN 1322
    R403.5's **203.0** (4,900 sf CFA).
  - **Three new checks.** `mep.erv_static_budget` (ADVISORY) computes Darcy-Weisbach/Colebrook
    over the whole system and reads the curve at it: **0.428" w.g. worst path, 204.6 cfm
    delivered** (2026-11-10, §10.15; §10.10: die-stamped elbows at C 0.22, the BD8 dropped,
    the `DuctStandard` port kits counted), on the SUPPLY side; extract 0.417. It
    counts the two 8" hoods now (RenewAire FA8, 23.3 / 22.7 Pa), which it never did, and the
    valves' published curves; the risers carry their real flows (164/150 cfm) and the basement
    plenums read their 6" trunk collar at 210. **204.6 clears R403.5's 203.0 by 1.6 cfm**,
    inside the chart-reading error, so commissioning still closes it; the 10" hood is the
    margin option (`notes/erv_static_budget.md` §10). It reports the 6 cfm against the 210
    design rate as UNKNOWN, never a FAIL — whether 204.6 is ENOUGH is
    `code.N1103_6_whole_house_ventilation`'s question, and it grades this figure.
    **The extract side was authored at 265 cfm against a 210 cfm machine
    until 2026-09-15** — summed per plenum and never per side, which is why nothing caught it.
    The governing side swapped three times that day: rebalancing took the worst path off
    DU-M-ERV-R-PLANT and the static 0.459 -> 0.417; `DU-ERV-EA` at 8" took extract to 0.355
    and handed the lead to supply at 0.406; moving both hoods to the NORTH face let
    `DU-ERV-OA` go to 8" as well (0.132 -> 0.032) and handed it back to extract at 0.350.
    `mep.erv_manifold_ports` (INTEGRITY, **blocks**) grades the "10 of 10" prose.
    `mep.room_heat_source` (ADVISORY) is the radiant arithmetic. Oracles:
    `notes/erv_static_budget.md`, `notes/room_heat_loss_baths.md`.
  - **`DuctProductType` is keyed exactly like `prices.toml`'s `[ducts]`** — the
    (material, nominal diameter) pair — so a run that prices as 4" galvanized cannot resist
    as something else. The engine owns the physics; the house owns the ASHRAE roughness and
    bend coefficients, on the row. A run whose pair names no row is UNKNOWN by that pair,
    never given a default epsilon.
  - **Broan's manual asks for an 8" trunk above 200 cfm with long runs, and this house now
    obeys it in full.** Both outdoor legs went to 8" on 2026-09-15. `DU-ERV-EA` first
    (0.167 -> 0.044), which bought almost nothing because supply took over as the governing
    side within a hundredth of an inch; then `DU-ERV-OA` (0.132 -> 0.032), which had been
    blocked on GEOMETRY rather than money — at its old chase station an 8" envelope overran
    the shaft's east face by an inch — until its hood moved to the north wall and its riser
    left the chase. **`notes/erv_static_budget.md` §7 is now spent.** The only large term
    left anywhere is `DU-ERV-RISER-EXH` at 0.189, 58% of the governing column on its own.
    The extract elbow audit that gap used to fund is SPENT (D3); at 0.005 in. between the
    two columns, the next real move has to take both down together.
    §8 is the commissioning spec, and its real point is that an ordinary flow hood reads
    25-30% low below 150 cfm: a **TSI Alnor LoFlo-class** instrument is required equipment.
  - **THE BASEMENT IS FOUR CORRIDORS AND TWO 36" PLENUMS (D3, 2026-09-19).** The six
    basement radials used to leave their plenums' centre points at one flat 7'-6" and run
    straight through the drain field: 23 reported interpenetrations and three stud bores,
    two of them in a BEARING wall. What replaces it:
    - **The plenums are house-local** (`EQ-T-ERV-PLENUM-B-SUP/-EXH`), each a 6" trunk, a 6"
      riser and two 4" collars on stations that are its shop drawing. Since the ERV moved to
      the sink (2026-11-21, §10.31) MAN-SUP is 20" and straight over the supply port (the trunk
      is a vertical drop); MAN-EXH is 36", south of DU-ERV-OA's row, the riser into its north
      face, its collars on the two ends.
    - **FS-M-WEST's bays are not available and never were.** Its I-joists span x, so its
      bays run east-west while every basement radial travels north-south. The band between
      the joists' underside and the top of the drain zone is 2 3/4".
    - **The corridors that ARE clear**, measured: SAUNA-EXH on x=1'-7" at
      82 1/4"; and the workshop's east strip south of the plenums — GYM on x=9'-0" at
      84" and PLAY on x=9'-6" at 83 1/8", BATH straight east over both at 89" (2026-11-21).
      Both chase risers come down the west band (x 2'-3"/2'-8") and turn east south of the
      outdoor rows, so nothing crosses OA or EA.
    - **Nothing crosses `ST-B2M` (2026-09-22).** The old "east chase" (belt at y=29'-6",
      then x=17'-0") was continuous only by passing over the flight, 1"-17" into R311.7.2's
      6'-8". `code.R311_7_2_stair_headroom` counts runs now and the router refuses the
      flight (`resolve/stair_headroom.py`). GYM goes through the workshop (y=17'-4
      3/4", W-B-HALL-W) to the hall's x=17'-0" lane; PLAY crosses the lobe (`routing=CHASE`,
      `SF-B-BATH` retired 2026-11-25), out of `W-B-BA-E`, north up the hall at x=16'-9" to y=20'-6",
      then east into `W-B-CN2`'s 240"-256" stud bay to `REG-B-SUP2`, a sidewall valve on the
      theater face (2026-11-10); GYM runs over the bath's ceiling cavity
      to `REG-B-SUP1` in `W-B-CS3`; BATH ends at a ceiling valve in the new bath (§10.32).
      Framed-wall crossings are clear stud bays or over a plate: nothing is bored or headed.
    - **East of x=18' everything rides `FS-M-NE`'s webs** (decision #112, no cast sleeves). The
      `W-B-N1` restraint blocking closes the four north bays (y 32'-36') at x=21'/27'/33', so
      `PR-B-KITCH-DRAIN` runs straight west in its own 34'-35' bay and **bores the 27' and 21'
      blocks** (2 1/2" at mid-depth, net section in the basis note §4; the engine grades it
      UNKNOWN, the fabricator's chart), then jogs 6 1/4" north on a 45 pair through the web
      opening at x=240" to cross the plate in the 35'-36' bay. No field cleanout and no
      theater ceiling panel (`CO-B-KITCH-FIELD` is gone). If the fabricator refuses the bores,
      the old route (south into the unblocked 31'-32' bay, west, back north at x=240", plus a
      ceiling access cleanout) is the fallback. The kitchen supply risers stand in the
      35'-36' bay and jog back to the old stops.
    - **PR-B-SAUNA-VENT shapes all of it.** It runs x=9'-0" from y=7'-9" (2026-11-25) to 34'-6", rising
      -20" to -15 1/2", so every east-west lane in the west half crosses it and the crossing
      elevation depends on where. That is why both sauna radials come east along y=1'-8 1/2"
      and y=3'-2", south of the vent's corner.
    - **The gym radial no longer crosses the gym** and `RM-B-GYM.exposed_services` says so.
  - **Sauna and gym radials.** `DU-B-ERV-R-SAUNA-EXH` is at **x=1'-7"** since
    2026-10-31 (`-SAUNA-SUP` left it 2026-11-11, a tee off GYM; `-BENCH` tees off `-EXH`) (out of the panels' NEC 110.26(E) dedicated space) and
    `DU-B-ERV-R-GYM` passes through `W-B-BT-W`'s stud bay into the bath's ceiling cavity;
    neither cuts anything. `stud_bore` reads a member shorter than two depths as UNKNOWN (§6a), so a hole
    in a short cripple no longer reads legal — passing BETWEEN cripples is still the thing to do.
  - **THE PLUMBING MOVED TOO (P1-P3, 2026-09-19), AND THREE NUMBERS ARE WORTH KEEPING.**
    The two basement vents stopped sharing the y=34'-6" line into the chase —
    `PR-B-BATH-VENT` drops 2 1/2" under and `PR-B-SAUNA-VENT` takes its rise EARLY, because
    **a vent must be graded to drain back (P3104.1) and no check in this engine reads that**,
    so a vent is one decision end to end and never a tier per crossing. The cold trunk's
    north-south lane moved x=5'-0" -> 4'-9", off `PR-M-S-BATH1-DRAIN`'s riser. And the
    same-band supply crossings step **UP, not down**: the cold band rides inside FS-M-WEST's
    I-joist web, whose window is -10 1/2"..-1 3/8", so two inches down puts a 1" copper's
    invert 7/8" into the bottom flange — the hot band hangs below the joists and has no such
    limit. **Every run-vs-run clash is closed since 2026-10-08** and `mep.run_interference` is
    unsuppressed, ratcheted at zero by `test_catlin_erv_clearance.py`. Three hot runs
    (`PR-A-HW-STUBATH`, `PR-B-HW-SUITE`, `PR-B-HW-KITCH`) wear a **1/2" fiberglass sleeve,
    R-3.1** (Owens Corning 722579; IECC R403.5.3 asks R-3), because a 1" jacket's 2.88" did not
    fit where they cross drains; do not "upgrade" them back to 1" without re-running the check.
  - **Three manifolds map to CAVITIES, not storeys.** Level 1 = basement ceiling, machine in
    RM-B-WORKSHOP. Level 2 = RM-M-MECH, feeding both main-storey CEILING grilles and
    second-storey FLOOR boots because both open into the one FS-S-WEST/EAST cavity. Level 3 =
    FS-ATTIC deck at the chase head. Moving a terminal between storeys is free; moving it
    between cavities is a new radial off a different manifold.
  - **Machine at (6'-8 7/16", 29'-10"), east of the dry-fire lane (2026-10-17; 3/16" west
    2026-10-29).** The case (x 68.04–92.84", y 347.5–368.5") sits east of the lane (x <= 68")
    and the workshop's open floor, 1 1/8" short of `W-B-ESS-S`; north of that is
    `EQ-B-ESS-BATT`'s 36" zone (y >= 378"), graded as a rectangle by `advisory.ess_clearance`.
    Moving it any further west puts it back in the lane. `DU-ERV-OA`/`-EA` cross the lane at
    78 1/2" AFF, wrapped bottoms over 72".
  - **The NW chase is the only riser and is full** (re-packed 2026-09-23): `DU-ERV-RISER-SUP`
    and `DU-ERV-RISER-EXH` (6", bare — house air, IECC R403.3) at y=33'-10.8", `DU-ERV-EA`
    (8", 1" vapour-sealed wrap) at (2'-0.6", 34'-9.5"), `VR-M-STACK` (3" vent, exits the
    north gable at 23'-8") and `VR-M-RADON` (3", at (11.4", 34'-11.1"), leaves at the second floor
    through `W-S-N3B`) and three conduits. The supply manifold's missing feed is blocked by
    the 2.7" gap between the EXH riser crown and EA's wrap, not by the radon. **No branch vent
    enters the chase any more** (2026-09-24): the main-floor vents rise up `W-S-SN2` into
    `PR-S-BATH1-VENT`, and every other vent ties onto the stack's attic jog or its riser.
    Nothing else goes in that chase.
  - **Every ERV riser through a deck stands in a drawn hole**: `FO-M-ERV-OA` (FS-M-MECH, the
    two ERV holes merged 2026-09-23), `FO-S-ERV-CHASE` and `FO-S-ERV-LAUNDRY` (FS-S-WEST),
    and `FO-A-ERV-CHASE`, `-HPFEED`, `-HPFEED-E`, `-BED3`, `-BED3-E`, `-BATH1` (FS-ATTIC);
    System 1's attic risers likewise (`FO-A-HP1-SUP`, `-RET`, `-SUITE-RET`, `-BED3-RET`). Each
    must also be listed in `FS-ATTIC.openings`. A hole inside one joist bay takes no framing; one that cuts a joist gets a
    header and trimmers bearing to bearing, and the joist maker's header table governs.
    `tests/test_catlin_erv_clearance.py` pins it.
  - **The two outdoor hoods are STACKED on the NORTH face** (moved off the west facade
    2026-09-15): `EQ-M-ERV-HOOD-OA` intake (3'-4", 37'-1 1/4") +5'-0" on `W-M-N3B`;
    `EQ-S-ERV-HOOD-EA` discharge (2'-0", 37'-1 1/4") +17'-0" on `W-S-N3B`, 12'-0" apart,
    exhaust over intake. The y is the CLADDING face (36'-7 1/4") plus half a 12" box — both
    hoods hang ON the panel and are entirely outdoors, which is why both carry `room=None`.
    - **They left the west face because each run had to sweep the chase to reach its hood**,
      and the two sweeps carried twelve measured interpenetrations between them — including
      `DU-ERV-EA`'s basement leg running INSIDE `PR-B-KITCH-DRAIN` for 4'-3". Both runs are
      now clear of every duct and pipe in the house and of each other.
    - **The intake is at +5'-0" and the extra foot is NEC 110.26, not snow.** `ED-M-HP3-DISC`
      is on this wall at (4'-4", +3'-6"); its working space is x 3'-1"..5'-7" and runs to the
      greater of 6'-6" above grade or the top of the equipment — the can is 9 1/2" tall, so
      +4'-3 1/2" governs and a 12" box centred on +4'-0" sat inside it.
    - The north face is crowded and the intake's station is what is LEFT: `EQ-M-HP3-OD`'s
      cabinet holds x 0'-0"..2'-10 3/8" with a 12" rear coil clearance, and `D-M-ENTRY`'s RO
      holds x 6'-4 5/8"..9'-6" (its derived Therma-Tru RO since 2026-10-29). x=3'-4" is also the only one of `W-M-N3B`'s four legal stud-module
      stations the duct can stand on — the other three are each inside a pipe.
    - Exhaust must stay the UPPER hood: `mep.erv_outdoor_terminals` measures 3-D distance and
      13' of rise alone clears its 10' rule (→ DESIGN-LOG.md, "Ventilation, ducts and
      soffits"). Neither hood may turn and travel inside the wall: an 8" duct in 2" of
      elastomeric is 12" OD against a 5 1/2" stud cavity, so each must be a straight
      through-wall penetration. `test_catlin_erv.py` pins this stack order.
    - **BOTH HOLES ARE MODELLED, AND THE DISCHARGE MOVED 8" TO GET ONE (2026-09-11).**
      `AO-M-ERV-OA` and `AO-S-ERV-EA` are 9" `RoughOpening`s — the bare 8" duct plus a foam
      annulus, the hood plate over it — each naming its duct in `penetration_for`, which keeps
      `mep.run_through_opening` from reporting the hole and makes `mep.duct_penetration_fit`
      grade the fit (bare OD + 1/4" annulus) instead. Before them an
      `Equipment` placeable resolved NO solid and the wall carried no void, so the hoods
      drew in no elevation, section or GLB and the cladding read unbroken across both ducts.
      A 9" RO lands wholly inside a bay, so it takes no header, jack or king; it does pack
      girt blocks at its jambs (+9 house-wide, `test_hardware_takeoff.py`).
    - **The discharge is at y=34'-0" because 34'-8" was `stud-001`.** W-S-W1B frames studs at
      400"/416"/430 3/4" and the duct sat dead on the middle one, boring a bearing 2x6 that
      R602.6 allows 2 1/5" of. y=34'-0" is the bay centre, 3 15/16" to each stud. **Only the
      HEAD moved**: carrying the whole leg south would have stood its riser 4 1/2" from
      `DU-ERV-OA`'s, two 6" ducts overlapping, so the run turns south 8" at +17'-0" inside
      the shaft and leaves the wall square.
    - **The intake cuts girt course 003 and that is accepted.** `AO-M-ERV-OA` clears both
      studs but z 44 11/16"..51 5/16" crosses the course at z 48"..51 1/2". A girt is a KDAT
      2x4 laid flat in free air carrying the panel's wind load into the blocks either side,
      not gravity — broken in one 14 1/2" bay with the curb screwed to the cut ends. The
      discharge cuts nothing, clearing every course by 5 3/16".
    - **The wall line has no bare metal (2026-10-31).** Both legs wear one 1" layer of AP
      Armaflex (R-4.2) end to end; the wrap stops in the stud bay, the sheathing annulus is
      low-expansion foam and the ccSPF wraps the duct outboard. `SP-M-ERV-OA-SEAL` /
      `SP-S-ERV-EA-SEAL` (`SleevePenetration.serves_duct`) model the seal and bill it as
      `wall-seal-8in`; the wrap solid stops at the sheathing (`resolve/duct_wrap.py`).
      Sequence and owner: `notes/air_distribution_products.md` §9.
- **A duct or machine inside a `Soffit` NAMES IT via `soffit_ref`, and the clear section is
  DERIVED — never author a clear width.** `mep.duct_soffit_occupancy` derives the cavity from
  the soffit's own drop, `FramingSpec` member, 5/8" lining, and a 2" hanger gap; an authored
  width is a second source of truth that drifts the first time framing changes. Current
  derived boxes: `SF-S-DUCT` 41 1/2" wide, drop 14 1/8" (clear section 37 1/4" x 12"), its
  north end on `W-S-CLN-S`'s hall face. `SF-S-HP1` (the air-handler box) retired 2026-11-11.
  **Three soffits were retired on 2026-09-13** — `SF-B-HALL`, `SF-B-GYM` and `SF-S-SUITE` —
  each one built only to satisfy `mep.run_in_finished_volume`, each replaced by a
  `Room.exposed_services` sentence on `RM-B-STAIR`, `RM-B-GYM` and `RM-S-SUITE` (the suite's
  dropped 2026-11-16: nothing hangs there any more). `SF-B-BATH` went with the old bath
  (2026-11-25): `DU-B-ERV-R-PLAY` crosses the heater niche as `routing=CHASE`.
  `DU-S-HP-SUITE` is `DuctRouting.EXPOSED` with an AUTHORED centreline (100 1/8"
  storey-relative), the bedroom side-collar idiom: without it `_derived_base_z` falls back to
  the storey datum. Since 2026-11-16 it is a 6" round that ENDS on the straight register box behind
  `REG-S-HP-SUITE` in W-S-C2B's cripple bay; the loft boot `REG-A-HP-WEST` (rotation 0) has its
  own run, `DU-S-HP-WEST-BOOT`, off the trunk's crown west along FS-ATTIC's y 160-176 bay.
  A run never passes through its own terminal.
  - **A box's LONG plan dimension is its axis; every occupant is measured ACROSS the other
    one.** Near-square soffits need this ordering chosen deliberately, or
    the check grades the trunk's travel as "width" and never compares lane to machine.
  - **A hatch through a soffit must be AUTHORED as `Soffit.openings` (`SoffitOpening`,
    `model/floors.py`)**, or `resolve/framing/soffit.py` never cuts the rungs it crosses —
    an unauthored `Furniture` access panel is invisible to `structural.member_interference`
    (placeables vs. members is untested), and the model asserts an unopenable panel at 0 FAIL.
    - A cut rung becomes **stubs** carrying the header, keyed `-004a`/`-004b`; an edge landing
      on a rail takes no header. `structural.soffit_opening` grades the header on deflection,
      oracled by `notes/soffit_rung_deflection.md`. Not a duct penetration — a duct leaves
      through a soffit's END (`along` clip); a hatch through a ladder rail is a different
      check.
  - **`CHASE` routing (a framed shaft not modeled as a `Soffit`) is a declared unchecked
    case** — do not rely on it for clearance.
  - **EVERY HEAT PUMP NOW CARRIES ITS PUBLISHED RATINGS TABLE, NOT TWO SCALARS** —
    `EquipmentType.heating_ratings` in `plan/equipment_types.py`, one `HeatPumpRating` row
    per outdoor temperature with a `basis` and a required `citation`, read at the site's
    design temperature by `takeoff/hvac.capacity_at` (decision #76). Rows are NEEP's ccASHP
    listing except the two at −15 °F, where this site designs and NEEP publishes nothing.
    **NEEP is the only public source with a MINIMUM column**, and the minimum is what
    `mep.heat_pump_turndown` grades: **System 1 modulates down to its load only below
    −6.1 °F and cycles above it**, which `mep.heating_capacity`'s +6,789 Btu/h margin cannot
    see. All of it is ADVISORY, not FAIL (decision #77). The whole case, the three tables and
    the owner's 2026-09-18 decisions are in `notes/heat_pump_turndown.md`.
  - **`EQ-T-GREE-FLEXX-ULTRA-24-AH`/`-OD` is the live heat-pump type for
    `EQ-S-HP1-AH`/`EQ-M-HP1-OD`, and its provenance is CLOSED (2026-09-12, BLD-08).** The
    `# TODO verify datasheet` that stood here is gone because the figure was verified, not
    because it was waived: **21,000 Btu/h at -15 F, COP 1.57**, read verbatim from Gree's
    `GREE_FLEXX_ULTRA_EXTENDED RATINGS_08272024`, model FXU24, 70 F return, **"MAX OUTPUT"
    band** (137% of the zone's 15,365 Btu/h block load, unaided — **the load figure was
    15,164 until the block-load correction of 2026-09-18, then 15,410 (136%) until WIN-A-S2/-S3
    went WT-1424 on 2026-09-23; neither the unit nor the argument moved, and `notes/block_load_basis.md` says what did**). NEEP ccASHP **id 504980**
    lists the unit as ENERGY STAR Cold Climate with a -22 F maximum of 18,000 Btu/h at
    **COP 1.36** — same capacity as Gree's own -22 F row, lower COP; quote NEEP's when a
    figure must be conservative.
    **AHRI 215213329 certifies SEER2/EER2/HSPF2 and the 47 F and 17 F points ONLY**, so the
    -15 F number is a manufacturer rating with no certificate behind it. Say so at plan
    review rather than pointing at the AHRI number.
    **Two misreads corrected in the same pass, neither changing the decision:** airflow is
    **760 cfm at 0.5" ESP (speed 3)** — 850 cfm is the only speed that reaches 1.0", and the
    "760 at 1.0"" this file carried was the wrong column; and the heat kit is a
    **field-installed accessory** (5/6/10 kW) the cabinet accepts, not factory-fitted — the
    interlock argument that drove the retype is untouched, because what the DUC24 lacked was
    the aux-heat TERMINAL and this cabinet has it.
    HSPF2 10.0. Depth is 18 1/8" (→ DESIGN-LOG.md, "Ventilation, ducts and soffits" for the
    two retypes this replaced).
    **Warranty stays an owner call**: 5 parts / 7 compressor standard, 10/10 only through a
    Gree Select Dealer with 60-day registration. Owner-supplied is NOT void, just not Select.
  - **A `# TODO verify datasheet` marker on any equipment type is not documentation debt —
    every clearance, lane, and velocity downstream of it is provisional** until the type is
    replaced with a verified one; re-check all of them when it is.
  - **System 1's air handler is on `RM-A-EAST-UNFIN`'s deck (2026-11-11)**; `SF-S-HP1` and
    the closet hatch retired, because no closet soffit gave the front-panel service zone
    (→ DESIGN-LOG.md, "System 1 moves to the attic"; `notes/flexx_ultra_geometry.md`).
    Horizontal, length east-west: return in at the east end, discharge west, front panel
    south onto open deck (its 24" zone checked clear by hand; `mep.air_handler_coordination`
    stays UNKNOWN with no enclosure to test). Consequences that must stay true:
    - **`EQ-S-ERV-MIX` is the return plenum on the cabinet's east face**, 4" off the case:
      any closer and the return neck's end is credited to the box, not the cabinet, and
      `mep.erv_blower_interlock` goes N/A. `DU-S-HP-RET`, `DU-S-HP-SUITE-RET-UP`,
      `DU-S-HP-BED3-RET` and `DU-S-ERV-HP-FEED` all end in it, so fresh air mixes upstream
      of coil and heat kit. `DU-A-HP1-RET-NECK` is 20x16 and that return opening is
      INFERRED; measure the delivered cabinet before the neck is built.
    - **The ERV interlock stays; no dedicated upper ERV supplies (2026-11-12).** Ventilation-only
      blower energy is roughly $25–70/yr, against thousands for a second duct network.
      Commissioning: set the AH's fan-only speed to the lowest that still meets room airflows.
    - **`EQ-A-HP1-SUP-BOX`** (22 1/2 x 14 x 23 shop box; `PLENUM`, a passive box walks pass through)
      takes the published 11 5/8 x 16 3/4 supply aperture and drops a 12x12
      (`DU-S-HP-SUP-DROP`) as a top take-off into the 18x8 trunk in `SF-S-DUCT`, 6" from the
      trunk's north cap, which that take-off earns (decision #129). Its solid
      floor is Gree's "solid bottom first 6 in" below the outlet.
    - **The heat kit sits inside the cabinet's discharge half**, power port only;
      `blower_interlock_ref` to the AH is the relation that pardons the overlap.
    - **The cabinet stands on `SL-A-HP1-PLATFORM`, 4 1/4" up** (3/4" ply on 2x4s on edge),
      which is what lets the primary condensate port carry Gree's trap above the deck. Its
      emergency pan (IMC 307.2.3, over finished ceilings; required although the attic is
      conditioned) is declared (`secondary_drain_pan`, `float_switch_ref="EQ-M-HP1-OD"`) but
      not drawn; its rails add about 1", which the canvas connectors absorb.
    - **The attic floor boots stand on 6" rises** (`DU-S-HP-STUDY-BOOT`, `-EAST-BOOT`,
      `-WEST-BOOT`, `plan/mep_hvac_branches.py`): `mep.register_reach` wants each neck within
      4" of its run's section. WEST leaves `DU-S-HP-SUITE`'s side because that duct is under a
      joist.
    - **Condensate goes to `FX-B-UTIL-SINK`** (`plan/mep_condensate.py`): `PR-A-COND-HP1` down
      `W-S-DC2`/`W-M-CLN` beside the attic bath stack, and `PR-M-COND-HP3` east in `W-M-N2`,
      down `W-M-C5B`/`W-M-C5`, and west in the FS-M-STAIR bay south of the stairhead (never
      `W-M-STRW`: its mudroom bays are open), both south of `RM-B-ESS` and in the furnace
      room's one free lane at x 8'-2".
      `EQ-B-HP2-GYM`'s is `PR-B-COND-HP2-GYM`, by gravity (owner, 2026-11-14): 28" exposed on the
      gym face over `D-B-SAUNA`, then in `W-B-CS`'s and the sauna north walls' stud cores onto
      `PR-B-COND`'s drop at x=17'-4" (2026-11-25). The sauna ceiling void is above any head's drain.
    - **`REG-S-HP-RET` is a ceiling filter grille in `SF-S-DUCT`'s underside**: `AO-S-DUCT-RET`
      is exactly its 24x12 neck, and the return duct (not the soffit cavity) is behind it
      (IMC 601.5; no check catches a cavity return). The neck is the rack plus the shop filter
      box, 25 1/8" up to `DU-S-HP-RET`'s top; the run enters its east face top-aligned (a side
      `TerminalNeckInlet`, 2026-11-21), so the box draws as itself, not as a drop. 455 cfm on a stock 12x24x1 (14x25x1
      does not fit: 12.5" clear in y); static budget and change-out drop in
      `notes/air_distribution_products.md` §5. `RM-A-EAST-UNFIN` returns through
      `REG-A-HP-EAST-RET` on `EQ-S-ERV-MIX`'s south face, damper-locked at 35 cfm.
    - **RM-S-PLANT is SEALED and takes no System 1 or ERV air** (owner, 2026-11-12;
      `notes/plant_room.md`, oracle `notes/plant_room_moisture_budget.md`). Its humidity is the
      watering; a hand-set high/low transfer pair through W-S-C1 (`REG-S-XFER-PLANT-HI`/`-LO`) to
      Study 2 is the humidity control, the door `D-S-PLANT` a sealed steel prehung on a hold-open
      closer, heat a 1500 W fan heater on `CKT-PLANT-HEAT`, four motorized rollers. Every box
      through its membrane is air-sealed (derived). `mep.ventilation_distribution` is
      suppressed for it with that reason. Study 2 takes the 75 cfm: `REG-S-HP-STUDY2-S` on
      SF-S-STUDY-DUCT's south end, a glass wash past D-S-PLANT. `DU-S-HP-SOUTH`'s 250 = STUDY2 75 +
      75 + the attic desk 100.
    - **BED1-3 use straight 6" side collars.** BED3 is at y=27'-6", centreline 100 1/8"
      above the second-storey datum, through W-S-BW3 above D-S-BED3's header; its collar
      clears the south king by 1/2". Close the shadow gap and cut the local resilient
      channel as for BED1/2 (plan/mep_hvac_branches.py).
    - **A wall grille on `W-S-C4B` is NOT buildable — do not re-propose it.** It is the
      x=18' bearing line (`RB-HOUSE`'s load path); cutting a stud puts the plate at
      f≈1,940 psi against Fb≈1,310.
    - **`Mount.elevation` is above the finished floor.** Registers resolve a body and
      wall mounts are checked against their host face and overhead surface. Duct elevations
      are storey-relative: subtract the floor build-up when aligning a wall grille to a duct.
      Author every ceiling terminal off its own room's ceiling, never a borrowed comment.
    - `REG-S-HP-STAIR` is a SIDEWALL grille (`REG-T-HP-SIDE-1206`) in `SF-S-DUCT`'s west
      lining at 96 1/4", y=23'-6 5/8" (between the ladder studs) — do not revert it to a
      ceiling grille above the room's own return. **Every terminal's in-cavity part is a
      `TerminalNeck` now and `mep.terminal_neck_fit` grades it** — move a register and that
      check says whether its boot or collar still fits.
      `REG-A-HP-STUDY` floor boot sits at (18'-10", 3'-4"), rotated 90° beneath the
      desk near the centreline wall, clear of its chair. **The study branch is one straight
      10x6, `DU-S-HP-SOUTH`, in SF-S-STUDY-DUCT, a low box over the way in (2026-12-21)**: an 18"
      flat-bottomed offset transition off the trunk's cap, two collars (east to `REG-S-HP-STUDY2`,
      top straight up to `REG-A-HP-STUDY`), then its own south end necked onto `REG-S-HP-STUDY2-S`. `mep.takeoff_collar_fit` holds the spacing. See
      `notes/system1_study_supply.md` for selection and aiming.
      **Nothing grades a placeable against a register** — check by hand when moving one.
    - **The study branch cannot travel in `FS-ATTIC`** (its joists run in x); near x=19'-6"
      every hole lands inside `W-S-C1`'s no-hole zone, and no duct small enough to dodge it
      still moves 250 cfm. It stays in the soffit.
    - **The return path is door undercuts, held to 1/2"-3/4" (owner, 2026-11-06, #21):**
      interior doors are stock prehungs cut on site; `DoorType.undercut` /
      `TRIM-STANDARD.door_undercut` (1/2" default, 3/4" on the relief doors) feed the leaf,
      A-601's Undercut column and `advisory.door_undercut`. The old 1 1/4"-1 3/4" undercuts are
      withdrawn. At 3/4" the bedrooms, suite, studio, plant and east loft miss 3 Pa
      (`mep.door_transfer_air` ADVISORY; grilles or jump ducts are open in `plans/TODO.md`).
      `D-S-PLANT` stays 1/2" (interlocked damper). Arithmetic: `notes/system1_return_path.md`.
      Sealed doors (2026-11-03): `D-S-BATH1` (makes up through `REG-S-XFER-BATH1`/`-VANITY`),
      `D-B-SHOP` (6 cfm through `D-B-CLOSET`, which must keep its 1/2" undercut), `D-M-BED2` (RM-M-BED
      exhausts through `D-M-BATH2`, which must keep its undercut) and `D-B-SAUNA` (balanced
      38/38). `D-B-PLAY` and `D-M-BATH1` keep 3/4".
- **`REG-M-EXH2` stays OUTSIDE BATH2's shower, by design** (2026-10-12): at (4'-4", 15'-4") since 2026-10-31 (its valve collar
  cleared the 8" exhaust trunk at 4'-2" by nothing), 6 5/8" west of the front glass, on `DU-M-ERV-R-BATH2`'s 15'-4" bay leg. The front glass stops
  at 90" under the 106" ceiling, and that open top is the steam path. The ERV has no headroom
  to boost (204.6 vs 203.0 cfm), so position is the only lever. **Do not glass the front to the
  ceiling, add a transom, or move the grille back by the tub** without re-reading
  `notes/bath2_shower.md`.
  - **The stall-drying loop was removed** (owner, 2026-11-02): fan, bedroom filtered
    intake, shower nozzle/damper, transfer duct and countdown timer. Its types, products
    and prices remain available in the library; `notes/bath2_shower.md` §7 is historical.
- **Every shower is a wet wall, and nothing goes through an integral insert** (2026-10-12).
  Behind any panel or tile a shower wets: glass-mat or cement backer, then a bonded liquid
  membrane lapped OVER the base flange, then the finish — never paper-faced gypsum. Factory
  panels are the exception (owner, 2026-11-05), each per its maker's guide with no membrane:
  BATH2's Swanstone on primed glass-mat backer, STUBATH's DreamLine QWALL-2 acrylic on
  greenboard. A
  one-piece tub-shower insert takes no niche, screw or accessory: only the valve and spout
  knockouts. Both lit niches are gone. The spec lives on the fixture types' `source` and
  their price rows (`notes/bath2_shower.md` §6); RM-B-BATH's surround is STUBATH's QWALL-2 (2026-11-26), glued to glass-mat board.
- **CCT rule (owner, 2026-10-31): one schedule mark per working CCT.** A selectable (5CCT)
  module is allowed, set once to its mark's `cct_k`; a tunable fixture records its working
  CCT in `cct_k` and its range in `cct_range_k`. BATH2 is 5000 K day / 2700 K evening
  (`notes/bath2_lighting.md`); a bath's night light is its vanity receptacle's guide light.
- **Recessed cans are one replaceable-lamp housing** (2026-10-31): Nora NSIC-401QAT, 6" tall,
  with the tier set by its trim and lamp `parts`: A cheap PAR20, A1 5000 K (the lounge day
  layer), A2/A3 95-CRI in RM-M-LIVING and RM-M-BED, A4 95-CRI 25 deg kitchen task, B wet. Mark C (Juno wafer) only where 6" cannot fit. Every can sits in a
  clear joist bay off the furniture, graded by `electrical.ceiling_can_framing`.
- **`W-M-HS4` is a pocket wall and nothing may ever go in it again** — no outlet, switch,
  pipe, register, blocking, or towel bar between 13'-1 1/2" and 16'-4" on the y=22'-4" datum
  (the built cavity is 1" north of it; no stud to fasten to, no depth to recess into).
  `D-M-LAUN`'s 3'-0" pocket leaf parks there, crossing
  node `N-M-E3`. Enforced by `mep.pocket_occupancy`.
  - **Moved 11 1/2" east (owner, 2026-11-07)** so the strike king and jack (x 118 1/2..121 1/2")
    stand under `BM-S-BATH-E`'s hung south end (down through `P-S-SN3-SQUASH`, a 4x4 block
    between `FS-S-WEST`'s parallel trusses): the 2-ply 7 1/4" LVL header carries uniform load
    only and reads Boise's Floor - 1 Story row (`notes/header_spans_r602_7.md` §4). The tower
    stands under the opening with the tub west of it. The washer supply box and dedicated
    standpipe are on `W-M-CLN`. The switch sits inside the strike jamb. `W-S-SN3` above is BEARING since
    2026-11-22: its ~240 plf reaches `W-M-HS3`/`HS4` through one 1 1/4" LSL rim on edge
    sistered to the y=272 truss (`params/second_deck.py`; header note §4b).
  - **A split stud that ever reaches the top plate destroys the `W-M-LS` plate tie** — a
    pocket occupies floor to 6'-8" only, so the tie's plates run continuous over/under it and
    only its vertical edge floats.
  - **Both pockets are Eclisse steel cassettes (pantry added 2026-10-20)**, `pocket_frame="eclisse"` on the
    type: RO 74 1/2" against the commodity 73", so each cavity is 1 1/2" longer. EKC3680 here;
    `D-B-BATH` became a swing door 2026-11-25, so its 2x6 EKQ kit is gone. `notes/pocket_frame_eclisse.md`.
  - The closing pack must clear `N-M-C2`, where bearing `W-M-C3` corners in and
    `BM-M-HALL` starts. Full detail, including the 1" fastener limit:
    `notes/pocket_door_at_laundry.md`.

- **Pantry door (2026-10-20):** `D-M-PANTRY` is a 36 x 80 Eclisse EKC3680,
  pocketing west. The refrigerator obstructed ~23 inches of the old western bypass
  approach. RO x=218 3/4..293 1/4 inches; nominal doorway 257 1/4..293 1/4.
  Explicit `frame_end_supports` use `W-M-C5B` and `W-M-PAN-E`, with full-height
  west backing and the existing east corner studs. Western storage remains a sideways reach.
  See `notes/pocket_frame_eclisse.md`.
- **Pantry shelves (2026-11-20):** one open 71 3/4" bay between floor-standing maple-ply end
  uprights, no back, no blocking; six continuous 6/4 oak boards (17/35/54 1/4/64/74/84) on end
  cleats and one cut-down B409 bracket each off `FURN-M-PANTRY-STRUT`, a P1000 lagged to
  `W-M-N1B`'s x=21'-4" stud (its only fastener in the exterior wall). The 16 5/8" lane in
  front of the post lets bins slide to the door; `FURN-M-PANTRY-RETURN` fills the strip's west
  end on the 25 3/4" west upright. Two 24V jamb channels (`ED-M-PANTRY-LT`, `-LT4`) on the
  96 W driver at 90", on the inside PIR `ED-M-PANTRY-SW` at 56". Types in
  `plan/pantry_shelf_types.py`; safe to climb: `notes/pantry_climbable_shelving.md`.
