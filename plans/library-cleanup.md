# Library cleanup: open work

What is left from the December 2026 review of the whole repository, which asked one question: how easy is it to start a new house from this engine? 70 reviewers reported 711 findings, and each was checked against the code. What was fixed is in the git history and not here. **Delete an item when it is done.**

- Paths are under `packages/engine/src/typehaus/` unless they start with `houses/`, `ui/`, `docs/`, `plans/`, `scripts/`, `tests/` (the engine's) or a root file.
- Size: **S** under about 100 changed lines, **M** under about 400, **L** more.

## 1. Do first

Ranked by what each gives a new house against its effort and risk. The items marked "decide" are asked again in section 2, with the choice.

4. **Take Catlin's engineering judgements out of the engine.** L, decide. "Decks carry no snow, because they are wind-swept" (`engineering/balcony_loads.py`), the stowed porch curtains, the 3 ft backfill rule and the canopy snow figure are engine constants. Any house with a deck or a retaining court gets a calculation that rests on them and prints them as its owner's words. This is the item most likely to give a new house a wrong structural answer. `[engineering-1-03, engineering-2-01, engineering-3-02, engineering-3-01, engineering-1-05]`
7. **Read the county frost zones.** S. A site or a `jurisdiction.toml` can state a deeper frost depth, and the deepest wins. The profile still holds 42" for all of Minnesota, because Minn. R. 1303.1600 and its county list are not in the repo. The review understands northern counties need 60", which is unread. `[x-jurisdiction-02]`
8. **Let a retaining wall stand on clay or silt.** M. The code gives these soils cohesion in place of friction (IBC 1806.3.2). `engineering/soil.py` has the friction, zero, and no cohesion, so no free wall can pass sliding. Confirm the text, then use the lesser of 130 psf over the base and half the dead load. `[second-engineering-01]`

## 2. Your decisions

Each is a question with my recommendation. "Yes" to a whole group is a useful answer.

### Other places and codes

- **Which place comes second?** A house outside Minnesota is a goal (owner, 24 December 2026), and section 3 has the plan. It needs a real place to prove it. Recommend a state that uses the 2018 IRC with its own plumbing chapters, so that only the plumbing rules are new. A site's own frost depth wins over the profile's, with the source printed (section 1, item 7). `[trial-elsewhere-03, x-jurisdiction-03]`
- **Where do St Paul's lot limits and Minnesota's figures live?** Coverage, height and paving limits, the frost index 3000 and the 115 mph wind citation print on any house. Recommend the house's site or preferences, with nothing printed when they are absent. M `[emit-6-01, emit-3-02, takeoff-1-06]`

### Templates and library

- **How does an editable file name a shared wall lining?** Catlin retypes them, because the dialect cannot import a sibling. Recommend named linings in `Library`. L `[catlin-4-03]`

### Engineering

- **Where do an owner's stated bases live?** Recommend `engineering.toml` or preferences. With none, use the plain code basis and report ground snow above the live load as UNKNOWN. M `[engineering-1-03, engineering-2-01, engineering-3-02]`
- **May the Catlin prose on calculation sheets be cut?** Sheets name Catlin's walls, notes and checks as if true of any house. Recommend deriving the facts and deleting the claims of verification. M `[engineering-1-05, engineering-3-01]`
- **What if nothing braces a cast column's head?** It is designed as held (k = 1) without checking. Recommend INCOMPLETE, naming the missing brace. M `[second-engineering-09]`
- **Which element says where the soil is?** A straight garden wall with an offset footing can never be graded. Recommend a plan word on the wall. M `[second-engineering-03]`

### Drawing and geometry rules

- **Does an unset stair height mean the finished floor?** Today it means the joists, so a default stair always fails its end risers. Recommend yes. M `[trial-winder-05]`
- **Is the top nosing built from the tread by default?** Recommend yes; at least name the missing field. S `[trial-winder-06]`
- **Which side of an open run of walls is outdoors?** Rounding error decides today. Recommend a real test and one stated default. It would flip 11 starter garage walls, so those need a direction authored. S `[second-resolve-a-01]`
- **What marks a sauna or a glazed roof?** Details switch on by names such as `SAUNA`. Recommend the room's use and the assembly's own facts. M `[emit-1-02]`
- **Which colour does a painted metal panel show in 3D?** One with a declared finish is drawn white. Recommend a paint-colour field on `Material`. M `[emit-7-01]`
- **What names a slab on a plan?** The sheet guesses from the model tag. Recommend its use (patio, landing), never the tag. M `[emit-3-04]`
- **Where are eave and gutter products chosen?** Details print fixed products and "not chosen" items nobody can clear. Recommend `RoofingStandard`. M `[emit-1-03, emit-2-02]`
- **Do authored plan notes print?** `Annotation` is accepted and never drawn. Recommend printing them after a look at Catlin's text. M `[model-2-01]`
- **Where does the trap height of the disposer symbol come from?** It holds Catlin's floor build-up. Recommend a field on the appliance type. M `[model-1-01]`
- **Where do the sunken-court notes come from?** They state a gate and bar laps the model may not have. Recommend fields on the cast well. M `[emit-3-03]`

### Smaller decisions

Each line is the question, then the answer I recommend.

#### Checks and the permit gate
- Two checks and their limits exist only for one purchased air handler, keyed by its model symbol. → gating pan/trap on the type's air_handler_installation spec and keeping geometry by symbol. M `[checks-3-07]`

#### Engineering calculations
- The library's coupled retaining-court shell model hard-codes Catlin's upper-leg length, cross-member depth and concrete modulus. → decide with `engineering-2-13`. M `[engineering-1-12]`
- Column embedment is measured from Site.grade while the wind height uses the lowest point anywhere on the site. → yes, use the lowest nearby ground; Catlin's records move. M `[engineering-1-10]`
- The hold-down anchor row assumes a 5/8 x 10 in 304 stainless bolt whatever the hold-down is. → ShearPanelSpec, missing when absent. M `[engineering-2-12]`
- The stacked-jamb take-down assumes Catlin's wall weight and rafter spacing. → keep 15 psf as a floor; read the spacing and snow. M `[engineering-2-09]`
- A canopy joint passes only with an LSTA24, six outer nails per end, at 4.5 in inset. → defer until a house needs one. M `[engineering-2-10]`
- The slat band and chord bearing rows assume Southern Pine posts and slats in wet service. → refuse (UNKNOWN) until a row is read. M `[engineering-2-11]`
- Passive resistance on a buried toe is never credited: nothing ever sets toe_embedment_ft. → derive from ground_surface less any slab void. M `[second-engineering-06]`
- Retaining stem flexure leaves out the base moment of a column standing on the wall top. → 1.6H + 1.0W (ASD/0.6), guard at 1.6L. S `[engineering-2-06]`
- Footing one-way shear is computed for the toe only; a long heel is never checked in shear. → add the heel, at the stem face. S `[engineering-2-08]`
- The retaining-court study is a Catlin design comparison inside the engine, and its veneer-beam section uses a 19 ft span literal whatever the model says. → move the study to a Catlin script, keep pure beam math. L `[engineering-2-13]`
- Every spread_footing record prints Catlin's augered-bell story, and reads any square footing under a round post as a circle on that basis. → add a plan shape to `Footing`. M `[second-engineering-08]`
- Gutter splash throw and toe clearance in the SRW chart check are Catlin's gutter and owner choice. → deriving throw from the gutter and making clearance a chart field. S `[engineering-3-07]`
- Every pinned steel post is graded with Catlin's saddle: two 5/8 in bolts and 1/4 in plates. → a POST_CAP connector, INCOMPLETE without it. M `[engineering-3-05]`

#### Drawings and exports
- Diff mixes IFC round-trip diff, variant compare and a migration-equivalence harness that only tests use. → moving it to test support and making _size_delta/_bounds public. M `[small-1-10]`
- Plan dimensions are struck to the sheathing face for every house through a module constant no house can change. → derive from authored alignment (decision 43). S `[emit-1-06]`
- Four functions each compute where a dimension's lettering sits, with three different label strings and widths. → one shared box; some lettering moves. M `[emit-1-07]`
- detail_components/config.py still says its numbers come from catlin reference fixtures that are a drawing source, not a house input. → model-first, omit gasket/drain/break when unmodelled. M `[emit-1-12]`
- The sauna floor slope and drain are drawn from constants in any sauna whose slab has no modelled dish. → draw only modelled fall/dish. S `[emit-1-11]`
- The floor sheet draws by running the older plan emitters into a throwaway scene and reading the shapes back. → split floorplan emitters into public geometry functions. M `[emit-3-08]`
- Plan breaking and match lines are built twice, once for floor sheets and once for the foundation plan. → one finder with an axis parameter, y only until a house needs it. M `[emit-3-11]`
- LED driver labels are shortened by splitting on '-LT-', a tag naming convention. → the schedule mark (decision 183). S `[emit-4-09]`
- Two inch formatters print fractions two ways, and `feet_inches` takes metres in one module and inches in another. → one style in typography with unit-bearing names. M `[emit-4-07]`
- Two roof plan drawings exist, each deriving overhangs and pitch its own way, and the Catlin tests exercise only the fallback. → one overhang function in resolve, keep the fallback. M `[emit-4-02]`
- Section cut of a solid hatches by raw material ref, so most materials draw unhatched. → yes; accept the drawing change. S `[emit-5-13]`
- Dormant: an authored Slice of kind PLAN or ELEVATION is accepted and drawn by nothing. → keep and warn. S `[x-dormant-09]`
- `haus print`'s DXF plans still come from the old floor-plan builder, so they carry model tags the PDF sheets no longer print. → at least drop tag suffixes and share naming. M `[second-emit-04]`
- IRC R312.1 planting-bed drop rule lives in emit, so haus check never reports it. → a check reading a resolve measurement. M `[emit-6-04]`
- 'Setback provided' is derived three different ways. → building face plus wells, one resolve function. M `[emit-6-06]`
- Two parallel C-101 site-plan drawings. → share the feature builders, a piece at a time. L `[emit-6-03]`
- Printed-text cleaner silently drops any parenthetical mentioning owner, read, refused or proofread. → narrow to the check-record phrases now (proofread, 'read <date>', 'refused'). S `[emit-6-08]`
- A material's trade is assigned by matching its tag against an engine glob list, with no way for a house to state it. → add `Material.trade`, read before the patterns. M `[emit-7-09]`

#### Library, templates and Catlin's plan
- Catlin's notes index covers only a fraction of the notes, so it no longer says which notes are oracles, design records or superseded. → cut to rules plus the drawing-content list. M `[catlin-1-03]`
- Uncited notes and a retired note outside superseded/ make the note set hard to trust. → cite each note from the file that uses it, or delete it. S `[catlin-2-12]`
- Full-depth wall-top blocking is authored station by station although the engine already knows where the rule applies. → derive with authored override, as a separate change. L `[catlin-2-06]`
- Standing-seam stations, clamp columns, crown elevations and the PV layout are all derived by hand in params. → let a clamp name its roof seam first. L `[catlin-2-05]`
- Params modules build on engine resolver internals because there is no public authoring helper API. → a small public module. M `[catlin-2-04]`
- Door sill seat backers are positioned from rough-opening edges typed into params. → derive the station from the door ref. M `[catlin-2-07]`
- The house guard post rhythm is copied twice into params because a surface railing needs one authored mount per resolved station. → yes, one default mount per railing. M `[catlin-2-02]`
- The Leviton device types with drawing-derived geometry are stock parts that only Catlin can use. → yes, as an opt-in list. M `[catlin-4-07]`
- The entry screen's 6x6 and end-nail structural checks run outside the check registry, so haus check, engineering and calcs never see them. → leave outside until a second case. L `[catlin-4-08]`
- The SEKTION retail catalog (frame products, front and drawer SKUs, hardware tables) lives in Catlin, so the library's SEKTION ladder cannot be ordered by another house. → yes, as an opt-in list. M `[catlin-4-01]`
- Catlin records a 1.75 gpm showerhead standard that nothing can grade because products and fixtures carry no flow rating. → not yet. M `[catlin-4-10]`

#### Model, geometry and editing
- The air-handler installation feature works for exactly one Gree cabinet, by symbol string and a hard-coded 21.25 in depth. → cabinet size and port stations on the EquipmentType; meanwhile report an ignored spec. M `[model-1-09]`
- Material has two permeance fields whose names do not say that one is per inch and one is per sheet. → rename it, keeping the old name as an alias. M `[model-1-14]`
- Dowel's published-value fields promise an engineering row that no code computes. → keeping the fields and fixing the docstrings that promise an INCOMPLETE row. S `[model-2-05]`
- EquipmentType is one flat record for heat pumps, ERVs, plenums, water manifolds, batteries, inverters and spas. → leaving the fields and grading fields that do not fit the kind. L `[model-2-14]`
- Several authored fields are accepted and then ignored by every reader. → putting filter facts on the equipment schedule and removing the rest. M `[model-2-06]`
- Which metal trim parts are drawn and billed is fixed by cladding finish names and Metal Sales SKUs, not by the material's trim kit. → let `Material.trim_kit` carry them, Metal Sales as the default. L `[resolve-1-04]`
- Roof framing stock is fixed in the engine with no authored override. → a RoofFramingStandard with today's defaults; sizing the closure from plumb depth can be fixed independently. M `[resolve-3-08]`
- Truss buck, tab and corner-box stock and the Swinburne pack dimensions are literals in the engine. → not until a second house needs it. M `[resolve-4-10]`
- Every window in a clad wall is drawn with Catlin's 1 1/4" exterior casing in the dark trim tone, with no way for a house to say otherwise. → keep default, add authored override. M `[resolve-4-04]`
- The resolver grades a connection by calling into engineering, making resolve and engineering import each other. → leaving unless the cycle bites. M `[resolve-4-07]`
- The Metal Sales gutter sizing arithmetic is called by nothing but its own test. → leave in place until wanted; not to be deleted silently. S `[resolve-4-09]`
- Any board-and-batten cladding with panel joints gets Metal Sales BBD75 trim geometry and constants. → moving transition and gaps to the Material, unknown otherwise. M `[resolve-6-09]`
- Two derived members take a fixed product or section chosen for Catlin, with no way to override. → only the girt member; kdat is the model-wide default treated lumber. S `[resolve-6-10]`
- Sizes of the derived corner trim, ridge cap and rake trim are module constants with no authored override. → optional fields on RoofingStandard with current defaults. M `[resolve-7-07]`
- Stair construction stock is fixed in code, so a house cannot change landing joists, well partition or joist spacing. → one optional stair construction standard with current defaults. M `[resolve-8-06]`
- The tub enclosure resolver works only for two Kohler bath symbols and defaults to that tub's support size. → rectangular fallback off the footprint, dimensions defaulted from the type. M `[resolve-8-04]`
- A cast window well's stair notch is cut with a plan-axis bounding box, so it assumes an orthogonal wall. → defining them in the wall frame. S `[resolve-8-10]`
- The editing macros live in source/ but work on resolved geometry, so the loader layer imports resolve in eight places. → a new `typehaus/edit` package. M `[x-layering-08]`
- A placed machine's kind is guessed from words in its product name, oracled against Catlin. → an optional `kind` field, the words as fallback. M `[small-2-07]`

#### Commands, routing and schedule
- About 8,000 lines of routing geometry and search policy live in `cli/`. → move them to `routing/` in stages. L `[cli-11]`
- Visit proposal assigns elements to visit families by Catlin's tag prefixes. → use the element kind, if Catlin's proposals stay the same. S `[small-1-06]`
- The order list hard-codes IKEA family words and panel symbol names in the engine. → wait until a second retailer system appears. S `[takeoff-2-14]`

#### Tests
- Count and area pins in takeoff and check tests restate Catlin design choices and carry their change history. → replace with reconciliations. M `[tests-1-05]`
- The migration-equivalence tests against the old builder's IFC still make Catlin declare every divergence. → retire. M `[tests-1-10]`
- Several default-tier tests only re-assert that Catlin passes a check, which verify.sh already enforces. → delete them once CI runs `haus check`. S `[tests-2-09]`
- Heat-load and turndown tests pin Btu/h figures that follow Catlin's windows, rooms and equipment, with the change history kept in comments. → frozen fixture with its own worked note. L `[tests-2-03]`
- Hardware counts, the panel schedule and paneling bands are pinned as literal Catlin censuses that are re-blessed on every design edit. → drop where parity covers it. M `[tests-2-04]`
- The reinforcement billing test pins a house-wide per-scope piece count and weight that is re-blessed on every Catlin steel change. → invariants plus the oracled hosts. S `[tests-3-07]`
- Some tests assert which product or print wording Catlin chose, which is a design choice and not engine behaviour. → no; delete those asserts. S `[tests-3-08]`

#### Documents
- docs/design_patterns.md republishes 250 summaries from a third-party website with no licence, in a public repo. → replace with a link. S `[docsplans-20]`
- Tracked files cite documents that are untracked or do not exist. → commit the studies decisions rest on; drop the other cites. S `[docsplans-03]`
- plans/TODO.md is Catlin's punch list under a repo-wide name, so engine gaps are hard to find. → split it per house. S `[docsplans-17]`
- The root plans/ folder still mixes engine design docs with Catlin design studies. → the audits are gone; move the live studies under `houses/catlin/studies/`. L `[docsplans-02]`
- Two library reference files are still filed as plans. → the plans are gone; move `furniture_size_reference.md` and `wood-appearance.md` to `docs/`. S `[docsplans-18]`

#### Editor and 3D view
- Seven browser review harnesses are hard-wired to Catlin tags, coordinates and finishes. → delete settled ones, move the rest beside Catlin. M `[ui-2-02]`
- Product tile and brick looks are hand-coded recipes in TypeScript, so a new tile size or colour needs a UI code change. → an optional Material surface spec, keeping generators and dormant glazes. L `[ui-3-05]`

## 3. Larger refactors

Each is one planned piece of work, not a clean-up commit. Unless an item says otherwise, none changes output, and the gate is the same for all: model, checks, takeoff, calcs and sheets identical before and after. Line counts were measured on 24 December 2026.

#### Work that makes a new house easier
- **Test engine rules on small houses.** Receptacle and lighting rules, stair surfaces, girt walls, uplift ties, structural advisories and runs in finished rooms are proven only by editing Catlin by tag. A Catlin edit breaks them, and a new house is not protected by them. Build one shared box house (about a dozen modules hand-build one today), then move one rule family at a time, keeping one Catlin smoke test each. L each `[tests-2-02, tests-3-01, tests-3-02, tests-3-03, tests-2-06, tests-3-05, tests-1-02, tests-1-04]`
- **One answer to "what ceiling is over this point".** Five rules in resolve answer it (`ceilings`, `ceiling_boxes`, `alarm_heads`, `drywall_trims`, `placeables`), which is how the starter's CO alarm came to sit on the floor. Make `ceilings.finished_ceiling_at` the only one. Expect a few heights to move by a board's thickness; each needs a look. L `[second-resolve-b-06]`
- **Give each placeable kind its own fields.** `FurnitureType` is the base of every placeable type, so an appliance accepts a bookcase and a curtain track. Make a small base type and move the special fields down. It touches the plan format, so do it after `model-2-06` (fields nobody reads). L `[model-2-09]`

#### Work that lets a house be in another place
The starter was graded as a made-up second place: 12" frost, seismic category D1, no climate table. All 524 checks still ran, only two changed their verdict, and 188 of 1,696 findings still named Minnesota. Printed under a second profile, 14 of 39 permit pages did too. Do these in order; Minnesota's output stays identical throughout.
3. **Tag each rule with the code book it comes from.** For example `irc-2018`, `upc-2018`, `nec-2026` or `mn`; a rule about geometry or engineering has no tag and always runs. A profile lists the books it adopts. A rule from another book does not run, and the report says so. A topic the profile adopts but no rule covers reads UNKNOWN, never PASS. Keep the check ids, because suppressions name them. Then rename `mn_residential/`: 37 of its 67 files never mention Minnesota. L `[x-jurisdiction-03, checks-1-08, checks-4-08, checks-5-07]`
4. **Move local values and words onto the profile.** One climate table (zone, wall, roof, slab, window and air-leakage limits) replaces four copies. Frost depth, dig-safe notice times, the state energy certificate and rule citations follow. Checks and sheets ask the profile for a citation instead of spelling Minnesota's, and print nothing when it has none. L `[x-jurisdiction-05, x-jurisdiction-06, x-jurisdiction-08, checks-2-03, checks-1-07, checks-3-11, emit-5-01, emit-4-04]`
5. **Prove it with a test place, then a real one.** Keep the made-up profile as a test: no finding or sheet may name Minnesota. The largest new content is plumbing, because Minnesota uses the UPC, which 20 check files cite, and many states use the IRC's own chapters or the IPC. A newer IRC edition needs its own tables and is separate work. L `[x-jurisdiction-03, x-jurisdiction-07]`

#### Work that puts code in the right layer

The stated order is quantities, model, source, resolve, checks/takeoff/emit, server/cli. Today a function-level import hides most of the breaks. Do these in this order.

- **Move the calc package and handoff writers out of `takeoff/`.** About 18 modules print engineering records, and 13 of them import emit or checks. A `typehaus/handover/` package fits. L `[x-layering-11]`
- **Move the pricing engine out of `cli/`.** `cli/prices.py` (952 lines) and `price_file.py` (904) are imported by takeoff, the server and the IFC emitter. Move them to a `typehaus/pricing/` leaf. L `[cli-05]`
- **Take the finish keys and trade rules out of `emit/`.** `resolve/geometry_build.py` and `geometry_roofs.py` import them, so resolve depends on drawing code. L `[resolve-4-08, emit-7-07]`
- **Break the import ring in `engineering/`.** 22 modules on lateral loads and piers import each other through 49 function-level imports. Take the shared readers (tributary, column list, wind on a deck) out into modules that import nothing back. Do it before splitting the files below. L `[x-layering-12]`

#### Files far over 500 lines

Split a file when other work opens it, not as a campaign. The seams are known:

- **Resolve.** `model.py` 2,005 (records by family, a re-export at the old path) `[resolve-5-09]`; `framing/solver.py` 1,170 (it is also a private geometry library for a dozen modules; take that out first) `[resolve-3-05]`; `topology.py` 1,015 `[resolve-8-07]`; `pipeline.py` 925 `[resolve-6-06]`; `envelope.py` 878 `[resolve-2-07]`; `framing/truss_girts.py` 762 `[resolve-4-05]`; `geometry_openings.py` 490, one function of 320 `[resolve-4-06]`.
- **Engineering.** `deck_post.py` 1,365 `[engineering-1-14]`; `pier_basis.py` 1,305 `[engineering-2-14]`; `retaining_basis.py` 939 `[engineering-2-15]`.
- **Checks.** `structural/deck.py` 1,315 `[checks-5-08]`; `building_science/energy_load.py` 820, one function of about 400 `[checks-1-12]`; `structural/uplift_path.py` 721 and `lateral_racking.py` 675 `[checks-6-12]`.
- **Model.** `types.py` 1,300 and `structure.py` 1,188 `[model-2-10]`; `enums.py` 712, `mep.py` 667, `assembly.py` 662 `[model-1-16]`.
- **Drawings and editor.** The glTF and IFC emitters are single long functions `[emit-7-12]`; `ui/src/model/types.ts` 2,263 is a hand copy of `model.json`, better generated from the engine `[ui-2-07]`; `Panel3D.tsx` 1,011, about 750 in one closure `[ui-1-07]`; `materials.ts` 922 `[ui-3-09]`.
- **Catlin.** `params/sunken_garden.py` 3,356, by court part. Its order of evaluation is fixed, so move text only `[catlin-3-12]`.

#### Smaller themes
- **Connector dimensions are data in code.** Four resolver files hold tables with three gauge tables between them. Move them to `hardware/`. L `[resolve-1-07]`
- **Shared mesh helpers.** Tube, sweep, loft and hull code is rewritten per product symbol. L `[model-1-10]`
- **Detail wording.** `emit/draw/detail_words.py` rewrites the engine's own recipe text with patterns. Write the plain words in the recipes. L `[emit-2-08]`

## 4. Ready to fix

Checked, agreed and needing no decision. Each fix should leave output unchanged unless its line describes a wrong result.

#### Engineering calculations
- A deck's guard and fascia are chosen by nearest centroid, with a fallback to any storey. `engineering/balcony_wind.py` M `[engineering-1-11]`
- Sway magnifier, EI and ACI's 57000*sqrt(f'c) are copied across column calculations. `engineering/base_rotation.py` M `[engineering-1-13]`
- Column base axis, shear, arm and column count travel by module globals and by parsing prose. `engineering/deck_post.py` M `[engineering-1-09]`
- Printed sheets and one load direction assume Catlin's compass orientation. `engineering/retaining_system_cases.py` M `[engineering-3-04]`

