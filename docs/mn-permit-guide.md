# Minnesota permit-set guide

`haus permit-check houses/catlin` is the pre-print gate for the M3 permit set. It reports
only the Minnesota residential subset the engine actually evaluates and returns a non-zero
exit code for a failure or an unknown result. `haus print` runs the same gate before it writes
the PDF or DXF sheets.

The current `mn-2020` profile checks:

- habitable-room and roof-following ceiling height;
- emergency escape openings for sleeping rooms;
- exterior egress-door clear width;
- smoke/CO alarm placement;
- resolved footing and detached-pad bases at the profile's 42-inch frost depth; and
- resolved-model errors and uncovered transition conditions.

The profile is intentionally a declared subset, not a claim of permit approval or code
compliance. Local amendments, site/setback data, loads and engineered headers, energy,
plumbing, mechanical, electrical, and final professional review remain outside this gate.
Those items remain visible in `haus check`; do not suppress or reinterpret them as passing
permit review.

Typical handoff sequence:

```bash
haus permit-check houses/catlin
haus print houses/catlin --handoff
```

## Trade packets

```bash
haus print houses/catlin --packet envelope --paper arch-d   # one crew
haus print houses/catlin --packet all                       # one file per crew, 11x17
haus print houses/catlin --packet all --field               # the same as site pages
```

A packet is one crew's sheets out of the full set, with their own numbers, marks and title
blocks, behind a front page that lists them, the sheets they refer to that are not in the packet,
and the open items that concern the crew. It carries no prices. The crew is a key of
`[crews]` in `tasks.toml`, or a trade no crew holds. The permit gate applies as it does to the
set. `takeoff/trade_sheets.py` says which views, and which permit items, belong to which trade;
`haus bids` reads the same table for the drawings its request lists. Every packet also has the
cover, the general notes, the symbols and the plan of each floor the crew's bid lines stand on.
A house with no `[crews]` gets one packet per trade, and the command says so.

A crew that frames gets one floor-line detail per framing build, the commonest finish standing
for the rest, and only the sections whose `Slice.trades` names framing (or the set's one wall
section, when none does). "Referred to, not in this packet" on the front page lists what was left
out and where it is. `takeoff/framing_views.py` holds both rules. Whole sheets come out of a
24x36 packet; `--field` also drops the pages of a shared sheet that show only left-out details.

`--field` prints **site pages**: 11x17 at each sheet's own scale, so a drawing bigger than the
page is cut at match lines. Every page carries its sheet number, which part of the sheet it is and
its page in the packet. All the lettering of the 24x36 sheet is on its site pages, marks tables
and levels included (`tests/test_field_lettering.py`). The front page and the cover's index give packet pages, and a sheet the
crew does not have is named under "Not in this packet" instead of being linked.

Site pages end with **task pages** (`TASK-1`, `TASK-2`, ...): one job each, such as one window mark,
one floor's hangers or one braced wall line, with its piece of the plan, its schedule rows and its
details on a page or two. The numbered sheets govern, and each task page names them.

A print that drops a dimension someone builds from is not issued: it is written as
`<name>_not_issued.pdf`, the command says what is missing, and it exits 1.

Files go to `out/packets/<crew>.pdf` (`<crew>_24x36.pdf` for `--paper arch-d`, `<crew>_field.pdf`
for `--field`), each with an entry in `out/packets/manifest.json`, which is what the Drawings tab
lists. An entry's `edition` is `sheet` or `field`; printing one leaves the other in place.

## Checking the IFC

Verify the emitted core IFC in the M3 target importer, Bonsai for Blender:

```bash
/Applications/Blender.app/Contents/MacOS/Blender --background \
  --python scripts/verify_bonsai_import.py -- houses/catlin/out/handoff-architect/model_core.ifc
```

The verifier requires imported walls, roofs, spaces, storeys, and Blender geometry; it does
not replace a professional's visual review of the drawing set.

The handoff bundle contains the permit PDF, per-plan DXFs, `model.json`, project brief, and
decision log. Core IFC is included when the optional `ifcopenshell` dependency is installed.

Furniture meshes remain house-local. For a `.glb`, `.gltf`, or `.dae` download, use
`haus import furniture <mesh> <house> --room <room-tag> --at-m x,y`. The importer converts
the asset to `furniture/meshes/*.glb`, records its derived footprint/height in
`furniture/imports.json`, and can place it immediately. Review mesh licensing before moving a
type into the shared library.
