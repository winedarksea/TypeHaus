# Water, electrical, kitchen and gardens

House facts that must stay true. Reasons and rejected options: `DESIGN-LOG.md`, same section titles.

## Battery closet

The `advisory.ess_*` rules run because `preferences.toml` states `[standards] energy_storage`.

EG4 12kPV kept. `RM-B-ESS` is
UL U305 wood studs + 5/8" Type X both faces (library partitions, `gwb-x` swap; W-B-ESS-W
2x6 for the kitchen drain bore) under a furred two-layer Type X lid, behind an unrated
24" steel door with a tempered lite. `FX-B-UTIL-SINK` (SE of the ERV, hose behind an
ASSE 1011 vacuum breaker) is the receptor for the ERV pan, DU-ERV-EA's drain tee
(`PR-B-ERV-EA-DRAIN`), the WH and HP1/HP3 condensate. `CKT-SUMP` rides ALWAYS_ON.
The 2018 IRC R327 has no kWh caps or detection rule: those grade as advisories (2021 R328).
**Backup lighting (2026-11-24):** `CKT-LT-BACKUP` is the kitchen tape, the 2 W basement
stair night light and every alarm; every other basement light is `CKT-LT-BSMT`, the kitchen
cans `CKT-LT-MAIN`. `BackupTier.SHED` is now **`SURPLUS`** (`CKT-HP3`, `CKT-WH`): on battery only
on solar surplus, never counted against autonomy. The HPWH is the 120 V, element-free
PROPH80 T0 RH120-MSO, side taps on its HydroBoost riser, cord to `ED-B-WH-RC` (`notes/water_service.md` §1).
`Circuit.start_va` sets a surge start (else 3x). Oracle: `backup_power.md` §6.

## Electrical

`BoxRow.use` rows — wall lights on concrete take RACO 192 + flat 753;
KRF1/KFZ1 are recessed DVFR1W behind the fridge pair; FURN-B-PLAY-TV stands 3 1/2" off its wall.
`electrical.canopy_covers_box` grades `LuminaireType.canopy`.

## Washlet circuits and water closets

