# Basement

House facts that must stay true. Reasons and rejected options: `DESIGN-LOG.md`, same section titles.
Live numbers: `haus check houses/catlin --only all`.

## Concrete

- `GARAGE_ICF_6` is BuildBlock BB600. Mudsill and gasket are derived (`resolve/sill_solids.py`), billed
  on the return; a wall framed on a pour bills its sill once, as its `pt-syp` sole plate.
- The band-centred house strips sit 1/16" inboard so 2" <= P <= T holds (`bearing_wall_footing`).
  Every FT-B-* is 25" wide (IRC Table R403.1(1), `structural.footing_size`): 25x10, 25x15 under
  S1..S4 (tops held).
- `PT-BW-W`/`-GW`/`-PE`/`-PNE` are `PIER_CONCRETE_14` on a (6) #5 cage (`PIER_CAGES`).

## Basement

### Slabs and foundation walls

- Basement slab: 2" XPS at **>= 25 psi**. Detached garage slab: 1" at **40 psi** (a wheel is a contact
  patch). Nothing grades the garage number (`conditioned=False`). **A psi change is not priced**: the
  `xps` tag has no compressive field and prices key on thickness only.
- Foundation walls compose `library/FOUNDATION_WALL_{8,12}_XPS4_CORE` plus a house skin; do not let
  the core drift between variants.
- **Waterproofing, not dampproofing** (Minn. R. 1309.0406 deletes IRC R406.1): 60-mil self-adhered
  rubberised-asphalt sheet at 0.05 perm (Bituthene 3000; Polyguard 650 / MiraDRI 860 equals);
  insulation over it. `code.MN_1309_0406_waterproofing` grades the material.
- **The wall dries inward only: no poly, no vinyl wallpaper in the basement.**
- **No dimple mat or protection course** (nothing can fasten outboard of the XPS). Drainage is
  modelled stone (`FootingBedding.wall_column`: 16" of #57 on the house, 12" on the court's W2/E2/S
  heels, to 12" below strip grade) with the over-dig `plan/earthwork.py` `EX-HOUSE`, billed in
  `[excavation]`. 16" because R405.1 wants 12" past the footing edge
  (`code.R405_1_foundation_drainage`). Do **not** author a perimeter `FrenchDrain` (bills the stone
  twice). No Form-A-Drain (keeps the bed dry); no XPS under a footing.
- **Backfill in <= 8" lifts, light plates within 3' of the foam, only once the deck braces the wall tops**
  (R404.1.7; `insp/foundation_backfill`).
- **The cut is a presumed OSHA Type A** (3½' plumb toe, 3/4:1; lip 5" inside the lot,
  `integrity.excavation`); a B or C soils report means shoring, not a flatter slope
  (`notes/foundation_aggregate_and_backfill.md`).
- No membrane on the court walls (`W-SG-*`), deliberately: they enclose no interior space and get
  drained backfill; sliding is graded on the closed loop (`retaining_system/W-SG-ARCH`).
- Skin: `BASEMENT_12`/`_8` cover XPS with 1/8" `foundation-coating-acrylic-tinted` (Tuff II, Concrete
  Grey, owner) from 6" below grade to the wall top (`Layer.extent` off `GRADE`). It is the above-grade UV
  and impact skin only. **Do not revert to `foundation-protection-panel`** (unpublished permeance ->
  condensation UNKNOWN).
- `W-B-S1`/`S4` use `BASEMENT_8` (no stucco). Court segments carry no skin (XPS sits in `W-B-BRICK`'s
  vented cavity).
- Only `W-B-E1`/`E2` are 12" pours; **E1 cannot thin** (the fireplace brick bears on it;
  `notes/east_breast_bearing.md`). The other nine are 8" with #5 @ 41" (IRC Table R404.1.2(8)): do not
  retype to 12" without cause (`structural.foundation_unbalanced_fill`). `W-B-STR`/`STR3` and the x=18'
  line are 2x6 stud walls (#112): no interior pour is left.
- `N-B-BRICK-W`/`E` sit on the bare XPS (`inch(-4.06)`); veneer cavity 1.94" (R703.8.4 min 1"). **Never
  re-strike off a parge face.** Walls align on `face("concrete-ext")`
  (`notes/basement_to_framed_wall_detail.md`).

