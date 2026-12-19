# Starter Cape: catlin fallout

Engine fixes from the starter-cape run that move catlin (`houses/catlin/` is not edited in that run). Each entry:
the check or test, before → after, the fix that caused it, and the code read that justifies it. A later catlin
session works this list.

Baseline: branch `starter-cape` at 79016a5af — `haus check houses/catlin`: 4582 pass, 0 fail, 170 not evaluable,
161 N/A, 16 advisory; `haus permit-check houses/catlin` exits 0.

## Wave tallies

| After | `haus check houses/catlin` | permit-check |
|---|---|---|
| Wave 1 (W1-A, W1-B) | 4583 pass, 3 fail, 172 not evaluable, 163 N/A, 16 advisory | exit 1 (vapour retarder) |

W1-A's N/A rules (plumbing, R315 garage, header, deck beam, roof diaphragm, deep slab) left catlin
byte-identical; the new N/As are W1-B's `siding_attachment` and `siding_roof_clearance` (no lap siding).

## Entries

### W1-B: `code.MN_1309_0702_vapor_retarder` (new) — 3 FAIL, 2 UNKNOWN

- Before: no rule. After: FAIL (error) on `EXT_2X6`, `EXT_2X6_BOARD_BATTEN`, `EXT_2X6_LP_PANEL`
  ("no Class I or II layer inboard of the studs"); UNKNOWN on `PLANT_EXT_2X6_HUMID` and
  `PLANT_EXT_2X6_HUMID_BOARD_BATTEN` (`pvc-panel` has no `vapor_permeance_perms`);
  PASS on `SAUNA_LINER_ON_EXT_2X6_LP` (foil polyiso, Class I). The permit item
  "Frame-wall interior vapour retarder" is blocking, so `haus permit-check houses/catlin` now fails.
- Code read: Minn. R. 1309.0702 replaces R702.7 with "A Class I or II vapor retarder is required
  on the interior side of frame walls in Climate Zones 6 and 7. Class II vapor retarders are
  permitted only when specified on the construction documents." The IRC Class III table does
  not survive, so catlin's exterior ccSPF does not exempt the wall by the letter
  (docs/local-code-notes/mn-irc-2018-cape-paraphrase.md).
- For the catlin session: name a Class II interior retarder (e.g. a vapour-retarder primer or
  smart membrane as its own `ControlLayer.VAPOR` layer), or get an AHJ reading on the
  ccSPF wall, then decide whether the item stays blocking. Author `pvc-panel`'s permeance.

### W1-B: `code.energy_prescriptive` above-grade wall rows — message only

- Before: "R-43.4 vs. R-21 required". After: "R-20+26 nominal, U-0.023 vs. R-20 or 13+5
  (U-0.057) required". Still PASS. MN energy is 2012 IECC Table R402.1.1 (CZ6 wood frame
  wall "20 or 13+5", nominal) or the Table R402.1.3 U-factor alternative.

### W2: shingle roof and Cape shell — no catlin result changes

- `haus check houses/catlin --plain --only all` against W1: same 4583 pass / 3 fail. The only new lines
  are N/A: the four `code.R905_*` (no shingle roof), `code.R806_3_vent_space` (truss attics and the
  unvented TJI roof fill no vented rafter bay) and `structural.ridge_published_span` (no ridge beam
  authors a published span row).
- Latent fix: `resolve/header_line_load._roof_tributary` still called the retired
  `LoadIndex._ridge_beam` after the multi-segment ridge change and crashed `haus site validate` on
  catlin; it now reads `_ridge_beams`.
- Guards kept catlin's framing unchanged: rake ladders (`framing/roof_rakes.py`) frame sawn rafters
  only (RF-HOUSE is TJI), and a post above lands a load stud only where its centre stands on the
  lower plates (a tee lapping the post's edge is not a landing).

### W3 (P4): dormer and roof-to-roof junctions

- `haus check houses/catlin --plain --only all`: 4583 pass / 3 fail / 169 N/A → 4585 / 5 / 172.
  Roof geometry unchanged (elevation and catlin section goldens pass unblessed).
- New N/A, earned: `integrity.dormer` (no Dormer authored), `structural.roof_opening_framing`
  (no roof plane has a hole), `code.R905_2_8_2_valley_lining` (no roof meets another; envelope.py
  rejects any meeting but a Dormer). `code.R903_2_1_wall_roof_flashing` emits nothing outside a
  dormer's junctions (wall-roof lines elsewhere are `siding_roof_clearance`'s).
