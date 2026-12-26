# MEP routing

`haus route` proposes geometry; independent checks grade it. Accept a proposal by editing
the house's authored plan and updating its design explanation. `--out` saves review
artifacts outside `plan/`; it never applies a route.

## While editing a run by hand

`haus check HOUSE --about TAG` (repeatable) runs the whole check and prints what concerns those tags,
their cleanouts, sleeves and registers, what is wrong with the walls and floors they cross, then every
failure elsewhere. `--about changed` takes whatever differs from git HEAD. `--watch` keeps the process
and, on each save, prints what is new, cleared and still there, anywhere in the house.

## Start with a decision report

```bash
.venv/bin/haus route houses/catlin --run PR-B-KITCH-DRAIN \
    --alternatives 3 --json --summary --out out/route/kitchen
```

`--json` implies evaluation. `--summary` requires `--json --out DIR` and prints one line of
bounded **decision view** `{house, storey, decision, artifacts}` (`cli/route_decision.py`),
built from the report dict alone so `proposals` and `accepted` runs read the same:

- `decision.completion`: termination, refused/skipped targets, refusals with blockers grouped
  by tag and mobility, problems.
- `decision.candidates.items[]`: each proposal's developed ft, bends, cost, fittings
  (count/gaps), bores by member kind, cleanouts placed/required, `after_paste`, and a `grade`.
- `grade`: evaluated / refused (reason) / ungraded, FAIL and UNKNOWN counts per check group
  (`route_check_groups.GROUPS`), clash tags with mobility, coverage gaps, and at most three
  representative findings, each with a JSON pointer into `report.json`
  (`/evaluations/<i>/introduced/<j>`). A campaign's network grade is `decision.network`.

Lists are capped (3 to 20 items) and each `{count, items}` reports the true count. Full
messages, coordinates, source and cost terms stay in `DIR/report.json`; open it by pointer.
`DIR/proposed.py` groups source by storey and labels alternatives: paste exactly one per
target. `proposed.py`, `report.json`'s `source` and the console all print
`RouteProposal.full_source` — the run followed by its `DrainCleanout`s, exactly the elements
`--evaluate` grades; paste the whole block.

Alternatives are the found route repriced on the original graph: cost, terms, bends and
corridor tags are replaced, and gravity metadata (start elevation, take-off, wet/vent, grade)
is kept. A gravity search's alternatives price turns with the drain table, like route A. Each
duct search counts its own labels against its budget; `reached` is a cumulative diagnostic.

For example, read one candidate's full details without searching again:

```bash
jq '.proposals[] | select(.tag == "PR-B-KITCH-DRAIN-PROPOSED-A")' \
    out/route/kitchen/report.json
```

Full JSON goes to stdout as one document, including refusals and partial/empty results.
Warnings, timing, and counterfactual text are report data rather than extra console lines.
Individual reports use `proposals`; campaigns use `accepted`. Both include `evaluations`.
Campaign evaluations grade the accepted network together. An empty network is explicitly
ungraded. Without evaluation, the evaluation list is empty, which does not imply a pass.

Exit codes retain the existing contract: single/tree proposals exit 1 when none can be
made, while a partial proposal set exits 0; campaigns exit 1 if any target was refused.
An empty scope exits 0. Invalid options exit 2. Evaluation findings do not change these
routing exit codes.

## Choose the question