### Sauna (`RM-B-SAUNA`)

Clear x 122½"..210", y 9¼"..90¾", ceiling 84 1/16" AFF. Seating in `plan/sauna.py`, types
`plan/sauna_types.py`, `notes/sauna_seating.md`.

- Two 80 9/16" x 28" decks on the west wall (upper bench 42", lower 24" with the recliner), a 14x10x12"
  step, floor drain and heater (US Harvia HPCS11U1H/PC110E, 10.5 kW, SE corner) in the east aisle. No
  shower: the rinse is the bath's.
- `D-B-SAUNA` swings out to the gym. **`W-B-SA-N` is the bath's wet wall**: glass-mat on the bath face;
  drains, vents and condensate rise in its bays. `PR-B-COND` and `-HP2-GYM` end in a 9" air gap over the
  floor drain.
- Vents: `REG-B-SUP3` (ceiling hatch over the heater) and `REG-B-EXH2` (low west wall), house-local
  ProSaunas types; sealed door, balanced. Lighting: two tapes at 16" AFF, one switch.

### Bathroom (`RM-B-BATH`)

North of the sauna. Clear x 120¼"..212¾", y 100"..153¾", ceiling 84 3/16" under the service cavity.

- `D-B-BATH` (32" privacy swing at `W-B-BT-N`'s west end) hinges west and swings **out** into the lobe.
  **Open, the leaf crosses `D-B-SHOP`'s RO: owner accepts.** Its king is ¼" from `DU-B-ERV-R-BATH`: move
  neither alone.
- South wet wall west to east: SEKTION 24 lav (132½"), Drake WC (160½"), 36x36 neo-angle pan SE (pivot
  door hinged left at north end). The WC corner is 1.1" into the door's 24" front zone (advisory).
- The valve shares the 198¾"-211¾" bay with the condensate drops (hot at 206¼", cold one bay west,
  bores `stud-005`). One 3" `PR-B-SAUNA-DRAIN` from x=172" west; individual vents onto
  `PR-B-SAUNA-VENT`. **Keep 24" clear round `CO-B-SAUNA-HEAD`** (172", 141½").
- **`PA-B-BACKWATER`** (3'-6", 15'-4⅝") guards every basement fixture; no upstairs drain passes it. The
  utility sink joins upstream of it. Keep its 20" x 12½" floor lid clear, and clean the flap yearly.
- Surround `WP-B-BATH-SURR` (QWALL-2 on glass-mat). Exhaust `REG-B-EXH1` on its own radial by the
  shower door.

### Water heater niche and hall

- `EQ-B-WH` stands at (143½", 243"), part of `RM-B-STAIR`, open south. **Never put a door on the niche,
  the stairhead or `D-B-GYM`** without `notes/basement_winter_heat.md`: Rheem's 700 ft3 is met only by
  counting connected air (our reading). `ED-B-WH-RC` behind the tank; risers in `W-B-BA-E`;
  `PA-B-WH-XTANK` SE corner. The relief pipe and condensate end over `FX-B-UTIL-SINK`. A child gate (backed
  by `BK-B-STR2-GATE`/`-BA-E-GATE`) may be open bars only, south of the expansion tank's edge (y=217").
- The hall runs from the stair foot to the bath door and widens west into a lobe: `W-B-HALL-W` on
  x=10'-0" (kept out of the stair line's module), `W-B-BT-NW` a 2" stub, `W-B-BA-E` hall face
  x=14'-2¼". Circulation: stair -> hall -> gym -> `D-B-PLAY`, and hall -> `D-B-SHOP` (3'-0", the
  equipment route). No doors through a concrete pour.
- `D-B-GYM` is a 36" doorless RO with a mat reducer on `W-B-CS2`; `FT-B-CS2` stops short with a 20" slab
  bridge (`params/foundations._START_EXTENSION`).
