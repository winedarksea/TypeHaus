---
title: "Backup Power — the ESS microgrid"
applied_to:
  - room: RM-B-ESS
  - equipment: EQ-B-ESS-BATT
  - equipment: EQ-B-ESS-INV
  - device: ED-B-BACKUP-PANEL
  - device: ED-B-BACKUP-ENCL
  - door: D-B-ESS
  - fixture: FX-B-UTIL-SINK
tags:
  - electrical
  - energy-storage
  - solar
  - backup
  - fire-separation
source:
  - plan/circuits.py
  - plan/electrical.py
  - plan/mep_hvac.py
  - plan/storeys/basement.py
  - plan/door_types.py
  - plan/mep_lavatories.py
  - plan/mep_drainage.py
  - params/solar.py
---

# Notes

## 0. The house as drawn, and the `solar-battery` variant (2026-12-28, owner)

**As drawn there is no solar and no battery.** `variants.toml` `solar-battery` adds the whole
system back; sections 1-13 below describe that house.

**Built either way** (empty raceways capped, with pull strings):

- PV: `CD-B-ATTIC-RISER`, `CD-A-PV-EAST`, `CD-B-PV-INV`, and the attic box `ED-A-PV-JB`, capped.
- Inverter: `CD-B-INV-PANEL`, `CD-B-INV-BACKUP`, and the floor and wall space for it and the
  battery (`CZ-B-HELD-INV`, `CZ-B-HELD-BATT`).
- V2H: `CD-B-V2H-SPARE`, `CD-B-V2H-GAP` and their sleeves. Shutoff: the `CD-M-RSD-INIT` stub.
- `ED-B-BACKUP-PANEL` with every circuit on it, as an ordinary subpanel.

**How the backup panel is fed as drawn.** A 50 A two-pole breaker at slots 51/53 of `ED-B-PANEL`
(`CKT-BACKUP-FEEDER`), 4-wire #6 Cu with #10 EGC, 1" EMT: down `CD-B-INV-PANEL` to the pull box
`ED-B-INV-PB` where the inverter will hang, back up `CD-B-INV-BACKUP` to the panel. Neutral and
ground stay separate at the subpanel. Splice the neutral and ungrounded conductors with insulated
connectors and leave slack.

| Load on the panel (nothing sheds it) | VA | A at 240 V |
|---|---|---|
| Connected: HP2 3,400, WH 1,440, sump 1,164, fridge 460, freezer 340, HA 300, lights 75 | 7,179 | 29.9 |
| Same with HP2 at its 19.5 A MCA | 8,459 | 35.2 |

The fuller leg carries 30.2 A. Both sit under 40 A (80% of 50) and #6 is good for 55 A at 60 °C.

**Adding the system later:** hang the inverter, open the splice, and land the
`CD-B-INV-PANEL` conductors on its grid port and the `CD-B-INV-BACKUP` conductors on its load
port (the 51/53 breaker becomes the 705.12 source connection). Then add the closet, the battery,
the array and the shutoff switch. The tiers and `ED-B-BACKUP-ENCL` arrive with it.

The backup system is an EG4 12kPV hybrid inverter, one 14.3 kWh EG4 WallMount Indoor
battery in its own Type X closet, the rooftop array landing on the inverter's MPPTs, and a
subpanel (`ED-B-BACKUP-PANEL`) on the inverter's load port that stays live when the grid
does not. The battery may be deferred; everything below is written so that adding it later,
or a different battery, or a car, is a swap and not a redesign.

## 1. The inverter decision (owner, 2026-10-30)

**Keep the EG4 12kPV.** It is a grid-tied hybrid with UL 1741 SA/SB, so it keeps net
metering, and it runs with or without a battery. Rejected:

| Alternative | Why not |
|---|---|
| Off-grid all-in-one with AC input | Loses ~$250-500/yr of net metering and needs a ~20 kWh battery on day one |
| Victron | No UL 1741 SB; its 2x120 V model cannot make 240 V off-grid |
| Luxpower | The same Lux OEM as EG4, with thinner US support |
| MidNite | ~85 W idle and no third-party UL 9540 listing |
| Sol-Ark 15K | +$2.3k for nothing this house uses |

