# Type:Haus — repo guide

```
.venv/bin/haus build houses/catlin        # the CLI. No PYTHONPATH, no uv.
.venv/bin/python -m pytest packages/engine/tests -q
scripts/verify.sh                         # standard gate; its tests target two minutes
scripts/verify.sh --full                  # exhaustive local/release gate
```

`scripts/verify.sh` runs in `.venv`, which has accumulated packages nobody declared, so it
is blind to a missing dependency. `scripts/ci_local.sh` is the one that catches those: it
builds a throwaway venv from the declared extras alone and runs the CI engine job's steps.
Run it before touching `pyproject.toml` dependencies or a CI step.

`.venv/bin/python` is 3.11.16 and `typehaus` is installed **editable** into it, so the
console script `.venv/bin/haus` is the real entry point. `uv` is **not** installed; ignore
any `uv sync` / `PYTHONPATH=packages/engine/src python -m typehaus.cli.app` incantation you
find in older docs. Pytest defaults are configured in the **root** `pyproject.toml`, the only
pytest config in the repo (`-n 6 --dist loadfile`). Bare `pytest` leaves out the `slow` tests, the `starter`
tests (any test reaching the `starter_dir` fixture is marked for you) and the `catlin` tests (Catlin's own
design, not an engine rule); **naming a file runs all of it**, `--catlin` adds that tier, and
`--all-tests` runs everything. All three run in `scripts/verify.sh --full`, before a release
(`catlin` also in the short gate when `houses/catlin` changed), so after changing what one covers, name its file.

## Non-negotiables

- **Never hand-write a uid.** `.venv/bin/haus fmt houses/<name>` mints them. A colliding
  uid is now a load-time ERROR, but the cheap fix is to never author one.
- **`# haus: editable`.** A UI-movable element (walls, openings, placeables, fixtures,
  MEP, lighting) must live in a file whose first lines carry the `# haus: editable`
  marker, or UI edits are silently dropped on write-back. The editable dialect is a
  constrained declarative subset: no `frozenset`, no multi-line string concatenation, and
  a 1-tuple needs its trailing comma. `haus build --inspect` lints without importing.
