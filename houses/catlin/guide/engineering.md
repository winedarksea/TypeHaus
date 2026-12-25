# Engineering in this house

The workflow (register, seals, calcs, handoff, the two gates) is in the root `CLAUDE.md` and
`docs/subsystems/engineering.md`. This file holds only what is particular to Catlin. Run
`haus engineering houses/catlin` for the live item list.

## State of the register

- **`notes/` is the oracle set** and `notes/README.md` is its index. Detail notes named by a
  `Transition.notes=` are *drawing content*, pinned by `test_section_goldens.py`: do not edit them
  as documentation. `notes/TEMPLATE.md` is the shape of a new calculation note.
- **No `engineering.toml` exists**, so every item reads `unsealed` and `--sealed` refuses.
- **Deferred to a designer of record:** the two trussed roofs' component designs (`rafter/*`);
  variant `court-face-brick` adds the brick veneer's anchors (`veneer_anchor/W-B-BRICK`).
  `out/calcs/03-open-items.md` names who owns each.
- **`RF-BW-CANOPY`'s trusses are quoted against the drift case, not the ground snow**, and so are the
  two southernmost garage trusses. S-001 prints the number; `preferences.toml [structural]
  roof_beam_snow_psf` holds it, and `roof_beam_drift_width_ft = 9.8` lets
  `structural.truss_reactions` derive `truss-000`/`-001` and refuse a ground-snow-only row
  (`notes/north_entry_piers.md` §3a). The uplift chain below a truss heel is graded on
  `Roof.published_reactions` once the fabricator's schedule is in (`structural.truss_reactions`).

## Constraints that must stay true

- **The two canopy columns (`PT-BW-RNE`, `PT-BW-RE`) bear on one plane at -10'-2"**, both pads
  bottom at -11'-2". Move them together: the frame shear splits by `3EI/h³` over the full shaft, so
  deepening one sheds load onto the other (`notes/entry_column_base_fixity.md` §6a).
  Dig and cast these pads first (they are below `FT-B-N1`..`-N4` and the `PD-BW-RNE` stone strip).
  The garage-side pads name no `cast_with`: the footings beside them are crushed stone.
- **The canopy's lateral system needs** blocking at every deck panel edge, a continuous chord at each
  end and a collector at each header (`AN-BW-ROOF`). Deck span-to-depth is at SDPWS Table 4.2.4's
  4.00 blocked limit, no margin; unblocked the limit is 3.0 and it FAILs.
- **The base rotation record rests on presumed soil** (`SubgradeModulus(provenance="presumed")`,
  `plan/site.py`); the submerged loose row would condemn both columns. A soils report closes it.
- **The landing is tied on two joints** (`params/landing_tie.py`, `deck_tie/FS-BW-FLOOR`):
  one `MSTA49Z` strap from the screen's top plate into `W-G-W`; a `DTT2Z` pair on a 1/2" HDG rod and
  an `HL43HDG` per face of `BM-BW-FE`. All parts wet-rated. `notes/north_entry_piers.md` §10p.
- **Prescriptive by a published row, so not engineered:** `D-G-OVERHEAD`'s header (TJ-9000,
  `notes/garage_door_header.md`) and `RF-HOUSE`'s I-joist rafters (TJ-4000,
  `notes/roof_rafter_span_read.md`). The published 35 psf rafter span is 18'-4", not 19'-3";
  interpolating is not allowed.
- **The three balcony glulams are engineered** (`glulam_beam/BM-SG-BL{W,C,E}`): the deck-guide row
  is dry-use and these stand in weather. Oracle `notes/balcony_moment_columns.md` §5.
- **The exposed wall panel is a manufacturer read** (`structural.cladding_wind`), with
  `structural.cladding_fastener` as the advisory (`notes/board_batten_girt_span.md` §8).

## The analytical model

The ten lateral-system columns are **fixed** and every other base **pinned**: a claim the engine
states (`notes/analytical_model_basis.md`). The retaining set, girt screw, trussed roofs and uplift
path are named gaps. PyNite finds the rear balcony column takes about 10% more than the sheet's
equal split, and the record's wind lever is the authored post height, 1% longer than the built one.
Both are findings, not errors (`tests/test_analytical_oracle.py`).
