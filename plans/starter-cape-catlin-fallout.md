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
