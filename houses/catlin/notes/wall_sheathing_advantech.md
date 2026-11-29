# Wall sheathing: CDX plywood, AdvanTech, or plain OSB + tape (2026-11-28)

Closes the `plans/TODO.md` item "Consider 1/2" advantech for walls sheathing, maybe 1/2" osb
and tape the seams". Research only: nothing in the plan changed, no `haus check` run.

**Recommendation: keep 15/32" CDX plywood.** AdvanTech wall sheathing is 4x8 only (no 4x10 on
Huber's page), so it breaks the one-sheet 4x10 wall-plus-rim layout; it has no published perm,
costs about the same or more, and its edge is wet-out resistance, which only matters if the
walls sit open for weeks before the foam. Plain OSB + tape is the weakest fit (below).

## 1. Products

| | 15/32" CDX (current) | AdvanTech 1/2" wall sheathing | Plain OSB 15/32-1/2" + tape |
|---|---|---|---|
| Rating | APA Rated Sheathing 32/16, Exposure 1 | Structural I, 32/16, Exposure 1, OSB | PS-2 OSB 32/16, Exposure 1 |
| Thicknesses | 15/32 (house also uses 19/32, 5/8) | **1/2, 5/8, 23/32 only; no 7/16** | 7/16, 15/32, 19/32 |
| Sizes | 4x8, 4x10 (special order) | **4x8 only on Huber's page**; ESR-1785 §3.0 says oversize panels "are also produced" (4x10 unconfirmed) | 4x8; 4x10 TallWall seen only in 7/16 |
| Code report | APA grade stamp, CS-WSP | ICC-ES **ESR-1785** (confirmed; reissued Dec 2024, revised Apr 2026, renews Dec 2026) | APA grade stamp |
| ESR-1785 scope | n/a | AT-Series 1/2 (32/16), 5/8 (40/20), 23/32 floor; 2015-2024 IBC/IRC; structural only | n/a |
| Actual thickness | 0.469 | 0.500 average (ESR Table 3); Huber markets "full 1/2" and 5/8"" | 0.469 |
| Nail G (NDS ch. 12) | 0.50 (Structural I plywood, engine value) | **lateral 0.44, withdrawal 0.43** (1/2"; ESR Table 4) | about 0.50 lateral (generic, not sourced here) |
| Perm | 0.30 perm-in, so 0.6 perm at 1/2" dry cup; **rises sharply when wet** | **None published** for sheathing. ESR gives only the 23/32 X-Factor (faced): >0.1, <=1 perm. A GBA commenter guessed ~1 perm | APA: 0.70 perm at 15/32-1/2" (the engine `osb` row); rises less than plywood when wet |
| Weather claim | none; swells and checks at edges | 500-day weather guarantee, resin through the thickness | the same panel class, no guarantee |
| Price per 4x8 (approx., 2026-11) | see below | **not confirmed** | **not confirmed** |

Price, all approximate and dated 2026-11-28:
- **House CDX row** (`houses/catlin/prices.toml:4975`, `cdx-plywood:0.5`): $0.80-1.40/SF material, so
  $26-45 per 4x8 and $32-56 per 4x10 (the row already carries a 4x10 special-order premium).
- **AdvanTech:** no retail page would load (Lowe's returned 403; Home Depot shows no price
  without a store). Anchors: Hamshaw Lumber planning prices in `roof_sheathing_and_membranes.md`
  §Cost have 5/8 AdvanTech at **$46.37** against 5/8 fir CDX $37.78 (+$8.59). One 2021 GBA
  poster said 1/2" AdvanTech was "around $20 cheaper than CDX" locally; treat as an outlier.
  Working guess for 1/2" 4x8: **about equal to +$10 over CDX**, unverified. Get a Hamshaw quote.
- **Plain OSB 1/2":** HomeGuide quotes $15-35 and Angi ("2026") $34-51 per 4x8 sheet; the two
  disagree, so these are not a price. OSB is normally $3-5 under plywood.

Sources:
- ESR-1785: https://www.icc-es.org/reports/pdf_files/ICC-ES/ESR-1785.pdf
- Huber product page (thicknesses, 4x8, 500 days): https://huberwood.com/advantech/sheathing
- Huber sales sheet (ESR-1785 cited for 1/2, 5/8; 54 lb per 1/2" 4x8): https://www.huberwood.com/uploads/documents/technical/AdvanTech-Sheathing-Sales-Sheet-REV-5_19-SEC.pdf
- GBA thread (perm ~1, price anecdote, one poster doubting wall rating): https://greenbuildingadvisor.com/question/advantech-or-cdx-plywood-exterior-wall-sheathing
- APA permeance note J450 (tables not retrievable): https://www.apawood.org/guides-tools-training/technical-document-library/technical-notes/water-vapor-permeance-of-wood-structural-panels-and-wood-wall-construction/
- Price comparisons: https://homeguide.com/articles/osb-vs-plywood, https://www.angi.com/articles/cost-of-osb-board.htm

## 2. The governing question: moisture

In this house the ccSPF is sprayed on the **outside** face of the sheathing (Band A, 4" off it,
crossed only by the KDAT blocks). The sheathing therefore dries **inward only**, into the
fiberglass stud cavity and past the interior finish. It cannot dry outward through the foam.

- **Pre-spray gate** (`ccspf_spec.md` §3, ~line 95): spray only on a dry day, 60-80 F, sheathing
  **< 16% MC on a pin meter**, bay by bay. A wet panel is sealed in at whatever MC it had.
- **Wet-out and edge swell:** the walls stand open through the build. CDX plywood swells at
  panel edges and can check on its face, but it dries back; its perm rises when wet, so it
  keeps drying inward after the foam. OSB takes up water more slowly (AdvanTech more slowly
  still, hence the 500-day claim) but once wet it dries more slowly and its perm barely rises.
  So AdvanTech helps with how often the pin meter fails, and does nothing after the foam.
- **2026-11-04 rationale** (`wall_bracing_layout.md` §4, lines 162-165): CDX over Structural I
  because CS-WSP only asks for a wood structural panel; "OSB is not the fallback: the sheathing
  must dry below 16% before the ccSPF and can then dry only inward, and plywood dries faster
  and swells less." AdvanTech narrows the wet-out gap but not the drying-direction gap, and
  ESR-1785 supports no inward-drying perm number to put in the Glaser walk.
- **Plain OSB + tape:** the tape would be redundant (the foam is the air and water plane, the
  garage ZIP exception exists because it has no foam) and OSB loses on both counts above.
- **If the walls will sit open for months:** AdvanTech is the better sheet for that exposure.
  Otherwise, the cheaper fix is scheduling: spray promptly, pin-meter every bay.
- Not verified: no source found for how AdvanTech or CDX behave under bonded ccSPF in a cold
  climate. A swap for drying reasons would be a judgement, not a cited fact.

## 3. Model consequences (PREDICTED from reading code, not measured)

Where the sheathing is defined (all `material_ref="cdx-plywood", thickness=inch(0.5)`):
- `houses/catlin/plan/assemblies/envelope_walls.py:88` `EXT_2X6` (`sheet_length=inch(120.0)`,
  the 4x10; `board_batten.py` and `lp_panel.py` copy this assembly, so they follow).
- `envelope_walls.py:323` `EXT_2X6_SWINBURNE` (kept in step; no `sheet_length`).
- `houses/catlin/plan/assemblies/interior_wet.py:139` `PLANT_EXT_2X6_HUMID` (4x10).
- `houses/catlin/plan/assemblies/walkout.py:63` `_GARDEN_FRAMED_OUTBOARD` (4x10).
- Not walls: `envelope_roofs.py:123` roof deck; garage and `W-BW-SCREEN` stay 7/16" ZIP.

What a swap touches:
- **Thickness: no shift.** The model already carries 0.500", and AdvanTech's 1/2" averages 0.500.
  Cladding plane, door extensions, `params/cladding.py`, `sheathing-ext` alignments and
  `girt_fastening` through-depth (`sheathing_in` at `girt_fastening.py:137`) are unchanged.
  Only a 7/16" or 5/8" choice would shift them (and AdvanTech has no 7/16").
- **4x10 is the real change.** AdvanTech at 4x8 means `sheet_length=inch(96.0)` or a quoted
  4x10 special order. At 4x8 the one-sheet lap over the rim (`wall_bracing_layout.md` §4) is
  gone: new horizontal joints, `structural.sheathing_edge_support` and `bracing_eval` item 8
  (horizontal blocking, now x2.00) will react, and `sheet_goods` sheet counts change. Assume
  this is where any new `haus check` findings come from.
- **Material tag.** Needs a new `advantech-sheathing` Material (Structural I OSB, `perm_rating`
  or `vapor_permeance_perms` authored from the APA OSB row since Huber publishes none,
  `specific_gravity` 0.44 lateral) in `packages/engine/src/typehaus/library/materials/sheathing.py`
  (and its `__init__.py` list near line 124), or house-local in
  `houses/catlin/plan/assemblies/materials.py` (comment at line 211 describes the CDX).
  Plain OSB needs none: the engine `osb` row exists (0.4 perm-in, so 0.8 perm at 1/2").
- **Engine name lists** (a new tag must join them or it is silently unrated):
  `packages/engine/src/typehaus/resolve/braced_walls.py:54` `_WSP_MATERIALS` (already has
  `osb`; a missing tag turns every wall "not rated" for R602.10.4) and
  `takeoff/sheet_rips.py:73` `SHEET_RIP_MATERIALS` (already has `osb`).
- **Glaser/condensation:** `building_science.condensation` reads the sheathing perm; CDX 0.6 to
  AdvanTech (authored, since unpublished) changes the walk slightly; with the foam outboard it
  was already a sealed stack, so expect small deltas, not a flip.
- **Nailing:** `WALL_SHEATHING_NAILING` (`plan/framing_standards.py:14`, 8d common 6"/12")
  is rated for OSB as well as plywood; the sheet-count basis line in
  `test_fastening_schedules.py:38` names `cdx-plywood: 78 per 4x10 sheet`.
- **Prices:** new `"advantech-sheathing:0.5"` row in `houses/catlin/prices.toml` beside
  line 4975; `[sheet_goods]` row near line 745 for rips.
- **Tests naming cdx-plywood** that would need edits on a swap: `test_sheet_length.py:113,122`,
  `test_fastening_schedules.py:38`, `test_sheet_rips.py`, `test_detail_legibility.py`, and the
  section goldens under `packages/engine/tests/fixtures/section_goldens/catlin/`
  (EXT_2X6_BOARD_BATTEN details, `slice_SL-D-EAVE-RIB.json`; selective bless only).
- Docs/comments to update on a swap: `envelope_walls.py` layer comments (lines 84-87),
  `houses/catlin/CLAUDE.md` lines ~542-545, `wall_bracing_layout.md` §4 grade bullet.

**Measured `haus check` delta: not run yet** (deferred by the owner). Everything in this
section is a code-reading prediction.

## 4. What would change my mind

- A written Huber/yard confirmation of **4x10 (or 4x9) AdvanTech 1/2"** at a known price.
- A published AdvanTech wall-sheathing perm, or a wet-cup number, for the Glaser walk.
- Walls that must stand exposed past about 4 weeks before spray (then AdvanTech 1/2" in 4x8
  with horizontal blocking is the sensible trade).
