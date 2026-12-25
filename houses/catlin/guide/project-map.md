# Project map, in detail

What each file holds and the traps in it. The short list is in `../CLAUDE.md`.

- `plan/manifest.py` — plain-Python assembler (NOT editable); wires modules + params.
- `plan/storeys/{basement,main,second,attic,garage}.py` — `# haus: editable` elements.
- `plan/storeys/attic_studio.py` — `# haus: editable`, holds the west attic's
  guest studio: every new node, wall and door, `FO-A-HALL`, the three Rooms (including
  `RM-A-STUDIO`, which is `RM-A-WEST-UNFIN` moved here whole — **a uid follows the element,
  not the file**), `AL-A-STUDIO`, and the second-storey beam `BM-S-BATH-E` with its tee node.
  It feeds **two** storeys from one file, exporting `ATTIC_ELEMENTS` and `SECOND_ELEMENTS` —
  the `plan/mep_erv_*.py` precedent. **What deliberately stayed in `attic.py`:** every WALL SPLIT the change
  forced — `W-A-C2`/`W-A-C2M`/`W-A-C2B`, `W-A-N2`/`W-A-N2B`, `W-A-W1`/`W-A-W1B` — so nobody
  reading a line has to look in two files for a segment of it, and `RB-HOUSE.bearing_refs`
  sits beside the walls it names.
- `plan/closet.py` — `# haus: editable`, everything in RM-M-CLOSET (three PAX frames, the
  SuperSlide wire corner, pegs, mirror, cans, switch, PAX strips); types and products in
  `plan/closet_types.py`.
- `plan/bath1_storage.py` — `# haus: editable`, three 24x24x90 SEKTION frames in RM-S-BATH1;
  types/products in `plan/bath1_storage_types.py`. Toilet centres under WIN-S-BATH-W at
  y=376"; west/centre lower 30" are open shelves, with a drawer above; east has three
  drawers. Upper VOXTORP doors match the
  kitchen. Installed height 94 1/2", depth 24 7/8" including fronts. Rail backing spans
  W-S-BD-N / -N1B. FH-S-BATH1 avoids the run, preserving its 338 W cable and about 611 Btu/h output.
- `params/study_gallery.py` — Study 2 open to the roof (2026-12-21): the spiral `ST-S2A`, the gallery
  and nook beams, their hangers, the guards. `plan/study_bridge.py` holds the landing curb,
  `plan/lighting_attic.py` / `electrical_attic.py` the lights and the hoist's outlet.
- `plan/bed_reading_corner.py` — `# haus: editable`, RM-M-BED's STRANDMON reading chair by the
  west wall (the SEKTION window seat was retired 2026-10-21). Types in `_types.py`.
- `plan/bed_desk.py` — `# haus: editable`, RM-M-BED's SE-corner desk: two 15" SEKTION/AXSTAD
  three-drawer bases on the floor (FÖRBÄTTRA cover on the north end) and a 3/4" ledger across
  the 31" knee, under one 61 1/2" x 24 7/8" (`CT-M-BED-DESK`, `walnut-counter`, 31" finished). `FURN-M-BED-DESK` is the ledger: it
  carries the chair zone and keeps the slab's hosts one run. Types in `_types.py`.
- `plan/bedroom_wardrobes.py` — `# haus: editable`, BED1-3's PAX wardrobes; types and products
  in `plan/bedroom_wardrobe_types.py`. BED1/2's doors sit 2 1/2" off module for them (accepted).
  BED1/2 each have an open 19 5/8" six-shelf frame at both ends of the L (2026-10-03).
  The east frames end at x 27'-4 3/8", with south-wall rail backing; RC4 outlets are at
  x 28'-0" (the ERV floor returns there went 2026-11-20). Heat-pump supplies stay in place. BED1's bed
  moves 1/64" east to keep its foot gap above the 18" recommendation.
