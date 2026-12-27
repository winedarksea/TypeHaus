# Structure and engineering inputs

Read before you change this subject. Decision numbers point to `plans/01-decisions.md`.

## Roof load

`resolve/roof_snow.roof_load(plan)` is the one uniform roof load: 0.7 x the site's ground snow, or
the 20 psf roof live load where that is more, plus 15 psf dead. Rafters, ridges, ridge posts,
headers and beams read it. The sawn rafter table is read at the next heavier ground-snow column
held (`checks/structural/snow.py`): a pass there holds, a miss is UNKNOWN, and so is a site past
the last column. The tables have no thermal factor, so an unheated roof reads the same (#228);
only the engineered jamb takedown, the step drift and S-001 count 1.2. ASCE
7-16 §7.3's low-slope minimum is not held and not applied. A rafter's or header's published row with
no `load_psf` is read only at 50 psf ground snow (`published.unstated_load`). A header or beam carries its
roof's eave tail by moments, L/2 + a + a²/2L (`header_line_load._tributary`).

## Wall headers

**A wall header is chosen from its host's role and derived load** (decision #116):
`resolve/header_loads.py` walks `bearing_refs` and the walls above; a BEARING host takes the
smallest IRC 2018 R602.7(1)/(2) row (`resolve/framing/header_tables.py`, note f's 0.70 where
cripples bear) at or above `HeaderStandard.min_bearing_header`, with its NJ; a NONBEARING one
up to 8' takes the R602.7.4 flat 2x within 24" of the plates. No row → the old ladder as a
placeholder, `structural.header_span` UNKNOWN; `structural.wall_role_load` grades the roles.
A carrying header's jack pack landing past R602.3.3's 5" (1" on a single plate) off every stud
below takes a derived `stud-load-<i>` there (`resolve/framing/load_studs.py`; walls frame top
storey down), a sister where an opening blocks the spot; graded by `point_load_on_plate`.

## Floor beams

