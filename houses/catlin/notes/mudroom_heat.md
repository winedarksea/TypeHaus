# Mudroom heat: towel warmer and boot dryer

**House:** catlin
**Structure:** `RM-M-MUDROOM`, `APPL-M-TOWEL-WARMER`, `APPL-M-BOOT-DRYER`, `ED-M-MUD-HEAT-SW`,
`CKT-MUD-HEAT`, `AL-M-MUD-TEMP`
**Written:** 2026-12-29, by hand. No engine calculation is checked by this note.

Heat pump 3 heated only this room, its closet and the mechanical closet. It is gone, and no head or
register replaces it. The three rooms are in `EQ-M-HP2-LIVING.zone_rooms` for **load only**: their loss
is carried by the rooms around them.

## 1. How warm the room stays

At steady state the heat gained from the rooms around it equals the heat lost outdoors:

    T = (10.8 x T_out + 84 x T_house + 16 x T_basement + Q) / 110.8

| Term | Btu/h·°F | From |
|---|---|---|
| to outdoors | 10.8 | HP3's old zone: 918 Btu/h / 85 °F, its air share included |
| to the 70 °F rooms | 84 | inside walls and door 53, ceiling 16, extract air and the transfer grille 15 |
| to the basement, 59 °F | 16 | floor |

Doors shut, -15 °F outside:

| On | Q, Btu/h | T |
|---|---|---|
| nothing | 0 | **60 °F** (54-62) |
| towel warmer, 150 W | 512 | **65 °F** |
| warmer and boot dryer, 186 W | 635 | **66 °F** |

The house does most of the heating. In a long outage both are dead (not on the backup panel) and the room
falls to about **51 °F**. It is a foyer, so R303.10's 68 °F does not apply. No water pipe was found in its
outside walls.

The closet's bypass leaves leak enough that the boot dryer's heat is counted with the room's.

## 2. The units

**WarmlyYours Infinity TW-F10BS-HP**, brushed, 150 W, about $415. North wall, above the bench's corner,
foot 36" off the floor.

- Hardwired through its lower right standoff, the power leg. **No wall box:** the cable comes out of a hole
  drilled through the 2x10 backing, and the splice is pushed into the leg (manual pp. 10-11, an ETL-listed
  method). Leave a tail of cable there at rough-in. Lit rocker under the right upright: **leave it on**.
- cETLus, GFCI required. Surface 100-140 °F by the maker; limiter 167 °F.
- About 0.9" to the corner shiplap and to `D-M-MECH`'s casing. The maker's FAQ asks 4" from surrounding
  fixtures. `D-M-MECH` moved 3" east to get this much.
- Someone sitting at the bench's north end has it at their shoulder.
- **Before the leg is pushed home:** switch the power off and on with the rocker on. It must start heating.
- **At install:** check the anchors (568 x 388 mm) against the unit, and the 24.25" width against the wall.

**PEET Original M97**, 36 W, about $60, on the mud closet floor. No switch or timer. **Order M97**; the
M07F has a timer and will not restart from a plug. Keep its back vents 2" off the wall and 6" clear above.

## 3. Wiring and control

- `CKT-MUD-HEAT`: its own 20 A circuit (main panel, slot 4), AFCI and GFCI at the breaker. Room for a
  1,000 W wall heater later.
- `ED-M-MUD-HEAT-SW`, a Leviton D315S (Matter) on the switch plate by the closet, feeds the warmer.
- The boot dryer plugs into an Eve Energy in `ED-M-LIVING-RC9` (`CKT-RC-MAIN`).

Home Assistant runs both together:

| Start | Stop |
|---|---|
| paddle or app | after 3 h |
| `AL-M-MUD-TEMP` below 62 °F | above 65 °F |
| — | notify below 50 °F |

The temperatures and the 3 h are starting values. With HA down the paddle still works the warmer; it
stays on until pressed off.
