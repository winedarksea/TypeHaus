# Second-storey study: two soffit sidewall supplies

`RM-S-STUDY2` takes two 75 cfm grilles, both 8x6 double-deflection with an opposed-blade damper
(`REG-T-HP-STUDY-SIDE`), both off `DU-S-HP-SOUTH` (owner, 2026-11-12). Since 2026-12-21 the duct runs
in `SF-S-STUDY-DUCT`, a low box over the way in (x 219.25–244, y 28–105.75, underside 94"), clear of the spiral.

- **`REG-S-HP-STUDY2`, east face**, at (244.5, 52), throwing east across the study under the gallery.
  A 6" round `DU-S-HP-STUDY2` joins the 10x6's east face to a 6"-to-8x6 straight boot.
- **`REG-S-HP-STUDY2-S`, south end**, at (226.5, 27.5). The 10x6 itself runs straight to it and necks
  onto the 8x6 grille. (A 6" round collar cannot stand in the end of a 6"-deep duct.) About 21" off the
  south wall and just west of `D-S-BALCONY`'s glass.

## Topology

```
18x8 DU-S-HP-SUP cap
  -> 18" flat-bottomed offset transition
  -> 10x6 DU-S-HP-SOUTH, x=18'-10 1/2", 99 1/8" storey, y=8'-4" to 2'-3 1/2"
       east collar            -> DU-S-HP-STUDY2 -> REG-S-HP-STUDY2 (75)
       top collar             -> DU-S-HP-STUDY-BOOT, 6" rise -> 6x12x6 boot -> REG-A-HP-STUDY (100)
       south end, necked      -> REG-S-HP-STUDY2-S (75)
```

## One air volume (2026-12-21)

The study is open to the attic study above. 250 cfm enters the one volume (150 low, 100 at the gallery
desk) and leaves through the cased `D-S-STUDY2`. No supply, size or total changed. What changed is
stratification: warm air collects under the ridge. In winter throttle `REG-A-HP-STUDY` first and keep
the two low grilles open; in summer do the reverse. There is no return at the top; if the gallery runs
hot in winter the cheap fix is a small fan, not a duct.

The soffit remains a lined enclosure, not an air plenum.

## Selection basis

Titus 300R is the performance basis, not a purchased product:
https://www.titus-hvac.com/file/1010/300.301Rperf_300_350_2017.pdf (H17, H22). The 8x6 row
at 78 cfm, 300 fpm core and zero spread lists 5/9/16 ft throw at 150/100/50 fpm. The 6" boot
carries 75 cfm at ~382 fpm.

**East grille:** a narrow eastward jet aimed slightly up toward the ceiling, ~6" over the face.

**South grille: a glass wash.** Spread the vanes east-west and aim them up, never straight at
`D-S-BALCONY`'s glass. The jet runs along W-S-C1, past and parallel to `D-S-PLANT`, never into
it. That is what makes the plant room's open-door summer fallback work: with the door held
open, this air reaches the plant room (`plant_room_moisture_budget.md` §6). Throw caveat: the
face is only ~21" off the south wall, so set it spread and up and confirm on site.

Catalogue throw is isothermal; balance each to 75 cfm and set vanes on site. Do not aim either
back toward `D-S-STUDY2`.

## Seasonal trim

One thermostat runs the whole zone and the study's own load is small, so the two OBDs are the
seasonal trim: close the south one down first (and see *One air volume*).

## Branch consequences

DU-S-HP-SOUTH carries 250 cfm (600 fpm in 10x6): 75 east + 75 south + 100 up to the attic
desk. System 1 stays at 750 and the air handler and
its return arithmetic are unchanged. `D-S-STUDY2` is a cased opening with no leaf, so the
two studies' 250 cfm leaves to the hall (`mep.door_transfer_air` passes the hall group).
