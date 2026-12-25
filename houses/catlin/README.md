# Catlin house: where is X, how do I get Y

Run everything from the repo root with `.venv/bin/haus <cmd> houses/catlin` (spelled `haus`
below). Build and checks take 10-60 s; output goes to `houses/catlin/out/` (gitignored) unless
a flag says otherwise. Design brief: [brief.md](brief.md). Constraint index and rules for
editing the plan: [CLAUDE.md](CLAUDE.md) and the [guide/](guide/) files it lists. Dated reasoning: [DESIGN-LOG.md](DESIGN-LOG.md).

## "I need counts, quantities, a bill of materials"

| Ask | Command |
|---|---|
| Counts by section | `haus takeoff houses/catlin --summary` |
| Full BOM (+ dollars where priced) | `haus takeoff houses/catlin` (`--json`) |
| Estimating-software CSV | `haus takeoff houses/catlin --csv out/estimate.csv` |
| Pipe / duct / conduit run schedule | `haus takeoff houses/catlin --runs` |
| Per-trade, per-crew RFQ (unpriced) | `haus bids houses/catlin --all --out out/bids` (one crew: `--crew carpentry --md x.md`; add `--priced` for prices) |
| Work packages for a PM tool | `haus tasks houses/catlin --csv out/tasks.csv` |
| One retailer's shopping list, in packs | `haus order houses/catlin --brand IKEA --md out/ikea.md` |
| Hardwood cut list for the mill | `haus millwork houses/catlin --md out/milling.md --csv out/milling.csv` |
| Slab-yard package (DXF per piece, PDF, piece list) | `haus countertops houses/catlin --out out/countertops` |
| Floor area, room list, element digest | `haus ls houses/catlin --summary` |

Formats: [bids](../../docs/bid-package-format.md), [order lists](../../docs/order-list-format.md),
[countertops](../../docs/countertop-fabrication-format.md), [prices.toml](../../docs/prices-toml-format.md).

## "I need to build it: order, inspections, status"

| Ask | Command |
|---|---|
| What is ready, what blocks it | `haus schedule houses/catlin` (`--milestone weathertight`; ~45 s) |
| Propose a visit split (prints only) | `haus schedule houses/catlin --propose task/concrete/building` |
| Every inspection and what precedes it | `haus inspections houses/catlin` |
| Validate tasks/inspections files | `haus site validate houses/catlin` |
| Record actuals back in | `haus costs import out/estimate.csv --house houses/catlin` |

Format: [site-state-format.md](../../docs/site-state-format.md).

## "I need drawings, the permit set, the engineer's package"

| Ask | Command |
|---|---|
| Is the declared MN subset clean? (exit 1 on any UNKNOWN/FAIL) | `haus permit-check houses/catlin` |
| Permit PDF + DXFs + architect bundle | `haus print houses/catlin --handoff` ([guide](../../docs/mn-permit-guide.md)) |
| A plan/section/elevation picture | `haus render houses/catlin --view plan --fmt png` (writes under `out/render/`; [exports](../../docs/review-exports.md)) |
| Everything a PE needs, one folder or zip | `haus handoff houses/catlin --zip` ([format](../../docs/handoff-bundle-format.md)) |
| What needs a seal, what governs | `haus engineering houses/catlin` |
| Calculation package | `haus calcs houses/catlin` ([format](../../docs/calc-package-format.md)) |
| Rule findings (failures only) | `haus check houses/catlin --plain` (`--only all` for every finding) |
| Design record: one page per note | `haus record houses/catlin` |

## "Where does X live?"