#### Drawings and exports
- Class-for-kind tables in the IFC diff are a hand mirror of the IFC emitter's. `diff/ifc_adapter.py` S `[small-1-07]`
- Elevation cladding module widths are constants in emit keyed on finish names, not read off the material. `emit/draw/elevation_finish.py` M `[emit-2-03]`
- Two floor-sheet modules find the board that lines a garage wall by different rules. `emit/draw/floor_sheet/wall_types.py` M `[emit-3-05]`
- Checklist wording, owner and subject live in emit tables keyed by the Minnesota profile's label strings. `emit/draw/issue_status.py` M `[emit-4-04]`
- The roof sheet imports private check functions and fakes a CheckContext to get vent areas and shingled roofs. `emit/draw/roof_tables.py` M `[emit-4-01]`
- G-004 and the section assembly keys grade the envelope against MN zone 6 whatever the jurisdiction profile says. `emit/draw/schedules/energy.py` M `[emit-5-01]`
- A-605 re-walks the stair headroom measurement that code.R311_7_2 makes, as a second copy of the loop. `emit/draw/schedules/stairs.py` M `[emit-5-02]`
- Every schedule is registered twice, as a `write_*` page function and as its `*_tables` blocks, and the two can drift. `emit/draw/sheet_bind.py` M `[second-emit-05]`
- Resolve and takeoff import vocabulary modules that live in emit. `emit/trade_rules.py` M `[emit-7-07]`