| Selector / option | Question |
| --- | --- |
| `--run TAG` | Same authored terminals, a better route; a duct uses the fitted search (take-off C2F·tan(θ/2), a 12" flex `PortKit` lead). Repeatable: one load of the house, each run searched on its own |
| `--fixture TAG` | A drain branch, with its vent, from the fixture to its nearest main: at a vertex, or part way along where that is cheaper |
| `--tree MAIN` | All fixtures served by this drain main, coordinated together |
| `--tree MAIN --lift TAG...` | Tree rip-up: the named authored runs are lifted and re-laid after the tree, each laid or refused with a reason |
| `--group ROOM` | A bathroom group in UPC 908.2 order: dry arm and its vent, 3" wet vent, water closet last |
| `--tree COLD-MAIN [--topology trunk\|tree]` | A cold supply main as a z-gated trunk plus farthest-first branches; `trunk` tees only onto the trunk or the branch's own group, `tree` (default) onto any branch laid before it. Cold only; hot is refused |
| `--grow TAG` / `--grow all` | From the few runs you drew, a branch to every fixture, register and water point nothing reaches ([below](#start-a-new-house)) |
| `--unconnected` | Branches for fixtures reported by `mep.fixture_drain_reach` |
| `--house --trades drain --storey basement` | Coordinate a scoped campaign with shared occupancy |
| `--manifold EQ-TAG` | Every supply branch leaving that manifold's outlet ports, as one campaign |
| `--alternatives N` | Distinct lanes for a target; incompatible with trees |
| `--orders N` | Try up to three campaign conflict orders; fewest refusals ranks first |
| `--locked TAG` / `--rip-up N` | Preserve an authored run / bound campaign rip-up |
| `--via "X,Y[,Z]"` | With one `--run` or `--fixture`: the route must pass this point, in the order given (below) |
| `--avoid TAG` / `--avoid "X0,Y0,X1,Y1[,Z0,Z1]"` | Keep off an element, or out of a box in feet; a box with heights needs `--run`, `--fixture` or `--unconnected` |
| `--level STOREY` | Restrict the search's elevation band; distinct from target `--storey` |
| `--hold-upstream N` | Keep N authored legs at the search origin: the first N of a drain or vent `--run`, the last N (fixture end) of a supply |
| `--counterfactual` | Diagnose whether lifting one movable blocker opens a route |
| `--fixture TAG --sweep 8` | Try drain-point stations within eight inches along its wall |
| `--space TAG --out DIR` | Classify routing space and save one SVG per elevation |
| `--explain` / `--timing` | Cost weights and terms / build and search measurements |
| `--scorecard --out DIR` | Search and grade the targets in the house's `route_scorecard.toml` (refuses without one); catlin's baseline is `tests/data/route_scorecard.json` |

`--summary` supports all proposal selectors, including campaigns, and rejects `--space`
and fixture sweeps. Space views and sweeps keep their separate diagnostic output.

An option the chosen mode would not read is refused with the modes that do (exit 2, before the
house loads): `cli/route_options.READ_BY`. A new option needs its row there.

## Start a new house

Every other mode re-lays or joins runs that exist. A house with none starts from a sketch: you draw
the few lines that decide the layout, `--grow` proposes a branch from everything they feed.

Draw these as ordinary runs, two or three points each, with a height at each point. They can be crude;
`--run` improves one later.

| Draw | How |
| --- | --- |
| Building drain | `PipeRun`, `DRAIN`: from under the stack to where it leaves the house. A site fact |
| Soil stack | `PipeRun`, `DRAIN`: one plan point, two heights |
| One collector per wet wall or bath | `PipeRun`, `DRAIN`: two points in the floor below the fixtures, falling to the stack |
| Vent stack | `VentRun` in the same wall |
| Supply and return trunks | `DuctRun` from the machine's collar to the far end |
| Cold and hot trunks and risers | `PipeRun`, `WATER_COLD` / `WATER_HOT`, and the water service |

Collector placement decides more than anything else: a floor whose fixtures have no drain within 2 ft
below to 6 in above it lays none of them. Any mode that finds nothing to route says what to draw.

```sh
.venv/bin/haus route houses/<name> --grow all --evaluate --out out/route/grow
.venv/bin/haus route houses/<name> --grow PR-U-COLLECTOR --storey upper
```

What comes back, for you to paste, move or leave:

- One branch per fixture drain with its vent, per register, and per cold and hot point, laid drains
  first and each clear of the ones before it. `--rip-up` bounds how many may be lifted and re-laid.
- Branches end on the runs you drew and never on each other (a vent may join a vent). What you drew is
  never moved, however rough, and what is served is read off where pipe stands, not off `serves`.
- The edits your own elements need: each register's `duct_ref`, and `serves` on each water trunk (a
  drain's load is read from where its branches tie in, so a drain needs none).
- By name, everything not laid: refused with the reason, or what is missing. A water point needs a
  `ServicePort` on the fixture's type; a register needs `design_cfm`, and a `duct_ref` naming a drawn
  duct of its air system (it is never guessed); a washer's standpipe and a dishwasher's hose have no
  drain point.
- A branch is offered only when it passes the checks on where it runs, what it cuts and what it
  carries; one that fails is refused as "does not stand", with the fault. `--evaluate` grades the whole
  network with your runs as they stand. Stops, wrap, cleanouts on your own lines and the machines'
  connections stay yours, and show as findings.

A grown duct never crosses the open air of a finished room. So for a register in an upper wall, draw
its stack too: a `DuctRun` at one plan point in the cavity, two heights, the lower one about level with
the trunk, named in the register's `duct_ref`. `--grow <trunk> --grow <stack>` joins the two; name every
run of the trunk. A register in a wall takes a duct the size of its own neck, whose air nothing has
checked; elsewhere the duct is sized from its `design_cfm`.

A drain arm with no vent is still offered, and says so: draw that vent. A vent that reaches no
`VentRun` is not offered.

## Steering a route by hand

`--via` is the hand-routing tool. Points go **from the end the search starts at**: a pipe's fixture
end towards the main, stack or trunk it ties into (against the flow of a supply), a duct's or
conduit's first authored end. Feet; Z is in the run's own frame (storey-relative for pipe and duct,
absolute for conduit), any height without it. A drain takes no Z: its height follows from its fall,
and one head budget is spent across every point.

- A point is a place to pass, not a fitting. One the route runs straight through costs nothing; at a
  turn, the bend is priced once and keeps its straight and take-offs. A route may not double back
  over its own legs to reach the next point.
- The search runs on the lattice copied once per point still to pass (`routing/waypoints.Through`),
  so heading, straight, duct slack and drain length cross a point inside the search's own label.
  Chaining one search per leg would restart all of them at each point.
- A point inside something is refused by name with what holds it, one that cannot be reached with the
  point that stopped it. The latter is this search's answer, not a proof: widen `--margin` or move it.
- A `--fixture`'s points steer its drain, not the vent found with it. With `--hold-upstream` the
  points apply to the part that is searched.

## What a `--run` holds to

One run re-routed alone is compared with the line it has. A campaign's runs are not.

- Its drawn vertices are lattice lines, so the drawn lane is always among the answers; the same
  search prices it, and a note says it is the best found, what it costs beside a better one, or
  which rule keeps the search off it (`routing/drive/route_drawn.py`). A drawn line with a slanted leg
  is seeded but not priced. Seeds that would pass the lattice cap are dropped, and the notice says so.
- An end that stands on a run it truly joins (an end on the other, systems that meet) may leave
  it: the joint alone is cut out of that run's solid (`route_joined.py`). A run merely touched stays shut.
- A duct keeps the way it meets each register and passes where branches and side grilles join it
  (`route_duct_ties.py`); `--via` steers it instead, and the notice names what no longer meets.
- A pipe passes where branches end on it too (`route_pipe_ties.py`). A point it cannot pass is dropped
  and the proposal's AFTER PASTING line names each branch no longer on it. A long trunk with many
  branches is searched without them, which a notice says.
- A fixture's drain with a vent on it drops below that vent, not before, where the drop is more than
  the pipe's own diameter (`mep.trap_arm_length`'s limit).
- What the run states goes with it, read off the model's fields (`route_metadata.py`). What it says of
  places on its line (dampers, drain taps, adjustable elbows, walls) is found again on the new line, or
  the AFTER PASTING line names it.
- A duct stays out of a finished room's open air, as `mep.run_in_finished_volume` reads it: walls,
  floors, soffits, mechanical and `exposed_services` rooms are open (`route_open_air.py`). With no lane in
  cover it is refused for that. A sloped-ceiling room is not judged.
- A 3 1/4 x 10 duct authored narrow side first is a stack laid flat in its stud bay, and a riser's
  hub must fit the stud plane but may stand off centre, which a note says (`routing/risers.py`).
  A floor hole framed for the run is open to it, and an end's pardon is one step, not its column.

## Plumber's rules

Weights are inches of equivalent travel in `[mep.routing]`; cheapest first: ride a corridor,
ride a rack, pipe, a PEX bend, a fitting, a stud bore, a plate cut, a joist bore, an
exterior wall. Every rule has a hand-worked note (`routing/oracle.py`).

| Rule | Enforced in | Note |
| --- | --- | --- |
| DWV turns by flow direction (UPC 706): level-to-down a 1/4 bend, else a sweep, never up | `RouteCost.turn_cost`, `search.turn_price` | drain basis §10 |
| Members: a bore, plate cut or joist hole priced per cut; an illegal cut is no edge; a riser through a joist or proud of the stud plane is refused | `routing/members.py` | `framing_bore_limits.md` §10 |
| A fitting's room: nipple at least a hub OD, heel clear for the joining tool | `routing/fitting_room.py` | drain basis §10 |
| Short level jogs as a pair of 1/8 bends, re-checked against obstacles | `routing/compaction.py` | drain basis §10 |
| A run that does not fall is straightened after its search: up to five legs become the straight way between their ends where that has fewer bends, is clear, cuts nothing illegal and costs no more. Ends, `--via` points and a duct's take-offs stay; a route with a slanted offset is left alone | `routing/tidy` | — |
| Trap arm within Table 1002.2, no S-trap, vent taken off inside the arm and plumb to 6" over the rim | `routing/trap_vent.py`, `routing/drive/route_fixture_vent.py` | drain basis §9 |
| Branch ties on a level main keep the catalogued inlet pitch | `routing/drive/route_roots._spaced_goals`, `resolve/mep_inlet_spacing` | drain basis §10 |
| Cleanouts (UPC 707.4) placed with 707.9 clearance on the plug axis; priced `cleanout_in` each, + `cleanout_concealed_in` behind a panel, + `cleanout_floor_finished_in` for a floor cap in a priced room; a buried station may rise in a partition cavity instead; cheapest station wins. `--tree`/`--lift` place them once the whole tree is laid (`place_tree_cleanouts`): requirements read off the network as the check reads it, one on an authored run only noted; a floor cap hidden only by the served fixture's own cabinet is a `cabinet` cleanout (cap 12" up, priced concealed) | `routing/drive/route_cleanouts.py`, `resolve/cleanout_rules.py` | `mep.drain_cleanouts` |
| PEX bends where its 6 x OD arc clears; copper and CPVC take a fitting | `search.bend_price`, `trades/pipe.bend_radius_m` | drain basis §11 |
| Supply and drain in an exterior insulated bay pay by the side they run on: the cold side (where `mep.supply_freeze_exposure` puts the pipe face under 42 F, or any bay with no continuous insulation outboard) `exterior_wall_per_ft` per foot plus `exterior_cold_edge_in` per edge, the warm side `exterior_warm_per_ft`; vents, ducts, conduit exempt | `routing/freeze_bay`, `graph_batch.room_lengths`, `RouteCost.for_run` | `supply_freeze_basis.md` §4-§5 |
| A room charges by the length of an edge inside it (a riser by its z overlap), summed over overlapping rooms | `graph_batch.room_lengths`, `RouteCost.segment_cost(rooms=)` | — |
| NEC 110.26(E)(1) dedicated space is hard for pipe and duct | `resolve/panel_space.py`, `routing/obstacles` | drain basis §11 |
| A campaign's laid level legs offer rack lanes to the same trade | `routing/rack.py` | drain basis §12 |
| A 3-D lattice adds a corridor's plane only where no kept plane lies inside its window | `graph._merged_levels` | duct basis §5 |
| A falling run's start with no height that falls to any tie is refused before a label, naming what stops it where the two come closest; past 3,000 labels a second read adds each corner's nipple and heel room, and a start with none is refused the same way. Both say "Every lane and height in this space was tried"; a label budget still says it is a budget | `routing/gravity_heights`, `gravity_corners` | drain basis §13, §8 |
| A riser joins a plan point to the next plane up that has it, past planes that do not | `graph.build_graph` | duct basis §5 |
| An obstacle's lattice lines run 0.1 mm outside its inflated edge, which itself is blocked | `obstacles.HardPrism.lane_m` | drain basis §4 |
| Couplings per stock length are disclosed, not counted (no stock length on record) | `trades/pipe.coupling_disclosure` | — |
| A falling run's arrival holds the 1/16" snap's head; a band that cannot reach any tie by plan distance is dropped | `gravity.grid_allowance`, `gravity_heights` | drain basis §13 |
| A falling run never comes back on its own line, a node twice or within its own outside, in plan; past such a step the route found may not be the cheapest, and a search that ends on none says it is no proof | `routing/gravity_lane` | drain basis §13 |
| A falling run over a bearing wall's top plate is clear of its studs: the wall's skin goes on to the deck, its framing does not | `members.wall_prisms` | `framing_bore_limits.md` §10 |
| A falling run crosses rims and joists, never rides them, and never a blocking flange; foundation walls, exterior insulated cavities (at their own height) and the outside of the decks are hard; a tie is pardoned only its own run; the drop into a tie is tested | `gravity_band.rail_prisms`, `obstacles`, `gravity_band.terminal_pardons` | drain basis §13 |
| A trunk's level legs stay inside the floor system's z gate; a riser only in a 24" hole at each end | `routing/supply_tree`, `cli/cmd_route_supply_tree` | `mep_supply_trunk_basis.md` §5 |
| A branch tees only onto a run that can carry its WSFU, up the whole host chain | `cli/route_supply_group` | `mep_supply_trunk_basis.md` §2 |
| A pipe riser stands in wall cover or a soffit, never a finished flat-ceiling room's open air, except at the route's own ends, or inside a served fixture's body holding one and under its top (the check's `fixture_trim`), in the room they stand in, or behind floor-standing casework a countertop sits on, under its top (`casework_cover`, #94a); a supply branch with no such lane is laid last with cover off and noted | `resolve/riser_cover`, `routing/members.cuts` | `mep.run_in_finished_volume`, `mep_supply_trunk_basis.md` §5a |
| A fixture end inside a door swing or a duct moves to the nearest legal point on its own wall, or (its riser column crossing one) is refused with a typed `TerminalBlock`; a swing or duct is pardoned at the terminal's own level only | `routing/terminal_block`, `graph.build_graph` | — |
| A clear zone is a hard obstacle to every run its `except_tags` do not name, the reading `integrity.clear_zone_intrusion` grades. Into a `required` one no pardon reaches: an end standing in it is refused by the zone's name, an owner's choice that neither `--lift` nor `--counterfactual` moves. A `recommended` one is an obstacle a run may still end in | `resolve/clear_zones`, `obstacles.HardPrism.core`, `terminal_block.kept_clear` | — |
| `--lift` keeps a supply's tees: only branches derived to tee on it count, their legs are held as authored, and a lifted branch tees onto its feeder's re-laid line | `cli/route_tree_lift`, `routing/drive/route_supply_roots` | `mep_tree_ripup_basis.md` §3 L6-L9 |
| A buried outdoor run is left as authored | `cli/cmd_route_supply_tree` | `mep_supply_trunk_basis.md` §3 |
| Tree rip-up: most recent branch first, at most two trials per refused terminal, exact rollback of a failed trial | `routing/tree_ripup` | `mep_tree_ripup_basis.md` §1 |
| A bathroom group lays in role order (dry drain and vent, wet arms in flow order, the closet last), each step re-resolved | `routing/group_order`, `cli/cmd_route_group` | `mep_group_wet_vent_basis.md` §3 to §5 |
| Two duct turns may not sit closer than their take-offs; a turn beside a run end owes only its own | `routing/duct_fittings`, `routing/duct_search` | duct basis §7 |
| A port kit's flex is a straight lead that never bends; the search starts at its far end | `routing/duct_fittings`, `routing/drive/route_ports` | duct basis §8 |
| Rip-up P8: a branch refused on size is re-laid one DWV size up in a world round its own lane, to the tie it had; the rest of the tree stands | `routing/drive/route_tree_upsize`, `routing/tree_ripup` | `mep_tree_ripup_basis.md` §4.3 |
| A falling profile is snapped to 1/16" from the arrival up, each leg's fall rounded up; the search and the proposal read one rule | `routing/gravity_grid` (`on_grid`, `grid_start`) | drain basis §13 |
| A refusal names what stopped the furthest-reaching label (its path), not the tightest miss anywhere in the search | `GravityRefusal.front`, `settle` | drain basis §13 |
| A floor crossing keeps clear of the holes already there, authored or laid earlier in the campaign: I-joist "2 x the larger hole" (ESR-1153 Table A fn1); an open-web crossing lands in an opening it fits, one run per D pocket | `routing/holes`, `resolve/mep_hole_chart`, `resolve/open_web` | `framing_bore_limits.md` §10-11, §14 |
| A floor's solid cross members (strongback, blocking, ledger, a solid-sawn sister) are bored only within D/3 (IRC R502.8.1, `joist_bore`, the check's own call): a legal crossing is priced as a joist bore, an illegal one is refused, and a falling run gets banded prisms to pass over or under | `routing/floor_bars`, `resolve/mep_crossings.is_solid_floor_member` | `framing_bore_limits.md` §15 |
| A tree's stack takes a wye anywhere down its plumb leg inside the tie band: its tie heights are rungs, tried highest first, each fixture tying at the first rung that routes; a fixture on the stack's own column keeps the head's verdict | `routing/drive/route_tree` (`_stack_rungs`), `Branches.drop_top` | `mep_tree_ripup_basis.md` §6 |
| A level edge through a blocked bearing-line bay stays inside its 2x6 box (crown under the top rail, sides in the bay); risers pass | `routing/bearing_bays`, `resolve/floor_blocking.bearing_bays` | `mep.run_through_blocking` |
| A falling run crosses a truss only at a height a free opening leaves it there: the complement of each station's bands is forbidden, a station with none is an all-z block naming the pocket's holder | `routing/gravity_webs`, `resolve/open_web.station_bands` | `framing_bore_limits.md` §13 |
| Open-web chords are flange prisms along each truss: a run crosses a truss through its web window, never rides inside a chord | `routing/obstacles` | drain basis §13 |
| A turn back along its own axis (a lav arm out to its wall tee and back) stays a vertex through simplification; its take-off is that vertex (UPC 908.2) | `routing/search._reverses`, `RouteProposal.snapped` | group basis §3 to §5 |
| 908.2 is graded strictly: a child rising more than it runs is a 908.1 vertical wet vent, a dry-vented lavatory's drop included; a closet may drop to the drain | `resolve/mep_trap_arm.grade_wet_vent`, `routing/drive/route_fixture_wet` | group basis §4, §5 |
| A duct search is bounded at 1,000,000 labels (and by wall seconds only with `--max-seconds`), then refuses with `stopped` set ("a budget, not a proof"); a step that would cross the route's own lane is refused | `routing/duct_search` | duct basis §7.2 |
| A duct proposal carries its `DuctStandard`; an elbow snaps within 10 degrees of the stamped angles, the one snap the catalog and the bill share | `RouteProposal.duct_standard`, `resolve/duct_standard.ELBOW_SNAP_DEG` | duct basis §7.5 |
| Condensate (`sanitary=False`) is laid at 1/4"/ft and goes to 3/16 or the IMC 307.2.1 floor of 1/8 only when that beats the 768 in-per-in/ft penalty (or 1/4 refuses); `mep.drain_slope` FAILs below 1/8 and ADVISES below 1/4; cleanouts only on sanitary runs | `routing/gravity.graded_route`, `resolve/mep_slope`, `routing/drive/route_cleanouts` | `mep_condensate_routing_basis.md` §4, §5, §8 |
| A tree tie is ON its collector (1/8"); the step into it may cross the collector, never ride or leave it; a branch ties into a plumb drop's side at its own height; a refusal is reported per fixture | `drive/lattice_nodes.TIE_TOLERANCE_M`, `gravity_band.band_obstacles`, `route_tree_branches.Branches` | drain basis §13 |
| A flat rectangular duct reads its half-height in z, not its plan radius: corridor windows and tiers, floor-member and bar windows, bearing-bay boxes, rails | `RoutingSpace.z_r`, `Penetrations.z_r`, `floor_bars.crossed` | duct basis §5 |
| A recessed can's housing is a hard prism (kind `can`) over its body; it nominates no lattice line and its edges are tested exactly, as a round prism's are | `resolve/can_housings`, `routing/obstacles`, `graph._NO_TURN` | `mep.ceiling_can_framing` |
| A trunk's gate offers its middle plane and both extremes, so a run on the middle plane (catlin's PR-B-HW-BATH2) is passed on a tier | `supply_tree.gate_for` | `mep_supply_trunk_basis.md` §5 |

**A fixture's arm and vent.** `--fixture` on a drain fixture searches the arm and its vent
together: the arm's reachable take-offs (`arm_reach`) seed the gravity search at their arm
cost plus the vent's cost-to-go, and the vent is read back off a 3D lattice in which
finished rooms are hard. The pair is proposed and evaluated together (`A + B`). The arm is
laid at the trap — a tub, shower or floor drain at the floor traps 3" under its datum
(`under_floor_weir_m`) — holds grade to the take-off, and drops plumb there (`route_fall`).
An arm that may end on a dry-vented bathroom-group drain as a UPC 908.2 wet vent is offered
that join as a goal, graded by the check's own walk (`route_fixture_wet`,
`resolve/mep_wet_tie`); the proposal then carries no vent, and its notes say which runs to
upsize and which vent's `serves` to extend. A fixture whose authored arm already meets a vent
(wet vents graded) is noted and its drain proposed alone. A refusal prints a **take-off
table**: every candidate, its wall and arm length, and the first thing a plumb riser from
the arm meets (`route_takeoff_table`); `--counterfactual` lifts those blockers in the vent
lattice too, and `--summary` drops each row's station. **Cleanouts** a proposed drain needs are placed
on it, each with access (wall, floor or ceiling), cap point and concealment; a concealed
one pays `cleanout_concealed_in`, and every one `cleanout_in`, so a route needing fewer cleanouts
ranks higher.

