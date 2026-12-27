# `houses/catlin/notes/` — the note set

Two kinds of file live here, and the difference decides what may be edited. The tables below are
not a complete list of the folder: grep a note's name to find what reads it.

**Calculation notes** are the independent hand passes that verify this engine's engineering
suite. The rule they exist for is in the root `CLAUDE.md`: *every calculation is oracled
against an independently hand-worked note — a calc that only agrees with itself is not
verified.* They are worked by hand, from the authored geometry and the published standard,
**before or apart from** the code they check, and a test named on each one reproduces its
numbers. `haus calcs` prints the note beside every result, so a reviewer holding the
calculation package can reach the hand pass behind it.

**Detail notes** are named by a `Transition.notes=` in `plan/transitions.py`. Those, and
only those, are *drawing content*: their prose renders onto the detail sheets and G-002 and
is byte-pinned by `tests/test_section_goldens.py`. Editing one is a deliverable change, not
a documentation change. `applied_to:` frontmatter is **not** the test — several notes carry
it and render nowhere, which is what this README used to get wrong. They are listed at the
bottom and are outside this document's normalisation.

A detail note's drawing content lives under a `## Sheet notes` heading, split three ways
(`### General` / `### Keyed` / `### Spec <section>`) per `source/sheet_notes.py`;
everything below `# Notes` is the design record and prints nowhere.

`TEMPLATE.md` is the shape a new calculation note takes. `superseded/` holds notes whose
design is not built; each opens with a `⛔ SUPERSEDED` banner naming what replaced it, and
each is kept because the *rule* it established usually outlives the design that prompted it.

---

## Calculation notes — what each one oracles