#### Model, geometry and editing
- Turning a type into 3D parts is re-decided in six places, each passing a different subset of the type's specs. `model/canvas.py` M `[model-1-08]`
- A placeable's point and rotation can each be authored in two places, and one silently wins. `model/placeables.py` M `[model-2-07]`

#### Tests
- The battery and PV rules (R327, NEC 690.x, 705.30, the ess_* advisories) are tested only on Catlin's battery, array and panels. `tests/test_energy_storage.py` M `[tests-2-01]`
- Penetration closure and mount blocks (PenetrationStandard) are tested only on Catlin's metal walls. `tests/test_wall_penetrations.py` M `[tests-3-06]`

#### Small items

About a hundred and sixty clean-ups under 100 lines each. Do them when a file is open for other work.

- **Checks and the permit gate**
  - Wrong, misleading or too narrow: Roof-clearance integrity check reports UNKNOWN, not N/A, for a house with no rails or runs yet (`roof_clearance.py`); A house with no structured cabling gets an UNKNOWN for data reachability (`data.py`); The WARN-severity FAIL helper is redefined in six modules (`lighting.py`); Braced-wall infill message asserts an 8-inch foundation wall box whatever the walls are (`braced_wall.py`); A veneer tie past the adopted table tells every jurisdiction to wait for Minnesota's code, and the force text describes Catlin's sunken court (`veneer_cavity.py`).
  - Copied code: Two small energy storage helpers, the square-foot factor and a wall length function are each written several times (`energy_storage.py`); The 70 sf habitable area and 7-3/4" riser limits are copied across check modules (`rules.py`); The top-nosing position and travel direction is derived separately in four stair rules (`stair_arrival.py`); The same small electrical and MEP helpers and code limits are copied between files (`electrical_garage.py`); 'Elevation of a run's end, if it has one per vertex' is rewritten at every duct reader (`erv_landings.py`); Floor, deck, slab and stair design loads are re-declared per check instead of read from loads.py (`deck_tables.py`).
  - Dead code: An unused private helper and a moved-module shim with no importers remain (`_common.py`).
  - Layering and file size: profile.py is 922 lines: a changelog paragraph, a permit table and the profile in one literal (`profile.py`); Check modules re-declare the inch conversion instead of importing quantities.M_PER_IN (`roofing.py`); Assembly-stack integrity rules make checks.py exceed the file limit (`checks.py`); The sheet-note check imports its parser from the drawing emitter (`sheet_notes.py`); MEP checks borrow private helpers from each other and from the Minnesota residential package (`electrical_code.py`); The bearing-wall footing check imports slab classification from the drawing emitter (`bearing_wall_footing.py`).
