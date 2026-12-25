# Library presets

A preset is a ready-made standard or list. Nothing here applies until the house names it, so a part
no one chose reads UNKNOWN instead of quietly being another house's. Import it from `library`.

**Standards** go in `STANDARDS` in `plan/assemblies.py`; a house holds one of each kind. Change one
with `model_copy(update={...})`.

| Preset | What it gives |
|---|---|
| `TRIM_PAINTED_1X4` | painted 1x4 base and door casing |
| `ROOFING_ASPHALT_SHINGLE` | a shingle roof's ice barrier, starter, ridge vent and caps, nails, flashing, valley |
| `VENEER_TIE_HB_213_2X` | the tie for a masonry wythe over exterior foam |
| `BLOCK_WELL_STANDARD` | block courses, drain and cover for a basement escape well |

**Rules and lists** go in the plan's `Library`, in the field named.

| Preset | Field | What it gives |
|---|---|---|
| `GENERIC_CONSTRUCTION_RULES` | `construction_rules` | a treated sill where framing lands on concrete or block |
| `SHOWER_ENCLOSED_TYPES` | `fixture_types` | the stock showers with a curtain or a glass door |
| `TRACK_LUMINAIRES` and `TRACK_PRODUCTS` | `electrical_device_types`, `products` | track lights; take both or neither |
| `LEVITON_PRODUCTS`, `LEVITON_DEVICE_TYPES`, `LEVITON_MATERIALS` | `products`, `electrical_device_types`, `materials` | Lever Edge receptacles and switches (`library.electrical_leviton`) |
| `SEKTION_IKEA_PRODUCTS` | `products` | IKEA's own frames, fronts and hardware for SEKTION cabinets (`library.placeables.sektion_ikea`) |
| `DUCT_ELBOW_3` to `_7`, `DUCT_MASTIC`, `DUCT_STRAP`, `LINESET_KIT` | `products` | stock round-duct and lineset parts |
| `OPT_IN_FURNITURE_TYPES` and `OPT_IN_FURNITURE_PRODUCTS` | `furniture_types`, `products` | a puzzle table, chess table, porch lounge, sauna benches |

`SILL_PARTS_SURESILL_ENDURA` is passed to one exterior door:
`ExteriorDoorCatalogInstallation(**SILL_PARTS_SURESILL_ENDURA, ...)`.

**Values passed to one element or standard:**

| Preset | Goes on |
|---|---|
| `PBR_KIT`, `BBD_KIT`, `CORRUGATED_KIT` (`typehaus.model.cladding_trim`) | a metal panel's `Material.trim_kit`; a part a kit leaves out reads UNKNOWN |
| `PIPE_SLEEVE_FIBERGLASS_HALF_IN`, `PIPE_SLEEVE_FIBERGLASS_1IN` | `PipeInsulationStandard.insulations` |
| `z_bar`, `bevel_reducer`, `flush_edge` (`library.transitions.doorway`) | `Door.doorway`, where two floors meet |
| `ab_gravity_wall(...)` (`library.segmental_walls`) | `FoundationWall.srw`, an Allan Block gravity wall; you state its compaction, drain and toe clearance |
| `HETA20Z_PAIR_HEAD`, `CBSTQ66Z_HEAD` (`library.hardware`) | a cast column's head joint |

No preset states a price, or a rating its maker does not publish. Paint, ducts, LEDs, boxes and
backup power have no preset: author the standard. `houses/catlin` shows each in use.
