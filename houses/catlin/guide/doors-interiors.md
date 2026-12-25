# Doors, interiors, mirrors and baths

House facts that must stay true. Reasons and rejected options: `DESIGN-LOG.md`, same section titles.

## Door sizing

`DoorType.width`
is the nominal leaf; the RO is published (`rough_opening`) or derived from `TRIM-STANDARD`.
No door holds its framing since the owner's answers (2026-10-29; per-door resolutions in
the plan): `DoorTrim.casing_width` gives one-off casing widths (D-M-BATH1, D-S-BED1) and
`TrimStandard.uncased_doors` drops casing (D-B-CLOSET). `D-M-ENTRY` is the designated
egress door (`egress=True`): R311.2 grades only it, on Therma-Tru's published 33-5/16" x
79-1/4" clear (`notes/egress_door_clear_width.md`).

## Interior doors

function, core, seal, relief path and hardware per door are
in `notes/interior_door_schedule.md` (types in `plan/interior_door_types.py`). Halifax Square
US15 house-wide; hardware bills by `DoorType.function` in `[allowances]`. Every leaf is flush
and smooth and every type names its product (`plan/interior_door_products.py`, owner 2026-11-20);
`D-M-MUDC` is a Johnson 138F482D bypass set (the library's `JOHNSON_138F_BYPASS`: RO 2W - 1",
leaf + 2 3/8"). `FURN-M-MUD-BENCH` covers 7" of its opening: accepted (owner, 2026-12-22), so
`advisory.closet_door_access` stays visible. The bench and `FURN-M-BED-NIGHTSTAND-W/-E` stand
3/4" off their old spots to clear door casings; keep them there.

## Exterior door approaches rest; nothing cantilevers

every exterior door's `ExteriorDoorInstallation.approach_bearing` rests its approach on house
structure and on the landing (`resolve/exterior_door_bridge.py`). D-M-PORCH, D-M-ENTRY and
D-S-BALCONY share one package (`plan/french_door_installations.py`): ZAI5625FN + full XXXXW on a
1/16" self-adhered membrane pan on the subfloor, the nose on a KDAT 2x6 sill beam outboard of the
girt band (face at the nose, 3/4" proud of the cladding, the pan wrapped to a drip), seated at its
ends on 10" 4-ply 2x8 stacks, four HeadLOK HLGM10s a seat into the floor's 1 1/4" LSL edge rim
and a backer behind it (`params/sill_seat_backers.py`: PORCH's LVL plies, BALCONY a rim-stock
ply, ENTRY a rim-stock ply too since 2026-11-20; owner 2026-11-18) (`SillCourseFastening`,
`resolve/girt_sill_connection.py`; house NDS 12.3 draft calc, no table covers an 8" side
member): worst lateral 125.34 lb vs 145.5, Table 5 by each member's SG; the seat's rotation is
NDS 12.4.1 combined, 0.965 at the G 0.42 pull-through (0.828 at SP). **Every TJI gable-end edge line is an LSL rim board** (`JoistSpec.edge_rims`,
owner 2026-11-18; the truss fields' FS-M-NE north and FS-S-WEST south too). PORCH's 2 1/8" joint takes a
removable FRP cover on a beam-face ledge (`landing="cover"`); ENTRY's landing stands 3/8" off the
beam; BALCONY's planks stand 3/8" off it too (rear rim oversail 2 1/8", the north sister packed
flush; owner, 2026-11-18), open, no cover. ENTRY's crest is 1.20" over the
LVP (1.45" with 1/4"). D-B-SUNKEN's Trex tread lies on a 1/4" FRP plate over 60 psi XPS, its slot
draining down W-SG-BRKBM's isolation joint. D-G-SERVICE keeps its UHMW pad. Oracle:
`notes/exterior_door_sill_beam.md`. Over D-B-SUNKEN the floor's LSL rim runs CONTINUOUS as a 2-ply
rim header (no band header since 2026-11-23), its splice 20.34" from the jamb; prescriptive on
TJ-8000's rows, `structural.rim_header` (seat screws 0.965; `sunken_door_band_header.md`).

## Exterior door hardening

`plan/door_types.py` owns hardware, doubled
jamb packs, local ccSPF and entry field finish. `notes/exterior_door_hardening.md`
records installation, the W-M-N3 fit and open dealer items. A-601 prints the HW sets.

## Mirrors

`plan/mirrors.py` + `mirror_types.py` specify all nine mirrors.
Hall bath: plain Kohler round with socketed Karlie; suite Estero unchanged; closet plain
Hubba Pill. Only bath2 keeps an illuminated mirror, Fleurco **MHAP4236** (42 x 36, 116 W,
centred on the vanity), own touch dimmer on unswitched GFCI-protected plug power
(`CKT-BATH-RC`, the one 20 A circuit for every bath receptacle since 2026-11-07). See
`notes/mirror_selections.md` and its dimensioned elevations; earlier Robern and
wall-dimmed-halo descriptions are superseded.

## Main powder room

Duravit D-Code 07054500002 basin on the shared
south wet wall HS1, 17¾ × 13⅜", 34" AFF rim, B.2 mixer, north-face 2×10 fixing block.
INT32 outswing shifted north, basin aisle 32.365", toilet front 24.49". INT32 is
a framed opening, not 32" clear. Existing 1½" STOS shift retained; no further move.
Current layout and installation: `notes/main_bath1_basin_spec.md` and its SVG.
Earlier north-wall basin descriptions are superseded.

## Trim stock

`TrimStandard.stocks` — MDF casing 11/16", FJ pine base 23/32" (stands 1/32"
proud of the casing), poplar skirt on 10' stock. Jamb depth is derived and billed as a rip or
extension on 4 9/16 / 6 9/16 stock; D-B-SAUNA hangs on a full-depth 3/4 x 9 1/4 cedar flat jamb
(`DoorTrim.jamb_material_ref`). Bypass/bifold ROs have their own branch; documented exterior
frames anchor at the sheathing (D-G-SERVICE 6-9/16"); D-B-SUNKEN has no XMN5 extender.

## Floors and interiors

bedroom carpet is 1.000" (3/8" rebond, no plywood), +1/4" over the
oak and tile, Z-bar at each carpet door. ST-B2M is Refine, glued, 1/4"; the theater is Emphatic
II 30 over the bedroom rebond, 0.735", flush with the gym mats at a Z-bar
(`notes/basement_carpet.md`, stretch-in pending dealer). Every interior flooring change names its product in
`plan/doorway_transitions.py`. Swanstone: 96" panel on its base, TK-105 cap, painted band.
J-bead by board thickness (1/2" M401-10). `clear_height_m` includes a dropped ceiling.
