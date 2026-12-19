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

## The four `advisory.control_continuity` FAILs are ACCEPTED — do not "fix" them

`haus check .` reports four of them, one per exterior wall, all reading *"control-layer
continuity not declared across `storey_stack:rim:HOUSE_WALL_2X6_ZIP_VINYL`"* on
`W-101/W-201`, `W-102/W-202`, `W-103/W-203`, `W-104/W-204B`. They are the rim band where the
main-storey wall meets the second-storey wall, and the check is asking a real question: does
the air/water control layer carry across that joint, and *has somebody said so*.

**Accepted, deliberately, and recorded here because `scripts/verify.sh` runs the check
plugin against this house** — so anyone who touches the transition catalog will see these
four and be tempted to make them go away.

- The answer is a `Transition`, and a transition is a **detail decision about a specific
  building**. The starter is a template: four walls, two storeys, one assembly, no site
  data. Authoring a rim-band detail here would ship an opinion about flashing and air
  sealing to every house `haus new` creates, which is the opposite of a template's job.
- It is an ADVISORY finding, not a code one. `haus check` exits 1 on any FAIL, so the
  starter's check run is red by design; the reference house `houses/catlin` is the one held
  to a clean gate.
- **The right time to close them is in a real house**, by authoring the transition the
  builder actually details. Catlin does exactly that — see its `plan/transitions.py`.
- Same reasoning covers the starter's other reds (`integrity.condition_coverage`,
  `mep.ventilation_distribution`): a template is a *shape*, not a buildable design. Its
  windows and doors sit centred on the 16" stud module (the dormer's pair each on its gable
  half's middle stud line). Do not tune the starter to a clean report; tune it to be the
  smallest thing that loads.
- **`electrical.*` is green.** `plan/mep.py` has to carry ED-RADON-FAN-JB (MN Rules
  1303.2402 subpart 6), and `electrical.room_lighting` / `electrical.receptacle_spacing`
  both gate on "does this plan model electrical at all" — so that mandatory box would flip
  them from *not modeled* to *modeled and incomplete* without more. `plan/electrical*.py` +
  `plan/circuits.py` are the smallest honest answer: one basement panel, the NEC 210.11
  circuits, a light + switch in each room 210.70 names, three-way stair lights (R303.7),
  and NEC 210.52 receptacles on their wall lines. Unlike a
  rim-band flashing detail, none of that is an opinion about a specific building.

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
standpipe.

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