- `plan/circuits.py` — the panel schedule (NOT editable: Circuits are schedule data, not
  geometry). Devices point at circuits via `circuit=`; `electrical.circuit_refs` reconciles.
  **BOTH MAIN-FLOOR WATER CLOSETS ARE BIDET TOILETS, AND THE ELECTRICAL FOR THEM IS TWO
  CIRCUITS THAT MUST NEVER BE GANGED.** `FX-M-BATH1-WC` is a TOTO AP wall-hung on a DuoFit
  carrier — **the carrier brand IS the bidet decision**, because only TOTO's frame carries
  the concealed WASHLET+ supply — and `FX-M-BATH2-WC` is a Carlyle II whose `AT40` suffix is
  that same readiness. Two WASHLET S5 seats ride on them (`plumbing-bidet-seats`, the seats
  only). `CKT-WASHLET-BATH1`/`-BATH2` at slots 25 and 28 feed `ED-M-BATH1-WC-RC` /
  `ED-M-BATH2-WC-RC`, one outlet each, GFCI at the DEVICE (a washlet trips a Class A GFCI
  now and then and a reset in the basement for a toilet seat is the failure mode the
  convention avoids), no AFCI (2026 210.12(B) does not list bathrooms), `load_va=1271`.
  - **Both boxes are in ONE stud bay and there is no second candidate.** `W-M-HS1` is the
    wet wall between the two baths and carries both bowls; the resolved framing leaves
    exactly one clear 2x6 cavity beside them, x 8 1/8"..15" between `stud-000` and the
    carrier's west king. Everything east is the 19 3/4" carrier bay, then the vanity at
    x=41 1/2" on the north face and the tub deck on the south. The two boxes are back to
    back on opposite faces of that one bay — a 4" device cannot be offset inside 6 7/8" —
    with ~1 1/2" of air between them. **Confirm the bay is still free of MEP before putting
    anything else in it**: today no pipe, conduit, duct, sleeve or accessory has a vertex in
    x 4"..22", y 258"..278", and the west end of a wet wall is exactly where a plumber
    reaches for a spare bay.
  - **`load_va=1271` is the published nameplate** (TOTO SS-02276 v.02, S5: 1,271 W, 1,425 W
    max), not continuous (2026-11-14; it was 0, the owner's 120.82(B)(1) coincidence reading).
    **Revisit it if anything with a real duty cycle joins these circuits.**
  - **THE WARM WATER IS THE ELECTRICITY.** An S5 heats from the COLD supply instantaneously.
    No WC in this house takes a hot run and none should — `needs` is `WATER_COLD` on all six
    and every `PR-*-HW-*` deliberately omits the WC. The heated SEAT is switched off by
    owner's choice (heated floors); it is a setting on the same appliance, so it is worth no
    line in the order either way.

## Water supply

- **Supply is PEX-A, except copper at `EQ-B-WH`'s taps** (owner, 2026-09-26): `PR-B-HW-TRUNK`,
  `PR-B-CW-WH` and `PR-B-CW-BATH`. `PR-B-HW-SBATH` went PEX-A on 2026-11-19 (design review §10),
  teeing off the copper trunk.
  UPC 604.13 keeps PEX out of the first 18" of piping on any water heater, graded by
  `mep.pex_water_heater_clearance` along the developed piping; the header's PEX branches
  start 11 ft of trunk out.
  A PEX turn off a stock elbow is a BEND graded against Uponor's 6 x OD
  (`library/fittings.TUBE_BEND_RULES`); a short jog wants a plumb step, not a diagonal.
- **Hot side is a header since 2026-11-04** (owner, 2026-11-03; `plan/mep_supply_header.py`,
  `notes/water_service.md` §6). `PR-B-HW-TRUNK` (1" copper) ends at `EQ-B-HW-HEADER`, an Uponor
  LF2821050 (1" copper, eight 1/2" ProPEX outlets) hung on `W-B-HALL-W`'s workshop
  face at x=9'-5" since 2026-12-21 (trunk 11.8 ft; outlet order and lanes in its file); eight
  1/2" PEX branches leave one outlet each, uninsulated (N1103.4.2 starts at 3/4").
  `PR-B-HW-SBATH` and `PR-B-HW-SUITE` stay 3/4" (5.25 / 6.75 WSFU; SUITE carries the studio)
  and tee off the trunk ahead of the header. A branch whose first vertex is on an outlet
  derives that port as its source; `mep.water_manifold_ports` holds one run per outlet, and
  `haus route --manifold EQ-B-HW-HEADER` re-lays the eight together. Cold side unchanged.
- **Control valves are UPC 606.5** (`mep.fixture_control_valve`, `notes/supply_isolation_basis.md`,
  2026-11-10): a stop with no tee before it at every lav, sink and appliance supply. The header's
  outlets tee, so it is a branch header, not a parallel system, and the shower/filler home runs
  owe no stop; WC stops are the owner's. A manifold port stands in for a stop only on a valved
  (`EquipmentType.valved_outlets`) home-run manifold, one fixture per port.
- **The heater is the 120 V PROPH80 T0 RH120-MSO since 2026-11-02** (Rheem RH-PIHP-SC-SO
  Rev. 7 p.2; `notes/water_service.md` §1). Modelled 24 1/4" round x 74 3/16" (A; not 91",
  ducted), with the HydroBoost riser as a lobe on the 16-gon (40-75 deg right of front, r 15",
  scaled). **In the hall niche, un-ducted, rotation -45, since 2026-12-21** (owner): the side exhaust blows
  south-south-east into the lobe, never at `W-B-BA-E`; nothing below 80 3/16" over the tank. SIDE
  taps on the riser: hot E 42 3/8" and cold K 5 1/16", x/y scaled. Both risers stand inside
  `W-B-BA-E`; `PA-B-WH-STOP-CW` and the expansion tank are on the cold's low leg. `PR-B-WH-COND`
  runs to its own air gap at `FX-B-UTIL-SINK`; `PR-B-WH-TPR` falls beside `W-B-STR2` to an
  air gap 6" over the slab. The cord plugs into `ED-B-WH-RC` (`CKT-WH`, AFCI + GFCI) behind
  the tank. On the slab, no plinth or pan (`notes/water_service.md` §1, §5).
- **`PR-G-SERVICE-CW` is the service lateral** (1 1/4" PEX, 6' bury, x=11'-4"), drawn street
  to house so `PR-B-CW-TRUNK` derives it as parent at the entry (11'-4", 35'-6"). **The hydrant
  is a branch of the trunk** (owner, 2026-10-29): `PR-G-HYDRANT-CW` (3/4") tees off the riser
  at 4'-0", above `PA-B-MAIN-SHUTOFF`, carries `PA-G-HYD-BFP` and runs 4" west of the lateral
  to the yard hydrant, so the house trunk stays open. `mep.hydrant_freeze_depth` grades only
  vertices outside conditioned rooms. The street main, curb stop and meter are SPRWS's and are
  not runs. Thermal expansion is unresolved and nothing is modelled for it
  (`notes/water_service.md` §4).

## Electrical service

- **Class 320 service, decided 2026-09-12.** One Class 320 HDLB (heavy-duty lever-bypass)
  combination meter-main at `ED-M-METER` on the west wall, 320 A continuous, carrying **two
  200 A mains outdoors** — which is also how the house meets 2026 NEC 230.70(A). The trade
  calls the same enclosure "400 A" because 320 / 0.8 = 400; there is no separate 400 A
  service class, and **there is no 225 A service class either** — 225 A is `ED-T-PANEL`'s
  BUS. (→ DESIGN-LOG.md, "Electrical service")
- **Two feeder panels.** `ED-B-PANEL` (225 A bus, 200 A main, 54 spaces) is feeder 1;
  `ED-B-PANEL-2` (200 A bus, 200 A main, 20 spaces) is feeder 2, on the same W-B-W1/W2 face
  at y=25'-0" — **south** of `ED-B-BACKUP-PANEL`, because the bays north of `ED-B-PANEL` are
  full (`ED-B-NET-PATCH`, the ERV duct crossing at 31'-4", `ED-B-BACKUP-ENCL`) and the one
  gap between them is 6 1/2" wide. **Nothing grades a device-on-device overlap or NEC 110.26
  working space**; both are held by the measurements in `plan/mep_electrical.py`. Feeder 2 carries `CKT-SPA`, `CKT-SAUNA`, `CKT-WORKSHOP-240` and `CKT-GAR-FEEDER`, the
  garage's one feeder (2026-11-14: 90 A, #2 Cu, to the subpanel `ED-G-PANEL`, which holds the EV,
  6-20R, heater, bay-receptacle and lighting circuits; plan/circuits_garage.py; a subpanel's
  circuits roll up into its feeding panel's estimate). `electrical.panel_feeder_load` grades each panel's own 120.82 demand against its own
  main (135.7 A and 120.7 A of 200 A, 2026-11-07); `electrical.service_load` grades the house against the
  meter (250.4 A of 320 A, **69.6 A of margin**, 2026-11-07: 2026 NEC 2 VA/ft2, first 8 kVA, heat kit at 65%). `CKT-RANGE` is 40 A / 11,900 VA (the LG
  nameplate) and `CKT-KETTLE` 3,000 VA (a typical nameplate, not the breaker) — replace the
  kettle's with the purchased unit's. The ways back to 200 A are in the cost-options study.
- **Both panels state `service_amps=200` on their types, and must keep doing so.**
  `code.NEC_705_12_interconnection` reads the panel's own main first and falls back to the
  service size — drop the field and the ESS backfeed gets graded against 320 A on a 225 A
  bus, which silently loosens the 120% allowance at 0 FAIL.
- **No `LoadManagement` anywhere in this house, and none may be re-added without a
  listing.** The four retired groups (`LM-EV`, `LM-WELLNESS`, `LM-WH`, `LM-HP1-AUX`) were
  the only reason the demand ever fit 200 A. Under the 2026 NEC a controller that limits
  load in a service calculation must be a **power control system** — 130.2 requires the
  listing (UL 3141), 120.7 sets the setpoint at <= 80% of the monitored OCPD, 625.42(A)
  points EV supply equipment at the same Part II — and the engine now refuses a credit whose
  basis does not hold. The `hvac_interlock` credit is gone from the engine (owner, 2026-11-07,
  decision #120).
- **Backup shedding is NOT load management** and was never touched: it lives on
  `Circuit.backup_tier` plus the Shelly Pro 4PM relay and its contactors
  (`backup_component_rows`). The water heater needs no governor any more: the 120 V plug-in
  on `CKT-WH` has no element (1,440 VA), so `backup_va` is unused in this house.
- **The EVSE is the Grizzl-E Smart (2026-10-30)**, `APPL-G-EVSE`, local OCPP to Home
  Assistant; the Emporia (no local API) is superseded. No charger here is a PCS; if dynamic
  EV charging is ever to be credited the path is a UL 3141 PCS, not a different charger.
- The aux-heat **outdoor-thermostat lockout is still set** (elements enabled only below the
  -22 F compressor cut-out, so defrost runs unheated) — it is an HVAC control setting
  recorded on `CKT-HP1-AH`, no longer a credit.

## Kitchen: the IKEA SEKTION ladder

- **Fronts (owner, 2026-10-22):** AXSTAD matte white with BAGGANÄS black knobs on doors
  and 5 5/8-inch black pulls with washers on drawers. Configurations live in
  `plan/kitchen_front_types.py`; the shared dimensional catalog remains finish-neutral.
  Living bases are doors/shelves, the peninsula bases are three-drawer stacks, and
  the kitchen B18 is the trash/recycling pull-out (`SEKT-B18-WASTE`). Cold
  tops retain paired solid 15x20 doors; glass is deferred. Actual 3/4-inch fronts and
  hardware project beyond nominal frame/rail footprints. The custom garage retains
  its roll-up front. Other rooms keep their own fronts and hardware.

- **Current run specification:** `plan/kitchen_casework.py` and
  `notes/kitchen_stock_cabinet_details.md`. Stock frames govern the revised north/east
  runs, except the custom 24x24x40 garage lower. West deep custom uppers retain their scope.
- **North partition face x=297 3/8:** B12 + DW24 + sink B36 + B18, then existing NE
  carousel at x=387 3/8. No kitchen filler. Base centre x=351 3/8; the 32-inch single-bowl
  undermount sink/faucet centre on the fixed window at x=352. Reference exterior 32x19,
  bowl 30x17x10, placement envelope 32x22 including rear faucet space. Quartz opening
  follows the fixture; flange clips/template remain a fabrication check. Drain, disposer,
  sleeve and cleanout share x=352, y=416 7/8; downstream drain route stays fixed.
  Pantry shelves are 73 1/4: one 71 3/4 bay between two 3/4 ply uprights, a strut post mid-length.
- **North uppers:** W36 + 20 stacker, W36 bridge, W30 + 20 stacker. WN1 is the true
  26x26x30 diagonal corner at 73 1/2 AFF; WN2 is W12-30 between it and the hood.
  Shared polygon geometry keeps plan, collisions, viewer and GLB aligned. Light strips
  attach to actual undersides. Top brackets have backing on both corner walls.
- **Garage faces west**, offsets -180 resolve to -90. Custom lower at36 supports stock
  base frame 902.653.88 at76, top106, with independent wall restraint and no upper legs
  or counter. Its pull-out deploys over supported quartz. Verify the narrow ceiling lift space.
- **Pantry S2/S1:** y=271 3/8–295 3/8–319 3/8, meeting the garage. Stock deep
  24x24x15 tops at83 1/2 finish at98 1/2, with independent rail restraint and no rear bays.
- **Living east run (2026-10-20):** storage on the dining side only; south of the slat
  partition is open wall. North y=156 3/4–271 1/4, 24" stock SEKTION flush with S2, no
  fillers: 1/2 end panel, B24 (door hinged north), B36, B36, B18, then the 1/8 sealed joint
  to S2. One 25"-deep 1 1/4 white ash slab (`ash-counter-6q`, three-board glue-up), 1" proud
  of S2's front. Stools are 1 1/4 ash (`ash-stool-6q`): DINING-E flush with the slab, E1/E2
  the house standard 3/4 overhang and 1 horn. Total installed height 36 3/4. The dining table's
  east chair band laps the fronts ~5" (an expected advisory; owner's call).
- **The owner's oak is RED oak (2026-10-16):** the `oak-*` tags keep their names, with
  `species="red-oak"` and one finish (A/B bleach, Bona NordicSeal, waterborne topcoat).
  Nothing wet gets it: stools are 5/4 at 1", bought white oak by default, with
  `plan/window_stools.py` naming walnut (RM-M-BED), Corian (RM-M-BATH2; RM-S-PLANT's four in
  `plan/countertops.py`, off quartz for UV), locust
  (other wet rooms), ash (the living room), cherry (the suite), white oak (two circulation
  windows) and cedar (the sauna); the tub-end shelves are
  locust. A `Material.max_board_width_in` caps one species' boards (ash 11", locust 7").
  Supply against demand: `notes/wood_supply.md`.
- **Suite headboard finish (2026-10-20):** `WP-S-SUITE-HEADBOARD` is white painted
  1/4" MDF with bought S4S tulip poplar 1x3 battens and 1x4 top rail, 6'-0" overall,
  only on W-S-SN1/SN2. Gypsum and the staggered sound wall remain continuous beneath it;
  no extra STC credit. Existing base builds out over the MDF; no separate bottom rail.
  Purchased stock stays out of the owner mill order. See `notes/suite_headboard.md`.
- **Elm slat partition (2026-10-20):** `FURN-M-LIV-SLAT-FULL` is one floor-to-ceiling
  piece, 60 1/2" west from the gwb, centred y=12'-11 1/2" over the old
  deck line (now one LVP field). 22 American elm slats finish 1 x 2 1/2" from **6/4 rough** (2026-11-27), on a 2 3/4" pitch
  (1 3/4" clear gaps); top and bottom plates also finish 1 x 2 1/2". Slats are 103 11/16"
  long within the 105 11/16" overall height (1/4" under the 105.97" clear). Kiln-dried, rift sticks off the board edges,
  rip-rest-dress, ~25% overage to reject movers (`elm-slat-6q`); logs bucked 10'-0"–10'-6". Ceiling plate needs
  blocking between FS-S-EAST joists 144/160; floor plate fixes to the subfloor (the old
  movement joint is retired, #112). The LVP remains floating with its expansion gap around the plate.
- **Bar and projecting back panel:**73 1/2 long, end x=376 3/8, leaving25 to the
  pantry nominal front. The remaining25 of cabinet backs are painted and edge-banded.
  Stools x=315 1/8,339 5/8,364 1/8 at their previous y. Preserve Rev-A-Shelf 5374-24FL in PANTRY-S2.
- **Support height:** kitchen bases on 4" legs: 30 frame + 3/4 ply sub-top + 1/16 setting under
  3 cm quartz = 36 (K1, 2026-11-01). Quartz stands 1 5/8 past the frames (7/8 past the fronts);
  peninsula 40 5/8 deep. Frigidaire pair: 1" rear, 3/16" sides, 66 1/4" bay (PANTRYC 1/2" south); living ash is a 1 1/4 slab over a 1 1/4 subtop. Follow
  published frame/rail/front measurements for shop cuts, not nominal module depths.
- **Finish pieces and supports are detailed and priced.** Deleted custom east pantry tops,
  custom garage upper and kitchen filler must not re-enter quantities, nor the living
  room's 15"-deep bases and fillers (retired 2026-10-20).
  MAXIMERA is the kitchen drawer product; kitchen B12 and the living bases use doors and shelves.
- **East-wall receptacles:** living RC13/RC3 at 22/152, 16 AFF (wall space either side of
  the fireplace); counter RC15/RC16 at 179/258 1/8, 42 AFF. RC14/RC17 retired (2026-10-20):
  nothing goes on the brick. Garage KGF4/KMX1 at326/338 3/4;
  landing KGF3 at349 1/4. Recheck framing and coverage if those locations change.

- **The range backsplash is two uncut titanium sheets** (`WP-M-KIT-BACKSPLASH`,
  `plan/kitchen_casework.py`), 1000 x 1000 mm centred on the range, 36"-75 3/8" AFF, top
  behind the hood. Its `offset` is wall-local (36 15/16" = the 36" counter). Keep the hood's
  power box at >= 77" AFF, above the sheet. 3 sheets spare.

## Gardens

- **Plants are illustrative and never priced**; they count in the takeoff's `planting` table
  and every row lands in `unpriced` on purpose. Catalog: `plan/plant_types.py` (NOT editable,
  with the foliage colours). Only concrete, Class 5, basin media/stone and the leader
  extensions price.
- **3D models are procedural per `form`** (`resolve/plant_models.py`), three seeded variants
  per type, coloured by the type's foliage/bloom/stem/fruit materials: a form or type swap
  changes the model. Basin beds stand on the basin's own slope (`rain_garden.surface_z_m`).
- **Two rain gardens, `RG-W-BASIN` and `RG-E-BASIN`, mirrored about the lot's centre line
  x=18'** (owner, 2026-09-23: keep them symmetric, near the side lot lines). One factory,
  `_basin` in `params/landscape_gardens.py`: x -6'..-1' and 37'..42', y 47'..82', 12"
  ponding at 2:1, 12" media over 6" stone, each fed by its side's garage and house leader
  through buried 4" PVC (`Downspout.discharge_ref` + `extension`, one `_discharge` in
  `params/roof_trim.py`), overflowing north to daylight. Each carries 1,111 sf and holds
  100.3 cf against 92.6 cf — **any roof added to a leader grows its basin first**.
  `RF-BW-CANOPY`'s trough names BOTH garage leaders (`EaveGutter.downspout_ref` takes a
  tuple), so neither canopy half is uncounted. The sump's pumped water into the west basin is
  an owner-accepted UNKNOWN, not in the design volume. The floor is 1' wide at 12" and carries
  one planted row. The lot-line (1') and garage (6.5') setbacks are owner-accepted advisory
  UNKNOWNs on both; drawdown (0.25 in/hr needed) is UNKNOWN until a soil test authors
  `infiltration_in_per_hr`. `notes/rain_garden_sizing.md`.
- **`TR-SG-LEADER-SE` discharges EAST, never onto the terrace** (owner, 2026-09-23). The
  terrace bed is `W-SG-E2`'s drained fill and its surface is the court's rim, so balcony
  water there reaches the court soakaway (27 cf of margin against ~160 cf of balcony melt).
  The leader drops 1" over `TR-SG-RUNNEL`, a dark 4"x3" U-channel seated on the AB capstones
  of `W-RG-EAST-BALCONY`, turning 1'-6" south on `W-RG-EAST` to a 12" scupper (its last support)
  that lands ~1.8' off the toe on `FURN-SG-SPLASH-PAD`, a river-rock pad that spreads it onto
  lawn (AB Table 2.1's "extra precautions"; `structural.srw_gravity_chart` grades the landing,
  note `raised_garden_srw.md` §10): `discharge_ref="daylight"`.
  The pad stays 2'-6" off `SL-SG-STAIRPAD` (St Paul DSI: no icy walkway). Nothing grades
  the runnel itself — `test_drainage_elements.py` pins it and the pad. A rain barrel was
  deferred; a diverter can go on the leader later.
- **Sidewalk** (`params/landscape_walk.py`): four `SIDEWALK_FRC_CLASS5` slabs, 92" full
  section in front of the garage (leg A), 64" one-sided down the garage's east side (leg B,
  since 2026-09-23 — its outer 28" is where `RG-E-BASIN` mirrors the west basin) and the
  house's (leg D; the side patio is retired into it), 18 sonotube pockets as `FloorOpening(purpose=PLANTING)` — 4'-0" o.c. **centred in each
  leg**, on the section's own pocket line, always 12" clear of a slab edge. **Leg A is
  anchored to the L instead: its first station IS leg B's pocket column** and the next is
  the section's 52" row pitch west, tangent to B's 36" walk, so leg B's walk arrives under
  36.0" of open concrete. Centred at 4'-0" it dropped a void in that turn. **No pocket
  sits at a leader's foot and neither east leader can have one**: `TR-RF-LEADER-E` stands
  over leg D's 36" walking band, where a 16" void leaves 1.6" of concrete at the edge.
  **`TR-G-LEADER-E` goosenecks to the garage north wall** (`Downspout.outlet`, 2026-09-23):
  its drop is 2" off the cladding by the NE corner, out of the A-to-B turn, and `FO-WK-A01`
  beside it is struck (`landscape_walk.DROPPED`; the species cycle is rotated so no other
  pocket changes). Both east leaders' risers pass through the walk (D and A) to their extensions — a cast-in
  sleeve each, which no element models. Slabs are FLAT at -2'-9"; the
  fall is on the `walk *` impervious surfaces, merged into the site by `plan/manifest.py`
  — never hand-copy them into `plan/site.py`. Leg C runs under the canopy to
  `ST-BW-ENTRY`'s foot (the pavers are retired), notched round `PT-BW-RE`/`-RNE`, and the
  flight springs from its -2'-9" top: 6.6" risers, not 6.8".
  `notes/sidewalk_layout.md`.
- **Driveway `SL-DW-DRIVE`** (`params/driveway.py`, 2026-09-23): `DRIVEWAY_FRC_CLASS5`, 4"
  fibre-only concrete on 8" Class 5, no foam. 16' at the door (x 10'..26'), a 1:3 taper to the
  12' ordinance width 6' out, to the lot line: 218 SF, 2.70 cy. It starts 1" off `SL-G-FLOOR`'s door
  edge; that gap IS the K8 joint (1" 40 psi XPS + PU sealant), deliberately not an
  `IsolationBoard`, which would open a `thermal_break_transfer` item. Flat at -2'-11"; the 2.18%
  fall is on its impervious surface. Walk A is notched 1/2" off the taper and stands
  1"-1 3/4" proud of it, accepted (`notes/sidewalk_layout.md` §2a). Its uid was minted by
  `typehaus.model.ids.new_uid()`, because fmt never visits `params/`. **Flatwork draws on
  C-101 only**: floor plans skip `role="flatwork"` slabs and their pockets, or the drive would
  drop A-101 to 3/16". The on-lot drive is priced as a slab; the
  `concrete-driveway-apron-and-walks` allowance is the off-lot ROW apron alone.
- **Bluestem grid `PB-S-GRID`** south of `W-RG-BLOCK`, 1' inside the W/E/rear lot lines,
  has 256 cells at 18" with 29 accents on the `(i + 3j) mod 9` lattice. The basin slope
  and floor beds use 15" spacing. See `notes/grid_garden.md` for the landscape choice.
- **The raised-garden terrace is filled and planted** (owner, 2026-09-23): `PB-TER-S`/`-W`/`-E`
  in `params/raised_garden.py`, three strips tiling the U from the apron's inner block face to
  the court walls' dimpleboard face. `PlantingBed.soil_depth`/`fill_depth` build it: 12" of
  topsoil (6.47 cy, `planting_soil`, priced) over fill to the -3'-4" yard (15.09 cy,
  `planting_fill`, $0 — in the earthwork allowance), flush with the 0'-0" wall top. One row of
  staked 'Celebrity' tomatoes, 3'-0" apart (18 plants; `form="vegetable"`, fruit on the outside
  of the foliage so it reads). **Nothing woody, ever**: roots off the
  dimpleboard and block, and no free body carries a tree's surcharge. A bed is not a walking
  surface, so the no-guard argument stands.
- **Espaliers**: four dwarf apples in `plan/landscape.py` (editable), two on each of
  `TRL-W-S`/`-N` (13' runs) at x=-5', mirrored round the power service at y=18'. `site.utility_clearance` grades every post,
  tree hole and basin against the 24" locate tolerance. The silt fence's side legs run on
  the lot lines (x=-7'/43'), clear of the trellis and the Type A cut's lip. `notes/espalier_trellis.md`.
