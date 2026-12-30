# Project map, in detail

What each file holds and the traps in it. The short list is in `../CLAUDE.md`.

## Assembly and dialect

- `plan/manifest.py`: plain-Python assembler (not editable). `plan/mep.py` is the four storey element
  lists. An editable file cannot `from plan import ...`, so the manifest composes; **no `mep_erv_*.py`
  imports `mep_erv_types.py`**.
- A house imports `typehaus.authoring`, never `typehaus.resolve`. A uid minted in `params/` comes from
  `typehaus.model.ids` (`new_uid()` pasted once, or `derived_uid`): `haus fmt` never visits it.
- `scripts/`: house report and study scripts. `notes/*.md`: construction detail notes.

## Plan files (`# haus: editable` unless said)

- `plan/storeys/{basement,main,second,attic,garage}.py`; `attic_studio.py` holds the west attic guest
  studio and `BM-S-BATH-E` with its tee node, exporting to two storeys (**a uid follows the element**). Wall
  splits it forced stay in `attic.py`, beside `RB-HOUSE.bearing_refs`.
- `closet.py` (+`_types`), `bath1_storage.py` (+`_types`; FH-S-BATH1 avoids the run), `bed_reading_corner.py`,
  `bed_desk.py` (`FURN-M-BED-DESK` is the knee ledger), `bedroom_wardrobes.py` (+`_types`; BED1/2 doors sit
  off module, accepted), `court_daybed.py` (**ropes stay on authored lines** or a hanger lands on a ledger
  Titen; `notes/court_daybed_anchor.md`).
- `params/study_gallery.py` (spiral, gallery, nook beams, guards), `params/study_landing.py` (landing and
  its three steps), `plan/study_bridge.py` (oak infill),
  `plan/lighting_attic.py`, `electrical_attic.py`.
- `plan/assemblies/` (package, ordered `ASSEMBLIES` in `catalog.py`), `site.py`, `placeables.py`,
  `fixtures.py` (instances; explicit constructors only), `electrical.py` (service, backup, 240 V/EV/spa,
  210.52 receptacles), `smart_home.py` (+`_types`; local-only, `notes/smart_home.md`).
- `plan/drywall.py`: `DRYWALL-STANDARD` (#103); the coves sit in a 5/8" shadow gap and must still face
  their washed wall (`integrity.light_run_host`).
- `plan/paint.py`: `PAINT-STANDARD` (#113), products in `products_paint.py`, `WHITE` in
  `interior_palette.py`, `notes/paint_selection.md`. `paint-wall` only mid-stack.
- `plan/ducts.py`: `DUCT-STANDARD` (#114). A new size, neck or branch pair needs a row or
  `mep.duct_terminations` is UNKNOWN (`notes/air_distribution_products.md`).
- `plan/electrical_grounding.py` (#123): Ufer (`params/foundations._ELECTRODE`; **tie and stub before the
  pour**), rods, SPDs, IBT (the PV down-lead and its SPDs are in `plan/energy_electrical.py`) (`notes/grounding_bonding.md`).

## MEP instances (`plan/mep*.py`)

`mep_sleeves`, `_drainage`, `_venting` (+`_vent_clamps`), `_supply` (+`_devices`), `_supply_plant`,
`_hvac`, `_hvac_branches`, `_registers_<storey>` (+`erv_balance`), `_electrical`, `_condensate`.

**ERV is split by cavity**: `mep_erv_l1` (system header, basement trunks, tees and branches), `_l2`
(FS-S-WEST extract trunk and branches), `_l3` (attic), `_outdoor` (hoods), `_outdoor_legs`,
`_risers`, `_types`. `DU-ERV-RISER-SUP`'s foot is one skewed leg 0.17" off the variant's `ED-B-BACKUP-ENCL`
dedicated space: **don't move it**.

## Catalogs and structures

- `plan/equipment_types.py` (not editable; heat-pump ratings tables), `plan/fixture_types.py` (the
  selected plumbing fixtures: Kohler Underscore tub, Moen filler, SEKTION vanities, lav types in
  `lav_types.py`, finishes in `bath_finish.py`; `notes/bathroom_lavatories_spec.md`,
  `bath2_tub_hardware.md`, `bath2_tub_deck_finish.md`). The 21" lav front zone is advisory.
  `typehaus/library/placeables/*.py` is the shared catalog, not editable.
- `EQ-G-HEATER`: owner-selected DR-238 (1500 W, 120 V) on GFCI `CKT-GAR-HEAT`, over the bench at the head of the
  east bay, backing `BK-G-S-HEATER`; spot heat only, the garage stays unheated (`notes/garage_infrared_heater.md`).
- `params/solar.py`: rooftop PV (R324.6.2 setback, 36" pathway at the north rake); variant only.
- **Solar and battery**: `params/energy.py` (the gate), `plan/energy.py` (composes; patches what differs),
  `energy_ess.py` (the battery's alarms), `energy_electrical.py` (gear), `energy_roughin.py` (as drawn only).
- `params/sunken_garden.py` + `_drainage.py` (court); `params/foundations.py` (footings, garage ICF);
  `params/north_entry_frame.py` (structure, publishes constants) and `params/breezeway.py` (landing,
  tiers, guards, screen). The canopy `Roof` is authored in `plan/storeys/garage.py`.
