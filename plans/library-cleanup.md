# Library cleanup: open work

What is left of the December 2026 review, which asked one question: how easy is it to start a new house from this engine? The review and six trial houses found about 750 things. What was fixed is in the git history and not here. **Delete an item when it is done.**

- Paths are under `packages/engine/src/typehaus/` unless they start with `houses/`, `ui/`, `docs/`, `plans/`, `packages/` or `scripts/`.
- Size: **S** under about 100 changed lines, **M** under about 400, **L** more.
- "Low" at the end of a line means it was reported and not proved again.

## 1. Your decisions

Each line is the question, then what I recommend.

### Structural

1. **Concrete shear.** The retaining-wall and thermal-break sheets cite ACI 318-19 but use Vc = 2√f'c, which that edition keeps for members with stirrups. By the 318-19 formula Catlin's court toe is at 0.63 to 0.66. Its heel is at 1.01 to 1.07 with 1.6 on the soil's weight, and 0.76 to 0.80 with 1.2 as dead load. → use the 318-19 formula with 1.2D, and tell the engineer. `engineering/retaining_states.py`, `retaining_working.py`, `thermal_break_house.py`, `thermal_break_working.py`. M
2. **Snow on unheated roofs.** Sheet S-001 and the drift code count the thermal factor of 1.2; the rafter, ridge and header checks count 1.0. Honouring it takes Catlin's garage roof from 50 to 57 psf. The overhead door's header row (55 psf) and D-M-LAUN's (52 psf) then no longer cover the load, and Catlin's print gate shuts. → do it, after finding a header row read at 57 psf or more. It is written, on branch `lane-7L-ct`. Until then the factor counts at every ground snow but 50 psf, so any house at 50 psf with an unheated roof is read 7 psf light there. S
3. **A girt block over a door header can stand on bare sheathing.** Catlin's W-M-E1 over the fire niche has two, at station 96 in. → move them to wood; the engine fix moves Catlin. `resolve/framing/truss_girts.py`, expected failure in `test_truss_girt_gaps.py`. M
4. **Catlin's I-joist end rafters share space with the gable studs.** The interference check pardons it. → frame them as sawn rafters now are; it moves the house. M
5. **Two Catlin attic partitions** (W-A-STU-N, W-A-SN-EAST): the lower raked plate runs 3/4" into the sole plate. → drop the `rake_plate_drop_m` condition in `solver._append_plates`; each plate gets 1 1/2" shorter. S
6. **Rafter batts above an insulated flat ceiling** are ordered as well as the flat's own. Which is meant? M
7. A canopy joint passes only with one strap and one nail pattern (LSTA24). → wait until a house needs another. `engineering/joint_attachment.py`. M `[engineering-2-10]`

### Catlin and the starter

8. **Catlin girt walls.** Blocks above flat headers on W-M-S2, W-S-S2 and W-S-N1 have no wood within 13 to 17", so they need a cripple or blocking. The end blocks at two ERV sleeves (AO-M-ERV-OA, AO-S-ERV-EA) miss the screw by 1/4"; turning the sill and head flat fixes that. M
9. Three things still overlap a wall, and each move makes a new clash: the study bench and desk leaf (1.2" each) and the garage workbench (2.2"). S
10. Catlin's 15 A outdoor GFCI type states no device box; its 20 A twin does. Intended? `houses/catlin/plan/device_types.py`. S
11. The starter's garage has no ceiling, so six lights hang 7.6" below the truss chords. → hang them on the chord by rule. S
12. The starter's cast egress well needs 2,000 psf soil and the site presumes 1,500, so the escape line prints open. S
13. The starter's heat-pump stand legs state no load, so racking has no answer. It needs a relation from post to equipment. M
14. Three hand derivations in Catlin's plan: door sill backers (M `[catlin-2-07]`), clamp columns, crown elevations and the PV layout (L `[catlin-2-05]`), wall-top blocking (L `[catlin-2-06]`). → derive each, with an override, when that file is next open.
15. The entry screen's 6x6 and nail checks sit outside the check registry. → leave until a second case. L `[catlin-4-08]`

### How the plan says things

Each of these is a new field, so it is yours to name.

16. **What a wall or roof assembly is.** Joint details are still matched to an assembly by its tag's prefix, and a bare block wall with an air gap reads as a veneer. → one `role` or `family` field on `Assembly` ends both. M
17. **A lintel's coating** is read from `Beam.engineering_note`, which also puts the beam on the engineering list. → a field of its own. S
18. **A makeup-air opening** has no element, so the check can only advise. → a `Register` on outdoor air with a type and the exhaust it serves. M
19. **A backfill other than the site's soil**, and a soils report's word on expansive clay. A house on MH or CH clay cannot close its footing line until the plan can state these. M
20. A house cannot add a hanger or connector of its own; it needs a library row. M
21. A house cannot define its own trim profile, so another maker's kit is drawn bare. M

### Scope

