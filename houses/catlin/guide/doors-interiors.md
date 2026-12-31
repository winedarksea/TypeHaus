# Doors, interiors, mirrors and baths

House facts that must stay true. Reasons and rejected options: `DESIGN-LOG.md`, same section titles.

## Door sizing

`DoorType.width` is the nominal leaf; the RO is published (`rough_opening`) or derived from
`TRIM-STANDARD`. No door holds its framing: `DoorTrim.casing_width` gives one-off casings,
`TrimStandard.uncased_doors` drops casing (`D-B-CLOSET`). `D-M-ENTRY` is the designated egress door
(`egress=True`; `notes/egress_door_clear_width.md`).

## Interior doors

Function, core, seal, relief path, hardware: `notes/interior_door_schedule.md`,
`plan/interior_door_types.py`. Halifax Square US15 house-wide. Every leaf is flush and smooth and
every type names its product (`plan/interior_door_products.py`, owner). `D-M-MUDC` is a Johnson 138F482D
bypass; the mud bench covers 7" of it (**accepted**, the advisory stays visible). The bench and
`FURN-M-BED-NIGHTSTAND-W`/`E` sit ¾" off old spots to clear casings; keep them there.

## Exterior door approaches rest; nothing cantilevers

Every exterior door's `ExteriorDoorInstallation.approach_bearing` rests the approach on house structure
and the landing (`resolve/exterior_door_bridge.py`).

- `D-M-PORCH`, `-ENTRY`, `D-S-BALCONY` share one package (`plan/french_door_installations.py`): ZAI5625FN
  on a membrane pan, nose on a KDAT 2x6 sill beam outboard of the girt band, seated on 2x8 stacks with
  HeadLOK HLGM10s into the LSL edge rim and backer (`params/sill_seat_backers.py`; owner; NDS draft calc,
  `notes/exterior_door_sill_beam.md`).
- **Every TJI gable-end edge line is an LSL rim** (`JoistSpec.edge_rims`, owner).
- PORCH joint: removable FRP cover. ENTRY landing and BALCONY planks stand ⅜" off the beam, open.
- `D-B-SUNKEN`: Trex tread on ¼" FRP over 60 psi XPS; its LSL rim above is a continuous 2-ply rim header
  (`structural.rim_header`, `notes/sunken_door_band_header.md`). `D-G-SERVICE` keeps a UHMW pad.

## Exterior door hardening

`plan/door_types.py` owns hardware, doubled jamb packs, local ccSPF and entry field finish.
`notes/exterior_door_hardening.md` (install, W-M-N3 fit, open dealer items). A-601 prints HW sets.

## Mirrors

`plan/mirrors.py` + `mirror_types.py`. Only bath2 keeps an illuminated mirror, Fleurco **MHAP4236**, on
unswitched GFCI plug power (`CKT-BATH-RC`, the one 20 A circuit for every bath receptacle).
`notes/mirror_selections.md`.

## Main powder room

Duravit D-Code 07054500002 basin on HS1, 34" AFF rim, north-face 2x10 fixing block. The INT32 is a framed
opening, not 32" clear. `notes/main_bath1_basin_spec.md`.

## Trim stock

`TrimStandard.stocks`: MDF casing 11/16", FJ pine base 23/32", poplar skirt 10'. Jamb depth derives and
bills as rip or extension; `D-B-SAUNA` is prehung in its own cedar jamb, extended in cedar; documented exterior frames
anchor at the sheathing; `D-B-SUNKEN` has no XMN5 extender.

## Floors and interiors

Bedroom carpet 1.000" (3/8" rebond), Z-bar at each carpet door. ST-B2M Refine glued ¼"; theater Emphatic
II 30 over rebond, flush with gym mats at a Z-bar (`notes/basement_carpet.md`, stretch-in pending dealer).
Every flooring change names its product (`plan/doorway_transitions.py`). Swanstone: 96" panel on its base,
TK-105 cap. J-bead by board thickness. `clear_height_m` includes a dropped ceiling.
