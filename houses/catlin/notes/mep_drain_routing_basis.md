# The suite-bath drain group — routing basis, and the oracle for `typehaus/routing/`

**House:** catlin, Minnesota (MN 2020 Residential Code, adopting the 2018 IRC).
**Group:** `RM-S-SUITEBATH`'s three fixtures and the stack that takes them —
`PR-M-S-SUITE-DRAIN` and the three branches authored onto it 2026-09-07.
**Oracle for:** `typehaus/routing/gravity.py` (§2), `routing/corridors.py` (§3),
`routing/graph.py` + `routing/search.py` (§4), `routing/tree.py` (§5); and, from the other
end, `mep.fixture_drain_reach` (§1). Reproduced numerically by
`tests/test_routing_oracle.py`.
**What this is not:** a fitting take-off, a venting design, or a claim of optimality. §6.

> **2026-12-26:** the suite bath was turned round (DESIGN-LOG, "Suite bath turned round a 60 in. vanity"). The
> points below are the worked example the oracle test keeps, not today's fixtures.

Every number below is recomputed here from the authored model, with the arithmetic shown, so
a reviewer can check the chain without opening the engine. Plan coordinates are inches in the
project frame; elevations are inches, project-absolute, and are **pipe centrelines** — see
`model/mep.py` on `PipeRun.elevations`, which settled that convention on 2026-09-07.

---

## 1. The four terminals, and the gaps that said nobody had drawn them

This storey had two stacks and no branch piping at all until 2026-09-07. Three of the four
points below are fixtures; the fourth is the root they have to reach.

| point | plan (in) | how it is derived |
|---|---|---|
| `FX-S-SUITEBATH-WC` | (134.81, 250.625) | its own position (since 2026-10-30 its type's DRAIN port, the 12" rough-in flange, at (134.81, 251.906) since 2026-12-24; the gap below is the 09-07 world's). A water closet is the one common fixture with no hot connection, which is the model's only reliable signal that a fixture is floor-drained — `resolve/mep_sleeves._expected_drain_point` |
| `FX-S-SUITEBATH-LAV` | (165.5, 268.0) | the cabinet stands at (165.5, 254.13) and needs hot water, so the derivation projects it onto `wall_ref` `W-S-SN3`'s axis at y=268 — the wet wall the waste actually turns down in. Since 2026-11-28 it is on `W-S-C2C` and its DRAIN port is (212.75, 219.0); the gap below is the 09-07 world's |
| `FX-S-SUITEBATH-TUBSH` | (197.615, 251.875) | **authored** `drain_position`. Left to the convention it landed on `W-S-C2C`'s axis at x=216, inside a bearing wall's studs. Since 2026-11-28 (option R) it is the right-drain 71370126 on `W-S-SN3`, w-and-o at (204.365, 250.0); 2026-11-08..28 it was (197.615, 251.875) against the furred `W-S-SBF`. The gap below is the 09-07 world's (y 204.625..264.625, point at 261.125, 3 1/2" in) |
| root: `PR-M-S-SUITE-DRAIN` head | (156.0, 202.8) | the stack's top vertex, at elevation 115.5 |

**The gaps, hand-worked.** Straight-line plan distance from each fixture's drain point to the
nearest pipe of any run naming it — which, before the branches existed, was the stack head:

    WC   √((156 − 134.81)² + (202.8 − 250.625)²) = √(21.19² + 47.825²)
         = √(449.02 + 2287.23) = √2736.25 = 52.31"
    LAV  √((156 − 165.5)²  + (202.8 − 268.0)²)   = √(9.5²  + 65.2²)
         = √(90.25 + 4251.04) = √4341.29 = 65.89"
    TUB  √((156 − 197.615)² + (202.8 − 261.125)²) = √(41.615² + 58.325²)
         = √(1731.81 + 3401.81) = √5133.62 = 71.65"

`mep.fixture_drain_reach` reported 52.3", 65.9" and 71.6". **That check's 12" threshold is
this measurement and its siblings**: across the whole house the distribution was bimodal with
an empty band — fixtures a branch actually reached measured 0"–8", the nine without measured
15.6" and up. Twelve inches sits in the hole with about 50% of margin either side.

**Note the TUB number moved when the model got more honest, not less.** Before
`drain_position` was authored it measured 67.9" — smaller, and to a point inside a wall. A
routing engine aimed at the old number would have solved the wrong problem.

---

## 2. The head budget, term by term

This is the arithmetic `GravityProfile.invert_at` has to reproduce: an invert is a derived
monotone potential, `invert = start − slope × developed plan length`, and nothing else.