| Note | Oracles | Status |
|---|---|---|
| `board_batten_girt_span.md` | `checks/structural/cladding.py` + `cladding_fastener.py` — a manufacturer read since 2026-09-22, no longer an engineering item (`tests/test_cladding_read.py`); §2-§4 also oracle `checks/structural/girt_fastening.py`'s demand | live |
| `stair_riser_basis.md` | `checks/code/residential/open_risers.py` — R311.7.5.1's 4" sphere over 30", every flight's opening, and the closed risers' stock (`tests/test_stair_risers.py`) | live |
| `stair_stringer_basis.md` | `checks/structural/stair_stringers.py` — sawn stringers against DCA 6's 6'-0" / 5", and the clear tread span (`tests/test_stair_stringers.py`) | live |
| `spiral_stair_basis.md` | `checks/code/residential/spiral_stair.py` — R311.7.10.1 for both 60" kit layouts, headroom plumb from the nosing line; `checks/structural/spiral_column.py` — the column on its beam, or on a blocked joist pack (`tests/test_spiral_stair.py`) | live |
| `spiral_column_load.md` | `resolve/beam_points.py`, `resolve/header_points.py`: `BM-M-SPIRAL` under ST-S2A's column and two posts, 0.36, and its west end's way through the floor and `D-B-SAUNA`'s header to the footing (`tests/test_floor_beam_span.py`) | live |
| `study_landing.md` | ST-S2A's landing and the three steps to the attic study: the ledger's screws, the post, the guards, and the two questions still open | live |
| `center_beams.md` | `resolve/beam_takedown.py`, `structural.floor_beam_span`: `BM-M-HALL`, `BM-S-HALL`, `BM-S-BATH-E` and the gallery and two nook beams against TJ-9000 (`tests/test_floor_beam_span.py`); §5 is the plate two beams share | live |
| `study_void.md` | the study open to the roof: `FO-A-STAIR`, the gallery and nook beams, the nook post, and the south trimmer pack spanning the wall sideways for wind (0.27, L/400) | live |
| `attic_hook.md` | the 200 lb hoist hung from one added rafter's web: rafter 0.68, bolts 0.78, straps 0.79; no maker publishes a rule for it | live |
| `hanging_seat_anchor.md` | `checks/structural/_suspension_math.py` — a hung seat's LVL line, bolts, bearing and hardware under a 2.0 impact factor; the house's hammock placement was removed 2026-10-14, the math kept (`tests/test_suspension_anchor.py`) | library reference |
| `court_daybed_anchor.md` | `checks/structural/_suspension_math.py` with several loads on a line — `HA-SG-DAYBED-*`'s two 3-ply wet 2x12 porch lines, the LUS210-3Z hangers, the raised bolt row; §5 sums the ledger's THDs under the point reaction (`tests/test_catlin_court_daybed.py`, `tests/test_suspension_anchor.py`) | live |
| `analytical_model_basis.md` | `analytical/supports.py` + `loads.py` + `solve.py` — the fixity and load-case CLAIMS of the exported analytical model, hand-solved for the balcony bent (`tests/test_analytical_oracle.py`) | live |
| `balcony_moment_columns.md` | `engineering/deck_post.py`; §5 is now the NDS cross-check beside a published-table read, not an oracle (`tests/test_pier_calcs.py`) | live |
| `breezeway_piers.md` | superseded by foundation bridge | retired 2026-09-10 |
| `north_entry_structure.md` | the north entry bearing map, no arithmetic: the canopy's members and supports, the lateral system in brief, the landing, the tiers, the screen, the house joint, snow retention and the KDAT longevity spec | live |
| `canopy_west_band.md` | the canopy's west line: the band's corner-to-corner 6x6 knee braces, `W-BW-SCREEN` read over its chords, all four posts' heads and bases (ACE6Z, A35Z, CBSTQ66Z-SDS2), the seat-beam hanger on its filler, the open front's chord and couple, and the glulam headers with the trusses' chord bearing: `engineering/lateral_band.py` + `lateral_band_slats.py`, `wood_roof_post.py` + `wood_roof_post_joints.py`, `open_front.py`, `roof_beam_glulam.py` + `truss_on_beam.py` (`tests/test_canopy_west_band_calcs.py`) | live |
| `canopy_garage_diaphragm.md` | garage lateral delivery and all three east-post variants; §5a oracles `engineering/wood_roof_post.py` (`tests/test_wood_roof_post_calcs.py`) | live |
| `north_entry_canopy_lateral.md` | `engineering/lateral_system.py` §8: the chord's delegation to the truss order, the collectors, §8f ACI 318-19 Ch. 17 hold-down anchorage (`engineering/holdown_anchor.py`; the generic oracle, not on the current house) and §8g/§8h torsion (`engineering/torsion.py`), worked on the cast alternative's frame (`tests/test_lateral_system_calcs.py`) | live |
| `north_entry_piers.md` | `engineering/roof_beam.py` §5, `engineering/pier_basis.py` / `deck_post.py` / `spread_footing.py` §6 (`tests/test_north_entry_piers.py`) | live |
| `entry_screen_mdo.md` | `W-BW-SCREEN`'s white MDO east face, its five nailers and the lower 6x6 timber; local checks in `plan/entry_screen_finish_checks.py` (`houses/catlin/scripts/entry_screen_mdo_report.py`) | current 2026-11-14 |
| `mudroom_heat.md` | the mudroom without a heat pump: room temperature by hand, the boot dryer, its circuit and control | live |
| `catlin_truss_engineering.md` | `typehaus/wind.py` (`tests/test_wind_loads.py`); the `rafter/RF-{GARAGE,BW-CANOPY}` deferral — the two TRUSSED roofs only | live |
| `centre_pillar_bearing.md` | `engineering/post_bearing.py` (`tests/test_post_bearing.py`) | live |
| `sunken_garden_court_free_body.md` | `engineering/retaining_system.py`, `retaining_basis.py` (`tests/test_retaining_court.py`); §11j is the `thermal_break_transfer/*` oracle — `engineering/thermal_break*.py` (`tests/test_thermal_break.py`) | live |
| `sunken_garden_piers.md` | `engineering/pier_basis.py`, `engineering/spread_footing.py` (`tests/test_pier_calcs.py`) | live |
| `sunken_garden_retaining_screening.md` | `engineering/retaining_wall.py` §4 (`tests/test_retaining_wall_calc.py`) | live |
| `sunken_garden_veneer_beam.md` | `engineering/retaining_court/veneer_beam.py` §3 flexure and §4 torsion, and the `veneer_beam/W-SG-BRKBM` deferral (`tests/test_retaining_court_study.py`) | live |
| `uplift_load_path.md` | `rafter/RF-*` deferral, the two trussed roofs (`tests/test_uplift_load_path.py`) | live |
| `soffit_rung_deflection.md` | `checks/structural/soffit.py` | live |
| `erv_static_budget.md` | `checks/mep/erv_static.py` — the whole ERV distribution's pressure budget against the Broan's published fan curve (`tests/test_erv_static_oracle.py`) | live |
| `room_heat_loss_baths.md` | `checks/mep/room_heat.py` — the two radiant floors that are the sole heat in their room (`tests/test_room_heat_source.py`) | live |
| `block_load_basis.md` | `checks/building_science/ground.py` (Latta basement wall + floor, the ASHRAE 90.1 slab F-factors), the local-grade wall split in `energy_load.py` + `resolve/site_earth.strip_grade_elevation_m`, the raked-wall area and the air side (`tests/test_energy_ground.py`, `tests/test_energy_envelope_scope.py`) | live |
| `solar_gain_basis.md` | `checks/building_science/solar.py` — the ASHRAE clear-sky irradiance, the single house-wide peak hour, the shading planes, the AED excursion, Manual J internal gains and the latent split, and the roof's sol-air excess (`tests/test_energy_solar.py`). §6 closed 2026-09-18 when the owner stated the roof panel's colour (Linen White, SR 0.73) | live |
| `heat_pump_turndown.md` | `checks/mep/hvac_sizing.py` (`mep.heat_pump_turndown`), the zone load decomposition in `takeoff/hvac.HvacZone.heating_load_at_outdoor_f`, and `capacity_at` (`tests/test_heat_pump_turndown.py`, `tests/test_heat_pump_ratings.py`). §7 records the owner's 2026-09-18 decisions (all findings ADVISORY, System 3 kept, System 1's cooling over-size accepted); §8 lists what stays open | live |
| `court_soakaway_storage.md` | `checks/mep/soakaway_storage.py` (`drainage.soakaway_storage`) — the court's 12" soakaway course (388 sf, 155 cf of voids + 93 cf of 48 h presumed infiltration) against 222 cf of design snowmelt off `AD-SG-COURT`'s catchment, and the relief lip inside the drained section (`tests/test_catlin_court_drainage.py`); §7 is the design basis for the pipeless W1→W2 lateral through the stone | live |
| `rain_garden_sizing.md` | `resolve/roof_catchment.py`, `resolve/rain_garden.py`, `checks/mep/landscape_drainage.py` — both basins' catchment, prismoidal volume, setbacks and the four leader extensions (`tests/test_catlin_gardens.py`) | live |
| `sidewalk_layout.md` | the sidewalk's per-leg areas, pocket stations, concrete and Class 5 quantities and the R401.3 falls (`tests/test_catlin_gardens.py`) | live |
| `driveway_layout.md` | the driveway's flared outline, concrete and 8" Class 5 quantities, fall, joint layout and the paving cap (`tests/test_catlin_gardens.py`) | live |
| `grid_garden.md` | `resolve/landscape.py::grid_cells` / `accent_type` — the bluestem grid and basin bed counts (`tests/test_catlin_gardens.py`) | live |
| `espalier_trellis.md` | `resolve/landscape.py::trellis_post_stations`, `site.utility_clearance` (`tests/test_catlin_gardens.py`) | live |