- **Engineering calculations**
  - Wrong, misleading or too narrow: Meshed wall pressures are labelled active_efp even when the at-rest value was used (`shells.py`); Rim-header jamb rows name the ends west/east and count studs on the first end only (`band_header_seats.py`); The square-column shear depth assumes #3 ties and #5 bars (`column_head_joint.py`); Engine change history is printed into engineer-facing record notes (`deck_post.py`); The concrete approach-support report prints a fixed reinforcement string (`exterior_door_support.py`); The strap-line collector row handles only an E-W line (`lateral_collectors.py`); The SRW chart sheet calls the soil 'stated' when the house gives no soil basis (`srw_chart.py`); Stem drying shrinkage always assumes a 12 in wall (`thermal_break_demand.py`).
  - Copied code: Shell meshing helpers and the plate band-average are written twice (`shells.py`); Pad plan and thickness reading is repeated three times across the two column-base modules (`column_base.py`); post_bearing omits the planter that the beam record carries, though it claims the two demands are the same number (`post_bearing.py`); The NDS column stability factor is written out four times (`ridge_post.py`); The 'footingless walls' predicate is copied three times (`veneer_beam.py`).
  - Dead code: members._point_to_segment is never called (`members.py`).
  - Layering and file size: Resolve imports from the engineering package, against the stated layer order (`exterior_door_support.py`).
