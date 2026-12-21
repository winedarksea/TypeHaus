# Starter: catlin fallout

Engine fixes from starter runs that move catlin (`houses/catlin/` is not edited in those runs).
Each entry: the check or test, before → after, the fix that caused it. A later catlin session
works this list and deletes what it closes.

## Two-storey starter (decisions 167–169), 2026-12-19

`haus check houses/catlin --only all`: before 4589 pass / 5 fail / 170 not evaluable; after
4599 pass / 0 fail / 166 not evaluable. **No catlin line moved toward FAIL or UNKNOWN.** The
resolved lines (EXT_2X6 1309.0702 via R702.7.1, W-M-HS3/HS4 plies, rim foam, R401.3) came with
catlin plan edits another session committed (00ab132da), not from this run. Engine changes in this run that could
reach catlin, and what they did there:

- `checks/building_science/glaser.py`: the Glaser stack stops at a trussed roof's insulated
  layer (the vented attic above is outdoors). Catlin's garage truss roof: condensation
  unchanged.
- `resolve/sheet_layout*.py` `through_foam()` (ZIP-R backed through its foam): unchanged.
- `resolve/rafter_seat.seat_run_m`: unchanged for catlin's ≤ 6:12 roofs.
- `checks/code/mn_residential/attic.py` + `attic_trussed.py`: R807.1 for a trussed attic over
  the top storey; catlin's line unchanged (`ST-S2A`). (The garage gap closed in #173: every
  storey's truss attic is graded, and catlin's garage takes `AA-GARAGE`.)

## Garage follow-ups (decision 174), 2026-12-20

Before this change 0 fail; after 4601 pass / **1 fail** / 166 not evaluable.

- `code.R506_2_1_slab_fill` (new check): SL-B-FLOOR stands on up to 39" of EX-HOUSE's native
  backfill, over 8" deep across 94 sf. Two strips along the south wall (x 1.5'-15' and
  20'-34', y 1.8'-5'), where the court wings' deeper dig lays back north under the slab. The
  house's south footings stand over the same cut and are skipped by `structural.footing_bearing`
  because EX-HOUSE hosts their beds. Close it with a stone `BackfillZone` there, or model the cut
  shored at the house line if that is how it is dug.
- Red with it until it closes: `test_cli_check_output.py::test_catlin_has_no_unsuppressed_failures`
  and `::test_no_suppress_lifts_the_house_suppressions_and_writes_nothing`, and `scripts/verify.sh`'s
  catlin check.
