# Envelope: walls, roofs, openings in the skin

Read before you change this subject. Decision numbers point to `plans/01-decisions.md`.

## Structural sheathing

**Structural sheathing is laid sheet by sheet off one `SheetLayoutStandard`** (decision #146,
`model/sheet_layout.py`): stage `sheet_layout` joins collinear faces into runs, reads backing
off members, rims, deck edge and sill solids, and walks columns from the `sheathing_through`
end into `ResolvedModel.sheet_layouts` (`resolve/sheet_layout*.py`); `centre_cladding` lays an
exposed panel (cladding) run from its centre instead, equal end columns. Graded by
`structural.sheathing_edge_support` (vertical joints) and `bracing_eval` item 8 (horizontal);
`takeoff/sheet_goods.py` counts sheets off the pieces (`takeoff/sheet_packing.py`). Every
envelope layer bills off its own polygon (`resolve/face_extent.face_run_m`).

## Wall skin above the plate

**A wall's skin above its plate is the wall's** (decision #184): over a truss the gable triangle
and heel strip are `ResolvedModel.wall_skin_extensions` (`resolve/model_wall_skin.py`, read
through `skin_of`), never roof members; drawn as `<wall uid>::skin`, billed by area on the
wall's rows. Its sheets are `skin_sheet_layouts`, apart from `sheet_layouts` so bracing reads
the wall alone, and break on the gable truss verticals (`resolve/framing/truss_sticks.py`).

## Skin past the axis ends

**`Wall.skin_overrun` carries a wall's outboard layers past its axis ends** (`SkinOverrun`,
`from_layer` outward, `resolve/topology.py`): furring courses run to the band end, a sheet-laid
panel lays over the longer run and takes an end nailer each end, and a coating keeps the reach
past its host (`resolve/coatings.py`). A `MovementJoint` not hosted on a wall is a `sealant_joint`.

## Which side of an open wall is out