- **Drawings and exports**
  - Wrong, misleading or too narrow: Tomllib fallbacks still claim the engine supports Python 3.9 (`variants.py`); Diaphragm panel-edge block note says 'on both slopes' for any roof form (`diaphragm_notes.py`); Sheet builders run code checks themselves, with a preference-less context, to decide what to print (`framing_schedule.py`); Roof truss loads, dormer loads and uplift status are engineering arithmetic in a schedule module (`truss_criteria.py`); Review site plan draws wall footprints only for storeys named basement, main or garage (`siteplan.py`); The winder detail prints one construction (oak, plywood, ripped 2x8, double rim) as fixed text for any winder stair (`winder_detail.py`); IFC rebar is always labelled ASTM A615 Gr. 60 whatever the bar coating or material is (`reinforcement.py`); IFC stair coverings are all associated with the first finish part's material (`structural.py`).
  - Copied code: The view-to-cut unpacking and the crop test are copied across the detail overlays (`ridge.py`); The 'a, b and c' list joiner is written again in four drawing modules (`detail_names.py`); Siding-name shortening is written twice, in the caption titles and in the sheet titles (`detail_names.py`); The polygons-of-a-shape helper and room-outline boilerplate are rewritten across the drawing modules (`framing_walls.py`); Several printed statements and notes fetch the default profile by name instead of the house's profile (`issue_status.py`); Square-foot and foot conversions are re-declared per drawing module at two precisions (`plan_labels.py`); Feet-inch and inch formatters are written again per module, one pair byte for byte (`grounding.py`); Duplicate schedule-table and note-block writers in the site plan (`siteplan_annotate.py`); Hand-rolled weakref cache duplicates model_memo (`duct_place.py`); The list of placeable type collections is copied between an emitter and a resolve module (`canvas_objects.py`); The IFC class maps for equipment and electrical devices are kept in two modules by comment (`mep.py`).
  - Dead code: Dead annotation and notes helpers remain beside their replacements (`annotation_layout.py`); The sauna drop-ceiling and heater-clearance drawings and several sauna constants are exported but never called (`sauna.py`); The frameless title-block and legend path of the derived detail cannot run (`details.py`); The enlarged-plan floor-plan path and its setout branch are unreachable (`plan_enlarged.py`); section_labels.finished_floor_tier has no caller (`section_labels.py`); _storey_elevation has no caller (`sheet_spec.py`); Unused helpers _reading_angle and _scaled (`siteplan_annotate.py`); Unreferenced module-level names: wall_center, shape_at, seal_block getter (`structural_common.py`).
  - Layering and file size: A check and the schedule package import from emit for plain model queries (`foundation_marks.py`); Schedule modules import private helpers and constants from checks and takeoff to compute what they print (`certificate_rim.py`).
