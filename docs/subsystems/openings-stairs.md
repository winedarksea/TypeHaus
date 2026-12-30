# Doors, stairs and access

Read before you change this subject. Decision numbers point to `plans/01-decisions.md`.

## Shower doors

**A shower's door is `FixtureType.shower_enclosure`** (decision #152, `model/shower_enclosure.py`): `placeable_symbols/_shower_door.py` holds the one leaf-sector function (`resolve/shower_enclosures.py` record, BATH2's `door_swing_outline`); the record's `free_angle_degrees` (room face or body below the head) is graded by `code.MN_4714_0408_shower_door` against UPC 408.5's 22" opening, never IRC P2708.1 (struck in MN). A shower with no spec is UNKNOWN, a curtain N/A; the zone in front is `advisory.shower_door_swing`, since UPC 402.5 names only WCs and bidets.

**In plan a swinging shower door draws as a room door** (`door_strokes`): leaf at `leaf_width`, never past 90 deg, quarter arc, fixed glass beside it; strokes carry `role` so every writer and the canvas ink them as doors. The handle reaches only the clearance sector. Room doors are likewise drawn no further than 90 deg (`door_symbols`, `swingDoorSymbols.ts`); the authored stop still feeds the checks.

## Bypass doors

**A bypass pair hangs inside its frame** (decision #187): `resolve/geometry_bypass_doors.sliding_door_dimensions` feeds the 3D leaves, the plan symbol and the canvas; `Door.swing` names the front-lane (pull) side. Graded by `integrity.bypass_door_fit`; `advisory.closet_door_access` reads what stands within 18" of a closet's sliding, pocket or bifold door, and `advisory.trim_device_clash` freestanding bodies against door casings.

## Door sweeps

`swing_clearance` is one leaf; read every leaf with `resolve/mep_door_swing.door_leaves` (a French
pair and a four-panel bifold mirror it; a bifold's side is one panel, `width / DoorType.bifold_panels`).
`advisory.door_pair_swing` reports two doors whose leaves sweep the same floor. `Door.passive_leaf`
(a plan side, inert except on double_swing; the inspector's "Bolted side") leaves the bolted leaf
out of that one check.

## Leaf sides

**A leaf's side is authored as a plan word** (decision #182): `Door.hinge` / `Door.swing` /
`Window.hinge` take north/south/east/west, None is the default side; `resolve/opening_hand.py`
derives `ResolvedOpening.hand` and the `flip_hinge`/`flip_swing` signs. Never read the element.

## Attic access

**A truss attic is reached by an `AtticAccess`** (decisions #169, #173, `model/attic_access.py`):
on any storey, each attic region (flat ceilings under its trussed roofs,
`resolve/attic_regions.py`) over 30 sf at 30" needs a ceiling hatch; no stair counts, and a
truss roof with no ceiling is N/A. `resolve/attic_accesses.py` derives `ResolvedAtticAccess`
(chords, cut, R807.1 headroom from the chord bottom), voids the board, draws the kit and two
`attic_access_block`s. `code.R807_1_attic_access` FAILs one over a stair, fixture or body;
`code.R402_2_4_attic_access` grades a conditioned-side lid against `profile.climate` and the
fill; an attached garage's lid takes the R302.6 gypsum (`lid_material_ref`). The Glaser stack
stops at a truss layer's fill: the vented attic above is outdoors.

## Stair undersides

**A stair underside is derived from `Stair.underside_material`** (`resolve/stair_undersides.py`):
`stair_soffit` boards under each flight's rake and landing, plumb returns and free-side faces,
clipped at a ceiling over them, coated with the room's ceiling coat; `ResolvedStair.undersides`
bills in `[sheet_goods]` "stair soffit", beads in `[drywall_trims]`, and is overhead for R311.7.2.
A ceiling mount over an open well with no room ceiling hangs from the stair board above it
(`resolve/placeables.py`), past the lid of the stair it names in `serves_stair`; a recessed can
there clears that stair's framing (`electrical.ceiling_can_framing`).

## Stair stringer ends

**A stair's free stringer ends take derived boards** (decision #201): `resolve/stairs/stringer_ends.py`
(landing LVL, head block, foot ledgers), graded inside `structural.stair_stringer`; no carrier is UNKNOWN.
A straight flight names its own: `Stair.head_ledger` / `foot_cleat` (#206, `straight_ends.py`).

## Stair landing joists

**A U-stair's landing joists hang on their rims.** `resolve/stairs/landing_joists.py` sets the stations
(room for the last hanger; 2" apart back to back on a shared rim) and cuts each end to the rim's face;
`joints/landing_hung.py` hangs it: LUC, or an L70Z in the corner where the member is deeper than the
rim. A wall-fastened joist and an end on a post keep that. Graded in `structural.landing_rim_support`.
A member no catalog hanger fits bills `NO PART FOR <size>` (`joints/authored.NO_PART`) and FAILs there.

## Stair boards along walls

A landing rim, end joist or stringer ledger flat on a wall takes a row of fasteners, not a
hanger. `joints/stair_ledger.py` gives each its stations (studs, or anchors into concrete), the
loads (`stairs/stringer_loads.board_loads`) and the maker's row (`hardware/ledger_rows.py`);
the take-off and `structural.stair_wall_fastening` read it. A board on concrete is resolved
treated. No row is UNKNOWN and bills nothing.

## Spiral stairs

**A spiral stair is a bought kit off one `SpiralSpec`** (decision #177, `Stair.layout="spiral"`):
checks measure `ResolvedStair.spiral` (`resolve/stairs/spiral_geometry.py`), never its solids
(`spiral_solids(stair)`, `spiral_stair_*`). Graded by `code.R311_7_10_1_spiral_stair` (headroom
plumb from the nosing line, 6'-6", its own platform included; the foot's clear way and quarter-circle
landing, past walls, posts and furniture, `spiral_foot.py`) and
`structural.spiral_column_bearing`; the straight-flight rules are N/A. Billed whole in
`[stair_kits]`.

**A kit may end at a landing, not a floor** (decision #242): author the landing as ordinary decks at the
platform's level and the flight that goes on from it as an ordinary `Stair` with both elevations.
`resolve/stairs/spiral_landing.spiral_landing` finds them by geometry. The spiral rule then grades the
whole landing (size at each onward flight, headroom, open edges) and each flight keeps its own riser limit.

## Stair elevations

A stair that states no elevations runs finished floor to finished floor; authored ones win. A head nosing takes the flight's tread stock.

## Attic access, rafter ceilings

An `AtticAccess` under a rafter-framed ceiling is graded for R807.1 (`resolve/attic_regions.rafter_attics`); R402.2.4 still reads UNKNOWN there.

## Exterior door parts

Exterior door sill parts default to None (UNKNOWN); the preset is `SILL_PARTS_SURESILL_ENDURA` (`docs/library-presets.md`).

## Railings on a surface

`Railing.surface_post_mount` (`SurfacePostMount`) states the bearing under each surface post; rails still follow the nosing line.

## Door and window motion

`resolve/opening_motion` is the one derivation of what moves (model.json `motion`): leaf boxes read off the
drawn parts, joints, and a pocket's `pocket_cavity`, which a simulator leaves open in its wall. World plan
frame, z up, metres (hinge ranges in degrees), 0 = closed; a positive value turns by the right-hand rule
about `axis`, or slides along it. A child's `pivot` and `axis` are stated in the world closed pose and move
with its `parent`; `ratio` = child value / driver (`follows`) value. A leaf's `modes` are alternatives (a
tilt-turn sash: `turn` or `tilt`, one at a time, changed only from closed). `nominal` marks an assumed
limit: the tilt angle, and the default 90 degrees where no stop is authored. Boxes are square-edged and
gapless, so do not collide a leaf with its own frame, a French pair with the drawn centre `mullion`, or
slider panels with a drawn centre `sliding_stile`. Overhead doors carry `not_modelled`.

## Stair well linings

A wall's board stops at its plate, so a stair well shows bare joist ends unless `FloorOpening.lining` closes
the band (`resolve/opening_lining.py`). Draw the outline on the finished faces of the walls below; the framing
steps back by the lining. `unlined_edges` skips an edge that another deck or a stair fills, and a level deck
filled into the well cuts the board by itself. `integrity.stair_well_lining` FAILs a STAIR opening left
bare in a floor that has a `ceiling_below`.

## Windows in a solid leaf

`DoorType.lite_row` (`model/lite_row.py`) cuts equal lites into a solid swing or sectional leaf,
one per equal bay. `glazed` is the whole leaf in glass; the two are exclusive. Frames ride in the
`leaf` part (door finish); the pane is part `lite`, material `glass`, so doorway re-seating leaves
it alone and checks that read `glass` parts do not see it.
