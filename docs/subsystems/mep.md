# Ducts, pipes, refrigerant and appliances

Read before you change this subject. Decision numbers point to `plans/01-decisions.md`.

## Duct construction

**Duct construction is derived from one `DuctStandard`** (decision #114, `model/ducts.py`):
round gauge by pressure class, sealing, the bought elbow (its centre-to-face and C feed
`mep.fitting_pattern` and `mep.erv_static_budget`), parts by (kind, size, branch), hangers and
equipment `PortKit`s. The `duct_parts` stage (`resolve/duct_parts.py`) derives take-offs, tees,
reducers, collar dampers, boots, port kits and hangers into `ResolvedModel.duct_parts` /
`duct_supports`; elbows stay `mep_fittings` records keyed off the standard's angles (rect W×D).
Billed in `[duct_parts]`/`[duct_supports]`/`[duct_sealing]`, printed on M-601.
Insulation is a `DuctStandard` row (`DuctInsulationRow`), graded by `mep.duct_insulation`
against MN 1322 Table R403.2.1 (decision #150).
A deck `saddle` row's `sleeper` lets a duct standing ~that far off the deck bear on a block
(`ResolvedDuctSupport.sleeper_m`, its own `[duct_supports]` row).
An elbow's R is `DuctElbowRow.radius_m()` (centre-to-face, else `radius_diameters` × D); a
rectangular turn is the standard's shop-made `rect_elbow` (r/W × the side in the turn's plane,
`resolve/rect_elbows.py`), else a coverage gap (#124). An in-line damper is a station on its
run (`DuctRun.inline_dampers`), charged its row's fully-open `loss_c` (#128).

**A stub for later is `DuctRun.end_capped`**: the last vertex lands on nothing by design, bills the
standard's `cap` row, and, with nothing taking off the run, leaves the ERV static budget (no
`design_cfm` needed). A register naming it, or a duct or machine at that end, FAILs
`mep.duct_connectivity` (`checks/mep/duct_caps.py`).

## Registers and manifolds

**A register's joint to its run is derived in 3D; a manifold needs a feed** (decisions #126,
#136): `resolve/terminal_joints.py` (inlet/drop/through/end/side/unreached; boots and caps read
it), `checks/mep/register_reach.py` FAILs a run passing THROUGH its grille or not reaching it, and
`manifold_feed.py`. A run draws as stretches and elbows split at its parts
(`resolve/duct_fabrication.py`); a boot's row matches its derived `entry`. A plain ceiling neck, round or rectangular, takes a drop from above and must match the arriving
section (`resolve/terminal_drops.py`, #129). A wall-hosted register's box moves the head or
sill cripple it lands on (`resolve/framing/terminal_bays.py`). A passive shop box is `EquipmentKind.PLENUM`, one
where an ERV feed joins a return `MIXING_BOX` (#125); a blocking `RunBand` is boxed by half-width and half-height.

**A branch needs no box: a run may end on a stock tee.** `mep.erv_static_budget` walks from the
machine through trunks to every run a register names, plenum or not (`checks/mep/erv_landings.py`,
`erv_network.py`, `erv_routes.py`), and charges each tee and take-off on the way
(`erv_junctions.py`: extract branch `m - 2f + b`, through `m - f`; supply branch `m + b/2`, through
`(sqrt m - sqrt f)^2`, in velocity pressures). A rectangle joins the trunks only end to end with one round
run. End-to-end reducers are not charged. A take-off within 3" of a run's end reads as end to end.
What no path reaches is a gap, so the delivered flow is None: a run ending at no register or
equipment, an air side with no path, a register type with no loss curve (`erv_coverage.py`).
Give each branch an `inline_dampers` station a hand can reach; the `damper` row's `length` is the
pipe it needs clear of the tee's bead and the next elbow.

**A hanger strap slides off what it would hit** (`resolve/duct_strap_clear.py`): another duct, or the
run's own tee, take-off or damper blade; the spacing and near-fitting limits still hold.

## Pitched ducts and drains

**A pitched duct names its drains** (decision #132): `DuctRun.drains` derives a `drain_tee`
(`resolve/duct_drains.py`, `[duct_parts]`); `mep.duct_drainage` grades only runs declaring
`slope_in_per_ft` or `drains`. Don't pitch the leg off a port kit's lead: past 90° the straight
lead becomes a bent flex (C 2.85).

## Hung equipment

**A hung machine's trapeze is derived from `Equipment.hangers`** (decision #131):
`resolve/equipment_hangers.py` (struts under the short sides; each rod's bridge is cut between two
joists' webs and bears on their bottom-flange tops, clear of the ceiling; host by
`_MemberIndex.member_over`, drop derived), graded by `structural.equipment_hangers`
against `Product.rated_load_lb` and `Library.joist_flange_allowances`, billed in `[equipment_hangers]`.

## Lidded chases

**A lidded chase is floor** (decision #130): `FloorOpening.lid` (needs a fireblock sheet) takes
ledgers on its trimmer/header faces, cut round the runs (`resolve/opening_lid.py`, `ledger` in
`[framing]`). The hole stays in `deck_voids`; walkable and finish readers use
`ResolvedFloor.open_voids`.

## Linesets

**Linesets are derived from one `LinesetStandard`** (decision #139): a lineset is a
`PipeRun(system=REFRIGERANT)` (`diameter` vapour, `liquid_diameter` liquid, `serves` the head,
`outdoor_port`), its envelope the lagged bundle; `resolve/linesets.py` reads it against the
outdoor type's `RefrigerantLimits` into `ResolvedModel.linesets` (length, rise, cover LF, kit,
field charge, port offsets). Graded by `mep.lineset_limits` / `mep.lineset_reach`, billed in
`[linesets]` (drive allowances off `kit_length_ft`; no `[pipe_runs]` refrigerant price).

## Vent pipes for burners

**A burner's vent pipes are authored; their rules are the maker's** (decision #179): `PipeSystem.FLUE`/
`COMBUSTION_AIR` runs `serves` the appliance and end at its `vent_of_ref` terminal;
`resolve/appliance_vents.py` chains them port to terminal into `ResolvedModel.appliance_vents`,
graded by `mep.appliance_vent_{reach,length,slope,material}` against the type's
`CombustionFacts.vent_piping` (`model/vent_piping.py`); an unread field is UNKNOWN.

## Condensate overflow

**Condensate overflow is authored on the unit** (decision #127): `Equipment.secondary_drain_pan`
/ `overflow_drain_ref` / `float_switch_ref`, graded by `mep.condensate_overflow` (IMC 307.2.3).

## Findings on runs

A finding on a run says where in the units the plan is typed in, and offers the smallest move that clears
it: `checks/mep/run_moves.clear_by` slides the leg and asks the check's own predicate, then the other runs,
framing and rooms. Pass a new check's predicate to it; never write a second reading. A move says what the run
still meets, and none makes a tee of a crossing. `mep.equipment_pipe_ports` advises where a machine's pipe
port is not where its pipes end.

A stud hole is judged where the run crosses the stud (`resolve/mep_stud_crossing.py`), not as if centred:
5/8" to the edge, or it is a notch at the notch limits. In a staggered wall draw a pipe on one stud row's
centre, never on the wall's axis.

## Equipment collisions

**Equipment collides** (decision #84): only an authored relation pardons a contact.

## Appliance facts

`DrainTrapSetout` (`ApplianceType.drain_trap`) and `AirHandlerLimits` (with the limit and caveat fields of `AirHandlerInstallation`) come from the maker; a field left out is UNKNOWN. `FixtureType.bury_depth` is a hydrant's own bury; the deeper of it and frost governs.

## Equipment fields

`advisory.equipment_type_fields` names a type whose schedule fields are unset. Conflicting placement pairs are refused.
