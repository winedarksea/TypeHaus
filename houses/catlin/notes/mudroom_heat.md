# Mudroom heat: the boot dryer

**House:** catlin
**Structure:** `RM-M-MUDROOM`, `APPL-M-BOOT-DRYER`, `ED-M-MUD-DRYER-RC`, `CKT-MUD-HEAT`, `AL-M-MUD-TEMP`
**Written:** 2026-12-26, by hand. No engine calculation is checked by this note.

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

| Dryers | Q | T |
|---|---|---|
| none | 0 | (-162 + 5,880 + 944) / 110.8 = **60 °F** (54-62) |
| one, 72 W | 246 | **62 °F** (58-64) |
| two, 144 W | 491 | **65 °F** (61-67) |

The ranges come from two separate estimates with different inside-wall losses. So the house does most of
the heating, and each dryer adds 2-3 °F. In a long outage, with the house at 60 °F and the basement at
50 °F, the room is (-162 + 5,040 + 800) / 110.8 = **51 °F**.

The room is a foyer, not a habitable room, so R303.10's 68 °F does not apply. No water pipe was found in
its outside walls.

## 2. The dryer

One **PEET Multi M06**: 72 W, two pairs, no fan, about $130. It starts whenever it has power, so a plug can
run it. The strong fan dryers stop on their own timers, and a plug cannot restart those.

- **On all year:** 72 W x 8,760 h = 631 kWh. A temperature cut-off would stop it drying in summer.
- **Placing it:** on the west bench, back vents clear, 2" off the wall, 6" clear above. If it stands in a
  tray, the lip must not cover the vents.
- **Safe for** leather and rubber, by PEET. The size, watts and ETL listing are a retailer's. **Get PEET's
  word that the M06 may run continuously.**
- **Smell:** dry boots smell less, and `REG-M-RET-MUD` keeps drawing the room's air to the ERV.

## 3. Wiring and control

- `CKT-MUD-HEAT` is its own 20 A circuit (main panel, slot 4), AFCI at the breaker and GFCI at the
  receptacle. It has room for a second dryer or a 1,000 W wall heater.
- An Eve Energy plug stays **on**. It gives Home Assistant the power reading and a way to turn it off.
- `AL-M-MUD-TEMP` tells Home Assistant the room temperature: notify below 50 °F.

**First winter:** read the sensor before adding a second dryer or a wall heater.