### Published-table reads

Not calculation notes and not deferrals: a manufacturer publishes a row, a reviewer opens
the document, and the question is closed. Each is authored on the element as a
`PublishedSpan` and graded by `checks/structural/published.py`, with drift guards so a
retype or a spacing change turns the PASS back into an UNKNOWN.

| Note | Reads | Status |
|---|---|---|
| `garage_door_header.md` | Weyerhaeuser TJ-9000 p.9 → `structural.header_prescriptive` on `D-G-OVERHEAD` | live |
| `roof_rafter_span_read.md` | Weyerhaeuser TJ-4000 p.13 and R14W → `structural.rafter_span` and `structural.ridge_bearing` on `RF-HOUSE` | live |
| `balcony_moment_columns.md` §5 | Anthony/Canfor Power Preserved Glulam Deck Guide Table 2 → `structural.deck_beam_span` on `BM-SG-BL{W,C,E}` | live |

| `rebar_backout.md` | the rebar back-out in `takeoff/reinforcement.py` | live |
| `ridge_beam_detail.md` | the retired hung ridge, kept as a named swap-back to LSSR hangers | superseded |
| `mep_drain_routing_basis.md` | `routing/{gravity,corridors,graph,search,tree}.py` (`tests/test_routing_oracle.py`); `mep.fixture_drain_reach` §1 | live, ahead of the code it oracles |
| `mep_duct_routing_basis.md` | `routing/trades/duct.py`, the corridor half of `routing/corridors.py` | live, ahead of the code it oracles |

## Design and decision notes — reasoning, not an oracle

These carry the argument behind a choice. No calculation is pinned to them, and no test
reproduces them; they are here because the reasoning is worth keeping.

