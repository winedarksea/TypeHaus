# Catlin house — agent guide

This directory **is the state**: the house is the editable plan source under `plan/` plus the
parametric modules under `params/`. Edit those; never edit `out/` (generated). Read `brief.md`
(intent) **and** `preferences.toml` (targets) before proposing a design change. `DESIGN-LOG.md`
holds the reasoning; it is history, not instruction, and loses to the model.

**Keep this file short and undated.** Change a fact in its `guide/` file, in place. No dated
change-log entries here; the story goes to `DESIGN-LOG.md`. Studies go in `studies/` (gitignored).

## Names

The freestanding structure south of the house is the **court** (building `court`, tag prefix `SG`).
Its three levels are the **sunken garden** (`court-low`), the **porch** (`court-main`) and the
**balcony** (`court-upper`). A tag naming a space spells `SUNKEN` / `PORCH` / `BALCONY`. "Deck" is a
floor build-up or decking product, never a space; "patio" is only the retired east side patio.

## The loop: edit → build → check → *look* → fix

```
haus build houses/catlin            # out/model.json (+ IFC)
haus check houses/catlin            # held to 0 FAIL
haus render houses/catlin --view plan        # LOOK at what you made
haus render houses/catlin --view elevation   # the facade rules' own eye
haus ls houses/catlin --summary
haus explain <ASM> --card -C houses/catlin   # after assembly edits
```

After any spatial edit, render and look.

## Before touching X, read guide/Y.md

| Read | Before changing |
|---|---|
| `guide/site-north-entry.md` | grade, the four structures, the canopy, north-entry bridge, piers, landing |
| `guide/shell.md` | wall framing, the Catlin truss wall, cladding, sheathing, bracing, envelope |
| `guide/floors.md` | bearing lines, floor decks, joists, the main deck |
| `guide/attic-roof.md` | roof, trusses, rafters, eaves, gutters, attic rooms, attic stairs |
| `guide/windows-facade.md` | any window, facade symmetry, window sizes and setouts, the fireplace |
| `guide/doors-interiors.md` | doors, door sizing and hardware, exterior door approaches, mirrors, powder room, flooring changes |
| `guide/ventilation.md` | ERV, ducts, soffits, heat pumps, radon, plumbing vents |
| `guide/basement.md` | basement walls, footings, slab, sauna, baths, basement stairs |
| `guide/decks-garage.md` | balcony and porch floors, the garage, porch and garage stairs |
| `guide/exterior-veneer.md` | exterior colour, the balcony columns, the brick veneer |
| `guide/court.md` | anything tagged `SG`: the sunken garden court, its walls and drainage |
| `guide/services.md` | water, electrical service and backup, washlets, the kitchen, gardens |
| `guide/lighting.md` | luminaires, LED runs, switches, lamps |
| `guide/engineering.md` | an engineered item, the lateral system, a truss order |
| `guide/project-map.md` | a file you don't know: what it holds and why it is split that way |

Traps any house hits: `docs/authoring-traps.md`. Notes index: `notes/README.md`.

## Rules that cross every area

- **Editability.** A UI-movable element (furniture, fixture, appliance, equipment, register,
  electrical device, door, window, wall, room, node, stair) lives in a `# haus: editable` file, or the
  loader raises `loader.uneditable_movable_element`. That dialect allows explicit constructors only:
  no functions, `frozenset`, `from plan import ...` or multi-line string concatenation.
- **Never hand-write a uid**: `haus fmt`. A uid follows the element, not the file.
- **As drawn there is no solar or battery** (`variants.toml` `solar-battery` adds them). A change near
  the NE workshop corner or the electrical must check both houses (`guide/services.md`).
- `plan/manifest.py` composes the modules; editable files cannot import each other.
- **Framing module:** 16" o.c.; 36' x 36' at sheathing; exterior walls carry
  `alignment=face("sheathing-ext")` as the datum. Never fix alignment by moving stem nodes.
- **Datum is the top of joists**, not the finished floor (main FFE is +3/4"): a slab landing there
  needs an explicit `top_elevation`.
- **Grade** is 2'-10" below the main floor. `SITE_GRADE` is in `params/foundations.py` and repeated in
  `plan/site.py`; `plan/manifest.py` asserts they agree. The soil class and n_h are **presumed**.
- **The canopy stands on pinned gravity posts** (`guide/site-north-entry.md`).
- **Nothing cantilevers at an exterior door**: each approach rests on house structure and the landing.
- **Printed sheets** take builder's words; no model tag or check id (`docs/permit-prints.md`).
- A suppression in `preferences.toml` states why; never silence a new FAIL to make a change pass.
- Detail notes named by `Transition.notes=` are drawing content, pinned by `test_section_goldens.py`.

## Project map

Fuller entries, with the traps, are in `guide/project-map.md`.

| Path | Holds |
|---|---|
| `plan/manifest.py` | assembler (not editable); wires modules and params |
| `plan/storeys/` | storey elements; `attic_studio.py` feeds both attic and second |
| `plan/assemblies/` | materials, mixes, assemblies (`catalog.py` orders `ASSEMBLIES`) |
| `plan/site.py`, `plan/placeables.py` | site and placed things |
| `plan/mep*.py` | MEP instances by system; `mep_erv_{l1,l2,l3,outdoor,outdoor_legs,risers}` by cavity, `mep.py` aggregates |
| `plan/electrical*.py`, `circuits*.py` | devices, conduit, grounding, panel schedule (`circuits.py` not editable) |
| `plan/lighting_*.py`, `lamps.py` | lights by zone; `lighting_types*.py` the catalog |
| `plan/*_types.py`, `products*.py` | type catalogs and products (mostly not editable) |
| `plan/closet.py`, `bath1_storage.py`, `bed_*.py`, `bedroom_wardrobes.py`, `court_daybed.py` | one area's built-ins |
| `plan/door_types.py`, `interior_door_*.py`, `window_types.py`, `framing_standards.py` | openings and framing |
| `plan/drywall.py`, `paint.py`, `ducts.py`, `led_construction.py` | the derived-construction standards |
| `plan/transitions.py` | junctions and detail notes |
| `params/foundations.py` | house footings, garage ICF stem and slab |
| `params/sunken_garden*.py` | the court |
| `params/north_entry_frame.py`, `breezeway.py` | the north entry structure, then what sits on it |
| `params/roof_trim.py`, `solar.py` | the eave water chain, PV (variant only) |
| `params/energy.py`, `plan/energy*.py` | the `solar-battery` variant and its rough-in |
| `notes/` | hand calculations and construction notes |
