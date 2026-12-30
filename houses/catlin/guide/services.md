# Water, electrical, kitchen and gardens

House facts that must stay true. Reasons and rejected options: `DESIGN-LOG.md`, same section titles.
Live numbers: `haus check houses/catlin --only all`.

## Solar and battery (variant `solar-battery`; none as drawn)

**As drawn there is no PV, inverter or battery**, only the rough-in: capped raceways for all
of them and V2H, the capped attic box `ED-A-PV-JB`, the held floor space (`CZ-B-HELD-INV`, `-BATT`)
and `ED-B-BACKUP-PANEL` as an ordinary subpanel on `CKT-BACKUP-FEEDER` (50 A, spliced in
`ED-B-INV-PB`; `notes/backup_power.md` §0). The gate is `params/energy.py`; editable files state the
house as drawn and `plan/energy.py` adds or replaces for the variant. Check both.

- The battery's fire board is built either way: 5/8" Type X on both faces of `W-B-STR` and the whole
  workshop ceiling. Seal what crosses that wall. **No closet round the battery**: the maker wants
  79.6 m³ of room for its gas (`notes/backup_power.md` §3).
- `FX-B-UTIL-SINK` (SE of the ERV, ASSE 1011 vacuum breaker on the hose) takes the ERV pan and drain
  tee, the WH and HP1 condensate.

In the variant:

- `advisory.ess_*` run because `preferences.toml` states `[standards] energy_storage`; 2018 IRC R327 has
  no kWh cap or detection rule, so those grade advisory.
- EG4 12kPV. The battery hangs on `W-B-N3` in the open NE corner, its smoke, heat and temperature heads
  on the ceiling above, `ED-B-ESS-LT` on the workshop's switches.
- **Backup:** `CKT-SUMP` rides ALWAYS_ON. `CKT-LT-BACKUP` is the kitchen tape, the basement stair night light and every alarm.
  `BackupTier.SURPLUS` (`CKT-HP2`, `CKT-WH`) runs on battery only on solar surplus, switched by HA.
  Everything connected is 7,179 VA of the inverter's 8,000, 3,624 of 4,000 on the fuller leg: recheck both
  before adding a load or moving a slot. A larger HP2 outdoor unit does not fit. `Circuit.start_va`
  sets a surge (else 3x). `notes/backup_power.md` §6.

## Electrical

- `BoxRow.use`: wall lights on concrete take RACO 192 + flat 753. KRF1/KFZ1 are recessed DVFR1W behind
  the fridge pair; `FURN-B-PLAY-TV` stands 3½" off its wall. `electrical.canopy_covers_box` grades
  `LuminaireType.canopy`.

## Washlet circuits and water closets

`plan/circuits.py` is the panel schedule (not editable); devices point at circuits, `electrical.circuit_refs`
reconciles.

- **Both main-floor WCs are bidets on two circuits that must never be ganged.** `FX-M-BATH1-WC` is a TOTO
  wall-hung on a DuoFit carrier (**the carrier brand is the bidet decision**: only TOTO's carries the
  concealed WASHLET+ supply); `FX-M-BATH2-WC` is a Carlyle II `AT40`. `CKT-WASHLET-BATH1`/`-BATH2`, one
  outlet each, GFCI at the **device**, no AFCI (2026 210.12(B) omits bathrooms), `load_va=1271` (nameplate;
  revisit if anything with a real duty cycle joins).
- **Both boxes are in one stud bay of `W-M-HS1`** (x 8⅛"..15"), back to back, no second candidate.
  **Confirm it is free of MEP before adding anything** (x 4"..22", y 258"..278").
- An S5 heats from cold: **no WC takes a hot run**. The heated seat is off by owner's choice.

## Water supply

- **PEX-A, except copper at `EQ-B-WH`'s taps** (owner): `PR-B-HW-TRUNK`, `PR-B-CW-WH`, `PR-B-CW-BATH`.
  UPC 604.13 keeps PEX out of the first 18" at the heater (`mep.pex_water_heater_clearance`). A PEX turn
  off a stock elbow is a 6xOD bend (`library/fittings.TUBE_BEND_RULES`); a short jog wants a plumb step.
- **Hot side is a header**: `PR-B-HW-TRUNK` (1" copper) ends at `EQ-B-HW-HEADER` (Uponor LF2821050) on
  `W-B-HALL-W`; eight 1/2" PEX branches, uninsulated (`plan/mep_supply_header.py`,
  `notes/water_service.md` §6). `-SBATH`/`-SUITE` stay 3/4" and tee ahead of it. A branch starting on an
  outlet takes that port; `mep.water_manifold_ports` allows one run each;
  `haus route --manifold EQ-B-HW-HEADER` re-lays all eight.