Ratings on `EQ-T-EG4-12KPV`, from the spec sheet v1.0.9
([EG4](https://eg4electronics.com/wp-content/uploads/2024/05/EG4%C2%AE-12kPV-Spec-Sheet.pdf),
read 2026-10-31): 8,000 W continuous AC (the "12k" is PV *input*), 16 kW for 0.5 s surge,
**idle <55 W** ("standby mode"), **94% maximum battery-to-grid efficiency**, 96.4% CEC.
Both of the last two are authored as `inverter_idle_w=55`, `inverter_efficiency=0.94` and
both flatter a ~400 W outage load: 94% is the peak of the curve, and an islanded inverter
may idle above its standby figure. Meter both at commissioning.

The sheet also gives a 4,000 W maximum per line (leg). With everything running (2026-12-26):

| Leg | Circuits | VA |
|---|---|---|
| A | `CKT-WH` 1,440, `CKT-FREEZER` 340, `CKT-LT-BACKUP` 75, half of `CKT-HP2` 1,700 | **3,555** |
| B | `CKT-SUMP` 1,164, `CKT-FRIDGE` 460, `CKT-HA` 300, half of `CKT-HP2` 1,700 | **3,624** |

Moving a 120 V circuit to another slot can break this. Leg A is slots 1/2, 5/6, 9/10; leg B is 3/4, 7/8, 11/12.

**A bigger inverter was looked at and not needed.** The FlexBOSS18 (10 kW, 5 kW a leg) wants a 70 A breaker
and heavier wire, its built-in rapid-shutdown transmitter is unconfirmed, and one battery (140 A x 51.2 V x
0.94 = 6.7 kW) still sets the limit after dark.

## 2. The listing reality, and the battery spec

The Pylon CAN protocol lets a third-party battery *talk* to the 12kPV. Talking is not the
code question. IRC R327.2 (and NEC 706.5) want a **UL 9540** listing, and UL 9540 lists a
*system*: inverter + battery model + count. EG4's product page lists the WallMount Indoor
under UL 9540 with the 12kPV, 18kPV and FlexBOSS21
([EG4](https://eg4electronics.com/categories/batteries/eg4-wallmount-indoor-280ah-lithium-battery/));
third-party packs (Pylon, Pytes, Fortress) are "ongoing". The decoupling route is the UL
9540 3rd edition "DC ESS" battery-only listing (effective 2025-08-29). It is unconfirmed
for the WallMount, and no AHJ has a position on it yet.

So the **battery spec** (on `EQ-T-ESS-BATT`'s comment) for any first, second or
replacement pack is:

1. on EG4's current UL 9540 list for the 12kPV, **or** a UL 9540 3rd-ed. DC ESS listing the
   AHJ (St Paul DSI) accepts in writing;
2. closed-loop comms (Lux or Pylon CAN), never open-loop voltage charging;
3. a BMS with its own contactor;
4. a UL 9540A test report.

The WallMount Indoor's sheet: 36.4 x 18.1 x 9.6 in (H x W x D), **282 lb** (the model had
24 x 10 and "300 lb"), UL 1973 + UL 9540A, RS485 closed loop. The type now carries the real
18.1 x 9.6 x 36.4 body; the owner's 3'-0" separation zone is still drawn off the old 24 x 10
envelope, so the cabinet gets 39" at its sides and 36" front and back.

## 3. The closet: fire containment first

The owners rank containment first. The research behind the build:

- One 280 Ah LFP cell vents 165-221 L of gas, 36-44% of it hydrogen. The ~3 m³ closet
  sits near the lower flammable limit from **one** cell. A sealed box concentrates that gas,
  which is why there is no steel cabinet and no NEMA 3R box (3R carries no fire rating).
- Water is the only agent shown to stop cell-to-cell spread. Hence the sink outside the
  door (below), with a hose.

**The enclosure is UL Design U305**: wood studs, one layer of 5/8" Type X on each face
(1-hour; the build USG SA924 cites for `INT_2X4_PARTITION`). Steel studs and a fire-retardant
spray were both declined (the TODO's "wood studs vs spray" question is closed): the tested
build is also the cheap one.

| Side | Element | Build |
|---|---|---|
| North | `W-B-N3` | 8" cast concrete (mass; the battery hangs on it) |
| East | `W-B-STR` | 2x6 with a 5/8" Type X leaf on the closet face |
| South | `W-B-ESS-S` | `INT_2X4_PARTITION_SINGLE_PLATE`, both gwb layers swapped to `gwb-x` |
| West | `W-B-ESS-W` | `INT_2X6_PARTITION_SINGLE_PLATE`, both gwb layers to `gwb-x`, `NONBEARING` |
| Lid | `RM-B-ESS.ceiling_lining` | two 5/8" Type X on 2x4s on edge, hung 3 1/2" below the joists, face 7'-5 5/16" |

No new tag: the library partitions with `layer_materials` (decision #72). `W-B-ESS-W` is a
2x6 because `PR-B-KITCH-DRAIN` used to bore a stud there, and a 2 3/8" bore is 68% of a
3 1/2" stud against R602.6's 60%. Since 2026-12-25 the drain passes at y=34'-7", 91"-94 1/4"
AFF, north of the door, and bores no stud; the 2x6 stays. The two steel assemblies
left the house catalog; the library keeps them.

**The lid is hung low** so the PVC kitchen drain runs above it, outside the box, rather than as
plastic pipe inside it. The drain passes under `W-B-STR`'s top plate (2026-12-25), so the lid came
down 3 1/2", from 7'-8 13/16". Joists: 2x4s on edge, 42" east to west, underside 90 9/16" AFF, at
y 31'-3", 32'-7", 33'-11" and 35'-0 1/2", clear of the drain (y 34'-7"), the cold trunk (34'-10",
at the east wall only) and `CD-B-GARAGE` (35'-1 5/8"), all of which run the same way. They land on a 2x4 ledger
screwed through the walls' Type X into the studs of `W-B-ESS-W` and `W-B-STR`, left out where
those three pass. Board the walls to the plates first. Least gap, pipe to the back of the board:
5/16". The lampholder and both alarms come down with the lid; the battery top is 35" below it.
`PA-B-ESS-SEAL-W` and `-E` firestop that drain where it
passes `W-B-ESS-W` and `W-B-STR` (intumescent sealant, Hilti FS-ONE MAX or equal). The
conduits that enter the closet — the battery's DC run through `W-B-ESS-W` and
`CD-B-V2H-SPARE`, which crosses 1 11/16" under the lid — get the same sealant at each wall;
so does `CD-B-GARAGE`, above the lid now. A `ConduitRun` takes no accessory, so these are prose, not BOM rows.

`advisory.ess_enclosure` grades all of it off the **resolved** wall layers (so the swap
counts) and the room's resolved ceiling; take the swap off `W-B-ESS-S`, or the lid off the
room, and it fails (`test_energy_storage.py`).

**The door**, `DT-INT-STEEL32-HALFLITE` in the south wall (owner, 2026-12-28): a stock 32x80 steel
entry door with a 22x36 window (Menards Mastercraft, $329 listed), left inswing, on spring hinges
(`self_closing`), with no fire rating. Its 4 9/16" frame is 3/16" shy of the 4 3/4" wall: shim or trim.
Confirm the tempered label (R308.4.1) and the rough opening at order. The window is the weak
point in a fire. The engine has no partial-lite leaf, so the viewer draws it all glass.

**It swings in**, against the west wall, and stops about 8" short of the battery. An 80" leaf swinging
out hits `DU-ERV-EA`. Pulling it open from inside means stepping back toward the battery, so prop it
open while working in there. It replaces a made-to-size 24x72 steel door in the west wall
($1,000-1,600), and leaves the dry-fire lane clear. Aluminum and glass was declined: it costs more
and weakens at a lower temperature. `P-B-ESS-TRIM` is the stud the west wall then needs under
`FO-M-ERV-OA`'s trimmer pack.

**Looking in without opening it**: the light switch, `ED-B-ESS-SW`, is outside, right of
the door, and `AL-B-ESS-TEMP` on the lid reports the closet's temperature to Home Assistant
(notify only, `smart_home.md`). On an alarm, smoke or vapor, leave the door shut, get everyone
out and call 911: the closet nears the lower flammable limit on one cell's gas, and opening it
adds air.

**Detection**: `AL-B-ESS-SMOKE` and `AL-B-ESS-HEAT` inside the closet, on `CKT-LT-BACKUP`.
Neither is required by the adopted code (section 7). The 2021 R328.7 asks for the smoke alarm,
and a heat detector only where a smoke alarm's listing bars one. The heat alarm is the
owner's standard: it is cheap and senses the cabinet.

**Declined for now**: a combustible-gas detector and an exhaust fan to outdoors.

## 4. The utility sink and the condensate

`FX-B-UTIL-SINK` stands in the workshop beside the ERV, back on `W-B-STR2`, clear of the
dry-fire lane, the ESS zone, the panel working space and `D-B-CLOSET`'s swing. It is the
same Glacier Bay QL033Y as the laundry, typed `FX-UTILITY-SINK-24` because on a slab the trap
sits in the cabinet: its 1 1/2" arm runs 5" into `W-B-STR2` and tees under
`PR-B-BATH-VENT`'s riser — vent first, then the drop (no S-trap) — through `SP-B-SLAB-USINK`
and 20 3/4" south under the slab onto `PR-B-BATH-DRAIN`. `CO-B-USINK` is its sink-line
cleanout. Stubs tee off the bath branches' `W-B-STR2` drops; `PR-B-CW-BATH` went to 3/4"
for the extra 1.25 WSFU, and its stop with it. `PR-B-BATH-VENT`'s riser moved 1 1/2" south
to y=19'-1 1/2" for it; at 19'-3" it stood in stud-001. `PR-B-HW-BATH`'s drop stood in the
same stud at 19'-4 1/2" and moved to 18'-8 1/2" (2026-10-31): north of the stud
`DU-B-ERV-R-PLAY` fills the bay, and the vent and `PR-B-LSINK-DRAIN`'s crossing sit between.
The sink's hot stub drops there, 13 1/2" from the cold.

The bundled faucet ships with a garden-hose adapter (Home Depot Q&A,
[listing](https://www.homedepot.com/p/questions/Glacier-Bay-24-in-W-x-21-in-D-x-34-in-L-Stainless-Steel-Laundry-Utility-Sink-with-Faucet-and-Cabinet-in-White-QL033Y/206057007/4));
the laundry declines it, this sink uses it. A hose thread on a potable line needs an ASSE
1011 hose-connection vacuum breaker (UPC 603.5.7): `PA-B-USINK-VB`, a Woodford 34HD (~$32,
[Consolidated Supply](https://www.consolidatedsupply.com/Product/15289)) or Watts 8A
(ASSE 1011, [Macomb](https://www.macombgroup.com/2335247/product/Watts-0061877)). No separate
hose bib. **Confirm the adapter's thread (3/4" GHT assumed) on the delivered carton.**

`PR-B-ERV-COND` now ends over this basin, 44 1/4" up — a 10" air gap over the 34" rim, above
the faucet's 43" box. The W-B-STR2 bore and the bath-lavatory termination are gone;
`PR-B-WH-COND` and, since 2026-12-27, the relief pipe `PR-B-WH-TPR` end over it too, each at its own
air gap ([water_service.md](water_service.md) §1, §2).

No receptacle stands within 6' of the sink, so NEC 210.8(A)(9)'s sink rule adds nothing here.

## 5. The tiers (2026-11-02)

The owners' intent for an outage is narrow: some Wi-Fi, the fridge and freezer, a couple of
lights, a charging outlet, the sump; heat and hot water only when there is sun to spare.

| Tier | Circuits | What it is |
|---|---|---|
| `ALWAYS_ON` | `CKT-FRIDGE`, `CKT-FREEZER`, `CKT-HA`, `CKT-LT-BACKUP`, `CKT-SUMP` | Food (one branch per appliance since 2026-11-19), network, the kitchen tape, the basement stair night light, the alarms, the sump |
| `SURPLUS` | `CKT-HP2`, `CKT-WH` | Heat for the basement and main floor; hot water — on battery only on solar surplus |

**ALWAYS_ON is what the battery is graded on.** **SURPLUS replaced SHED** ("drop on low
battery"): it runs on battery only when PV is strong and SOC is near full, so it is never
counted against autonomy, the 48 h cycle or the bridge. HA switches it
([smart_home.md](smart_home.md) rule 7). The inverter
carries it when it runs, so peak and surge still count both tiers.

- **Heat pump 2** (2026-12-26, in place of heat pump 3). Its outdoor unit went from the MUL30 to the
  MUL24, because the MUL30's 5.0 kW rated input overran the inverter. The load is Gree's **rated input,
  3.4 kW** (Multi R32 service manual 05112026, p. 10). An inspector may use the nameplate MCA instead:
  19.5 A x 240 V = 4,680 VA makes 8,459 VA in all, over 8 kW. Have that manual page ready.
- **If the inverter fails**, slots 40/42 of `ED-B-PANEL` are held for `CKT-HP2` (25 A, 2-pole GFCI). With
  the grid up, the 12kPV passes grid power through to this panel and moves to battery when the grid drops.

- **Lighting.** `CKT-LT-BACKUP` keeps the kitchen under-cabinet tape (`ED-M-KITCH-LT-PSU`, its
  own switch `-SW-UC`), the basement stair night light `ED-M-STAIR-NIGHT-LT` (2 W, switched at
  the stair top by `ED-M-STAIR-SW3`) and every alarm. Every other basement light is on
  `CKT-LT-BSMT`, the furnace room and ESS closet since 2026-11-24 (owner: a flashlight, or a
  lamp on `ED-B-UTIL-RC1`); the kitchen cans and the pantry PSU are on `CKT-LT-MAIN`.
- **Alarms.** All 13 and both relays stay on `CKT-LT-BACKUP`: Kidde wants one branch,
  R314.4 an unswitched one, and the ESS closet's two must ride the outage. Their standby is
  counted in the circuit's duty (~0.75 W each, an **estimate**: Kidde publishes only an 80 mA
  maximum; meter it).
- **Network.** `CKT-HA` sheds the doorbell, both cameras and two of the three APs on
  battery (`backup_shed_poe`, 85.2 W at the outlet). `ED-M-KITCH-AP` stays live.
- **Charging.** `ED-B-UTIL-RC1`'s spare half, on `CKT-HA`, is the outage charging point. No
  new circuit.
- **Sump.** One Zoeller M53 (`SM-B-RADON`) on `CKT-SUMP`. It moved to ALWAYS_ON on
  2026-10-30: the long stormy night is exactly when it must run. `SM-B-SOUTH`, the second
  M53, retired 2026-11-02: the court-face beds drain by gravity into the court soakaway.
- **Water heater.** The Rheem PROPH80 T0 RH120-M (owner, 2026-10-31): 120 V, 395 W average,
  no element. The 240 V ProTerra falls back to its 4,500 W element on compressor, airflow,
  condensate and sensor faults in any mode (Use & Care AP23657), so no automation could hold
  it to "compressor only". The cost: 12 GPH recovery and no element boost (FHR 84 gal).
  `CKT-WH` is a dedicated 15 A circuit, not the unit's shared-circuit feature: on the backup
  panel there is nothing to share with. Rheem's Use & Care alarm table still says "heating
  source defaults to elements"; its wiring diagram lists none. Confirm with Rheem.

**Winter outage**: HP2 is surplus heat only. At its 1,020 W average it is ~24 kWh/day, which no
battery here carries. **The battery cannot do freeze
protection** — that needs a drain-down plan.

## 6. The numbers — the hand oracle for `takeoff/backup_calc.py`

Every average rests on an authored `duty_cycle` — the softest numbers in the model. **Meter
and revise.** A circuit with none is an unknown contributor, never zero; so is an inverter
with no idle or efficiency.

**AC load (connected VA x duty, less shed PoE):**

| Circuit | VA | Duty | Average |
|---|---|---|---|
| `CKT-FRIDGE` | 460 | 0.13 | 59.8 W |
| `CKT-FREEZER` | 340 | 0.13 | 44.2 W |
| `CKT-HA` | 300 | 0.44 | 132.0 - 85.2 = 46.8 W |
| `CKT-LT-BACKUP` | 75 | 0.49 | 36.8 W |
| `CKT-SUMP` | 1,164 (one M53, 9.7 A) | 0.025 | 29.1 W |
| **always-on** | 2,339 | | **216.7 W** |
| `CKT-HP2` | 3,400 (Gree rated input) | 0.30 | 1,020.0 W |
| `CKT-WH` | 1,440 (12.0 A, ENERGY STAR) | 0.05 | 72.0 W |
| **surplus** | 4,840 | | **1,092.0 W** |

`CKT-HA`'s shed: (12.95 + 20 + 12 + 15 + 15) / 0.88 = 74.95 / 0.88 = 85.2 W (the Omvi 3i's
20 W since 2026-11-02; 76.1 W with the RLC-833A's 12).
`CKT-LT-BACKUP`'s 75 VA: the two kitchen TRADFRIs 30 each (the tape draws 25 W; the second
driver was added 2026-11-08), the basement stair night light 2, the relays 3.6 + 9.6. The
furnace-room strips and the ESS closet light left for `CKT-LT-BSMT` on 2026-11-24. Its 0.49
is a blend: 60 x 5 h / 24 = 12.5 W of tape, the night light taken as left on 2.0 W, 13.2 W of
relays at their rating, 12 x 0.75 = 9.0 W of alarms (AL-G-HEAT moved to the garage subpanel
2026-11-14); 36.7 W / 75.2 VA = 0.488, kept at 0.49.

**Battery-side draw** = AC / 0.94 + 55 W idle:

- always-on: 216.7 / 0.94 + 55 = 230.5 + 55 = **285.5 W** (288.8 W with the furnace strips
  and 286.9 W with the furnace cans, before 2026-11-24; 296.6 W with the RLC-833A; 321.0 W with the second sump,
  retired 2026-11-02; 407.0 W before that day's trim: lighting 579 -> 65 VA, two APs shed; 280.3 W
  with one kitchen driver, before 2026-11-08).
- surplus, added load only (the idle is already counted): 1,092.0 / 0.94 = **1,161.7 W**.

**Storage**: 14.3 kWh x 0.90 DoD = **12.87 kWh** usable.

**Autonomy, no sun, always-on only**: 12,870 / 285.5 = **45.1 h**.

**48-hour cycle** (one strong day in two; array 18 x 410 W = 7.38 kW, bifacial rear gain not credited):

- 48 h of always-on: 0.28553 x 48 = **13.71 kWh**.
- Summer strong day, 3.0 kWh/kW: 22.14 kWh -> net **+8.43 kWh**. Passes (down to 13.71 /
  7.38 = 1.86 kWh/kW).
- December strong day, 1.5 kWh/kW (`WINTER_STRONG_DAY_KWH_PER_KW`): 11.07 kWh -> net
  **-2.64 kWh**. Fails (it was -5.85 at 5.28 kW).

Solar is counted at the DC side and all load at 94%, which errs heavy: PV-to-battery is
99.9%, and daytime loads run PV-to-AC near 97.5%.

**Surplus** = strong day - 24 h of always-on (the day carries itself and refills the night):

- summer: 22.14 - 0.28553 x 24 = 22.14 - 6.85 = **15.29 kWh** -> 15,290 / 1,161.7 = **13.2 h** of
  the surplus tier at its average;
- December: 11.07 - 6.85 = **4.22 kWh** -> 4,220 / 1,161.7 = **3.6 h**. A December outage has
  under four hours of surplus heat, even after a sunny day.

**Darkness bridge**: the battery alone must carry the always-on tier from one evening's last
sun through a dark day and the longest night after it. St Paul (44.98 N) at the winter
solstice: cos H = (sin -0.833 - sin 44.98 sin -23.44) / (cos 44.98 cos -23.44)
= (-0.01454 + 0.28118) / 0.64897 = 0.4109, H = 65.74°, day = 8.77 h, **night = 15.23 h**
(`longest_night_hours`, from the site's own latitude). Needs 0.28553 x (24 + 15.23) =
**11.20 kWh**; has 12.87. **Bridges**, with 1.67 kWh to spare.

**Peak**: 2,339 + 4,840 = **7,179 VA** connected on the microgrid (both tiers) against 8 kW continuous.
Fits. After dark the battery gives about 6.7 kW, so HA sheds the water heater promptly.

**Surge** (`Circuit.start_va`, else 3x running): each circuit's start with every other
circuit running, the worst governing, against 16 kW:

- `CKT-WH`, no published start: 3 x 1,440 + 7,179 - 1,440 = **10,059 VA** (governs);
- `CKT-SUMP`: one start at the M98's 29.2 A (3,500 VA, so a 1/2 hp upsize stays covered;
  the M53's own is 25.9 A): 3,500 + 7,179 - 1,164 = 9,515 VA;
- `CKT-HP2`: an inverter compressor has no inrush, `start_va` = its 3,400.

All fit. The old 6x figure for the sump was wrong: published starts run ~3x running.

**Verdict (`backup_calc`)**: a strong December day does not cover 48 h of the always-on
tier. Summer passes and the bridge holds. Read it as: **the always-on tier is a 45-hour
countdown in December and a steady state in summer.** The levers, in order of cost: meter the
duty cycles, the alarms and the real idle; more array (a second row down-slope, not studied); a second
battery (it fixes the bridge margin, not December's cycle).

A system with zero usable storage used to report "sustains" (the cycle never looked at the
battery). `sustains_*` and `bridges` now require usable storage > 0.

## 7. Code: what the adopted book actually says

Minnesota's residential code is the 2018 IRC (MN Rules ch. 1309; no R327 amendment found).
Its **R327** is code change RB171-16 as modified
([ICC monograph](https://www.floridabuilding.org/fbc/commission/FBC_0618/Code_Mod/TC-with-Monograph/IRC/IRC-Building-Electrical-Linked-With-Monograph.pdf);
[ICC summary](https://cdn-web.iccsafe.org/wp-content/uploads/Energy-Storage-Systems-Fire-Safety-Concepts-in-the-2018-IFC-and-IRC.pdf)):

- R327.1 scope; **R327.2** UL 9540 listing (under 1 kWh exempt) — `code.R327_ess_listing`;
- **R327.3** per the manufacturer's instructions and listing, and *not within the habitable
  space of a dwelling unit* — `code.R327_ess_location` (new);
- R327.4 NFPA 70, inverter UL 1741 or part of the UL 9540 listing;
- R327.5 ventilation only for batteries that gas hydrogen while charging (not LFP);
- R327.6 vehicle-impact barriers.

**No kWh caps, no location list, no detection rule.** The old checks cited "R327.5" for the
20/40 kWh caps and "R327.7" for detection; those are the **2021 IRC R328.5 and R328.7**
(from NFPA 855). They now grade as `advisory.ess_capacity` (20 kWh per unit, 40 indoor,
80 in a garage) and `advisory.ess_detection` (smoke per R328.7; the heat alarm graded as the
owner standard, uncited), citing the 2021 book as the code the next adoption brings. MN's fire code (2018 IFC base) reaches lithium ESS only above 20 kWh.

## 8. Rapid shutdown

The Aptos bifacial 410 W module (DNA-108-BF10-410W, datasheet 06/2025) is Voc 37.67 V at STC,
-0.24%/°C, so **42.64 V** at the -30 °C design low; two sum to 85.3 V against NEC 690.12(B)(2)'s 80 V. Every module gets
its own SunSpec receiver; the 12kPV's built-in APsmart transmitter signals them. `code.NEC_690_12_rapid_shutdown` computes that from `voc_cold`; rated Voc
would say 75.3 V for a pair and pass, which is why `voc_cold` is the only voltage it reads.

**Initiation (2026-11-13).** NEC 690.12(C)(1)(b) (TIA 26-2, in the printed 2026 text): on a
dwelling the initiator is outdoors, and it is one the RSD equipment's instructions name. The
12kPV islands and keeps PV on its load port when the grid drops (QSG v1.3.2 §11.2, §12), so
opening the CL320 meter-main backs the house up and does **not** shut the array down. Only a
switch in the master inverter's RSD loop does: it stops the transmitter's keep-alive, the
module receivers open, and the inverter drops its AC output (EG4 18kPV External RSD Initiator
v1.0.0 §1.3). `ED-M-RSD-INIT` is an IMO ESS-RSD01 (2-pole rotary, NEMA 4X, cULus, lockable,
-40 °C; also sold as Fronius 42,0440,0338) on `W-M-W1C`, 3" south of the meter-main, handle
~grade + 4'-2". ON is closed; one pole in the loop, OFF initiates. That is the normally-closed
logic of EG4's Hybrid RSD Wiring Guide v1.0.3 and the factory RSD jumper; the older QSG text
says normally-open (so do the ESS User Manual v1.0 §10.3 and QSG v1.3.2 §11.2 for an
"External E-Stop"), so wire to the board on the delivered unit. The ESS manual §10.3 settles
the scope: opening the loop cuts the inverter's AC output and drops the PV conductors under
30 V in 30 s, and with supported EG4 batteries in closed loop (the WallMount is one) it also
initiates the ESS disconnect (`rsd_shutdown_scope`; `electrical.ess_emergency_shutdown`, 706.15(B)). `CD-M-RSD-INIT` is a 1/2" EMT stub
into the stud bay behind the box; the Class 2 pair is fished from there to the inverter.
Label it with the 690.12(D)(2) wording, "RAPID SHUTDOWN SWITCH FOR SOLAR PV SYSTEM", on or within 3 ft of the switch.

**String fit on the 12kPV** (2 MPPTs, 120-500 V operating, 600 V max, 25 A usable, 31 A Isc per
MPPT; spec sheet v1.0.9). One 9-module string per roof side, one per MPPT: cold Voc
9 x 42.64 = **383.8 V** (under 500, and the 550 V trip); Vmp at a 70 °C cell
9 x 33.08 x (1 - 0.0032 x 45) = **255 V** (over 120); Imp 12.39 A, **15.5 A** with the datasheet's
25% rear gain; Isc 13.11 x 1.25 x 1.25 = **20.5 A**. Two strings on one MPPT would be 31 A (over
25), so they stay separate. 7.38 kW STC is under the 12 kW the inverter uses.

## 9. Wiring as built

`CKT-ESS-GRID` (50 A 2-pole, #6 Cu, slots 51/53 of `ED-B-PANEL`, the last row of the
top-fed can; 40/42 are held for `CKT-HP2`, §5) is the 12kPV's grid port; its load
port feeds the 12-space `ED-B-BACKUP-PANEL`. The three raceways (`CD-B-PV-INV`,
`CD-B-INV-PANEL`, `CD-B-INV-BACKUP`) were re-laid 2026-10-30 onto the inverter where it
hangs, on `W-B-N4` west of the closet: each rises into the case bottom at its own height
(30", 26", 22" AFF), north of the dry-fire lane, then down `W-B-W1` with one conduit body
each. The battery's DC run is ~5 ft through `W-B-ESS-W`.

**Panel heights, 2026-10-31.** All four `W-B-W1` enclosures top out on one line at 6'-6"
AFF (NEC 240.24(A)/404.8(A): top handle ≤ 6'-7", graded by
`electrical.panel_handle_height` on the body top): `ED-B-PANEL` 38.63"–78" (the 54-space
Square D QO154L225PG can is 39.37"), `ED-B-PANEL-2` 48"–78",
`ED-B-BACKUP-PANEL` and `ED-B-BACKUP-ENCL` 58"–78". The two inverter raceways run the
x=9 1/2" wall strip under the enclosures (22"/26") and rise into the panel bottoms; nothing
crosses a 110.26(A) working space below 78" (`plan/panel_working_space.py`) except
`DU-ERV-OA`, still open.

## 10. Where V2H stands (2026-10-31; a record, not a spec)

**Rough-in, owner 2026-10-31: "see how the tech develops."** One oversized empty raceway,
inverter area to garage, with a pull string: **2" Sch 80 PVC**, `CD-B-V2H-SPARE` (inverter to
the north wall) and `CD-B-V2H-GAP` (down, through the wall, buried, up), routed 2026-11-07.
Sch 80 because the stub-up is exposed in the garage (NEC 352.10(F)); the OD is the same 2.375"
as Sch 40, so the model's `pvc` row serves. 2" carries a 125 A Cu or 150 A Al four-wire
feeder, which covers an ~80 A bidirectional AC charger, an ~11-20 kW DC unit, a generator-style feed into
the 12kPV's GEN port, or a garage EV charger fed from the backup panel. Comms ride the
existing 1" garage data trunk. It replaces the old list here (1 1/2" conduit, a separate
data conduit, a reserved 2-pole space, 30 x 36" at the meter).

**The route** (`haus route --alternatives 3`, A pasted: 12.8 ft, 3 bends, no new finding;
B and C added 3 and 8 bends). The case-top stub (-3'-5 7/16") rises to -1'-11", runs east on
y=34'-9" (4 5/8" south of `CD-B-GARAGE`, 5 3/8" below it) and turns north at x=16'-2 7/16",
2 7/16" east of `CD-B-GARAGE`'s drop. `CD-B-V2H-GAP` drops to -4'-5 1/4" (Table 300.7(A) cover, 2026-11-14), crosses `W-B-N2`,
the gap and `W-GF-S2` beside `CD-B-GAP-EV`, and rises through the slab to a capped stub 2'-0"
over it, beside `ED-G-EV-1450` where a charger would stand. The two runs carry 540 deg of
bends, so a pull body sits at the foot of the drop (NEC 352.24: 360 deg between pulls).

**The three sleeves** (`SP-B-N2-CD-GAR2`, `SP-GF-CD-GAR`, `SP-G-CD-GAR`) were 2" for the
1 1/4" EMT (OD 1.510") alone. No check grades a conduit annulus, so by hand, with the 2" PVC
(OD 2.375") beside it:

| Sleeve | Against 3.885" (1.510" + 2.375" side by side) |
|---|---|
| 4", ID 4.026" | 0.14" spare: no pull play, cast to 1/4" |
| 5", ID 5.047" | 1.16" spare, an unstocked size |
| **6", ID 6.065"** | **2.18" spare** |

The raceways sit 0.495" apart (EMT axis x=16'-0", PVC 2 7/16" east: the pair spans 191.245"
to 195.625"), leaving 0.84" each side in a 6" sleeve centred on the pair at x=16'-1 7/16".
At the EMT's own axis a 6" ID cannot hold the PVC (1.9425" + 1.1875" = 3.13" > 3.03" radius),
so the sleeves moved 1 7/16" east and the EMT did not. The hole is a 6.625" circle through
8" of pour (`W-B-N2`), 6" of ICF core (`W-GF-S2`) and the 4" slab: **the engineer / ICF
supplier must place the extra bars round the two wall boxouts before the pour** (open). Each
sleeve end is sealed with link seal or foam and mastic. `CD-B-GARAGE` did not move.

**Standards exist; products do not.** SAE J3072, UL 1741 SC (May 2026), UL 9741 + 1741 SB and
ISO 15118-20 are published. No shipping product is brand-agnostic, and none integrates with
a 48 V hybrid inverter. Three futures:

1. **EG4 as hub, car as tank.** A car's 240 V outlet into the GEN port; the car charges from
   the backup panel as a surplus load. This is why HP2 stays off the GEN port.
2. **A DC-coupled box replacing the EG4 and its battery** (dcbel Ara-type; short car list).
3. **A separate V2H system on one 200 A main of the CL320 meter-main.** Not `ED-B-PANEL`:
   705.12 gives 200 + 50 + 70 A > 270 A.

Xcel's TIIR footnote 6: an outage-only, break-before-make feed is treated like a generator.

**What a future V2H must meet** (2026 NEC, `docs/code-notes/nec-2026-paraphrase-702-705-island.md`):
listed and marked for power export (625.48; UL 9741 / UL 1741 SB, SAE J3072 in the note); as
standby, Art. 702; as a source, Art. 705 (705.12/.28/.30/.40 again); beside the 12kPV on the
backup side, a second source brings 705.76 coordination, and island capacity sums both outputs
(705.80); a receptacle export point follows 625.60; the connector stored 18 in. above the floor
(625.50, graded for the Grizzl-E at 42 in.). 625.47 (more than one feeder or branch circuit)
applies only to equipment identified for it: no charger is chosen, so it is open, not N/A.

**Moving the ESS to the garage** was rejected: unheated, -20 F.

## 11. Deferring the battery

The 12kPV runs without a battery. EG4's 12kPV/18kPV menu map documents a **"No Battery"**
setting; **confirm with EG4 how the load port behaves on it** before counting on PV-only
backup. With zero storage the calc reports no usable storage rather than "sustains". A
small LFP UPS (separate from the ESS) should carry Home Assistant, the router and the leak
valve regardless.

## 12. What EG4's documents settle (lane F, 2026-11-14)

Read: 12kPV spec sheet v1.0.9, 12kPV QSG v1.3.2, and the *18kPV & 12kPV + WallMount Indoor
280Ah ESS User Manual* v1.0 (eg4electronics.com/wp-content/uploads/2026/06/).

- **(a) Grid-breaker maximum: 63 A** ("MAX. OUTPUT OVER CURRENT PROTECTION 63A or 80A per
  inverter", ESS manual §1.2; the lesser is authored as `max_overcurrent_a`). The QSG's ESS
  mode table puts the 125% floor at 41.667 A (48.077 A at 208 V). 50 A sits between.
- **Grid/load terminals** take up to 4 AWG (17.7 in-lb); **no terminal temperature is
  published**, so `CKT-ESS-GRID` went to #6 Cu on the 60 °C column (55 A).
- **(b) RSD scope**: §8 above. **(e) PCS**: "UL1741, SA, SB, PCS CRD"; the published PCS
  functions are export limiting, import limiting and the ESS modes (QSG §16-17): no overload
  control, so 702.4(A)(3) does not reach it and the full-load route stands.
- **Battery**: 51.2 V dc nominal (44.8-56 V), 140 A max discharge for one pack; under 480.7(A)'s
  60 V, and the 480.7(F) label prints 51.2 V. Battery cable 4/0 AWG to 10 ft (250 kcmil to
  20 ft); PV wire 10-6 AWG, 600 V insulation minimum (§10.2) — for lane G's `ConduitRun`
  conductor list on the three PV dc runs and the battery leg.
- **480.7(B)**: `ED-M-RSD-INIT` already opens the ESS, so if the AHJ applies (B) below 60 V,
  an EMERGENCY DISCONNECT label beside the 690.12(D)(2) wording meets it (derived, E-605).

**Ask EG4** (none of these is published):
1. Is the 12kPV's grid-port maximum OCPD 63 A or 80 A for a single unit, and on what does it depend?
2. Terminal temperature rating (60 or 75 °C) of the GRID, LOAD and GEN terminals?
3. With the grid breaker open, can the GRID terminals be energized (705.20(F) warning)?
4. Does the load port (island mode) bond neutral to ground, i.e. is it a separately derived
   system (250.30; 702.7(B) sign)? Is open-phase protection provided in island mode (705.30(E),
   the 408.36(D) hold-down)?
5. Does the LOAD port have its own overcurrent protection rated for the load-port conductors
   (705.60/705.30), or should `ED-B-BACKUP-PANEL` take a 50 A main?
6. After an off-grid overload shutdown, is restart automatic or manual (702.4(A)(3))?
7. External RSD switch: normally open (ESS manual, QSG) or normally closed (Hybrid RSD Wiring
   Guide v1.0.3, factory jumper) on the current board?
8. Does the WallMount's breaker open both + and - (706.15(D)(1): both are ungrounded)?
9. The UL 9540 certificate naming 12kPV + one WallMount Indoor by model and count.
10. If the 12kPV itself fails with the grid up, does the LOAD port stay live?

## 13. Open

- EG4's ETL/UL 9540 certificate naming **12kPV + WallMount Indoor** by model and count.
- What EG4 means by the WallMount's "fire arrestors".
- Declare future storage on the Xcel interconnection application now.
- St Paul DSI's position on a UL 9540 3rd-ed. DC ESS listing.
- The declined gas detector and exhaust fan, if the owners revisit containment.
- A freeze drain-down plan (the battery cannot hold the house above freezing).
- A small LFP UPS for HA, the router and the leak valve.
- Meter the 12kPV's islanded idle and low-load efficiency, the alarms' standby and the
  duty cycles; the bridge margin is 1.67 kWh.
- Rheem: confirm the PROPH80 T0 RH120-M has no element (the Use & Care alarm table says
  "defaults to elements"; the wiring diagram lists none), and get a port drawing for the
  HydroBoost side connections (notes/water_service.md §1).
- Do HP2's three heads pair with HA's `gree` integration with the internet blocked?
- Gree: how long must the MUL24 warm up after a power cut before it runs? Do the 9k and 12k heads'
  exact models suit it (the compatibility chart uses other names)?
- Meter HP2's standby draw, and its draw with one head running.
- Test on site: HA stops while HP2 is shed; the grid returns; the Shelly reboots; a 12-hour outage.
- Xcel: the V2H interconnection exemption; CL320 meter-adjacent devices; declare V2H on the
  application.
- DSI: is the permit under the **2026 NEC** (Minn. R. 1315.0200; 230.85 is gone in 2026)?
  The detached-garage feeder grounding.
- EG4: is the GEN port rated 50 or 80 A? Neutral bonding with a truck's GFCI. Can a
  GridBOSS sit below a CL320 meter-main?
- Confirm the QL033Y hose adapter's thread; confirm the battery closet door's price,
  tempered label and rough opening at Menards.