**An open wall's outdoor side** (decision #216, `resolve/orientation.py`): a foundation run faces away
from the ground it bends round; every other open chain keeps the authored left.
`FoundationWall.retained_side` names the soil side (#217).

## Metal-wall penetrations and mounts

**Metal-wall penetrations and mounts are derived from one `PenetrationStandard`** (decision
#142): `resolve/wall_penetrations.py` finds every run/bond crossing a profiled-metal wall
(sleeve at the foam plane, then a boot, the lineset inlet, a hydrant escutcheon or the block)
into `ResolvedModel.wall_penetrations`; an exterior device stands off on a derived block or
strut pair (`ElectricalDeviceType.exterior_mount`, `resolve/mount_blocks.py`, `.mount_blocks`);
a small device on one rigid flat over a girt sits direct on the pan (`FlatMountRow`, #155).
A block's head takes the panel's top closure and its screws a girt or stud; on corrugated
it widens to crowns (`resolve/mount_block_fixing.py`, #170). A boot over a batten stands on a grooved
PVC `boot_block` (`resolve/boot_blocks.py`, #198).
Flats come from `resolve/panel_flats.py`. Graded by `integrity.wall_penetration_closure`,
billed in `[wall_penetrations]`. Never author a `normal_gap` for a metal-wall device.

## A lower roof against a taller wall

**Where a lower roof dies into a taller wall is derived** (decision #174): `resolve/wall_abutment.py`
gives the roof its sidewall/headwall junctions (`dormer=None`; `eave_end` wants a kick-out,
`RoofingStandard.kickout_length`) and cuts the wall's cladding and airgap into `<layer>-abut-<n>`
pieces over the roofing. `resolve/step_drift.py` reads those junctions for the ASCE 7 step drift
(S-001, door headers, `truss_reactions`). `Excavation.backfill_zones` (`granular` is a claim) names a refill other than
native spoil; `structural.footing_bearing` and `code.R506_2_1_slab_fill` read the cut face
through `resolve/excavation.hole_floor_at` / `dug_plan_at`.

## Shingle ridge

**A shingle ridge is a slot, a vent and caps off one `RoofingStandard`** (decision #175,
`resolve/roof_shingle_ridge.py`): the slot is `RoofPlane.slot` (cut from every layer above the
structure, area and sheets unchanged), the vent and the hip-and-ridge caps are two swept
`ridge_cap` members; unvented gets caps only. Vent LF/sticks and cap LF/bundles bill in
`takeoff/roofing.py`; R806.2 credits NFA over the slot. Branches only on a `.shingle` cladding.

## Trim kits

**`Material.trim_kit` has no fallback** (decision #221): `kit_part` is its one reader, an unnamed part is UNKNOWN.

## Pitched cross-sections

**A pitched cross-section is `FramedMember.section_ring`**: a ring in the run's
(left-normal, up) frame that `member_solid` sweeps (the formed drip edge). The box fields
only bound it; every emitter and the viewer read the sweep.

## Basement window wells

**A basement escape well is derived from one `WindowWellStandard`** (decision #172,
`model/window_well.py`): a `WindowWell` names its opening, construction row, drain and cover;
`resolve/window_wells.py` centres block courses or a catalog liner on it, rim off the highest
grade against it, floor off the sill, into `ResolvedModel.window_wells` (it displaces EX backfill and
cuts the earth sheet). Its ladder stands on the front well wall, raked with the courses, and is
graded as drawn (`resolve/window_well_ladder.py`). Graded by `code.R310_2_3_window_well` / `code.R310_2_3_1_well_ladder` /
`code.R310_2_3_2_well_drainage` / `R310_4_well_cover`, billed in `[window_wells]`. A window in bare
concrete takes a cast-in buck, wrap and pan (`resolve/concrete_window_buck.py`).
A `cast_concrete` row is an open sunken court poured with the house wall (decision #191,
`resolve/window_well_cast.py`): walls, footing, stone, a slab with drain openings and a stair notch
(`steps_ref` names a `Stair`, no ladder or cover); `structural.cast_well_wall` grades it as drawn
against Minn. R. 1309.0404 Table R404.1.1(5)-(7).

## Retained side

`FoundationWall.retained_side` (a plan word) names the soil side where no closed loop does; `integrity.retained_side` FAILs one that puts outer layers or exterior bars on the air face.

## Sauna

A sauna is the room holding a sauna heater (`resolve/sauna_rooms.py`), never a tag.

## Metal wall kits

`Material.trim_kit` names window head, jambs, sill, `PANEL_END` and `PANEL_TOP` too. A horizontal panel joint and the panel gaps come from the kit; a kit that states none is UNKNOWN in `integrity.cladding_trim_coverage`. `integrity.panel_profile_depth` reports a panel layer whose depth is not its profile's (the layer is drawn flat).

## Roof stock

`RoofingStandard.formed_trim` (`FormedRoofTrim`: edge lap and leg, ridge half width and stand), `gutter_hanger` and `eave_strip_width` (stating them clears the eave's two open items); `Roof.eave_girt_member`; `Gutter.design_flow_gpm` / `fall_in_per_ft`; `TrimProfile.soffit_flange_y_in`.

## Window casing

Exterior casing is `TrimStandard.window_casing`; `WindowType.exterior_casing` beats it.

## A roof in a corner

`step_drift.drifts_on` gives one drift per face line, so a roof in a corner has two. A wall the rafters bear on stops at their seat (`rafter_seat.bearing_wall_top_m`).

## Names a house states here

- `VeneerTieStandard`: the tie a masonry wythe is graded on (its TMS 402 row, the IRC detail, friction on the flashing).
- `RoofingStandard.gutter_hanger` and `eave_strip_width`: the eave's two bought choices; unstated stays open on the detail.
- `TrimStandard.window_casing` is a `WindowCasing`; `HORIZONTAL_JOINT` and `METAL_PANEL_FINISHES` are in `model/cladding_trim.py`.

## Girt blocks

A girt block's screw needs wood behind the sheathing. A small framed sleeve's end blocks stand on its uprights. A block over a flat header, whose head is open (R602.7.4), gets one cripple up to the plate, off the header or the board a hole above it brings across the bay (`girt_jamb_backing.head_backing`). A block that laps no wood (between two cripples over a header) moves onto the cripple that keeps its girt's bays within a block module plus a board (`girt_support_spacing.onto_wood`); a post standing in the wall counts as wood. Two blocks never share a jamb post: the course's stays. A rake nailer's square blocks stand behind the nailer, on the raked plates, low enough that no corner rises past it into the roof deck; under a laddered rake the nailer runs below the outlookers that pass over the wall (`ResolvedWall.rake_ladder_m`, `furring.course_tops`).

**A girt is a board, not a wall's member** (`resolve/girt_runs.py`). Girts in one plane, at one height and of one stock that touch end to end are one board, whichever walls own the parts (`FramedMember.board`, both its ends); `framing_takeoff` buys it as one stick. A corner, a change of plane or an opening ends it. Past the longest lumber stock (`tables.LUMBER_STOCK_FT`) it is cut midway between two blocks, on a stud where one is there, and the joint needs no block. A two-tier wall's boards are joined and not cut.

**Every board is held near both its ends** (`resolve/girt_piece_supports.py`, one-tier walls). No bay passes the block module plus a board, and no end stands more than half that from a screw; a course, a head or sill course, or a stub short of it takes blocks on the nearest wood.

**The block carries its own screw point** (`FramedMember.screw`, `resolve/girt_screws.py`), and every reader takes the screw from there, never the block's centre. It is driven on the stud's centreline, as far as the screw's 4D from the block's edge allows (`FramingSpec.standoff_fastener_thread_diameter_in`; unstated, it stays at the centre); at a rough sill, head or plate it moves up or down into that board. A field block with no wood in that reach slides, as far as its girt and the wall's sheathing run and clear of the walls beside it. A block over a board its screw cannot reach counts as unbacked and moves to the nearest sticks.

`structural.girt_block_backing` reads that point: FAIL where a block stands on bare sheathing, any of the shank is outside the framing or the girt, or a board is not held near an end; UNKNOWN past the wall's plates where no rim is modelled. Door sill seats are listed apart: their screws are the sill beam's. `structural.girt_fastening` grades the screw with most tension (one low in its block is pried harder). Two questions its report leaves open are asked once a house, UNKNOWN, on a permit line that does not block: `structural.girt_screw_edge` (ESR-1078 Table 6's edge and end distances, which a 2x stud's face cannot give) and `structural.girt_screw_rim` (a floor's rim board, which §3.3 leaves out).
