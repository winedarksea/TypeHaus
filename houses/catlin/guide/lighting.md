# Lighting

House facts that must stay true. Reasons and rejected options: `DESIGN-LOG.md`, same section titles.

- `plan/lighting_{basement,basement_stair,living,main,entry,second,attic,garage}.py` — `# haus: editable`
  luminaire/LED-run/control *instances*, split by zone (2026-10-31; `lighting.py` was 1,741
  lines; conventions header in `lighting_basement.py`; `basement_stair` is the hall, lobe and bath). `living` is RM-M-LIVING (lounge,
  dining, kitchen); `main` the pantry, bedroom, study and baths; `entry` the mudroom, closets,
  north entry and hall. Every light names its switch(es) in `controlled_by`; 24V runs name a
  `psu_ref` instead of a circuit. The `ED-*-LT` fixtures still live in `plan/mep_electrical.py` — they were
  re-typed in place from the old generic `ED-T-LIGHT` so their uids (and IFC GlobalIds)
  survived — and each is one corner of a grid completed here.
- `plan/lighting_types.py` + `plan/lighting_types_decor.py` — the `LuminaireType` catalog (NOT
  editable: `frozenset` again). Letters A…Z with `I` and `O` never used (they read as
  digits); `Y` (laundry track) and `Z` (candle sconce) are taken, so **no letter is free**
  and a new type is a numbered variant of its family (`A4`, `E4`-`E6`, `J2`, `P6`, `Q1`,
  `Q2`, `U1`…). Marks must stay unique; the E-602 schedule is keyed on them. Every type
  states `replaceable_lamp` (and `lamp_base` where it has one); coloured or tunable tape
  states `color_mode`/`cct_range_k`, with `cct_k` the white channel or warm end. Also holds
  the 24V supplies and the switch types. **Every tape segment is on a Class 2 driver
  (<= 100 VA)**: the tape is unlisted, so the supply is the certified part (owner,
  2026-10-31). Coloured/tunable runs (E4, E6, W) take one 96 W HLG-100H-24A plus one
  controller per segment (`ED-T-LT-CTRL-5IN1` indoors; the garage's `ED-T-LT-CTRL-MATTER`
  GL-C-208M in a vented NEMA 4X box, 2026-11-07); split a run rather than reach for a bigger driver.
  Every HLG-100H-24A takes a RACO 232 AC splice box (`PSU-96-WE.parts`, drawn with the driver). **LED construction is derived (decision #137, `plan/led_construction.py`):** each strip type's `LedStrip` (datasheet widths; E4 12 mm, E6 10 mm, MITTLED filled as modules) builds its section, the garage W tube sits in QSG-3211 (mark E's DI-CHB-S2 is catalog-only), and the 24 V leads are derived off `LED-STANDARD` (18/16/14 AWG, 3%). **Every driver and controller must be reachable** (`electrical.led_gear_access`): the lounge/dining bank is surface-mounted on the study ceiling's east half (owner, 2026-11-17), `ED-M-BATH2-PSU` on the laundry ceiling across W-M-BA2E. Hand oracle: `notes/led_construction.md`. The
  hall cove is two straight legs (`LR-S-HALL-GAP` west to y=22'-4", `-GAP2` east to the 27'-6"
  bulkhead), drivers and controllers in RM-S-NCLOSET; a soffit run's ends snap to host edges only within 10".
- **Lighting conventions (2026-10-31 review, trimmed 2026-11-03; `DESIGN-LOG.md` "Lighting
  review", "Smart-switch reduction"):** smart switching is 10 D315S relays (`ED-T-LEV-MATTER`)
  on exterior, plant, gym and the lounge's accent/day/peninsula groups; every other
  control is plain, and a controller-fed run's paddle is a hard off left on. A ZEN32 keypad
  runs the lounge scenes (coves via their controllers); scenes live in `notes/smart_home.md`.
  Coves are RGB+CCT (E4, SLL COB ~102 lm/ft per white channel: no 12 mm RGB+CCT tape reaches
  250, owner accepts, 2026-11-07), the second-floor hall cove tunable (E6), the garage linear
  RGBW (W, white 3000 K, `color_temp` pinned warmest). Kitchen under-cabinet is IKEA MITTLED (U1; mark U the revert). A bath's night
  light is its vanity receptacle's dusk guide light (`ED-T-LEV-GFCI-GUIDE` GFNL2-W, or the
  T6525-W where the breaker is the GFCI). The conditioned basement's work light is the Q1 T8
  strip on `CKT-LT-BSMT` (off backup); mark D is the revert.
  `advisory.room_illuminance` grades average lux; `[mep.illuminance_lux]` adds the gym.
- **Lighting layout (2026-11-23 review; `notes/lighting_layout_rules.md`, `DESIGN-LOG.md`
  "Lighting layout review"):** cans sit on row lines and one pitch per zone, in joist mid-bays,
  over fixed work only; movable furniture gets a plug-in lamp (`plan/lamps.py`, types in
  `plan/lamp_types.py`, switched at the lamp, not counted in lux), but no floor lamps where a
  can will do (owner, 2026-11-24: the lounge puzzle-table day pair, a generic 2x2 in BED1-3).
  A utility room has one fixture kind, one circuit and one switch group. Kitchen rows stand roomward of
  the counter edge and >= 18" off tall faces; utility tubes run over aisles, clear of bodies,
  hung services and the garage door's reach. `advisory.luminaire_placement` grades the body,
  service and door rules; its standing findings (closet PAX faces, the mech-room plenum can)
  are knowing exceptions, commented at the fixture.