**Limitations.** `--fixture` offers a wet vent only onto a drain already authored (`--group`
lays the whole group); seeds keep the two cheapest take-offs (`keep=2`); a vertical barrel's
stack pitch is left to the check; a tie's fitting is named but not priced; rack lanes exist
only inside `--house` and `--manifold` campaigns. `--tree` prints each branch graded alone, so
a branch meets the authored drain another branch replaces; the scorecard grades the tree as
one network. Neither catlin bathroom group lays whole: BATH2 lays its SH arm, 3" wet vent and
dry vent and refuses TUB and WC; SUITEBATH stays the authored three-vent design. On `tree:main`, P8 re-lays BATH2-TUB one size up onto BATH2-SH. Its 2" group is a 339 x 416
plan lattice (`max_candidate_lines` 450; its 1.5" form was 315 x 393 before UPC 2018's 2" drains):
all three size groups build and 8 of 8 fixtures lay (395 s wall measured with other runs on the
machine: search 69 s for the 2" group, 1.18 GB peak). The stamped Linx elbow has no published
centre-to-face (its catalog gives only rC ≈ 1.5 d1; the 1.5 D radius stands in), and the flex bend radius and the GV0772 transition length are unread
(counted 0, and said so).

## Interpret and accept

Read refusals, evaluation changes, and coverage gaps before comparing route costs. An
UNKNOWN or ungraded area is not a pass. Missing fitting patterns and laying lengths
remain disclosed; a route's centreline does not establish a fitting's physical clearance.
Authored duct sizes win over equal-friction advice. Approximate equipment ports remain
preliminary; exact ports constrain the termination.

An exact port with a `ServicePort.direction` is also left along that axis: the search starts
(or ends) at the tip of a straight stub, one outside diameter plus a 2" fitting allowance
(`routing/drive/route_ports.py`), and the stub is put back on the found path, so a water heater's
upward port yields a vertical first leg. A stub that runs into anything but its own machine
is a refusal naming the obstruction. Oblique directions, approximate ports, tee lines and
gravity runs are not constrained. The stub's travel and one bend where the route turns at its
tip are priced into the proposal's cost (`port_stub_stated_in`, `port_stub_bend_in`) after the
search, so they change a reported cost, never a route. `PortKit` leads and duct tip turns are
not added (`duct_search` already charges the start heading). The search has no heading at a
terminal, so `forbid_port_reversal` cuts the tip's lattice step back along the stub toward the
port, both ways, right after each `build_graph` (`_propose`, `space_for`): a route may not
leave or reach the tip over its own stub (drain basis §11). A reversal that still reaches
`attach_priced` is noted and never priced as a bend.

**What a proposal replaces.** `--evaluate` removes from the candidate plan the run of the
proposal's own name and any same-system run whose `serves` it covers, so a route is never graded
against its own ghost. `RouteProposal.replaces`, when set, is the whole answer: a supply trunk
serving what its service lateral serves must not delete the lateral, and a tree stands in for
runs no tag names. Otherwise a run the proposal ties INTO (an ancestor of what it replaces, with
an end of the proposal on it) stays, however much of its `serves` the proposal covers
(`drive/replaced.replaced_tags`, `_tied_into`).

**A target whose terminals cannot be derived** (no sump pump names its line; the receiver has
no modelled riser; nothing downstream of a drain) is an `EndpointRefusal`: a `Refusal` with no
lattice counts and `cause`, `element` and `fix` in its payload. The finders log a `Miss` through
`routing/drive/route_miss.miss()` and `route_propose.endpoint_refusal` takes the first one; a fixture end
standing in a door or duct carries `TerminalBlock.payload()` as `terminal`. Nothing parses
sentences, and the rendered line is unchanged.

Blocker mobility comes from geometry kind: fixed, movable service, priced volume, or
unknown. A failed search is not proof of impossibility: inspect `established`, the searched
margin, shortages, and reachable-node counts. A counterfactual prices a world with one
blocker lifted; that blocker still needs a route. A sweep moves the drain point, not the
fixture, and does not establish trap-arm or fixture-clearance compliance.

`--manifold EQ-TAG` targets each supply run whose tie-in resolves to an exact outlet port
of that machine (`resolve/mep_tie_ins`: a first vertex on a port outranks a run passing
over it). Each search ends at its port's stub tip, and the branches share one occupancy, so
`--orders`, `--rip-up`, exit codes and `--json --summary` are the campaign's.
`mep.water_manifold_ports` grades that every outlet carries exactly one run.

**Choosing among orders.** `--orders N` lays the campaign in up to N conflict orders, ranked
by refusals, then skips. When the network is evaluated (`--evaluate`, or `--json`), the orders
tied with the best on refusals and skips form a shortlist of at most `min(N, 3)` (only when
there are two or more), each graded against one shared baseline and classed **constructible**
— the evaluation resolved, no introduced FAIL in `route_check_groups.CONSTRUCTION_CHECKS`
(bores, run interference, finished volume, freeze exposure) and no fitting `forbidden_turns`
refuses — or **provisional**. The shortlist ranks constructible first, then introduced FAILs,
UNKNOWNs, then cost. Fittings, penetrations and supports are in cost; an unplaced required
cleanout is not, but its `mep.drain_cleanouts` FAIL counts in the FAIL tiebreak. A grade never
outranks a refusal. `orders_tried` rows carry `grade` (`class`, `refused`, `fail`, `unknown`,
`construction_fail`, `forbidden_fittings`), null when ungraded; the scorecard's campaign rows
use the same selection.

Campaigns normally lay drains deepest first, then vents, ducts largest first, supply, and
conduit. Accepted proposals occupy space for later searches. The runs a campaign replaces are out
of the way while it works; every other authored run is an obstacle, and rip-up lifts only what the
campaign laid. A target with no route keeps its authored run, and what was laid across that run is
laid again clear of it, at most once per target in the campaign; past that it is refused and says
so. The report lists both (`kept`, `relaid`).

A conduit proposal keeps its raceway's pull boxes (`ConduitRun.pull_points`). Authored boxes
the new path still passes within 6" are kept (a vertex is inserted beside a straight stretch);
the rest are dropped and counted. Then a pull point goes at any vertex that would take a
section past 360 degrees of bends (the `conduit_pulls` measure). The proposal prints
`pull_points=(...)`, notes `pull points: kept N authored, added N, N no longer on the path`,
and carries `pull_point_assignment` in the JSON. `material` and `circuits` are echoed too.

Paste into the correct storey's `# haus: editable` source and explain why it changed.
Pipe/duct elevations are relative to that storey; conduit elevations are project-frame
absolute. Let `haus fmt` mint uids. Record a `haus trial --record` baseline before editing,
then run `haus fmt`, `haus trial`, inspect the drawing, and run repository verification.

**A finding says which way to move.** The run findings (interference, finished volume, member,
stud, plate, deck, slope, drain reach, ports, duct ends, cleanouts) name the leg by its path
points (from 1), the point and the centreline as the plan states them, and the smallest plan
and vertical move that clears that one finding (`checks/mep/run_moves.clear_by`, `slope_moves`,
`run_ends.reach_text`). A move is tried with the check's own measure, then against the other
runs, the framing and the finished rooms (`run_surroundings`), and says what it meets; beams,
openings and equipment are not tried. It is one way out of that contact, never "the fix".

## Minor systems

- **Condensate** (`sanitary=False`) falls at the engine's drain grade, 1/4"/ft; Rheem's 1/8" is
  second-hand and not encoded. Its parent is where it was authored to land, at the parent's
  invert there (`route_roots._landing`), not the chain's lowest vertex. No cleanouts.
- **Radon** campaigns as a vent (it rises to the same stack); **sump discharge** as supply (a
  pumped line has no grade, and the goal is fixed). Gas has no trade and is named in `skipped`.
- **Sump discharge** roots on the receiver's derived riser (`<receiver>-EXT-RISER`) at the line's
  authored end elevation, and is held through its cast sleeve (`SP-B-N4-SUMP`, `sleeve_hold`) like
  `--hold-upstream`: the tail from the first vertex past the wall is searched, never under the
  footing (UPC 314.1).
- **Cleanouts** (UPC 707.4) are placed on sanitary runs only.

Evaluation follows replaced runs: a valve or stop on a replaced run moves to the proposal piece
within 3" of its station (else `<run>-PROPOSED`); a bond end, `Register.duct_ref` or any
`from_ref`/`to_ref` naming a replaced run is re-pointed at its `<run>-PROPOSED`. A drain proposal
ties in only at its arrival end. A branch never tees within r1+r2+clearance of a bend of its host,
and a supply end on a shower-assembly inlet leaves on a straight stub along the valve axis
(`routing/drive/route_fixture_inlet.py`, applied in `_endpoints`).

What the router still cannot do, and its size caps: [routing-limits.md](routing-limits.md).

## Read only the relevant implementation

`routing/drive/` turns a target's tag into a proposal: terminals, tie-ins, gravity profiles, drain
trees, cleanouts. It prints nothing and imports no check. `cli/` keeps the options, the reports, the
grading and the modes that still read a house's preferences for their ends.

| Responsibility | Modules under `packages/engine/src/typehaus/` | Tests |
| --- | --- | --- |
| CLI, reports, artifacts | `cli/cmd_route`, `cli/route_propose` (one proposal pass), `cli/route_options` (parsed options, `not_built`), `cli/route_report` | `test_route_reporting`, `test_cmd_route` |
| Terminals and tie-ins | `routing/drive/endpoints` (`Endpoints`), `routing/drive/model_reads`, `routing/drive/lattice_nodes`, `cli/route_support`, `cli/route_endpoints_duct` (duct and raceway ends), `routing/drive/route_roots`, `routing/drive/route_miss` (structured misses), `resolve/mep_ports` | `test_cmd_route`, `test_route_metadata` |
| Drain tree, rip-up, lift | `routing/drive/route_tree`, `routing/drive/route_tree_group`, `routing/drive/route_tree_branches`, `cli/route_tree_lift`, `routing/drive/route_supply_roots`, `routing/drive/route_tree_upsize`, `routing/drive/route_tree_ledger`, `routing/tree_ripup` | `test_routing_tree_ripup`, `test_cmd_route` |
| Bathroom group (908.2) | `cli/cmd_route_group`, `routing/drive/group_ties`, `routing/group_order` | `test_routing_group` |
| Supply trunk and tree | `cli/cmd_route_supply_tree`, `cli/route_supply_group`, `routing/supply_tree`, `resolve/riser_cover`, `routing/terminal_block` | `test_routing_supply_tree`, `test_routing_riser_terminal` |
| Fitted duct search | `routing/drive/route_duct_search` (the one entry), `routing/duct_search`, `routing/duct_fittings`, `routing/drive/route_ports` | `test_routing_duct_fittings` |
| Space and graph | `routing/space`, `routing/obstacles`, `routing/graph`, `routing/edge_prices` (an edge is priced, and its member cuts judged, when it is first read) | `test_routing_graph`, `test_routing_perf_guard` |
| Search and gravity | `routing/search`, `routing/gravity*` (incl. `gravity_grid`), `routing/tree` | `test_routing_oracle`, `test_gravity_search`, `test_routing_vent`, `test_routing_hole_spacing` |
| Minor systems | `routing/drive/route_roots` (sump and condensate ends), `routing/campaign` (trades) | `test_routing_minor_systems` |
| Plumber's rules | `routing/members`, `member_lines`, `holes`, `bearing_bays`, `rails`, `fitting_room`, `compaction`, `tidy`, `trap_vent`, `rack` | `test_routing_members`, `test_routing_hole_spacing`, `test_routing_compaction`, `test_routing_tidy`, `test_routing_trap_vent`, `test_routing_supply` |
| A new house | `cli/cmd_route_grow`, `cli/route_grow_lay` (the searches), `routing/grow` (what is not reached, and from which runs), `cli/route_start` (what to draw first) | `test_routing_grow`, `test_route_start` |
| Tie along a drain | `routing/drive/drain_line`, `cli/route_tie_choice` | `test_routing_tie_along` |
| Fixture vent, cleanouts | `routing/drive/route_fixture_vent`, `routing/drive/route_cleanouts`, `resolve/cleanout_rules` | `test_drain_cleanouts` |
| Scorecard | `cli/route_scorecard`, `route_scorecard_targets` (reads the house's `route_scorecard.toml`), `route_scorecard_modes` (how each mode is proposed) | `test_route_scorecard` (`-m autorouter`) |
| Campaign policy | `routing/campaign` | `test_routing_campaign`, `test_routing_campaign_cli` |
| Candidate grading | `cli/route_eval`, `routing/drive/replaced` (the runs a proposal replaces) | `test_route_eval` |
| Shared geometry | `resolve/mep_envelopes`, `resolve/mep_bores`, `resolve/mep_fittings` | Corresponding MEP tests |

Routing imports model/resolve/quantities, never checks. Only CLI adapters coordinate the
router with its grader; `test_package_leaves` enforces the dependency boundary. Independent
numerical notes remain in `houses/catlin/notes/mep_drain_routing_basis.md`,
`mep_duct_routing_basis.md`, `vent_grade_basis.md`, `mep_tree_ripup_basis.md`,
`mep_group_wet_vent_basis.md`, `mep_supply_trunk_basis.md` and `mep_condensate_routing_basis.md`; `routing/oracle.py` maps them to
modules and tests. Keep equations, tolerances, and local algorithm invariants beside code.

`test_routing_campaign_cli` runs a real campaign and is opt-in: after editing
`typehaus/routing/`, run `pytest packages/engine/tests/test_routing_campaign_cli.py --autorouter`.