- **Library, templates and Catlin's plan**
  - Wrong, misleading or too narrow: Cast-in head and base joint records (HeadConnector presets) are quoted in the house though they are pure catalog facts (`column_heads.py`); Ending a guard on a column face is computed in the house; the engine wants the path drawn to the face (`porch_guards.py`); The raised-garden module header describes the pre-capstone wall: -4'-0" base with 8" buried, where the walls are -4'-4" with 12" (`raised_garden.py`); Sunken-garden spec still carries fields and comments for the retired porch piers and frost wings (`sunken_garden.py`); ALL_ASSEMBLIES silently omits the four garage assemblies (`library/assemblies/__init__.py`); Custom-brake trim profiles are served to the UI with maker 'Metal Sales' (`profile.py`).
  - Copied code: The court's params copy the engine's guard post-station walk, and the reason given no longer holds (`sunken_garden.py`); Fiberglass pipe-insulation rows are retyped in each house, identically in Catlin and the starter (`pipe_insulation.py`); Clamped point-to-segment distance is written about twenty times although hardware/plan_geometry already exports it (`plan_geometry.py`); update-door-product-fixtures.py now rewrites the shared door fixture with values its own pinning test rejects (`update-door-product-fixtures.py`); verify.sh holds the same catlin strict-check heredoc twice, and --full also runs catlin's checks-as-tests (`verify.sh`).
  - Dead code: Storey-file and config comments point at modules that no longer exist (`second.py`); STARTER_FLOOR is an untyped dict nothing reads (`floors_roofs.py`).
  - Layering and file size: Resolve uses joints' plain record types, but joints/__init__ imports the derivation, which imports resolve, so the two packages form a cycle (`joints/__init__.py`); Two catalog modules are over the 500-line limit (`furniture.py`).
- **Model, geometry and editing**
  - Wrong, misleading or too narrow: The bench cut list calls the front 'walnut' whatever material the house chose (`bench_parts.py`); The vent hood is painted the colour of Catlin's north facade and a house cannot change it (`_erv_wall_hood.py`); A colliding derived connector marker uid crashes the resolve instead of reporting a finding (`connector_markers.py`); The exterior door threshold cap is always drawn in a composite-deck material (`exterior_door_sill.py`); The girt-band warning printed to any house calls the system a 'catlin truss' (`truss_wall.py`); Tub batt and insulation-return solids get their layer group from category names hardcoded in the geometry builder (`geometry_build.py`); About twenty ResolvedModel collections are typed list or list[Any], so readers cannot tell what they hold (`model.py`); ResolvedModel.by_tag silently returns None for about twenty tagged collections (`model.py`); A trailing TOML comment makes house export miss an underlay (`bundle.py`).
  - Copied code: Every placeable symbol name is hand-written twice, in the registry and again in SYMBOL_NAMES (`model/placeable_symbols/__init__.py`); The rectangular Kohler tub copies the oval tub's shell, drain and mesh-merge code (`_kohler_underscore_rect.py`); About fifteen product symbols each write their own nominal-size-to-type scaling, including the normal transform (`_rheem_proterra.py`); Closed-cylinder and rigid-rotate mesh code is written several times (`_track_lighting.py`); Every placeable element class repeats the same placement fields and validator (`spatial.py`); 3D vector helpers are copied across resolve, routing, solids3d and model, with four different behaviours for a zero vector (`duct_mesh.py`); Interval merge and subtraction are re-implemented beside resolve/intervals.py (`openings.py`); Ring area and point-in-ring are hand-written about thirty times with no shared plan-geometry home (`geometry.py`); Point-to-segment projection and plan rotation are each written several times (`mep_soffit.py`); Wall-axis frame maths is re-derived in many resolve modules although geometry.wall_frame exists (`mount_blocks.py`); The drag preview keeps a second hand-copied stage list that has already drifted from the build (`pipeline.py`); The assembly to above-structure layers to roofing layer and material lookup is written out about ten times (`roof_image_ii.py`); Span merge and gap helpers are written again beside framing.openings.merge_spans (`skirt.py`); 'The polygons of this shapely result' is written about twenty times with four different area floors and recursion rules (`wall_column.py`); Three hand-written reference scans give delete, retype and wall delete different answers (`macros_placeables.py`).
  - Dead code: Some functions and a fallback in the duct, door and drainage code have no caller or cannot run (`duct_sizing.py`); placed_collars and mount_blocks._xy have no callers (`mep_ports.py`); placeables._degrees is never called (`placeables.py`); Wall macros keep three dead helpers, and macros.py re-exports about thirty private names (`macros_walls.py`).
  - Layering and file size: Cladding trim kits hold manufacturer SKUs and part numbers inside the model package (`cladding_trim.py`); Model modules import resolve and source, which sit above them (`remap.py`); Importing any resolve helper runs the whole resolver and catalog because resolve/__init__ imports the pipeline (`resolve/__init__.py`); placeables.py is 764 lines, with a 200-line resolve_placeables and two conflict checks inside the resolver (`placeables.py`); Resolve imports the joints package for a pure interval-splitting helper (`sill_door_cuts.py`); server/app.py holds site, cost and underlay routes inline in a 558-line create_app (`app.py`); loader.py is 692 lines holding four separable jobs (`loader.py`).