- `plan/court_daybed.py` — `# haus: editable`, the court's 4-rope hanging daybed under
  FS-SG-PORCH and its four `SuspensionAnchor`s, which derive lines 003 and 006 as 3-ply 2x12
  KDAT (wet) on LUS210-3Z hangers. The ropes must stay ON authored lines: a moved line lands
  its hanger on a ledger Titen HD. Hand pass and the open ledger question:
  `notes/court_daybed_anchor.md`.
- `plan/lighting_attic.py`, `plan/electrical_attic.py` — `# haus: editable`, split off the
  main lighting and electrical files. Split
  by STOREY, which is how `plan/manifest.py` already consumes both. An editable file cannot
  `from plan import ...`, so the manifest composes; nothing imports across.
- `plan/assemblies/` (a package: materials, mixes, envelope_*, foundation, footings, site*, interior*, and `catalog.py` holding the ordered `ASSEMBLIES`), `plan/site.py`, `plan/placeables.py` — editable assemblies/site/placeables.
- A house imports `typehaus.authoring`, never `typehaus.resolve` (lint). A uid minted in `params/` comes
  from `typehaus.model.ids` (`new_uid()` pasted once, or `derived_uid`), since `haus fmt` never visits it.
- `scripts/` holds the house's own report and study scripts.
- `params/sunken_garden.py` + `params/sunken_garden_drainage.py` — the court. The drainage file holds the field lateral, `AD-SG-COURT`, the overflow leg,
  its sleeve and beam pipe, built on names `sunken_garden.py` publishes (`COURT_TOP`,
  `FIELD_*`, `ARCH_*`, `SOAKAWAY_TOP`). The beds and their soakaway course stay with the
  footings they sit under.
- `plan/mep*.py` — MEP *instances*, split by system:
  `mep_sleeves` (cast penetrations), `mep_drainage`, `mep_venting` (+ `mep_vent_clamps`), `mep_supply` +
  `mep_supply_devices`, `mep_supply_plant`, `mep_hvac` (System 1's conditioned-air chase,
  equipment, terminal types), `mep_hvac_branches` (its three bedroom branches), `mep_registers_<storey>` (+ `erv_balance`, the ERV split),
  `mep_electrical` (symbols), and the ERV in six files (below). They are
  `# haus: editable`. `plan/mep.py` itself is now only the four storey
  element lists the manifest consumes — NOT editable, because an aggregator needs
  `from plan import ...` and the dialect forbids it. **No `mep_erv_*.py` file can import
  `mep_erv_types.py`** for that same reason; the aggregator imports both and hands both to
  `Library(...)`.
- **The ERV is split by CAVITY, not by system** (2026-09-19), so the three level campaigns
  edit disjoint files: `mep_erv_l1` (the system header — the machine, the home-run
  argument, the routing declarations — plus the basement plenums and their six radials),
  `mep_erv_l2` (the two RM-M-MECH plenums, the thirteen FS-S-WEST radials), `mep_erv_l3`
  (the attic plenum, `EQ-S-ERV-MIX` and the FS-ATTIC radials), `mep_erv_outdoor` (the west-wall
  intake and north-wall discharge hoods and their wall penetrations), `mep_erv_outdoor_legs`
  (`DUCTS_ERV_OUTDOOR_LEGS`: `DU-ERV-OA`/`-EA`) and `mep_erv_risers` (`DUCTS_ERV_RISERS`: the
  two chase risers and the level-2 feeds; `EQ-M-ERV-MAN-SUP` is fed from below through
  `FO-M-ERV-SUP-FEED`, note §10.25). `DU-ERV-RISER-SUP`'s foot is one skewed leg 0.17" off
  `ED-B-BACKUP-ENCL`'s dedicated space and ~0.1" off `CD-B-ATTIC-RISER`: don't move it.
  `mep_erv_types` is the catalog. The split was byte-neutral: every element in
  `out/model.json` is unchanged, and only `contentHash` — which hashes the plan SOURCE —
  moved.