| Looking for | Where |
|---|---|
| Wall, roof, floor, foundation **assemblies** (layer stacks) | [plan/assemblies/](plan/assemblies/): `envelope_walls.py`, `envelope_roofs.py`, `foundation.py`, `footings.py`, `interior*.py`; materials in `materials*.py`; shared ones in `packages/engine/src/typehaus/library/assemblies/` |
| An assembly drawn as a section card | `haus explain EXT_2X6 houses/catlin --card --out out/ext.svg` (tag = `Assembly(tag=...)`) |
| Where assemblies meet (derived details) | `haus explain transitions houses/catlin` |
| **Nailing and fastening schedules** | Authored on the layer (`nailing=`); the house standards are `WALL_SHEATHING_NAILING` / `SUBFLOOR_FASTENING` in [plan/framing_standards.py](plan/framing_standards.py); printed on sheet **S-001** by `haus print`; counted in `haus takeoff` `[hardware]` and `[framing]`; rules in [guide/](guide/) (grep "fasten") |
| Door / window / hardware schedules | Print sheets A-601 (doors), A-602 (windows), A-603 (room finishes), A-604 (paint) |
| Framing standards, headers, bracing | `plan/framing_standards.py`, `plan/braced_walls.py`, `plan/backing*.py`; notes `header_spans_r602_7.md`, `wall_bracing_layout.md`, `wall_backing.md` |
| Rooms, storeys, walls | `plan/storeys/` (one file per storey); sites and gardens in `plan/landscape.py`, `params/` |
| Electrical, circuits, lighting | `plan/electrical*.py`, `plan/circuits*.py`, `plan/lighting_*.py` |
| Plumbing, ducts, ERV | `plan/mep*.py`, `plan/ducts.py`, `plan/fixtures.py` |
| Cabinets, countertops, furniture | `plan/kitchen_casework.py`, `plan/countertops.py`, `plan/furniture_types.py` |
| Unit prices (researched, not quoted) | this house's sheets [prices/](prices/), shared [prices/](../../prices/); choices and policy [prices.toml](prices.toml); why [price_rationale.md](notes/price_rationale.md); actually paid: [costs.toml](costs.toml) |
| Work packages, crews, visits | [tasks.toml](tasks.toml); AHJ record: [inspections.toml](inspections.toml) |
| Jurisdiction and design preferences | [preferences.toml](preferences.toml); variants: [variants.toml](variants.toml) |

Plan files are Python; tags are the stable names (`W-M-S1` wall, `D-B-SUNKEN` door, `RM-M-LIVING`
room, `EQ-B-ERV` equipment). Look one up with `haus explain <tag> houses/catlin`.
Never hand-write a `uid`; run `haus fmt houses/catlin`.

## Notes by topic ([notes/](notes/); index and status in [notes/README.md](notes/README.md))

Calculation notes are hand-worked oracles; detail notes print onto the drawing sheets.

