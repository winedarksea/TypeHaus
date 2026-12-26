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
- No joist in the gable. Deck nails RSRS-01 at 4" into the raked plate.
- SP6 over both raked plates at each stud. Foam the eave-corner pocket before sheathing.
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
  - Nail uplift: NDS 2018 eq. 12.2-5 (AWC STD120 slides 45, 46, 51), 1800 x 0.42^2 x 0.113 =
    35.9 lb/in. The ring is the last 1.5" of the nail; 1.22" of it is in the upper plate.
    35.9 x 1.22 x C_D 1.6 = 70 lb, 210 plf at 4". Head pull-through (12.2-6a) at the table's
    smallest head, 0.234", and the CDX deck's SG 0.42: 84 lb, so withdrawal governs.
  - Stud ties: SP6 at each stud, 355 lb in SPF/HF loaded on one side (C-C-2026 p.304). It wraps
    both raked plates, so their face nails are not in the uplift path. Simpson's page does not
    address a sloped plate; this rake is 6:12. The LS30s are the lateral tie only.
  - Uplift on the strip: IRC Table R301.2(2), roof over 7 to 27 degrees, zone 3, 10 sq ft, 115
    mph: 33 psf ASD, x 1.05 in Table R301.2(3) (Exposure B, 35 ft row) = 34.6 psf. x 1.76' =
    61 plf against 210. The widest stud bay shares 2.03': 124 lb against 355. No dead load is
    taken off.
  - Load on the wall: half the end bay 8.42" + 6.00" to the axis + 6.75" of deck past it =
    21.17", 1.76'. At 0.7 x 50 + 15 = 50 psf: 88 plf, all of it on the wall.
  - IRC R202 (2018, not amended by MN 1309.0202) calls a wall load-bearing if it supports any
    vertical load besides its own weight, with no lower limit, so these six gables and the 13
    second- and main-floor walls under them are BEARING (owner, 2026-12-26). Each stands on a
    bearing wall or the foundation, which is R502.4's answer: no joist is doubled. The gable
    window headers are 2-2x6 on edge: 88 plf over 30.5" is 71 lb-ft, 56 psi on 15.1 in3. Table
    R602.7(1)'s narrowest roof row covers them. The walls below: `header_spans_r602_7.md` §6.
  - Eave corner: where the eave wall runs through, the raked plates run 5-1/2" on over it to its
    outer face and stand on a 2x6 there, 243.75" to 253.15". The pocket between that stud and
    the gable's end stud, about 4 x 5-1/2 x 9", is outside the roof bay: foam it before the deck.
  - LS30 ties: stud face to the raked plate's underside, in place of the joist's flange.
- Rake nailer and its blocks: `catlin_truss_engineering.md` (gable framing).
- Roof stack, membrane and foam: as `roof_wall_eave_detail.md`, which carries the
  arithmetic and the R806.5 path.