- `plan/electrical_grounding.py` — `# haus: editable` grounding (decision #123): the Ufer (`params/foundations._ELECTRODE`, #4 HDG in FT-B-W1 into W2; **tie and stub before the pour**), two rods at the meter-main (the root, jumpered), the PV down-lead, SPDs, the IBT and the garage's one rod (resistance to be measured; no lightning terminals or counterpoise since 2026-11-28). Parts in `plan/grounding_types.py`; basis, oracle and the rejected resistor/Faraday ideas in `notes/grounding_bonding.md`.
- `plan/smart_home.py` — `# haus: editable` doorbell, cameras, opener, EVSE, HP1 stat, alarm
  relays; types in `plan/smart_home_types.py`. Local-only HA register:
  `notes/smart_home.md`.
- `plan/drywall.py` — `# haus: editable` `DRYWALL-STANDARD` (decision #103) with its bead
  products. The four gypsum-hosted coves sit in a 5/8" shadow gap (Trim-Tex AS6010 Z bead,
  owner 2026-10-30): the board stops short of the washed wall and the resolver centres each
  leg on the reveal if it is within 4" of a gypsum face (`integrity.light_run_host`). Move a
  cove and its `emission_side` must still face that wall. Beads bill in `[drywall_trims]`.
- `plan/paint.py` — `# haus: editable` `PAINT-STANDARD` (decision #113): PT-1 walls, PT-2
  ceilings, PT-3 baths and laundry, PT-4 trim and doors; systems and BM/SW/Home Depot products
  in `plan/products_paint.py`, the one white (`WHITE`) in `plan/interior_palette.py`, basis in
  `notes/paint_selection.md`. Author `paint-wall` only where a coat sits mid-stack.
- `plan/ducts.py` — `# haus: editable` `DUCT-STANDARD` (decision #114) and its duct parts:
  1/2" w.g., round 30 ga, Versa-Grip 181 (by the gallon, 30 mil) + Nashua 324A, die-stamped elbows, Imperial spin
  collars with dampers on the plenums, saddle taps, boots by (duct, neck), 1" x 22 ga straps
  on SMACNA spacing (a strap saddle to the deck where nothing above can hang one, #121), the Broan and air-handler port kits. A new duct size, neck or branch pair
  needs a row here or `mep.duct_terminations` goes UNKNOWN. Basis: `notes/air_distribution_
  products.md` "DuctStandard". All four Broan ports are exact (2026-11-11), so the kit derives on
  each: 6-to-8 increaser (GV0772, 7" stand-in length) + 12" flex BENT at R = 1D on OA/EA (§10.28), 12" flex bent at
  R = 1D on SUP/RET.
- `plan/fixtures.py` — `# haus: editable` plumbing-fixture *instances* (so UI drags
  round-trip). Only explicit constructors in any of these — no functions/generators.
- `plan/electrical.py` — `# haus: editable` electrical service upgrade: meter, backup
  enclosure, 240V/EV/spa devices, conduit trunks, NEC 210.52 fill receptacles.
- `plan/equipment_types.py` — the equipment *catalog* (sauna heater, the three Gree
  heat-pump systems and their ratings tables, the garage heater). **NOT editable**, in the
  `plan/fixture_types.py` idiom: a type definition is never written back by a UI drag, and
  the heat-pump ratings tables need nesting and a wrapped `source=` that the editable
  dialect forbids.
- **Garage radiant heater** (`EQ-G-HEATER`): owner-selected $110 DR-238, 1500 W / 120 V,
  black carbon bar, 34.6x14x8in installed envelope, bottom 96in AFF. Factory cord plugs
  into `ED-G-HEATER-RC` on dedicated GFCI `CKT-GAR-HEAT`. `BK-G-W-HEATER` is one 22.5in
  SPF 2x6, 97.25..102.75in AFF, behind the four manual-dimensioned mounting holes.
  The garage is insulated but stays unheated space: spot heat only (question for the official).
  `advisory.wall_fixing_support` grades each hole. See `notes/garage_infrared_heater.md`.
- `params/solar.py` — rooftop PV array (18 × 410 W bifacial, portrait, one row per plane at the R324.6.2
  18" hull setback, 36" pathway at the north rake; computed max fit).
- `typehaus/library/placeables/*.py` (inside the engine, not this directory) — the shared FixtureType/
  ApplianceType/FurnitureType *catalog*, wired in by `plan/manifest.py`. NOT editable: it
  uses `frozenset(...)`, which the dialect forbids. Type libraries stay non-editable;
  movable instances that reference them live in the editable modules above. **`plan/
  fixture_types.py` holds the selected plumbing fixtures** — `FX-KOHLER-UNDERSCORE-6032`
  (the K-1130-W1 60x32 drop-in since 2026-10-22: deck face on the shower glass line, 2x3
  knee walls at 24" o.c. under one plate, a 20x15 heater-end leaf `FURN-M-BATH2-TUBDK-AP-N`
  with the Bask outlet on HS1 behind the head; both service leaves are flush 12 mm
  Corian, 20x15 head / 14x14 foot, 1/8" perimeter reveals, concealed retainers and
  suction-cup removal pending fabricator detail, `notes/bath2_tub_hardware.md`), `FX-MOEN-ALIGN-ROMAN` (its deck filler, `FX-M-BATH2-FILLER` on the foot
  ledge, pardoned against the rim by `host_fixture_ref`; the deck narrowed to 2x3 knee walls
  the rim laps, 2026-10-21; centered Align filler and twin chrome bars, 2026-10-22,
  documented in `notes/bath2_tub_hardware.md`; one-piece Corian deck, faces and splash,
  2026-10-22, `notes/bath2_tub_deck_finish.md`) and `FX-VANITY-48-SEKTION`
  (RM-M-BATH2's floating SEKTION vanity under a Corian or equal top, `plan/bath2_vanity_types.py`), plus
  the selected lavatory assemblies in `plan/lav_types.py`: HAVBÄCK 36 / ORRSJÖN 37
  in the kids bath, two SEKTION 30 halves below one 61 in. Corian top in
  RM-S-VANITY, Chulton 30 in the suite, and SEKTION 24 / Corian in the attic guest bath and the basement bath.
  SUNNERSTA's own bar sink has its own type. Each declares basin, faucet and trap identity
  through its primary Product and role-tagged parts, and drain/hot/cold connection ports.
  `plan/bath_finish.py` selects chrome or brushed nickel Genta LX with `finish.bath_theme`;
  utility Indy faucets stay stainless and the powder room keeps B.2 chrome.
  Kohler's white Chulton drawing states one faucet hole, so it also takes 6702.
  **Selected 2026-10-24.** Setout, remaining product uncertainties, backing and plumbing:
  `notes/bathroom_lavatories_spec.md`. The 21 in. lavatory front zone is advisory;
  water-closet envelopes remain governed by Minnesota's adopted UPC.

- `params/sunken_garden.py` — the freestanding arched porch/garden structure (math OK here).
- `params/foundations.py` — house footings, garage ICF stem + slab.
- `params/north_entry_frame.py` — the north entry STRUCTURE: geometry constants, the beam
  factory, the seven beams, six piers and their footings, the four KDAT roof columns and the
  two interior posts. Publishes every constant `breezeway.py` and `plan/views.py` read, so
  the two cannot drift.
- `params/breezeway.py` — what sits on that: the landing, the four cast tiers (one placement), the
  guards, the slat screen, the seat/cap/truss-tie connectors and the annotations. The canopy `Roof` itself is authored in
  `plan/storeys/garage.py`, because a roof belongs to a storey.
- `notes/*.md` — construction detail notes migrated from the original repo.

