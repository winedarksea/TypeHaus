# Registries, model rules and geometry

Rules every part of the engine follows. The one-line forms are in the root `CLAUDE.md`.

## Solid categories

**A solid category is a registry row** (`resolve/solid_category_table.py`, decision #80):
trade, IFC class, elevation family, `is_pour`, `slab_family`, `supports_on_top` and
`collision` all derive from it, and an unknown name raises. Add a row, not a table entry.

## fixture_class and plan_symbol

**`fixture_class` is what a type is; `plan_symbol` is only how it is drawn** (decision #208). A
rule that reads the symbol is a lint failure.

## Layer functions

**`LayerFunction` metadata is one table** (`model/layer_functions.py`): trade, billing,
weather, fill/hatch fallback and glTF colour. A test requires a row for every enum member.

## A material's look

**A material's look is authored on the `Material`** (`hatch`, `color`, `finish`, `surface`). No engine
or UI table may name a house-only tag, and a lint enforces it (decision #57).

## clear_face and axis_face

**`clear_face` is the finish face; `axis_face` owns points** (decision #82). Measure
furniture and areas off `clear_face`. For "which room is this in", use
`resolve/room_lookup.room_owning`.

## Wall mounts

**Wall mounts are hosted** (decision #83): a `WallAttachment` and no `position`. Read a
placeable's plan point through `resolve/placeables.placed_xy`, never `.position`.

## Ownership and unions

Ownership is by uid or geometry, never by tag prefix: `resolve/ownership.children_of`.
Every `unary_union` goes through `resolve/overlay.py`.

## Where a geometry helper lives

Use these before writing another: `vec.py` (3D vectors), `planmath.py` (`nearest_on_segment`,
`distance_point_to_segment`, `point_in_ring`, `segment_crossing`), `resolve/geometry.py` (2D:
`polygon_area`, `wall_frame`, `station_of`), `resolve/intervals.py` (`cut`, `subtract`),
`resolve/overlay.py` (`union_all`, `polygons`). `vec` and `planmath` are root leaves: any package
may import them, engineering and routing included.

## What ceiling is over a point

Ask `resolve/ceilings.finished_ceiling_at(CeilingIndex(model), storey, room, xy)`: the height and its kind,
`board`, `sloped`, `soffit`, `roof`, `stair` or `none`. Build the index once. A caller writes only what it does
with `none`. Its `own_z_m` leaves out a bare roof or stair overhead, for work that ends at the room's ceiling.

## Where the shared words live

Trades, trade rules, finish keys, material families and the Markdown writer are `typehaus/vocabulary/`.
It sits above resolve's records and below the bill, the schedule and the drawings; `resolve/geometry_build.py`
stamps its keys on every part. `resolve` never imports `emit`.

## Slab.kind

**`Slab.kind`** is `pour | deck | platform | band` (decision #81). Code that means concrete
reads `is_pour_slab`, never `category == "slab"`.

## Shapes and product names

**A shape that would be framed wrongly is an ERROR** (decision #213), and **no engine table names a
house's product** (decision #214): facts sit on the `Material` or type, presets in
`docs/library-presets.md`.

## What a house may import

**A house imports `typehaus.authoring`, never `typehaus.resolve`** (decision #222, a lint).

## Printed words

**Printed words** (decision #218): `((...))` is private and never prints; an outdoor floor prints its
`printed_name` or use; an unstated local figure reads "to be confirmed".

## The 3D Roof level

**The 3D "Roof" level is `model.json`'s `roof_level`** (decision #188): `resolve/roof_level.py` names
every uid a roof carries (by uid or `host_ref`, never tag); the UI tags those parts `@roof` in place
of their storey (`level3dKey`, `levels3dOf`). Not a storey: `levelsOf` never lists it.

## Catalog facts, not tables of names

Facts that used to be engine tables sit on the thing itself: `Material.mineral_body`, `masonry_movement`, `sheet_stock`, `floor_waste_fraction`, `gas_permeable`, `trade`, `paint_color` (3D reads it before `color`), `module_width` (elevation spacing) and `stress_grade`; `Library.hardware_roles`; `Circuit.load_class`; `FurnitureType.bid_trade`. A solid category also carries its `label` and `metallic`. `library/symbols` drawings register with `@register_symbol` (`model/placeable_symbols/registry.py`); `ModelRepresentation.artwork` names a house image under `assets/placeables`. `model/type_parts.py` is the one route from a catalog type to its plan strokes and 3D parts; a type may state its `kind`, and the guess from its name is the fallback.

## Shared linings and opening data

`Library.linings` (`Room.wall_lining_ref`, `ceiling_lining_ref`) and `Library.opening_data` are written onto elements at load (`source/library_refs.py`); errors `loader.unknown_lining`, `loader.opening_data`.

## Tests

`tests/_box_plan.py` is the small box house. Tests spell the reference house `_helpers.CATLIN`.

## Findings and the clean report

`haus check` exits 1 on any FAIL, not only on an ERROR — `--exit-on error` is the older,
looser gate, and `scripts/verify.sh` does **not** use it on catlin: the reference house is
held to a clean report, 0 FAIL. So is `houses/starter`; its one suppression is the placeholder
parcel's survey line (`--no-suppress` shows it), which a new house closes with its survey.
FAIL means something is wrong; ADVISORY means an owner may decline
(decision #211: author with `defect` / `recommendation`, and a CODE or STRUCTURAL check always
answers). A suppressed finding leaves its permit line open (#210).

## Surfaces

A tile or masonry look is `Material.surface` (`TileSurface` / `MasonrySurface`, `model/surface.py`). A `WallLiningException` names its board with `lining_ref`.