| Topic | Notes |
|---|---|
| Foundation, concrete, rebar | [foundation_aggregate_and_backfill](notes/foundation_aggregate_and_backfill.md), [rebar_layout_basis](notes/rebar_layout_basis.md), [basement_wall_horizontal_steel](notes/basement_wall_horizontal_steel.md), [sunken_garden_piers](notes/sunken_garden_piers.md), [north_entry_piers](notes/north_entry_piers.md) |
| Floor framing and trusses | [floor_heights](notes/floor_heights.md), [main_floor_truss_basis](notes/main_floor_truss_basis.md), [open_web_truss_geometry](notes/open_web_truss_geometry.md), [framing_bore_limits](notes/framing_bore_limits.md) |
| Walls, headers, bracing, backing | [header_spans_r602_7](notes/header_spans_r602_7.md), [wall_bracing_layout](notes/wall_bracing_layout.md), [wall_backing](notes/wall_backing.md), [partition_top_deflection](notes/partition_top_deflection.md) |
| Roof, trusses, wind, uplift | [catlin_truss_engineering](notes/catlin_truss_engineering.md), [roof_rafter_span_read](notes/roof_rafter_span_read.md), [uplift_load_path](notes/uplift_load_path.md), [roof_sheathing_and_membranes](notes/roof_sheathing_and_membranes.md), [fortified_roof_cert](notes/fortified_roof_cert.md), [ridge_beam_detail](notes/ridge_beam_detail.md) |
| Envelope, spray foam, cladding | [ccspf_spec](notes/ccspf_spec.md), [board_batten_girt_span](notes/board_batten_girt_span.md), [opening_flashing_spec](notes/opening_flashing_spec.md), [flashing_model](notes/flashing_model.md), [roof_wall_eave_detail](notes/roof_wall_eave_detail.md), [exterior_darks](notes/exterior_darks.md) |
| Windows, doors, openings | [window_and_door_procurement](notes/window_and_door_procurement.md), [interior_door_schedule](notes/interior_door_schedule.md), [exterior_door_opening_detail](notes/exterior_door_opening_detail.md), [egress_window_review](notes/egress_window_review.md), [window_drywall_returns](notes/window_drywall_returns.md) |
| Stairs | [stair_riser_basis](notes/stair_riser_basis.md), [stair_stringer_basis](notes/stair_stringer_basis.md), [stair_nosing_basis](notes/stair_nosing_basis.md), [u_stair_split_landing](notes/u_stair_split_landing.md), [spiral_stair_basis](notes/spiral_stair_basis.md), [spiral_column_load](notes/spiral_column_load.md), [study_void](notes/study_void.md), [attic_hook](notes/attic_hook.md) |
| North entry, canopy, court, balcony | [north_entry_structure](notes/north_entry_structure.md), [canopy_garage_diaphragm](notes/canopy_garage_diaphragm.md), [sunken_garden_court_free_body](notes/sunken_garden_court_free_body.md), [balcony_moment_columns](notes/balcony_moment_columns.md), [porch_stair](notes/porch_stair.md), [composite_decking](notes/composite_decking.md) |
| Plumbing, drainage, water | [water_service](notes/water_service.md), [mep_drain_routing_basis](notes/mep_drain_routing_basis.md), [wet_vent_basis](notes/wet_vent_basis.md), [vent_aggregate_area](notes/vent_aggregate_area.md), [shower_assemblies](notes/shower_assemblies.md), [rain_garden_sizing](notes/rain_garden_sizing.md) |
| HVAC, ERV, ducts, energy | [erv_static_budget](notes/erv_static_budget.md), [mep_duct_routing_basis](notes/mep_duct_routing_basis.md), [duct_insulation](notes/duct_insulation.md), [heat_pump_turndown](notes/heat_pump_turndown.md), [room_heat_loss_baths](notes/room_heat_loss_baths.md), [solar_gain_basis](notes/solar_gain_basis.md), [conditioned_floor_area](notes/conditioned_floor_area.md) |
| Electrical, lighting, smart home | [grounding_bonding](notes/grounding_bonding.md), [backup_power](notes/backup_power.md), [wiring_device_geometry](notes/wiring_device_geometry.md), [lighting_layout_rules](notes/lighting_layout_rules.md), [led_construction](notes/led_construction.md), [smart_home](notes/smart_home.md) |
| Interior finishes, flooring, paint | [interior_selections](notes/interior_selections.md), [lvp_flooring](notes/lvp_flooring.md), [bedroom_carpet](notes/bedroom_carpet.md), [paint_selection](notes/paint_selection.md), [bathroom_tile_budget](notes/bathroom_tile_budget.md), [metal_trim_kit](notes/metal_trim_kit.md) |
| Kitchen, casework (IKEA) | [ikea_sektion_order](notes/ikea_sektion_order.md), [ikea_sektion_ladder](notes/ikea_sektion_ladder.md), [kitchen_stock_cabinet_details](notes/kitchen_stock_cabinet_details.md), [kitchen_sink_installation](notes/kitchen_sink_installation.md) |
| Site, lot, landscape | [lot_2810_e_50th_minneapolis](notes/lot_2810_e_50th_minneapolis.md), [garage_orientation_lot](notes/garage_orientation_lot.md), [driveway_layout](notes/driveway_layout.md), [sidewalk_layout](notes/sidewalk_layout.md), [grid_garden](notes/grid_garden.md) |
| Open items, holds, reviews | [construction_holds](notes/construction_holds.md), [engineering_gap_review_2026-09-18](notes/engineering_gap_review_2026-09-18.md), [engineering_review_2026-11-22](notes/engineering_review_2026-11-22.md) |
| Manufacturer PDFs (cladding installs) | [notes/sources/](notes/sources/) |

Not in the table: ~250 more notes, all listed by status in [notes/README.md](notes/README.md); `ls notes/` and
grep by tag or product name. Superseded designs: [notes/superseded/](notes/superseded/).

## Ask the repo this

- "What is the wall assembly at `W-M-S1`, layer by layer?" `haus explain W-M-S1 houses/catlin` names its assembly, then `haus explain EXT_2X6_BOARD_BATTEN houses/catlin` lists the layers
- "How many sheets of 3/4 ply, and who bids them?" `haus takeoff` + `haus bids --all`
- "What does the sheathing nailing schedule say?" S-001 (print) or `plan/framing_standards.py`
- "What is blocking the framing visit?" `haus schedule houses/catlin`
- "Why is this wall 2x6 staggered?" grep the tag in [guide/](guide/), then [DESIGN-LOG.md](DESIGN-LOG.md)
- "What is still a FAIL or UNKNOWN?" `haus check houses/catlin --plain` and `haus permit-check houses/catlin`
