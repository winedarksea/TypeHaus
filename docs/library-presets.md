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
| `OPT_IN_FURNITURE_TYPES` and `OPT_IN_FURNITURE_PRODUCTS` | `furniture_types`, `products` | a puzzle table, chess table, porch lounge, sauna benches |

`SILL_PARTS_SURESILL_ENDURA` is passed to one exterior door:
`ExteriorDoorCatalogInstallation(**SILL_PARTS_SURESILL_ENDURA, ...)`.

No preset states a price, or a rating its maker does not publish. Paint, ducts, LEDs, boxes and
backup power have no preset: author the standard. `houses/catlin` shows each in use.