22. **Which real place comes second?** → a 2018 IRC state with its own plumbing chapters. A house can now extend `model-2018` and state its own values; a state's own rules still need a Python profile. L `[x-jurisdiction-03]`
23. Do garden walls and a sunken patio wall count toward a setback? The table counts the patio wall; the drawn dimension runs to the building. Every house passes either way. S `[emit-6-06]`
24. Tile, brick and panel looks are recipes in TypeScript. → an optional surface spec on `Material`. L `[ui-3-05]`
25. Not until a second house needs them: truss buck and pack sizes as fields (M `[resolve-4-10]`), IKEA family words out of the order list (S `[takeoff-2-14]`), a flow rate to grade the 1.75 gpm shower standard (M `[catlin-4-10]`).
26. **Delete or keep?** `emit/ifc/track_lighting.py` (nothing imports it); `emit/draw/schedules/structural.py` (the same); `packages/engine/tests/_equivalence.py` with its test and `fixtures/catlin_reference/*.ifc.gz`; `houses/catlin/plan/sektion_hardware.py` (a bare re-export); `plans/starter-cape-catlin-fallout.md` once it is empty. And should the Sterling maker's PDF in `houses/starter/notes/assets/` stay in the repo? S

## 2. Wrong or missing answers

### Loads and structure
- A published header row that states no load passes at any ground snow. `checks/structural/published.py`. S
- Header and ridge rows run past their span read FAIL even where the row is for a heavier load than the site's; rafter rows read UNKNOWN there. S
- A header's roof load stops at the wall and leaves out the eave tail (one eighth of it on a 7 ft roof with a 1 ft tail). `resolve/header_line_load.py`. S
- A wall layer with no weight falls back to 10 psf without a word. `resolve/header_line_load.py`. S
- A roof ledger's fasteners have no check, so a porch roof on a ledger leaves "Deck ledgers" open. A rafter's bearing length on a beam is not graded. M
- A cut-in dormer whose front wall stands mid-slope gets no lower header. `resolve/framing/roof_opening.py`. M
- A sloped 2x rafter on a single 2x ledger gets a hanger that the seat check then fails. S
- Thermal-break joint row: friction "mobilised" leaves out the graded snow, wind and retained-water cases. `engineering/retaining_system_cases.py`. S
- A free wall's stone bed sliding on the clay under it is not graded. `engineering/retaining_system*.py`. M, low
- Staged backfill with unequal heights: some allowed stages are never searched. `engineering/retaining_system_staged.py`. M, low
- A column touched by a free-standing wall is treated as shear-walled, so it reads INCOMPLETE. `engineering/pier_basis.py`, `roof_moment.py`. S
- A court column's cantilever row assumes propped soil. `engineering/column_support.py`. S, low
- A crawl wall on the same storey as the wall above makes no stack edge, so the uplift path has no link there. M, low
- Veneer tie rows are fixed at 24", so a windy site fails 16" stud walls that closer rows would pass. `veneer_ties.py`. M
- Lateral racking takes the plan's lowest ground for every braced structure. Conservative. S, low
- Several checks answer N/A on an empty house from absence alone (jamb pack, point load, header, floor beam, footing size, braced wall). M, low

### Envelope, energy and rooms
- A room that follows a roof from a storey below it gets no ceiling lining, and its flat is measured from two different floors. `resolve/ceiling_over.py`, `attic_regions.py`. M
- The vapor-retarder check gives no credit for the foam in ZIP-R sheathing. S
- A one-storey house on a crawl space has its footings graded against the basement row. Conservative. S, low
- R807.1: a storey with one lined ceiling is graded on that one, whatever the other rooms say. S, low
- Outside corners are drawn only for known trim kits. `resolve/cladding_trim/edges.py`. M
- There is no library crawl-floor assembly, and a block foundation gets no derived corner hold-down. M, low

### Mechanical, electrical, take-off
- A circuit with two loads, one of them unstated, counts as stated. `takeoff/unstated_loads.py`. S
- A priced estimate CSV leaves out rows that have no price, so a half-priced house exports a short bill in silence. `pricing/`. S
- Alarm, leak and freeze devices have no kind, so placing one from the catalog makes a receptacle. `model/enums.py`. M
- The library has no generic heat-pump water heater, ERV, heat-pump dryer or range hood; a new house copies them from the starter. Two heat-pump registers are missing from the list of all registers. S
- An inspection board still counts a check from a book the place does not adopt as unmet. `schedule/readiness.py`. S

## 3. Messages and drawings a person reads badly

