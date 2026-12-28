# Leak detectors (2026-11-08)

HA observes; nothing depends on the Zigbee sensors. **Plant-room exception, owner
2026-11-11:** the manually filled reservoir uses one wired WaterWatcher floor probe
to stop both pump circuits, plus automatic M8000-NO/RIBU1C low-water permission.
`AL-S-PLANT-LEAK` still only notifies; see
[reservoir safety and commissioning](plant_reservoir.md).

## Product

**SONOFF SNZB-05P**, Zigbee 3.0 water-leak sensor (`PROD-SONOFF-SNZB-05P`, retail, no quote):
48 x 48 x 21.6 mm, one CR2477, -10..60 C, contacts on the underside plus an optional cable
probe. Why this one:

- **Radio already in use.** The house runs Zigbee on the second ZBT-2 under ZHA (these
  sensors are what it is there for). No new dongle, no vendor app, no cloud;
  ZHA exposes `water_leak` and battery. Matter-leak sensors are rare and Thread is the other
  ZBT-2's.
- Cheap enough (~$10-16) to put one at every wet point.
- Battery: CR2477, years of life; HA alerts on low battery (automation below).

## Where (`AlarmKind.LEAK`, tags `AL-*-LEAK`, floor points; no circuit)

| Tag | Room | Risk |
|---|---|---|
| `AL-B-WH-LEAK` | RM-B-STAIR | HPWH (`EQ-B-WH`), beside the HydroBoost riser foot (drain valve, cold inlet), at (153 1/2", 227") in the niche; moved with the tank 2026-12-21 |
| `AL-B-HDR-LEAK` | RM-B-WORKSHOP | hot-water header, floor below it at (112", 206"), workshop face of `W-B-HALL-W`; moved with the header 2026-12-21 |
| `AL-B-UTIL-LEAK` | RM-B-WORKSHOP | utility sink, the ERV/WH condensate receptor |
| `AL-B-SUMP-LEAK` | RM-B-WORKSHOP | sump pit overflow (sealed lid), south of the pit |
| `AL-B-MAIN-LEAK` | RM-B-STAIR | main shutoff `PA-B-MAIN-SHUTOFF` (water entry) |
| `AL-B-BATH-LEAK` | RM-B-BATH | basement lav, WC and shower (the bath north of the sauna since 2026-11-25), floor point (148 3/16", 103") between the vanity and the WC against `W-B-SA-N` |
| `AL-M-LAUNDRY-LEAK` | RM-M-LAUNDRY | washer tower, gap beside it (no drain pan) |
| `AL-M-KITCH-LEAK` | RM-M-LIVING | sink base floor, 4 1/2" (cabinet bottom): sink, disposal, dishwasher hoses |
| `AL-M-BATH1-LEAK`, `AL-M-BATH2-LEAK` | main baths | lav/WC; tub side in BATH2 |
| `AL-S-BATH1-LEAK`, `AL-S-VANITY-LEAK`, `AL-S-SUITEBATH-LEAK` | second-floor baths | over finished ceilings |
| `AL-S-PLANT-LEAK` | RM-S-PLANT | 10 gal reservoir: notifications supplement wired leak cutoff and automatic low-water pump permission |
| `AL-A-STUBATH-LEAK`, `AL-A-STUDIO-LEAK` | attic | guest bath, studio bar sink |

16 sensors. Instances are in `plan/smart_home.py` (basement, main, second) and
`plan/electrical_attic.py` (attic). An `Alarm` has no product field, so the product is this
table and `SMART_HOME_PRODUCTS`. The estimate counts them: 16 x `ED-T-LEAK-SNZB05P` in
`[placeables]`, $192-352 material and $0-80 labour before tax, an estimate
(`prices/2026-10-30-fixtures-1.toml`), so they take no `[allowances]` row. Positions are the nearest clear floor point to the
fixture; shift on site to the lowest point of the floor.

## Sump high water (not a Zigbee sensor)

`AL-B-SUMP-HIGHWATER`: SJE Rhombus Tank Alert AB, order **TA AB-01HAUX** (the dry contacts are
a factory option). Stand-alone: horn and float, no HA needed.

- **Power:** 120 VAC cord into `ED-B-SUMP-RC`'s free half (`CKT-SUMP`), with a 9 V battery for a
  GFCI trip or an outage. Buy the battery; change it when it chirps.
- **Float:** through its own sealed grommet in the lid (radon), tethered above the pump's start
  level and below the -124 7/16" relief. Set the height on site and lift it to test, each spring.
- **HA:** the NO contact to a dry-contact input. Notify only.

## Not covered, on purpose

- The dishwasher alone: the sink-base sensor shares its drain and inlet. LG's own float switch
  is the primary protection.
- Heat-pump condensate: the HP1 air handler (attic/second) and ERV condensate leave through
  `FX-B-UTIL-SINK`; its sensor is the catch.
- Roof/gutter, hydrants and the court's drainage are outdoors and not a sensor's job.

## HA setup (owner)

1. Pair each to ZHA (hold the button 5 s); name `binary_sensor.leak_<tag>`.
2. One automation: any leak `on` -> persistent notification + phone push (companion app, local
   notify) + the Reolink chime/HA speaker; reminder every 30 min until `off`.
3. Battery < 20% -> notification; check all 16 each spring.
4. Zigbee reach: end devices need a mains router, and the house has none (the cove
   controllers are Matter since 2026-12-26). Owner, 2026-12-26: wait until installed. After
   move-in, test each sensor where it lies (LQI, and a wet-probe alert), the ones far from the
   basement ZBT-2 first (main, second, attic, north basement). Buy **mains Zigbee plugs** (any
   ZHA-supported plug on an unswitched outlet) only where the signal is weak.