**The 3" collector, `PR-M-S-SUITE-WC-DRAIN`, as authored.** Flange at the finished floor,
drop, east in its bay to the x=144 lane, south across the trusses, east onto the stack
(2026-10-26: the south leg moved 134.81 → 144 to clear the truss webs; 2026-10-30: the flange
moved 1.781" north onto the Aquia IV's 12" rough-in, its `FX-TOTO-AQUIA-IV` DRAIN port, and
the head rose 1/4" so the longer south leg still clears `DU-M-ERV-R-STUDY` at y=242.3).
**2026-11-05:** it now loops north under `W-S-SN3` (y=266.25) before the x=144 lane so its
vent rises plumb from the crown. **2026-11-06 (TrimJoist J12, decision #117):** the north leg
leaves the flange at its own x=134.81 (J12 pocket D9) and the first 4.69" east leg is gone;
the south leg stays on x=144 (D10, open on the ERV decision, `plans/TODO.md`).

**`PR-M-S-BATH1-WC-DRAIN` (2026-10-31).** `FX-S-BATH1-WC` moved 1.78" west onto `W-S-W1`, so
its flange is at x=18 1/2", the 12" rough-in. The closet bend now also offsets 1.78" east,
back to x=20.278": on x=18 1/2" the south leg sat on `FS-S-WEST`'s 1'-5 1/2" truss web. Every
invert and the downstream legs are unchanged.

As authored since 2026-12-26, with the water closet on the north wall:

| leg | from → to | plan length | fall | slope |
|---|---|---|---|---|
| flange drop | (164.25, 251.906) 120.75 → 115.7 | 0 | 5.05" | vertical |
| west | → (155.75, 251.906) 115.5 | 164.25 − 155.75 = 8.5" | 0.20" | 0.20 × 12 / 8.5 = 0.282"/ft |
| north | → (155.75, 266.25) 115.15 | 266.25 − 251.906 = 14.344" | 0.35" | 0.293"/ft |
| west | → (144, 266.25) 114.85 | 155.75 − 144 = 11.75" | 0.30" | 0.306"/ft |
| south | → (144, 246) 114.4 | 266.25 − 246 = 20.25" | 0.45" | 0.267"/ft |
| south | → (144, 216) 112.6 | 246 − 216 = 30" | 1.8" | 0.720"/ft |
| east | → (150, 216) 111.0 | 150 − 144 = 6" | 1.6" | 3.2"/ft |

Developed plan length 90.844" = 7.570 ft; the 0.25"/ft of UPC 708.0 asks 1.893" of the 4.7" of fall. The flattest
segment is the first south leg's 0.267"/ft, +0.017"/ft, which is what `mep.drain_slope_margin` reports. The tub ties
onto that leg at y=262.25, where the collector reads 114.85 − 0.45 × (4/20.25) = 114.761 against the arm's 114.8;
the lav's branch ties at y=228, 113.32 against 114.4.

**The table until 2026-12-26**, with the water closet on the west wall:

As authored since 2026-11-08, when the drop went 1.35" deeper so the south leg passes the 256"
truss inside J12 pocket D10 (2026-11-05 it ran 4.69" east, 13.844" north, 4.5" east before
the south legs; before that 9.19" east, 36.406" south, 6" east):

| leg | from → to | plan length | fall | slope |
|---|---|---|---|---|
| flange drop | (134.81, 251.906) 120.75 → 115.4 | 0 | 5.35" | vertical |
| north | → (134.81, 266.25) 115.1 | 266.25 − 251.906 = 14.344" | 0.30" | 0.30 × 12 / 14.344 = 0.251"/ft |
| east | → (144, 266.25) 114.85 | 144 − 134.81 = 9.19" | 0.25" | 0.326"/ft |
| south | → (144, 246) 114.4 | 266.25 − 246 = 20.25" | 0.45" | 0.267"/ft |
| south | → (144, 216) 112.6 | 246 − 216 = 30" | 1.8" | 0.720"/ft |
| east | → (150, 216) 111.0 | 150 − 144 = 6" | 1.6" | 3.2"/ft |

Developed plan length 79.784" = 6.649 ft (the two east legs still sum to 9.19"); total fall
below the drop 4.4" (5.75" before 2026-11-08); **mean 0.666"/ft**, and the flattest segment is
the north leg's 0.251"/ft against ch. 4714 (UPC) 708.0's 0.25"/ft minimum, which asks 1.662"
of it. The surplus is in the total (4.4 − 1.662 = 2.738"), not in the first leg: that 14.344"
holds +0.001"/ft, which is
what `mep.drain_slope_margin` reports. (2026-12-24: the flange moved 1/2" south off the truss
chord, from 252.406 and 0.260"/ft; 3/4" would fall under the minimum.) (2026-09-26: the tie dropped 112.0 → 111.0 so the attic branch's street
sanitary tee can spigot into this branch's combo, 3 1/2" apart — Charlotte Pipe
SUB-PAC-PVC-DWV, parts 501 and 403.) `mep.drain_slope` grades the flattest and reports it.

**The rest of this note is the 2026-09-07 geometry, and it stays that way on purpose.** The
stack left the master closet on 2026-09-23 — head (156, 202.8) → (150, 216) — and the
collector shortened with it. The router's oracle (§1, the slack arithmetic below, §4, §5)
is a fixed world: the stack head at (156, 202.8) and 115.5, the collector 69.015" = 5.7513 ft
over (134.81, 202.8) and (156, 202.8). Re-deriving it would change no search property it
tests; `tests/test_routing_oracle.py` holds both.

**Why the drop bottom is 116.5 and not higher.** The south leg crosses the trusses, so the
pipe's crown has to stay inside the chord-to-chord window of §3, whose top is 118.5. A 3"
pipe centred at 116.5 crowns at 118.0 — 1/2" of margin. At 117.0 the crown is exactly on the
chord, and the routing engine must treat that as infeasible rather than tight: the search's
terminal test is the head budget, and the budget is bounded above by geometry, not by
preference.

**The minimum-slope feasibility statement.** Over 5.7513 ft at 0.25"/ft the collector needs
1.4378" of fall. The available head is (117.0 ceiling on the start) − (115.5 stack head) =
1.5". **Slack: 0.0622".** That is the sense in which this terminal's route is nearly unique,
and it is the whole argument of §5.

**What that 0.0622" is NOT is this run's build margin**, and the distinction matters because
the number has been read the other way. It is measured to the stack **head** at 115.5,
because that is the arrival a *search* must assume before it knows where on the barrel the
tie will land. The authored run tied at **112.0** (111.0 since 2026-09-26), 3.5" lower, so what the pipe as
drawn holds is **3.062" of surplus fall** in that world (0.779"/ft flattest then; the
current run's surplus is §2's 2.748", spent mostly past its first legs). `mep.drain_slope_margin` is the check that reports the build number; `slack_in` is
an ordering key and reports the search number. Had the stack head stayed at 115.5 with the
collector tying there, rather than at 112 on the barrel below it, there would have been 1/16"
in hand — which is exactly what makes 0.0622" the right *ordering* number and the wrong
*margin* number.

**The two arms** (since 2026-11-05; the tub's is 2" since 2026-11-10, 3 DFU): the tub's ties onto the collector's south leg, and
the lav's onto the tub's, each fixture with its own vent tee at the top of its drop:

| arm | route | start → end | ties onto |
|---|---|---|---|
| LAV | (165.5, 268) tee 141.43 ↓ 116.2 → (165.5, 264) | 141.43 → 115.85 | the tub arm, at x = 165.5 |
| TUB | (197.615, 264) tee 117.38 → (155.75, 264) → (155.75, 228) → (144, 228) | 117.38 → 114.45 | the collector, at y = 228 |

Each end elevation is checked against its parent's own **centreline** at that station
(`pipe_invert_at` interpolates the authored elevations, and an authored elevation is a
centreline — see `model/mep.py`). An arm entering in the parent's upper half is an ordinary
side entry; `mep.drain_tie_in` grades it. At y=228 the collector reads
114.4 − 1.8 × (18/30) = 113.32 against the tub arm's 114.2, **0.88" above** (2026-11-08); at x=165.5 the
tub arm (171 → 155.75, 115.6 → 115.25 since 2026-11-10, 2" and 1/4" lower under
PR-A-HW-STUBATH) reads 115.6 − 0.35 × (5.5/15.25) = 115.474 against the lav's 115.85,
**0.376" above**.
Both are inside `_TIE_IN_INVERT_TOL_M` (1"), which keeps `drain_tie_ins` linking them and
`accumulated_serves` rolling the load up.

---

## 3. The bay, hand-derived from the authored `JoistSpec`

`params/second_deck.py` states the west half as
`JoistSpec(member="11.875 floor truss", spacing=inch(16), direction="x")`.

    direction "x"     ⇒ trusses run in x, so their LINES are at constant y
    spacing 16"       ⇒ truss lines at y = 16n, n ≥ 1; bay centres at y = 8 + 16n
    2x4 flat chords   ⇒ 3.5" wide, centred on the line
    clear bay         = 16 − 3.5 = 12.5"     ← what clear_bay_width_m() returns
    clear zone        = (16n + 1.75) .. (16(n+1) − 1.75)

The y = 0 edge is an LSL rim since 2026-11-18 (`JoistSpec.edge_rims`), and a rim bounds a
bay as a truss does. It is 1 1/4" wide with its outboard face on W-S-S's framing face at
y = 0.5" (`floor_ends.edge_rim_line`), so its centreline is y = 1.125" and its faces
0.5..1.75". The edge bay runs face to face, rim to the y = 16" chord:

    edge bay          = (16 − 1.75) − 1.75 = 12.5"   1.75 .. 14.25
    corridor station  = (1.75 + 14.25)/2 = 8.0"

The rim's inner face lands where the old y = 0 chord's did (0 + 1.75), so the edge bay is
the field bay again. Its centre-to-centre midpoint, (1.125 + 16)/2 = 8.5625", is not the
bay's: a rim is narrower than a chord, so `routing/corridors.py` measures face to face.

A 3" pipe on a bay centre therefore has (12.5 − 3)/2 = **4.75" either side**, and the widest
round section that fits a bay at all is 12.5". This is what `routing/corridors.py` turns into
a negative-cost channel: a leg running in **x** rides a bay and is cheap; a leg running in
**y** crosses the trusses.

**The vertical window is the constraint the plan view hides.** The members resolve
z 108.125..120 and the deck 120..120.75, so the structure is 11 7/8" deep. Chord-to-chord on
this truss is 8 7/8", which places the open web between

    108.125 + 1.5 = 109.625   and   120 − 1.5 = 118.5      (118.5 − 109.625 = 8.875 ✓)

So a **crossing** leg's outside must lie inside 109.625..118.5.

** AND "A 3 INCH PIPE" IS 3.500" ACROSS, NOT 3.000". ** The authored `diameter` is the
nominal the code tables are keyed on; 3" PVC DWV measures **3.500"** OD (ASTM D2665), and
`resolve/pipe_sections.py` is where the engine now converts one to the other. Worked at the
real size the admissible centreline band is **[111.375, 116.75]**, a quarter inch tighter at
each end than the [111.125, 117.0] this section used to state.

A leg **riding a bay** may use the full 108.125..120, because nothing is in the way along
it. Two different admissibility rules for the same pipe, decided by its direction relative
to `JoistSpec.direction`, and the reason a router that only knows "is it in a bay" produces
routes that cannot be built.

**Worked once for the collector, at 3.500".** Its south leg runs in y from 116.5 to 113.375:
crown 118.25 ≤ 118.5 ✓, invert 111.625 ≥ 109.625 ✓. Its east leg runs in x at y=202.8, in
the bay between the y=192 and y=208 lines (clear 193.75..206.25): the pipe spans
201.05..204.55, with 7.30" and 1.70" of clearance. Both admissible, by different rules.

Those are **whole-leg envelope** numbers — the crown taken at the leg's high end against the
chord ceiling — and the envelope is the conservative read, not the build margin. The high
end (y=250.625) sits in the 241.75..254.25 clear bay, where there is no truss at all.
`mep.run_member_crossing` grades the three truss lines the leg **actually crosses** and
reports **+0.944"** of crown at the tightest, `joist-0-015-0`. BLD-05's "half an inch of
clearance" was this envelope at the nominal size; both halves of that number have moved.

---

## 4. One escape graph, by hand

Deliberately tiny, so a reviewer can redo it in five minutes and check the engine against it.
This is the spec for `routing/graph.py` and `routing/search.py`; the numbers here are what
`test_routing_oracle.py` asserts.

**The world.** A 3×3 lattice on a 24" grid. Nodes at (24i, 24j), i,j ∈ {0,1,2}.

**The obstacle.** A chase whose inflated footprint (`radius + clearance`, already applied)
covers the centre node E. **E is REMOVED, not merely disconnected** — `build_graph` never
creates a node inside a hard prism — so ids are assigned to the eight survivors in
`(z, y, x)` order and E's number is never used:

          y=48   G(5)   H(6)   I(7)
          y=24   D(3)    ·     F(4)
          y= 0   A(0)   B(1)   C(2)
                 x=0    x=24   x=48

**Start** A, **goal** I. Supply pipe, so no gravity predicate — §5 adds that.

**Cost.** `g = travelled length + BEND × turns`, with **BEND = 24"** (one change of axis
costs as much as two feet of pipe). **Heuristic** `h = |Δx| + |Δy|`, Manhattan plan only, no
penalty terms — which is what keeps it admissible: a real path's bends can only add to it.

**State is `(node, incoming axis)`,** not the node alone. The bend penalty is a function of
the *turn*, so a node reached travelling east and the same node reached travelling north are
different states with different futures. A search without the axis in the state produces
staircases.

**Tie-break, stated because A* is otherwise non-deterministic and this oracle is byte-exact:**
`(f, node id, axis)` ascending, with axis order `+x < +y`.

**Expansion, in order.**

| # | popped state | g | h | f | pushed |
|---|---|---|---|---|---|
| 1 | (A, —) | 0 | 96 | 96 | (B,+x) g=24 f=96; (D,+y) g=24 f=96 |
| 2 | (B,+x) | 24 | 72 | 96 | (C,+x) g=48 f=96 — E is not there |
| 3 | (C,+x) | 48 | 48 | 96 | (F,+y) g=48+24+**24**=96 f=120 |
| 4 | (D,+y) | 24 | 72 | 96 | (G,+y) g=48 f=96 — E is not there |
| 5 | (G,+y) | 48 | 48 | 96 | (H,+x) g=48+24+**24**=96 f=120 |
| 6 | (F,+y) | 96 | 24 | 120 | (I,+y) g=120 f=120 |
| 7 | (H,+x) | 96 | 24 | 120 | (I,+x) g=120 f=120; (G,+x) g=120 f=168 |
| 8 | (I,+x) | 120 | 0 | 120 | **goal** |

Steps 5 and 6 are where the id tie-break is visible: both (F,+y) and (H,+x) sit at f=120,
and F's id of 4 pops before H's 6. Step 8 is where the AXIS tie-break is: two states for
the same node I at the same f, and `+x` before `+y`.

Eight pops. The winner is **A → D → G → H → I**, length 96", one bend, **cost 120**, and it
wins the tie against A → B → C → F → I on the axis rule at step 8 alone — both are 96" with
one bend. Two things a reviewer should confirm from the table:

* **going round the obstacle costs 2 bends, not 4.** Any path that hugged the inflated
  footprint's corners would take four turns and cost 96 + 96 = 192. The lattice has no nodes
  there to hug, which is the point of building candidate lines from *offset obstacle edges*
  rather than from a uniform grid.
* **the heuristic never over-estimates.** At every pop above, `h` ≤ the true remaining cost:
  at (C,+x), h=48 against a real remainder of 72 (48" of travel and one bend).

---

## 5. Deepest first, not cheapest first

`routing/tree.py` builds the DWV branch→main topology as a directed Steiner tree by repeated
shortest path (RSPH): route one terminal to the root, then route each remaining terminal to
the *tree*, with nodes already on it costing zero. That is the standard heuristic and it is
the right one. **The one domain change is the order.**

RSPH conventionally takes the cheapest terminal first. Gravity makes that wrong, and this
group is the counter-example.

**Slack, per terminal** — the head each has left over after its own minimum fall, where the
start ceiling comes from §3's chord window and the required arrival is the stack head at
115.5. **These are ordering keys, not build margins**, for the reason §2 gives: the arrival
is the stack head because a search does not yet know where on the barrel the tie will land.
The routes these produce tie in lower and hold far more fall than the table shows:

Routes are **rectilinear** — `|Δx| + |Δy|`, which is what the router produces and what §4's
lattice can express — not the straight lines of §1:

| terminal | dia. | start ceiling | rectilinear route | fall @ 0.25"/ft | slack |
|---|---|---|---|---|---|
| WC | 3" | 117.00 | 21.19 + 47.825 = 69.015" = 5.7513 ft | 1.4378" | **0.062"** |
| TUB | 1 1/2" | 117.75 | 41.615 + 58.325 = 99.94" = 8.3283 ft | 2.0821" | 0.168" |
| LAV | 1 1/2" | 117.75 | 9.5 + 65.2 = 74.7" = 6.2250 ft | 1.5563" | 0.694" |

The water closet has **about a tenth** of the lavatory's slack, and for two reasons that
compound: a 3" pipe's crown is 3/4" higher than a 1 1/2" pipe's for the same centreline, so
its start ceiling is 3/4" lower; and the tub, which is the physically longest run, is on the
smaller pipe and therefore has the higher ceiling to spend.

**Length is not a proxy for slack, and these three are the counter-example.** The tub has
the LONGEST route and the SECOND-tightest budget; the lavatory has a shorter route and four
times the head to spend. Order by length and you get WC, LAV, TUB; order by slack and you
get WC, TUB, LAV. The two agree about the water closet here **by luck** — its route happens
to be both the shortest and the tightest, by six inches of pipe — and disagree about
everything after it.

**Why the disagreement is not cosmetic.** RSPH routes each terminal to the *tree*, and
nodes already on the tree are free. So the second terminal routed takes the direct lane and
the third bends around whatever the first two built:

* **slack order** puts the tub second. It spends its 0.168" getting to the 3" at y=228,
  and the lavatory — with 0.694" in hand — bends around it and joins 18" further up.
  Both fit. This is what is authored.
* **length order** puts the lavatory second. It takes the lane at the elevation *its* own
  budget allows, and the tub arrives third with 0.168" and a tree that is now in its way.
  Its shortfall lands in `unserved`, and the honest report is "no feasible route for the
  fixture with the least head", which is the terminal a length-ordered search was always
  going to fail on.

**And the water closet's luck runs out one edit from here.** Move the lavatory six inches
closer to the stack, or the closet six inches further, and length order routes a 1 1/2" arm
first, straight down the lane the 3" needs. RSPH then joins the closet branch to the nearest
tree node, which is that arm: a **3" closet branch discharging into a 1 1/2" line.** Table
703.2 does not permit it, `mep.pipe_sizing` fails it, and the search reported a feasible
tree. Ordering by slack cannot produce that outcome, because the pipe with the least head is
always the pipe that gets the lane.

**So the ordering key is `required invert`, ascending** — the terminal whose route is most
nearly forced goes first, and the ones with slack bend around it. A terminal with no feasible
route lands in `unserved` with its shortfall in inches; it is never dropped.

---

## 7. Two lanes, and why there is no third

`routing/alternatives.py` offers more than one route by **penalty re-search**: route A is the
plain search, then the lanes A rode are multiplied by a factor and the search is run again on
the dearer copy, with every result re-priced on the *original* weights. §4's lattice is the
smallest world where the whole mechanism is checkable by hand, so it is reused here.

**The world is §4's**, unchanged: eight nodes, E removed, every edge 24", BEND = 24",
start A, goal I.

**How many simple paths are there, really?** Enumerate them. From A the only moves are to B
(+x) and to D (+y).

* Take **B**. B's surviving neighbours are A and C — E is gone — so the path is forced to C.
  C's are B and F, so it is forced to F. F's are C and I. Path: **A–B–C–F–I**.
* Take **D**. By the same argument through G and H: **A–D–G–H–I**.

A path may not revisit a node, so there are **exactly two**, and they share **no edge at
all**. Both are 96" of travel with one bend, so both cost **120**.

**Round 0.** The unpenalised search returns A–D–G–H–I — §4's answer, and the tie against
A–B–C–F–I is broken at the last pop by the axis rule, not by this module. **Route A must be
byte-identical to §4 and is.**

**Round 1.** A's legs are the vertical x = 0 from y = 0 to 48, and the horizontal y = 48 from
x = 0 to 48. The band round a leg is `max(2 × (radius + clearance), 12")`, and in this world
radius and clearance are both zero, so it is **12"**. The grid step is 24", so the band round
x = 0 reaches x = ±12 and catches the two edges *on* x = 0 and nothing on x = 24. Six edges
are tripled: A–D, D–G (x = 0, axis y) and G–H, H–I (y = 48, axis x). The penalised cost of
A–D–G–H–I is therefore 4 × 72 + 24 = **312**, and A–B–C–F–I is untouched at **120**, so the
second search returns it.

**Re-priced on the original graph it is 120**, which is the number a reader compares — not
the 120 it happened to have on the penalised copy, and never the 312 the incumbent was
quoted at there.

**Accepted?** Shared fraction is measured by length against every route already accepted.
The two are edge-disjoint, so it is **0.0**, comfortably under the 0.5 line. Accepted.

**Round 2.** Both lanes are now dear. Every edge in the world lies on one of them, so the
search returns whichever is cheapest — A–D–G–H–I again, at 312 penalised — and its shared
fraction against an accepted route is **1.0**. Rejected. Nothing changes on any later round,
and the loop stops at its `3 × k` bound.

**So `k = 3` yields exactly 2.** That is the assertion, and it is the one that matters: this
module returns *fewer* than asked rather than padding the list with the same route wearing a
jog. A lane that is the only lane is a fact about the building.

**What a reviewer should confirm from the above.**

* **The factor must be ≥ 1.** At 0.5 the tripled lane would be *halved* instead and round 1
  would return A–D–G–H–I at 60, which is the same route offered as an alternative to itself.
* **Nodes are never removed.** I is on both lanes and is penalised on round 2; it is still
  reachable, so a forced tie-in can always be reached. Deleting taken edges would have made
  round 2 report "no route" — a refusal manufactured by the alternatives machinery rather
  than by the building.
* **The band is a lane, not a line.** Penalising only literally-collinear edges would let a
  2" branch find "another route" one candidate line — sometimes a sixteenth of an inch —
  away from the one just offered.

---

## 8. A drain searched where it falls, by hand

`routing/gravity_search.py` puts the developed length **into the search state**, so the
invert is known at every relaxation rather than applied to a finished plan route. This
section is the smallest world where that changes the answer, and the answer it changes is
the important kind: the search returns a **dearer** route because the cheaper one runs out
of head at a truss.

**The world.** A 24" grid, two rows of four, every node at z = 0. Ids in `(z, y, x)` order,
as §4 states:

          y=24   E(4)   F(5)   G(6)   H(7)
          y= 0   A(0)   B(1)   C(2)   D(3)
                 x=0    x=24   x=48   x=72

**Start** A, **goal** D. Two simple paths, and they are the whole of the world:

* **S, the short one:** A→B→C→D. Three 24" edges, **72" of travel, 0 bends, 6.00 ft
  developed.**
* **L, the long one:** A→E→F→G→H→D. Five edges, **120" of travel, 2 bends, 10.00 ft
  developed.**

**The upper row is a corridor and the lower one crosses a bedroom.** E–F, F–G and G–H ride
a joist bay at `corridor_discount_per_ft` = 8, so each 2 ft edge prices at 24 − 2×8 = **8**.
B–C crosses a finished room and pays 24" of penalty on top of its travel, so it prices at
**48**. `BEND` is **6"** here rather than §4's 24", which is the only other change from §4
and is what makes the comparison turn on head instead of on fittings.

**Costs, on the plain search's ruler.**

| path | travel | bends | cost |
|---|---|---|---|
| S | 24 + 48 + 24 = **96** | 0 | **96** |
| L | 24 + 8 + 8 + 8 + 24 = **72** | 2 × 6 = 12 | **84** |

**So `search.shortest_route` returns L.** It is cheaper by twelve inches of equivalent
travel, and everything about that answer is correct as far as the plain search can see.

(The discount is 8 and not 12 for a reason worth stating: `heuristic_floor()` returns
1 − 8/12 = **1/3**, so the A* heuristic at A is 72 × 1/3 = 24, comfortably under L's true
84. Price the bay at zero without telling `RouteCost` and the heuristic stops being a lower
bound — A* then never pops E at all and returns S for the wrong reason, which looks exactly
like this section passing.)

**Now the gravity.** The flange sets the ceiling at **116.50"**; the grade is the code
minimum **0.25"/ft**; the tie at D accepts anything at or above **114.00"**. And `FS-ORACLE`
crosses the bay at the middle of edge F–G, where the truss's web gives the centreline
**115.50" … 116.50"**.

* **S at the goal.** 6.00 ft × 0.25 = 1.50" of fall. Invert at D = 116.50 − 1.50 =
  **115.00"**, which clears the 114.00" tie by a full inch. Nothing on S crosses `FS-ORACLE`.
* **L at the goal.** 10.00 ft × 0.25 = 2.50". Invert at D = **114.00"** — exactly the tie,
  and feasible. A head-budget test taken at the END would pass this route.
* **L at the truss.** The crossing is the midpoint of F–G. Developed there is
  (24 + 24)/12 = 4.00 ft to F, plus half of F–G's 2.00 ft, = **5.00 ft**. Invert =
  116.50 − 1.25 = **115.25"**, and the window's floor is 115.50". **L is 0.250" below the
  web and is not a route.**

That quarter inch is the whole of §8. It is invisible to a search that solves the plan and
then lowers the pipe, because by then the lane is chosen and the only report available is
"the head budget does not close" — about a budget that closes perfectly well at the goal.

**What the label-setting search returns: S, at 96.** Twelve inches dearer, and the only one
of the two that can be built.

**Why the Pareto frontier is needed, and why dominance is safe.** At one `(node, axis)` a
label carries a cost *and* a developed length, and neither implies the other: the corridor
buys length with money, which is exactly what L does. So a state keeps every label that is
not beaten on both. A label is dropped only when another is **no dearer and no longer** (and
starts no lower), and that is sound because every constraint tested is monotone in the
invert once the ceiling is fixed — a longer route arrives lower, and lower is worse at a
window and worse at a tie.

**The one case that is NOT monotone.** A prism spanning only part of the drain's possible
band, `[required, ceiling]`, can be passed over or under. §8a is how the search reads it.

**Rises never.** A vertical edge downward lowers the ceiling for the remainder — a drop is
free fall and takes no grade — and a vertical edge upward is not relaxed at all.

## 8a. A duct over the lane, read at the drain's real height

Until 2026-11-03 a drain was tested for obstacles only in its one search plane, the TIE's
elevation (`cmd_route` searched `levels=[root z]`), while its real invert stood
`slope x remaining` above it. A duct at the drain's true height was invisible, and a duct at
the tie's height blocked a run that would have passed over it. `routing/gravity_band.py`
moves every hard prism that spans only part of `[required, ceiling]` out of the plan set and
grades it per edge as an interval of **start** elevations.

**The rule.** Over fractions `[t0, t1]` of an edge, with `d` developed feet at the edge's
start and `L` its plan length, the centreline spans `[start − s(t1), start − s(t0)]` where
`s(t) = slope × (d + t·L)`. It meets a prism `[z0, z1]` (already inflated by radius +
clearance) iff `start ∈ [z0 + s(t0), z1 + s(t1)]`. That interval is subtracted from the
label's band of legal starts; one in the middle leaves an "under" band and an "over" band,
and both become labels.

**The world.** Four nodes in a row, A B C D at x = 0, 24, 48, 72", every edge 24" of travel.
Ceiling **116.50"**, grade **0.25"/ft**, the tie at D accepts **≥ 114.00"**, so the lowest
start that reaches it is 114.00 + 6.00 × 0.25 = **115.50"**. One duct, `DU-ORACLE`, already
inflated, stands over x = 30"..42": a quarter to three quarters of edge B–C, developed
2.50 ft to 3.50 ft, so `s(t0)` = **0.625"** and `s(t1)` = **0.875"**.

| duct band | forbidden starts | under | over | answer |
|---|---|---|---|---|
| 114.50 .. 115.40 | 115.125 .. 116.275 | ≤ 115.125 | 116.275 .. 116.50 | **over, start 116.275"** |
| 114.50 .. 116.00 | 115.125 .. 116.875 | ≤ 115.125 | empty | **refused** |
| 115.40 .. 116.20 | 116.025 .. 117.075 | ≤ 116.025 | empty | **under, start 115.50"** |

* **Row 1 is the bug.** The old search saw nothing at 114.00" and drew the run at a 115.50"
  start, which puts it at 114.875" .. 114.625" across the duct — **inside** it. The new search
  starts at 116.275", clears the duct's top by 116.275 − 0.625 − 115.40 = **0.25"** at its
  near end, arrives at D at 116.275 − 1.50 = **114.775"**, 0.775" above the tie, and drops
  into it at D's station (`routing/drive/route_fall._fall`).
* **Row 2 is refused**: under the duct the run reaches D no higher than 115.125 − 1.50 =
  113.625", 0.375" below the tie, and over it there is no start left under the ceiling.
* **Row 3 is the ordinary case**: the arrival-anchored 115.50" start passes under, at
  114.875" against the duct's 115.40" floor. Nothing changes.

`tests/test_gravity_search.py` reproduces all three rows.

## 9. One fixture's arm and its vent, searched together: FX-S-SUITEBATH-LAV (2026-11-03)

**The arm.** The search proposes a 1 1/4" arm for the suite lavatory (the authored `PR-M-S-SUITE-LAV-DRAIN` is
Ø1.5", graded against 42", and runs 70.6" to its collector, 2026-11-05). Table 1002.2 allows **30"**
developed at that size, and over 30" at 1/4"/ft the arm falls 30 / 12 x 0.25 = **0.625"**.
While the arm is open the search may not drop (a fall of more than a pipe diameter before
the vent is an S-trap) and may not develop past 30". It closes at a take-off: a node on a
wall cavity's station whose clear width holds the vent and whose cavity reaches the 905.3
line (a wall that tops out under the fixture leaves the riser in the room), at most 30"
under the cavity (a floor's depth and a soffit below it), paying that node's vent
cost-to-go. `routing/trap_vent.py` (`arm_reach`, `takeoff_candidates`, `arm_seeds`): the
gravity search starts from the take-offs, the arm walked to each prepended.

**Already vented?** `PR-S-SUITEBATH-VENT` names the LAV in `serves`, but naming is not
reaching: the check's own walk (`resolve/mep_trap_arm.arm_is_vented`, the same one
`mep.trap_arm_length` grades) finds no vent within 30" of the trap, so the router
searches one.

**The vent.** UPC 904: half the drain, never under 1 1/4" — so 1 1/4", OD 1.660", radius
0.830". UPC 905.3: plumb to 6" over the flood rim before any level leg; the rim is read as
the fixture body's top, which no rim exceeds, so the line is conservative.

**The blocker, by hand.** Every take-off within 30" stands on the wet wall's y = 268"
station. `PR-S-SUITE-LAV-HW` (1/2" PEX, OD 0.625") runs a level leg along y = 266.5" at
148" (`plan/mep_lavatories.py`). A riser and that leg need

    0.830 + 0.3125 + 0.500 (CLEARANCE_M) = 1.6425"

between centrelines and have 268 - 266.5 = **1.5"**: short **0.1425"**. Upward, the clash
band starts 1.6425" under the leg's centre, and the router's first 1/4" step inside it is
**25.75"** over the arm. So `haus route --fixture FX-S-SUITEBATH-LAV` refuses with "the
cheapest, at (165.50", 268.00"), rises into PR-S-SUITE-LAV-HW 25.75" above the arm" — and
the fix it points at is the supply: move that leg to y <= 266.36" (or under the arm), and the
vent rises.

**FX-M-BATH2-TUB, the same shape.** Its 1 1/2" arm (42") runs at -21.69", under the
11 7/8" TJIs, and the wet wall `W-M-BA2E` (2x6, x = 95.25"..100.75", station 98") is 20"
off the trap. The take-off at (98", 216") rises 21.69" to the plate and on up the cavity —
into `PR-B-HW-WASH`, which crosses the cavity at 39.23"..44.77", **61"** over the arm.
Refused with exactly that; the vent air of the finished bath (ceiling 107.5") is hard,
so the riser cannot step out of the wall around it. Fix the supply, and the vent rises.
**2026-11-05:** both closed in the house without moving a supply — the suite lav tees 3 1/4"
from its trap and the BATH2 tub at W-M-BA2E2 (y=204); this section is the search's oracle as
it stood (DESIGN-LOG, "905 vents").

`tests/test_routing_trap_vent.py` pins the two rules on a hand-built ladder: with no arm the
cheap route drops at the trap; with a 3.5 ft arm and take-offs at 2, 3 and 4 ft, the one at
3 ft wins over a free one at 4 ft.

---

## 10. Fittings by flow direction: one jog, one turn, one tie (2026-11-03)

**The turn.** UPC 706 lets a short 1/4 bend or a sanitary tee take flow from horizontal to
vertical and nowhere else. Horizontal-to-horizontal and vertical-to-horizontal take a wye,
a combination wye and 1/8 bend, or a fitting of equivalent sweep: a long-sweep 1/4 bend or
two 1/8 bends. The router prices those transitions at `dwv_sweep_in` = **30"** against
`bend_in` = **24"** for horizontal-to-vertical, and a turn upward is not a drain at all
(`resolve/mep_fitting_direction.py`, `RouteCost.turn_cost`). A proposal names the pattern
at each vertex, so a lane is never billed as a part the code forbids there.

**The jog.** A 3" drain runs east 48", jogs 6" north and carries on east 48":

    A (0, 0) -> B (48, 0) -> C (48, 6) -> D (96, 6)

Drawn square, that is two horizontal 90s, each a long sweep, and 48 + 6 + 48 = **102"**
developed. `routing/compaction.py` redraws a level jog shorter than `offset_jog_max_in`
(18") between legs running the same way as a 45 pair. With j = 6", B' = B - 3" along the
run and C' = C + 3":

    A (0, 0) -> B' (45, 0) -> C' (51, 6) -> D (96, 6)

The diagonal is sqrt(6² + 6²) = **8.485"**, so the run develops 45 + 8.485 + 45 =
**98.485"**: 3.515" shorter, with 3.515 / 12 x 0.25 = **0.073"** of head handed back to
whatever ties in downstream, and two 1/8 bends instead of two long sweeps. The pair is
re-graded before it is kept — against every prism its z range enters, every wall member it
would cut, and every floor window it crosses — and a pair that fails keeps the jog.
`PR-B-KITCH-DRAIN`'s hand-drawn 45 pair at x = 240" is the case.

**The tie.** A branch onto a horizontal main enters by a wye or a combo, and two branches
on one main keep the tightest catalogued pitch between their centrelines
(`resolve/mep_inlet_spacing.main_inlet_pitch_m`, the stations `mep.drain_inlet_spacing`
grades a barrel against). At 3" the full-size Charlotte rows give:

| lower | upper | branch-to-top + branch-to-bottom + nipple | pitch |
|---|---|---|---|
| wye 600 | wye 600 | 5.000 + 1.625 + 2 x 1.906 | 10.4375" |
| wye 600 | street wye 602 | 5.000 + 3.125 + 0 | **8.125"** |

So the tightest is **8.125"**, and a new 3" branch may not tie within 8.125" of an inlet
already on the main: with one at station 60", stations 51.875" .. 68.125" leave the goal
set. (1 1/2": 4.75"; 2": 5.875"; 4": 9.9375".)

**The fitting's room (`routing/fitting_room.py`).** A turn needs its nipple behind it and its
heel clear. `library/fittings.py` publishes no DWV elbow body, so the nipple floor is the
hub OD (two hubs cannot overlap): at 1 1/2" PVC, 1.900 + 2 x 0.145 = **2.190"**. The heel
reaches past the pipe by the hub's extra radius plus the joint's tool: (2.190 - 1.900) / 2
+ 1.0 (solvent weld) = **1.145"**, tested in the turn's own plane only, so a bend in a stud
bay is not refused by the bay's faces.

`tests/test_routing_compaction.py` reproduces the jog and the pitch, and the fitting's room.

**Crowded: no tie left.** The stations above are an interval of 2 x 8.125" = **16.25"** about
each inlet, so a stack whose every goal sits inside one such interval (or several overlapping
ones) loses them all: a 3" main with inlets at stations 60" and 70" removes 51.875" .. 78.125",
and a lattice that offers ties only at 54", 60", 66" and 72" is left with none. The goal set
is empty, there is nothing to search, and the answer is a refusal, not a route:
`search_for` returns None with the note "<fixture>: all N tie(s) were spaced out, so no goal
is left to route to" beside the one naming the crowded main and the 8.125" pitch. The fix is
the owner's (move the fixture, or take another stack), never a relaxed pitch.
`tests/test_route_empty_goals.py` pins the refusal.

---

## 11. Supply: a PEX bend, an exterior cavity, a panel's space (2026-11-03)

**The bend.** Uponor's minimum radius is 6 x OD (`library/fittings.TUBE_BEND_RULES`, the
rule the take-off grades a field bend against). 1/2" PEX is 0.625" OD, so **R = 3.75"**.
A lattice corner from +x to +y bends through a quarter arc centred one radius back along
the way in and one out along the way out; its midpoint stands

    R (1 - 1/sqrt 2) = 3.75 x 0.2929 = 1.098"

back along x and out along y from the corner. Five points on that arc must clear every
hard prism; then the turn pays `pex_bend_in` = **4"**, else `bend_in` = **24"** (a fitting).
Copper and CPVC carry no rule and always pay the fitting; a drain or vent is never bent.
Whether the straight tube either side holds R tan(theta/2) is the take-off's to grade
(`resolve/mep_fittings._bend`), and a short leg prints a fitting gap on the proposal.
`routing/search.bend_price`, `trades/pipe.bend_radius_m`.

**The exterior cavity.** A supply or drain edge whose midpoint is in an exterior insulated
wall's structure (`routing/obstacles.exterior_cavities`: a cladding layer and a room on
one side) pays `exterior_wall_per_ft` = **96"/ft**: a 2 ft edge pays **192"**. A vent, a
duct and a raceway pay nothing (`RouteCost.for_run`).

**The panel.** NEC 110.26(E)(1)'s dedicated space (`resolve/panel_space.dedicated_spaces`,
the prism `electrical.panel_dedicated_space` grades) is hard for every pipe and duct, from
the floor under the panel to the lower of 6 ft over its top and the room's clear height. A
raceway is the electrical installation and is not refused it.

**The port stub (2026-11-11).** An exact port with a direction is left along it for one OD
plus 2": `EQ-B-HW-HEADER.out-2` faces -z at z = -23.31", 1/2" PEX OD 0.625", so the stub is
0.625 + 2 = 2.625" and the tip stands at -23.31 - 2.625 = **-25.94"**. The search starts or
ends at the tip with no heading, so it reached the tip from the node above (-6.25") heading
down, and the stub back up made a 180-degree vertex: `mep.fitting_pattern` UNKNOWN, priced as
an ordinary 24" `port_stub_bend_in`. Rule: at the tip, a lattice neighbour n along the stub's
axis is cut when (n - tip) . (tip - port) < 0. Above: (+19.69)(-2.625) < 0, cut, both ways.
Below: (-)(-) > 0, kept; neighbours off the axis are kept. So the route leaves the tip straight
down (no bend) or sideways (one 90-degree elbow, the 24" it already paid).
`tests/test_routing_port_lead.py` pins the cut on a four-node lattice.

`tests/test_routing_supply.py` pins the bend both ways (clear; a 1/4" post on the arc's
midpoint) and the 192".

---

## 12. A rack: the second line on the first one's hangers (2026-11-03)

In a `haus route --house` campaign every accepted level, axis-aligned leg of 2 ft or more
offers a lane either side to the next run of its trade (supply with supply, drain with
drain). A 1/2" PEX hot leg laid along y = 0 (OD 0.625", radius 0.3125") and a 1/2" PEX
cold run behind it, at `rack_spacing_in` = 1" surface to surface:

    0.3125 + 1.000 + 0.3125 = 1.625"

so the lanes stand at y = -1.625" and +1.625", at the laid leg's height. A 2 ft edge on a
lane pays 24" of travel less 2 x `rack_discount_per_ft` (4") = **16"**, the term printed as
`rack_in` = -8". The rack discount replaces the corridor discount on that edge rather than
adding to it, so no edge is cheaper than the corridor floor and A* stays admissible. A laid
drain offers a supply run nothing. The scorecard counts `rack_shared`: runs with a level
leg on another compatible run's lane. `routing/rack.py`; `tests/test_routing_supply.py`.

---

## 13. Snapping a falling route onto the 1/16" grid, and which lines it may turn on (2026-11-03)

**The grid allowance.** `route_fall._on_grid` builds the profile from the arrival up and
rounds each graded leg's fall UP to 1/16", so snapping never costs grade but can cost head.
Three legs of 5.1, 3.3 and 2.0 ft at 1/4"/ft fall 1.275 + 0.825 + 0.500 = 2.600" exactly,
and on the grid 21/16 + 14/16 + 8/16 = **2.6875"**, 0.0875" more. The search therefore accepts
an arrival only when its start band holds the continuous floor plus that excess (and any
round-up of the tie's own snap). §8's lane L, 2 + 6 + 2 ft, falls 0.5 + 1.5 + 0.5" — already
on the grid — so it still arrives at its tie with nothing to spare. Before this, the main
tree's `FX-M-KITCH-SINK` was found, then refused after the search, "0.125" more head than
its start allows", and the three branches tying onto it were refused for want of its invert.
The allowance only rejects arrivals, so A*'s heuristic is untouched.
`gravity_search._Search._arrive`, `gravity_grid.grid_start`, `gravity.grid_allowance`.

**Which banded prisms nominate lattice lines.** A falling run's plan search takes lines from
every banded prism so it can pass beside one at its real height (§8a). An existing run's
segment is a thin obstacle the label passes over or under on its banded interval, so it
nominates lines only when it reaches the nominal plane. On `--tree PR-B-MAIN-DRAIN --level
main` at 1.5" the 557 banded prisms (221 run segments) gave 360 x 455 lines, past
`MAX_CANDIDATE_LINES`; without the run segments' lines it is 177 x 267 and the group routes.
`graph.py` `candidate_lines_at`.

**The head bound.** From a node at height h a step at grade is legal for a fixed set of h, so the
heights that still reach a tie spread backwards from the ties. On the §8 world at node B (48" of
plan to D) the least height that still ties in is 114.00 + 0.25 x 4 = 115.00"; a label there with
2 ft developed therefore needs a start of 115.00 + 0.25 x 2 = **115.50"**, under the 116.50"
ceiling. A label keeps only the heights that tie in, and labels at one node and heading are
compared on cost, those heights and the straight behind them, not on developed length. So a lane
is refused a second visit to any of its own nodes: a loop would lose head and cross itself.
`gravity_heights`, `gravity_search`, `gravity_lane`.

**Rims and foundation walls, at their real height.** `RoutingSpace.rails` tested a level
step against a floor member at the nominal plane, which a falling drain never shares with
the rim it rides (FS-M-WEST rim-0: x = 1.125" ± 0.625", z -11.88..0" against a -16" plane).
For a falling run each rail is now a banded prism along its own axis, half-width plus
radius plus clearance, so a run may cross it and never ride it; the rail index boxes grow by
the same amount (a 1.75" drain centred on x = 0 met no rail before). A foundation wall's
structure layer, `mep.run_in_slab`'s own host list, is a hard prism: W-B-W1/W2 were absent.
`gravity_band.rail_prisms`, `obstacles.hard_prisms`.

**A tie needs an invert, and a branch's inverts exist the moment it is found.** A tree
branch may tie onto one routed before it, so every node of a found branch is a goal. Those
nodes had no `required_m` until the proposals were laid, and a goal without one took the
start floor as −∞: an "under" label (start below the foundation wall's −110.9") passed the
goal test, the profile was then rebuilt from the fixture floor, and `FX-M-BATH2-SH` landed
along x = 0 inside rim-0 and W-B-W1/W2. Now a goal with no invert is not a goal, and the
tree records each branch's inverts (`arrival + slope x (D − d)` per node) as soon as its
search returns. A tie node is pardoned only the run it lies on, never a rim or wall it
stands in; only the start, a fixture in its wall, is pardoned whatever holds it.

**Blocking flanges, the outside, and the drop into the tie.** A leg across I-joist
BLOCKING (it runs the other way to the joists `routing/members` grades) may pass its web,
never a flange: each flange is a banded prism over z0..z0+t and z1-t..z1, t the TJI
series' flange (1.375" on a TJI 230), across the blocking's axis only. Within a storey's
floor depth, everything outside the convex hull of the decks there is outside the house
(the hull keeps the 2" bearing-line gaps between FS-M-WEST and FS-M-MECH inside). An "over"
route drops plumb into its tie at the last station (`route_fall._fall`); that drop is now
tested against the banded prisms at the tie node, which is what put FX-M-BATH2-WC's 12"
riser through PR-B-CW-WH (-9.61..-3.99") before. Such a branch's inverts are its start less
the fall, not the arrival-anchored line, so a branch tying onto it lands on the pipe.
`obstacles.hard_prisms`, `gravity_band.outside_prisms`, `gravity.drop_blocker`.

**A tree's branches are each other's obstacles, and each carries what ties onto it.** Every
branch a tree lays is a banded run prism for the branches searched after it (its radius
plus theirs), so two branches no longer pass through each other; a tie node is pardoned
only the branch it lies on, never a neighbour's wye (that pardon put FX-M-BATH1-WC through
FX-M-BATH2-WC at (6'-0", 22'-5.4")). A branch may tie onto
another only if every line downstream still carries the combined load at its laid size:
before this, FX-M-LAUNDRY-SINK's 1 1/2" branch took the shower and the tub onto it, 6 DFU,
which Table 703.2 sizes at 2" (`mep.pipe_sizing` FAILed it); that tie is now refused and
the shower looks elsewhere.
`routing/drive/route_tree_branches.py`. `haus route --tree` now also prints the tree graded as one
network, beside each branch graded alone.

**A tie is ON its collector, the last inches into it are the wye, and a drop takes branches
down its side.** Ties were every lattice node within 2" of a laid line. Each size group
builds its own lattice, which has lines through every accepted vertex, so the centreline is
always there; the 2" only added near-ties. FX-M-BATH2-SH ended 1.64" off FX-M-BATH1-WC,
and with nodes at 246.5/248/249.5" all pardoned it stepped tie to node to tie straight
through FX-M-BATH2-WC's y = 248" leg (`mep.run_interference`, 2.61" inside each other). A tie
is now within 1/8" of the line (the 1/16" snap). With exact ties, the step INTO one has to
cross its own collector's prism: 1.75 + 0.95" plus clearance from a 3" collector's axis for
a 1 1/2" branch, several lattice nodes deep, and only the last edge was pardoned. A level
edge on a lattice line that CROSSES a run prism (span no wider than the prism) and heads
toward a tie pardoned that prism is excused; riding along a leg (its span is the leg's
length plus the width) and leaving a tie are not. Each branch is one prism per straight leg
so "crosses" means what it says. FX-M-BATH2-WC runs at -2.6 to -4" and drops plumb 12" into
the stack head (6'-0", 22'-7"), the main's only node in reach. That drop is now a leg of its
own, and its foot belongs to the WC branch in every later group, not to the main. A branch
tying there enters the drop's side at its own height: inverts at a coincident vertex read the
lowest (-16", the foot), and the branch ends at start less its fall, clamped to the drop's
top. FX-M-LAUNDRY-SINK enters at -7.31", FX-M-BATH2-SH at -11.44"; before, LAUNDRY drew a
second 12" riser inside the WC's. Each terminal now gets its own refusal report: a group
shared one, so FX-M-KITCH-SINK, LAUNDRY, SH and TUB all printed the same 34,024 labels and
the same 0.004" head shortfall.
`gravity_band.band_obstacles`, `routing/drive/lattice_nodes.TIE_TOLERANCE_M`, `Branches.drop_top`.

**An exterior cavity, at its own height.** An exterior insulated wall's stud cavity is a
soft price (`exterior_wall_per_ft`) read at the lattice's plane, which a falling run never
shares. With the ties exact, FX-M-BATH2-SH went round the west side: 92" along x = 4" at
-7.6..-9.6", inside W-M-W3 (structure x = 0.5..6", -13.44" up: it drops to the foundation
and owns the band) against the -16" plane, 8.17 ft the scorecard caught. For a falling run
each exterior cavity is now a banded prism over its own z0..z1, grown by radius plus
clearance. The fixture's start is pardoned the wall it stands in, and, as a tie's approach,
every step heading AWAY from it across that wall (never along it, never back): FX-M-BATH2-SINK
at x = 6.5" stands inside W-M-W3 grown to 7.4", and with the first step alone excused it was
refused in 7 labels; it now leaves east and ties onto FX-M-LAUNDRY-SINK.
`gravity_band.exterior_prisms`, `band_obstacles(..., start)`.

**The heights before any label.** `gravity_heights` spreads each tie's arrival band backwards over
the lattice, adding grade x plan length per edge and reading every member window and banded prism
as the search does. A start holding none is refused with no label expanded, naming what stands
between and by how much. Worked case, §8a's row with a duct from 113" to 117" over B-C: the tie
needs 114.00", the ceiling is 116.50", the duct spans both, so the refusal names the duct
(`test_a_prism_spanning_tie_to_ceiling_refuses_before_any_label`). After 3,000 labels
`gravity_corners` repeats the read with each corner's straight and heel room, and refuses the same
way. Both say every lane and height was tried; a label budget says it is a budget. The search is
steered by the cost to go, turns included (`gravity_togo`).

---

## 14. The arm at the trap, the take-off table, and a wet vent as a goal (2026-11-05)

**Where the arm starts.** A lavatory's trap is in the wall at its stub-out, so its weir is the
port. A tub, shower or floor drain whose port sits within 6" of its storey datum traps UNDER
the floor: a 1 1/2" P-trap hung just under the subfloor has its outlet about 3" below the top
of joists (`resolve/mep_trap_arm.under_floor_weir_m`). The arm is laid from there, not from the
port — at the port (+1.75" on FX-M-BATH2-TUB) the arm runs through W-M-BA2E's sole plate and
the tub-deck knee walls, and the arm reaches no wall at all. On a pour slab the trap is set in
the fill at the arm's own height, so the checks read the foot of the authored drop instead
(`trap_weir_m`).

**(a) FX-M-BATH2-TUB by hand.** Main datum 0; weir 0 - 3 = **-3.00"**. The trap at
(78.49", 215.18") to W-M-BA2E2's station x = 98": 98 - 78.49 = 19.51" east and 0.65" north,
**20.2"** Manhattan (the lattice's best is 21.9"). At 1/4"/ft over 21.9": 21.9 / 12 x 0.25 =
**0.456"**, so the tee is at -3.46" and the arm is legal against 42" (Table 1002.2, 1 1/2").
The drain then drops plumb at the tee to the remainder's profile and runs on to the 4" main
at -21.69" — the drop is AFTER the vent, which is what a plumber does and what the old
plane-at-the-tie profile drew the other way round (a 23" S-trap at the tub).
The riser at x = 98" meets the I-joist blocking under the wall line (its top flange from
-1 3/8", less the vent's inflation): a flange is never cut, so that station is closed. The next
candidate, W-M-CLN's station (100.64", 216"), arm ~25", rises clear until the laundry cold
supply `PR-B-CW-WASH` crosses the cavity, ~35" up, with `PR-B-HW-WASH` behind it — C4 E12's
pair. Lifting either alone opens nothing. The house closed it a third way (2026-11-05): the
arm crosses joist 13's web to a tee under W-M-BA2E2 at (98", 204"), 27", where the bay has no
block, and the laundry supplies stayed put (`DESIGN-LOG.md`, "905 vents").

**The take-off table.** A refusal lists every candidate (`routing/drive/route_takeoff_table`): station,
wall, arm length, and the first hard prism a plumb riser from the arm's own invert meets, the
prisms the take-off stands in pardoned (as `graph.build_graph` pardons them); then framing
(`members.riser_blocker`). Those blockers join the refusal, so `--counterfactual` lifts them —
and it lifts them in the VENT lattice too, which the drain's `touch` never reached.

**(b) A wet vent as the arm's goal.** UPC 908.2 (MN unamended; DLI "Horizontal Wet Venting";
PB0225 on sizing): a bathroom group on one floor may be wet-vented through the dry-vented
lavatory's drain, one wet-vented arm upstream of the dry-vent connection, the water closet
last. The check's walk (`developed_arm`) recognises a wet vent where a dry-vented drain JOINS
the run the arm is walking downstream of the arm's own entry — so the wet vent is modelled as
the tub's run carrying on to the WC, with the lav's short drain joining it at the lav's tee.
An arm joining the lav drain itself never meets that drain's (upstream) vent tee.

Sizing, by Table 702.1 and 908.2.2: lav 1 + tub 2 = **3 DFU, so 2"**; with the WC on the wet
length, 1 + 2 + 3 = **6 DFU, so 3"**, the whole length (PB0225). The dry vent at the lav is
1 1/2" (Table 703.2 holds 8 DFU at 1 1/2"; 1 1/4" carries 1). Order: the suite's WC branch
today takes the WC at y = 251.9", upstream of the lav (y = 246) and tub (y = 228) ties — the
WC discharges first and 908.2.4 refuses it. Re-ordered (tub, then lav, then WC), it passes.
The tub's arm from the W&O at (197.615", 261.125") west to the lav's tee near x = 165.5" is
32.1" plan, under 42". The house did not take it (2026-11-05): every lane from the lav toward
the tub crosses CD-M-DATA-KITCH, so each suite fixture has its own dry vent instead.

**The hand ladder** (`tests/test_routing_trap_vent.py`): collector C falls 1.5" over 6' south;
L (the lav, 1 1/2") joins it at y = 0 with its vent a sixth of the way down; the tub's arm runs
18" west to C at y = 1.5' and 18" down C to L's join: **36"**, inside 42". DFU 6, so 3" is
wanted and L is upsized to 3"; with the WC joining at y = 0.5' (between the tub and L) the
same branch is refused, 908.2.4 and two wet-vented drains upstream. A wet goal is seeded at
the arm's cost alone, so it beats a take-off whose vent costs 30".

---

## 6. What this note does not do

* **No fittings.** Everything here grades polylines. A route that passes still has to be
  built out of elbows, wyes and closet bends that exist, and the offset in §2's flange drop
  is *called* a closet bend here because that is what it is, not because the engine knows.
* **No venting.** The trap arms are `mep.trap_arm_length`'s, and the vents were already drawn
  — `PR-S-SUITEBATH-VENT`'s own route is what told the branches where the intended lane was.
* **No claim of optimality.** A* over a candidate-line lattice is optimal *on that lattice*,
  and the lattice is built from obstacle edges, corridor centrelines and terminal coordinates.
  A cheaper route through a line nobody nominated will not be found, and the engine should
  not pretend otherwise.
* **No structural grading of a penetration.** §3's chord window is where a pipe *fits*. What a
  bored joist or a cut chord does to the floor is `structural.*`'s question, and an open-web
  truss is chosen precisely so the question does not arise.
* **The soft spot in the wall exemption is inherited.** `mep.run_in_finished_volume` treats
  any wall footprint as cover, and a 12" cast wall satisfies that while hosting nothing. A
  proposal must not "solve" a room crossing by hugging concrete.
