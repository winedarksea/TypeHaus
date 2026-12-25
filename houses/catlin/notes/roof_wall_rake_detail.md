---
title: "Roof-to-Gable Rake Detail Notes"
applied_to:
  - transition: TR-CATLIN-RAKE
tags:
  - roof
  - wall
  - rake
  - air-barrier
  - insulation
source:
  - plan/assemblies.py ROOF
  - resolve/roof_image_ii.py
  - notes/metal_trim_kit.md
---

## Sheet notes

### General
- Roof: 11-7/8" TJI 230 at 24" o.c., parallel to the gable. 6:12, zero overhang.
- Bay: 5" ccSPF on deck, R-30C batt. Foam is the air and vapor barrier.
- Deck: 19/32" CDX, 40/20, oversailing the gable to the girt face.
- Butyl membrane 240 F, full field to the deck edge. 24 ga Image II, nail flange.
- Wall: 2x6, 1/2" ply, 4" ccSPF, 1/2" gap, KDAT girts, 3/4" BBD75. No WRB.

### Keyed
- [K1] Rake: stock Residential Rake 52126XX over the membrane at the deck edge.
- [K2] Rake leg stops 1" under the wall head and covers the closure.
- [K3] BBD75 slope-cut at the rake; Universal Closure 6411499 taped to it.
- [K4] Rake foot sits on the Extended Eave leg; the rake sheds onto the eave.
- [K5] Rake nailer on the raked top plate closes the cladding's raked edge.
- [K6] Wall foam tight to the deck underside: closed-cell fill. No high-expansion foam.

### Spec 07 61 00
- House rake: no gutter and no strip-in. The field membrane runs to the deck edge.
- House rake, build order: deck, membrane, eave trim, rake trim, roof pan. The rake trim laps over the eave trim, never under it.

# Notes

The house's N/S walls are gables (`RF-HOUSE` ridge runs north-south), so the
`wall_roof:EXT_2X6_BOARD_BATTEN|ROOF` cut is a rake. It used to bind `TR-CATLIN-EAVE`
and printed the eave's gutter-flange continuity, which does not exist here (C7-E7).

- Rake piece: Metal Sales Residential Rake 52126XX, 24 ga PVDF, the stock section
  (`library/trim/_image_ii.py`, resolved by `resolve/roof_image_ii.py`). Its bottom sits
  1.0" below the BBD75 wall head to hide the 3/4" Universal Closure. The 1.0" lap is a
  Catlin rule; no manual publishes one (DESIGN-LOG, "House rake is the stock 52126XX").
- BBD75 under the rake: Universal Closure 6411499 taped to the slope-cut panel, covered by
  the rake face, PBR p. 61 method (`metal_trim_kit.md`, Wall edges).
- Corner: the rake foot stands on the Extended Eave's leg and lip, and the eave runs
  through to the rake's outer face, so the rake sheds onto the eave
  (`roof_wall_eave_detail.md`).
- The cavity is closed by the deck oversail, as at the eaves (`metal_trim_kit.md`).
- Deck edge: the gable's double raked 2x6 plate carries it, and no joist stands in the wall
  (owner, 2026-12-25; `resolve/framing/roof_gable_edge.py`).
  - End bay: first joist line 24.00" less half a 2-5/16" flange less the studs' inner face at
    6.00" = 24.00 - 1.16 - 6.00 = 16.84" clear, under the field bay's 24.00 - 2.31 = 21.69".
  - Nails: RSRS-01 at 4" o.c. into the plate, as at every support (`fortified_roof_cert.md`).
    2.375" less the 19/32" deck = 1.78" into 3.00" of plate.
  - Load on the wall: half the end bay, 16.84 / 2 = 8.4", plus the plate and the deck past it.
    The end joist put the same strip on the same studs, so the wall's load does not rise.
  - Eave corner: where the eave wall runs through, the raked plates run 5-1/2" on over it to its
    outer face and stand on a 2x6 there, 243.75" to 253.15".
  - LS30 ties: stud face to the raked plate's underside, in place of the joist's flange.
- Rake nailer and its blocks: `catlin_truss_engineering.md` (gable framing).
- Roof stack, membrane and foam: as `roof_wall_eave_detail.md`, which carries the
  arithmetic and the R806.5 path.