| Note | Subject |
|---|---|
| `bath2_over_toilet_cabinet.md` | the over-toilet cabinet and its clearances |
| `bath2_lighting.md` | BATH2's 5000 K day and 2700 K evening layers, the CCT rule change (install-selectable banned, user-adjustable allowed), the evening melanopic target, and the product confirms |
| `bath2_shower.md` | BATH2's thermostatic one-outlet shower: the tank-duration hand calc, the glass heights, the steam path and why the exhaust grille stays outside the enclosure, the wet-wall spec for every shower (§6), the former stall-drying fan (removed 2026-11-02; historical §7), and the open finish/SKU confirms |
| `bath2_tub_deck_finish.md` | BATH2's one-piece Corian tub deck: the options review (quartz, Corian-class, cultured marble, Swanstone, tile), the bonded waterfall faces, splash, glass and wall joints, the colour rules, and the fabrication radii |
| `bath2_swap_review.md` | measured shower/tub swap: the basin aisle, doorway approach, shower entrance and dependent construction |
| `beam_water_protection.md` | current garden framing tape, drained column seats, and treatment procurement |
| `east_breast_bearing.md` | RM-M-LIVING's fireplace surround: why the brick bears on `W-B-E1`'s pour and not on the floor, the opening it needs through `FS-M-EAST`, and the list of things nothing in `haus check` looks at |
| `exterior_darks.md` | the exterior-dark palette (`METAL`, `WINDOW`): every option's chip hex and SR/SRI, and what follows each switch |
| `fortified_roof_cert.md` | what the FORTIFIED Roof designation asks for |
| `garage_orientation_lot.md` | the south-lot/east-driveway premise the garage was drawn for, why it never agreed with `plan/site.py`'s own north FRONT setback, what turning the door north moved, the eastward move that followed it, and the revert recipe |
| `heat_pump_ground_pad.md` | why the condensers left the balcony, and why the three of them now stand on three separate pads on three sides of the house |
| `interior_selections.md` | the 2026-09-06 interior pass: what was chosen and why, the category-by-category import verdict, and the five things it found that were wrong rather than merely unspecified |
| `mixed_deck_movement_joint.md` | the movement joint where two deck materials meet |
| `pantry_climbable_shelving.md` | the climbable-shelving rule and what it retired |
| `partition_top_deflection.md` | why an interior partition's framing stops 3/4" under the structure over it, the SDPW DEFLECTOR that holds it there and why it is the 6" one, the two-tops rule and the four FAILs that decided it, and what the schedule deliberately does not bill |
| `pocket_door_at_laundry.md` | the pocket door and the wall it is cut into |
| `pocket_frame_eclisse.md` | why all three pockets are Eclisse steel cassettes, including the pantry corner supports, their published 74 1/2" RO, and what the model does not carry |
| `porch_enclosure.md` | the seasonal curtain track that replaced the glazed enclosure |
| `porch_stair.md` | the porch stair geometry |
| `outside_stair_ends.md` | `checks/structural/stair_stringer_ends.py` — the porch and garage steps' ledger, connectors, anchors and foot cleats (`tests/test_stair_stringer_ends.py`) |
| `wall_bracing_layout.md` | IRC R602.10 braced wall bracing: the derived story count (the basement is a concrete box, the attic is R325.6 habitable), the eave-to-ridge factor measured from the top plate rather than the eave, required against provided line by line, the factors not taken and what would bring them back, the NE corner's three options, the garage door piers, and the 24" x 24" service-penetration threshold no code states |
| `ccspf_spec.md` | closed-cell spray foam as a performance spec: the requirements, the selected product (Enverge OnePass HFO, ER-859), the other qualifiers and rejects with their report limits, and the two-pass application in a 60-80 F window |
| `opening_flashing_spec.md` | the membrane at a window rough opening as a performance spec: AC148, the plywood buck vs the unevaluated lap onto ccSPF, why the RDH ponding finding does not reach a pan that drains, and cold as a CURE problem |
| `roof_flash_and_batt.md` | the unvented flash-and-batt roof and its condensation gate |
| `smart_home.md` | the local-only Home Assistant register: radios, the IoT VLAN, safety that stands alone, and per device the product, transport, integration, fallback and what is still to verify |
| `stair_wall_finish.md` | W-M-STRW's 1/2" MDO stair face and nook backs, its poplar hook rails, and the drywall movement joint |
| `titanium_handrail_backsplash.md` | the owner-furnished titanium: ST-B2M's two rails (stock ledger, 42.0 vs 42.4 mm fitting fit, backing, the R301.5 span hand-calc `tests/test_catlin_titanium_handrail.py` reproduces) and the range backsplash's datum and laps |
| `system1_return_path.md` | the one return grille, and the six door undercuts that are the whole return path |
| `erv_service_access.md` | service access for the typed return filter, Broan ERV filters and intake screen, plus the bath-2 filter and final grille-fit check |
| `wall_backing.md` | the in-wall backing schedule: every height and the authority behind it, what the code actually requires and what it does not, and the 2026-09-12 pass that replaced the wet walls' 3/4" plywood band with three 2x courses |
| `wood_supply.md` | the owner's log pile against `haus millwork`'s demand after the red-oak reassignment: the International 1/4" rule estimate, the species flags (ash and locust short, the sauna ~120 bf short), and what the sawyer's tally replaces |
| `window_and_door_procurement.md` | the chosen window and door lines (Drutex Alucover, Max Light for egress and the 14x24 tilt-turns, Therma-Tru / Endura doors) read from the NFRC CPD, the comparison and what is still claimed; the performance spec (NAFS DP ≥ 20 psf, 16 CFR 1201), frame material by orientation, outie flange vs Euro strap, interior sweep coordination, and the egress derivation `code.R310_egress` now grades |
| `window_coverings.md` | the VIDGA ceiling-track curtains and SmartWings cellular shades: the seal rule, the runs and measured clearances, the BALC header nailer, Matter/solar vs Zigbee vs Lutron, roller vs cellular, and why the plant room has none |