- An unmet recommendation reads UNKNOWN, "not answered": `checks/advisory/interior_trim.py`, `closet_door_access.py`, and swing conflicts from `resolve/placeables.py`. Others read PASS (vent grade margin, heat-pump turndown, tread span). S
- `mep.fixture_port_connection` prints raw metres. S
- A bill lists every placeable as unpriced twice, and counts fabricated members as unpriced though the cut list has them. S
- A record names a function by a module it left. `engineering/column_head_joint.py`. S
- Winder messages say "oak" and "plywood" whatever was built. `checks/structural/stair_winders.py`. S, low
- A roofless garden in a sitework building is not on the site plan. `emit/draw/siteplan.py`. S
- An equipment pad whose unit is on another storey is labelled "PAD". `emit/draw/floor_sheet/names.py`. S, low
- Window casing has a fixed dark colour. `resolve/geometry_openings.py`. S
- Opened from a folder in the browser, tapestries are flat and `/asset/` pictures are missing. `model/canvas.py`. M, low
- Moving an item off its wall drops the turn the wall gave it. `edit/macros_placeables.py`. S
- The retaining-court study prints Catlin's wall and decision names. `engineering/retaining_court/`. M
- `library/decking.py` names a colour that Catlin's notes say the library leaves open. S

## 4. Larger work, put off on purpose

### New framing
The engine refuses these with a message that says what to draw instead.
- Shed dormers; roofs over an L-shaped plan; floors that are not rectangles.

### Code in the wrong place or copied
None changes output.
- `FurnitureType` is the base of every placeable type, so an appliance accepts a curtain track. L `[model-2-09]`
- The model imports the resolver (bench, canvas, site, plenum). M
- Schedule and take-off import drawing modules; take-off and pricing import each other; the server imports the CLI's scaffold. M
- Roof truss, dormer and uplift facts are worked out in a drawing schedule. `emit/draw/schedules/truss_criteria.py`. M
- About 4,300 lines of route code are still in `cli/`. L
- Tube, sweep, loft and hull code is rewritten per product symbol. L `[model-1-10]`
- Path length and segment clamp are still copied at about 40 places. M
- The shower base module holds Catlin's set-out. `library/symbols/swanstone_flex_config.py`. S

### Files far over 500 lines
Split one when other work opens it, not as a campaign.
- **Resolve:** `model.py` 2,008; `framing/solver.py` 1,202 (take its shared geometry out first); `topology.py` 1,011; `pipeline.py` 890; `envelope.py` 877; `framing/truss_girts.py` 763.
- **Model:** `types.py` 1,312; `structure.py` 1,202; `enums.py` 712.
- **Checks and engineering:** `structural/deck.py` 1,307; `pier_basis.py` 1,253; `energy_load.py` 809, one function of about 400.
- **Pricing:** `prices.py` 967; `price_file.py` 960.
- **Editor:** `ui/src/model/types.ts` 2,305 is a hand copy of `model.json`, better generated; `Panel3D.tsx` 993; `materials.ts` 893.
- **Catlin:** `params/sunken_garden.py` 3,316. Its order of evaluation is fixed, so move text only.

## 5. Code text nobody has read

The engine leaves these open or cites the section alone.
- **Frost depth by county**, Minn. R. 1303.1600. The profile holds 42" for the whole state; the review understands the north needs 60". A house can state its own. S `[x-jurisdiction-02]`
- Minn. R. 1303.2401 on sand with matting or an engineered radon layer. S
- IRC Table R802.4.1's columns other than 50 psf ground snow. A sawn rafter past 50 psf is UNKNOWN. S
- ASCE 7-16 7.3's least snow on a low roof, and 7.6.1's slope limits. S
- What the code asks of footings on expansive soil. S
- ASHRAE 90.1 heated-slab factors, and rows for R-5 and R-15 edges. S
- IRC R602.10 for detached houses in seismic category C; the starter's note paraphrases it. S
- Model UPC Table 702.1 with note 2, 707.4 exception 3 and 906.1; Table 703.2 was read second-hand. S
- Published values in general were read for logic, not checked against their sources. L

## 6. Tests and tools

- Stair and run rules are still tested by editing Catlin: stringer cuts, treads, skirts, landings, risers; runs in finished rooms, through openings and across members. L
- Heat-load and turndown tests pin Catlin's figures and need a hand-worked note. L `[tests-2-03]`
- Two `--autorouter` tests failed before this work: `test_catlin_cold_trunk_lays_inside_the_gate_with_no_refusal`, `test_manifold_proposes_one_route_per_outlet`. M
- `test_failed_async_writeback_fires_the_callback` failed once: two loads in one process. S
- No test fails when these break: the condensate rule's "something stands below" branch; one of the two tests for masonry without a cavity; the girt jamb-end restore. S

## 7. The trial houses

Six houses were drawn from the empty template by someone who knew only the docs: a ranch on a slab, a house in another state and a two-storey house, each twice. The faults they hit are fixed or listed above.

**None has reached a clean permit set.** In the second round the shell, roof, rooms, electrical, bracing and take-off worked, and most quantities agreed with hand sums. What stopped each was plumbing and ducts: every position is typed by hand, and one move brings the next clash. That is the next thing to make easier for a new house. L

## 8. Not examined

- Most of Catlin's engineering notes, its placement files, `prices.toml` and `tasks.toml` were searched, not read.
- One-product symbols, UI styles, UI tests and most engine tests were sampled.
- Not exercised: two people editing through the server at once, masonry foundations, track lighting, and the editor on a trial house.