- **Commands, routing and schedule**
  - Wrong, misleading or too narrow: `haus print3d` on a house with nothing to print says `max() arg is an empty sequence` (`cmd_print3d.py`); `haus new` drops the starter's variants.toml (`scaffold.py`); Members, floors and the space carry undeclared attributes set from outside and read with getattr (`members.py`); Two test-only `crossing_admissible` rules in the trade adapters are not the rule the router applies (`duct.py`); The one-call locate rules are Minnesota statute constants applied to every house's schedule (`locates.py`); The visit GUID namespace is a mutable module global set by make_ready (`visits.py`); Three engine comments still say `engineering/girt_screw.py` grades the girt screw, a module removed on 2026-11-22 (`fasteners.py`); The handoff key-plan table has no page break, so a long tag list runs off the page (`handoff_drawings.py`); The wood species takeoff measures ceilings differently from the other ceiling takeoffs (`wood_surfaces.py`).
  - Copied code: `haus takeoff --json` re-lists every BOM key by hand (`cmd_takeoff.py`); Priced estimate and work items are assembled by hand at seven sites with different arguments (`cmd_tasks.py`); Several route-changing prices are constants outside `[mep.routing]` and are not printed by `--explain` (`cost.py`); The gravity and pressure searches carry byte-identical heuristics and repeated axis tables (`gravity_search.py`); Site-state TOML writing and loading is split between schedule and takeoff with duplicated writers (`inspection_toml.py`); Several small takeoff helpers are copied between modules (`drainage.py`); The radiant and floor-heat room attribution walk is written twice in hvac.py (`hvac.py`); Door jamb leg and head geometry is computed separately in three takeoffs (`interior_trim.py`); The list of placeable type catalogs is written out in at least five places (`placeables.py`); Polyline length is re-typed at about thirty sites under eight helper names (`runs.py`).
  - Dead code: Four routing helpers have no caller, and `RoutingSpace.crossings` is computed and never read (`graph.py`); BomRow.bare_key has no reader and finish_run_m is an old alias kept only for tests (`bom_walk.py`); SECTION_LABELS has no user and has already drifted from the estimate sections (`labels.py`).
  - Layering and file size: `hard_prisms` is one 276-line function holding ten obstacle classes in a file at the 500-line limit (`obstacles.py`); hvac.py (773 lines) and visit_state.py (536 lines) are over the 500-line limit (`hvac.py`); hvac.py imports checks.registry at runtime while the checks package imports hvac (`hvac.py`).
- **Tests**
  - Wrong, misleading or too narrow: Two tests assert on the source text of engine functions, which blocks splitting them (`test_drain_slope_margin.py`); test_joint_row_parity recomputes the whole joint derivation and hardware takeoff once per role (`test_joint_row_parity.py`); Four tests assert on source text or file names and block refactoring without proving behaviour (`test_overlay_geos_robustness.py`).
  - Copied code: Three analytical modules each rebuild Catlin's engineering load, about 100 CPU-s (`test_analytical_graph.py`); The closed-solid mesh assertion for product symbols is repeated per product module (`test_selected_wall_sconces.py`); Writeback behaviour tests copy and load all of Catlin where the starter or box house would prove the same thing (`test_server_writeback_loud.py`); Three rules are asserted against source text, which blocks refactoring without proving behaviour (`test_sheet_writer.py`); About a dozen modules each hand-build the same synthetic box house (Project, Site, Storey, four nodes, four walls) with a private magic uuid (`test_soffit_opening.py`); Four modules each rebuild the whole vocabulary manifest to check one key of the same checked-in file, and two share an identical fixture (`test_solid_palette_parity.py`).
  - Layering and file size: Small helpers are re-written per module, and one test module imports another's (`test_floor_line_move.py`).
- **Documents**
  - Wrong, misleading or too narrow: The Catlin project map states wrong file sizes and file counts (`houses/catlin/CLAUDE.md`); A vitest cache file under a root node_modules/ is committed (`results.json`); Two different decisions are both numbered 130 (`01-decisions.md`).
  - Copied code: Several decisions are contradicted by the code or a later entry without saying so (`01-decisions.md`).
- **Editor and 3D view**
  - Wrong, misleading or too narrow: The default storey is chosen by the literal tag 'main' in three places (`viewUrl.ts`).
  - Copied code: Unit conversion and number formatting are retyped in each inspector and reader (`Inspector.tsx`); The plumbing riser keeps a third copy of the pipe colours and it has drifted on vent (`PlumbingView.tsx`); HttpEngineClient repeats the same fetch, check and parse block for about twenty routes (`HttpEngineClient.ts`); The offline bootstrap re-implements the server's cost payload line for line (`bootstrap.py`); The metal-panel material choice and its coil-white default are written three times (`walls.ts`).
  - Dead code: StoreyRise is exported from Inspector.tsx and used nowhere (`Inspector.tsx`); Some exports in the site and palette modules are used only by tests or by nothing (`schedule.ts`); Unused exports remain: every texture dispose helper with no caller, plus fbm2 and rectBetween (`planGeometry.ts`).

#### Noticed while fixing

Seen while fixing other things and not put through the review, so check each before acting.

- **A wrong or missing answer.**
  - `Length.parse` loses a leading minus sign on some spellings.
  - A misspelled key drops an allowance silently in `balcony_loads.py:86`, and `routing/cost.py:258` ignores unknown keys.
  - `engineering/pier_basis.py` leaves out wind on one axis when the roof moment governs; the court wind and glulam roof beam assume the wind axes are east-west and north-south.
  - `mn_energy` grades window and door types on unheated spaces; `electrical.light_run_fit` is UNKNOWN for a line-voltage bar.
  - The bath luminaire zone does not start at a tub-shower's rim (`mep.bath_luminaire_zone`).
  - Half a wall's thickness about its axis is still used for its face in `stairs.py:82`, `electrical_outdoor.py:54` and `glazing.py:173`.