- **Stops per UPC 606.5** (`mep.fixture_control_valve`, `notes/supply_isolation_basis.md`): a stop with no
  tee before it at every lav, sink and appliance supply; WC stops are the owner's.
- **Heater: 120 V PROPH80 T0 RH120-MSO** (Rheem RH-PIHP-SC-SO), in the hall niche un-ducted, rotation -45:
  side exhaust blows into the lobe, never at `W-B-BA-E`; nothing below 80 3/16" over the tank. Both risers
  inside `W-B-BA-E`; shutoff and expansion tank on the cold's low leg. Cond and TPR run to
  air gaps over `FX-B-UTIL-SINK`. Tank 132 F, mixing valve 120 F. Cord
  to `ED-B-WH-RC` (`CKT-WH`, AFCI + GFCI). No plinth or pan.
- **`PR-G-SERVICE-CW`** is the lateral (1¼" PEX, 6' bury, x=11'-4"). **The hydrant is a branch of the
  trunk** (owner): `PR-G-HYDRANT-CW` tees off the riser above `PA-B-MAIN-SHUTOFF`. Street main, curb stop
  and meter are SPRWS's. **Thermal expansion is unresolved** (§4).

## Electrical service

- **Class 320 service**: one Class 320 HDLB meter-main `ED-M-METER` (320 A continuous, two 200 A mains
  outdoors, 2026 NEC 230.70(A)).
