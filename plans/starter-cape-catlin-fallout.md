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

## Flush centre beams (decision 178), 2026-12-21

`haus check houses/catlin --only all`: before 4576 pass / 0 fail / 164 not evaluable; after
4579 / 0 / 168. `haus engineering houses/catlin` is unchanged (the new `gwb-c` and `fiberglass`
densities move no record). The four new UNKNOWNs are all `structural.floor_beam_span`:

- `BM-M-HALL` (3-ply, 3.51' c-c): no published row. Derived 900 plf total, 720 live, 1,580 lb
  shear; both ends pass across the plate. Author a row.
- `BM-S-HALL` (3-ply, 8.27' c-c): no published row, and its load is not derivable: `RB-HOUSE`
  names it in `bearing_refs` and lies along it as a ridge plate, not a spanning beam.
- `BM-S-GALLERY`, `BM-S-NOOK-E`: `bearing_refs` give no two supports with a span between them.

Also open:

- **`BM-S-BATH-E` on `W-S-SN3` has no stud pack.** The beam names only `W-S-BA-E1B`; its south
  end hangs in the opening's trimmer over `W-S-SN3`. With no second support named, neither
  the pack nor `point_load_on_plate` sees that end. No `FloorSystem` names the beam either,
  only `FO-A-HALL` does, so `floor_beam_span` is silent about it.
- `W-M-C5` gains one sister stud (`stud-load-0`, y=312 1/4") under `BM-M-HALL`: +8.7 LF of 2x6
  LSL, about $23 net. `PR-M-COND-HP3` now bores 7 of that wall's members instead of 5, within
  R602.6. `catlin_elevations.json` was re-blessed for that stud alone (2 lines).

- **Catlin's HAVBÄCK 36 is graded as floor-standing** (decision #180). The library row
  (`library/placeables/havback.py`) keeps the default floor `Mount` so catlin's output does not
  move, and catlin's lavatory placements author no wall mount, so `advisory.wall_backing_present`
  never sees the wall-hung cabinets and no band is drawn behind their rails. The starter sets
  `MountKind.WALL` on its own copy and on its two placements, with bands 8"-34".
