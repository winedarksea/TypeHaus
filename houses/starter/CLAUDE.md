# Type:Haus starter house — agent guide

This directory **is the state**: the house is defined by the editable plan source under
`plan/`. Edit that source; never edit `out/` (generated). Read `brief.md` (intent) **and**
`preferences.toml` (targets) before proposing any design.

## Project map
- `plan/manifest.py` — plain-Python assembler (NOT editable); wires the modules into `PLAN`.
- `plan/storeys/*.py` — `# haus: editable` element files (Nodes, Walls, Openings, Rooms, Floor).
- `plan/assemblies.py`, `plan/site.py` — editable library + site.
- `brief.md` / `preferences.toml` — intent / machine-read thresholds.
- `out/` — generated (model.json, IFC, sheets, render snapshots). **Never hand-edit.**

## Editable-dialect rules (the grammar the linter enforces)
- Only imports from `typehaus.*` / `library.*`, named constants, and **constructor calls
  with keyword args**. No loops, conditionals, math, f-strings, or comprehensions — move
  parametric logic into `params/*.py`.
- Every element carries a `uid=` (immutable identity) and a `tag=` (human name). If you add
  an element without a uid, run `haus fmt` to mint one. Never change an existing `uid`.
- All dimensions go through quantity constructors (`ft(12, 6)`, `inch(5.5)`) — never bare
  floats.

## The loop: edit → build → check → *look* → fix
```
haus build .            # -> out/model.json (+ IFC when ifcopenshell present)
haus check .            # integrity / code / structural findings
haus render --view plan # -> out/render/plan_*.png  — LOOK at what you made
haus ls --summary       # compact whole-plan digest to re-orient a fresh session
```
After any spatial edit, **render and look** — spatial judgment ("the hallway is awkward")
joins the text findings. After assembly edits, `haus explain <ASM> --card`.

## Held to a clean report

`haus check .` exits 0: no FAIL. `haus check . --no-suppress` shows exactly one,
`code.site_parcel_is_surveyed`. It is suppressed in `preferences.toml` because the template
ships a placeholder parcel; a house made from it replaces the ring with its certified survey
and deletes that line. Suppress nothing else. A new red is a real finding: fix the plan or the
check, never silence it.

- **Transitions.** The manifest imports `library/transitions/generic.py`'s
  `GENERIC_TRANSITIONS`, an opt-in catalog that catlin does not use. It declares every
  junction between the library assemblies here: the rim band, the openings, the wall to the
  foundation, the wall to the roof, and the dormer cheek and apron. It stars the ones a permit
  set details. A house that changes assemblies authors its own rows for the new junctions.
- **Electrical** is the smallest honest set:
  - one basement panel and the NEC 210.11 circuits;
  - a light and a switch in each room 210.70 names, with three-way stair lights (R303.7);
  - NEC 210.52 receptacles;
  - ED-RADON-FAN-JB in the attic (Minn. R. 1303.2402 subp. 6).
- **Hand-worked numbers** are in `notes/cape_basis.md`: stairs, R305 areas, the ridge load
  path, valleys, venting, the CFA, makeup air, terminations, DFU and bracing. Re-work a
  section there when you change what it reads.

## P6 mechanicals: placed and routed

`plan/mep_equipment.py` holds the dual-fuel furnace with its coil, the side-return box, the water
heater, the ERV, the heat pump on its pad and the vent terminals; `plan/placeables.py` the
fixtures, appliances and Bath 2's fan; `plan/mep_types.py` their types. Routes: `plan/plumbing.py`
(DWV), `plan/supply.py` (water), `plan/gas.py`, `plan/ducts.py` (furnace supply/return, ERV legs,
the one `DuctStandard`) and `plan/lineset.py`. Every supply branch is 3 1/4 x 10; Bed 2 and Bed 3
rise as stacks in framed chases. The ERV's fresh air lands in `EQ-B-RET-BOX`, never on the return
duct itself (decision #125). The intake leaves through the linen closet's north wall so its hood
clears 36" over grade. Every outdoor duct end lands in a wall hood (`plan/exhaust.py`) on a
derived lap block. Bath 1 exhausts through an ERV floor grille, since no rim-band hood under the
dormer windows clears IMC 501.3.1's 3 ft. Bath 2's fan blows out the dormer gable, and the range
hood goes up into FS-UPPER and out the rim. The sump pumps out through the rim (`PR-B-SUMP-DIS`),
with a battery-backup pump as its fallback. Open UNKNOWNs a template keeps: no per-register
`design_cfm` (no Manual J/D), schematic lineset port stations, no basement floor drain or washer
standpipe (UNKNOWN is attention, not a red).

## Vinyl trims itself from the siding's kit

The wall is `HOUSE_WALL_2X6_ZIP_VINYL` (decision #163): kraft-faced R-20 batts (the Class II
retarder Minn. R. 1309.0702 wants named on the drawings), taped ZIP, vinyl nailed straight
to it. The `vinyl-lap-siding` Material carries `VINYL_SIDING_KIT`, so the J at every jamb and
head, the undersill trim, starter strip, corner posts and roof-line J are derived; windows
take no casing. Nothing in `plan/` names them: change the siding and the trim follows. A
device on the siding stands on the `PenetrationStandard`'s `lap_mount_block`.

## Command crib
`haus new <dir>` · `haus serve` (UI + PATCH/undo) · `haus build` · `haus check` ·
`haus render` · `haus print` (DXF/PDF) · `haus diff <ext.ifc>` · `haus fmt` · `haus ls`.

## Skills
- `/add-room` — add nodes + walls + a room claim, then build + check + render.
- `/import-review` — walk an architect's IFC diff, accept/reject changes into plan source.
