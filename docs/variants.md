# Variants: the same house with something else picked

`houses/<name>/variants.toml` declares alternatives to the plan as drawn. Each entry is only the
difference, applied before resolve, so everything is rebuilt from the changed house.

```toml
[[area]]                    # a part of the house with a choice
name = "court"
label = "Sunken court"
as_drawn = "LP panel face, raised garden"

[[variant]]
name = "court-face-brick"   # no comma or slash; it also names a folder in out/
area = "court"              # puts it in the app's Variants panel; without one it is CLI-only
label = "Brick face"
description = "The court's house face as brown brick."
assembly_swaps = { EXT_2X6_LP_PANEL = "GARDEN_FRAMED_2X6" }
layer_thickness = [{ assembly = "EXT_2X6", layer = "polyiso", thickness_in = 3.0 }]
[variant.parameters]        # read in params/ or manifest.py with parameter("name", default)
"sunken_garden.cladding" = "brick"

[[combine]]                 # optional: decides when every variant in `of` is picked
of = ["court-face-brick", "brushed-nickel"]
[combine.parameters]
"finish.bath_theme" = "brushed-nickel"
```

An override that names something the plan does not have is an error. An element cannot be left out
from here: give the house a parameter that leaves it out, as the starter's `finished_basement` does.

## Combining

One pick per area; picks from different areas build as one house.

- Different settings both apply. The same setting with the same value is no overlap.
- The same setting with different values: a matching `[[combine]]` decides. Without one, the later
  `[[area]]` in the file wins, and the app and the command line print a note naming the setting.
- Refused: two picks from one area, an unknown name, a `[[combine]]` naming an unknown variant.

## Commands

```
haus variants list houses/catlin
haus variants costs houses/catlin                            # each area variant alone; out/variant-costs.json
haus variants compare reference court-face-brick --house houses/catlin
haus check houses/catlin --variant court-face-brick,brushed-nickel   # exactly what the app shows
```

## In the app

**Variants**, beside the house name, lists the areas. Editing is off while one shows; every
write belongs to the base house (the plan as drawn). Drawings, packets, schedule, tasks and review always show the
base house. The browser-only engine has no variants.

- The picks travel on each read (`?variants=a,b`, `server/read_api.py`), never as a server setting,
  so one tab cannot switch another's house. They are also in the page URL; picks the served house
  does not declare fall back to the base house.
- `server/variant_views.py` builds a view when asked, one at a time, keeps the last 3, and drops
  them when the base house changes. On Catlin a first switch takes 13 to 20 s of server time and a
  return to a kept one is immediate. Checks, the base house's too, pause while a view builds
  (`ProjectState.checks_gate`).
- A view's `revision` is `<base revision>:<picks>`. Events speak of the base revision, so the
  payload also carries `baseRevision`; compare that one (`drawnRevision` in `ui/src/state/variants.ts`).
- `/costs?variants=` adds `versus_base`: the change in bid total, and what only the variant leaves
  unpriced. A missing price would otherwise read as a saving.
- **Price variants** runs `haus variants costs` in its own process. Saved prices are stale once any
  plan, setting or price file changes, or the engine does.
