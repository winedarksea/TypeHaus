# Lighting

House facts that must stay true. Reasons and rejected options: `DESIGN-LOG.md`, same section titles.
`notes/lighting_layout_rules.md`, `notes/led_construction.md`, `notes/smart_home.md`.

## Files

- Instances: `plan/lighting_{basement,basement_stair,living,main,entry,second,attic,garage}.py`
  (editable, by zone; conventions in `lighting_basement.py`'s header). Every light names its
  switch(es) in `controlled_by`; 24 V runs name a `psu_ref`. The `ED-*-LT` fixtures live in
  `plan/mep_electrical.py`.
- Types: `plan/lighting_types.py`, `_decor.py` (not editable). **No mark letter is free** (I, O unused): a
  new type is a numbered variant; marks stay unique (E-602). Every type states `replaceable_lamp`; colour or
  tunable tape states `color_mode`/`cct_range_k`.

## Tape and drivers

- **Every tape segment is on a Class 2 driver <= 100 VA** (owner): 96 W Lotus SMT-024-096VTHV2 plus one controller
  per segment, **split a run rather than upsize**. Each driver is its own junction box.
- LED construction is derived (#137, `plan/led_construction.py`); 24 V leads off `LED-STANDARD`.
  **Every driver and controller must be reachable** (`electrical.led_gear_access`): the lounge/dining bank
  is surface-mounted on the study ceiling (owner). The hall cove is two legs (`LR-S-HALL-GAP`/`-GAP2`); a
  soffit run's ends snap to host edges only within 10".

## Conventions

- Smart switching is 10 D315S relays (exterior, plant, gym, lounge groups); everything else is plain; a
  controller-fed run's paddle is a hard off left on. ZEN32 keypad runs lounge scenes.
- Coves RGB+CCT (E4, ~102 lm/ft white: owner accepts), second-floor hall cove tunable (E6), garage linear
  RGBW (W). Under-cabinet is IKEA MITTLED (U1; U is the revert). Bath night light = vanity receptacle's
  guide light. Basement work light is the Q1 T8 strip on `CKT-LT-BSMT` (D is the revert).
  `advisory.room_illuminance` grades average lux; `[mep.illuminance_lux]` adds the gym.

## Layout

- Cans on row lines, one pitch per zone, joist mid-bays, over fixed work only; movable furniture gets a
  plug-in lamp (`plan/lamps.py`), **but no floor lamp where a can will do** (owner).
- A utility room has one fixture kind, one circuit, one switch group. Kitchen rows stand roomward of the
  counter edge, >= 18" off tall faces; utility tubes clear of bodies, hung services and the garage door's
  reach. `advisory.luminaire_placement`; its standing findings (closet PAX, mech plenum can) are knowing
  exceptions.