**A floor beam's load is walked down its own axis** (decision #178): `resolve/beam_bearings.py`
reads its supports and spans off `bearing_refs`, `resolve/beam_takedown.py` its strips and
points (a plate on walls from end to end hands its load down; a beam whose own wall stands on this one
adds its end, over the lap too, `resolve/beam_stack.py`, and one that ends over it with nothing drawn between
is UNKNOWN; an opening's edge along the
whole beam means no deck on that side; a stair whose stringer heads hang on the beam's face brings half its run
and one 300 lb foot, `resolve/beam_stairs.py`); a beam hung in an opening's trimmers names the
`FloorOpening`, and its hanger names both. `structural.floor_beam_span` grades them against the `PublishedSpan` row (total, live,
`shear_lb`) and each end across the plate and on the studs under it. A beam end on a stud wall takes a derived pack
(`load_studs.beam_landings`). No row is UNKNOWN.
Posts and a spiral's column on the beam, and the floor beside a flush one, come from `resolve/beam_points.py`
(#245); a beam end over an opening goes into its header's read (`resolve/header_points.py`). What stands under such an end is
authored: `FloorSystem.bearing_panels` swaps one bay's bearing block for another stock (rim LSL), and
`Door`/`Window.point_cripples` stands cripples on the header at plan points. Either is an ERROR where it cannot be
laid (`integrity.bearing_panel`, `integrity.point_cripple`).

## Cast-in straps (STHD)

**A cast-in STHD is graded as placed against ESR-2920 Table 1** (decision #141):
`ResolvedModel.embedded_straps` records each one (`resolve/connector_geometry/embedded_straps.py`).
Where the spoon cannot reach from the framing face, the strap is cast at the core face and jogged
over the pour to the leaf; that jog is UNKNOWN (no published row; §4.2's cycle bends back plumb). `resolve/strap_holdowns.py` reads its concrete, and `resolve/rebar/strap_bars.py`
lays the Figure 1 #4 bar. `structural.strap_hold_down_embedment` grades it; the table is
`hardware/esr2920.py`. `resolve/framing/strap_studs.py` stands the double stud behind it (#195). `Footing.cast_with_wall` lets l_e run into the footing.

## Dormers

**A `Dormer` is a gable, `cut_in` or `overframed`** (`Dormer.framing`; another roof form is an
ERROR, `roof_intersection.dormer_form_errors`): `cut_in` frames an R802.9
opening in a rafter host (`resolve/framing/roof_opening.py`; a header past 6 ft takes a hanger
at each end, `joints/roof_opening.py`; a truss host FAILs `integrity.dormer`). `overframed` stands on the host deck, the host unbroken
(`resolve/framing/dormer_overframe.py`): the roofing takes the hole, the deck only a vent cut
between two chords (`RoofPlane.deck_holes`, `ResolvedRoof.deck_area_m2`); cheek sole plates
rake on the deck, the front wall's base is the deck top under its high edge (graded by
`integrity.dormer`); `roof_opening_framing` is N/A; the load is a truss-order row
(`ResolvedModel.overframed_dormers`, S-001 truss criteria). A cold one (vented host soffit)
is outside the envelope (`resolve/envelope_dormer.py`). Its walls (`roof_intersection.deck_walls`)
stack on no wall and no floor plan draws them; its ridge stays under the host's (`integrity.dormer`).

## Walls on the subfloor

**A wall stands on the subfloor; its sills stay on the datum** (decision #110):
`ResolvedWall.frame_base_z_m` (plates, studs, `resolve/plate_seat.py`) vs `base_ref_z_m`
(every `sill_m`, backing band and girt course). Never measure framing off `base_ref_z_m`.

## Tee branches

**A tee branch frames to the through wall's framing** (`resolve/tee_interrupt.py`): its core
passes the through wall's room-face layers, which a late stage cuts over its stud band
into `<layer>-tee-<i>` pieces sharing one slot. Walk a stack by slot, not by entry.

A free wall end whose node lies inside a framed wall running square past it butts that wall's
face (`framing/corners.through_wall_at`): its end stud never stands in the other wall's cavity.

## Pour slabs and rim bands

**A pour slab stops at what it is cast against; a rim band has one wall** (decision #107):
`resolve/slab_clip.py` cuts flush footings and through-walls out of the slab; read the slab
as a floor through `floor_plan`. A wall dropping to a foundation owns its band outright.

## Attached garage

**An attached garage is a `level` storey of its own** (decision #171): beside its floor, not on
it. R602.10 reads it as a one-story stack (`bracing_eval._stack_for`), a stem under only it is
one story (`footing_size`). A line dying into the house wall has no corner return and takes a hold-down
(#197); braced joints are graded by `checks/structural/bracing_joints.py`. The R302.6 board is a `role="lining"` wall, holed at the openings of the wall it
lines and the garage-side face of the door through it (`resolve/lining_openings.py`); `R302_5_garage_separation`
pairs rooms by storey band and reads gypsum on the garage face only; `R309_1_garage_floor`
grades the pour and its fall to the door.

## Owner's judgements

**An owner's judgement is stated, never assumed** (decision #215): `[structural]` keys and
`[[stated_basis]]` rows in `preferences.toml`. A value that changes what a record permits is one of its inputs.

## What a calculation may credit

**A calculation credits only what the model shows** (decision #219): head restraint, guards on the
deck's own sheet, ground within reach, stated bolts and `Material.stress_grade`; unstated is INCOMPLETE.

## Round post tops

**A round post's top is `Post.top`** (`ColumnTop`: edge radius/chamfer, a `ColumnReveal` groove
and optional half-round bead): `resolve/column_top.py` turns the post into a revolved `body_mesh`
on the outline's `COLUMN_FACETS` and the bead into a `column_bead` solid, billed in `[column_trim]`.

## Refused shapes

These are ERRORs: `integrity.floor_outline`, `roof_crossing`, `diaphragm_joint`, `arch_host`, `unknown_floor_opening`, `unknown_roof`, and `lining_line` (a lining off its host; linings stack on nothing).

## Ground and footing facts

A storey holding only foundation walls under 6'-8", with nothing placed and no slab at their feet, is not a floor (`resolve/foundation_storeys.py`). Slabs on grade come from `resolve/ground_slabs.py` and state `Slab.edge_insulation_r`; a floor heat on one leaves its edge loss UNKNOWN. `VentRun.tee_under_slab` vents radon when there is no sump.

A footing bed's tile is laid beside the footing, not on its edge (`resolve/drain_tile.beside_offset_m`); what draws, digs or bills the stone reads `drawn_outline` / `shoulder_stone`, bearing and frost read `outline`. A bed with no footing or pad keeps its own edge.

## Head restraint and anchors

A non-moment cast column takes k = 1.0 only where `engineering/head_restraint.py` finds what holds its head (a wall of a closed loop, a tie to one, or knee braces both ways); else its record is INCOMPLETE. Stated anchorage: `ShearPanelSpec.holdown_anchor`, `Connector.anchor` (`CastInAnchor`), `Connector.saddle` (`BoltedSaddle`); unstated is INCOMPLETE. A deck's guards and fascia are read off its own sheet (`engineering/deck_edge.py`). A screw anchor's hole is read against the bars as drawn (`structural.anchor_hole_clear_of_bars`, advice only), its depth from an anchor authored at its ledger's centre.

## Braced structures

Braced-wall lines are graded on wind alone in seismic categories A to C and read UNKNOWN above C or with none stated. Knee braces are graded per structure (`checks/structural/braced_structures.py`); portal frames in `checks/structural/portal_frames.py`.

## Framing standards

Roof and stair stock come from `RoofFramingStandard` (outlookers, barge, valley plate, ties, stiffeners, ridge closure) and `StairFramingStandard` (landing joists, spacing, well partition); a house that authors none takes the defaults.

## Fixed-base columns

A cast column's P-M check is an envelope over ASCE 7-16 §2.3.1's five combinations, each at its own
axial load: below the balance point compression raises moment capacity, so grading the wind moment at
another case's axial credits compression it does not have. The dowels' anchorage into the pad is
graded beside the lap (`engineering/deck_post.py`).

## Retaining walls and roof trusses

A retaining wall outside the prescriptive tables is an engineered `retaining_wall/<tag>` item, graded
at the worse soil weight for each row, heel shear included; clay and silt slide on cohesion, and soil
over the toe counts only where the model shows cover (decision #220, `engineering/toe_cover.py`).
Read `engineering.md` too. A trussed roof is the supplier's design: a `rafter/*` item deferred to them,
with `structural.truss_reactions` and `Roof.published_reactions` for the reactions.

Where a gable's raked plates reach an I-joist roof's deck (`resolve/framing/roof_gable_edge.py`), a
flush corner frames no end joist: the deck is nailed into the plate, which laps the eave wall. Past an
eave or rake overhang the end joist stands against the gable framing's inner face. A line that would
stand in the studs is dropped, and no bay outgrows the spacing (`roof_lines.clear_gables`). The gable
ties go stud to plate (`ROLE_GABLE_PLATE_TIE`), and the wall carries a strip of deck. `LoadIndex` takes
that strip down to every wall, header and floor beam under the gable (`HeaderCondition.edges`); headers are
chosen before the roof is framed, on the widest strip its spacing allows. A
NONBEARING role on any of those walls prints an advisory (`checks/structural/_gable_strip.py`, IRC R202).
A gable-end truss stands on its wall and hands it the same kind of strip (`framing/truss_gable_load.py`): half
a bay and half the end bay of a coplanar roof whose deck lands on it, or under a rake ladder the outlookers'
reaction, (a + L)^2 / 2L (a the overhang past the frame, L the bay). A field truss at the end hands it nothing
known; a gable truss with a published gravity reaction leaves the width UNKNOWN, and a NONBEARING role with it.
Where only a board or another building's wall stands on the end line, author `gable_ends` without that end: a
common truss spans there, set inside the line.
Table R602.7's roof row knows none of the walls, floor edges and jamb packs over a header there, so a
header on edge must also carry them by itself (`checks/structural/_header_alone.py`, loads from
`_opening_loads.py`). One that does not, and any flat nailer, passes only under a floor rim the plan
names (`JoistSpec.edge_rim_board`) that meets each condition of its maker's table
(`_rim_over_opening.py`). No I-joist rake has a ladder.

**A post on a wall's own plate.** A `Post` with `supported_by` equal to its `within_wall` is studs added on
that wall's uncut sole plate. Wall backing stops at it, and the backing and point-load checks count it.

## Stated engineering keys

Beside `deck_snow_excluded`, `[structural]` takes `retaining_perched_snow_excluded`,
`retaining_lean_wall_width_in`, `retaining_lean_wall_fc_psi`, `retaining_backfill_step_ft`,
`deck_snow_not_concurrent` and `vertical_heel_tie_accepted`. `hung_line_hanger_finish_accepted`
prints on `structural.suspension_anchor`. A shop-made cap's bolts are
`BoltedSaddle` (`model/post_joints.py`); a one-ply column head is `HETA20Z_PAIR_HEAD_1_PLY`.
