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

No catlin line moved toward FAIL or UNKNOWN. `code.R506_2_1_slab_fill` first failed SL-B-FLOOR on
39" of native fill; that was the check's error. It laid the court's cut back under the house, where
the takeoff and `foundation_aggregate_and_backfill.md` §7b-c leave the bank standing.
`resolve/excavation._open_at` now stops the lay-back at the building outline, as `slice_hole` does.
