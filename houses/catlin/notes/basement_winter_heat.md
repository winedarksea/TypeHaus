---
title: "Basement winter heat: the unheated rooms and the HPWH's chill"
applied_to:
  - equipment: EQ-B-WH
tags:
  - hvac
  - water-heater
source:
  - plan/mep_hvac.py
---

# Notes

Written 2026-11-09; **amended 2026-12-21 (tank un-ducted in the hall niche)**. Winter only. Target about 65 F with the house at 70 F; low 50s is too cold.

`RM-B-WORKSHOP` has no heat source. Until 2026-12-21 it was two rooms, the furnace room
("mech" below) and the workshop. A hand-built room model of those two (assumed U-values; not
derived by the engine or measured) put them at about 53-56 F and 57-60 F with the tank then in
the furnace room. The largest single term was the tank's chill, about 1,100 Btu/h
averaged, more than the mech room's envelope loss.

Check on that term: 60 gal/day x 8.34 lb/gal x 80 F rise = 40,000 Btu/day delivered; at COP
about 3, two thirds comes out of the air: 26,700 Btu/day, 1,110 Btu/h. The 80 F rise is an
assumption.

**Decision (owner, 2026-12-21).** `EQ-B-WH` stands in a niche open to the stair hall, in the old
stair-foot bath's footprint, un-ducted. Its chill lands in the hall, as it did when both air
connections were ducted there (2026-11-09 to 2026-12-20), so the table below is unchanged and was
not recalculated. The niche is in HP2's zone. Layout, Rheem's clearances and field holds:
`notes/water_service.md` §1.

**Expected, doors closed, from the same two-room model (one room now; expect a figure between
the columns):**

| outdoor | workshop | mech |
|---|---|---|
| -15 F | 59 F | 61 F |
| January | 62 F | 64 F |
| March | 64 F | 65 F |

These are estimates on assumed U-values. The closest they come to the target is about 5 F short
at -15 F. The whole chill lands in the hall, and none in the
workshop. Nothing in the model
grades this; it has not been measured.

## Air: un-ducted in the hall niche (read 2026-12-21)

AP22654 Rev 01 p.9 and Rheem FORM 07.25-RH-PIHP-SC-SO-SS p.3: not ducted, "Larger than 700 ft3
... No additional ventilation needed"; p.8 counts unoccupied air only.

| space | clear, off the model | area | volume at 8'-0 15/16" |
|---|---|---|---|
| hall, stair foot to the bath | x 170 1/4"-212 3/4", y 158 1/4"-312 3/8" | 45.5 sf | 367 ft3 |
| lobe at `D-B-SHOP` | x 123 1/4"-170 1/4", y 158 1/4"-216" | 18.9 sf | 152 ft3 |
| niche | x 123 1/4"-163 3/4", y 216"-259 1/8" | 12.1 sf | 98 ft3 |

That is 76.5 sf and 617 ft3, about 597 less the tank: **under 700 alone.** The open air over `ST-B2M`
brings it to about 828 ft3 net, and the leafless `D-B-GYM` (20 sf) adds the gym's 2,319 gross; the
stairhead is also open to the main floor. **PASS on connected air.** Rheem has no rule for a
doorless niche, so counting connected spaces is our reading; read as a small room instead, the
niche's ~27 sf open side exceeds the 3.25 sf louver area (the manual says 1.5).

- **Hold:** a door on `D-B-GYM`, the stairhead or the niche reopens this.
- **Commissioning:** if the hall drops more than 15 F during heating (p.9), duct the exhaust away;
  one duct is allowed in "any size room" with an 18 in2 door gap.
- **Filter.** The intake is the tank's lid (74 3/16"). Rheem wants 6" over it: 80 3/16". The hot
  trunk crosses beside it at 86".
- Keep dust, finishing work and solvent away from the tank: p.7 wants a "clean dry area", free of
  flammable vapors. The niche is walled off from the workshop.

With its air in the hall the tank takes roughly 1,100 Btu/h of assumed average extraction from
the stair hall; the stair heat pump must replace that heat in winter. This improves access to a
heated air volume but does not create heat or prove the unheated workshop reaches 65 F.
The room-temperature estimates above have not been recalculated.

Sources: [AP22654 Rev 01, pp. 7-17, 26](https://media.rheem.com/media/uploads/iat/sites/36/2022/09/AP22654-Rev-01-Manual-THOR-Ph2-UC-Manual_2022-1.pdf)
and [Rheem plug-in specification, pp. 2-3](https://media.rheem.com/blobazrheem/wp-content/uploads/sites/36/2024/12/Plug-in-with-HydroBoost-and-LeakGuard-Spec-Sheet.pdf).