- **The furnace room and workshop are one room**, `RM-B-WORKSHOP` (nine Q1 strips on one 3-way group).
- `W-M-CLN2`/`W-M-CLN` stack on nothing; `W-M-CLN2`'s load goes into the deck by two
  `JoistReinforcement` blocking entries at y=**217"** (not 216") which **must stay last** in
  `_WEST_FLOOR_REINFORCEMENT`.
- `RM-B-STAIR` covers the hall ceiling, so `mep.run_in_finished_volume` grades pipes there.
  `RM-B-STAIR.exposed_services` accepts `DU-B-ERV-R-GYM`, `-BATH`, `PR-B-SAUNA-VENT`, `PR-B-HW-SUITE`
  (held to 6'-8"); **do not re-box** without re-reading it.
- Lighting/outlets: three CAN4 on `CKT-LT-BSMT`; **keep the middle one at y=15'-0"**.
  `ED-B-WORKSHOP-SW` and `ED-B-HALL-RC1` (NEC 210.52(H)) share a bay of `W-B-HALL-W`; nothing enforces
  either. `ED-B-GYM-RC1`/`RC2`/`RC8` on the gym face: check a device's side by eye
  (`electrical.receptacle_spacing` ignores side). `EQ-B-HP2-GYM` at 6'-10" AFF on `W-B-CS` (owner),
  plate `BK-B-CS-HP2-GYM`; Gree clearances are a field hold.

### ST-B2M handrails

The owner's titanium (`RAILING-INT-TI-HANDRAIL-42`, `plan/titanium_types.py`), 42 mm on stock 316
fittings, both ends returned to the wall (R311.7.8.2). **Every wall handrail stands >= 2 3/8" off its
finish face** (`code.R311_7_8_2_handrail_wall_clearance`). The W rail stops at 26'-7¼" so its return lands
on `W-M-STRW`'s studs. `notes/titanium_handrail_backsplash.md`.

### Under the stair

Storage is part of `RM-B-STAIR` (no separate room). `D-B-CLOSET` (32", 6'-0" head,
`DT-INT-CLOSET24` is 2'x6') is the only way in and the full-height way to `PA-B-MAIN-SHUTOFF`.

- Two Q3 lampholders on a switch plus `ED-B-CLOSET-GFCI` (load side covers the receptacles; no check sees
  them). Underside gypsum is `ST-B2M.underside_*` (`notes/stair_underside.md`).
- Stair lights: two cans in ST-M2S's landing underside (owner).
- `W-B-WELL` gives the well partition faces only; `resolve/stairs/u_split.py` and `well_wall.py` frame
  it. **Never add a `FramingSpec` to `STAIRWELL_PARTITION_4H`'s structure layer.** Its thickness is locked
  to `StairFramingStandard` (4½"); its north end is `open_end` on `N-B-CL-NE`.
- `W-B-STR3` is `STAIRWALL_INT_2X6_BRG_UNDERSTAIR` (Type X, R302.7): **do not retype it back** (the check
  passes on the room label, but the fire reason stands).
- **Do not author `Room.ceiling` or a `Soffit` under the arriving flight** (the rake is real; an authored
  ceiling would FAIL R305.1.1).

### Dry-fire lane (required, owner)

`CZ-B-DRYFIRE` reserves x=40.5..68", y 8 1/16..411 5/8", slab to **72" AFF**. **The owner's minimum is 10 m x 6'** (10.25 m usable today). Anything crossing keeps
its wrapped envelope above 72"; keep fixed furniture out of the inverter working space (held as drawn: `CZ-B-HELD-INV`).
`PR-B-ERV-COND` falls by gravity to `FX-B-UTIL-SINK`.

### Engine behaviour to rely on

- `illumination._gypsum_finishes` matches every `gwb*` tag. `topology._through_pair` prefers a
  continuous bearing pair at a four-way node.
- **A new `FoundationWall` assembly tag steps S-100 down to 1/8"** (the schedule column is nearly full).
