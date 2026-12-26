# Limits of the router

Part of [routing.md](routing.md). Read it before changing `typehaus/routing/`, or when a refusal surprises.

## What it still cannot do

- `manifold:HW-HEADER` refuses PR-B-BATH2-SH-HW: the valve's straight 2.63" inlet lead runs into
  PR-M-BATH2-SH-VENT. PR-B-HW-SAUNA is refused the same way: 3.63" of lead at the basement shower's
  valve runs into PR-B-COND. Both authored runs stand.
- Tree rows carry one illegal bore each: a wall-hung lav's plumb drop from its port stands in the
  stud plane (the cavity stub above).
- Flex transfers that need a free-angle bend are refused: the duct lattice is axis-aligned. DU-B-ERV-R-BATH was refused 0.4" short of its clearance to PR-M-COND-HP3; that
  run was re-routed 2026-11-18 (its drop now stands 1" beside the duct) and the campaign has not
  been re-run, so the margin is unmeasured. Both stay authored by owner decision.
- The supply trunk search carries the house's outside as space prisms
  (`gravity_band.outside_prisms`, 12" holes at run ends) and retries free of the outline, with a
  notice, only when no interior lane crosses the floor system. The main-floor seam was never
  missing a crossing: PR-B-HW-BATH2 (z -7.7 to -4.7") sat across the gate's one middle plane at
  y 187-191", so every column stopped there. The gate now offers both tiers and the trunk lays
  inside the house (`trunk:CW` freeze FAIL 3 to 1, hydrant 1 to 0). What is left: the trunk's
  `-END` riser runs 0.9 ft in W-M-E1's bay. Branches do not get the outside prisms (row budget).
  PR-B-FILLER-CW and PR-S-SUITE-LAV-CW were lost to two older flaws the new trunk exposed, not to
  the tiers: a lane's two 1" pins (an end and its own riser station, 2.2" apart) left a 0.24"
  sliver of gate between them, which a midpoint test had passed only by luck of a trunk-seeded line
  (`supply_tree.wall_lanes` now joins them with a 1" slot); and a supply end plumb under its host
  (a lav 5" below a branch) was dropped as "origin already on the goal" (`route_proposal`: a
  supply tie keeps a plumb stub).
- Supply branches teeing beside a sibling or the trunk can still overlap by 0.3-1"; there is no
  no-collinear-approach rule in the search.
- A tree branch starts at its fixture's drain port (`mep.fixture_port_connection`), its profile at
  the storey datum with a plumb drop between, and lands on its collector's final snapped invert
  when within 1/4". A wall-hung fixture's port sits on the wall axis, so its drop stands in the
  stud plane (`mep.run_through_stud`, as with `--fixture`); the cavity stub is open.
- A 3" WC arm the authored route makes with a 1/8 bend can exceed 72" on the Manhattan
  lattice (basement WC: 73.8"); trees have no diagonal jogs and no vent-aware arm.
- DU-B-ERV-RET-TRUNK and DU-B-ERV-SUP-TRUNK stay refused for what is authored, not for a prism's
  shape: SUP's 12" kit lead ends at z -35.4", 1.5" into DU-ERV-EA's underside (its first turn needs
  a tip at -36.9" or lower), and RET's tip stands 0.37" inside DU-ERV-OA's riser prism (0.13" gap
  authored, 0.5" clearance routed). Squaring a run prism's ends (the body stops at its vertex) is
  right but adds a second offset per bend and takes `tree:main`'s 2" lattice past
  492 y-lines, so it is not applied.
- A riser at a bearing line: `crossing_runs` skips risers (they pass the plate), so a riser near a
  blocked bay's block stood on a 5 1/2" box rail nothing was framed round, and the check read the
  flat 2x6 as a 1.5" ribbon. `blocking_parts.riser_cuts` now opens the box's rails (and
  `pass_through_box` adds a cheek at each cut; pieces under 2" are dropped) where a plumb leg
  stands in the rail footprint, and `mep.riser_through_deck` reads a member's plan section
  (`plan_cross_section_m`). A riser in a solid block (no run crossing) still FAILs. The router
  lets risers pass bearing bays on purpose (`bearing_bays`).
- `--lift` still refuses a supply whose unlifted branch tees on its first leg ("loses N"), and
  grades each re-laid line on its own, against the authored runs.
- `--group` offers at most four tie stations (`routing/drive/group_ties`): two authored, then the main's
  in-band stations dealt per floor system, nearest the room first; each refused station costs a
  full search. A station refused before one that lays is dropped from the refusals. A partial
  group (the dry fixture laid, a later one refused) is proposed and replaces only the laid
  fixtures' runs.
- Vent-free 908.2 bathroom groups are not proposed; whether 908.2 admits a dry-vented lavatory's
  drop is an AHJ question.
- An off-catalog round duct turn (outside the 30/45/90 +/-10 deg windows) is made by the house's
  adjustable `DuctElbowRow`, graded as the bought 90 with loss C x K read from the row's authored
  `angle_k`. A turn no adjustable row at that size can make (a reversal, or no row) stays ungraded.
- A vent with no `--level` is banded to the storeys its terminals span (`routing/terminal_band`),
  not the whole house: `PR-B-BATH-VENT` was 674,698 nodes (19 levels, eight of them corridor planes
  on main, second and attic) and is 268,128 (13 levels, all basement). A vent that must leave its
  terminals' storeys needs an explicit wider band, which does not exist yet; ducts and risers are
  not banded.
- A `RoughOpening` that names a run in `penetration_for` is no obstacle to that run (nor to a run it
  is joined to): the origin standing in `AO-M-ERV-OA` had no lattice step off it when no other
  level was nominated. The fit is still graded by `mep.duct_penetrations`.
- The riser-cover rule covers flat-ceiling rooms only; sloped (FollowRoof) rooms, mechanical
  rooms and rooms with `exposed_services` are not zones. `SUPPLY-GATE` holes confine supply
  risers regardless of cover (the lattice never reads a prism's `applies`): a group's holes are
  its fixture ends, laid branch ends, and the riser stations of each member's authored run and
  its feeders (each also a lattice line, `supply_tree.riser_stations`, trunk basis §5a). Each
  member also gets a storey-banded **lane** (`supply_tree.wall_lanes`): the layers of the walls
  standing at its end's height on its own storey, within a bay of the end and its riser stations,
  are opened from the nearest gate edge to the end's height (below the gate for a basement end),
  and inside that band a tight hole shrinks to its own 1" riser column (`PIN_M`), so a branch
  climbs in walls rather than through a hole's square of air (`trunk:CW` finished-volume FAILs
  7 to 1). The one left is `PR-A-STUBATH-SH-CW` in RM-A-STUBATH, a FollowRoof room the router
  does not zone.
- A bendable tube (`bend_radius_m` > 0) is searched over labels (`search._bent_route`): signed
  heading, straight laid since the last turn, and what began the leg (start, fitting, bend). Each
  turn branches into a fitting or a field bend admitted by `mep_fittings._bend`'s tangent rule
  (R fits all of an end leg and half of a leg between turns; conservative beside a fitting);
  `price_route` applies the same rule and prices a foreign reversal as two fittings. Reversals are
  refused. Fitted services (copper, vents) keep the `(node, axis)` search, where reversing along
  one axis is still free; drain basis §4 pins its expansions.
- The router excuses a riser in a served fixture's body when the body holds one of the route's
  ends, in the body's own room; the check excuses only the legs walked in from a run's end, so
  a mid-run riser through that body would still be graded.
- Exterior insulated bays are priced by depth, not refused. `routing/freeze_bay` restates the
  check's steady-state walk (routing may not import checks), so the two must change together;
  continuous exterior insulation is in the outboard R (catlin's R-26 leaves only the outer ~1.5"
  of a 5.5" bay cold at -15 F). An edge is graded at the deepest point it reaches.
- Laid-run holes reach supply and drain campaigns: a
  house campaign and a `--lift` re-lay pass what is laid so far (`holes.laid_lines`), a tree its
  `Branches.laid_lines()` (the main it ties into included, hidden from the space by `touch`), and a
  drain keeps its tie target's own holes (`holes.kept_lines`). A sibling laid later in the same
  group is not in the space built for it, so it is read per search: a falling run's
  `gravity_webs.spacing_obstacles` (D pockets likewise, `web_obstacles`) and a supply lattice's
  `holes.drop_close_edges` (framing_bore_limits.md §14); the P8 re-lay searches through the same.
- A stack rung is a goal at ONE height (a lattice node holds one invert), so a still-refused group
  is searched once per rung, each refusal a second or two of `gravity_heights`.
- A drain never runs UNDER a floor its band spans: `members.cuts` drops an I-joist line it cannot bore whatever
  the height, and `gravity_band.member_constraints` asks every floor's bore window at once, so a
  stack that ends below the next floor down (`PR-M-S-BATH1-DRAIN`) refuses though it is drawn.
- `--tree PR-M-S-SUITE-DRAIN`: the WC refuses, 6.3" short of head to any tie. The tub lays only by a
  22 ft detour (framing_bore_limits.md §13: D13/D14 held by PR-B-CW-SUITE); the authored lane stands.
- The scorecard records `eval_refused` and `eval_coverage_gaps` per row; a row with proposals
  whose evaluation refused is always a regression, never 0 FAIL.
- A row past 300 s of wall clock is refused whole: `tree:CW-TRUNK` (268 s alone) reads 0 laid on a busy
  machine, so bless with nothing else running.
- A full scorecard run takes about 12 minutes: rows run in spawned workers (`HAUS_SCORECARD_JOBS`,
  default min(4, cores/2)) and the longest row (`tree:CW-TRUNK`) sets the floor.

## Lattice caps

`[mep.routing] max_candidate_lines` (500) bounds the lines on a plan axis and `max_lattice_nodes`
(650,000) the whole lattice, which is the guard that holds: 400 x 400 x 60 passes the line cap and
is nine million nodes. Past either the search refuses rather than coarsening the world. Raise a key
having measured why (`--timing`: `edges` are the steps clear of every obstacle, `priced` those the
search read). The defaults were raised for catlin:

| Date | Cap | Why (measured) |
|---|---|---|
| — | nodes 120k -> 150k | per-level lattice took the worst duct from 780,066 to 123,248 nodes |
| 2026-09-19 | nodes 250k | corridor tiers and free lanes (E6): 123,248 -> 203,518 |
| 2026-09-24 | nodes 350k | denser house: 308,441 |
| 2026-10-29 | nodes 450k | 392,334; 19.6 s build, 886 MB |
| 2026-11-01 | nodes 500k | 475,794 |
| 2026-11-06 | nodes 600k | 557,118; 1.19 GB peak |
| 2026-11-07 | nodes 650k | 621,032 (PR-B-BATH-VENT); 1.16 GB peak |
| 2026-11-11 | lines 450 | `tree:main`'s 2" drain group builds 339 x 416 lines |
| 2026-12-26 | lines 500 | the same group, now 379 x 464: 4 branches laid -> 7; 28 s, 1.4 GB peak |