- **Errors a person sees badly.** `server/schedule_api.py:65` answers 500 for an unknown jurisdiction; `cli/packets.py:30,72` crash on a bad `tasks.toml`; `catalog_tags.py:197` prints "one of the 0 DuctRuns"; `labels.py:364` says "Metal-wall block" on lap siding; `schedule/propose.py:248` prints an emoji.
- **Rules that are lists of names.** `_r602_sheathing_nailing.py:36`; `cladding_trim_fit.py:227`; three bathing-symbol sets (`alarm_offsets.py:40`, `shower_door.py:33`, `room_area.py:37`).
- **Standards.** `unmodeled.py` does not list `LedStandard` or `LinesetStandard`; `device_banks.py:138` and `electrical_ceiling.py:212` still take the first `BoxStandard` rather than refuse a second.
- **Comments and preferences.** `floors.py:331` and `subfloor_oversail.py:10` cite a preference that does not exist.
- **Tests and tools.** Two `--autorouter` tests failed before this work too: `test_catlin_cold_trunk_lays_inside_the_gate_with_no_refusal` and `test_manifold_proposes_one_route_per_outlet`. `route_scorecard.py:82` forks a worker pool that can crash and then wait for ever on a Mac; use `spawn`.
- **New houses.** The starter's `variants.toml` is not copied, its whole `CLAUDE.md` is, and one Sterling PDF ships in the wheel. An unlined garage takes the storey's default ceiling height.
- **Catlin.** The solar array's lean is no longer needed and it could move about 4.7 in. up the roof (`params/solar.py:82`). The guide still says an 18 in. ridge setback at line 399 (now 22.7 in.) and a header bearing of 0.326 at lines 94 and 507 (now 0.333).

## 5. What the new-house trials hit

Three trials each built a house from the empty template and wrote down every stop, in order. Items without "fixed" are still open; the decisions behind them are in section 2.

- **A one-storey ranch on a slab.**
  1. A room under a flat truss ceiling had no ceiling height, which blocks a one-storey permit print. Fixed.
  4. The library's primed ceiling billed as 26 sheets of primer. Fixed.
  6. A slab drawn to the outline over a stem wall failed every bearing wall. Fixed.
  7. The uplift check named the wrong missing input. Fixed.
  11. A vented truss roof was called unvented, with no hint where venting is stated. Fixed.
- **A house in another state, on a crawl space.**
  1. `haus check` always graded against Minnesota. Fixed.
  2. A rafter roof on the template's own roof assembly crashed the build. Fixed.
  10. `haus fmt` skipped `uid=""` while the error said to run it. Fixed.
- **A two-storey house with a winder stair and brick veneer.**
  1. The same jurisdiction fault. Fixed.
  2. A floor opening that is not a rectangle deleted the whole floor. Fixed.
  3. A stair flush against an off-centre wall failed its guard check. Fixed.
  5. A stair with default heights always fails its end riser once floors have finishes. `[trial-winder-05]`
  6. A default tread fails for a nosing material the message does not name. `[trial-winder-06]`
  7. Two room seeds in one space doubled its area. Fixed.

No trial reached a permit print, because each still had open lines. None used plumbing, ducts or braced panels.

## 6. Library promotions and dormant features

Catlin parts any house could use, not yet in `library/`. Each needs the source read again before it is shared.

- Ready to move: Allan Block wall data `[catlin-2-08]`, column head and base joints `[catlin-2-09]`, round duct fittings, mastic, strap and lineset kit `[catlin-3-03]`, doorway transition builders `[catlin-3-05]`, pipe insulation rows `[catlin-4-06]`, a helper that gives generated elements a uid `[catlin-3-10]`.
- Waiting on section 2: IKEA SEKTION parts `[catlin-4-01]`, Leviton devices `[catlin-4-07]`.

Dormant features stay in the engine. These need a small test house, because neither house uses them:

- Winder stairs, which only resolve tests cover `[x-dormant-05]`; shed roofs; the ICF garage wall and its joints `[x-dormant-04]`; arched openings `[x-dormant-10]`; knee braces `[checks-6-09]`; gutter sizing `[resolve-4-09]`; plan and elevation slices `[x-dormant-09]`; the offline editing path `[ui-2-06]`; `GridAxis` and a few other element kinds `[x-dormant-08]`.
- About 30 of the library's 62 assemblies are in neither house, and 15 have no test. One test that builds a box house from each would cover them. `[x-dormant-07]`

## 7. Guide files

Every session loads the root `CLAUDE.md` (46 KB). Reading any file under `houses/catlin/` also loads that house's guide (324 KB), which is most of a session's room before work starts. The starter's is 12 KB, the empty template's 1.4 KB.

1. Delete the 17 KB of dated change notes that open the Catlin guide. The body and git repeat them. M `[guides-02]`
2. Turn the Catlin guide into a short index with a table: "if you touch X, read this topic file". One file per part of the house, moved verbatim first and shortened later. L `[guides-01]`
3. Cut the root file to about 14 KB: commands, rules, layout and an index. Move the 27 KB of subsystem paragraphs to `docs/subsystems/`, one file per subject. M `[guides-03]`
4. Move authoring traps that any house will hit out of the Catlin guide into `docs/new-house.md` or a page beside it. M `[guides-04]`
5. Keep the engineering workflow in one place, not both files. S `[guides-07]`
6. Correct the Catlin project map's sizes and counts, or drop them. S `[guides-06]`

Do 1 now. Do 2 and 3 together, because each points into the other.

## 8. Not examined

- **Code and product tables were not checked against their sources.** Reviewers read logic, not published values.
- Reviewers read most code with its comments removed, so stale comments are mostly unreviewed.
- Most of Catlin's engineering notes were only searched by script. Its placement files, `prices.toml` and `tasks.toml` were searched, not read.
- One-product symbol modules, UI styles, UI tests and most of about 850 engine test modules were sampled.
- Not exercised: writing through the server with two clients, printing under a second jurisdiction, masonry foundations, track lighting, and the editor on a trial house.
