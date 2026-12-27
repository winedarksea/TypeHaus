# Ease-of-repair and maintenance review — 2026-11-28

*Snapshot. Since 2026-12-21 `RM-B-FURNACE` is `RM-B-WORKSHOP`'s north half and the HPWH stands in a
niche of the stair hall.*

Scope: what will be hard to service, isolate, or replace once the house is closed in, and what
cheap change now avoids that. Construction sequence and cleaning are separate reviews
(`review_ease_of_cleaning_2026-11.md` covers gutter guards, outer glass, and dust ledges; those
are not repeated here). Basis: `haus check --only all` (4558 PASS, 0 FAIL, 174 UNKNOWN), `haus
takeoff`, the plan source, and the notes cited. Owner rules applied: practical first, fewest
distinct SKUs, retail parts, local-only HA, exposed pipe OK in the mech room and workshop, the
Bask area fixed.

Tags: **R-n** do now · **C-n** consider · **X-n** rejected.

## 1. What already works (keep it)

- **Service access the engine grades, all PASS.** `mep.attic_appliance_access` (EQ-S-HP1-AH:
  17.9 ft route against 20 ft, 22" passage, 30x30 service square, `notes/attic_appliance_access.md`),
  `electrical.led_gear_access` (30 drivers and controllers, none behind a finish),
  `electrical.panel_working_space` (13, including ED-G-PANEL), `mep.drain_cleanouts` (24),
  `mep.equipment_port_service` (23), `electrical.hvac_service_receptacle` (11),
  `mep.main_shutoff`, `code.R807_1_attic_access`, `code.R324_rooftop_pv_access`.
- **The ERV is out in the open.** EQ-B-ERV is exposed in RM-B-FURNACE with Broan's 13" door
  clearance, washable filters, a plug cord (ED-B-ERV-RC), and drains that run visibly to
  FX-B-UTIL-SINK. The west-wall intake hood (EQ-M-ERV-HOOD-OA, since 2026-11-27) sits about 4'-1"
  over grade, so you can clean it standing.
- **The plant-room damper was placed to be serviced.** The 4" spring-return damper is on
  DU-M-ERV-R-PLANT's start collar in RM-M-MECH, not in the humid liner
  (`notes/air_distribution_products.md` §dampers).
- **The AH trap is serviceable.** PROD-HP1-PRIMARY-TRAP has a union, a capped cleanout, and an
  open vent. The SS3 float (`float_switch_ref`) shuts off EQ-M-HP1-OD, so a blocked concealed
  PR-A-COND-HP1 stops the system instead of flooding the floor below.
- **Fixture stops everywhere they matter.** There are 45 SHUTOFF accessories, angle stops at
  every lav, sink, WC and appliance, and riser-head pairs for BATH1, SUITEBATH and STUBATH
  (`notes/supply_isolation_basis.md` §4). The HPWH has its own cold stop and expansion tank
  (PA-B-WH-STOP-CW, PA-B-WH-XTANK), so you can change the anode without closing the main.
- **The can tree is lean.** All 77 cans use one housing (Nora NSIC-401QAT), three trims, and
  E26 PAR20 lamps from a retail shelf. Every other replaceable-lamp type uses E26, GU10, E12 or
  G13.
- **The sump survives an outage and announces a trip.** CKT-SUMP is ALWAYS_ON on the backup
  panel, ED-B-SUMP-RC is an audible-alarm GFCI, and the pit is in RM-B-FURNACE.
- **Retail-replaceable choices are already made.** The Eclisse pocket track removes without
  opening the wall. The garage heater, fireplace, ERV and washlets are cord-and-plug. The lamps
  use E26 SOLHETTA bulbs. The exterior deadbolts are keyed alike.

## 2. Do now (cheap, inside current decisions)

### 2.1 Plumbing isolation and access

**R-1. Give the three unstopped valve bodies their own isolation.** These fixtures have no stop
and can only be isolated at PA-B-MAIN-SHUTOFF:
- FX-M-BATH2-SH (PR-B-BATH2-SH-CW/-HW, `plan/mep_supply_branches.py`).
- FX-M-BATH2-TUB + FX-M-BATH2-FILLER (PR-B-FILLER-CW/-HW).
- FX-B-BATH-SH (PR-B-CW-SAUNA/-HW-SAUNA, `plan/mep_supply.py`).

This breaks the isolation note's own rule (§4 kept riser-head pairs only "where they are the
only isolation for a shower or tub"). BATH2 and RM-B-BATH were never given the same treatment.

The fix uses no new SKU family (*done 2026-12-26: UNWS bodies, and the filler's stop pair*):
- Order the Delta MultiChoice body as **R10000-UNWS (integral screwdriver stops)** instead of
  R10000-UNBX, for every shower. It is the same body and accepts the same T17T and T14459 trims.
  The stops are reached through the trim opening. Verify trim compatibility at order.
- For the 4794 filler, add a pair of 1/2" PEX quarter-turn stops inside the tub-deck foot bay,
  reached through FURN-M-BATH2-TUBDK-AP (in the closet wall since 2026-12-26).

What it addresses: a cartridge change, a T17T thermostatic rebuild (every 5 to 10 years on hard
water), or a dripping spout currently drains the whole house. Cost: about $15 a valve.

**R-2. Model and fit the cleanout and test access the comments already promise.**
- CO-M-SH2-HEAD (`plan/mep_cleanouts.py`) says its cap is "behind a panel in RM-M-CLOSET's
  face". No such panel exists. Add one: the same FT-ACCESS-PANEL-1429 as BATH1, or a stainless
  cleanout cover plate.
- CO-B-WC2-HEAD is `access="ceiling"` in a gypsum ceiling, with no ceiling access door.
- Use one access-door SKU for all of these. Also specify a single stainless screw-cover plate
  for the wall cleanouts (CO-M-BATH1, CO-M-SUITE).

The takeoff bills caps and extensions but no cover or door, so these are unpriced today.

**R-3. Put a union and a ball valve on PR-B-SUMP-DISCH above the radon lid.** Do this when the
pump goes in. Without them, replacing the pump (a submersible lasts about 7 to 10 years) means
cutting the riser and draining the column back into the pit. A union also lets the sealed lid
lift off without disturbing the seal. Cost: about $25.
*Done 2026-12-26: `PA-B-SUMP-UNION` 12" and `PA-B-SUMP-VALVE` 20" over the floor (`plan/mep_drainage.py`).*

**R-4. Add a cleanout at each leader-to-buried transition.** TR-RF-LEADER-E and -W drop into
buried 4" PVC through cast sleeves that are not modelled. PR-B-SUMP-DISCH wyes into the W
extension, and that line freezes at 6-10" (`plan/mep_drainage.py` SM-B-RADON comment). An
above-grade capped wye on each riser lets you rod the buried run or clear ice without digging.
Cost: about $20 each.
*Done 2026-12-26: `CO-M-LEADER-W` and `-E` (`plan/mep_cleanouts.py`), capped 24-30" over grade.*

### 2.2 HVAC

**R-5. Add static-pressure test ports across the System 1 filter.** The change-out rule is "0.27
in. drop, read on a manometer" (`notes/air_distribution_products.md`), but there is nowhere to
read it. Drill two capped 3/8" ports, one each side of the REG-T-HP-RET filter box, reachable
through the hinged grille. Cost: under $5. A later option is to feed them to a local
differential sensor in HA (C-6).

**R-6. Put the maintenance register below (§5) in the owner's manual and on a card at
RM-B-FURNACE.** No consolidated maintenance schedule exists anywhere in `notes/`. Intervals and
filter sizes are scattered across six notes, and one of them was stale until today.

**R-7. Label the two "leave empty" and "pinned" settings at the equipment.**
- EQ-S-HP1-AH's optional internal 16x20 filter slot must stay empty, or the static budget is
  wrong (`notes/air_distribution_products.md`). A future tech will populate it by reflex.
- The locked balancing dampers (REG-A-HP-EAST-RET 35 cfm, DU-S-ERV-HP-FEED 115 cfm) need a
  tag stating the setting.

Cost: a label each.

### 2.3 Electrical and lighting

**R-8. Settle whether the HLG-100H-24A is Class 2, then fix the records.**
`ED-T-LT-PSU-96-WE`'s own record (`plan/lighting_types.py`) says "the sheet states no Class 2"
(UL 8750, isolated). Elsewhere the house calls it the "Class 2 driver":
- `plan/lighting_living.py:55`, `plan/lighting_main.py:49`, `plan/lighting_garage.py:171/216`.
- The catlin `CLAUDE.md` lighting conventions ("every tape segment is on a Class 2 driver").
- `notes/smart_home.md`.

This matters for repair. A Class 2 secondary is low-voltage wiring the owner can splice and
re-run, including the 30 ft 14 AWG lounge cove lead in the cavity above the study board
(`notes/led_construction.md`). A non-Class-2 secondary needs Chapter 3 wiring methods and
accessible splices. Read the current Mean Well sheet and the UL card. If it is not Class 2,
consider the Class 2 HLG-variant or a Class 2-listed 96 W driver. 13 units are affected.
*Half answered 2026-12-25: Mean Well HLG-100H-SPEC 2026-07-24 p.1 lists "Class 2 power unit"
but shows a UL Recognized mark, not Listed.*
*Done 2026-12-26: all 13 are now the Lotus SMT-024-096VTHV2, cULus Listed Class 2.*

**R-9. Buy spares at purchase, same lot.** About 45 fixtures are integrated LED (no lamp to
change); for those, the whole fixture is the spare, and the colour bin drifts between lots.
Buy one spare each of:
- H (WAC Roland, 13 placed), J/J1 (WAC Sprig, 9), K (Bantam, 4).
- Each driver SKU: Lotus SMT-024-096VTHV2, Diode OMNIDRIVE X 60 -J, IKEA TRADFRI 30 W.
- The tape controller: GL-C-208M.
- The pendant M's captive driver, which the record already says to budget
  (`plan/lighting_types_decor.py`).

That is about 8 parts and roughly $600, against a mismatched fixture in a row later. The
TRADFRI is the urgent one: IKEA's successor (DUBBELKISEL) has no US listing
(`notes/smart_home.md`).

**R-10. Print the panel directory from `plan/circuits*.py` and post it inside each of the five
doors**, with a water-valve map in RM-B-FURNACE. The schedule is already data. NEC 408.4
requires the directory anyway, and the derived labels (E-605) cover only the NEC placards.

**R-11. Make the DITRA-HEAT mats survivable** (FH-M-BATH2, FH-S-BATH1).
- Record the cable resistance three times: out of the box, after embedding, and after tile.
  Schluter's warranty requires this. Keep the card in the panel.
- Embed a second floor sensor beside the first and run both leads to the stat box. A dead
  sensor is the common failure, and a buried one cannot be replaced.
- Photograph the cable layout before thinset.

A failed cable or sensor otherwise means lifting tile. Cost: about $30 for the sensor.

### 2.4 Envelope

**R-12. Install permanent roof anchors while RF-HOUSE is open.** No roof-access provision exists
in `notes/` or `CLAUDE.md` (no anchor, no ladder point, no tie-off). Yet the roof carries PV,
the CN-BW-SNOW-E-1 snow rail, the box gutters, and the VR-M-STACK vent. Use non-penetrating
clamp-on anchors listed for the Image II seam, at the ridge, one per plane. Mark a ladder
set-out at each gable. These serve PV module swaps, gutter splice re-sealing and snow-rail
checks. Cost: about $150-300 per anchor, against a scaffold or lift for every visit.

**R-13. Record every window's IGU make-up and hardware brand on its schedule row.** Drutex comes
through one Chicago dealer with a 10-14 week lead (`notes/window_and_door_procurement.md`). With
the glass build recorded (layers, spacer, gas, laminate), a local glass shop can remake a broken
IGU in days. Require both tilt-turn makers (Drutex, Max Light) to quote the **same** hardware
brand (Roto, Siegenia, Winkhaus or Maco are all already allowed), so one parts source and one
adjustment key serve every sash. Buy one spare gasket coil per profile.

**R-14. Specify 64032XX before ordering, and keep two cartridges.**
`advisory.eave_rib_sealing_spec` is UNKNOWN on chemistry, cartridge, depth and bead. Rib-end
and hem sealant is the first thing on this roof to need renewal, and
`notes/roof_eave_rib_end_sealing.md` lists no repair method. Record the chemistry so a re-seal
in year 15-20 uses a compatible product.

### 2.5 Spares and lot records

**R-15. Keep spares and lot numbers in one place.** In `notes/interior_selections.md` or the
owner's manual, list the spare kept for each:
- PT-1..PT-4: one gallon each, formula recorded. The paint note excludes gallons.
- Lifeproof Limestone: one case beyond the 10.8 sf overage. Jume Onyx: offcuts plus a case. Its
  16 print faces make a lone replacement tile a lottery.
- MAPEI 5014: one bag.
- Karndean AKP-RL38: one box per room, lot number recorded.
- Trex Tide Pool: two boards, same lot.
- Corian Glacier White and quartz offcuts, for seam repair.
- Linen White 24 ga: one 10 ft flat plus a touch-up pen. Trim colour codes are still "XX" in
  `notes/metal_trim_kit.md`.
- Cladding screws: one box of the #10-12 x 1-1/2" stainless with EPDM washer, for the year
  30-40 washer campaign that `CLAUDE.md` already expects.
- MDO: one sheet. `notes/entry_screen_mdo.md` buys exactly one.

## 3. Consider (real tradeoffs; owner's call)

**C-1. A cold manifold or valved hot header at the water heater** (*2026-12-21: `RM-B-WH-ALCOVE` is gone; the header hangs on the workshop face of `W-B-HALL-W`*)**.** EQ-B-HW-HEADER (Uponor, 8
outlets) has no valves, and the cold trunk tees sit above the 5/8" basement ceiling, so a burst
branch closes the house. Uponor sells the same header with valved outlets for about $60 more.
This conflicts with the owner's 2026-11-10 "keep fixture stops, no manifold" (W5). Valved outlets
on the existing header add no fixtures, but R-1 covers the worst cases more cheaply.

**C-2. A motorized actuator on PA-B-MAIN-SHUTOFF, driven by the 16 SNZB-05P sensors.** It clamps
onto the existing ball valve, is local over Zigbee or Z-Wave, and needs no plumbing change.
Today a leak only alerts (`notes/leak_detectors.md`), and the main is reached through D-B-CLOSET
under a landing. Tradeoff: about $150, one more battery or plug device, and a false close leaves
the house dry.

**C-3. A ceiling access door under the suite tub's waste and overflow.** The owner deleted
FURN-S-SUITEBATH-AP on 2026-11-28 (option R): the trap is "reached from RM-M-STUDY-CLOSET's
ceiling" (`notes/suite_tub_placement_options.md`). Without a door, that means cutting gypsum
under the hung lounge drivers. A flush 12x12 or 14x14 door (the R-2 SKU) on the trap point keeps
the decision and avoids a patch.
**Changed 2026-12-26:** the tub moved, so its trap is over RM-M-LAUNDRY at (11'-1 1/2", 20'-5").

**C-4. Retire the Z-Wave stick.** One device uses it: the ZEN32 scene keypad
(ED-M-LIVING-KEYPAD). A Zigbee or Matter scene keypad would let HA drop a protocol and a radio
from the host (`notes/smart_home.md`). Tradeoff: the ZEN32 is a good, local device, and the
radio already exists.

**C-5. One tape controller SKU.** *Done 2026-12-26 (owner): all twelve are the GL-C-208M,
six bare indoors (`ED-T-LT-CTRL-MATTER-IN`), six boxed in the garage. The second ZBT-2
stays for the 16 leak sensors.*

**C-6. A filter-loading sensor for System 1.** A cheap differential-pressure sensor on the R-5
ports, read by ESPHome or HA, would turn the manometer rule into an alert. The Broan's
VIRTUO display already covers the ERV.

**C-7. A capped flush tee where the head condensate hoses join.** This is PR-M-COND-HEADS /
PR-B-COND in the basement. PR-M-COND-HP3 and PR-B-COND-HP2-GYM run concealed through W-M-N2,
W-M-C5 and the sauna stud cores (`plan/mep_condensate.py`). A wet-vac or flush point at the
basement end clears algae without opening a wall. The heads drip visibly when blocked, so this
is a convenience, not a necessity.

**C-8. Fewer receptacle SKUs.** There are 15 GFCI and receptacle products
(`plan/device_types.py`). 20 A-rated devices are legal on 15 A circuits, so standardising on the
20 A TR and WR GFCI pair plus one plain duplex cuts the spare list without a code change.
Tradeoff: the 20 A device costs about $2 more.

**C-9. An inspection riser into the court soakaway.** The #57 course under the drained footings
has no pipe, riser or cleanout (`notes/court_soakaway_storage.md`). The relief UNKNOWN was
accepted on 2026-09-26. A 4" perforated riser to grade (about $50 at the pour) lets you observe
drawdown after a storm, and tells you whether fines have silted it before the court floods.

**C-10. A box-gutter overflow.** The eave is sealed "with no secondary outlet, by decision"
(`CLAUDE.md` roof trim). The gutter tucks under the hemmed Extended Eave, so replacing it means
lifting the eave, strip-in and pan. An overflow notch at each end, where a full gutter spills
clear of the wall, protects the part that is hardest to replace. It conflicts with the owner's
decision and the FORTIFIED read; it is listed so the tradeoff is explicit. The cleaning review's
C-18 (outlet guards) is the cheaper half.

**C-11. Light the HPWH alcove properly (moot 2026-12-21: open to the hall).** It read 360 lx against 500
(`advisory.room_illuminance`), and it is where the anode, the top-mounted inlet filter (a ladder
job under the 8'-0 15/16" ceiling) and the T&P are serviced. Also confirm the anode type. If it
is a rigid rod, buy a link-type replacement, because there is about 2 ft over the duct adapter.

**C-12. Keep the ERV discharge serviceable.** EQ-S-ERV-HOOD-EA is about 20 ft over the north
grade. Broan's quarterly hood check is a lift job there. A hood with a larger mesh, or none
(exhaust only; IMC wants protection at intakes), would cut the visits. Check what the RenewAire
FA8-P permits.

## 4. Rejected, and why

- **X-1. Access panels for the mini-split head flares.** The pigtail joints sit behind the
  head's mounting plate, which unclips; that is the manufacturer's access. Instead,
  nitrogen-test and torque-wrench the flares before close-in.
- **X-2. Moving HP2 linesets out of the rainscreen cavity.** The PBR panels unscrew. Re-routing
  them inside costs more holes in the air barrier than it saves.
- **X-3. Swapping the TOTO DuoFit carrier for a floor-mount WC.** The carrier is the bidet
  decision (`CLAUDE.md`). Its in-wall tank is serviced through the flush plate and
  FURN-M-BATH1-AP, and TOTO parts are widely stocked.
- **X-4. Replacing integrated-LED sconces with lamp-based ones.** The owner chose the marks.
  R-9's spares buy the same resilience with no redesign.
- **X-5. Replacing the Diode ODX with HLG drivers to cut a SKU.** The two ODX units are the
  phase-dimmable ones (sauna DVELV-300P, BATH2), and the non-dimming HLG-A cannot replace them.
- **X-6. One filter size for System 1.** 12x24x1 and 12x12x1 MERV 13 are both on every big-box
  shelf. Splitting the hall grille buys nothing.
- **X-7. Cast-in items (STHD14RJ, HETA20Z, CBSTQ, the Ufer, garage anchors).** They are
  unrepairable by nature and sized for building life. The fix is inspection before the pour
  (`notes/construction_holds.md`), not access.
- **X-8. Stock-height interior doors.** The prehung-cut-down rule is an owner decision. A
  replacement is a 20-minute re-cut.
- **X-9. Single-source equipment.** Gree (Select-dealer warranty), Harvia Xenio, Rheem HydroBoost
  and the ClassicFlame insert each have no second source. They are long-lived, retail-listed, and
  either fixed (Bask) or a whole-unit swap. Record model and serial, register warranties, and
  name the Gree dealer in the manual.

## 5. Maintenance register (for the owner's manual)

| Item | Tag / where | Interval | Consumable |
|---|---|---|---|
| ERV filters, core | EQ-B-ERV, RM-B-FURNACE | quarterly wash; core yearly | Broan washable MERV 8 (MERV 13 optional) |
| ERV intake screen | EQ-M-ERV-HOOD-OA, west wall, ~4' up | quarterly, after snow | — |
| ERV discharge screen | EQ-S-ERV-HOOD-EA, north wall, ~20' up | yearly, or on low-airflow display | — |
| ERV drain trap | DU-ERV-EA drain tee → PR-B-ERV-EA-DRAIN | prime each autumn | water |
| System 1 return | REG-S-HP-RET (hall soffit) | at 0.27" drop (R-5), about 3 months | 12x24x1 MERV 13 |
| System 1 branch returns | suite ceiling, attic wall (EQ-S-ERV-MIX face) | with the hall filter | 12x12x1 MERV 13 ×2 |
| AH pan, trap, float | EQ-S-HP1-AH, attic via D-A-STUDY | yearly; flush trap; test float | vinegar tab |
| Gree head filters | EQ-B-HP2-GYM, EQ-M-HP2-BED/-LIVING (ladder), EQ-M-HP3-STAIR | quarterly wash; coil clean every 2-3 yr | — |
| Outdoor units | EQ-M-HP1/2/3-OD | spring and fall: clear snow, leaves, coil | — |
| HPWH inlet filter | EQ-B-WH top (ladder) | quarterly | Rheem washable |
| HPWH anode, flush | EQ-B-WH | inspect yr 3, then every 2 yr; flush yearly | anode (C-11) |
| Expansion tank | PA-B-WH-XTANK | check precharge yearly | — |
| Backflow device | PA-G-HYD-BFP (non-testable dual check) | no test owed | — |
| Backwater valve | PA-B-BACKWATER, workshop floor box | yearly: open the lid, clean the flap | — |
| Sump pump | SM-B-RADON | test each spring; replace pump at about 8-10 yr | Zoeller M53 |
| Radon fan / manometer | VR-M-RADON | read U-tube monthly | — |
| Leak sensors | 16 × AL-* (SNZB-05P) | battery check each spring | CR2477 |
| Smoke/CO | per storey | test monthly; replace at 10 yr | — |
| GFCI / AFCI test | panels, device GFCIs | monthly test button (device), yearly (breaker) | — |
| Floor-heat stats | ED-M-BATH2-FH-STAT, ED-S-BATH1-FH-STAT | GFCI test monthly | — |
| Gutters, leaders | box gutters, TR-RF-LEADER-E/-W | spring and fall; re-seal splices at about 15 yr | 64032XX |
| Daybed hangers (4 LUS210-3Z, ZMAX) | FS-SG-PORCH lines 003 and 006, both ledgers, from the court | each spring: rinse off salt; look for red rust on hanger and nails | same part if rusted (`court_daybed_anchor.md`) |
| Roof, snow rail | RF-HOUSE, CN-BW-SNOW-E-1 | yearly from anchors (R-12) | — |
| Exterior sealants | C920 joints, court curb, window perimeters | inspect yearly; renew at 10-20 yr | C920 Class 50 |
| KDAT oil | north-entry treads, sill band, screen timber | horizontals every 2-3 yr | pigmented penetrating oil |
| Window hardware | all tilt-turns | lubricate and adjust yearly | hardware grease |
| Entry locks | D-M-ENTRY, French pairs | lithium AA yearly | AA lithium |
| Range hood filters | APPL-M-HOOD (recirculating) | charcoal every 3-6 months | hood filter set |
| Workshop fume filter | FA-400 | per use hours | carbon pack |

## 6. What the model cannot see (engine notes, not this house)

- **Valve bodies and traps behind finish.** `PipeAccessory.accessible` and
  `Equipment.access_panel_ref` exist, but a shower valve body, a tub waste, a cleanout cap and a
  backflow device have no "reached through" reference. CO-M-SH2-HEAD's missing panel built
  clean. A small `integrity.service_access` advisory could flag any accessible-required item
  whose host face is finished gypsum or tile with no panel, door or cabinet ref. It would have
  caught R-2 and C-3.
- **Consumables are not a takeoff category.** Filters bill as registers. A `consumable` role on
  `ProductPart`, with an interval, would let `haus takeoff` print §5 instead of a note.

## 7. Small fixes made in this pass

- `notes/erv_service_access.md`: the intake row described the retired north-slot hood
  (+7'-4" screen, ladder, HP3 disconnect overlap). It is now the west-wall hood about 4' over
  grade, plus a discharge-hood row. The orphaned 10x10 grille-filter bullet was replaced with the
  real System 1 filter sizes.
- `notes/heat_pump_ground_pad.md`: replaced the link to the HP1 canopy siting study,
  which has never existed in git.
- `notes/grounding_bonding.md`: said "no garage SPD", but `CKT-SPD-GAR` (HOM2175SB) is on
  ED-G-PANEL. The note now says the device was replaced by the breaker SPD.
- `plan/lighting_types.py`: the W-mark comment named GL-C-001P (the garage uses GL-C-208M) and
  called the HLG "Class 2" against its own record; the sauna comment put the PSU on W-B-SA-N
  (it moved to W-B-SA-W on 2026-11-25). Comments only.
- `plan/mep_erv_outdoor.py`: the discharge comments still gave a 12'-0" hood separation from the
  north-slot era. They now say 16'-0". Comments only.