- New `structural.parallel_wall_support` (IRC R502.4: "Joists under parallel bearing partitions
  shall be of adequate size to support the load"; doubled joists): PASS on W-M-N2 (on W-B-N1..3)
  and W-S-SN3 (on W-M-HS3/HS4/C3/LS and BM-M-HALL); **FAIL on W-M-HS3 and W-M-HS4** — BEARING,
  y = 268" on FS-M-STAIR, whose joists run along them at y = 261.38" and 277.38": the stud band
  (267.25"–270.75") has no joist, beam or wall under it (W-B-BA-N sits at 261.4"). For the catlin
  session: a JoistReinforcement / extra joist line under them, or a beam, or a reading that says
  otherwise.
- Permit gate unchanged in verdicts; the "Asphalt shingle roofing" N/A now quotes the valley
  check's reason (the item gained R905.2.8.2 and R903.2.1).
- Kept catlin unchanged: a seam-stud top lowering in `framing/solver.py` moved five catlin end
  studs (up to 1/2") and was reverted; the bevel-cut stud at a split gable's apex is pardoned in
  `_interference_geom.bevel_cut_stud` instead.

#### W3 review fixes

- 4585 → 4586 pass (5 / 172 NE / 172 N/A unchanged). The new PASS is `code.energy_prescriptive`
  on WT-2036-T (U-0.25 vs U-0.32 required): it grades every window type the house loads, and
  the shared 16" preset set gained that 20" unit for the starter's dormer. One line reworded: `R905_2_8_2_valley_lining`'s
  N/A now rests on "no Dormer is authored" (R905.2.8.2 lines a valley; a valley exists only at
  a Dormer). An authored Dormer whose junction fails to resolve is now UNKNOWN, not N/A.
- `parallel_wall_support`: a BEARING wall with no structure layer, or a deck with no outline,
  is now UNKNOWN (catlin has neither; no catlin line moved).

### W4-A (P5): basement envelope

- `haus check houses/catlin --plain --only all`: 4586 pass / 5 fail / 172 NE / 172 N/A →
  4586 / 5 / 173 / 172 (4951 → 4952 rules). `git diff --stat houses/catlin` empty.
- One new line, justified by the code read: **`code.R316_5_11_rim_foam` UNKNOWN on
  CR-PLANT-RIM-FOAM.** IRC R316.5.11 lets rim/sill spray foam stand without the R316.4 barrier
  only at <= 3 1/4", 0.5–2.0 pcf, and FSI <= 25 / SDI <= 450 by ASTM E84. Catlin's 3" of
  generic `closed-cell-spray-foam` meets the first two; no E84 indices are on record for a
  generic row, and the check does not trace whether the plant room's ceiling covers the band.
  For the catlin session: name the product (`Material.e84_indices` / `e84_max_thickness`, as
  `ccspf-froth-pak` does from ESR-3228) or show the barrier. Not in a permit line.
- R310.1 now reads MN's "every basement" (Minn. R. 1309.0310; exempt only mechanical-only
  <= 200 sf): catlin's `code.R310_1_storey_egress` is unchanged — PASS through D-B-SUNKEN and
  LAD-SG-ESCAPE; `R310_2_3_window_well` unchanged (no below-grade escape window).
- `code.R316_4`'s walls-only listing cap (`Material.exposed_ok_walls_max`) touches no catlin
  material; Thermax keeps its unconditional CCRR-0435 waiver. New library materials and
  assemblies are carried in catlin's `ALL_MATERIALS` with no finding.

### W4-B (P6) phase 1: mechanical engine and library

- `haus check houses/catlin --plain --only all`: +3 rules (4951 → 4954 with W4-A's one); two
  new lines, both PASS, both justified by a code read. `git diff --stat houses/catlin` empty.
- **`code.MN_1346_0501_makeup_air` PASS**: column A (no combustion appliance), exhaust 135
  (dryer line) and no ducted exhaust (the Broan hood is recirculating), infiltration
  0.15 x 4,898 sf = 735 cfm, makeup −600: none (Minn. R. 1346.0501 Table 501.4.1).
- **`mep.vent_termination_clearance` PASS on DU-ERV-OA**: intake 46" over grade, >= 12"
  (Minn. R. 1322.0403 R403.5.11). No burner, so no combustion-terminal lines.
- Both checks join the MN profile's permit lines ("Vent terminal clearances", "Kitchen makeup
  air"); catlin passes both. `mep.erv_outdoor_terminals`' operable-opening measure was
  factored into `operable_openings()` with no catlin line moving.

### W4-B (P6) phase 2: review fixes and the starter's mechanicals

Against `w3/catlin_check2.txt`: 4951 → 4954 rules, 4586 → 4587 pass, 5 fail unchanged.
`git diff --stat houses/catlin` empty. The lines that changed:
- **`mep.vent_termination_clearance` PASS on DU-ERV-OA → N/A** ("no fuel-burning appliance or
  vent terminal"). The ERV intake was graded twice. `checks/mep/vent_terminals.py` dropped its
  copy, and the intake height stays `mep.erv_outdoor_terminals`'s (review item 5).
- **`code.MN_1346_0501_makeup_air` PASS** is unchanged at 0.15 x 4,898 sf. The new unfinished
  basement term (`makeup_air._unfinished_basement_sf`, Table 501.4.1 "(including unfinished
  basements)", read at revisor.mn.gov/rules/1346.0501) adds nothing to catlin, whose
  basement rooms are conditioned.
- `code.R316_5_11_rim_foam` UNKNOWN is W4-A's. It now sits on the "Thermal barrier over foam
  plastic" permit item, which is non-blocking.
- No line moves for these:
  - `operable_openings()` now records an untyped exterior opening as an unmeasured skip. It
    still passes over a blind RoughOpening (`depth`) or a sealed one (`penetration_for`), so
    catlin's AO-* openings stay out (review item 3).
  - The dual-fuel switchover (`checks/mep/dual_fuel.py`) and the orphan-backup UNKNOWN
    (`takeoff/hvac.orphan_backups`).
  - The R310.1 unresolved-mechanical-room UNKNOWN (`_common.basement_rooms_needing_escape`).
  - The coil seated on its host (`structural.equipment_support`).
  - The `code=` citations added to `mep.trap_arm_length` and `mep.footing_clearance`.
  - `nema="14-50R"` on `ED-T-RECEPTACLE-240`. Catlin does not use that type.

## W4-C (service, bracing, grading, radon, dormer envelope, header bays)

Catlin's `haus check --only all` is byte-identical to the W4 baseline (4587/5/173/173/16).
No line moves for these:
- `230.67(B) Ex.` in `NEC_230_67_service_spd` and `grounding.spd_coordination`: catlin has an
  SPD at its root, so the exception path never runs.
- `radon_fan.py`: the box's z test against its room's ceiling, and the fan space capped at
  the roof underside for a riser with no `wall_ref`. Catlin's riser exits through W-A-N2.
- `integrity.element_above_roof` skips a `VentRun` TERM leg with no `wall_ref` (through-roof
  by design). Catlin has none.
- `envelope_past_roof`: a skinned flat-topped wall whose top stands past a roof deck over a
  face is envelope (a dormer cheek). Catlin has no such wall.
- R806.3: the bays over a dormer header that meets the attic floor's ceiling joists PASS.
  Catlin has no dormer.
- `sheet_length=108"` on the library vinyl ZIP/OSB layers. Catlin does not use these walls.

## W4-C follow-ups (header filler, ridge posts, soffit takeoff, exterior backers)

Catlin's `haus check --only all` moves 4587/5/173/173/16 -> 4589/5/171/173/16.

- `code.R401_3_grading` PASS -> UNKNOWN (IRC R401.3, `checks/code/mn_residential/lot_drainage.py`).
  The check now grades the code's words, 6" of fall within the first 10', not a 5% slope:
  a spot proves its stretch of wall when it, or a spot on the same stretch (feet within
  15', facing the same way), shows 6"; a lot line within 10' admits the exception at 5%. The
  garage's west spot (1.5', 55.0') shows 3.0" at 4.5' with no 6" spot beside it and the lot
  line 13' off: on pace, but the 6" point is unspotted. Catlin needs a spot ~9' out there.

Three lines
flip UNKNOWN -> PASS in `advisory.wall_backing_present` (`checks/advisory/backing.py`): a
device on the outdoor face that stands on a derived mount block or strut
(`ResolvedModel.mount_blocks`, decision #142) is backed by it, which the check had called
"modelled nowhere":
- `ED-M-METER` on W-M-W1 (strut `MS-ED-M-METER`),
- `ED-M-HP1-DISC` on W-M-N1 (block `MB-ED-M-HP1-DISC`),
- `ED-M-HP3-DISC` on W-M-N3B (block `MB-ED-M-HP3-DISC`).

No line moves for these:
- `resolve/framing/head_filler.py`: a ripped full-depth filler over a non-flat header whose
  gap to the plate is 1/4" to 3" (no cripple fits), so a sheet joint over the header is
  backed (R602.10/R604 panel edges on framing). Catlin's two such gaps (D-G-SERVICE,
  D-A-STUDY) are flat R602.7.4 headers, left open by that exception.
- A ridge beam's bearing post with no `height` stands to the beam soffit
  (`resolve/envelope.py`), and `structural.ridge_published_span` FAILs a post short of it.
  Catlin's ridge beam bears on walls.
- Review follow-ups: `ridge_published_span` is UNKNOWN for a post with no solid; R806.3's
  dormer-header bays need the header to meet the ceiling joists in height too and take the
  attic's R806.2 verdict; 230.67(B) Ex. feeder SPD circuits must name a Type 1/2
  `spd_type_ref` (catlin's do); a radon box with no height is UNKNOWN; the through-roof TERM
  leg is found by owner uid. No catlin line moves for any of these.

## W5 (P6b routes): no catlin line moves

Catlin's check is identical to its baseline (4589 pass, 5 fail, 171 NE, 173 N/A) after:
- `resolve/floor_blocking.py`: the bearing box's centre is clamped inside the joist tips.
- `checks/mep/routing_beams.py`: `run_through_beam` measures a rectangular duct by its depth
  vertically, not its width.
- `checks/mep/linesets.py`: a dual-fuel furnace paired with an outdoor unit is served by the
  lineset that reaches the coil cased into it (`installed_in_ref`).
- `library/hvac_gas.py`: exact 3/4" water ports on the Rheem WH, and a supply-air pass-through
  port on the CAPTA coil. Both types are starter-only.

## W5 review fixes: catlin lines that moved

Catlin's tally went from 171 NE to 170 NE (4589 pass / 5 fail / 173 N/A, unchanged otherwise):
- `mep.fitting_pattern`: PR-B-SUMP-DISCH UNKNOWN -> graded (737 of 740 fittings catalogued, up
  from 734). `library/fittings.py` now catalogues 90/45 elbows for gas (ASME B16.3 malleable iron)
  and sump discharge (ASTM D2466 Sch 40 PVC socket fittings). The angles are definitional, and
  no laying length is recorded.
- `integrity.element_above_roof`: the subject count fell from 1247 to 1124 solids, because a duct
  hanger is no longer a subject. Its rod ends on the member it hangs from by construction, so
  that member is the roof's. The verdict is still PASS.

Engine changes that move no catlin line:
- `resolve/duct_terminations.py`: an Appliance body is a duct end's case, and a fan housing's
  own air collar takes no boot.
- `checks/mep/routing_terminals.py`: Appliance added to the duct terminal kinds.
- `checks/integrity/roof_clearance.py`: a point inside a dormer hole is not under the host roof.
- `resolve/mount_blocks.py`: a wall-hung DUCT_MANIFOLD hood on lap siding takes the lap block.
  Catlin's hoods are on metal walls.
- `checks/code/.../ventilation.py`: R303.3 is UNKNOWN for an exhaust terminal with no run.
- `checks/mep/sump_discharge.py`: a daylight pump with no line is UNKNOWN, and a daylight line
  that ends indoors FAILs. `SumpPump.battery_backup` is a `network_fallback` for a pit that
  has no overflow.
- `checks/mep/plumbing_concrete.py`: `sleeve_alignment` is N/A when no drain fixture stands over
  a pour slab, an earned verdict now that every fixture is walked.
- `resolve/mep_bore_geometry.py`: a rectangular riser lies along its host wall, and the short
  side is the cut.
- `resolve/stacking.py`: collinear upper walls that sit end to end over one lower wall each
  stack on it, instead of being reported as ambiguous.
- `resolve/envelope_past_roof.py`: a model with no roofs is tolerated. This W4-C regression
  broke five R303 tests that use a stub model.

## W6-C (2026-12-19): Cape basis disagreements

Catlin, compared against the W6-A baseline (`haus check --plain --only all`), changes in three lines.
`structural.header_prescriptive` on D-B-GYM and D-B-SAUNA re-reads its walls-above load
(289 → 265 and 334 plf; d/c 0.90 → 0.89 and 0.60 → 0.61), because gypsum now carries its
ASCE 7-16 Table C3.1-1a weight and a zero-thickness coating weighs nothing. Both still PASS.
It also gains `NOT_APPLICABLE structural.ridge_post`, because its ridge `RB-HOUSE` bears on walls
and not on posts. That is the row for the new `ridge_post` kind (AWC NDS 2018 §3.7.1, NDS
Table 4D). The FAIL count holds at 5, and every bracing line is unchanged.
- `checks/structural/bracing_eval.py`: Table R602.10.3(2) item 2 now measures eave-to-ridge from
  the eave plate the roof bears on (`Roof.bearing_refs`). It keeps the lower of that plate and
  the top storey's highest plate, so catlin's decision #79 datum (19.0') stands.
- Engine-wide, with no catlin line moved:
  - `girder_footing` kind;
  - `footing_size` reads a concrete footing that names no assembly;
  - the R806.2 soffit is capped by its baffle;
  - earned N/A for R312.1.3, R302.5, deck posts and footings, and lateral racking.

Red catlin test: `test_calc_package::test_draft_gate_opens_but_sealed_gate_still_requires_the_register`
fails on catlin's "Lot drainage" (W4-C, R401.3 6" in 10') and "Frame-wall interior vapour retarder"
(W1, Minn. R. 1309.0702) permit lines, both logged above.

### W6-C follow-up: reds from the test reorganization

`haus check houses/catlin --plain --only all` is byte-identical to `w6s/catlin.txt` after the
engine edits (Pyodide-safe `room_openings` boundary test, makeup-air no-exhaust scope, print3d
policy rows, hosted-add routing in the coordinator). `git diff --stat houses/catlin` empty.
- Retargeted: `test_cli_check_output::test_exit_on_error_is_the_looser_gate` no longer asserts
  catlin's `--exit-on error` gate opens. That line pinned catlin's state (now the logged
  Minn. R. 1309.0702 ERROR FAILs), not the CLI; the `red_house` fixture keeps the exit semantics.
- Still red on catlin's accepted 5 FAILs (slow, not retargeted, they pin catlin by design):
  `test_cli_check_output::test_catlin_has_no_unsuppressed_failures` and
  `::test_no_suppress_lifts_the_house_suppressions_and_writes_nothing` (`quiet["fail"] == 0`).

## Final full run (2026-12-19, HEAD after 752c799e1): red catlin tests

Every one fails only on catlin reds logged above — the Minn. R. 1309.0702 vapour-retarder FAILs on
EXT_2X6 / EXT_2X6_BOARD_BATTEN / EXT_2X6_LP_PANEL (W1), the R502.4 `parallel_wall_support` FAILs on
W-M-HS3/HS4 under FS-M-STAIR (W3), and the R401.3 lot-drainage UNKNOWN at (1.5', 55.0') (W4-C):
- `test_cli_check_output::test_catlin_has_no_unsuppressed_failures`, `::test_no_suppress_lifts_the_house_suppressions_and_writes_nothing`
- `test_calc_package::test_draft_gate_opens_but_sealed_gate_still_requires_the_register` (permit gate)
- `test_catlin_contract_m3::test_catlin_permit_checklist_opens_with_the_completed_canopy_attachments` (permit gate)
- `test_sheet_manifest::test_haus_print_writes_the_manifest_beside_the_pdf` (permit gate)
- `test_catlin_east_post_variants::test_the_variant_has_no_check_failures[cast|kdat|steel]`
- `test_court_face_variants::test_the_brick_variant_has_no_check_failures`
- `test_catlin_bath2_shower::test_center_drain_has_a_vented_sloped_connected_branch` (parallel_wall_support)

`test_header_spans::test_a_stair_ledger_is_a_strip_and_the_stack_reads_a_line_load` was re-pinned to
the D-B-GYM walls-above change logged under W6-C (D 1,098 → 1,075 plf).