- **Quantities are the product; dollars are opt-in** (`plans/01-decisions.md` #28). No
  price, wage, or productivity data ships in the engine — numbers live in dated sheets under
  `prices/` and `houses/<name>/prices/`.
- **Files under 500 lines**, per `AGENTS.md`. And aim to keep comments concise and token-efficient. There is no need for long essays to explain a single point that a few quick words can summarize effectively.

## Layout

- `packages/engine/` — the `typehaus` package: `quantities` → `model` → `source` (load +
  dialect) → `resolve` → `edit` / `checks` / `takeoff` / `pricing` / `emit` → `handover` → `server` / `cli`.
- `packages/engine/src/typehaus/library/` — the shared, reviewed catalog of assemblies,
  materials, and types. Plans still spell it `from library import ...`; the loader aliases
  the name. Promoting a house-local item into it follows `CONTRIBUTING.md`. `library/symbols`
  holds the product drawings (`@register_symbol`); an edit there needs a server restart.
- `jurisdictions/` (places as data) and `preferences/` (a house's settings) are leaves below
  `checks`. Where a local value belongs: `docs/jurisdiction-toml-format.md` (decision #207); a house
  in a place the engine does not ship extends `model-2018` (#228).
  A check names its code book, `@check(requires=)`, and runs only where the place adopts it (#223).
- `houses/catlin/` — the reference house (see its own `CLAUDE.md`); `houses/starter/` — the
  `haus new` template.
- `ui/` — the React/three.js editor; `plans/` — the living design docs and decision log.

## Rules that hold everywhere

Detail and the reason for each: `docs/subsystems/model-and-geometry.md`. Engine traps a new house
will hit: `docs/authoring-traps.md`.

- A solid category is a row in `resolve/solid_category_table.py` (#80), a `LayerFunction` is a row in
  `model/layer_functions.py`. Add a row, never a second table; an unknown name raises.
- A material's look and facts are authored on the `Material` or type. No engine or UI table names a
  house's product or tag (#57, #214).
- `fixture_class` is what a type is, `plan_symbol` only how it is drawn (#208).
- `clear_face` is the finish face, `axis_face` owns points (#82). Which room: `resolve/room_lookup.room_owning`.
- Read a placeable's plan point with `resolve/placeables.placed_xy`, never `.position`. Wall mounts are
  hosted (`WallAttachment`, no `position`, #83).
- Ownership is by uid or geometry, never tag prefix (`resolve/ownership.children_of`). Every
  `unary_union` goes through `resolve/overlay.py`.
- Never frame off `base_ref_z_m`: plates and studs stand on `frame_base_z_m`, sills on the datum (#110).
- Concrete means `is_pour_slab`, never `category == "slab"` (#81). A pour may fall or dish: read a point
  with `ResolvedSolid.top_at` / `lift_at`, not `z1_m`.
- Compass directions go through `resolve/compass.py`; plan coordinates are project north (#153).
- Finished grade is `resolve/site_surface.ground_surface`; frost, burial and exposure use
  `site_earth.local_grade_elevation_m`.
- Only an authored relation pardons an equipment collision (#84).
- A shape that would be framed wrongly is an ERROR (#213). A sheet prints only what the house or its
  place states (#218).
- A calculation credits only what the model shows (#219); an owner's judgement is stated in the house,
  never assumed (#215).
- A house imports `typehaus.authoring`, never `typehaus.resolve` (lint, #222).

## Findings

- FAIL means something is wrong, ADVISORY that it works and an owner may decline, UNKNOWN that it is not
  answered. Author with `defect` / `recommendation`; a CODE or STRUCTURAL check always answers (#211).
- `haus check` exits 1 on any FAIL. Catlin and the starter are held to 0 FAIL.
- A suppressed finding leaves its permit line open (#210).

## Subsystems: read the file before changing one

| Read | When you touch (decision) |
|---|---|
| `docs/subsystems/envelope.md` | sheathing sheets (#146), wall skin above the plate (#184), skin past axis ends, open-wall outdoor side, metal-wall penetrations and mounts (#142), roof against a wall (#174), shingle ridge (#175), trim kits (#221), drip-edge sections, window wells (#172) |
| `docs/subsystems/structure.md` | wall headers (#116), floor beams (#178), STHD straps (#141), dormers, subfloor and sill datum (#110), tee branches, pour slabs and rim bands (#107), attached garage (#171), framing standards, braced walls, knee braces, fixed-base columns, head restraint, anchors, footings and ground, retaining walls (#220), roof trusses, owner judgements (#215), calc credits (#219), post tops |
| `docs/subsystems/finishes.md` | base and door casing (#85), drywall accessories (#103), paint (#113) |
| `docs/subsystems/openings-stairs.md` | shower and bypass doors (#152, #187), leaf sides (#182), attic access (#169), stair undersides, stringer ends (#201), landing joists (#237), stair well linings, spiral stairs (#177, #242) |
| `docs/subsystems/mep.md` | ducts (#114), registers and manifolds (#126), drains and trapezes (#131, #132), lidded chases (#130), linesets (#139), burner vents (#179), condensate (#127) |
| `docs/subsystems/electrical-lighting.md` | device boxes (#93), NEC labels (#134), LED runs (#137), luminaire placement (#151) |
| `docs/subsystems/site.md` | ground and frost facts (#212), falling slabs (#138, #148), grade, compass, plants (#189) |
| `docs/subsystems/engineering.md` | an engineered item: retaining walls, trussed roofs, seals, the calc package (#65) |
| `docs/variants.md` | `variants.toml`, the app's Variants panel, `?variants=` reads and the views behind them (#247) |
| `docs/subsystems/drawings.md` | section and detail views, `haus render`, the print set (#183, #192) |

## Commands worth knowing

```
.venv/bin/haus doctor                     # environment sanity: venv, install, ui/dist, gitignore
.venv/bin/haus check houses/catlin        # failures only; --only all restores every finding
.venv/bin/haus check houses/catlin --no-suppress   # lift [checks] suppress: the open-campaign score
.venv/bin/haus check houses/catlin --about PR-X --watch   # while editing runs: new and cleared findings per save
.venv/bin/haus route houses/starter --grow all  # from a few drawn pipes and ducts, propose the branches
.venv/bin/haus fmt houses/catlin          # mints uids, formats plan source
.venv/bin/haus serve houses/catlin        # the app: rebuilds ui/dist if stale, prints HAUS_READY; does NOT reload engine code
.venv/bin/haus serve houses/catlin --dev  # the same plus Vite hot reload, for editing ui/src
.venv/bin/haus check houses/catlin --variant a,b   # the house with variants.toml options picked
.venv/bin/haus takeoff houses/catlin      # BOM (+ costs when prices.toml exists)
.venv/bin/haus render houses/catlin --view plan --fmt png|svg|psd   # docs/review-exports.md
.venv/bin/haus render houses/catlin --view section --slice SL-S-FIRE  # a house-AUTHORED cut
.venv/bin/haus takeoff houses/catlin --csv out/estimate.csv   # estimating-software intake
.venv/bin/haus tasks houses/catlin --csv out/tasks.csv        # work packages for a PM tool
.venv/bin/haus millwork houses/catlin                         # hardwood cut list for the mill
.venv/bin/haus millwork houses/catlin --md out/milling.md --csv out/milling.csv
.venv/bin/haus countertops houses/catlin                      # slab-yard package: DXF per piece, PDF, piece list
.venv/bin/haus print3d houses/catlin --timing             # A1-ready 3MF: storeys on a plate + furniture (docs/print3d.md)
.venv/bin/haus bids houses/catlin --all --out out/bids       # unpriced per-crew RFQs + summary schedules (docs/bid-package-format.md)
.venv/bin/haus print houses/catlin --packet all           # each crew's sheets of the full set (docs/mn-permit-guide.md)
.venv/bin/haus print houses/catlin --paper ledger --field # 11x17 pages at the sheets' own scale
.venv/bin/haus order houses/catlin --brand IKEA --md out/ikea.md   # one retailer's shopping list, in packs (docs/order-list-format.md)
.venv/bin/haus costs import out/estimate.csv --house houses/catlin   # actuals back in
scripts/verify.sh                        # standard tests, house checks, ruff, UI typecheck/tests
scripts/verify.sh --full                 # all tests, checks, builds, benchmark, Pyodide smoke, UI build
scripts/ci_local.sh                       # the CI engine job in a THROWAWAY venv, declared deps only
```

## Engineering, and the two gates

Detail: `docs/subsystems/engineering.md`.

- A finding carries an `Authority` (PRESCRIPTIVE or ENGINEERED) beside its `Result`. An engineered one
  names `<kind>/<element-tag>`, which a PE seal covers (#65). `engineering/` never imports `checks`.
- **A published manufacturer table is a prescriptive read, not engineering**: author a `PublishedSpan`
  and grade it with `checks/structural/published.py`. `engineered()` is for what no table publishes.
- **Every calculation is oracled against a hand-worked note** in `houses/<name>/notes/`.
- **draft** = the engine computed it and it checks out (`haus print` gates here). **sealed** = a PE
  stamped it and the fingerprint still matches (`haus print --sealed`). The engine reads
  `engineering.toml` and never writes it.
- `NOT_APPLICABLE` must be earned from evidence of absence; a real gap stays UNKNOWN.
- `haus engineering` lists what needs a seal; `calcs`, `handoff`, `analysis` package it
  (`docs/calc-package-format.md`, `docs/handoff-bundle-format.md`, `docs/engineering-toml-format.md`).

## Costs, building, routing

- Dollars are opt-in: prices live in dated sheets (`prices/`, `houses/<name>/prices/`). To re-price, add a
  sheet; never edit an old number. No price data ships in the engine. `low` is p25 and `high` p90; any source beats a guess (#244). `docs/subsystems/costs-and-schedule.md`.
- `haus schedule` / `inspections` derive readiness; dates come only from authored inputs, and a booking is
  never moved. `docs/subsystems/build-schedule.md`.
- `haus route` proposes and never applies; accept a route by editing the plan. Pipe and duct elevations are
  storey-relative, conduit absolute. Read `docs/routing.md`, and
  after editing `typehaus/routing/` run `pytest packages/engine/tests/test_routing_campaign_cli.py --autorouter`.

`haus serve` watches `houses/<name>/` only. After editing anything under `packages/engine/`, **restart the
server** or the viewer shows stale geometry (**Restart engine** button, or `curl -X POST <url>restart`).

see also AGENTS.md