Current powder-room fixture installation: [RM-M-BATH1 basin and solid blocking](main_bath1_basin_spec.md),
including manufacturer drawings, fittings, fixing positions and coordinated service routes.

## Detail notes — drawing content, byte-pinned

**Do not edit these as documentation.** Their prose renders onto the detail sheets and
G-002 and is pinned by `tests/test_section_goldens.py`. Thirteen files reach a drawing —
grep `notes=` in `plan/transitions.py` for the list, which is the only authority:

`basement_to_framed_wall_detail.md` · `court_opening_detail.md` · `garage_eave_detail.md` ·
`garage_wall_detail_side.md` · `outie_window_truss_detail.md` · `plant_room.md` ·
`roof_wall_eave_detail.md` · `sauna_basement_wall_detail.md` · `entry_screen_mdo.md` ·
`exterior_door_opening_detail.md` · `garage_window_detail.md` · `ridge_plate_detail.md` ·
`roof_wall_rake_detail.md`

Four files this section used to name — `backup_power.md`, `balcony_irrigation.md`,
`garage_hydrant.md`, `sauna_shower_basement_detail.md` — are referenced
from `plan/*.py` **comments only** and render nowhere. They are design notes, and they are
free to be edited as documentation.

## Cited by nothing

No plan file, test, check or other note names these. They are kept as records; cite one from the
element it decided, or leave it here.

`bath2_swap_review.md` · `laundry_track_lighting.md` · `living_floor_outlet.md` ·
`dry_fire_route_comparison.md` · `review_ease_of_construction_2026-11.md` · `review_ease_of_repair_2026-11.md` · `sauna_controls.md` ·
`wall_sconce_geometry.md` · `wall_sheathing_advantech.md`

## Superseded

| Note | Replaced by | What survives |
|---|---|---|
| `superseded/balcony_lateral_bracing_design.md` | `balcony_moment_columns.md` | the wind derivation, and the record of the braced scheme that was not built |
| `superseded/heat_pump_deck_mounting.md` | `heat_pump_ground_pad.md` | the rule: a fastener through a deck that is a roof lands in a sacrificial member |
| `superseded/hp3_north_relocation.md` | `mudroom_heat.md`, `backup_power.md` | where heat pump 3 stood and its clearances |
| `superseded/shower_niche.md` | `FX-TUBSHOWER-60-DIVERTED.source` | the KERDI-BOARD-SNLT detail, and the rule: nothing penetrates an integral insert |

- [Mirror selections](mirror_selections.md) — 2026-10-22 decision record, all nine mirrors,
  replaceable vanity lighting, factory bath2 controls, and dimensioned elevations.

- [Bathroom lavatories, faucets and plumbing setout](bathroom_lavatories_spec.md) — 2026-10-24 selections, connections and finish variant.