- Feeder 1 `ED-B-PANEL` (QO154L225PG, 225 A bus, main lugs off a 200 A meter breaker), feeder 2 `ED-B-PANEL-2` (200 A), south of
  `ED-B-BACKUP-PANEL`. **Nothing grades device-on-device overlap or NEC 110.26 working space**
  (`plan/mep_electrical.py`). Feeder 2 carries `CKT-SPA`, `-SAUNA`, `-WORKSHOP-240`, `CKT-GAR-FEEDER`
  (90 A #2 Cu to `ED-G-PANEL`: EV, heater, bays, lights; `plan/circuits_garage.py`).
  `electrical.panel_feeder_load` and `service_load` grade demand.
- `CKT-RANGE` 40 A / 11,900 VA (LG nameplate). `CKT-KETTLE` 3,000 VA is a typical value: replace with
  the purchased unit's.
- **Both panel types keep `service_amps=200`**, else `code.NEC_705_12_interconnection` grades backfeed
  against 320 A on a 225 A bus.
- **No `LoadManagement`**: under the 2026 NEC a load-limiting controller must be a listed PCS (UL 3141);
  the engine refuses unbacked credit. None may be re-added without a listing.
- Backup shedding (variant) is not load management (`Circuit.backup_tier`, Shelly Pro 4PM + contactors).
- **EVSE: Grizzl-E Smart**, local OCPP to Home Assistant. Dynamic charging credit would need a UL 3141
  PCS.
- The aux-heat outdoor lockout (elements only below the compressor cut-out) is set on `CKT-HP1-AH`.

## Kitchen: the IKEA SEKTION ladder

`plan/kitchen_casework.py`, `plan/kitchen_front_types.py`, `notes/kitchen_stock_cabinet_details.md`.

- Fronts (owner): AXSTAD matte white, BAGGANÄS black knobs, 5⅝" black drawer pulls. Living bases
  doors/shelves; peninsula three-drawer stacks; kitchen B18 is `SEKT-B18-WASTE`. Cold tops paired 15x20
  doors (glass deferred). Garage custom roll-up.
- **North partition:** B12 + DW24 + sink B36 + B18 to the NE carousel, **no kitchen filler**. The 32" undermount
  centres on the fixed window at x=352; drain, disposer, sleeve and cleanout share x=352. The quartz
  follows the fixture; template clips at fabrication.
- North uppers: W36 + stacker, W36 bridge, W30 + stacker, WN1 26x26x30 corner at 73½", WN2 W12-30.
  Top brackets need backing on both corner walls.
- Garage faces west; its custom lower sits at 36 with a stock base frame at 76 (top 106) and independent
  restraint. Verify the ceiling lift space.
- Pantry S2/S1 (y 271⅜..319⅜) with 24x24x15 tops finishing 98½".
- **Living east run** (dining side only): 24" SEKTION y 156¾"..271¼", 1¼" white ash slab, ash stools
  (DINING-E flush). The dining table's chair band laps fronts ~5" (accepted advisory, owner).
- **Oak is red oak** (tags keep names). The second floor and stair landings are store-bought strip
  (`oak-floor-bought`), the attic study owner-milled (`oak-floor-custom`), in one finish. Nothing wet gets it; stool species in `plan/window_stools.py`
  and `plan/countertops.py`; `Material.max_board_width_in` caps species widths
  (`notes/wood_supply.md`).
- Headboard `WP-S-SUITE-HEADBOARD`: painted MDF with poplar battens on `W-S-SN1`/`SN2`; no STC credit;
  purchased stock stays off the mill order (`notes/suite_headboard.md`).
- Slat partition `FURN-M-LIV-SLAT-FULL`: 22 elm slats from 6/4 rough, plates likewise; ceiling plate
  needs blocking between FS-S-EAST joists 144/160; floor plate fixes to subfloor, LVP floats around it.
- Bar and back panel: 73½" to x=376⅜; 25" of cabinet backs painted. Preserve Rev-A-Shelf 5374-24FL in
  PANTRY-S2.
- **Heights:** kitchen base 4" legs + 30 frame + 3/4 sub-top to 36" under 3 cm quartz; peninsula 40⅝"
  deep; fridge bay 66¼". Cut shop parts to published frame/rail/front sizes, not nominal depths.
- **Deleted items must not re-enter quantities**: custom pantry tops, garage upper, kitchen filler, 15"
  living bases.
- East-wall receptacles: RC13/RC3 at 22/152 (16" AFF), RC15/RC16 at 179/258⅛ (42"); **nothing on the
  fireplace brick**. Garage KGF4/KMX1 326/338¾, landing KGF3 349¼. Recheck if moved.
- Range backsplash: two uncut 1000x1000 titanium sheets (`WP-M-KIT-BACKSPLASH`), 36"..75⅜". **Keep the
  hood power box >= 77" AFF** (`ED-M-LIVING-KHOOD`, on `CKT-RANGE-HOOD`, a 422.16(B)(4) individual circuit).

## Gardens

- **Plants are illustrative, never priced** (`plan/plant_types.py`, not editable).
- 3D plants are procedural per `form`, three seeded variants (`resolve/plant_models.py`).
- **Two rain gardens mirrored about x=18'** (owner: keep them symmetric, near the side lot lines):
  `RG-W-BASIN`, `RG-E-BASIN` (`params/landscape_gardens.py` `_basin`), 12" ponding, 12" media over 6"
  stone, fed by leaders through buried 4" PVC, overflow north to daylight. **Any roof added to a leader
  grows its basin first.** `RF-BW-CANOPY`'s trough names both garage leaders. Sump water into the west
  basin is an accepted UNKNOWN; setbacks accepted UNKNOWN; drawdown needs a soil test
  (`notes/rain_garden_sizing.md`).
- **`TR-SG-LEADER-SE` discharges east, never onto the terrace** (owner; balcony water there goes to the
  court soakaway). It runs in a U-channel over `W-RG-EAST-BALCONY` capstones to a scupper over a splash
  pad 2'-6" off `SL-SG-STAIRPAD` (no icy walk). Pinned by `test_drainage_elements.py`
  (`notes/raised_garden_srw.md` §10).
- **Sidewalk** (`params/landscape_walk.py`): `SIDEWALK_FRC_CLASS5`, 92" front of garage (leg A), 64"
  down garage and house east (B, D), 18 sonotube pockets 4' o.c., 12" clear of edges. **Leg A is anchored
  to leg B's pocket column** (not centred). No pocket at a leader's foot; `TR-G-LEADER-E` goosenecks to
  the north wall. Slabs flat at -2'-9"; fall is on `walk *` impervious surfaces merged by
  `plan/manifest.py` (never hand-copy into `plan/site.py`). `notes/sidewalk_layout.md`.
- **Driveway `SL-DW-DRIVE`** (`params/driveway.py`): 4" fibre concrete on 8" Class 5, no foam; 16' at the
  door tapering 1:3 to 12'. 1" XPS + sealant joint at `SL-G-FLOOR` (not an `IsolationBoard`). uid minted
  by `typehaus.model.ids.new_uid()` since fmt skips `params/`. **Flatwork draws on C-101 only.** The
  on-lot drive is priced as slab; the apron allowance is off-lot only.
- Bluestem grid `PB-S-GRID`, 256 cells at 18" (`notes/grid_garden.md`); basin beds 15".
- **Raised-garden terrace** `PB-TER-S`/`-W`/`-E`: 12" topsoil over fill, flush with the wall top, tomatoes
  (owner). **Nothing woody, ever** (roots and surcharge). A bed is not a walking surface.
- **Espaliers**: two dwarf apples each on `TRL-W-S`/`-N` at x=-5' round the power service
  (`site.utility_clearance`, `notes/espalier_trellis.md`).
