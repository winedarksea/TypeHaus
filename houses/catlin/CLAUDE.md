> **Court naming (2026-11-04).** The freestanding structure south of the house is the **court**
> (building `court`, tag prefix `SG` for every element of it). Its three levels are the **sunken
> garden** (`court-low`), the **porch** (`court-main`) and the **balcony** (`court-upper`); a tag
> naming a space uses `SUNKEN` / `PORCH` / `BALCONY`, spelled out: doors `D-B-SUNKEN`,
> `D-M-PORCH`, `D-S-BALCONY`; floors `FS-SG-PORCH`, `FS-SG-BALCONY`; guards `RL-SG-PORCH`,
> `RL-SG-BALCONY`. "Deck" is a floor build-up or decking product, never a space; "patio" is
> only the retired east side patio. Old tags: `D-B-PATIO`, `D-M-BALC`, `D-S-DECK-E`,
> `FS-SG-DECK`, `*-BALC-HYD`, `CN-[MB]-HD-BALC-*` (now `-PORCH-`), `*-LIV-BALC`, `*-STUDY-DECK`.

> **Main deck is wood, 2026-11-01 (decision #112):** `SL-M-DECK` is `FS-M-NE`, 11 7/8" open-web
> trusses at 16" o.c. (TRIFORCE OJ418S published row, 40/25 psf L/480, the 316/332 lines doubled under the peninsula, two strongbacks; amended 2026-11-02), and `W-B-CS2`/`-CN2`/`-CN`
> are framed 2x6 bearing walls; one flat basement ceiling, no movement joint, no cast sleeves.
> Every joist/truss (or trimmer) end on a concrete wall takes an A35Z (`JoistSpec.sill_tie`; ends closer than a tie's slot, a sistered pack or a seam, are one pack, one on each outer face; a tie on framing is UNKNOWN) and the parallel
> walls take blocking stations with five derived A35Z each (`JoistSpec.station_ties`), graded by `code.MN_1309_0404_wall_top`; the
> x=18' line has DF-L top plates (`notes/main_floor_truss_basis.md` §4-§5). The main floor is Cotton Oak
> LVP (7 mm, floating) on the subfloor throughout, cabinets on the subfloor; the theater ceiling
> is on resilient channel. No tile medallions (review in `plans/TODO.md`).

> **Fit and product-data pass, 2026-11-01 (REPORT items 14-24):**
> - **Band girt is DERIVED from the BBD75 joint** (123.5-127" at the 125.5" joint: joint - 1" slot - 1" backing);
>   lap graded 1.59" vs 1.50"; `cladding_trim_fit` requires a girt behind every metal panel top.
>   B&B heads keep 58114XX (58720XX does not fit the window-first outie).
> - **Outie reveal:** gypsum returns run on the buck's lining to the frame; the stud zone is furred
>   with 3/8" ply rips (`buck-fur-*`, billed as buck rips) and the field board laps the 0.395" step.
> - **Trim stock:** `TrimStandard.stocks` — MDF casing 11/16", FJ pine base 23/32" (stands 1/32"
>   proud of the casing), poplar skirt on 10' stock. Jamb depth is derived and billed as a rip or
>   extension on 4 9/16 / 6 9/16 stock; D-B-SAUNA hangs on a full-depth 3/4 x 9 1/4 cedar flat jamb
>   (`DoorTrim.jamb_material_ref`). Bypass/bifold ROs have their own branch; documented exterior
>   frames anchor at the sheathing (D-G-SERVICE 6-9/16"); D-B-SUNKEN has no XMN5 extender.
> - **TJI 230 house-wide** (floors on TJ-4000 p.7, IUS2.37/11.88). Backing bands are cut at the
>   studs; `WallBacking.datum="finished-floor"` puts grab courses at true AFF; `furred=True` is an
>   out-of-plane nailer; a band goes on its body's face.
> - **Concrete:** GARAGE_ICF_6 is BuildBlock BB600. Mudsill and gasket are drawn
>   (`resolve/sill_solids.py`), billed on the return; a wall framed on a pour bills its sill
>   once, as its `pt-syp` sole plate in [framing] (2026-11-18). The 8 band-centred house strips sit 1/16"
>   inboard so 2" <= P <= T holds (live in `bearing_wall_footing`); every FT-B-* is 25" (IRC Table
>   R403.1(1), `structural.footing_size`, 2026-11-05): 25x10, 25x15 under S1..S4 (tops held). PT-BW-W/-GW/-PE/-PNE are `PIER_CONCRETE_14` (`east_posts.pier_assembly`) on a (6) #5 cage (`PIER_CAGES`, 1.21%).
> - **W-M-STOS is a staggered 2x6 wet wall** carrying the hall-bath 3" stack at y=26'-8" (powder
>   face held, mud closet 29 1/2"); `haus route` found no lane into HS1 or the chase.
>   `mep.trap_arm_length` (CODE) is the 3D trap-arm walk; `mep.vent_connection` (ADVISORY) grades each tee; BATH2-WC is the one open vent.
> - **Radon fan (MN 1303.2402 subp. 5.D/6):** `ED-A-RADON-RC` (WR GFCI outlet) on `CKT-RC-ATTIC`, on W-A-N2's 22'
>   girt course with the PV box (its SPD hangs from the box's bottom knockout). `VR-M-STACK`'s exterior pair is swapped, 14 1/2" c-c
>   (`exit_bundle_spacing`; the vent leg is 4" above its 3x4 increaser at 20'-6", UPC 904.1,
>   `mep.vent_aggregate_area`); that spacing and the radon station hold both the fan space and the
>   exhaust's 2' over WIN-A-N1. Exit 23'-8". Gable fixings land on girt courses or the rake nailer,
>   below the rake trim's hem (a raked-top block on the nailer).
> - **ERV:** EQ-B-ERV stands by the sink since 2026-11-21 (`notes/erv_static_budget.md` §10.31):
>   `rotation=deg(90)` (box south, door east, 13" off W-B-STR3B), case y 24'-0 5/8"..26'-1 3/8",
>   south of D-B-CLOSET's swing, bottom 40". All four Broan ports are EXACT. The outdoor pair
>   stands north-south on the east half: DU-ERV-EA drops straight down the strip onto the north
>   port, DU-ERV-OA comes in from the west (south on x=5'-10.8") onto the south one, so the legs
>   never cross. MAN-SUP sits straight over the supply port (no trunk bend); MAN-EXH is south of
>   OA's row. Both chase risers come down the west band. **DU-ERV-EA falls BACK from its riser
>   foot (82 1/2" AFF, the high point) to a drain tee by the machine** and `PR-B-ERV-EA-DRAIN`
>   (trapped) runs to FX-B-UTIL-SINK; the foot is capped by MAN-SUP, the sump discharge and
>   `PR-B-KITCH-DRAIN` (dropped to one step for it). OA's drop moved 3/4" south for EA's foot leg.
>   OA/EA wear 1" AP Armaflex (10" OD). Delivered 199.7 cfm against 188.0, extract via SUITEBATH
>   governing (sauna 38/38, BED 20, HP-FEED 92). The case hangs on a strut trapeze
>   (`EQ-B-ERV.hangers`, 4 rods from FS-M-MECH joists; a wall's blocking is no host). Read §10.31
>   before moving any of it. `FO-M-ERV-OA` is lidded (ledgers), so RM-M-MECH's LVP runs across
>   it. HP-FEED (92 cfm, damper locked) leaves the riser head on a 30 degree skew to x=12"; the
>   head is 230 1/4".
> - **Roof:** RF-GARAGE is the RDM vented peak under the same 7" 52131XX as the canopy (one cap
>   ring, no step); R806.2 passes 873/553 in2: 562 ridge on Profile Vent's 23.4 in2/ft + 311 eave intake
  (48 LF x 6.48). Rake soffits are not intake. Coplanar abutting roofs
>   share the longest roof's seam datum. Open ridge ends take field-formed closures. House leaders
>   are Metal Sales 4 x 3 1/2 with a rect-to-round adapter into the 4" PVC.
> - **Electrical:** `BoxRow.use` rows — wall lights on concrete take RACO 192 + flat 753;
>   KRF1/KFZ1 are recessed DVFR1W behind the fridge pair; FURN-B-PLAY-TV stands 3 1/2" off its wall.
>   `electrical.canopy_covers_box` grades `LuminaireType.canopy`.
> - **Floors and interiors:** bedroom carpet is 1.000" (3/8" rebond, no plywood), +1/4" over the
>   oak and tile, Z-bar at each carpet door. ST-B2M is Refine, glued, 1/4"; the theater is Emphatic
>   II 30 over the bedroom rebond, 0.735", flush with the gym mats at a Z-bar
>   (`notes/basement_carpet.md`, stretch-in pending dealer). Every interior flooring change names its product in
>   `plan/doorway_transitions.py`. Swanstone: 96" panel on its base, TK-105 cap, painted band.
>   J-bead by board thickness (1/2" M401-10). `clear_height_m` includes a dropped ceiling.

> **Canopy on the garage truss lines, 2026-10-31 (decision #108):** `BM-BW-RW`/`-RE` centre on
> the garage's 2x6 plates (x 6'-3 3/16" / 29'-8 13/16" behind the 7/16" ZIP, 2026-11-18;
> `GARAGE_PLATE_INSET_FT` reads the assemblies) with their posts, bases, piers, screen, band and
> HP1 (12 3/16" off `PT-BW-PE`). ONE truss on both roofs: 23'-11 1/8" out to out, bottom chord across the full 5 1/2", SBCA standard heel 3.939" (plumb 3.689" +
> 1/4" butt cut) at the OUTSIDE face of bearing; ridge 139.79", eave 86.46". Canopy
> overhang 1'-7 3/16" keeps one fascia line. Collector blocks 2-2x8. `roof_beam` grades the
> trusses' chord bearing (0.877, governs). `D-G-SERVICE` stops at **87°** (SB-BW-BAND;
> owner, 2026-11-10). The sill is oiled KDAT; metal only on the west cladding top
> (`TR-BW-SCREEN-TOP`; the pierced cap retired 2026-11-20). Notes: `canopy_west_band.md` / `canopy_garage_diaphragm.md`
> 2026-10-31.

> **Canopy headers, 2026-10-28:** `BM-BW-RW`/`-RE` end flush on the outer faces of their
> end posts (65¼″, no tails) on ACE6Z end caps at all four heads; one A35Z per post, on its
> inboard face. The bearing run starts ¾″ in (`TRUSS_DATUM_Y_FT`) so truss 1 bears fully;
> the deck edges did not move (north oversails 6⅛″, south 1⅜″). Open air at both beam ends:
> 8″ to the house, 5¼″ to the garage cladding. The 10-14/10-26 tails, paired AC6Z and the
> beam-tail hoods are retired. West heads govern at 0.552; header bearing 0.326. Running the
> beams into the garage was rejected (DESIGN-LOG). Calcs: `notes/canopy_west_band.md`
> 2026-10-28 amendment.

> **Battery closet, 2026-10-30 (`notes/backup_power.md`):** EG4 12kPV kept. `RM-B-ESS` is
> UL U305 wood studs + 5/8" Type X both faces (library partitions, `gwb-x` swap; W-B-ESS-W
> 2x6 for the kitchen drain bore) under a furred two-layer Type X lid, behind an unrated
> 24" steel door with a tempered lite. `FX-B-UTIL-SINK` (SE furnace room, hose behind an
> ASSE 1011 vacuum breaker) is the receptor for the ERV pan, DU-ERV-EA's drain tee
> (`PR-B-ERV-EA-DRAIN`), the WH and HP1/HP3 condensate. `CKT-SUMP` rides ALWAYS_ON.
> The 2018 IRC R327 has no kWh caps or detection rule: those grade as advisories (2021 R328).
> **Backup lighting (2026-11-24):** `CKT-LT-BACKUP` is the kitchen tape, the 2 W basement
> stair night light and every alarm; every other basement light is `CKT-LT-BSMT`, the kitchen
> cans `CKT-LT-MAIN`. `BackupTier.SHED` is now **`SURPLUS`** (`CKT-HP3`, `CKT-WH`): on battery only
> on solar surplus, never counted against autonomy. The HPWH is the 120 V, element-free
> PROPH80 T0 RH120-MSO, side taps on its HydroBoost riser, cord to `ED-B-WH-RC` (`notes/water_service.md` §1).
> `Circuit.start_va` sets a surge start (else 3x). Oracle: `backup_power.md` §6.

> **Door sizing, 2026-10-29 (`plans/door-sizing.md`, decisions #96-#98):** `DoorType.width`
> is the nominal leaf; the RO is published (`rough_opening`) or derived from `TRIM-STANDARD`.
> No door holds its framing since the owner's answers (2026-10-29; per-door resolutions in
> the plan): `DoorTrim.casing_width` gives one-off casing widths (D-M-BATH1, D-S-BED1) and
> `TrimStandard.uncased_doors` drops casing (D-B-CLOSET). `D-M-ENTRY` is the designated
> egress door (`egress=True`): R311.2 grades only it, on Therma-Tru's published 33-5/16" x
> 79-1/4" clear (`notes/egress_door_clear_width.md`).

> **Interior doors, 2026-11-03:** function, core, seal, relief path and hardware per door are
> in `notes/interior_door_schedule.md` (types in `plan/interior_door_types.py`). Halifax Square
> US15 house-wide; hardware bills by `DoorType.function` in `[allowances]`. Every leaf is flush
> and smooth and every type names its product (`plan/interior_door_products.py`, owner 2026-11-20);
> `D-M-MUDC` is a Johnson 138F482D bypass set (`BypassDoorSpec`: RO 2W - 1", leaf + 2 3/8").

> **Exterior door approaches rest; nothing cantilevers (owner, 2026-11-13; sill beam 2026-11-17):**
> every exterior door's `ExteriorDoorInstallation.approach_bearing` rests its approach on house
> structure and on the landing (`resolve/exterior_door_bridge.py`). D-M-PORCH, D-M-ENTRY and
> D-S-BALCONY share one package (`plan/french_door_installations.py`): ZAI5625FN + full XXXXW on a
> 1/16" self-adhered membrane pan on the subfloor, the nose on a KDAT 2x6 sill beam outboard of the
> girt band (face at the nose, 3/4" proud of the cladding, the pan wrapped to a drip), seated at its
> ends on 10" 4-ply 2x8 stacks, four HeadLOK HLGM10s a seat into the floor's 1 1/4" LSL edge rim
> and a backer behind it (`params/sill_seat_backers.py`: PORCH's LVL plies, BALCONY a rim-stock
> ply, ENTRY a rim-stock ply too since 2026-11-20; owner 2026-11-18) (`SillCourseFastening`,
> `resolve/girt_sill_connection.py`; house NDS 12.3 draft calc, no table covers an 8" side
> member): worst lateral 125.34 lb vs 145.5, Table 5 by each member's SG; the seat's rotation is
> NDS 12.4.1 combined, 0.965 at the G 0.42 pull-through (0.828 at SP). **Every TJI gable-end edge line is an LSL rim board** (`JoistSpec.edge_rims`,
> owner 2026-11-18; the truss fields' FS-M-NE north and FS-S-WEST south too). PORCH's 2 1/8" joint takes a
> removable FRP cover on a beam-face ledge (`landing="cover"`); ENTRY's landing stands 3/8" off the
> beam; BALCONY's planks stand 3/8" off it too (rear rim oversail 2 1/8", the north sister packed
> flush; owner, 2026-11-18), open, no cover. ENTRY's crest is 1.20" over the
> LVP (1.45" with 1/4"). D-B-SUNKEN's Trex tread lies on a 1/4" FRP plate over 60 psi XPS, its slot
> draining down W-SG-BRKBM's isolation joint. D-G-SERVICE keeps its UHMW pad. Oracle:
> `notes/exterior_door_sill_beam.md`. Over D-B-SUNKEN the floor's LSL rim runs CONTINUOUS as a 2-ply
> rim header (no band header since 2026-11-23), its splice 20.34" from the jamb; prescriptive on
> TJ-8000's rows, `structural.rim_header` (seat screws 0.965; `sunken_door_band_header.md`).

> **Exterior door hardening, 2026-10-25:** `plan/door_types.py` owns hardware, doubled
> jamb packs, local ccSPF and entry field finish. `notes/exterior_door_hardening.md`
> records installation, the W-M-N3 fit and open dealer items. A-601 prints the HW sets.

> **Mirrors, 2026-10-22:** `plan/mirrors.py` + `mirror_types.py` specify all nine mirrors.
> Hall bath: plain Kohler round with socketed Karlie; suite Estero unchanged; closet plain
> Hubba Pill. Only bath2 keeps an illuminated mirror, Fleurco **MHAP4236** (42 x 36, 116 W,
> centred on the vanity), own touch dimmer on unswitched GFCI-protected plug power
> (`CKT-BATH-RC`, the one 20 A circuit for every bath receptacle since 2026-11-07). See
> `notes/mirror_selections.md` and its dimensioned elevations; earlier Robern and
> wall-dimmed-halo descriptions are superseded.

> **Main powder room, 2026-10-21:** Duravit D-Code 07054500002 basin on the shared
> south wet wall HS1, 17¾ × 13⅜", 34" AFF rim, B.2 mixer, north-face 2×10 fixing block.
> INT32 outswing shifted north, basin aisle 32.365", toilet front 24.49". INT32 is
> a framed opening, not 32" clear. Existing 1½" STOS shift retained; no further move.
> Current layout and installation: `notes/main_bath1_basin_spec.md` and its SVG.
> Earlier north-wall basin descriptions are superseded.

> **Canopy band, 2026-10-26:** SB-BW-BAND is one 6x6 per bay, exactly corner to corner,
> chord → top plate, two standard open-knee KBS1Z each end on flush faces (8 total, type 1,
> interpolated to 45.868°). Connector 0.751; west column 0.536; ACE6Z head 0.552 (2026-10-28). The
> c = −6½″ 4x6 and the chevron are backups: note §8.

> **Current north entry, 2026-09-30:** `RF-BW-CANOPY` spans between two **5-1/2" x 11-7/8"
> glulam** headers on four independent 6x6 KDAT gravity posts (`EAST_POST_SYSTEM = "kdat"`;
> `"steel"`/`"cast"` remain graded alternatives). Every post has an `ACE6Z` end cap (both
> headers end flush on their posts since 2026-10-28), one `A35Z` across the beam, and a cast-in `CBSTQ66Z-SDS2` base in
> a **14"** pier (3" strap cover). The canopy braces through the tied roof diaphragm into the
> garage and through `W-BW-SCREEN`, whose 2'-4 1/8" band up to the header is braced by one corner-to-corner 6x6 knee per bay, two KBS1Z per end
> on both faces (`params/entry_band_brace.py`). Hand oracle: `notes/canopy_west_band.md`.
>
> **2026-09-11: `D-G-SERVICE` is hard in the garage's SW corner** (model opening now 6'-11"..9'-7", centre
> x=8'-3", three inches off `D-M-ENTRY`), the landing narrowed to its east jamb (3'-7" wide, piers
> at x=6'-0"/9'-7"), `ST-G-SERVICE` stands against `W-G-W` with a
> wall-mounted handrail, the stem gap under the door is closed, and
> `ED-M-ENTRY-LT` lights the entry landing. Garage +30in north; bridge composite finish 0; SL-G-STEP-0,
> pads, glazing and the six invented seat connectors retired; HP3 west in open yard.
> **2026-10-13: `D-G-SERVICE` swings OUT, hinged west, now 32in with a frame-mounted overhead stop-only (90° then, 87° since 2026-11-10), and the
> interior garage landing is gone** (R311.7.6 exception, AHJ to confirm:
> `notes/garage_service_door_outswing.md`). `ST-G-SERVICE` rises straight to the threshold and
> its stringers seat on the `W-G-S` stem; deck tie line 1 is two HL43HDG from `BM-BW-FE`. See
> notes/north_entry_structure.md (the bearing map), notes/north_entry_piers.md (the
> arithmetic) and notes/hp3_north_relocation.md.

# Catlin house — agent guide

This directory **is the state**: the house is defined by the editable plan source under
`plan/` plus the parametric modules under `params/`. Edit those; never edit `out/`
(generated). Read `brief.md` (intent) **and** `preferences.toml` (targets) before
proposing any design change. `DESIGN-LOG.md` holds the reasoning behind the numbers here
— derivations, rejected alternatives, engine bugs a rule exists to dodge. It is history,
not instruction: when it disagrees with this file or the model, it is the one that is wrong.

## Project map
- `plan/manifest.py` — plain-Python assembler (NOT editable); wires modules + params.
- `plan/storeys/{basement,main,second,attic,garage}.py` — `# haus: editable` elements.
- `plan/storeys/attic_studio.py` — `# haus: editable`, holds the west attic's
  guest studio: every new node, wall and door, `FO-A-HALL`, the three Rooms (including
  `RM-A-STUDIO`, which is `RM-A-WEST-UNFIN` moved here whole — **a uid follows the element,
  not the file**), `AL-A-STUDIO`, and the second-storey beam `BM-S-BATH-E` with its tee node.
  It feeds **two** storeys from one file, exporting `ATTIC_ELEMENTS` and `SECOND_ELEMENTS` —
  the `plan/mep_erv_*.py` precedent — because `attic.py` was already 565 lines against
  `AGENTS.md`'s 500. **What deliberately stayed in `attic.py`:** every WALL SPLIT the change
  forced — `W-A-C2`/`W-A-C2M`/`W-A-C2B`, `W-A-N2`/`W-A-N2B`, `W-A-W1`/`W-A-W1B` — so nobody
  reading a line has to look in two files for a segment of it, and `RB-HOUSE.bearing_refs`
  sits beside the walls it names.
- `plan/closet.py` — `# haus: editable`, everything in RM-M-CLOSET (three PAX frames, the
  SuperSlide wire corner, pegs, mirror, cans, switch, PAX strips); types and products in
  `plan/closet_types.py`.
- `plan/bath1_storage.py` — `# haus: editable`, three 24x24x90 SEKTION frames in RM-S-BATH1;
  types/products in `plan/bath1_storage_types.py`. Toilet centres under WIN-S-BATH-W at
  y=376"; west/centre lower 30" are open shelves, with a drawer above; east has three
  drawers. Upper VOXTORP doors match the
  kitchen. Installed height 94 1/2", depth 24 7/8" including fronts. Rail backing spans
  W-S-BD-N / -N1B. FH-S-BATH1 avoids the run, preserving its 338 W cable and about 611 Btu/h output.
- `plan/study_nook.py` — `# haus: editable`, Study 2's window seat under ST-S2A: an 18" open
  SEKTION shelf frame by the door plus three 24x24x15 SEKTION seat units with lift-up fronts on
  a 2x4 base, 19 1/2" top, under one 3" cushion held 1/2" behind the fronts. Types/products are in `plan/study_nook_types.py`. ED-S-STUDY2-RC3 is
  at 26" AFF above the seat; the mark-K reading sconce and its seat-side plain switch live in this file.
- `plan/bed_reading_corner.py` — `# haus: editable`, RM-M-BED's STRANDMON reading chair by the
  west wall (the SEKTION window seat was retired 2026-10-21). Types in `_types.py`.
- `plan/bed_desk.py` — `# haus: editable`, RM-M-BED's SE-corner desk: two 15" SEKTION/AXSTAD
  three-drawer bases on the floor (FÖRBÄTTRA cover on the north end) and a 3/4" ledger across
  the 31" knee, under one 61 1/2" x 24 7/8" (`CT-M-BED-DESK`, `walnut-counter`, 31" finished). `FURN-M-BED-DESK` is the ledger: it
  carries the chair zone and keeps the slab's hosts one run. Types in `_types.py`.
- `plan/bedroom_wardrobes.py` — `# haus: editable`, BED1-3's PAX wardrobes; types and products
  in `plan/bedroom_wardrobe_types.py`. BED1/2's doors sit 2 1/2" off module for them (accepted).
  BED1/2 each have an open 19 5/8" six-shelf frame at both ends of the L (2026-10-03).
  The east frames end at x 27'-4 3/8", with south-wall rail backing; RC4 outlets are at
  x 28'-0" (the ERV floor returns there went 2026-11-20). Heat-pump supplies stay in place. BED1's bed
  moves 1/64" east to keep its foot gap above the 18" recommendation.
- `plan/court_daybed.py` — `# haus: editable`, the court's 4-rope hanging daybed under
  FS-SG-PORCH and its four `SuspensionAnchor`s, which derive lines 003 and 006 as 3-ply 2x12
  KDAT (wet) on LUS210-3Z hangers. The ropes must stay ON authored lines: a moved line lands
  its hanger on a ledger Titen HD. Hand pass and the open ledger question:
  `notes/court_daybed_anchor.md`.
- `plan/lighting_attic.py`, `plan/electrical_attic.py` — `# haus: editable`, split off for the
  same reason (`lighting.py` was 1,158 lines, `electrical.py` 1,700; `lighting.py` itself was
  split by zone on 2026-10-31). Split
  by STOREY, which is how `plan/manifest.py` already consumes both. An editable file cannot
  `from plan import ...`, so the manifest composes; nothing imports across.
- `plan/assemblies/` (a package: materials, mixes, envelope_*, foundation, footings, site*, interior*, and `catalog.py` holding the ordered `ASSEMBLIES`), `plan/site.py`, `plan/placeables.py` — editable assemblies/site/placeables.
- ⚠ **`params/sunken_garden.py` is ~4,480 lines against `AGENTS.md`'s 500, and it is the
  largest single violation in this house.** Logged 2026-09-14 rather than fixed: the file is
  under concurrent edit by more than one session, and a 4,000-line move is the one change
  where a merge silently keeps both halves of a constant. It is a real debt and the split is
  a pass of its own, on a quiet tree. The seams are already visible and the file's own
  section banners name them — the court's structure, its drainage, the thermal-break dowels,
  the porch enclosure, the leader and gutter run. The DRAINAGE half went first (2026-09-22):
  `params/sunken_garden_drainage.py` holds the field lateral, `AD-SG-COURT`, the overflow leg,
  its sleeve and beam pipe, built on names `sunken_garden.py` publishes (`COURT_TOP`,
  `FIELD_*`, `ARCH_*`, `SOAKAWAY_TOP`). The beds and their soakaway course stay with the
  footings they sit under.
- `plan/mep*.py` — MEP *instances*, split by system so no file runs past ~400 lines:
  `mep_sleeves` (cast penetrations), `mep_drainage`, `mep_venting` (+ `mep_vent_clamps`), `mep_supply` +
  `mep_supply_devices`, `mep_supply_plant`, `mep_hvac` (System 1's conditioned-air chase,
  equipment, terminal types), `mep_hvac_branches` (its three bedroom branches), `mep_registers_<storey>` (+ `erv_balance`, the ERV split),
  `mep_electrical` (symbols), and the ERV in six files (below). All sixteen are
  `# haus: editable`. `plan/mep.py` itself is now only the four storey
  element lists the manifest consumes — NOT editable, because an aggregator needs
  `from plan import ...` and the dialect forbids it. **No `mep_erv_*.py` file can import
  `mep_erv_types.py`** for that same reason; the aggregator imports both and hands both to
  `Library(...)`.
- **The ERV is split by CAVITY, not by system** (2026-09-19), so the three level campaigns
  edit disjoint files: `mep_erv_l1` (the system header — the machine, the home-run
  argument, the routing declarations — plus the basement plenums and their six radials),
  `mep_erv_l2` (the two RM-M-MECH plenums, the thirteen FS-S-WEST radials), `mep_erv_l3`
  (the attic plenum, `EQ-S-ERV-MIX` and the FS-ATTIC radials), `mep_erv_outdoor` (the west-wall
  intake and north-wall discharge hoods and their wall penetrations), `mep_erv_outdoor_legs`
  (`DUCTS_ERV_OUTDOOR_LEGS`: `DU-ERV-OA`/`-EA`) and `mep_erv_risers` (`DUCTS_ERV_RISERS`: the
  two chase risers and the level-2 feeds; `EQ-M-ERV-MAN-SUP` is fed from below through
  `FO-M-ERV-SUP-FEED`, note §10.25). `DU-ERV-RISER-SUP`'s foot is one skewed leg 0.17" off
  `ED-B-BACKUP-ENCL`'s dedicated space and ~0.1" off `CD-B-ATTIC-RISER`: don't move it.
  `mep_erv_types` is the catalog. The split was byte-neutral: every element in
  `out/model.json` is unchanged, and only `contentHash` — which hashes the plan SOURCE —
  moved.
- `plan/electrical_grounding.py` — `# haus: editable` grounding (decision #123): the Ufer (`params/foundations._ELECTRODE`, #4 HDG in FT-B-W1 into W2; **tie and stub before the pour**), two rods at the meter-main (the root, jumpered), the PV down-lead, SPDs, the IBT and the garage's one rod (resistance to be measured; no lightning terminals or counterpoise since 2026-11-28). Parts in `plan/grounding_types.py`; basis, oracle and the rejected resistor/Faraday ideas in `notes/grounding_bonding.md`.
- `plan/smart_home.py` — `# haus: editable` doorbell, cameras, opener, EVSE, HP1 stat, alarm
  relays; types in `plan/smart_home_types.py`. Local-only HA register:
  `notes/smart_home.md`.
- `plan/drywall.py` — `# haus: editable` `DRYWALL-STANDARD` (decision #103) with its bead
  products. The four gypsum-hosted coves sit in a 5/8" shadow gap (Trim-Tex AS6010 Z bead,
  owner 2026-10-30): the board stops short of the washed wall and the resolver centres each
  leg on the reveal if it is within 4" of a gypsum face (`integrity.light_run_host`). Move a
  cove and its `emission_side` must still face that wall. Beads bill in `[drywall_trims]`.
- `plan/paint.py` — `# haus: editable` `PAINT-STANDARD` (decision #113): PT-1 walls, PT-2
  ceilings, PT-3 baths and laundry, PT-4 trim and doors; systems and BM/SW/Home Depot products
  in `plan/products_paint.py`, the one white (`WHITE`) in `plan/interior_palette.py`, basis in
  `notes/paint_selection.md`. Author `paint-wall` only where a coat sits mid-stack.
- `plan/ducts.py` — `# haus: editable` `DUCT-STANDARD` (decision #114) and its duct parts:
  1/2" w.g., round 30 ga, Versa-Grip 181 (by the gallon, 30 mil) + Nashua 324A, die-stamped elbows, Imperial spin
  collars with dampers on the plenums, saddle taps, boots by (duct, neck), 1" x 22 ga straps
  on SMACNA spacing (a strap saddle to the deck where nothing above can hang one, #121), the Broan and air-handler port kits. A new duct size, neck or branch pair
  needs a row here or `mep.duct_terminations` goes UNKNOWN. Basis: `notes/air_distribution_
  products.md` "DuctStandard". All four Broan ports are exact (2026-11-11), so the kit derives on
  each: 6-to-8 increaser (GV0772, 7" stand-in length) + 12" flex BENT at R = 1D on OA/EA (§10.28), 12" flex bent at
  R = 1D on SUP/RET.
- `plan/fixtures.py` — `# haus: editable` plumbing-fixture *instances* (so UI drags
  round-trip). Only explicit constructors in any of these — no functions/generators.
- `plan/electrical.py` — `# haus: editable` electrical service upgrade: meter, backup
  enclosure, 240V/EV/spa devices, conduit trunks, NEC 210.52 fill receptacles.
- `plan/equipment_types.py` — the equipment *catalog* (sauna heater, the three Gree
  heat-pump systems and their ratings tables, the garage heater). **NOT editable**, in the
  `plan/fixture_types.py` idiom: a type definition is never written back by a UI drag, and
  the heat-pump ratings tables need nesting and a wrapped `source=` that the editable
  dialect forbids. Split out of `electrical.py` (2,412 lines) 2026-09-18; the split moved
  `_content_hash` and nothing else in `model.json`. `electrical.py` is ~2,090 lines and
  still four times the 500-line guideline — recorded, not fixed.
- **Garage radiant heater** (`EQ-G-HEATER`): owner-selected $110 DR-238, 1500 W / 120 V,
  black carbon bar, 34.6x14x8in installed envelope, bottom 96in AFF. Factory cord plugs
  into `ED-G-HEATER-RC` on dedicated GFCI `CKT-GAR-HEAT`. `BK-G-W-HEATER` is one 22.5in
  SPF 2x6, 97.25..102.75in AFF, behind the four manual-dimensioned mounting holes.
  `advisory.wall_fixing_support` grades each hole. See `notes/garage_infrared_heater.md`.
- `plan/circuits.py` — the panel schedule (NOT editable: Circuits are schedule data, not
  geometry). Devices point at circuits via `circuit=`; `electrical.circuit_refs` reconciles.
  **BOTH MAIN-FLOOR WATER CLOSETS ARE BIDET TOILETS, AND THE ELECTRICAL FOR THEM IS TWO
  CIRCUITS THAT MUST NEVER BE GANGED.** `FX-M-BATH1-WC` is a TOTO AP wall-hung on a DuoFit
  carrier — **the carrier brand IS the bidet decision**, because only TOTO's frame carries
  the concealed WASHLET+ supply — and `FX-M-BATH2-WC` is a Carlyle II whose `AT40` suffix is
  that same readiness. Two WASHLET S5 seats ride on them (`plumbing-bidet-seats`, the seats
  only). `CKT-WASHLET-BATH1`/`-BATH2` at slots 25 and 28 feed `ED-M-BATH1-WC-RC` /
  `ED-M-BATH2-WC-RC`, one outlet each, GFCI at the DEVICE (a washlet trips a Class A GFCI
  now and then and a reset in the basement for a toilet seat is the failure mode the
  convention avoids), no AFCI (2026 210.12(B) does not list bathrooms), `load_va=1271`.
  - **Both boxes are in ONE stud bay and there is no second candidate.** `W-M-HS1` is the
    wet wall between the two baths and carries both bowls; the resolved framing leaves
    exactly one clear 2x6 cavity beside them, x 8 1/8"..15" between `stud-000` and the
    carrier's west king. Everything east is the 19 3/4" carrier bay, then the vanity at
    x=41 1/2" on the north face and the tub deck on the south. The two boxes are back to
    back on opposite faces of that one bay — a 4" device cannot be offset inside 6 7/8" —
    with ~1 1/2" of air between them. **Confirm the bay is still free of MEP before putting
    anything else in it**: today no pipe, conduit, duct, sleeve or accessory has a vertex in
    x 4"..22", y 258"..278", and the west end of a wet wall is exactly where a plumber
    reaches for a spare bay.
  - **`load_va=1271` is the published nameplate** (TOTO SS-02276 v.02, S5: 1,271 W, 1,425 W
    max), not continuous (2026-11-14; it was 0, the owner's 120.82(B)(1) coincidence reading).
    **Revisit it if anything with a real duty cycle joins these circuits.**
  - **THE WARM WATER IS THE ELECTRICITY.** An S5 heats from the COLD supply instantaneously.
    No WC in this house takes a hot run and none should — `needs` is `WATER_COLD` on all six
    and every `PR-*-HW-*` deliberately omits the WC. The heated SEAT is switched off by
    owner's choice (heated floors); it is a setting on the same appliance, so it is worth no
    line in the order either way.
- `plan/lighting_{basement,living,main,entry,second,attic,garage}.py` — `# haus: editable`
  luminaire/LED-run/control *instances*, split by zone (2026-10-31; `lighting.py` was 1,741
  lines; conventions header in `lighting_basement.py`). `living` is RM-M-LIVING (lounge,
  dining, kitchen); `main` the pantry, bedroom, study and baths; `entry` the mudroom, closets,
  north entry and hall. Every light names its switch(es) in `controlled_by`; 24V runs name a
  `psu_ref` instead of a circuit. The `ED-*-LT` fixtures still live in `plan/mep_electrical.py` — they were
  re-typed in place from the old generic `ED-T-LIGHT` so their uids (and IFC GlobalIds)
  survived — and each is one corner of a grid completed here.
- `plan/lighting_types.py` + `plan/lighting_types_decor.py` — the `LuminaireType` catalog (NOT
  editable: `frozenset` again). Letters A…Z with `I` and `O` never used (they read as
  digits); `Y` (laundry track) and `Z` (candle sconce) are taken, so **no letter is free**
  and a new type is a numbered variant of its family (`A4`, `E4`-`E6`, `J2`, `P6`, `Q1`,
  `Q2`, `U1`…). Marks must stay unique; the E-602 schedule is keyed on them. Every type
  states `replaceable_lamp` (and `lamp_base` where it has one); coloured or tunable tape
  states `color_mode`/`cct_range_k`, with `cct_k` the white channel or warm end. Also holds
  the 24V supplies and the switch types. **Every tape segment is on a Class 2 driver
  (<= 100 VA)**: the tape is unlisted, so the supply is the certified part (owner,
  2026-10-31). Coloured/tunable runs (E4, E6, W) take one 96 W HLG-100H-24A plus one
  controller per segment (`ED-T-LT-CTRL-5IN1` indoors; the garage's `ED-T-LT-CTRL-MATTER`
  GL-C-208M in a vented NEMA 4X box, 2026-11-07); split a run rather than reach for a bigger driver.
  Every HLG-100H-24A takes a RACO 232 AC splice box (`PSU-96-WE.parts`, drawn with the driver). **LED construction is derived (decision #137, `plan/led_construction.py`):** each strip type's `LedStrip` (datasheet widths; E4 12 mm, E6 10 mm, MITTLED filled as modules) builds its section, the garage W tube sits in QSG-3211 (mark E's DI-CHB-S2 is catalog-only), and the 24 V leads are derived off `LED-STANDARD` (18/16/14 AWG, 3%). **Every driver and controller must be reachable** (`electrical.led_gear_access`): the lounge/dining bank is surface-mounted on the study ceiling's east half (owner, 2026-11-17), `ED-M-BATH2-PSU` on the laundry ceiling across W-M-BA2E. Hand oracle: `notes/led_construction.md`. The
  hall cove is two straight legs (`LR-S-HALL-GAP` west to y=22'-4", `-GAP2` east to the 27'-6"
  bulkhead), drivers and controllers in RM-S-NCLOSET; a soffit run's ends snap to host edges only within 10".
- **Lighting conventions (2026-10-31 review, trimmed 2026-11-03; `DESIGN-LOG.md` "Lighting
  review", "Smart-switch reduction"):** smart switching is 10 D315S relays (`ED-T-LEV-MATTER`)
  on exterior, plant, gym and the lounge's accent/day/peninsula groups; every other
  control is plain, and a controller-fed run's paddle is a hard off left on. A ZEN32 keypad
  runs the lounge scenes (coves via their controllers); scenes live in `notes/smart_home.md`.
  Coves are RGB+CCT (E4, SLL COB ~102 lm/ft per white channel: no 12 mm RGB+CCT tape reaches
  250, owner accepts, 2026-11-07), the second-floor hall cove tunable (E6), the garage linear
  RGBW (W, white 3000 K, `color_temp` pinned warmest). Kitchen under-cabinet is IKEA MITTLED (U1; mark U the revert). A bath's night
  light is its vanity receptacle's dusk guide light (`ED-T-LEV-GFCI-GUIDE` GFNL2-W, or the
  T6525-W where the breaker is the GFCI). The conditioned basement's work light is the Q1 T8
  strip on `CKT-LT-BSMT` (off backup); mark D is the revert.
  `advisory.room_illuminance` grades average lux; `[mep.illuminance_lux]` adds the gym.
- **Lighting layout (2026-11-23 review; `notes/lighting_layout_rules.md`, `DESIGN-LOG.md`
  "Lighting layout review"):** cans sit on row lines and one pitch per zone, in joist mid-bays,
  over fixed work only; movable furniture gets a plug-in lamp (`plan/lamps.py`, types in
  `plan/lamp_types.py`, switched at the lamp, not counted in lux), but no floor lamps where a
  can will do (owner, 2026-11-24: the lounge puzzle-table day pair, a generic 2x2 in BED1-3).
  A utility room has one fixture kind, one circuit and one switch group. Kitchen rows stand roomward of
  the counter edge and >= 18" off tall faces; utility tubes run over aisles, clear of bodies,
  hung services and the garage door's reach. `advisory.luminaire_placement` grades the body,
  service and door rules; its standing findings (closet PAX faces, the mech-room plenum can)
  are knowing exceptions, commented at the fixture.
- `params/solar.py` — rooftop PV array (18 × 410 W bifacial, portrait, one row per plane at the R324.6.2
  18" hull setback, 36" pathway at the north rake; computed max fit).
- `params/roof_trim.py` — the eave water chain on RF-HOUSE's west/east eaves, stacked bottom
  to top on the deck: field membrane → PBR 5 x 4 box gutter 58079XX (level, back behind the
  eave face, 3-1/2" flange up under the eave leg) → Image II Extended Eave 52124XX (catalog
  legs-and-bends section, `resolve/roof_image_ii.py`, gated by `Material.roof_edge_trim_kit`)
  → membrane strip-in (GCP IWSDET-102 opt. 2, TL-15; 9" is provisional) → Image II pan hemmed
  round the eave lip → downspout. The gutter's place is derived, none typed: `EaveStack`
  (`resolve/roof_image_ii_eave.py`) gives its origin from the roof layers, and the engine
  sweeps it as one piece with end caps (`resolve/gutter_formed.py`). Rakes are stock
  Residential Rake 52126XX, its foot on the eave leg. The catalog lips are FORTIFIED §4.5's
  drip, graded on the **resolved** deck bearing (2.036" vs 2", thin and provisional); a fascia
  edge (canopy, garage eaves) keeps the derived formed drip (`resolve/roof_drip_edge.py`).
  RF-HOUSE has **no fascia**, so every offset is measured off the eave face. "Continuous" is
  `Material.skin_family`, not tag equality — the walls are exposed-fastener PBR and the roof
  is mechanically seamed, and they read as one skin because both declare
  `skin_family="standing-seam"`. Drop that on either and the flush edge silently reverts to
  a fascia-and-drip-edge detail nobody has drawn. The lap order is enforced by
  `packages/engine/tests/test_catlin_eave_water.py` — read it before moving any of these
  numbers. Hanger, splices, outlet fitting and snow protection are open (`plans/TODO.md`).
  Every exposed eave rib end is filled with 64032XX, the hem beaded and the leg taped per the
  2026 guide (`notes/roof_eave_rib_end_sealing.md`, `resolve/roof_eave_rib_ends.py`); the eave
  is sealed with **no secondary outlet, by decision**; the membrane holds that water, mock-up
  pending. Do not cut weeps.
  The chain is ordered in `_CHAIN_MATERIAL`, the house's one exterior dark. See
  `notes/roof_wall_eave_detail.md`.
- `typehaus/library/placeables/*.py` (inside the engine, not this directory) — the shared FixtureType/
  ApplianceType/FurnitureType *catalog*, wired in by `plan/manifest.py`. NOT editable: it
  uses `frozenset(...)`, which the dialect forbids. Type libraries stay non-editable;
  movable instances that reference them live in the editable modules above. **`plan/
  fixture_types.py` holds the selected plumbing fixtures** — `FX-KOHLER-UNDERSCORE-6032`
  (the K-1130-W1 60x32 drop-in since 2026-10-22: deck face on the shower glass line, 2x3
  knee walls at 24" o.c. under one plate, a 20x15 heater-end leaf `FURN-M-BATH2-TUBDK-AP-N`
  with the Bask outlet on HS1 behind the head; both service leaves are flush 12 mm
  Corian, 20x15 head / 14x14 foot, 1/8" perimeter reveals, concealed retainers and
  suction-cup removal pending fabricator detail, `notes/bath2_tub_hardware.md`), `FX-MOEN-ALIGN-ROMAN` (its deck filler, `FX-M-BATH2-FILLER` on the foot
  ledge, pardoned against the rim by `host_fixture_ref`; the deck narrowed to 2x3 knee walls
  the rim laps, 2026-10-21; centered Align filler and twin chrome bars, 2026-10-22,
  documented in `notes/bath2_tub_hardware.md`; one-piece Corian deck, faces and splash,
  2026-10-22, `notes/bath2_tub_deck_finish.md`) and `FX-VANITY-48-SEKTION`
  (RM-M-BATH2's floating SEKTION vanity under a Corian or equal top, `plan/bath2_vanity_types.py`), plus
  the selected lavatory assemblies in `plan/lav_types.py`: HAVBÄCK 36 / ORRSJÖN 37
  in the kids bath, two SEKTION 30 halves below one 61 in. Corian top in
  RM-S-VANITY, Chulton 30 in the suite, and SEKTION 24 / Corian in the attic guest bath and the basement bath.
  SUNNERSTA's own bar sink has its own type. Each declares basin, faucet and trap identity
  through its primary Product and role-tagged parts, and drain/hot/cold connection ports.
  `plan/bath_finish.py` selects chrome or brushed nickel Genta LX with `finish.bath_theme`;
  utility Indy faucets stay stainless and the powder room keeps B.2 chrome.
  Kohler's white Chulton drawing states one faucet hole, so it also takes 6702.
  **Selected 2026-10-24.** Setout, remaining product uncertainties, backing and plumbing:
  `notes/bathroom_lavatories_spec.md`. The 21 in. lavatory front zone is advisory;
  water-closet envelopes remain governed by Minnesota's adopted UPC.

- `params/sunken_garden.py` — the freestanding arched porch/garden structure (math OK here).
- `params/foundations.py` — house footings, garage ICF stem + slab.
- `params/north_entry_frame.py` — the north entry STRUCTURE: geometry constants, the beam
  factory, the seven beams, six piers and their footings, the four KDAT roof columns and the
  two interior posts. Publishes every constant `breezeway.py` and `plan/views.py` read, so
  the two cannot drift.
- `params/breezeway.py` — what sits on that: the landing, the four cast tiers (one placement), the
  guards, the slat screen, the seat/cap/truss-tie connectors and the annotations. The canopy `Roof` itself is authored in
  `plan/storeys/garage.py`, because a roof belongs to a storey.
- `notes/*.md` — construction detail notes migrated from the original repo.

**Editability rule (enforced):** any UI-movable element (Furniture/Fixture/Appliance/
Equipment/Register/ElectricalDevice/Door/Window/Wall/Room/Node/Stair) must be authored in a
`# haus: editable` file, or its canvas edits can't be written back. The loader raises
`loader.uneditable_movable_element` (a hard build error) if one is authored in a non-editable
## House facts that must stay true

Each section below is the building as it stands. The reasoning behind a number, the
alternatives that were rejected, and the engine bugs these rules dodge live in
`DESIGN-LOG.md` under the same section title.

### Site and the four structures

- **Current canopy, 2026-09-30:** `EAST_POST_SYSTEM = "kdat"` selects two 6x6 KDAT east
  posts; the west pair `PT-BW-CW`/`-CNW` are 6x6 KDAT in every variant and are the chords of
  `W-BW-SCREEN` (`ShearPanelSpec.chord_refs`), whose 2x4s stand flush with their west faces so the ZIP laps them and its west planes are the garage's (`SCREEN_AXIS_X_FT`, 2026-11-10). All four: `ACE6Z` end caps on the glulam,
  `A35Z` across the beam, cast-in `CBSTQ66Z-SDS2` bases (no `AB-058-10-SS`, no ACI Ch. 17 row) in
  14" piers; `axis="y"` puts their straps on the E/W faces, so the seat beams start
  `SEAT_END_GAP_IN` (0.4495") off the west columns' faces, 1/8" past the SDS heads (C2 E9); the LUS26-2Z hangs on an 11/32" filler notched round the strap (owner, 2026-11-06), 0.1055" off the beam end against note m's 1/8" (a longer beam cannot: the strap is as wide as the beam); gravity bears on the pack. `wood_roof_post` grades all four both ways; `lateral_system/RF-BW-CANOPY` grades the
  band braces, the plates' end bearing, the eave collector (6 `LTP4`), the chord hold-down over
  the FULL height (deck to base, 0.729) and the base shear on ONE base (0.815), plus the open
  front's chord force and couple and the drift N/A earned from SDC A. **The panel is read over
  its chords, 5.4375' out to out, not its 6.573' run: at the old 8d @ 6" it was OVER (1.05); it
  is nailed at 4" edges: 7/16" ZIP, SDPWS Table 4.3A's own row, 490 plf ASD, 0.388 (2026-11-18; the old
  265 plf was half the 15/32" row).** A panel whose top stops short of its collector with
  nothing authored across the band is INCOMPLETE (`engineering/lateral_band.py`). The entry's
  governing item is the landing tie, `deck_tie/FS-BW-FLOOR` 0.876 (N-S wind); the canopy's own
  is its LSTA24 end straps, `lateral_system/RF-BW-CANOPY` 0.798 (2026-11-23). Oracles: `notes/canopy_west_band.md` (band, heads,
  bases, open front, glulam) and `notes/canopy_garage_diaphragm.md` (the garage delivery).
- **North-entry snow retention, 2026-11-10:** `CN-BW-SNOW-E-1` is one continuous,
  dimensioned ColorGard 2.0 run on `RF-BW-CANOPY`'s east eave, replacing two point markers.
  Four seam-aligned S-5-N clamps, four VersaClips, three SnoClips; the clamps pass the drift
  wedge at 0.922 (`structural.snow_retention_capacity`, `notes/s5_snow_retention_review.md`
  final section); rail reactions and panel attachment remain open. South setback 7-5/8 inches satisfies the 8-inch end-cantilever limit;
  north setback 2 inches. No west-side run (`notes/north_entry_structure.md` §5).
- Four structures: house, garage (4' north gap), sunken-garden/porch/balcony concrete structure (3 1/4" south gap to the cladding), and the north-entry bridge (4' gap).
- **North entry as it stands (2026-11-14; the 2026-09-10 text is in DESIGN-LOG.md, "North entry, 2026-09-10 record").** `RF-BW-CANOPY` spans 24' between `BM-BW-RW`/`-RE`, which top out at +7'-4", the garage plate, so the two roofs are ONE plane; change either and they step apart. The canopy carries its own gravity and braces two ways, each graded at 100% of the N-S shear on purpose (owner kept the double envelope, 2026-11-14): across the joint into `RF-GARAGE` (six `LSTA24`, `CN-BW-JOINT-*`; seven `LTP4` gable clips into `W-G-S`) and, on the west line, by one `MSTA49Z` collector strap from `SB-BW-BAND` straight into `W-G-W` (G5, 2026-11-23), so the screen's chords, bases and piers carry no N-S. The garage joint is a TIE and the roofs move together; the only movement joint is at the HOUSE end. `W-BW-SCREEN` is the guard, the closure over the deck framing and a declared shear panel: WEST 7/16" taped ZIP (the garage's panel) under `corrugated-panel-24` carries the shear alone, EAST is white 3/4" MDO, finish only (`notes/entry_screen_mdo.md`). Its `alignment=face("stud-ext", offset=inch(-1.75))` keeps the west corrugated in the garage panel's plane, and both chord columns carry `within_wall` so the plates cut flush at their faces. `W-BW-SCREEN-SKIRT` carries the west sheet down over the sill and seat beams as its own element and stops 1" ABOVE the pier tops: that edge stays open, it is how the flutes drain and the bases dry. Every truss ties to its header with an `H2.5ASS` at both ends (authored). Both eaves carry the garage's fascia and a continuous trough falling north to `TR-G-LEADER-E`/`-W`; no leader at the south end, no soffit. **Six cast piers on TWO pad planes:** house side (`PD-BW-W`/`-E`/`-RE`) bottoms at -9'-11 7/16" beside the house footings, so cast them in the open basement excavation; garage side (`PD-BW-GW`/`-GE`/`-RNE`) bottoms at -7'-4", cast with the garage foundation. **The landing has ONE tier of beams**: two east-west seat beams on the piers, 2x8 joists north-south on them, `BM-BW-FE` (3-ply) in the joist plane on the RO jamb line; nothing crosses the stem into the garage. The west board ends bear on a 2-ply 2x8 nailed to the westmost joist, the rims run onto it (`params/entry_landing_edge.py`). `W-BW-SCREEN` is filed on the **garage** storey with the roof it braces. See notes/north_entry_structure.md and notes/north_entry_piers.md.
- **All six north-entry pier bases are `Pad`s** (2026-09-14, and the second half of this line was stale until 2026-09-20). `PD-BW-W`/`-E`/`-RE` are 2'-6" x 1'-6" rectangles, graded prescriptively against IRC Table R507.3.1 — their `spread_footing/` items have left the register. **The rectangle is not a preference**: `FT-B-N1`..`-N4` sit on the same plane and a 24" square reached 2 1/8" into them, a lap that was invisible while these were Footings because `structural.concrete_interference` scopes every `Pad` and only a wall-less `Footing`. **One size for all three** — three pad sizes are three rows in S-100's FOUNDATION SCHEDULE, and that sheet is one row from its schedule governing its height. `PD-BW-GW`/`-GE`/`-RNE` are `Pad`s too and have been since the garage strip footings were retyped to consolidated crushed stone (IRC R403.5): nothing is cast monolithically with stone, so the `Footing.under` argument that kept them Footings is gone along with their `cast_with`, and `concrete_interference` drops a non-concrete footing before it picks its bodies. **`_MOMENT_PIERS` is what sets a pad's THICKNESS and bottom**, not the plane: a moment pier takes `ENTRY_MOMENT_CAGE`'s base dowels and a 12" pad to develop them (ACI 318-19 §25.4.3.1, ℓ_dh 7.115" for a #5 against thickness less 3" of cover), and only the bottom drops — every pad TOP is held, which is what keeps `column_base`'s embedment and the hydrant clearances where they were. All six are moment piers as of 2026-09-20; `PT-BW-W`/`-GW` were the last two in, and the reason nobody noticed they were missing is `BM-BW-SCSILL`. (→ notes/north_entry_piers.md §6)
- **A post that carries only a ROOF is now reached by `structural.deck_footing_size`** (2026-09-14). `_roof_borne_posts` converts a post's roof-footprint share into R507.3.1's deck currency — `(10 + design snow) / 50`, **1.674** here — and hands it down the post chain, so `PT-BW-CW`/`-CNW`'s canopy share lands on the piers under them. **`PT-BW-RE`/`-RNE` were invisible before this, not light**: they carry `BM-BW-RE` and no deck, so no deck's post list held them. It is **not** a restatement any more (2026-09-18): the rule is `engineering/pier_basis.landed_roof_tributaries`'s and the check reads it through `checks/structural/_engineering.py`. Checks may import engineering; the copy was unnecessary, not forced, and it had drifted twice over — it knew nothing of `_rafter_fields`, and it scaled at the 50 psf **ground** snow while `BM-BW-RE` overhead was designed at the authored 73.7 psf drift.
- **A pad carries its own weight and the shaft on it, net of displaced soil** (2026-09-18). `deck_footing_size` adds both as equivalent R507.3.1 tributary; `engineering/soil.displaced_soil_credit_lb` credits back the soil the pad replaced at the low end of the 110–130 pcf band, because a presumptive allowable is a **net** pressure. Gross was what put `PD-BW-RE` 1.5% over an allowable it is not over. Every house-side pad passes at one size, so S-100's FOUNDATION SCHEDULE stays one row.
- **The soil class is PRESUMED and every record now says so** (2026-09-22). `Site.soil_basis=SoilBasis(provenance="presumed", …)` in `plan/site.py` is the provenance of `soil_class="GM"` as a field, the mirror of `SubgradeModulus.provenance`; `checks/soil.site_soil_basis` reads it (**no profile fallback** — a profile's class is regional by construction) and `checks/run` threads it to `EngineeringContext.soil_basis`. Every calc that reads an IBC 1610.1/1806.2 row off the class carries `Quantity("soil_presumed", 1.0)` and prints "THE SOIL IS PRESUMED, NOT MEASURED", so the calc package's gap register section D lists all 22 (was 6, the `n_h` rows alone). **Provenance is never arithmetic**: no `BASIS_VERSION` moved and no graded ratio moves when the flag flips (pinned in `test_segmental_wall.py`). A geotechnical investigation on this parcel is the only thing that clears it. (→ DESIGN-LOG.md, "Site and the four structures")
- **`BM-BW-RW`/`-RE` are 5-1/2" x 11-7/8" treated glulam since 2026-09-30** (the 2026-09-12
  refusal is reversed). The reason is the joints, not bending: an AC/ACE cap is published for a
  5-1/2" beam on a 6x6 with a lateral row along the beam (ESR-2604 Table 3), and the flush faces
  carry the band's paired KBS1Z. They are treated DF, 24F-V4 (Rosboro Treated X-Beam,
  `BEAM_GLULAM_TREATED_DF`, 2026-11-20; the treated SYP line stops at 5-1/4"), and `roof_beam`
  grades them so, wet (`engineering/roof_beam_glulam.py`), bearing on the post governing at 0.326;
  `steel_post` reads the header's G off its material. The balcony beams stay SYP 24F-V5M1. Since 2026-10-28
  each header runs post face to post face (the ACE6 end cap wants the whole post at both ends);
  the bearing run is inset 3/4" at the south so truss 1 sits wholly on the beam, and the
  canopy's `edge_overhangs` are 1 3/8" south and 6 1/8" north. The rake did not move. (→ DESIGN-LOG.md, "Site and the four structures")
- **Every wood-on-concrete beam seat is a drained STANDOFF, never a sill gasket** (owner, 2026-09-12) — ten of them, six at the north entry (`CN-BW-STDF-*`) and four in the garden (`CN-SG-STDF-*`, the balcony corners), all `SS316-SHIM-35` packs holding a 1/2"-1" gap — **cast 3/4" low since 2026-10-31, so the pack is a modelled solid** (`params/column_heads.STANDOFF_PACK_IN`; its HETA20Z straps are field-trimmed at the beam top, `AN-BW-HETA-TRIM`/`AN-SG-HETA-TRIM`) — and **not one grout island** (`PIER_CONCRETE_12` carried one until 2026-09-12; retyping `PT-SG-COL` on 2026-09-10 rode it over to `PT-BW-RE`/`-RNE` rather than closing it). The cast-in `HETA20Z` pair beside the pack is the **TIE**, never the bearing — two parts, two jobs. **Every column-head tie is a cast-in `HETA20Z` pair since 2026-09-21, never an `HGAM10`**: Simpson requires the HGAM's Titen Turbo screws kept out of the exterior environment, and all eight joints are exterior. Backups, ranked, with the open pour-day items: `notes/column_head_connector_options.md`. `BM-BW-RW` never touches concrete at all: 6x6 KDAT posts through `ACE6Z` caps on cast-in `CBSTQ66Z-SDS2` bases. **No IRC provision requires a barrier or a standoff at this joint** — R317.1 item (2) needs a foundation wall AND under 8" to grade, R317.1.2 is embedment, and R317.1.4 governs wood COLUMNS with 1"/6"/8" projections that *relieve* the treatment requirement rather than impose a clearance; a treated beam on a concrete column top satisfies R317 with nothing added. A closed-cell gasket would be the wrong part: it is a capillary break for a plate bolted tight to a slab, and at an exposed joint it becomes the water-holding layer. Wicking is not the mechanism that governs either — capillary rise is bounded by evaporation at 100-480 mm, and nothing here is within reach of it: the north entry's pier tops stand 18 1/2" above grade, its canopy columns 9'-2 3/4", and the garden's four corner columns stand on the court walls' tops, a storey above the court floor. What wets a seat is rain standing on the pour and end-grain uptake where a beam END lands there, which is `BM-BW-RE`'s south end; the wash, the drip lip and the gap are aimed at that. (→ DESIGN-LOG.md, "Site and the four structures")
- **Grade is 2'-10" below the main floor.** **Datum is the TOP OF JOISTS, not the finished floor** — main-floor FFE is +3/4", so a slab landing there needs an explicit `top_elevation` (`params/main_deck.py`).
- Basement storey is at -9'-1 7/16", independent of grade. Pour is exactly 8'-0"; clear height 8'-0 15/16" under the joists and trusses, one plane (decision #112). `code.R305_ceiling_height` DERIVES this, not `Storey.default_ceiling_height` (still a fictional 9'-0") (→ DESIGN-LOG.md, "Site and the four structures").
- Grade-dependent: garage + foundation, bridge's frost pads/piers, hydrant bury, sunken garden floor, nine perimeter spot elevations, both impervious surfaces. `SITE_GRADE` lives in `params/foundations.py`, repeated as a literal in `plan/site.py`; `plan/manifest.py` asserts the two agree.
- **Garage storey datum is not the garage floor.** Walls bear on the ICF stem at `GARAGE_STEM_REVEAL` (1'-10") above grade → `garage` storey at -1'-0"; the slab pours at grade (1'-10" lower), absolute `Slab.top_elevation`.
- **`SL-G-FLOOR` falls 1/8"/ft north to the overhead door** (decision #138, design review §8): a constant 3 1/2" pour, `top_elevation` (-2'-10") at the door line, ~2 7/8" higher at the south stem. Garage placeables seat on the floor where they stand; ceiling mounts stay on the door-line datum.
- **RM-B-SAUNA's floor dishes 1/8"/ft to `FX-B-SAUNA-FD`** (decision #148, `SL-B-FLOOR.drain_dishes`): a level rim flush with the gym, the dish only over the east aisle (x 179 1/4"..203 1/2", y 21"..90 3/4"), 0.657" low at the drain (196", 84"). The rim is the pour's edge, so `FT-B-S2`'s south 11 3/4" and `FT-B-CS`'s east 6 1/2" stay level; the decks stand on the rim. `PR-B-SAUNA-FD-DROP` starts at the dish face. See `notes/sauna_shower_basement_detail.md`.
- Sitting on the garage floor must be explicit: `D-G-OVERHEAD` carries the plan's only negative `sill_height`; the ICF stem gaps there (open-ended `N-GF-N-DRE`/`-DRW`) and `SL-G-FLOOR` runs out to the door line. **No grade beam since 2026-09-23** — nothing bears on the opening, the header carries the roof to the piers. The open U is why every `W-GF-*` names `interior_room="RM-GARAGE"`: without a closed loop the winding falls to +1 and the stem builds inside out.
- `D-G-SERVICE` threshold stays 0'-0" with the bridge deck (`+1'-0"` sill); the drop is five equal 6.564" risers inside (the foot derived off the falling `SL-G-FLOOR`, `foot_on`, 2.46" over the door line; decision #138), topping at the +1.2835" threshold crest (unit seated on the pan, 1/2" head gap after the 3/4" seat, 2026-11-06; MMI crest still a supplier hold) (`ST-G-SERVICE` KDAT, flush to the stem's finished face at x=6'-11 5/8"; `RL-G-SERVICE` wall-mounted on `W-G-W` on `BK-G-W-RAIL-TOP`/`-MID`/`-FOOT`). The flight rises straight to the threshold with no top landing (the door swings OUT; R311.7.6 exception, `code.R311_7_6_door_at_stair_head`), its stringer heads seated on the `W-G-S` stem (`STAIR_SEATS`); `SL-G-STEP-0` and `FS-BW-GARAGE` are both retired. **The stem does NOT gap under this door** (since 2026-09-11): `W-GF-S-DR` is full stem with its nodes pinned at x 8'-3"/11'-9" as a fossil, so `SP-GF-S-HYD` keeps its host.
- **No guard on ST-BW-ENTRY; no posts on RL-A-FLIGHT-SKIRT (2026-11-15).** The tiers are walled and under 30", so `RL-BW-ENTRY` is only R311.7.8's rail: a postless EZ Handrail wall rail on `W-G-S` (`RAILING-EXT-ALUM-HANDRAIL`, returns on `BK-G-S-RAIL-FOOT`/`-HEAD`, the head clear of D-G-SERVICE's casing and leaf). `RL-A-FLIGHT-SKIRT` is a painted 3/4" poplar board, `mount="panel"`, `rail_count=0` (`RAILING-INT-SKIRT-PANEL`), cut level 1/8" under CEIL-RM-S-STUDY2 (`panel_top_elevation`) and running east to `RL-A-FLIGHT-GUARD`'s newel at x=27'-1 1/2". That newel stands under the study ceiling and shares no station with `RL-A-STAIR`. DESIGN-LOG, same date.
- `Stair.floor_opening` is optional (a rise states directly via `base_elevation`/`top_elevation`) — but `structural.stair_riser_uniformity` and `code.R311_7_8_handrail` iterate `model.stairs`, so slabs instead of a `Stair` draw NO riser/handrail finding.
- Garage plates are 8'-4", not 8'-0" — the door climbed 4" when the storey dropped, and the plate height is set by `D-G-SERVICE`'s rough head and the truss heels alone: its head is an R602.7.4 flat 2x6 nonbearing nailer since 2026-10-31 (the old 3-ply LVL ran 2" into the plates; `integrity.header_under_plate`). `D-G-OVERHEAD` is the garage's one beam, a 2-ply 14" LVL (K7).
- Emitters/placeable resolver read `resolve/room_floor.py::room_floor_elevation` for garage heights, not storey elevation — enforced by `test_catlin_contract_m3.py::test_garage_overhead_door_opens_from_the_slab_at_grade`.
- **ICF stem and wood wall are coplanar outside.** `GARAGE_Y_SOUTH`/`NORTH` (`plan/storeys/garage.py`) is both the sheathing plane and the stem's EPS face (walls `sheathing-ext`, stem `concrete-ext`+`GARAGE_ICF_EPS` offset) — layer NAME is the alignment key, so a sheathing swap is also an alignment edit or the wall silently misplaces. Only 7/8" of the corrugated panel projects past. **The garage sill is a 2x8 PT set flush with the studs' outside face** (`FramingSpec.sill_member`; 2026-10-31): 5 3/16" of its 7 1/4" (72%, behind the 7/16" ZIP) bears on the 6" core, where a 5 1/2" sill bore 3 5/8" (66%) and `structural.sill_bearing_on_core` FAILs it; a 1 3/4" ledge stands inside under a PVC (never aluminium) curb-cap flashing, and the stud length is unchanged (still 1 1/2" thick). A 2x8 is outside ESR-2555's MASAZ, so the garage takes 1/2" cast-in bolts with 3"x3" washers 3 9/16"-4 13/16" in from the sill's outside edge (middle third and core, R403.1.6; printed on S-103). **The garage has no STHD** (owner, 2026-11-20): its stud face stands 2 9/16" inside the core's inside face, so a strap would need a jog no figure prints. No code asks for the three corner straps (R602.10.7 returns; R602.3.5 item 1.2, 89 plf), and the house rule places one only where it rises plumb. BWHD-SW and BWHD-S-DR are an **HTT4** on the end stud over a cast-in **SSTB16**, rod 1 5/16" off the stud face and 2" off the core's outer face (1 3/4" min): 2,580 lb, `structural.anchor_rod_hold_down` (`notes/sthd_esr2920.md`, "The garage, 2026-11-20"). Move a garage panel end and its rod moves with the stud face.
- Do not fix alignment by moving stem nodes — `resolve/stacking.py::_axis_match`'s 1/2" tolerance would silently drop the whole foundation-to-framed stack.
- `FT-GF-*` follow the stem via `Footing.center_on="wall"`, not the node line.

### Shell: framing module and envelope

- **Wall bracing is prescriptive IRC R602.10, Method CS-WSP on every line** (2026-09-22,
  decision #79; `plan/braced_walls.py`, `notes/wall_bracing_layout.md`). 67 panels — 26
  main, 32 second, 9 garage — each one a full-height run between openings, measured off the
  resolved model. **The dwelling is TWO STORIES and the count is derived**: the basement is
  an R404 concrete box and the attic is an R325.6 habitable attic whose east and west sides
  are rafter plates, so neither carries a braced wall line. **The attic still costs
  something** — the eave-to-ridge factor is measured from the second storey's top plate to
  the ridge (11'-3", the 15-foot row at x1.15 / x1.30), not from the roof's own 9'-4" eave.
  Since the dining triad (2026-11-16), main E1 has 14'-9" provided against 12'-7" required
  (the smallest margin); every line clears.
  - **Two factors are the ones to watch.** Table R602.10.3(2) item 6's **x1.40** IS taken on
    the second storey's south and west lines, because the plant room's PVC liner is not
    gypsum — line `W-S-S1`/`W-S-W4` in gypsum and both lines drop from 10.37' to 7.41'.
    Item 8's **x2.00** (horizontal blocking omitted) turns on the sheathing layer's
    `sheet_length` against the plates: **unstated is UNKNOWN**, and at 8-foot sheets FOUR
    lines FAIL (main E1 0.78, main S1 0.77, second S1 0.82, garage N 0.94). **The house
    is 4x10 15/32" 4- or 5-ply CDX (not OSB: it dries only inward once foamed), the garage 4x9 7/16" taped ZIP**
    (owner, 2026-09-22; `notes/wall_bracing_layout.md` §4). Item 5's x0.80 hold-down credit cannot be taken at all — it is published for the
    intermittent methods, so the NE corner's devices buy an end condition, never length.
  - **The main NE corner carries two 800-lb devices** (owner, 2026-09-22; R602.10.7 end
    condition 5): `CN-M-BWHD-NE-N`/`-E`, STHD14RJ cast into the basement wall top, because
    WIN-M-KIT-E and WIN-M-KITCH-N sit 2'-7" off the corner and leave a 17" sliver instead of
    a 24" return. **The standing alternative is to move those two windows 16" INBOARD.**
    **Never move them toward the corner** — that is the one direction with no answer. The
    second floor's DTT2Z pair (and its DF-L posts) went with WIN-S-BED3-N on 2026-11-16:
    both upper lines now run sheathed into the corner.
  - A `RoughOpening` no larger than **24" x 24"** is a service penetration and does not
    split a panel. No code section states that threshold; AO-M-ERV-OA, AO-S-ERV-EA and
    AO-M-PORCH-HYD depend on it.
- 36'x36' at sheathing; everything on the 16" o.c. module; exterior walls carry
  `alignment=face("sheathing-ext")` as the vertical datum (#43). Side-wall stack is 2x6
  throughout — one `EXT_2X6` on main, second and attic. Main-storey exterior and x=18'
  centreline studs are LSL via `layer_materials` `stud` -> `lsl` (stud line only, bills
  `2x6:lsl`); upper storeys dimensional 2x6 SPF.
- It is a CATLIN TRUSS WALL outboard of the sheathing, ONE girt tier: 4" ccSPF crossed only
  by the blocks, then the block's proud 1/2" as a continuous vent gap, then one tier of flat
  horizontal KDAT 2x4 girts at 24" o.c. in free air, then the panel. Each crossing: three
  loose 3-1/2"x3-1/2"x1-1/2" KDAT offcuts stacked to 4-1/2" over every OTHER stud, clamped
  by one 8" FASTENMASTER TIMBERLOK (TLOK08) through girt + block + sheathing, 1-1/2" into
  the stud (a door's sill beam seats: HeadLOK HLGM10 into the floor's LSL edge rim and its backer). There is only ONE tier — do not add a second inner one; the foam needs no
  backing (ER-859 §3.3.4.2.2, 7-1/2" vertical) (→ DESIGN-LOG.md, "Shell: framing module and envelope").
- **AN INTERIOR PARTITION'S FRAMING STOPS 3/4" CLEAR OF WHATEVER IS OVER IT** (2026-09-19) —
  the rafter soffit in the attic, the joist or SIP soffit everywhere else — and a Simpson
  **SDPW19600 DEFLECTOR** screw spans that gap: braced laterally, RELEASED VERTICALLY, so the
  deck deflects onto nothing and no partition becomes a prop. 58 walls, 188 screws, one per
  crossing (24" o.c. under a parallel member; one blocked bay per module between them — and
  **that blocking is billed nowhere**). The part is the 6"/0.195" one and NOT because 6"
  reaches: Simpson publish the 5" SDPW14500 for a single 2x or a built-up plate to 2-1/4"
  and the SDPW19600 for the DOUBLE 2x this house frames. T-40, not T-25; 3/8" predrill
  through the plate only.
- **TWO TOPS, AND ONLY THE FRAMING ONE MOVED.** `plate_top_z_m`/`top_z*_m` are the framing
  and belong to `resolve/partition_top.py`; `z1_m` is the BODY — the gypsum bill, the stair
  enclosure, the wet wall a riser climbs — and stays with `resolve/platform.py`. Cutting the
  body at the joist soffit too costs four FAILs (`code.R312_1_1_stair_open_side` on `ST-S2A`,
  `mep.wet_wall_occupancy` x3). Do not re-collapse them; `tests/test_partition_top.py` says
  so out loud.
- THE SCREW IS CHOSEN ON THREAD, NOT LENGTH (2026-09-12). The CLAMPED STACK is 6.0" — girt
  1-1/2" + block 4-1/2"; the 1/2" ply is nailed to the stud and is NOT a member being drawn
  together — and plain shank has to span it. TimberLOK threads 2" (ESR-1078 Table 1A) and
  clears it exactly. The SDWS22800DB this wall carried until 2026-09-12 does NOT: every
  SDWS22 of 5" and longer threads 3" (IAPMO UES ER-192 Table 1), so 1" of thread stood
  inside the stack and jacked the girt off its blocks. **Never substitute a screw here
  without reading its thread length.** The part is authored on the girt band's `FramingSpec`
  (`standoff_fastener_*`), and the takeoff bills exactly it.
- THE SCREW IS THE ONLY LOAD PATH per crossing, no second tier, no nail. Since 2026-11-23 a
  PRESCRIPTIVE read of ESR-1078 (`structural.girt_fastening`, every girt wall; no engineered
  item left on these walls): D + 0.6W with prying, girt wet (C_M 0.70) at C_D 1.6, head
  pull-through governing at 0.842; LSL walls read withdrawal by NDS 12.2-2 at ESR-1387's SG. Mark the stud line across
  the girt face as it's laid: the screw is blind through 6" of wood into a 1-1/2" target,
  invisible once the foam is on — inspect the pattern before the sprayer arrives. Head seats
  FLUSH; a head that will not pull down means the wrong screw.
- There is no WRB — the foam is air/water/vapour/thermal; `plan/transitions.py` names
  `spray-foam-ext` as the water/thermal plane. **THE FOAM IS ENVERGE ONEPASS HFO, IAPMO
  ER-859** (owner, 2026-10-21), selected because its report lists WRB (§3.5, ≥ 1.5"), which
  closes the water-plane approval. It stays a PERFORMANCE SPEC (owner, 2026-09-16):
  `notes/ccspf_spec.md` §1 is the requirement, §2 the qualifiers (also Heatlok HFO High
  Lift, SealTite PRO HFO; OPTIMAXX unread), §2a everything rejected. The one that cannot
  slip: **≥ 4" per pass by the evaluation report**, or the wall needs a cooling wait or a
  second visit. Heatlok HFO *Pro* (2"/pass) and Corbond IV (ER-146 lapsed 2026-07) do not
  qualify. Spray only at
  60-80 F on dry (< 16% MC) sheathing, as two back-to-back passes in one visit (1" picture-
  frame pass, then 3"); one 4" pass is acceptable. **Never a sub-1" flash coat** — Huntsman
  and JM both say it under-cures and loses adhesion. **A substitute reopens the WRB item**:
  no other qualifier lists WRB in its report (ESR-4073 and ER-565 do not, whatever Huntsman's
  literature says), so its water plane is a Minn. R. 1300.0110 alternate-approval request
  (notes/catlin_truss_engineering.md §9). WALLTITE LWP (ESR-2642 §4.5) IS WRB-listed but
  2"/pass: the fallback if OnePass is unavailable (ccspf_spec.md §2b).
  Wood and the screw pass happen on the FLAT wall before tilt; fillet the foam against the
  block sides (BSI-048), never butt square.
- Everything outboard of sheathing is KDAT — one BOM row, plus `3-2x4:kdat` for the block.
- **Treated-wood fasteners are counted** (decision #105): KDAT and treated glulam take 304 SS
  `S10ACN` (`Project.treated_framing_fasteners`, an allowance off R602.3(1)), `pt-syp` sills the
  HDG A153 default; every ZMAX/HDG/stainless connector bills its schedule's nails (SSA8D,
  SSNA10D, SSA10D, HDG 8d/10d/16d, SD9112); RF-HOUSE's deck is RSRS-01 ring-shank at 4" o.c.,
  the garage/canopy decks 8d HDG 6"/12" (the canopy's blocked edges too, off its `DiaphragmSpec`)
  and W-BW-SCREEN's 7/16" ZIP 304 `S8ACN` at 4" edges.
  **Every authored schedule is counted (decision #147):** walls bright 8d at 6"/12" off
  `plan/framing_standards.WALL_SHEATHING_NAILING`, subfloors glued + WSV212S off `SUBFLOOR_FASTENING`,
  PVC trim and the Trex box sides off `Material.trim_fastening`, the HL angles' bolts and lags
  derived from the grip (`notes/hl_site_bolts.md`). S-001 lists only the special ones.
  Blocks are on the STUD module, every OTHER stud, at 32" from the wall's LAYOUT LINE (girts
  run their own 24" module) — 32"x24"=5.33 ft2 is the crossing tributary in
  `notes/catlin_truss_engineering.md`. Block phase is solved for 32", not 16" — reusing the
  stud phase puts half a facade's segments on the wrong parity.
- **The 2" cavity breathes in at the base, out at the N/S band, and drains at every head**
  (2026-10-29, decision #99; `notes/metal_trim_kit.md` "Wall base stack", "Band outlet",
  "Closure inventory"). Base: K2 Z → a 2"x2" perforated aluminium inverted U on the pan →
  steel base trim with its foot raised 1" (S+1", EPDM where its leg laps the U) → the panel
  end on a perforated strip (no pads); the starter girt and blocks start at S+2-1/4", so no
  KDAT touches aluminium. Net free area 83 cm2/m (DIN 18516-1: 50). Heads: a steel K6 cap
  floors the cavity over every metal-wall window and laps the 58114XX by 1"; the panel end sits
  on a strip; heads are NOT outlets. Band: a 1" outlet strip under the Transition Trim at
  +10'-5 1/2" (77 cm2/m); the upper panel hangs 1/4" over the trim's shelf on no strip (BBD75 p.40). At the four mixed corners the band ends 1/16" short of the BBD75 side's C-Closure, under the corner leg that rides the C (`resolve/cladding_trim/corner_closures.py`). All DERIVED (`resolve/rainscreen_closures.py`, `rainscreen_strips.py`,
  `opening_head_cap.py`), graded by `integrity.rainscreen_cavity`, billed in `[bug_screens]`.
  Sills, eaves, rakes and corners stay closed; jamb buck returns are a hold point. **The top
  stays closed: the roof deck oversails to the girt face**, pinned by
  `test_rainscreen_closures.py`. Clip it back to the sheathing and the whole cavity opens into
  the eave.
- Girt course module counts from the SILLS' datum (the storey datum), phase ZERO
  (`course_datum="framing-base"` + `course_offset=inch(0)`), not the wall base and not the
  plate, which stands 3/4" higher on the subfloor (decision #110): the story pole reads
  23-1/4" + 24k off the plate. One module
  runs unbroken from wall base through the gable rake, breaking only at a starter (band
  bottom), a top course (level wall), and a rake nailer (gable's raked top, field one board
  clear).
- NEW-OPENING RULE: head on a 24" multiple above the storey datum (24/48/72/96"; 3/4" less
  above the sole plate), or sill 3-1/2" above one — this phase is the only one keeping every bay ≤24.00"
  (`structural.girt_course_spacing` FAILs otherwise) (→ DESIGN-LOG.md, "Shell: framing
  module and envelope").
- Windows are OUTIE, mount plane 6" out from sheathing on the outermost furring layer's
  outer face (derived, never authored, so unaffected by cladding-depth changes).
  `structural.truss_wall_opening_support` keeps every RO jamb within a flange's bearing of
  wood.
- **No membrane laps onto the foam at an opening** (2026-10-30, decision #102): the foam face
  there is the back of the 1/2" slot behind the KDAT posts. A pre-foam "raccoon" on the buck's
  wall side, front edge and a 4" sheathing band goes on before the posts, and the foam laps it;
  posts take a 2" band on the outer face only; the pan's drip coat runs the sill course face and
  underside (`resolve/opening_raccoon.py`, `notes/opening_flashing_spec.md` §3). Never wrap a girt.
  Metal stands on the membrane, never behind it: the trim sweeps off its bearing face, the sill
  upstand rises to the unit, and every window pan (garage too) tucks behind the sill trim (2026-11-16).
- Cladding faces are derived off sheathing in `params/cladding.py`: E-W (PBR) 7.25"
  (`_WALL_OUTBOARD_IN`), N-S (board-and-batten) 6.75" (`HOUSE_NS_OUTBOARD_IN`, read by
  `HOUSE_CLADDING_Y_FT` and `sunken_garden`'s `house_ext_layers_in`). The court's north line
  is the brick face less 3/8" (-10"), not a gap off the cladding. Exterior devices in
  `plan/electrical.py` still need checking by hand.
- The Swinburne truss (vertical `laid="edge"` framing) is one swap away:
  `resolve/framing/truss_frame.py` sits behind its own predicate, the girt frame is a
  sibling on `standoff="block"`, and the old layer tuple survives verbatim as
  `EXT_2X6_SWINBURNE` (referenced by nothing) — revert steps in
  `notes/outie_window_truss_detail.md`.
- R-value card reads R-43.5; honest is ≈R-39.8 wood-only / ≈R-37.9 with girt screws counted
  (blocks are framed, not a `CavityFill`; girt credited its own R though outboard of the
  vent gap). `wall_r=40` is met wood-only (39.85) and 2.1 short with fasteners in — don't
  read either number as the other. See engineering note §7, §7.1.
- Stud bay is FIBREGLASS, not mineral wool, EXCEPT tub deck, saunas, plant rooms, and
  `_GARDEN_FRAMED_STUD` — do not sweep those next time (list in `plan/assemblies.py` above
  `EXT_2X6_SWINBURNE`).
- **Wall board policy (2026-10-23).** Walls are 1/2" regular (`INT_2X4_PARTITION_HALF` and its
  siblings, `*_HALF` in `library/assemblies/partitions_half.py`). Ceilings stay 5/8" (rafters
  and trusses at 24" o.c.). The walls that keep 5/8" are the ESS closet (advisory owner rule),
  `W-B-STR`/`W-B-STR3` (Type X, R302.7, "do not retype it back"), the garage walls and the
  `gwb-stem` band, and `FO-S-STAIR`/`FO-M-STAIR`'s `gwb-well` linings (the joist clip is struck behind them).
  "Regular" means standard weight, never lightweight (UltraLight) board.
  Upgrade boards are all 1/2" and are swapped by material only: `gwb-ar` on hall and stair faces
  and in the mudroom, plus RM-S-BED1/2/3 faces (2026-11-28: lower 48" on BW1-BW4, full height on SS2 and the exterior linings, where a band breaks window returns; not BD1/BD2) (a supply-yard item: 1/2" standard-weight regular or Type C is an accepted
  substitute where it is not readily stocked at a reasonable price); `gwb-mr` on bath faces and the laundry (BATH2's two closed shower walls are DensShield glass-mat, `gwb-glass-mat`, 2026-11-06); `gwb-c` (Firecode C) on solid acoustic walls and the staggered `_X_HALF` partitions.
  STC upgrades go only where `advisory.acoustic_adjacency` finds a sleeping room sharing a wall
  with a noisy room and no door between them. Resilient channel is dropped on the door walls
  (undercut doors leak more than a channel saves). Bath ceilings are 5/8" mold-resistant via
  `Room.ceiling_lining`. Owner's rule and the reasons: DESIGN-LOG.md, "Wall board policy (2026-10-23)".
  W-S-BD1/BD2 stay 5/8": IR-761's 1/2" Type X + channel build tests 43-46, under 45 at its lowest run (2026-11-28 amendment).
- `INT_2X4_PARTITION` has NO insulation. Exception: `W-S-SS2` uses `INT_2X4_RC_HALF` (resilient
  channel, STC 42 cited) instead of a batt.
  - Rated STC 34 (USG SA924/UL U305/U314) at 16" o.c. — do not difference against the old
    insulated 36; different test series. Card over-reports it too: no `CavityFill` means
    `analysis._layer_rsi` bills the stud layer as solid SPF (R-6.4 vs honest ~R-2.5-3),
    harmless only because `INT` excludes it from `mn_energy` — never quote the card here.
  - Knowingly left uninsulated (fix, if wanted, is a retype to `INT_2X4_RC`, not a batt):
    `W-A-BATH-S`, `W-M-HS3`. `W-M-HS3` (laundry ↔ living) is a decision, not an oversight
    — see DESIGN-LOG.md, "The laundry is not acoustically treated".
  - **`W-S-SBS`, `W-S-BW1`, `W-S-BW2`, `W-S-BW3` and `W-S-BW4` are plain 1/2" partitions
    (2026-10-23).** Each has an undercut door into the hall, so the channel's STC does not
    reach the room. `W-S-BD1`/`W-S-BD2` keep the 5/8" `INT_2X4_RC` (cited STC 48), the only
    cited channel wall that clears 45; the 1/2" channel cites 42.
  - **`W-M-BDN1` returned to `INT_2X4_PARTITION` on 2026-09-30.** The ensuite serves this
    bedroom's occupants; removing the channel avoids a 1/2" face step where it meets
    `W-M-BDN2`. Its bathroom face and the 3 1/2" plumbing cavity remain in place.
- `INT_2X6_BRG` (now `INT_2X6_BRG_HALF`) has an EMPTY cavity and no channel. Two segments of
  it stand between a sleeping room and something noisy: **`W-S-C2C`** (RM-S-SUITE ↔ the second
  storey's east rooms) and **`W-M-C2`** (RM-M-BED's line continued north past N-M-C1). Both are
  accepted gaps (2026-10-23): their faces carry `gwb-mr`/`gwb-ar` swaps, not a channel, because a
  channel would step a face in the open where neither has tees at both ends (see DESIGN-LOG,
  "Wall board policy (2026-10-23)").
  - On `W-S-SS2` the channel must stay on the NORTH face: the south face carries ST-S2A's
    stringer ledger/handrail and a void boundary `attic.py` defines off it; moving it south
    leaves 35-1/2" against R311.7.1's 36".
- Cladding split by orientation: `board-batten-24` (1,678.3 SF, Metal Sales **BBD75-1212**,
  24 ga concealed DIRECT-fastened PVDF, **12" net coverage**) on the 20 east-west-facing
  walls; **`pbr-panel-24`** (1,416.6 SF) on the rest. The north and south walls select
  BBD75 assembly variants in `plan/assemblies/board_batten.py` (→ DESIGN-LOG.md,
  "Shell: framing module and envelope").
  - **Every metal face on the property is 24 ga PVDF Linen White (81) since 2026-09-14**, and
    the gauge is not a preference: at Metal Sales PVDF *is* a 24 ga product (the 24 ga colour
    guide is the PVDF palette; the 26 ga guides are MS Colorfast45, which is SMP), so the
    authored "26 ga PVDF" on the E/W walls and the garage was probably not a purchasable
    combination. Secondary reasons: hail (Twin Cities corridor, insurers exclude cosmetic
    denting, 24 ga dents and oil-cans less — gauge has ZERO corrosion effect) and one colour
    on every face, which also neutralises St Paul §63.110's advisory on street-facing
    materials. Linen White is the highest SRI in the Metal Sales line — SR 0.73 / TE 0.86 /
    **SRI 89** — which is the point: bounce daylight into the tree-shaded rear gardens.
    Caveat: SRI is NIR-weighted, no visible LRV is published, and it is NOT a low-gloss
    colour. **Two new house-local tags, `pbr-panel-24` and `corrugated-panel-24`**; the 26 ga
    rows stay at 0 SF as documented reverts. Tags read the GAUGE, which is why they had to
    move and `board-batten-24` did not.
  - Thickness stays 1-1/4" — LOAD BEARING for the same four consumers listed above
    (`_WALL_OUTBOARD_IN`, `HOUSE_CLADDING_Y_FT`, `house_ext_layers_in`, `plan/electrical.py`).
    `skin_family="standing-seam"` must stay on BOTH panels or the flush zero-overhang edge
    reverts to fascia-and-drip-edge on all four edges. `exposed_fastener` is deliberately
    ABSENT (`T09150HWAM` is 1,451 field: 930 E/W PBR, 500 garage, 21 entry screen, plus 374 sidelap
    stitches as `SL2 #14 Bi-Met 300`; `attic` storey has none).
  - Ten separate registrations render the appearance across `ui/src/three/materials.ts`,
    `ui/src/nordic/palette.ts`, `emit/gltf/palette.py`, `emit/draw/palette.py`,
    `ui/src/components/DetailCanvas.tsx`, and `emit/draw/elevation_finish.py`'s
    `_BATTEN_PITCH_M` — each silent if missed; full list (→ DESIGN-LOG.md, "Shell: framing
    module and envelope"). The `elevation_finish.py` one is the trap: without its
    finish-first branch it draws 16" seam pitch, not 12" battens. Both `_BATTEN_PITCH_M`
    and `ui`'s `BATTEN_PITCH_M` carried **20"** until 2026-09-14 — authored against no named
    panel and never re-struck when one was named — and `_CORRUGATED_LAP_M` carried 32", which
    is the ROOF coverage where the wall is 34-2/3". Both drew a line where no joint is. The
    ui's `ribHalfWidth` is a FRACTION of the module, so it had to be re-struck with the pitch
    (0.05 -> 0.0833) to keep the drawn cap at 2".
  - **Metal trim is a derived kit, not authored runs** (2026-10-27; basis and counts in
    `notes/metal_trim_kit.md`). A material's `trim_kit` (`model/cladding_trim.py`: `PBR_KIT`,
    `BBD_KIT`, `CORRUGATED_KIT`) names a `TrimProfile` per condition, and `resolve/cladding_trim/`
    sweeps it from the published section: base, wide/corrugated outside corners, the BBD75 band
    (one run per N/S wall segment, at +10'-5 1/2", Linen White like the panel, cut at
    D-S-BALCONY; over the balcony the authored `TR-SG-BAND-W/E` stands in for it), window/door/small-RO opening trim (every door takes the kit head), and the
    W-BW-SCREEN ends. The `TR-H-CORNER-*` runs are gone; `TR-G-STEMZ-*` stays (Metal Sales PVDF
    flat on the stem band). Every exterior dark is coloured from `plan/exterior_palette.py`
    (`METAL`, `WINDOW`; `notes/exterior_darks.md`). `takeoff/cladding_trim.py` bills it by part and stock length with closures,
    sealant and fasteners, and the roof's eave/rake/closed ridge as Image II pieces; prices are
    `prices.toml [cladding_trim]` (estimates) and the panel $/SF rates were cut 12% (an assumption, no source).
    A window frame box stops at the mount plane (`test_cladding_trim_frame_box.py`); a hydrant
    bore under 6 in takes no trim. The garage ridge is the vented peak (52131XX over Profile Vent 6441899
    on 6540000 clips, 2026-11-01); Profile Vent's NFA under the clip is the open Metal Sales question. The house rake is stock 52126XX; the jamb, sill and head
    brakes are site bends from 24 ga flat (`notes/metal_trim_kit.md`).
  - The panel is **Metal Sales BBD75-1212**, 12" coverage, 24 ga (re-named 2026-09-14; the
    tag `board-batten-24` reads as the GAUGE and does not change). **BB75-1111, named
    2026-09-11, is the CLIP-fastened sibling** — its wall-base detail wants a clip and two
    screws where BBD75's wants one screw at the nail strip, which is the model §6 of the note
    has always used. Structurally identical (both guides publish 43/58 psf at 2'-0"); BBD75
    is cheaper to install (~9% fewer panels, ~840 screws and no clips against ~2,000 and
    ~1,000). 12" is 3.0x PBR's panel count, which is why `prices.toml` labour sits near the
    top of its band. **Panel length maxes at 20'** (recommended, p.13), so the 31.4' gables
    joint with Transition Trim 55536XX at +10'-5 1/2" (`BBD_BAND_JOINT`; +19'-0" until
    2026-11-19): the lower panel is 11'-4 15/16", the upper 19'-9 3/4" to the gable peak, so the
    joint cannot drop below ~123.5". It sits just over the balcony, where the trim, braked
    longer (`TR-SG-BAND-W/E`, `params/sunken_garden.py`), oversails the deck edge as its rear
    flashing; the band girt lands on the 120" course. Never move it without both limits.
    `integrity.cladding_trim_fit` measures that run up the whole facade. PBR and corrugated run
    to 45'.
  - A MANUFACTURER READ, not an engineered item, since 2026-09-22 — `wall_panel/W-A-N1` is
    RETIRED (DESIGN-LOG; note §8). The guide's p.13 row is authored as
    `Material.published_cladding` on `board-batten-24` and `structural.cladding_wind` grades
    it BOTH ways: bending d/c **0.315** outward (18.27 psf ASD vs 58) and **0.317** inward
    (13.64 psf ASD vs 43 — **inward governs**, by 0.7%; note §5b). Footnote 2's exclusion
    ("does not address web crippling, fasteners, support material or load testing") is
    printed on every finding and answered by the guards: the maker's NAMED screw at the
    maker's spacing into wood thicker than "1x". The NDS §12.2 withdrawal (**0.182**, 1-1/2" screw) and
    AISI S100 pull-through (**0.118**) are the `structural.cladding_fastener` ADVISORY — no
    item, no seal. Permit line: "Exterior wall covering — wind pressure" (blocking). The
    drift guards refuse the row if the girts widen past 2'-0", the coverage, screw, member or
    gauge change, or the wind basis rises — the screw's LENGTH is increase-only. PBR stays prescriptive on Metal Sales' own PBR CTR
    (1/2026): **318 psf** at 2'-0" in 24 ga, 236 in 26.
  - **The substrate question is closed by the CODE, not by a letter.** IRC R703.1.2 asks for
    a wind-load path by ASTM E330 test or by design analysis and says nothing about a solid
    substrate; BBD75-1212 lists an ASTM E 330 Load Test; and the allowable table is indexed
    on FASTENER SPACING from 2'-0" (narrowest) to 6'-0", so a 24" girt is at its strong end.
    The 07/2026 CTR's sheathing-only summary badge is a copy artifact — the same row says
    `10" & 12" COVERAGE` on a sheet showing ONE panel at 11". No Tech Services letter needed.
  - **58 psf is kept although a newer sheet publishes 75.** The 07/2026 CTR re-publishes this
    panel at 42/75 off a LOWER section, which is not reconcilable in either limit state
    (scaling 58 by the section ratio gives ~25-29, not 75). Recorded, not adopted; a question
    for the Rogers branch when quoting, not a gate. **BBD75-1212 also carries no product
    approval at all** — the CTR scopes FL47647.1 to "BBD75-1010 only", and BB75's is "over
    Sheathing". Florida approval is not a Minnesota requirement.
  - ESR-4729 DOES NOT COVER THIS WALL — Western States' ROOF-panel report, 24 ga min over
    16 ga steel. Do not reintroduce it. Of eight surveyed, only Western States and Metal
    Sales permit open girts, and Western States publishes no load data at all (doc 4209-22,
    read in full) — substituting another forces a second girt course or a continuous deck.
  - **The B&B screw is 304 SS and a counted part** (owner, 2026-10-31; decision #105): 842 ea,
    `panel_fastener_part` on `board-batten-24` with no pitch, so one per panel per GIRT at the
    girt band's own 24" (the tributary `cladding_wind` grades), `[hardware]` "10A150TQPSSN"
    (ST Fastening, stocked; no stocked 316 was found). The A153-D option is dropped.
  - Cladding screw is **#10-12 x 1-1/2"** since 2026-09-22 (owner, D3): withdrawal 0.334 →
    **0.182**, tip still inside the girt. Metal Sales stocks only the 1" (8243100, plated).
    Before that the stocked **1"**, wood-point (Type 17), 316 stainless or
    ASTM A153 Class D HDG — **REVERSED from the 2" specified 2026-09-11 to 2026-09-14.** That
    2" rested on one clause, "fasteners should extend 1/2" or more past the inside face of
    the support", and the clause does not carry it: the GIRT is the support and the tip
    emerges into a vent gap and then ccSPF, buying nothing; the same rule yields 0.034" of
    thread on the guide's own 7/16" OSB row against 0.596" here; and the load table footnotes
    fasteners out by name, so NDS §12.2 governs the fastener and every length passes it.
    **2" is affirmatively rejected** — its tip stands 0.476" into a 0.500" vent gap, 0.024"
    off the ccSPF, so ~840 tips are one thin girt or one overdrive from the foam. Nothing
    longer than 1-1/2", ever. A drill point would ream its
    own thread out of the nailer. PBR's face screw stays 1-1/2".
  - **The EPDM washer is the 100-year limiter, not the screw** — 15-40 yr against 300-series
    stainless in painted Galvalume "matching the expected life" of the cladding (MCA 09/2025)
    and painted AZ50 at 50-375 yr. Annual look, washer campaign ~yr 30-40, painted heads on
    the order. **Capped-head screws were reviewed and rejected (2026-10-27)**: the ones
    offered have carbon shanks (into treated KDAT) and the domed-washer ones are 304 and too
    long. Instead the order confirms a stainless bonded washer and a 24 ga steel rating, and
    the crew drives with a depth-setting nosepiece, never an impact. Sidelaps are a 304
    bi-metal 1/4-14 x 7/8" lap screw (no wood behind a lap); corrugated is screwed in the
    VALLEYS. Record: `library/hardware/fasteners.py`, `prices.toml` [hardware].
    Ranked after it: base-of-wall salt zone (ungraded here), treated-wood contact
    (KEEP THE GIRTS — `notes/board_batten_girt_span.md` §7.10; read the end tag before
    ordering and upgrade the BACKER coat), sealants, then paint.
  - Revert = select the corresponding PBR assemblies on the twenty walls; `pbr-panel-24` and its
    `prices.toml` row stay live on the other elevations. The `pbr-panel-26` /
    `corrugated-panel-26` rows sit at 0 SF as the gauge revert.
- Every exterior corner is construction-correct, 4-stud. Layout grid is struck from the
  building's outside sheathing corner: all four facade lines origin `+0.0000"`; 217 of 241
  exterior module studs land on exact 16" multiples (24 exceptions are the corner posts);
  all 31 exterior windows centre on that grid.
  - `EXT_2X6` and `PLANT_EXT_2X6_HUMID` carry `corner_style="4-stud"` (`preferences.toml`'s
    `[framing] corner` states it once) — valid because the continuous exterior foam, not the
    post cavity, is the primary insulation. `resolve/framing/solver.py::frame_model`
    resolves a corner's style from BOTH incident walls (→ DESIGN-LOG.md, "Shell: framing
    module and envelope"). `GARAGE_WALL_2X6` stays 3-stud (no continuous exterior foam);
    `structural.corner_style_matches_preference` is scoped accordingly.
  - The corner box is RETIRED for the girt band (courses butt at the corner, nothing
    full-height to cap); `FramingSpec.corner_cap`/`TrussFrame.corner_box` still fire for any
    band that asks (`EXT_2X6_SWINBURNE` still does).
  - Sheathing meets edge to face at an L, never overlapping: the `framing_owner` wall's panel
    runs through the corner and the other's edge butts its back
    (`ResolvedJunction.sheathing_through`); every other layer mitres 45°.
  - **Sheathing is laid sheet by sheet** (decision #146, `SHEET-LAYOUT-STANDARD` in
    `plan/framing_standards.py`): every vertical joint lands on a member centre with 7/16"
    of face under each edge (`structural.sheathing_edge_support`); collinear walls are one
    run. Moving a stud, king or opening moves the joints and the sheet count
    (`notes/sheet_layout_oracle.md`, W-G-S by hand).

### Bearing lines and floor decks

- Bearing lines: west wall, center N-S wall (x=18'), east wall; 18' spans E-W, on every
  storey and in both materials.
- **Second storey has a fourth bearing line, x=10'-0".** `W-S-BA-E`, `W-S-BA-E1B` carry
  `FO-A-HALL`'s attic joist cut ends: `structural_role=BEARING` and
  `INT_2X6_BRG_PLUMBING_HALF` (continuous studs, not staggered — `structural.wet_wall_bearing`
  FAILs a staggered BEARING wall). Thickness unchanged (6.52"): no face/area moved,
  `FX-S-BATH1-LAV.wall_ref` untouched. `W-S-BD-N1B` (y=26'-6") is NONBEARING since
  2026-11-06 (owner): `D-S-BATH1` takes the R602.7.4 flat head and sits 11 1/2" off N-S-V2,
  its east king butting W-S-BA-E1B's corner, which keeps the L under `BM-S-BATH-E`.
  - `stacks_on` is MANDATORY: `W-M-STRW` has two collinear upper candidates (`W-S-BA-E`,
    `W-S-BA-E1B`) and `integrity.stack_ambiguous` is a hard ERROR without one. Only
    `W-S-BA-E1B` names `W-M-STRW` — do not also point `W-S-BA-E` at it, only one upper wall
    may claim a lower wall.
  - y=22'-4" to 26'-6" on this line has no wall and never can (the hall stub mouth to
    `D-S-BATH1`); `BM-S-BATH-E` spans it, `3-1.75x11.875 LVL` flush (`top_elevation=ft(20)`).
    Ply count (3, matching `BM-S-HALL`) is set by bearing WIDTH so the 4.77" attic partition
    doesn't overhang, not by bending demand (→ DESIGN-LOG.md, "Bearing lines and floor decks").
- **Basement ceiling: ONE FLAT BEARING SEAT at -13 7/16", ONE DEPTH, ALL WOOD (decision #112,
  2026-11-01).** `FS-M-WEST`, `FS-M-MECH`, `FS-M-STAIR` (x 0'-18') and `FS-M-EAST` (x 18'-36',
  y 0'-12'-9") are 11 7/8" TJI 230 at 16" o.c. (TJ-4000 p.7 via `FloorSystem.published_span`,
  IUS2.37/11.88 hangers). `FS-M-NE` (x 18'-36', y 13'-36', where `SL-M-DECK` was) is 11 7/8"
  open-web floor trusses at **16" o.c. on TRIFORCE's published OJ418S row** (40 psf live / 25 dead,
  L/480, 18'-0"; `TRIFORCE_OJ418S_FLOOR_SPAN`, L/720 live on the order), with TRIFORCE's one published web
  opening (a 7 1/4" round, `TRIFORCE_OJ_WEB_OPENINGS`; the Warren pitch is assumed). 18 trusses (y 156..396 on 16", then 408/420) and the north edge an LSL rim at 432, so the N1 bays stay 12"; the 316 and 332
  lines are doubled under the peninsula boxes (each pack end takes two A35Z, one an outer face), and two 2x6 `Strongback`s (x 317.75"/330.25", TRIFORCE pp. 20-22)
  are cut at stations 180/196/292/414 where lanes cross (`notes/main_floor_truss_basis.md` §3). Constants live in
  `params/main_deck.py`; `integrity.floor_bearing_grid` and `floor_end_bearing` hold the grid.
  - **The x=18' line is framed end to end.** `W-B-CS2`/`-CN2`/`-CN` are 2x6 bearing walls on their
    old strip footings (`params/foundations._FRAMED_WALLS`); the plate splits 3 1/2" truss / 2" TJI
    (`end_bearing`), as on the second floor. `W-B-CN`'s stair face is plain 1/2" gypsum on the studs since 2026-11-09, x=17'-8 3/4", the
    plane `W-M-C5` and `FO-S-STAIR` hold above: `FO-M-STAIR`'s east edge, `ST-B2M`'s east lane and
    `RL-M-HANDRAIL-E` are struck off it (`BK-B-CN-HANDRAIL-*` back that rail). **Top plates are DF-L No. 2** (`top_plate_material_ref="df-l-no2"`; SPF Fc⊥ reads d/c
    0.98 with no margin, DF-L 0.66) on all five segments: `INT_2X6_BRG_HALF_DFL` (`-CS3`/`-CS2`/`-CN2`/`-CN`),
    `SAUNA_LINER_INT_2X6_BRG` (`-CS`). The sole plate is
    the PT SYP sill already. Same stud grid (basis note §5).
  - **Wall-top restraint (Minn. R. 1309.0404, `code.MN_1309_0404_wall_top`).** Table R404.1(1),
    8' wall, GM: 400 plf. Perpendicular fields (`FS-M-NE`/`-EAST`/`-WEST`/`-MECH`) name
    `sill_tie="A35Z"`: one per end on the concrete walls, 533 lb a truss (16" o.c.) against 538 (SPF ×0.86,
    C_D 0.9), 533 lb a TJI against 563 (onto the LSL rim, ×0.90). The x=18' plate ends are
    toe-nailed again (no net uplift). Parallel walls `W-B-N1`/`-N3`/`-N4`/`-S1`/`-S4` take
    blocking stations (first three spaces, ≤72") with five A35Z each, derived beside the block
    (`JoistSpec.station_ties=5`; a tie never lies on framing; `FO-M-ERV-OA`'s north pack stands on the N3/N4 sill, so it stops 3" past its header, `resolve/floor_opening_packs.py`);
    a MASA is added at each with none within 8" (`joints/sills._snap_to_blocking`). **`W-B-N2`'s top**
    is restrained by `FO-M-STAIR`'s edge pack, 3 LVL plies spanning flat under R404.1(1)'s 400 plf
    (fb 0.86), screwed SDW22 and tied with A35Z/SD9112 (end ties 0.98), graded in
    `code.MN_1309_0404_wall_top` (`engineering/wall_top_edge_pack.py`, 2026-11-23). Basis note §4.
  - Ceiling is 5/8" gypsum end to end, ONE plane: the TJI/truss seam at y=13' is a doubled member,
    not a step, and `RM-B-GYM` resolves one ceiling. `RM-B-PLAY-N` (the theater) hangs its board on
    resilient channel at 24" o.c. (`CR-PLAY-CEIL-RC`, `notes/theater_ceiling_acoustics.md`): 1"
    Type S into the channel only, 1/4" caulked perimeter, no ceiling boxes.
  - BuildDeck is a named revert: `DECK_EPS_INT`, `eps-deck-form`, `DECK_CAP_MIX` and their price
    rows at 0 (`DESIGN-LOG.md`, "Main deck goes wood").
  - Floor finish: the whole main floor is Karndean Cotton Oak AKP-RL38 LVP (7.0 mm, floating)
    on the 3/4" subfloor, no zones (decision #112; the coated cap and `SL-M-DECK` are gone, and
    `coated-concrete`/`polished-concrete` stay as named reverts). `Material.floating` cuts fixed
    base cabinets' boxes (less the 3" kick) out of the plank.
  - `RM-M-MUDROOM` + its closets (`RM-M-MECH`, `RM-M-MUD-CLOSET`) share the hall LVP
    plane at +1.02559". Their doors open into the mudroom, and the bypass guide at
    `D-M-MUDC` needs one level field. The exterior `D-M-ENTRY` has the catalog ZAI5625FN on a
    1/16" membrane pan, crest 1.20" over the LVP, 1.45" with 1/4" (R311.3.1; 2026-11-18,
    `notes/exterior_door_sill_beam.md` §6). `RM-M-MUD-CLOSET` prints as `MUD CL.`
    (`Room.short_label`, used only where the full name finds no clear spot).
  - **`W-M-STRW`'s mudroom face is open bays to 7'-0"** (2026-10-14): three flat
    `oak-8q` red-oak courses (bench support 15"-16 1/2", a 6' shelf, the 7' cap under the
    gypsum) and `FURN-M-STRW-BENCH`, a notched red-oak 2x10 seated on the support course, 3 3/4"
    proud. Its sole plate is KDAT (`FramingSpec.sole_plate_material_ref`): boots drip on it,
    and LVP butts it, because R602.3.4 keeps a nominal 2x plate on a bearing wall. No device
    may go on that face below 7'; the mudroom switches are a 3-gang plate on the east
    face of `W-M-MUDC-E`, clear of the open entry leaf. The mechanical door wall lays out
    west to east; the mudroom closet door wall lays out east to west. This keeps their
    shifted openings on the stud module.
    The bays are backed by the stair leaf, **1/2" MDO painted white on both faces**
    (2026-10-23), with two painted poplar 1x4 hook rails on its back at 42"/60" AFF
    (`BK-M-STRW-HOOK-*`; the low one stops short of `REG-M-XFER-MUD`'s bay). **The stair face
    is x=10'-3 1/8", and `FO-S-STAIR`'s west edge and `ST-M2S.start` are struck off it**:
    change the leaf thickness and move both, or the opening edge reads as unsupported
    (`notes/stair_wall_finish.md`).
  - LVP tops at +1.02559" (3/4" + 7 mm) across the main floor; no cap edge remains. The main
    bedroom entry and second-storey plant room retain reducers. Oak +1 1/2"
    now runs through the second hall and linen closet as well as the suite and studies;
    never extend it to a cap edge. Plank notes: `notes/lvp_flooring.md`
    (`notes/mixed_deck_movement_joint.md` is retired).
- **Second floor's deck is mixed for services, not material.** `FS-S-WEST` (x 0'-18') is
  11 7/8" open-web trimmable floor trusses at 16" o.c.; `FS-S-EAST` (x 18'-36') is 11 7/8"
  TJI 230. West carries nearly every 2nd-floor service crossing (both drain stacks, 4
  supply risers, radon/plumbing chase, hydrant distribution, data conduits) through the
  webs (8 7/8" clear opening, `resolve/framing/profiles.py::open_web_opening_m`) rather than
  boring/soffiting/chasing. Both fields stay 11 7/8" deliberately, so the split needs no
  movement joint or finish break.
  - **FS-S-WEST is TrimJoist J12** (`J12_WEB_OPENINGS`, `J12_FLOOR_SPAN` in `params/second_deck.py`):
    stock 4'-24' in 2' steps with a 12" OSB TrimEnd each end, 1 3/4" minimum bearing, D = 5" round,
    R1 8x16 in an 18" chase at the STOCK centreline, R2 4x9. Panel pitch is NOT published: 24"
    Warren is assumed (`panel_pitch_assumed`) until TrimJoist's shop layout, and
    `resolve/open_web.py` derives each truss's `OpenWebShape` (TrimEnds, chase, pockets;
    `notes/open_web_truss_geometry.md`). The 15 psf dead column needs TrimJoist's confirmation where
    tile sits on this half. Bearing grid is 18'-0" but the truss is 17'-11" (`resolve/floor_ends.py`),
    clear span 17'-3¼"; 216" stock trimmed 1" covers it. The shared x=18' plate splits 3½" to the
    truss / 2" to the I-joist (`params/second_deck.py`, also holds the shared depth constant
    `params/main_deck.py` imports); both clear the 1 3/4" minimum, and the truss's published reaction
    rises with its seat (`integrity.floor_end_bearing` grades this). `FO-S-STAIR` clips five joist
    lines in the west half to 10'-0 3/4" (behind its 5/8" gypsum lining): 12' stock trimmed 11 5/8" an
    end, inside the 12" limit; a sixth is headed off again at `FO-S-ERV-CHASE`.
  - Truss price row in `prices.toml` is a placeholder pending a fabricator quote; the
    borrowed I-joist span-table row (`checks/structural/checks.py::_IJOIST_SPAN_FT`) is
    advisory only at 18'-0" — the fabricator's table governs.

### Attic and roof

- Attic is a hot-roofed cathedral space: rafter plates E/W (not knee walls), gables N/S,
  ridge N-S, 6:12, zero overhang.
- **Eave blocking is a 2x6 on edge on the plate, tight to the sheathing** (`eave_blocking="2x6"`
  on RF-HOUSE; 36 blocks, one per bay). Lower bay only, so ccSPF fills over it, the heel
  foamed solid to the plate's inside face; the air barrier is the sheathing band plus that
  foam, not the block. It is also what the gutter girt screws into. See `notes/roof_wall_eave_detail.md` K3.
- **The line every attic station answers to**: roof underside is `1 1/2" + x/2` above the 3/4"
  attic subfloor top (240.75"; decision #109, amended 2026-11-10 by the double eave plate),
  mirrored past x=18'-0" — 9'-1 1/2" at the ridge line, 7'-0" at x=13'-9", 5'-0" at x=9'-9",
  3'-0" at x=5'-9". Every height quoted in `plan/` (window
  head, can light, receptacle, door, duct, furniture, vent riser) is measured from this
  line — **and since 2026-09-19 the seven attic partitions answer to it too**: their raked
  top plates stop 3/4" under it, where they used to rake to the roof DECK plane and run
  11-7/8" of plate through the rafter above (`notes/partition_top_deflection.md`). Corollary for an opening: a head at `h` needs `h + 2"` of rake: `x_outer_jamb >= 2
  x (head + 2")`. (→ log4.md, "Attic and roof" — the 6:12/knee-wall history and cost
  delta)
- `FS-ATTIC` is also the 2nd storey's ceiling: authors `ceiling_below` (5/8" gypsum)
  inline, since `plan/storeys/attic.py` is `# haus: editable` and can't import `params/`.
  Exception: `RM-S-PLANT` uses `Room.ceiling_lining` instead.

- `RM-A-WEST-UNFIN` is now four rooms (was 598 sf unused loft):
  - `FO-A-HALL` (x 10'-0"..18'-0", y 22'-6 3/8"..35'-5 3/8"): stair well + hall run open
    to the roof underside. `purpose=STAIR` must be explicit — `code.R312_1_guard` filters
    on it and `code.R312_1_guard_height` never walks a void, so `CHASE` would drop
    fall-protection checking entirely. Never add x=10' to `FS-ATTIC.joists.bearing_refs`
    for this void — the field is global to the deck and would cut all ~34 joist lines
    including the 17 over the suite.
  - `RM-A-STUDIO`: `Occupancy.HOBBY` (the owner's craft room, 2026-11-11; a bedroom only
    maybe later), `floor_finish="catlin-vinyl-gatsby"` over `plywood-subfloor`, uid
    `CAR401AAAA` (retagged in place). `RM-A-STUDY` next door is oak. HOBBY is habitable
    (R303/R304/R305, receptacle spacing) but not sleeping. **Retyping it BEDROOM adds 15 cfm
    to R403.5** (199.4 delivered vs 203.0, a FAIL) and brings back R310 and the R314 pair;
    `WIN-A-S-JUL-W` and `AL-A-STUDIO` are kept so that conversion needs no rework.
    - 13.6 sf glazing, none addable (south gable mirror about x=18' is fixed; dormer/roof
      penetration excluded). R303.1 has passed on daylight since 2026-09-10 via
      `ResolvedRoom.head_limited_area_m2` (146 sf, area under the roof UNDERSIDE per
      R304.3) rather than the whole 356 sf — needs 11.7 sf glazing (has 13.6).
      `code.R305_ceiling_height` now reads to the gypsum too (`roof_underside_depth_m`,
      2026-11-02): 125 sf at 5'-0", 85% at 7'. RM-A-STUDY is a `STUDY_CLOSET` (not habitable,
      out of R304/R305); RM-A-STUBATH passes on Exception 2. Revert lives in `_r303_floor_area`
      (`checks/code/mn_residential/ventilation.py`). (→ log4.md, literal-reading risk)
    - Exception 1's lumen floor no longer binds this room while it passes on daylight —
      `plan/lighting_attic.py` claims of R303.1-required fittings are stale (room carries
      2,327 rated lm over 146 sf). `REG-A-HP-WEST` stays regardless (heat, and
      `mep.ventilation_distribution`'s fresh-air supply).
  - **The studio eave's services are exposed by choice** (owner, 2026-10-29: "a little
    rustic"): the three lav lines along `W-A-STU-W` and the four west-deck ducts, declared by
    `RM-A-STUDIO.exposed_services`. UPC 312.4 / IMC 603.15 ask protection only where damage is
    likely, never concealment (code basis at the Room). Boxing them into the pocket by moving
    `W-A-STU-N` was rejected (DESIGN-LOG, "Studio eave services").
  - `RM-A-STUBATH` (x 9'-10 7/8"..17'-8 5/8", y 17'-6 3/8"..22'-1 5/8", catlin-vinyl-gatsby). Tag
    must stay `RM-A-STUBATH`, never `RM-A-STUDIO-BATH` — `electrical.room_lighting`
    matches `ED-{room.tag[3:]}-*` and the longer tag would prefix-match the studio,
    merging luminaire sets. x=9'-7 1/2" is `W-S-DC2`'s axis (no stud to bore); y=17'-4" is
    a joist line under `W-A-BATH-S`'s sole plate. The shower's own vent is
    `PR-A-STUBATH-SH-VENT`, 1 1/2" in the 2x4 `W-A-HALL-S` (a 2" bores 68%) into the lav
    revent; `PR-A-STUBATH-VENT` is the 2" wet-wall riser from (9'-7 1/2", 20'-8"). The bar's
    supplies run inside `W-A-BATH-S` and stub out: the SUNNERSTA is open-frame, and
    `mep.run_in_finished_volume` grades the attic against its roof (#94). No `humidity_class` set (NORMAL like every other bath) —
    WET would pull ROOF into the humid-room condensation walk for nothing.
  - `RM-A-POCKET` (x 0..9'-7 1/2", y 22'-4"..36', STORAGE). Door `D-A-POCKET` is in the
    SOUTH wall of `W-A-STU-N`, not the x=10' wall (far side is the void/shaft). A 24x36
    access leaf under the rake (H = 1 1/2" + x/2), flat 2x4 head (R602.7.4): a built-up
    header runs into the raked plates, which `structural.member_interference` grades since
    2026-10-29. Door not scuttle: ERV manifold, OA hood, `VR-M-STACK` head
    sit inside, so IRC M1305.1.3 wants the passageway plus its light and receptacle
    (`ED-A-POCKET-LT1`, `ED-A-POCKET-RC1`). `ResolvedRoom.head_limited_area_m2` is what the plan label
    and `haus build` report beside `area_m2` (whole attic: 496 of 1,171 sf built); every
    takeoff still reads `area_m2`.
  - Walls split for this void: `W-A-C2` (×2), `W-A-N2`, `W-A-W1` — a mid-span tee leaves
    `resolve/topology.py`'s junction solver without a shared endpoint; TAG/UID stay on the
    piece keeping a hosted opening. Exception: `W-A-STU-W`'s north end dies short into
    `W-A-STU-N`'s face, so `N-A-WW-N` carries `open_end=True`. `RB-HOUSE.bearing_refs`
    names all five segments; `test_ridge_beam_depth.py` pins the tuple.
  - ERV hoods: the DISCHARGE is on the NORTH face, +17'-0" at x=2'-0" (second). **The INTAKE is
    on the WEST wall of the mud closet since 2026-11-27** (`W-M-W1C`, y=27'-6", +1'-0"; IMC 401.4
    wants 10 ft from the garage, 17 ft here; the duct drops through `FO-M-ERV-OA-DROP`, one bay,
    no joist cut; `mep.erv_terminal_lot_lines:DU-ERV-OA` is suppressed on the placeholder
    parcel, re-grade when the survey lands). The rest of this bullet is the north-wall history —
    off the attic GABLE (where the leg crossed both gable windows' ROs) and, since
    2026-09-15, off the WEST facade too (`plan/mep_erv_outdoor.py`). The gable objection is about
    W-A-N* at +23'-0" and never applied to W-M-N3B/W-S-N3B. (→ log4.md, why the gable failed)
  - `CD-A-DATA-NE` routes SOUTH — the only option, since
    `FO-A-HALL`'s maxy is `W-A-N2`'s gwb face, severing every west→east route north of the
    studio. `DU-S-ERV-HP-FEED` (92 cfm) sets the chase section, turning east at y=21'-10 5/8"
    in the bay and up through `FO-A-ERV-HPFEED-E` onto the deck into `EQ-S-ERV-MIX`.
  - **The west chase is lanes, not one line** (D2, 2026-09-19). At x=1'-0" the 6:12
    underside is 7 1/2" over the deck and there is no second tier, so five runs drawn on that
    one station were fourteen `mep.run_interference` pairs. It widens to x 9"..38" and each
    radial takes its own lane — HP-FEED 1'-0", STUBATH 2'-0", ATTIC 2'-4 1/2"; 3'-0" is free
    since BED3's radial was retired (2026-11-11); BATH1 drops where it stands. Lane order is fixed: the collar turning west FURTHEST NORTH
    takes the WESTMOST lane, or west legs cross their neighbours' south legs.
  - **FS-ATTIC is I-joist with NO web opening**, so a duct rides ALONG a bay or on the deck —
    there is no crossing bays as there is on `FS-S-WEST`. That is why all north-south attic
    travel is on the deck, and why each radial's east leg is a bay assignment: STUBATH
    21'-8 1/2" (stacked over HP-FEED, the only free tier there), ATTIC 20'-8"; the 18'-0" bay
    is free. STUBATH came down 34.1 -> 27.8 LF.
  - **`RM-S-BED3` has no ERV pickup; it returns to System 1** (owner, 2026-11-11). The 55 LF
    attic radial `DU-A-ERV-R-BED3` is gone; `REG-S-HP-BED3-RET` (12x12 filter-back ceiling
    grille at (26'-5 1/2", 32'-8"), 6'-7" north of the supply) rises a 12x6 through
    `FO-A-HP1-BED3-RET` and runs south on the deck into `EQ-S-ERV-MIX`;
    `D-S-BED3` is back at the stock 1/2", and BED3's 5 cfm went to the kitchen (11).
    `DU-A-ERV-R-ATTIC` is RETURN, like every stale-air pickup, and it is what serves
    `EQ-A-ERV-MAN-EXH`'s return port. `notes/system1_return_path.md`.
  - `DU-A-ERV-R-STUBATH`'s riser is at y=21'-8 1/2" in `W-A-STU-W` — the bath's ONLY 5 1/2"
    cavity, and the suite's wet wall. Both drains hold the axis south of 21'-4 5/8", so that
    station is the first one north of them; it lands between the 21'-4" and 22'-0" studs and
    bores nothing. The two VENTS run that axis end to end at 3'-5"..3'-9" above the attic
    floor, so the grille (`REG-A-STUBATH-EXH`) sits at 3'-0" and the riser stops under them
    (2026-09-26). Raising it again re-opens the crossing.
  - **Level-2 extract is a FLAT trunk in J12's D pockets** (owner 2026-11-07, routed 2026-11-08):
    an 8x4 at x=27" (the one x where every truss's 9x4 R2 lines up) off a 6x4 neck from
    `EQ-M-ERV-MAN-EXH`'s top collar, capped 6" past BATH2's take-off (2026-11-20); five 4" takeoffs
    on shop-made side taps, each in its own bay, plus MUD's on the neck. **Shared legs:** LIVING off BED's 83 3/4" lane at y=12'-8"; the parent
    carries the branch's flow (`plan/erv_balance.py`). Supply lanes on the upper tier: BED
    83 3/4", STUDY 106 7/8"; the 42 1/4" lane is free. One run per D pocket
    (`mep.open_web_panel`). Pressure: §10.14, §10.20.
  - **The static budget charges a path only the trunks on its own route** (2026-11-11,
    `checks/mep/erv_routes.py`), every plenum it passes THROUGH (riser air expands into
    the basement boxes too), and a trunk it leaves at a tap only to that tap
    (`erv_segments.py`, 2026-11-12, note §10.21): supply via `DU-B-ERV-R-SAUNA-SUP` governs
    at 0.579" -> 199.4 cfm (note §10.30). A same-size tee is a branch when its FIRST vertex lies on the
    parent. Junction losses are still ungraded.
  - `AL-A-COMBO` is in `RM-A-STUDY`, `AL-A-STUDIO` in the studio. `AL-A-STUDIO` is beyond
    code while the studio is a craft room. If it becomes a bedroom again, swapping the two is a hard FAIL:
    `code.R315_co_every_sleeping_area` fails if every CO alarm on a storey is inside a bedroom.
  - `code.N1103_6_whole_house_ventilation` grades the DELIVERED 199.4 cfm against **188.0**
    required (five bedrooms since 2026-11-11): MN 1322 R403.5 on 4,900 sf of conditioned floor area,
    measured to the outer face of the structure (sheathing / foundation concrete, not the
    ccSPF, girts or cladding), each stair well deducted once on the storey above
    (`resolve/conditioned_area.py`, `notes/conditioned_floor_area.md`). +11.4 cfm (§10.30). With the
    studio as a bedroom it was −3.0 (a FAIL, with R303.1 Exception 1 in four rooms); 2 cfm or
    less short would be UNKNOWN. RM-A-POCKET and RM-A-EAST-UNFIN stay conditioned (inside the
    hot roof, holding ducts) and leave only the FINISHED area (`resolve/finished_area.py`).

- **`FO-A-STAIR`'s WEST edge is the stair head, `x=21'-4 3/8"`, not the source's 21'-2"**
  (moved 2026-09-15; one 3/4" head riser board past the top riser since 2026-09-28,
  `notes/stair_nosing_basis.md`). ST-S2A spends 4'-0 1/4" on its winder turn and 12 goings
  at 10" on the straight run, so it tops out there; 21'-2" left a hole at the head of the
  stair that `code.R311_7_5_1_stair_end_risers` passed, because it reads the arrival deck
  through the well and never asks where in it the flight ends. `code.R311_7_6_stair_arrival_floor`
  asks in plan, and it found that hole.
  **The hole is the straight flight only (2026-10-09)**: its south edge is the flight's south
  face (5'-9 5/8"), which `RL-A-FLIGHT-GUARD` hangs off and `RL-A-STAIR` stands behind (surface
  kit on the deck, base edge on the well face, since 2026-10-31: a fascia post there stood in
  ST-S2A's width; ST-M2S's well guards state their fascia faces), and the winder
  turn sits under intact `FS-ATTIC` deck, where `code.R311_7_2_stair_headroom` grades it
  (7.05'). The y=5'-4" joist line is moved into the trimmer pack (`line_overrides`). Moving
  the turn or the deck re-opens that check, not `integrity.stair_opening`.
- **`P-M-STRWELL-SS` is the third well post** (`y=31'-2 1/8"`), under ST-B2M's
  half-landings, whose corner is a rim end no host wall reaches. **Every well post stands
  under its landing with its face on the flight's last riser line**, against the partition's
  end stud (2026-11-20): the partition, `W-M-WELL`'s end, both skirts and the head riser
  boards stop on that one plane (`bearing._against_partition_end`). Since 2026-11-16 both well
  posts are concealed SPF 4x4s (`POST_CONCEALED_SPF`) inside `W-B-WELL`, standing on
  `PD-B-WELL`, one 16x24x8" thickened-slab pad cast with `SL-B-FLOOR`
  (`notes/stairwell_post_pad.md`; nothing in the engine grades it). `bearing.py` derives no
  landing post where an authored post rises through the corner, so ST-B2M has none. **Every landing edge and
  stairhead header stands one head riser board past the last riser line** (plus the carpet
  on ST-B2M), so the last tread is a full going; the posts and upper-flight rails follow
  (2026-09-28, `notes/stair_nosing_basis.md`). Over `FO-M-STAIR`'s hole, so
  full-height to `SL-B-FLOOR` like `P-M-STRWELL-S`. See `notes/u_stair_split_landing.md`; move
  ST-M2S and both move. ST-M2S's lower landing rim needs no third post: its ledger runs through
  the `W-M-C5`/`-C5B` split (2026-11-09).
- **The study edge is a stepped conventional partition plus separate casework.** `W-A-SN`
  retains the purchased door on the front y=9'-0" segment; west/rear/east returns enclose
  the explicit `PC-A-STAIR-BOOKCASE` pocket. Only its validated wall geometry can satisfy
  the named north-edge interval of `FO-A-STAIR`; furniture never supplies guard coverage.
- `FURN-A-STUDY-BUILTIN` is one wall-attached fixed run, x=22'-8"..30'-8 3/4", front at
  y=8'-9 3/4", with its back on `W-A-SN-REAR`'s south finish. `SB-A-STUDY` is rehosted to
  it and keeps the 9 7/8" owner-stock oak shelf depth. A 2 5/8" filler closes the west end.
- **`D-A-STUDY` is a Murphy flush mount sitting in its framing** (2026-10-14): face frame on
  W-A-SN's study finish (y=8'-9 3/4"), body through the 32x82 RO, back 3 3/4" proud on the
  loft (swing) side, nothing over `FO-A-STAIR`. Red oak casing (TRIM-STANDARD's `DoorTrim`, derived) on
  the study face only, lapping the face frame 1/2" (`BookcaseDoorSpec.casing_lap`); the
  factory casing ships unused. The 4 9/16" jamb stands 1/16" proud of the 4 1/2" wall: flush it to
  the study face, ease the loft side.
- `FURN-A-STUDY-BRIDGE-FRONT` is one 13 3/4 x 60 x 3/4" owner-stock oak infill in the casing
  plane, x=255 5/8"..269 3/8", from the east leg to the bookcase filler; one 4/4 oak row in
  `haus millwork`. `ED-A-STUDY-SW` is on W-A-C1, clear of the door.
  Cut list and allowance: `notes/study_bookcase_bridge.md`.
- `D-A-STUDY` keeps its uid and wall-hosted semantics but uses `DT-INT-BOOKCASE30`: a
  custom-width Murphy (owner 2026-11-01; sold by the inch of RO), 30x80 nominal, 32x82 RO from
  the finished floor, 28 3/4 x 78 1/2 x 8 1/4 body, 36 1/2 casing, 24 1/4 passage (scaled from
  the 36" chart; Murphy to confirm), 1 1/2 hinge-side clearance. RO x=18'-6 1/4"..21'-2 1/4",
  as far west as framing allows (west king on the wall's end): W-A-SN's raked plate falls
  1/2"/" east and clears the header by 1/8" — don't widen it or move it east. It is west-hinged in-swing and uses the explicit flat 2x4
  nonbearing header. Published clearance envelopes are not a calculated pivot sweep; verify
  threshold anchorage, jamb fastening and floor blocking against the delivered unit.

- **Roof is flash-and-batt in the joist bay**: 11-7/8" TJI 230 @ 24" o.c., 5" ccSPF
  against the deck underside + R-30C batt in the remaining 6-7/8", 5/8" CDX plywood,
  self-adhered butyl membrane, standing seam. R-53.2 at 13.1" deep; interior is paint on
  gypsum only. Oracle: `notes/roof_flash_and_batt.md`. (→ log4.md, prior nailbase stack +
  cost delta)
  - Legal with ZERO above-deck foam under IRC/MSRC R806.5 item 5.1.3 (air-impermeable
    insulation at the sheathing meets Table R806.5, air-permeable insulation directly
    under it): 5" ccSPF = R-32.5 against R-25 (zone 6)/R-30 (zone 7). Graded by
    `code.R806_5_unvented_roof`. NO interior Class I vapour retarder, ever — item 2 makes
    a ceiling poly or vapour-barrier primer a code-FAIL, not just a preference.
  - Condensation check reports NOT_APPLICABLE on this roof by design — a steady-state
    Glaser walk can't grade a stack sealed cold-side by a 0-perm metal panel.
    `condensation._r806_5_deferral` defers ONLY where `code.R806_5_unvented_roof` passes.
  - Do not restore a permeable underlayment/vent mat — the impermeable panel above now
    leaves no gap to dry into. The butyl membrane replacing both self-seals ~1,160
    standing-seam nail-flange screws, this roof's real water risk (counted since
    2026-10-31: Metal Sales 8243100 at 16" x 12" o.c., 1,159 here, 1,822 on all three roofs).
  - 24" o.c. closes as a table read: TJ-4000 p.13 18'-4" against the 17'-11 1/2" run, with the
    joists bearing at the high end (`notes/roof_rafter_span_read.md`). Eave and ridge both take
    H8s on SPF: NW-D217 bars the H2.5A above 3:12.
  - The roof deck oversails the last rafter and spans the wall girts, clipping at the
    cladding's back face — that cantilever is graded by nothing in the engine. Stack depth
    reaches the gutter through `params/roof_panel` (`EAVE_DECK_IN`, `ROOFING_BASE_IN`,
    `PITCH`) and `EaveStack`, so moving a layer moves the gutter; nothing is transcribed.

- **Supported ridge, not a rafter-tie roof**: `RB-HOUSE` is a 5-1/2" x 3-1/2" LSL plate milled to a
  6:12 double bevel (TJ-4000 R14W), bearing continuously on the `W-A-C*` wall (`Roof.ridge_seat=
  "bearing"`). The joists run to the centreline and bear 2-3/4" a side against 1-3/4".
  `structural.ridge_bearing` grades it. The centre walls stop at its soffit, 16.78" under the
  peak (derived, never authored).
  - Hardware: 76 H8s through 7/8" beveled web stiffeners ripped 6-1/2" (NW-D217: 1" past the
    plate), 19 LSTA18 with twelve 10d, primary for ~490 lb of thrust per joist (687 lb, d/c 0.71),
    18 closures of 1-1/2" LSL, 36 SDWS22600DB plate screws, two per bay.
  - The eave is a double 2x6 for the H8's row, so the deck plane rose 1-1/2" (ridge 363.53").
  - Bought as three 12s: `FramedMember.continuously_supported` sends it to the stock ladder.
  - **Revert to hangers** is a data edit: `notes/ridge_beam_detail.md`, "Swap-back".

### Windows and facade

- **Window RO ladder.** Three caps, arithmetic on the 16" module and 1.5" stud, enforced by
  `structural.window_framing_module` (`preferences.toml [framing]`):

  | RO | studs broken | clear-width math | head framing |
  |----|--------------|-------------------|--------------|
  | **14"** | 0 | one bay: `16 - 1.5 = 14.5"` clear | none — the bay's own two studs carry sill/head nailer |
  | **30"** | 1 | `32 - 1.5 = 30.5"` clear | R602.7.4 NONBEARING: single flat 2x4 header, no jack |
  | **27½"** | 1 | 30.5" less a jack each side (jack to jack) | R602.7.5 BEARING: header on a jack each end, packed against kings |

  - **Every "27"" unit in this guide is a 27½" RO since 2026-10-23** (one buck pattern, and
    R310 clear width; tags keep their 27xx names). Each centre held; adjoining braced panels
    gave up ¼" a jamb.
  - The 3" between the 30" and 27½" caps IS the pair of jacks — the cap is purely a function
    of the wall's bearing status, same module/stud/broken line both ways. R602.7.5's
    approved-framing-anchor alternative would buy the 3" back but is declined deliberately
    (per-opening hardware/detail costs more than it saves); raise `max_window_ro_bearing_in`
    deliberately if ever needed.
  - **Modelling gap:** `needs_jamb_pack` keys off whether the RO breaks a stud, not
    `structural_role`, so it frames a full king/jack/header pack on nonbearing 30" windows
    too — the 30" cap is correct about what's buildable, conservative about what the model
    draws; widening the gap is not fixing it.
  - RO position is a property of the RO **width**, not the wall — resize windows to the grid,
    never move the grid to fit a window
    (`test_catlin_contract_m3.py::test_catlin_window_openings_follow_their_walls_framing_module`).

- **Width/height families.** Five widths carry the house: WT-1424, WT-2736, WT-3036 (north
  gables/hall), WT-3048 (south glazing, head 6'-8"). The 27" family carries FOUR heights
  (36/48/54/64"); the 14" family THREE (24/36/48"). **WT-2764, WT-1448 and WT-1436
  are CATALOG-ONLY** (superseded by WT-2754, then WT-1436, then WT-1424 on 2026-09-22 when
  the flankers moved out a bay); WT-2464 is also
  catalog-only. Retired sizes stay priced (same convention as `glazed-green-brick`,
  `EXT_2X6_SWINBURNE`). The bearing cap bounds width, so when an opening needs more
  area/head-line/composition, **height** is the only dimension left to spend — hence the
  exceptions below, not drift from "one type per width family."
  - **Every window is on its ideal station; the exception list is empty**
    (`test_catlin_contract_m3.py::test_catlin_window_openings_follow_their_walls_framing_module`).
    Keep it empty — see **ONE GRID PER FACADE** before concluding a window can't reach its
    station.
  - **Six height exceptions** (an extra height on an existing family, cheaper than a new one):
    - **WT-1448** (south flankers, catalog-only): 14" takes no header, so only the glass
      answers to the rake; any wider unit's header is what the rake won't take.
    - **WT-1436** (south flankers, catalog-only since the 2026-09-22 move out to
      11'-4"/24'-8", where only WT-1424's 4'-8" head clears the rake): third height on the 14" family — 5'-8" head fits the
      6:12 rake's clearance (`2 x (head+2")`) at 12'-8"/23'-4" with 4" to spare, where
      WT-1448's 6'-8" head does not fit anywhere a mirrored pair could use. Also keeps
      `RM-A-STUDY` daylit (13.625 sf of glass), though as a `STUDY_CLOSET` R303.1 no longer
      grades it.
    - **WT-3048** (south glazing): the 30" family's committed 36" height would drop the
      south head off the house's 6'-8" door-head line.
    - **WT-2748** (`WIN-M-LIV-E1`/`-E2`; `WIN-M-EAST-MID` until 2026-10-16; the second
      storey's east row, `WIN-S-BED3` since 2026-11-16): bearing cap forced 30"→27"; 48" is
      a pure retype — the cheapest of the six. **WT-8448-FIX** (`WIN-M-DINING-E`) is three
      of these lites mulled into one RO (`WindowType.lites`), not a new width family.
    - **WT-2754** (`WIN-S-BED1`/`BED2`): 27" cap, single-window bedrooms — 27x48 (9.00 sf)
      fails BED2's 9.945 sf R303.1 requirement; 27x54 (10.125 sf) passes. Code necessity.
    - **WT-2764→WT-2754** (`WIN-A-S-JUL-W`/`-E`, catalog-only, NONBEARING walls W-A-S2/S3):
      the only composition-choice exception and the only nonbearing one. Growing the pair
      closes the gap between the units to a 21" clear bearing pier (14" required) without
      moving either centre off its stud line.

- **Fixed picture selection (2026-10-21).** `WIN-S-STAIR-N`, `WIN-A-N1`, `WIN-A-S2`,
  `WIN-A-S3` and `WIN-M-BATH2` are fixed. All 14x24 units outside the kitchen and mudroom
  are fixed too, including the garage pair
  and the tempered wet-room units, except `WIN-M-BATH1-W`, which opens since 2026-10-31 (the
  powder room's second ventilation path, `WT-1424-TT-T`). The kitchen pair opens
  (`WT-1424-TT`); the mudroom stays fixed. Larger bedroom windows, `WIN-S-HALL-N` and
  `WIN-A-N2` remain operable. Bedroom 3's two fixed 14x24s are gone (2026-11-16): one
  operable 27 1/2x48 (`WIN-S-BED3`) replaces them; `WIN-M-DINING-E` is a fixed triad.

- **Named products; window and door types are HOUSE-LOCAL (2026-10-21).** Drutex IGLO
  Energy Alucover (aluminium-capped uPVC) for the 11 tilt-turn and 16 fixed units; Aliplast
  Max Light Modern tilt-turns (NFRC STO-M-20, U 0.20, 35 + 35 mm faces) for the three operable
  14x24s since 2026-10-31, the 9 R310 escape windows since 2026-11-13 (`WIN-M-BED-S1`/`S2`,
  `WIN-S-BED1`/`BED2`, `WIN-S-HALL-N`, `WIN-S-SUITE1`/`2`, `WIN-A-S-JUL-W`/`E`; Andersen 400
  retired, the documented revert) and `WIN-S-BED3` (WT-2748, 2026-11-16); Therma-Tru Smooth-Star full-lite / Endura
  for the French pairs (2026-10-25; laminated triple and pair label pending); an OPAQUE Therma-Tru Smooth-Star for
  `D-M-ENTRY` (owner: a solid, insulated front door, at most a tiny lite); MMI Z0364688R
  six-panel insulated steel for `D-G-SERVICE` (`DT-EXT-SWING32-G`); Clopay for the overhead. Charcoal outside until the dealer confirms Black at R-12.9 (open, `notes/exterior_darks.md`), white inside.
  `plan/window_types.py`/`plan/door_types.py` redefine every tag the house hangs, each with
  its NFRC CPD row, and `plan/manifest.py` drops the library preset of that tag; catalog-only
  sizes stay presets. **Edit the house file, never `library/windows.py`.** The escape types
  author a turn-sash `net_clear_width_deduction` (154 mm: two 35 mm frames + the 84 mm sash at
  90°) and `net_clear_height_deduction` (100 mm: two frames + the PROVISIONAL 30 mm sill
  adaptor that lifts the stool over the pan's back dam, 2026-11-15) on the resolved unit: at 27½" a 26.21" unit
  nets **20.15" clear, an ESTIMATE** (0.15" margin) until Słowińscy's written figure replaces
  it. Before retyping an escape window, read `notes/egress_window_review.md` and
  `notes/window_and_door_procurement.md` §2; open quote items are §2.6.
  Each product type authors its visible faces (`frame_face_width`/`sash_face_width`: Drutex
  75/50 mm off Phius W-102033, Max Light 35/35).

- **Facade alignment — ONE GRID PER FACADE.** `EXT_2X6`/`PLANT_EXT_2X6_HUMID` set
  `layout_origin="line"`, so a wall segment lays out from its **layout line** (the derived
  chain of collinear, stacked walls, `resolve/layout_lines.py`), not its own start node.
  Every facade segment, every storey, sits on one 16" grid off the house origin: a stud line
  at `x ≡ 0 mod 16"`, a bay centre at `x ≡ 8" mod 16"`. A window's legal stations are a
  property of the facade, not any one node — moving a node no longer re-phases anything.
  `test_catlin_contract_m3.py::test_catlin_window_openings_follow_their_walls_framing_module`
  asserts an EMPTY exception list. Keep it empty.
  - **The 8" rule is the only phase rule left.** A 14" RO sits on a bay centre, a 27"/30" RO
    on a stud line — 8" apart — so a 14" unit can never column with a 27"/30" unit anywhere
    in the house (e.g. `WIN-M-BATH2`); retyping the narrow unit is the only fix.
  - **A node move is cheap; a window move is global.** A node may move freely, but a window
    off the grid stays off it, and a facade whose windows disagree with the grid can't be
    blamed on authoring order.
  - **A tee is not a wall end.** Where two collinear segments provably share one grid,
    `framing/solver.py::continuation_roles` drops both segments' end studs so the module
    runs through, one `"owner"` claiming the seam. The **stand-off band**
    (`framing/furring.py`, where cladding lands) reads the same way — a HORIZONTAL band
    (the catlin truss girt courses) also continues through a seam via
    `_furring_module_signature`'s `direction`, or every tee would notch every course. The
    girts' **blocks**, one under every course on every OTHER stud, phase-lock to the layout
    line on a 32" grid instead. Pinned per facade by
    `test_catlin_contract_m3.py::test_each_facade_block_grid_is_one_grid_on_every_storey` and
    `::test_no_facade_stud_stands_off_the_module_except_at_a_corner`. Only corner packs and
    jamb packs (which sit where their ROs put them) are off this grid.
  - **Interior bearing walls opt in too**, STRUCTURE layer only (no liner-band phase-lock,
    unlike the exterior pair): `INT_2X6_BRG`/`PLANT_INT_2X6_BRG_HUMID` (the x=18'-0"
    **centreline**, `W-M-C1..C5B`/`W-S-C1..C4B`/`W-A-C1..C2`) and
    `INT_2X6_BRG_EXPOSED_PLY` and its two variants `STAIRWALL_INT_2X6_BRG_TYPEX`/
    `_UNDERSTAIR` (the **stair line**, `W-B-STR/STR2/STR3` under `W-M-STRW`). **No code compels this**
    (R602.3.3 is the bearing-stud rule; R602.3.2's single-top-plate exception is about
    rafters/joists centred over studs within 1"; in-line framing is an APA technique) — done
    because the centreline carries `RB-HOUSE` continuously to the footings. Pinned by
    `test_catlin_contract_m3.py::test_the_centreline_bearing_wall_is_one_stud_grid_on_every_storey`
    and `::test_upper_storey_studs_stand_over_studs` — 94 of 237 stacked upper-storey studs
    still stand over nothing (down from 113), a **ceiling, not a target** (correct framing
    never reaches zero). Caveat: a line's grid phase is set by `layout_lines._orient` off its
    own extreme member end, not the house origin — the centreline matches the house's 16"
    grid by luck (it ends at y=0); `LL-W-B-STR` starts at y=216" and sits 8" off.
    **Not opted in, deliberately:** `INT_2X4_PARTITION`/~46 other non-bearing partitions, and
    the *staggered* assemblies — never widen into the latter without reading `plans/TODO.md`
    first (`framing/solver.py`'s face-parity rounding at a 4"/12" phase would collapse runs
    onto one face and destroy the acoustic decoupling; it can't fire at the staggered walls'
    universal phase 0.0, and a non-zero phase is exactly what opting in would hand it).

- **Minting a wall tag** (decision #72). A tag is ONE geometry stack: same detail drawing,
  same IFC wall type, same takeoff row, same condition keys. Before adding one, check
  whether the difference is already sayable. A **material** is `Wall.layer_materials` (the
  mudroom's DF studs on `INT_2X6_BRG_EXPOSED_PLY`). What the wall **lands on, or its
  height**, is `Wall.base_elevation`/`top`/`FoundationWall.top_elevation`. A **room-side
  finish** over a base with a `default_lining` is `Room.wall_lining`. A stack that **shares
  most of a base** is `variant_of` + `substitute` — the card prints "variant of X" and the
  shared layers track the base forever. A tag **nothing references** is deleted unless it is
  a named revert with a note (`EXT_2X6_SWINBURNE` is one). Stars curate the *permit* set and
  are not a reason to keep a tag. `advisory.assembly_variety` FAILs a material-only twin and
  prints the inventory; catlin must stay clean.
  - The UI's assembly inspector **refuses to edit a variant's layers**
    (`source/assembly_ops.py`): duplicate first, and the duplicate is flat.
  - `PLANT_EXT_2X6_HUMID` is deliberately NOT a variant — see its own note in
    `plan/assemblies.py`.

- **Columns.** South face stacks columns at x 4'-0"/32'-0" (main+second); second adds
  9'-4"/26'-8" (none on main); both mirror about x=18'-0" (main: 4'-0"/14'-8"/21'-4"(door)/
  32'-0"; second: 4'-0"/9'-4"/14'-8"(door)/21'-4"(door)/26'-8"/32'-0" — every pair sums to
  36'-0"). Attic gables do not join these (see **Gables**).
  West face stacks FIVE (y 4'-0", 10'-8", 20'-0", 24'-8", 31'-4"): first three 27" family on
  a 3'-0" sill on main, and on the second storey 27x54 on a 2'-3 1/2" sill (`WIN-S-PLANT3`,
  `WIN-S-SUITE1`/`2`, grown for the suite's R310 escape, 2026-10-21); fourth pairs tempered 14" picture units (`RM-M-BATH1`/`RM-S-VANITY`) on a 3'-6"
  sill; fifth pairs `WIN-M-MUD`/`WIN-S-BATH-W`, also 3'-6". The 27" units share one 6'-0"
  head line; the two 14" pairs share the 4'-6" centre line instead (see **Head lines**).
  `WIN-M-BATH2` is WT-2736-FIX-T (formerly WT-2736-T) at a 3'-0" sill to reach the third
  column (the 8" rule); mechanical exhaust provides bathroom ventilation. West attic pair:
  4'-8"/31'-4", symmetric about y=18'-0" (→ DESIGN-LOG.md for the chase/backing history).
  **The north face has no column, a deliberate trade** (→ DESIGN-LOG.md): the upper facade
  reads as one rectangle instead — `WIN-A-N1`/`WIN-S-STAIR-N` at **12'-0"**,
  `WIN-A-N2`/`WIN-S-HALL-N` at **24'-0"**, each attic unit over its second-storey partner,
  mirrored about the ridge. Since 2026-09-10 **all four are 27" wide** (attic WT-2736,
  second WT-2748), so the two stacks are columns of one width and one rough opening rather
  than four squarish 30x36s. `from_node` resolves to the near JAMB, so every one of those
  four offsets grew 1 1/2" to hold its centre — do the same on any future retype here. `WIN-M-KITCH` stands alone below, dead-centred on the sink run.
  The NE corner pair (`WIN-S-BED3-N` over `WIN-M-KITCH-N`) is gone (2026-11-16): the north
  upper storey is the pure 12'/24' mirror, and `RM-S-BED3` is lit by `WIN-S-HALL-N` and its
  east `WIN-S-BED3` (~18 sf against ~10.3 sf required).
  The current kitchen counter run is B12 + DW24 +
  SINK-36 + B18, without a filler. The 32-inch single bowl sits 5/8 inch east inside its
  base to centre under the fixed window (`notes/kitchen_stock_cabinet_details.md`).
  Its quartz is `CT-M-KIT-N` (90") seamed to `CT-M-KIT-NE` at the NE carousel's west face:
  do not merge them, the 128" L fits no quartz slab (`advisory.countertop_fabrication`).

- **Rows.** Where a column is impossible, the storey's rhythm must be centred, not merely
  even. East second storey (2026-11-16): 4'-0"/13'-4"/22'-8"/32'-0", an exact mirror about
  y=18'-0" on a 9'-4" beat, all four 27" wide on a 3'-0" sill with 7'-0" heads. STUDY3
  columns with WIN-M-LIV-E1 (→ DESIGN-LOG.md, "East facade rebalance").
  East main row (2026-10-16): E1/E2 at 4'-0"/10'-8", `WIN-M-DINING-E` at 18'-0", `WIN-M-KIT-E`
  at 34'-0". All but KIT-E sit on one **2'-10" sill, 6'-10" head** (the stool top sits on the
  ash slab top: RO sill 34 9/32" + 0.55" pan rise + 2.953" frame rail = 37.78" above datum,
  36.76" over the LVP). `WIN-M-KIT-E` is a 14"
  unit at a 3'-6" sill (bay centre, 408" off `N-M-SE`) — a service window closing the row.
  The fireplace and its flanking E1/E2 moved **16" south** onto the LVP, a whole module, so
  every grid-locked station survives: brick centre on a bay centre, joist pockets on joists,
  niche kings on the module. **32" was rejected**: E1's RO would stand 18 1/2" off the SE
  corner and lose the corner's bracing return. E1 columns with `WIN-S-STUDY3` again (4'-0",
  moved back 2026-11-08 so FO-A-STAIR's trimmer lands outside its header span). The study chess table/chairs moved 30" west; the 23.62" Frailey corner
  shelf keeps both south windows. Its catalog is `plan/study_bookcase_types.py`; RC5 moved to
  the east-wall pier at y=3'-4". **Check `out/render/elev_east.png` before touching this
  row.**
  `WIN-M-DINING-E` (`WT-8448-FIX`, plan/window_types.py, 2026-11-16) is a mulled triad of
  three fixed 27 1/2" lites in an 84 1/2" RO (173 3/4"..258 1/4"), centred on the dining
  table at 18'-0"; its outer jambs land on BED1's north and BED2's south jambs. Untempered
  (33" AFF sill). It carries the house's one named `structural.window_framing_module`
  suppression (the 27" bearing cap stays house-wide) and a **2-ply 11 7/8" LVL header on
  double jacks read off Boise's VERSA-LAM table** as `header_spec` + `published_span`
  (`notes/dining_window_header.md`). Standing alternatives (two 27 1/2x48s at 16'/20', or the
  priced 63" picture): DESIGN-LOG.md, "Dining window: standing alternatives". RC4 is retired
  (E1's RO took it). RC15 + RC18 (one 2-gang at 165") and RC16 (267") cover the ash counter.
  The glass leaves 84 1/2" of slab with no wall for a box, so that space is graded under NEC
  210.52(C)(1) Ex 2, "as close as practicable" (count met; an outlet beside each glass edge). The exception does not name windows, so the AHJ
  must agree; if it refuses, add a listed countertop pop-up. RC13/RC3 (22"/152", 16" AFF) cover the open
  wall south of the slat partition. The dining thermostat is at 14', 54" AFF.
  The fireplace pier sits between `WIN-M-LIV-E1`/`E2`: a 45 1/2" facebrick surround
  centred y=7'-4", elm mantel at 5'-4". The brick centre is a bay centre on `W-M-E1`'s
  grid, and E1/E2 are mirrored about it at 4'-0"/10'-8", each RO 3 1/2" off the brick.
  No device sits on the brick (RC14/RC17 retired 2026-10-20). **The firebox sill NO LONGER shares the east row's 2'-8" line**
  (2026-09-11): the owner reversed that morning's decision to raise it and it is back at
  **24" AFF**, so the one-datum-four-openings argument is retired and the fire does not
  column with `WIN-M-LIV-E1`/`-E2`. That is a preference call overruling a design argument,
  not a correction of one — the record and the cost are in `plan/electrical.py`'s
  `EQ-M-FIREPLACE` block and `plan/storeys/main.py`'s `W-M-FIRE-*` block; do not restore 32"
  without asking. `notes/east_breast_bearing.md` carries the bearing and the joist pockets —
  **`haus check` grades ONE thing about this panel and only one**,
  `structural.through_deck_clearance` (the pier/joist gaps and the bearing under the piers).
  Nothing grades the ties, the lintel, the mantel hold-down or the heights
  (`mn_residential/profile.py` disclaims R1001-R1004).
  - The firebox is **seven walls, not one**: `W-M-FIRE-STUB-S`/`-M`/`-N`/`-PLINTH`/`-JAMB-S`/
    `-JAMB-N`/`-HEAD`, all `FIREPLACE_BRICK_WYTHE`, NONBEARING, stacked on x=35'-1 11/16" with
    **its own `open_end` node pair each** (a shared node collapses every junction polygon it
    touches). Masonry opening **29 1/2" x 24"** (sill 24" AFF, head 48" AFF) is the
    gap between elements, not a subtraction from one; elevations off the +15/16" finished
    floor: STUB -13 7/16"→+15/16", PLINTH →24 15/16", jamb piers →48 15/16", HEAD →64 15/16".
    - **2026-11-05: THE POCKET IS 9 5/8" NOW.** `W-B-E1/E2` are a 10" pour (`BASEMENT_10`) and
      the wythe lies tight on W-M-E1's 1/2" gwb (axis x=35'-3 11/16", face 35'-1 7/8"), still
      on the pour bar 1/8". The tie gap is gone; ties screw through the gwb. The insert must be
      INFRARED (owner) and no deeper than 9 5/8": the ClassicFlame 042 family (28"/26"/23")
      and TURBRO INF23/26 fit; none found is fanless. Read the bullet below with that in mind.
    - **THE OPENING IS 24" HIGH AND THE POCKET BEHIND IT IS 11 1/2" DEEP, BOTH SINCE
      2026-09-20, AND THE DEPTH IS THE REASON FOR THE HEIGHT.** `AO-M-FIRE-NICHE` is a BLIND
      `RoughOpening` (the schema's first — `RoughOpening.depth` + `depth_from`) 34" x 25"
      x 6" into `W-M-E1`, centred on y=7'-4"; 6" past the gwb face is 11 1/2" off the brick
      face, which is the building's hard ceiling (3 5/8" brick + 1 7/8" tie gap + 1/2" gwb +
      5 1/2" cavity, stopping at the sheathing's inner face). **Deeper means moving the panel
      west off `W-B-E1`'s pour and onto the joists at 236 plf against a 50 plf limit —
      REFUSED.** What the depth buys is SUPPLIERS: at 4 1/2" of recess every unit on the
      market that fits was an Amantii, at 11 1/2" it is roughly ten brands and the infrared
      tier is among them. **Depth buys brands; width buys nothing** (brand coverage is flat
      from 29 1/2" to 36"), which is why the width did not move and the 8" whole-brick piers
      survive. Height followed so the hole and the appliance agree, and 24" is the value that
      lands the head on a course line — **18 courses exactly**, retiring the deliberate cut
      course, with the spandrel to the 64" mantel exactly 6 more.
    - The pocket is 34" wide against the appliance's 29 1/4" RO **on purpose**: the 2 3/8"
      strip each side is where `ED-M-FIRE-RC` goes, and the 29 1/2" masonry aperture laps the
      framed edge 2 1/4" a side so none of it shows. It costs no extra stud — 30" and 34"
      both break the studs at 96" and 112" and leave the kings at 80"/128" —
      and `structural.door_framing_module` is suppressed for it in `preferences.toml`
      because the station is the PANEL's, which sits on a bay centre by design.
    - **A blind RO is invisible to four checks by design** (`wwr`, `energy_load`,
      `reveal_alignment`, `truss_wall_opening_support`) and takes no sheathing or cladding
      deduction. It still REMOVES STUDS, so the stud solver frames it normally.
      `integrity.blind_opening_depth` is a load-time ERROR on a depth that reaches through.
    - **The ELEVATION no longer punches a hole for a blind bore, and that is correct but not
      obvious.** A wall's elevation silhouette is the union of every layer's projection, so a
      recess whose back layer is whole closes up: what a viewer sees is a recess, not
      daylight. The two hydrant bores reach the south elevation through their own symbols
      now rather than through a void. The outermost layer IS still cut — `test_e11_wall_
      penetrations` pins both halves.
    - **The buried stub is THREE PIERS since 2026-09-19 and the joist pockets are the gaps
      between them** — the same idiom one level down. `FO-M-FIRE` is RETIRED: the premise it
      was framed on ("the brick cuts the joists short of their bearing") was never true, the
      brick is 3 5/8" thick and stands 2 1/2" clear of a 5 1/2" mudsill, and `FS-M-EAST`'s
      joists run CONTINUOUS through the panel. Piers at y 65 7/8"–78" / 82"–94" /
      98"–110 1/8" (since the 2026-10-16 move), two 4" pockets on joists 005 (y=80") and 006 (y=96"). Clearances
      5/8" / 3/4" / 3/4" / 5/8", graded by `structural.through_deck_clearance` against a 1/2"
      threshold; the 5/8" pair is residue of a 44 1/4" panel on a 16" module, not a chosen
      margin. Gone with the opening: a 2-ply LVL header, four full-span 17'-11" trimmer plies,
      two LUS, two HHUS410 and the I-joist web stiffeners — and with them the joist maker's
      header table, the one outstanding document in the detail. **The subfloor cut round the
      piers is DERIVED** (`resolve/through_deck.py`, decision #78); nobody authors it. The
      pockets stay **open and un-mortared** and the plinth wants a **bond break** over each.
      **Do not widen them past ~4 1/2"**: TMS 402's pier/column line is 3t = 10 7/8" and the
      12" middle pier has 1 1/8" of room.
    **The 8" the plinth lost went into the HEAD, not into the panel** — `W-M-FIRE-HEAD` went
    11 3/8" -> 19 3/8", and **back to 16" on 2026-09-20** when the opening took 3 3/8" of it.
    The rule is the same both times and it is the one to hold: the panel TOP never moves. It
    is 64 15/16" absolute, so the mantel stays on the brick. Brick 20.4 -> 19.6 SF (the pier split, 8" of width out of the buried
    course) -> **18.9 SF** (the taller opening). Sill is 9 modular courses exactly; zero cut
    closers on the visible 45 1/2" opening; the head is **18 courses exactly** at 48" AFF.
    Steel angle lintel, not a rowlock, and since 2026-09-20 it bills by the foot of its
    section out of `prices.toml`'s `[steel_members]` instead of $0. **The $/SF brick rate
    deliberately does not drop** — a mason bills the panel on a job this small; re-rating down
    would deduct twice. It no longer claims to contain the lintel, which with a real steel row
    would have been a double-count.
    - It was a deliberate CUT COURSE at 16.7 courses until then, and the reason is worth
      keeping: the opening was 20 5/8" and sized to a TRIMLESS appliance set FLUSH in a 4 1/2"
      recess, so the brick opening WAS the appliance's frame and a course line would have left
      ~1" of daylight over it with nothing to hide it. In an 11 1/2" pocket the unit sits
      BEHIND the aperture, so the same difference reads as a shadow inside a four-sided brick
      reveal. **An aperture that reveals is more forgiving than an aperture that frames** —
      that is what the depth bought, and it is why the coursing became reachable.
  - **The surround is laid in the court's BROWN blend and WASHED WHITE, since 2026-09-13.** It
    ordered `white-brick` until then, which was never a designed choice — the Material was
    sourced to the retired porch parapet and `brief.md` says only "white metal skin". One blend
    house-wide removes a third cube of special-order brick against ~21 SF of need (~53 SF never
    laid), its 1.5-2x premium and lead time, and a second colour for the mason to lay to a line.
    **The estimate moves $0 on brick** — both rows price $/SF of face laid, so the cube arithmetic
    is off-model; do NOT re-rate the material half down to "book the saving".
    - **The wash is the LAST layer, and this is the trap.** These five walls are their own
      `open_end` node pairs, find no closed walk, take outward sign +1, and are authored S->N — so
      layer 0 lands EAST, against `W-M-E1`'s studs. `layers=(brick, wash)`. Nothing grades it:
      `advisory.cladding_side_mismatch` inspects CLADDING layers and this assembly deliberately
      has none. `test_masonry_finish.py::test_fireplace_wash_faces_the_room` is the only guard.
    - `LayerFunction.FINISH`, **not** CLADDING — CLADDING would drag a brick panel standing inside
      a conditioned room into the Glaser scope. Both are in `_BILLABLE`, so billing is identical.
      **No `ControlLayer.VAPOR`**: a silicate wash is ~80 perms, the opposite of a retarder.
    - Accepted render loss: the washed face reads as a flat near-white plane, not coursed brick
      (the wash is not in the masonry family). Coursing still shows on the 3 5/8" reveal returns.
      Do **not** reach for `Wall.layer_materials` to fix it — `resolve/topology.py` substitutes on
      the *resolved* layer, so the BOM row would follow it back to `white-brick`.
    - Sequencing, and it is real — and it got EASIER on 2026-09-20 rather than harder. The
      wash stops at the reveal returns and goes on **before the appliance is set**, or is
      masked. That used to be tight because the Amantii BI-30-XTRASLIM was **trimless** and the
      brick ran to its glass edge; the appliance now sits 1 7/8" BEHIND the aperture in an
      11 1/2" pocket, so the wash line and the appliance no longer meet at all. The mantel goes on **after the wash cures**; its hold-down
      blocking is still pre-brick. Mineral silicate on brick is non-combustible, so no clearance
      number moves.
    - Geometry: the wash is a coating and takes no depth, so the panel is the 3 5/8" brick,
      centred where `notes/east_breast_bearing.md` worked it.
  - **The appliance is a ClassicFlame 28II042FGL infrared insert since 2026-09-20, and it is
    CORD-ONLY on purpose.** It replaced the Amantii BI-30-XTRASLIM, which was fan-forced and
    sole-source at the old 4 1/2" recess. The pocket carries **both** a hardwire J-box and
    `ED-M-FIRE-RC`, a recessed receptacle, on the one dedicated 20 A `CKT-FIREPLACE` — owner's
    call, and the thing that makes "can it be hardwired" stop being a selection criterion.
    **Never convert this unit**: its safety story IS the Safer Plug thermal-sensing plug, so
    hardwiring it removes the listed device. Its genuine CSA certification is the other half
    of why it was picked over the cheaper Innoflame 28" (kept as the named alternate, and the
    route back if a hardwire connection is ever required) — that one says "CSA" with no file
    number, which is the one thing in this selection that could fail at plan review.
    **Confirm the published cutout against the delivered body before the mason lays the jamb
    piers.** `ED-M-FIRE-RC` is **not** a 210.52 wall-space outlet and must never be credited as
    one — `electrical.receptacle_spacing` cannot tell, because it accepts a device within 0.5 m
    of a room's clear face regardless of side, and this one is inside a firebox.
  - **The lintel is `BM-M-FIRE-LINTEL`, a `Beam`, since 2026-09-11** — it was prose in three
    files and an element in none. There is no lintel type in the engine and
    `FIREPLACE_BRICK_WYTHE` carries no `MasonrySpec`, so a `Beam` (free-string `size`, two
    ends, a span) is the closest honest schema. It runs `N-M-FIRE-JS-S`→`N-M-FIRE-JN-N`, the
    whole 45 1/2" panel, so 8" of bearing lands on each jamb pier and no node had to be
    invented; `top_elevation` puts the horizontal leg on the jamb tops at the opening head,
    with the vertical leg in `W-M-FIRE-HEAD`'s bed joints. Piece is an
    **L3-1/2 x 3-1/2 x 1/4 A36 HDG angle**, `size="L3.5x3.5x0.25"`: the AISC decimal spelling
    `cross_section` parses as an angle (`"L3-1/2x..."` falls through to a rectangle). It bills
    by the LINEAL FOOT from `prices.toml`'s `[steel_members]`, keyed on that section string;
    `takeoff/steel.py` takes it OUT of `structural_solids` so nothing bills twice.
  - `FO-M-FIRE` is **RETIRED (2026-09-19)** — see the pier split above. Its two live engine
    traps are salvaged onto `FO-M-ERV-OA`'s note. The first (a trimmer ply centred on the
    opening edge, half inside the hole) is fixed since 2026-09-25 — framing stands outboard
    of the outline, and a `FloorOpening.lining` steps it back further. **`header_size` branches
    on `w_ft <= 4.0`**, so 48.0" arriving as `4.0000000000000009` after a metre round trip
    takes the wrong branch silently. (`haus check` grades floor-opening headers at EIGHT feet,
    gated on a sawn-joist profile, so an I-joist opening draws the same header at any span.)
  - The mantel is `FURN-M-FIRE-MANTEL`/`FT-MANTEL-ELM-46` (American elm, `elm-mantel-12q`,
    since 2026-10-16; walnut before), a wall-mounted placeable
    (`FURN-B-PLAY-TV` idiom), 45 1/2"x11 1/2"x2 1/4", meant to sit 64"–66 1/4" AFF on
    `W-M-FIRE-HEAD`'s top (`depth` DELETED so `_carcass_depth_m` inherits from the type).
    **`Mount.elevation` IS OFF THE ROOM'S FINISHED FLOOR, and the guide said the opposite
    until 2026-09-11.** `resolve/placeables.py::_floor_elevation` returns
    `room_finished_floor_elevation(...)` and `resolved_mount_elevation` adds the mount to it;
    the subfloor plane it also resolves is only what a CEILING mount hangs from. So the
    authored `inch(64.9375)`, written for the old subfloor reading, resolves to **65 7/8"
    absolute — the mantel would float 15/16" OFF the brick, at 0 FAIL**. **Fixed the same day:
    `plan/placeables.py` now authors `elevation=inch(64)`**, and the comment block there that
    argued for the subfloor reading is rewritten rather than deleted. `EQ-M-FIREPLACE`
    was always authored on the correct reading (`inch(24)` = 24" AFF, landing exactly on the
    plinth top), which is how the two were told apart. `work_surface` is UNSET, not False, to stay out of NEC 210.52(A)'s
    wall-space rule. `[allowances] finish-fireplace-mantel-walnut` is **deleted** (not
    zeroed) and `[placeables] "FT-MANTEL-ELM-46"` carries the scope instead — an unpriced
    type is silently dropped from the bill.

- **Knee band — GONE.** East/west knee walls are 1 1/2" rafter plates now with no glazing,
  so `WIN-A-W-S`/`-N` and `WIN-A-E-S`/`-N` are deleted; those facades stop at the second
  storey (two storeys there, three on the gables, per
  `test_each_facade_block_grid_is_one_grid_on_every_storey`). The stair well's east edge
  lost its guard with the wall, so `RL-A-STAIR` gained a 3'-0" east leg (`code.R312_1_guard`).

- **Head lines.** West face: the main storey's 27" units head on one 6'-0" line off a 3'-0"
  sill; the second storey's three head at 6'-9 1/2" (27x54 on 2'-3 1/2", centre 1/2" over
  4'-6", the nearest a 24" girt module allows).
  **The 14" family does NOT — it holds the 4'-6" CENTRE line instead (owner, 2026-09-12).**
  Four leaves (`WIN-M-BATH1-W`, `WIN-M-MUD`, `WIN-S-VANITY-W`, `WIN-S-BATH-W`) came off a
  4'-0" sill onto **3'-6"**, so they head at 5'-6". The arithmetic is exact and is the whole
  reason: a 27" unit spans 36"..72" and is centred at 54"; a 24"-tall unit at a 3'-6" sill
  spans 42"..66" and is centred at 54" too. At 4'-0" they shared the head and stood 6" high
  of that centre, leaving a deep blank sill under each small unit. **A 14" unit on this face
  is dimensioned from the centre line, never from the head line** — and the 27" units did not
  move. Pinned by `test_the_west_facade_stacks_five_two_storey_window_columns`.
  South face shares a 2'-8" sill.
  **The north second storey is a ROW, not a head line**, and this entry claimed otherwise
  until 2026-09-10. `WIN-S-HALL-N`/`WIN-S-STAIR-N` are **WT-2748 at a 3'-4" sill**, heading
  at 7'-4" — the highest heads on the storey, 4" over the east row. (They were never on the 6'-0" line: commit `5487fd79` had put them at a
  3'-6" sill and a 6'-6" head with no note.) **A 48" unit cannot satisfy either half of the
  NEW-OPENING RULE on a 24" module** — the head half wants a 24" or 48" sill, the sill half
  wants 27 1/2" or 51 1/2", and they never meet, so every exact hit on offer drags a sliver
  with it for no net board saving. The rule's real intent is no redundant board, so this
  pair sits CLEAR of the courses instead, in the 2'-10 1/2"..3'-5" band; 3'-4" is its top
  even inch and it took `test_truss_girt_courses.py` from 33 slivers to 31.

- **Gables** read symmetric about the ridge before answering to anything below. The north
  gable is symmetric at **12'-0" / 24'-0"** (144"/288", both stud lines, mirrored about the
  18'-0" ridge — see **Columns** for why those stations also stack the second storey).
  **The rake is binding here and holds by 6 1/4"**: outer jambs land 130 1/4" from their
  eaves against the 124" a 5'-0" head needs; `structural.truss_wall_opening_support`
  confirms both jamb pairs bear on an outrigger within 1", and there is no third bay
  outboard — **this pair cannot move out again without a shorter unit.** The pair is
  **WT-2736** since 2026-09-10 (30x36 read too square), matching the second storey's new
  27" width so the stack is a column of one width, the attic unit simply 12" shorter under
  the rake. It could not grow taller with the pair below: a 48" unit here needs 148" of run,
  and buying the height off the sill instead lands under R312.2's 24".
  Recheck before any further move: the vent riser is 11 1/8" clear of `WIN-A-N1`'s west
  jamb (`mep_venting.py`), the PV junction box 6 1/2" clear of its framing bumper
  (`electrical.py`) — both widened by the narrowing, and a rewidening spends them back.
  `WIN-A-N1` (hosted on `W-A-N2B`) has RO 10'-10 1/4"..13'-1 3/4", clearing the x=10'-0"
  split by 10 1/4";
  at x=12'-0" it fronts `FO-A-HALL`, daylighting the stair void rather than a room — an
  amenity, not a code problem.
  **The south gable carries FOUR openings**, mirrored about x=18', reading west→east S2,
  JUL-W, JUL-E, S3. Tags gap at S1/S4 rather than renumber (would break the surviving units'
  GlobalIds):

  | station | tag | type | head | outer jamb | allowed | margin |
  |---|---|---|---|---|---|---|
  | 11'-4" / 24'-8" | `WIN-A-S2` / `WIN-A-S3` | **WT-1424-FIX** (14x24) | 4'-8" | 129" / 128" | 116" | ✓ 12" |
  | 16'-0" / 20'-0" | `WIN-A-S-JUL-W` / `-E` | **WT-2754** (27½x54) | 7'-2" | 178 1/4" | 176" | ✓ 2 1/4" |

  One 2'-8" sill under all four, heads stepping with the rake. Juliets hold a 20½" clear
  bearing pier under `RB-HOUSE`'s south bearing point (14" required).
  **The corner pair (`WIN-A-S1`/`S4` at 3'-4"/32'-8") is deleted, and its 8" column miss**
  (against the 4'-0"/32'-0" column below) **is permanent** — at 6:12 there's 21 1/2" of roof
  over the floor there, a 14" RO must sit on a bay centre, and every south column below is
  on a stud line. **Do not "fix" that 8" by moving these two** — it trades a clean framing
  module for a header the rake will not take.
  The mirror about x=18' is the rule that actually governs a gable, and the one thing that
  has survived every position tried here.

- WT-1424 is still used wherever a bigger unit won't fit — chiefly the mudroom. Under the
  south rake it handed off to WT-1448, then WT-1436, and is back on WT-1424 (→ DESIGN-LOG.md).

- **Tempered twins.** `WT-1424-FIX-T`, `WT-2736-FIX-T`, `WT-2748-FIX-T`, `WT-2748-T`,
  `WT-3036-T`, `WT-3048-T` match their parents
  in every dimension, differing only in glass, for the ten R308.4 units (wet room, within
  24" of a door, within 60" of a stair). Not width families — no facade/framing rule sees
  them; adding a tempered unit is a retype, never a move. All three glazed *door* types are
  tempered outright (R308.4.1 has no location test).

- The east bearing wall (`WIN-S-BED1`/`BED2`) takes the standard bearing cap — 27½"
  (`WT-2754`/`WT-2754-T`), same rule as every other bearing wall. An earlier 30" exception
  here was tried and reversed (→ DESIGN-LOG.md). Lesson: when a width cap looks like it
  forces an R303.1 area failure, check height before moving the cap — area is width x
  height.

### Ventilation, ducts and soffits

- **Holes through floor members are graded (decision #117).** Every TJI 230 crossing reads ESR-1153
  Table A (`plan/framing_charts.py`): drilled hole = OD + 1/4", edge to support face >= 6"/12"/18"/24"
  by size, 2 x the larger hole clear between holes. The attic vents are one lane set (suite x=7'-6",
  WC 8'-1.8", BATH1 on x=3'-4"; a cut end's face is its plate or beam edge, 117.25"); move one and re-grade all three (`notes/framing_bore_limits.md` §11).
- **ERV: Broan B210E75RT, home-run distribution in STANDARD PARTS** (`plan/mep_erv_l1.py`).
  Redesigned 2026-09-12 (BLD-08): the topology did not change, what it is built from did.
  - **A ceiling valve takes its run's end on a derived stock elbow; a run ends level >= 2" over
    the collar** (`resolve/terminal_drops.py`, 2026-11-10). Under the stamped elbow's 6" it is
    `mep.fitting_pattern` UNKNOWN unless the run names that vertex in `adjustable_elbows`
    (the 4.75" adjustable; STUDY, notes §10.16); a collar mid-run or under the run FAILs `mep.duct_connectivity`.
  - **No proprietary tube anywhere.** The 160 mm/75 mm radial manifold and its semi-rigid
    tube had three US sellers and no Minnesota dealer, and the owner's decision is not to
    buy one. Every radial is **4" galvanized snap-lock** (`material="galvanized"`), every
    trunk and riser **6"/8" galvanized**, every terminal a **100 mm steel disc valve** on a 4"
    collar (125 mm on `REG-B-SUP2`; both basement supplies are sidewall valves since
    2026-11-10; 2 1/4x10 aluminium grilles in the five floors; one white
    family with System 1's aluminium since 2026-10-31, `notes/air_distribution_products.md`,
    types in `plan/air_terminal_types.py`), and every manifold a **fabricated galvanized plenum** — 8" inlet
    collar, N x 4" start collars each with a butterfly damper, mastic-sealed — from any
    sheet-metal shop, exactly as `EQ-T-ERV-MIXING-BOX` already is. Tags did not change
    (`EQ-T-ERV-MANIFOLD-6/-6-EXH/-10`); five `type_ref`s, the price rows and the goldens key
    on them. **4" and not 3" is a CATALOGUE decision, not a pressure one**: 3" pipe and
    collars are stocked but 3" dampers and grilles are a thin Amazon-grade catalogue.
  - **The fan curve is typed data now, and it closes `plans/buildability.md` open question
    3.** `EQ-T-BROAN-B210E75RT.fan_curve` carries all ten published points (214 cfm @ 0.1"
    w.g. down to 176 @ 1.2") plus `fan_curve_max_static_in_wg=1.3` — a HARD CEILING above
    which the core deforms, a different statement from the curve's last point. The old
    "0.2" vs 0.4"" argument was never a disagreement: they are two stations on one curve.
    **`ventilation_cfm` stays 210** and it is a design INTENT, not a promise the curve can
    keep — no real duct system lands under 0.2" w.g. The number that governs is MN 1322
    R403.5's **203.0** (4,900 sf CFA).
  - **Three new checks.** `mep.erv_static_budget` (ADVISORY) computes Darcy-Weisbach/Colebrook
    over the whole system and reads the curve at it: **0.428" w.g. worst path, 204.6 cfm
    delivered** (2026-11-10, §10.15; §10.10: die-stamped elbows at C 0.22, the BD8 dropped,
    the `DuctStandard` port kits counted), on the SUPPLY side; extract 0.417. It
    counts the two 8" hoods now (RenewAire FA8, 23.3 / 22.7 Pa), which it never did, and the
    valves' published curves; the risers carry their real flows (164/150 cfm) and the basement
    plenums read their 6" trunk collar at 210. **204.6 clears R403.5's 203.0 by 1.6 cfm**,
    inside the chart-reading error, so commissioning still closes it; the 10" hood is the
    margin option (`notes/erv_static_budget.md` §10). It reports the 6 cfm against the 210
    design rate as UNKNOWN, never a FAIL — whether 204.6 is ENOUGH is
    `code.N1103_6_whole_house_ventilation`'s question, and it grades this figure.
    **The extract side was authored at 265 cfm against a 210 cfm machine
    until 2026-09-15** — summed per plenum and never per side, which is why nothing caught it.
    The governing side swapped three times that day: rebalancing took the worst path off
    DU-M-ERV-R-PLANT and the static 0.459 -> 0.417; `DU-ERV-EA` at 8" took extract to 0.355
    and handed the lead to supply at 0.406; moving both hoods to the NORTH face let
    `DU-ERV-OA` go to 8" as well (0.132 -> 0.032) and handed it back to extract at 0.350.
    `mep.erv_manifold_ports` (INTEGRITY, **blocks**) grades the "10 of 10" prose.
    `mep.room_heat_source` (ADVISORY) is the radiant arithmetic. Oracles:
    `notes/erv_static_budget.md`, `notes/room_heat_loss_baths.md`.
  - **`DuctProductType` is keyed exactly like `prices.toml`'s `[ducts]`** — the
    (material, nominal diameter) pair — so a run that prices as 4" galvanized cannot resist
    as something else. The engine owns the physics; the house owns the ASHRAE roughness and
    bend coefficients, on the row. A run whose pair names no row is UNKNOWN by that pair,
    never given a default epsilon.
  - **Broan's manual asks for an 8" trunk above 200 cfm with long runs, and this house now
    obeys it in full.** Both outdoor legs went to 8" on 2026-09-15. `DU-ERV-EA` first
    (0.167 -> 0.044), which bought almost nothing because supply took over as the governing
    side within a hundredth of an inch; then `DU-ERV-OA` (0.132 -> 0.032), which had been
    blocked on GEOMETRY rather than money — at its old chase station an 8" envelope overran
    the shaft's east face by an inch — until its hood moved to the north wall and its riser
    left the chase. **`notes/erv_static_budget.md` §7 is now spent.** The only large term
    left anywhere is `DU-ERV-RISER-EXH` at 0.189, 58% of the governing column on its own.
    The extract elbow audit that gap used to fund is SPENT (D3); at 0.005 in. between the
    two columns, the next real move has to take both down together.
    §8 is the commissioning spec, and its real point is that an ordinary flow hood reads
    25-30% low below 150 cfm: a **TSI Alnor LoFlo-class** instrument is required equipment.
  - **THE BASEMENT IS FOUR CORRIDORS AND TWO 36" PLENUMS (D3, 2026-09-19).** The six
    basement radials used to leave their plenums' centre points at one flat 7'-6" and run
    straight through the drain field: 23 reported interpenetrations and three stud bores,
    two of them in a BEARING wall. What replaces it:
    - **The plenums are house-local** (`EQ-T-ERV-PLENUM-B-SUP/-EXH`), each a 6" trunk, a 6"
      riser and two 4" collars on stations that are its shop drawing. Since the ERV moved to
      the sink (2026-11-21, §10.31) MAN-SUP is 20" and straight over the supply port (the trunk
      is a vertical drop); MAN-EXH is 36", south of DU-ERV-OA's row, the riser into its north
      face, its collars on the two ends.
    - **FS-M-WEST's bays are not available and never were.** Its I-joists span x, so its
      bays run east-west while every basement radial travels north-south. The band between
      the joists' underside and the top of the drain zone is 2 3/4".
    - **The corridors that ARE clear**, measured: SAUNA-EXH on x=1'-7" (W-B-CW's bay) at
      82 1/4"; and the furnace room's east strip south of the plenums — GYM on x=9'-0" at
      84" and PLAY on x=9'-6" at 83 1/8", BATH straight east over both at 89" (2026-11-21).
      Both chase risers come down the west band (x 2'-3"/2'-8") and turn east south of the
      outdoor rows, so nothing crosses OA or EA.
    - **Nothing crosses `ST-B2M` (2026-09-22).** The old "east chase" (belt at y=29'-6",
      then x=17'-0") was continuous only by passing over the flight, 1"-17" into R311.7.2's
      6'-8". `code.R311_7_2_stair_headroom` counts runs now and the router refuses the
      flight (`resolve/stair_headroom.py`). GYM goes through the workshop (W-B-CW3, y=17'-4
      3/4", W-B-HALL-W) to the hall's x=17'-0" lane; PLAY crosses the WH alcove (`routing=CHASE`,
      `SF-B-BATH` retired 2026-11-25), out of `W-B-BA-E`, north up the hall at x=16'-9" to y=20'-6",
      then east into `W-B-CN2`'s 240"-256" stud bay to `REG-B-SUP2`, a sidewall valve on the
      theater face (2026-11-10); GYM runs over the bath's ceiling cavity
      to `REG-B-SUP1` in `W-B-CS3`; BATH ends at a ceiling valve in the new bath (§10.32).
      Framed-wall crossings are clear stud bays or over a plate: nothing is bored or headed.
    - **East of x=18' everything rides `FS-M-NE`'s webs** (decision #112, no cast sleeves). The
      `W-B-N1` restraint blocking closes the four north bays (y 32'-36') at x=21'/27'/33', so
      `PR-B-KITCH-DRAIN` runs straight west in its own 34'-35' bay and **bores the 27' and 21'
      blocks** (2 1/2" at mid-depth, net section in the basis note §4; the engine grades it
      UNKNOWN, the fabricator's chart), then jogs 6 1/4" north on a 45 pair through the web
      opening at x=240" to cross the plate in the 35'-36' bay. No field cleanout and no
      theater ceiling panel (`CO-B-KITCH-FIELD` is gone). If the fabricator refuses the bores,
      the old route (south into the unblocked 31'-32' bay, west, back north at x=240", plus a
      ceiling access cleanout) is the fallback. The kitchen supply risers stand in the
      35'-36' bay and jog back to the old stops.
    - **PR-B-SAUNA-VENT shapes all of it.** It runs x=9'-0" from y=7'-9" (2026-11-25) to 34'-6", rising
      -20" to -15 1/2", so every east-west lane in the west half crosses it and the crossing
      elevation depends on where. That is why both sauna radials come east along y=1'-8 1/2"
      and y=3'-2", south of the vent's corner.
    - **The gym radial no longer crosses the gym** and `RM-B-GYM.exposed_services` says so.
  - **`D-B-FURN` HAS A FLAT NAILER AND NO CRIPPLES (B1, 2026-09-22).** `W-B-CW` is
    authored `NONBEARING` — `FS-M-WEST`'s joists run parallel to it on the 208"/224" lines
    and nothing bears on it — so the opening takes IRC R602.7.4's flat nailer, 1 1/2" tall,
    and no cripples above it: a `flat 2x4 nonbearing` since 2026-10-29, the 2x4 wall's own
    width. The derived 81 1/2" RO lets `PR-M-S-BATH1-DRAIN` (x 5'-0") notch it 0.09" (owner
    accepts; 1.41" left); `PR-B-MAIN-DRAIN` (x 6'-0") passes over it. **Do not put a
    bearing header back here without re-reading `notes/framing_bore_limits.md` §8-§9**, and
    do not land anything on `W-B-CW` — it stops being nonbearing, and the flat header with it.
    `DU-B-ERV-R-SAUNA-EXH` is at **x=1'-7"** in `W-B-CW`'s second bay since
    2026-10-31 (`-SAUNA-SUP` left it 2026-11-11, a tee off GYM; `-BENCH` tees off `-EXH`) (out of the panels' NEC 110.26(E) dedicated space) and
    `DU-B-ERV-R-GYM` passes through `W-B-BT-W`'s stud bay into the bath's ceiling cavity;
    neither cuts anything. `stud_bore` reads a member shorter than two depths as UNKNOWN (§6a), so a hole
    in a short cripple no longer reads legal — passing BETWEEN cripples is still the thing to do.
  - **THE PLUMBING MOVED TOO (P1-P3, 2026-09-19), AND THREE NUMBERS ARE WORTH KEEPING.**
    The two basement vents stopped sharing the y=34'-6" line into the chase —
    `PR-B-BATH-VENT` drops 2 1/2" under and `PR-B-SAUNA-VENT` takes its rise EARLY, because
    **a vent must be graded to drain back (P3104.1) and no check in this engine reads that**,
    so a vent is one decision end to end and never a tier per crossing. The cold trunk's
    north-south lane moved x=5'-0" -> 4'-9", off `PR-M-S-BATH1-DRAIN`'s riser. And the
    same-band supply crossings step **UP, not down**: the cold band rides inside FS-M-WEST's
    I-joist web, whose window is -10 1/2"..-1 3/8", so two inches down puts a 1" copper's
    invert 7/8" into the bottom flange — the hot band hangs below the joists and has no such
    limit. **Every run-vs-run clash is closed since 2026-10-08** and `mep.run_interference` is
    unsuppressed, ratcheted at zero by `test_catlin_erv_clearance.py`. Three hot runs
    (`PR-A-HW-STUBATH`, `PR-B-HW-SUITE`, `PR-B-HW-KITCH`) wear a **1/2" fiberglass sleeve,
    R-3.1** (Owens Corning 722579; IECC R403.5.3 asks R-3), because a 1" jacket's 2.88" did not
    fit where they cross drains; do not "upgrade" them back to 1" without re-running the check.
  - **Three manifolds map to CAVITIES, not storeys.** Level 1 = basement ceiling, machine in
    RM-B-FURNACE. Level 2 = RM-M-MECH, feeding both main-storey CEILING grilles and
    second-storey FLOOR boots because both open into the one FS-S-WEST/EAST cavity. Level 3 =
    FS-ATTIC deck at the chase head. Moving a terminal between storeys is free; moving it
    between cavities is a new radial off a different manifold.
  - **Machine at (6'-8 7/16", 29'-10"), east of the dry-fire lane (2026-10-17; 3/16" west
    2026-10-29).** The case (x 68.04–92.84", y 347.5–368.5") sits east of the lane (x <= 68")
    and the furnace room's open floor, 1 1/8" short of `W-B-ESS-S`; north of that is
    `EQ-B-ESS-BATT`'s 36" zone (y >= 378"), graded as a rectangle by `advisory.ess_clearance`.
    Moving it any further west puts it back in the lane. `DU-ERV-OA`/`-EA` cross the lane at
    78 1/2" AFF, wrapped bottoms over 72".
  - **The NW chase is the only riser and is full** (re-packed 2026-09-23): `DU-ERV-RISER-SUP`
    and `DU-ERV-RISER-EXH` (6", bare — house air, IECC R403.3) at y=33'-10.8", `DU-ERV-EA`
    (8", 1" vapour-sealed wrap) at (2'-0.6", 34'-9.5"), `VR-M-STACK`'s pair at x=10"
    (vent 34'-4.9", radon 34'-11.1", 6.2" apart so they straddle the attic's 34'-8" joist;
    the bundle jogs east at +19'-6" and exits the gable side by side, vent on x=9'-7 1/2",
    radon on 9'-1.3") and three conduits. The supply manifold's missing feed is blocked by
    the 2.7" gap between the EXH riser crown and EA's wrap, not by the radon. **No branch vent
    enters the chase any more** (2026-09-24): the main-floor vents rise up `W-S-SN2` into
    `PR-S-BATH1-VENT`, and every other vent ties onto the stack's attic jog or its riser.
    Nothing else goes in that chase.
  - **Every ERV riser through a deck stands in a drawn hole**: `FO-M-ERV-OA` (FS-M-MECH, the
    two ERV holes merged 2026-09-23), `FO-S-ERV-CHASE` and `FO-S-ERV-LAUNDRY` (FS-S-WEST),
    and `FO-A-ERV-CHASE`, `-HPFEED`, `-HPFEED-E`, `-BED3`, `-BED3-E`, `-BATH1` (FS-ATTIC);
    System 1's attic risers likewise (`FO-A-HP1-SUP`, `-RET`, `-SUITE-RET`, `-BED3-RET`). Each
    must also be listed in `FS-ATTIC.openings`. A hole inside one joist bay takes no framing; one that cuts a joist gets a
    header and trimmers bearing to bearing, and the joist maker's header table governs.
    `tests/test_catlin_erv_clearance.py` pins it.
  - **The two outdoor hoods are STACKED on the NORTH face** (moved off the west facade
    2026-09-15): `EQ-M-ERV-HOOD-OA` intake (3'-4", 37'-1 1/4") +5'-0" on `W-M-N3B`;
    `EQ-S-ERV-HOOD-EA` discharge (2'-0", 37'-1 1/4") +17'-0" on `W-S-N3B`, 12'-0" apart,
    exhaust over intake. The y is the CLADDING face (36'-7 1/4") plus half a 12" box — both
    hoods hang ON the panel and are entirely outdoors, which is why both carry `room=None`.
    - **They left the west face because each run had to sweep the chase to reach its hood**,
      and the two sweeps carried twelve measured interpenetrations between them — including
      `DU-ERV-EA`'s basement leg running INSIDE `PR-B-KITCH-DRAIN` for 4'-3". Both runs are
      now clear of every duct and pipe in the house and of each other.
    - **The intake is at +5'-0" and the extra foot is NEC 110.26, not snow.** `ED-M-HP3-DISC`
      is on this wall at (4'-4", +3'-6"); its working space is x 3'-1"..5'-7" and runs to the
      greater of 6'-6" above grade or the top of the equipment — the can is 9 1/2" tall, so
      +4'-3 1/2" governs and a 12" box centred on +4'-0" sat inside it.
    - The north face is crowded and the intake's station is what is LEFT: `EQ-M-HP3-OD`'s
      cabinet holds x 0'-0"..2'-10 3/8" with a 12" rear coil clearance, and `D-M-ENTRY`'s RO
      holds x 6'-4 5/8"..9'-6" (its derived Therma-Tru RO since 2026-10-29). x=3'-4" is also the only one of `W-M-N3B`'s four legal stud-module
      stations the duct can stand on — the other three are each inside a pipe.
    - Exhaust must stay the UPPER hood: `mep.erv_outdoor_terminals` measures 3-D distance and
      13' of rise alone clears its 10' rule (→ DESIGN-LOG.md, "Ventilation, ducts and
      soffits"). Neither hood may turn and travel inside the wall: an 8" duct in 2" of
      elastomeric is 12" OD against a 5 1/2" stud cavity, so each must be a straight
      through-wall penetration. `test_catlin_erv.py` pins this stack order.
    - **BOTH HOLES ARE MODELLED, AND THE DISCHARGE MOVED 8" TO GET ONE (2026-09-11).**
      `AO-M-ERV-OA` and `AO-S-ERV-EA` are 9" `RoughOpening`s — the bare 8" duct plus a foam
      annulus, the hood plate over it — each naming its duct in `penetration_for`, which keeps
      `mep.run_through_opening` from reporting the hole and makes `mep.duct_penetration_fit`
      grade the fit (bare OD + 1/4" annulus) instead. Before them an
      `Equipment` placeable resolved NO solid and the wall carried no void, so the hoods
      drew in no elevation, section or GLB and the cladding read unbroken across both ducts.
      A 9" RO lands wholly inside a bay, so it takes no header, jack or king; it does pack
      girt blocks at its jambs (+9 house-wide, `test_hardware_takeoff.py`).
    - **The discharge is at y=34'-0" because 34'-8" was `stud-001`.** W-S-W1B frames studs at
      400"/416"/430 3/4" and the duct sat dead on the middle one, boring a bearing 2x6 that
      R602.6 allows 2 1/5" of. y=34'-0" is the bay centre, 3 15/16" to each stud. **Only the
      HEAD moved**: carrying the whole leg south would have stood its riser 4 1/2" from
      `DU-ERV-OA`'s, two 6" ducts overlapping, so the run turns south 8" at +17'-0" inside
      the shaft and leaves the wall square.
    - **The intake cuts girt course 003 and that is accepted.** `AO-M-ERV-OA` clears both
      studs but z 44 11/16"..51 5/16" crosses the course at z 48"..51 1/2". A girt is a KDAT
      2x4 laid flat in free air carrying the panel's wind load into the blocks either side,
      not gravity — broken in one 14 1/2" bay with the curb screwed to the cut ends. The
      discharge cuts nothing, clearing every course by 5 3/16".
    - **The wall line has no bare metal (2026-10-31).** Both legs wear one 1" layer of AP
      Armaflex (R-4.2) end to end; the wrap stops in the stud bay, the sheathing annulus is
      low-expansion foam and the ccSPF wraps the duct outboard. `SP-M-ERV-OA-SEAL` /
      `SP-S-ERV-EA-SEAL` (`SleevePenetration.serves_duct`) model the seal and bill it as
      `wall-seal-8in`; the wrap solid stops at the sheathing (`resolve/duct_wrap.py`).
      Sequence and owner: `notes/air_distribution_products.md` §9.
- **A duct or machine inside a `Soffit` NAMES IT via `soffit_ref`, and the clear section is
  DERIVED — never author a clear width.** `mep.duct_soffit_occupancy` derives the cavity from
  the soffit's own drop, `FramingSpec` member, 5/8" lining, and a 2" hanger gap; an authored
  width is a second source of truth that drifts the first time framing changes. Current
  derived boxes: `SF-S-DUCT` 41 1/2" wide, drop 14 1/8" (clear section 37 1/4" x 12"), its
  north end on `W-S-CLN-S`'s hall face. `SF-S-HP1` (the air-handler box) retired 2026-11-11.
  **Three soffits were retired on 2026-09-13** — `SF-B-HALL`, `SF-B-GYM` and `SF-S-SUITE` —
  each one built only to satisfy `mep.run_in_finished_volume`, each replaced by a
  `Room.exposed_services` sentence on `RM-B-STAIR`, `RM-B-GYM` and `RM-S-SUITE` (the suite's
  dropped 2026-11-16: nothing hangs there any more). `SF-B-BATH` went with the old bath
  (2026-11-25): `DU-B-ERV-R-PLAY` crosses the alcove as `routing=CHASE`.
  `DU-S-HP-SUITE` is `DuctRouting.EXPOSED` with an AUTHORED centreline (100 1/8"
  storey-relative), the bedroom side-collar idiom: without it `_derived_base_z` falls back to
  the storey datum. Since 2026-11-16 it is a 6" round that ENDS on the straight register box behind
  `REG-S-HP-SUITE` in W-S-C2B's cripple bay; the loft boot `REG-A-HP-WEST` (rotation 0) has its
  own run, `DU-S-HP-WEST-BOOT`, off the trunk's crown west along FS-ATTIC's y 160-176 bay.
  A run never passes through its own terminal.
  - **A box's LONG plan dimension is its axis; every occupant is measured ACROSS the other
    one.** Near-square soffits need this ordering chosen deliberately, or
    the check grades the trunk's travel as "width" and never compares lane to machine.
  - **A hatch through a soffit must be AUTHORED as `Soffit.openings` (`SoffitOpening`,
    `model/floors.py`)**, or `resolve/framing/soffit.py` never cuts the rungs it crosses —
    an unauthored `Furniture` access panel is invisible to `structural.member_interference`
    (placeables vs. members is untested), and the model asserts an unopenable panel at 0 FAIL.
    - A cut rung becomes **stubs** carrying the header, keyed `-004a`/`-004b`; an edge landing
      on a rail takes no header. `structural.soffit_opening` grades the header on deflection,
      oracled by `notes/soffit_rung_deflection.md`. Not a duct penetration — a duct leaves
      through a soffit's END (`along` clip); a hatch through a ladder rail is a different
      check.
  - **`CHASE` routing (a framed shaft not modeled as a `Soffit`) is a declared unchecked
    case** — do not rely on it for clearance.
  - **EVERY HEAT PUMP NOW CARRIES ITS PUBLISHED RATINGS TABLE, NOT TWO SCALARS** —
    `EquipmentType.heating_ratings` in `plan/equipment_types.py`, one `HeatPumpRating` row
    per outdoor temperature with a `basis` and a required `citation`, read at the site's
    design temperature by `takeoff/hvac.capacity_at` (decision #76). Rows are NEEP's ccASHP
    listing except the two at −15 °F, where this site designs and NEEP publishes nothing.
    **NEEP is the only public source with a MINIMUM column**, and the minimum is what
    `mep.heat_pump_turndown` grades: **System 1 modulates down to its load only below
    −6.1 °F and cycles above it**, which `mep.heating_capacity`'s +6,789 Btu/h margin cannot
    see. All of it is ADVISORY, not FAIL (decision #77). The whole case, the three tables and
    the owner's 2026-09-18 decisions are in `notes/heat_pump_turndown.md`.
  - **`EQ-T-GREE-FLEXX-ULTRA-24-AH`/`-OD` is the live heat-pump type for
    `EQ-S-HP1-AH`/`EQ-M-HP1-OD`, and its provenance is CLOSED (2026-09-12, BLD-08).** The
    `# TODO verify datasheet` that stood here is gone because the figure was verified, not
    because it was waived: **21,000 Btu/h at -15 F, COP 1.57**, read verbatim from Gree's
    `GREE_FLEXX_ULTRA_EXTENDED RATINGS_08272024`, model FXU24, 70 F return, **"MAX OUTPUT"
    band** (137% of the zone's 15,365 Btu/h block load, unaided — **the load figure was
    15,164 until the block-load correction of 2026-09-18, then 15,410 (136%) until WIN-A-S2/-S3
    went WT-1424 on 2026-09-23; neither the unit nor the argument moved, and `notes/block_load_basis.md` says what did**). NEEP ccASHP **id 504980**
    lists the unit as ENERGY STAR Cold Climate with a -22 F maximum of 18,000 Btu/h at
    **COP 1.36** — same capacity as Gree's own -22 F row, lower COP; quote NEEP's when a
    figure must be conservative.
    **AHRI 215213329 certifies SEER2/EER2/HSPF2 and the 47 F and 17 F points ONLY**, so the
    -15 F number is a manufacturer rating with no certificate behind it. Say so at plan
    review rather than pointing at the AHRI number.
    **Two misreads corrected in the same pass, neither changing the decision:** airflow is
    **760 cfm at 0.5" ESP (speed 3)** — 850 cfm is the only speed that reaches 1.0", and the
    "760 at 1.0"" this file carried was the wrong column; and the heat kit is a
    **field-installed accessory** (5/6/10 kW) the cabinet accepts, not factory-fitted — the
    interlock argument that drove the retype is untouched, because what the DUC24 lacked was
    the aux-heat TERMINAL and this cabinet has it.
    HSPF2 10.0. Depth is 18 1/8" (→ DESIGN-LOG.md, "Ventilation, ducts and soffits" for the
    two retypes this replaced).
    **Warranty stays an owner call**: 5 parts / 7 compressor standard, 10/10 only through a
    Gree Select Dealer with 60-day registration. Owner-supplied is NOT void, just not Select.
  - **A `# TODO verify datasheet` marker on any equipment type is not documentation debt —
    every clearance, lane, and velocity downstream of it is provisional** until the type is
    replaced with a verified one; re-check all of them when it is.
  - **System 1's air handler is on `RM-A-EAST-UNFIN`'s deck (2026-11-11)**; `SF-S-HP1` and
    the closet hatch retired, because no closet soffit gave the front-panel service zone
    (→ DESIGN-LOG.md, "System 1 moves to the attic"; `notes/flexx_ultra_geometry.md`).
    Horizontal, length east-west: return in at the east end, discharge west, front panel
    south onto open deck (its 24" zone checked clear by hand; `mep.air_handler_coordination`
    stays UNKNOWN with no enclosure to test). Consequences that must stay true:
    - **`EQ-S-ERV-MIX` is the return plenum on the cabinet's east face**, 4" off the case:
      any closer and the return neck's end is credited to the box, not the cabinet, and
      `mep.erv_blower_interlock` goes N/A. `DU-S-HP-RET`, `DU-S-HP-SUITE-RET-UP`,
      `DU-S-HP-BED3-RET` and `DU-S-ERV-HP-FEED` all end in it, so fresh air mixes upstream
      of coil and heat kit. `DU-A-HP1-RET-NECK` is 20x16 and that return opening is
      INFERRED; measure the delivered cabinet before the neck is built.
    - **The ERV interlock stays; no dedicated upper ERV supplies (2026-11-12).** Ventilation-only
      blower energy is roughly $25–70/yr, against thousands for a second duct network.
      Commissioning: set the AH's fan-only speed to the lowest that still meets room airflows.
    - **`EQ-A-HP1-SUP-BOX`** (22 1/2 x 14 x 23 shop box; `PLENUM`, a passive box walks pass through)
      takes the published 11 5/8 x 16 3/4 supply aperture and drops a 12x12
      (`DU-S-HP-SUP-DROP`) as a top take-off into the 18x8 trunk in `SF-S-DUCT`, 6" from the
      trunk's north cap, which that take-off earns (decision #129). Its solid
      floor is Gree's "solid bottom first 6 in" below the outlet.
    - **The heat kit sits inside the cabinet's discharge half**, power port only;
      `blower_interlock_ref` to the AH is the relation that pardons the overlap.
    - **The cabinet stands on `SL-A-HP1-PLATFORM`, 4 1/4" up** (3/4" ply on 2x4s on edge),
      which is what lets the primary condensate port carry Gree's trap above the deck. Its
      emergency pan (IMC 307.2.3, over finished ceilings; required although the attic is
      conditioned) is declared (`secondary_drain_pan`, `float_switch_ref="EQ-M-HP1-OD"`) but
      not drawn; its rails add about 1", which the canvas connectors absorb.
    - **The attic floor boots stand on 6" rises** (`DU-S-HP-STUDY-BOOT`, `-EAST-BOOT`,
      `-WEST-BOOT`, `plan/mep_hvac_branches.py`): `mep.register_reach` wants each neck within
      4" of its run's section. WEST leaves `DU-S-HP-SUITE`'s side because that duct is under a
      joist.
    - **Condensate goes to `FX-B-UTIL-SINK`** (`plan/mep_condensate.py`): `PR-A-COND-HP1` down
      `W-S-DC2`/`W-M-CLN` beside the attic bath stack, and `PR-M-COND-HP3` east in `W-M-N2`,
      down `W-M-C5B`/`W-M-C5`, and west in the FS-M-STAIR bay south of the stairhead (never
      `W-M-STRW`: its mudroom bays are open), both south of `RM-B-ESS` and in the furnace
      room's one free lane at x 8'-2".
      `EQ-B-HP2-GYM`'s is `PR-B-COND-HP2-GYM`, by gravity (owner, 2026-11-14): 28" exposed on the
      gym face over `D-B-SAUNA`, then in `W-B-CS`'s and the sauna north walls' stud cores onto
      `PR-B-COND`'s drop at x=17'-4" (2026-11-25). The sauna ceiling void is above any head's drain.
    - **`REG-S-HP-RET` is a ceiling filter grille in `SF-S-DUCT`'s underside**: `AO-S-DUCT-RET`
      is exactly its 24x12 neck, and the return duct (not the soffit cavity) is behind it
      (IMC 601.5; no check catches a cavity return). The neck is the rack plus the shop filter
      box, 25 1/8" up to `DU-S-HP-RET`'s top; the run enters its east face top-aligned (a side
      `TerminalNeckInlet`, 2026-11-21), so the box draws as itself, not as a drop. 455 cfm on a stock 12x24x1 (14x25x1
      does not fit: 12.5" clear in y); static budget and change-out drop in
      `notes/air_distribution_products.md` §5. `RM-A-EAST-UNFIN` returns through
      `REG-A-HP-EAST-RET` on `EQ-S-ERV-MIX`'s south face, damper-locked at 35 cfm.
    - **RM-S-PLANT is SEALED and takes no System 1 or ERV air** (owner, 2026-11-12;
      `notes/plant_room.md`, oracle `notes/plant_room_moisture_budget.md`). Its humidity is the
      watering; a hand-set high/low transfer pair through W-S-C1 (`REG-S-XFER-PLANT-HI`/`-LO`) to
      Study 2 is the humidity control, the door `D-S-PLANT` a sealed steel prehung on a hold-open
      closer, heat a 1500 W fan heater on `CKT-PLANT-HEAT`, four motorized rollers. Every box
      through its membrane is air-sealed (derived). `mep.ventilation_distribution` is
      suppressed for it with that reason. Study 2 takes the 75 cfm: `REG-S-HP-STUDY2-S` on
      SF-S-DUCT's south face, a glass wash past D-S-PLANT. `DU-S-HP-SOUTH`'s 250 = STUDY2 75 +
      75 + the attic desk 100.
    - **BED1-3 use straight 6" side collars.** BED3 is at y=27'-6", centreline 100 1/8"
      above the second-storey datum, through W-S-BW3 above D-S-BED3's header; its collar
      clears the south king by 1/2". Close the shadow gap and cut the local resilient
      channel as for BED1/2 (plan/mep_hvac_branches.py).
    - **A wall grille on `W-S-C4B` is NOT buildable — do not re-propose it.** It is the
      x=18' bearing line (`RB-HOUSE`'s load path); cutting a stud puts the plate at
      f≈1,940 psi against Fb≈1,310.
    - **`Mount.elevation` is above the finished floor.** Registers resolve a body and
      wall mounts are checked against their host face and overhead surface. Duct elevations
      are storey-relative: subtract the floor build-up when aligning a wall grille to a duct.
      Author every ceiling terminal off its own room's ceiling, never a borrowed comment.
    - `REG-S-HP-STAIR` is a SIDEWALL grille (`REG-T-HP-SIDE-1206`) in `SF-S-DUCT`'s west
      lining at 96 1/4", y=23'-6 5/8" (between the ladder studs) — do not revert it to a
      ceiling grille above the room's own return. **Every terminal's in-cavity part is a
      `TerminalNeck` now and `mep.terminal_neck_fit` grades it** — move a register and that
      check says whether its boot or collar still fits.
      `REG-A-HP-STUDY` floor boot sits at (18'-10", 3'-4"), rotated 90° beneath the
      desk near the centreline wall, clear of its chair. **The study branch is one straight
      10x6, `DU-S-HP-SOUTH`, in SF-S-DUCT (2026-11-15)**: an 18" flat-bottomed offset
      transition off the trunk's cap, then three collars on straight faces (east y=4'-10 5/8"
      to `REG-S-HP-STUDY2`, east y=3'-3 1/2" to `REG-S-HP-STUDY2-S`, top straight up to
      `REG-A-HP-STUDY`) and a cap. `mep.takeoff_collar_fit` holds the spacing. See
      `notes/system1_study_supply.md` for selection and aiming.
      **Nothing grades a placeable against a register** — check by hand when moving one.
    - **The study branch cannot travel in `FS-ATTIC`** (its joists run in x); near x=19'-6"
      every hole lands inside `W-S-C1`'s no-hole zone, and no duct small enough to dodge it
      still moves 250 cfm. It stays in SF-S-DUCT.
    - **The return path is door undercuts, held to 1/2"-3/4" (owner, 2026-11-06, #21):**
      interior doors are stock prehungs cut on site; `DoorType.undercut` /
      `TRIM-STANDARD.door_undercut` (1/2" default, 3/4" on the relief doors) feed the leaf,
      A-601's Undercut column and `advisory.door_undercut`. The old 1 1/4"-1 3/4" undercuts are
      withdrawn. At 3/4" the bedrooms, suite, studio, plant and east loft miss 3 Pa
      (`mep.door_transfer_air` ADVISORY; grilles or jump ducts are open in `plans/TODO.md`).
      `D-S-PLANT` stays 1/2" (interlocked damper). Arithmetic: `notes/system1_return_path.md`.
      Sealed doors (2026-11-03): `D-S-BATH1` (makes up through `REG-S-XFER-BATH1`/`-VANITY`),
      `D-B-SHOP` (through `D-B-FURN`, which must keep its undercut), `D-M-BED2` (RM-M-BED
      exhausts through `D-M-BATH2`, which must keep its undercut) and `D-B-SAUNA` (balanced
      38/38). `D-B-PLAY` and `D-M-BATH1` keep 3/4".
    - Where the box passes under `ST-S2A`'s flight, `ledger-W-S-SS2-stringer-2` (the 2x10 on
      `W-S-SS2` at y 104 1/8"..105 5/8") may NOT be lapped — `structural.member_interference`
      excuses treads/stringers over a soffit but not that ledger.
- **`REG-M-EXH2` stays OUTSIDE BATH2's shower, by design** (2026-10-12): at (4'-4", 15'-4") since 2026-10-31 (its valve collar
  cleared the 8" exhaust trunk at 4'-2" by nothing), 6 5/8" west of the front glass, on `DU-M-ERV-R-BATH2`'s 15'-4" bay leg. The front glass stops
  at 90" under the 106" ceiling, and that open top is the steam path. The ERV has no headroom
  to boost (204.6 vs 203.0 cfm), so position is the only lever. **Do not glass the front to the
  ceiling, add a transom, or move the grille back by the tub** without re-reading
  `notes/bath2_shower.md`.
  - **The stall-drying loop was removed** (owner, 2026-11-02): fan, bedroom filtered
    intake, shower nozzle/damper, transfer duct and countdown timer. Its types, products
    and prices remain available in the library; `notes/bath2_shower.md` §7 is historical.
- **Every shower is a wet wall, and nothing goes through an integral insert** (2026-10-12).
  Behind any panel or tile a shower wets: glass-mat or cement backer, then a bonded liquid
  membrane lapped OVER the base flange, then the finish — never paper-faced gypsum. Factory
  panels are the exception (owner, 2026-11-05), each per its maker's guide with no membrane:
  BATH2's Swanstone on primed glass-mat backer, STUBATH's DreamLine QWALL-2 acrylic on
  greenboard. A
  one-piece tub-shower insert takes no niche, screw or accessory: only the valve and spout
  knockouts. Both lit niches are gone. The spec lives on the fixture types' `source` and
  their price rows (`notes/bath2_shower.md` §6); RM-B-BATH's surround is STUBATH's QWALL-2 (2026-11-26), glued to glass-mat board.
- **CCT rule (owner, 2026-10-31): one schedule mark per working CCT.** A selectable (5CCT)
  module is allowed, set once to its mark's `cct_k`; a tunable fixture records its working
  CCT in `cct_k` and its range in `cct_range_k`. BATH2 is 5000 K day / 2700 K evening
  (`notes/bath2_lighting.md`); a bath's night light is its vanity receptacle's guide light.
- **Recessed cans are one replaceable-lamp housing** (2026-10-31): Nora NSIC-401QAT, 6" tall,
  with the tier set by its trim and lamp `parts`: A cheap PAR20, A1 5000 K (the lounge day
  layer), A2/A3 95-CRI in RM-M-LIVING and RM-M-BED, A4 95-CRI 25 deg kitchen task, B wet. Mark C (Juno wafer) only where 6" cannot fit. Every can sits in a
  clear joist bay off the furniture, graded by `electrical.ceiling_can_framing`.
- **`W-M-HS4` is a pocket wall and nothing may ever go in it again** — no outlet, switch,
  pipe, register, blocking, or towel bar between 13'-1 1/2" and 16'-4" on the y=22'-4" datum
  (the built cavity is 1" north of it; no stud to fasten to, no depth to recess into).
  `D-M-LAUN`'s 3'-0" pocket leaf parks there, crossing
  node `N-M-E3`. Enforced by `mep.pocket_occupancy`.
  - **Moved 11 1/2" east (owner, 2026-11-07)** so the strike king and jack (x 118 1/2..121 1/2")
    stand under `BM-S-BATH-E`'s hung south end (down through `P-S-SN3-SQUASH`, a 4x4 block
    between `FS-S-WEST`'s parallel trusses): the 2-ply 7 1/4" LVL header carries uniform load
    only and reads Boise's Floor - 1 Story row (`notes/header_spans_r602_7.md` §4). The tower
    stands under the opening with the tub west of it. The washer supply box and dedicated
    standpipe are on `W-M-CLN`. The switch sits inside the strike jamb. `W-S-SN3` above is BEARING since
    2026-11-22: its ~240 plf reaches `W-M-HS3`/`HS4` through one 1 1/4" LSL rim on edge
    sistered to the y=272 truss (`params/second_deck.py`; header note §4b).
  - **A split stud that ever reaches the top plate destroys the `W-M-LS` plate tie** — a
    pocket occupies floor to 6'-8" only, so the tie's plates run continuous over/under it and
    only its vertical edge floats.
  - **Both pockets are Eclisse steel cassettes (pantry added 2026-10-20)**, `pocket_frame="eclisse"` on the
    type: RO 74 1/2" against the commodity 73", so each cavity is 1 1/2" longer. EKC3680 here;
    `D-B-BATH` became a swing door 2026-11-25, so its 2x6 EKQ kit is gone. `notes/pocket_frame_eclisse.md`.
  - The closing pack must clear `N-M-C2`, where bearing `W-M-C3` corners in and
    `BM-M-HALL` starts. Full detail, including the 1" fastener limit:
    `notes/pocket_door_at_laundry.md`.

- **Pantry door (2026-10-20):** `D-M-PANTRY` is a 36 x 80 Eclisse EKC3680,
  pocketing west. The refrigerator obstructed ~23 inches of the old western bypass
  approach. RO x=218 3/4..293 1/4 inches; nominal doorway 257 1/4..293 1/4.
  Explicit `frame_end_supports` use `W-M-C5B` and `W-M-PAN-E`, with full-height
  west backing and the existing east corner studs. Western storage remains a sideways reach.
  See `notes/pocket_frame_eclisse.md`.
- **Pantry shelves (2026-11-20):** one open 71 3/4" bay between floor-standing maple-ply end
  uprights, no back, no blocking; six continuous 6/4 oak boards (17/35/54 1/4/64/74/84) on end
  cleats and one cut-down B409 bracket each off `FURN-M-PANTRY-STRUT`, a P1000 lagged to
  `W-M-N1B`'s x=21'-4" stud (its only fastener in the exterior wall). The 16 5/8" lane in
  front of the post lets bins slide to the door; `FURN-M-PANTRY-RETURN` fills the strip's west
  end on the 25 3/4" west upright. Two 24V jamb channels (`ED-M-PANTRY-LT`, `-LT4`) on the
  96 W driver at 90", on the inside PIR `ED-M-PANTRY-SW` at 56". Types in
  `plan/pantry_shelf_types.py`; safe to climb: `notes/pantry_climbable_shelving.md`.

### Basement

- **Slabs.** Basement slab: 2" XPS at **>=25 psi** (R-11.1 whole-assembly against an owner
  target of R-10; PASSes `code.energy_prescriptive`'s R-10 slab row). Detached garage slab:
  1" at **40 psi** — a loaded wheel is a contact patch, not a distributed floor load.
  `RM-GARAGE` is `conditioned=False`, so nothing grades the garage number.
  - Do not assume a psi change is priced: `library/materials/`'s `xps` tag has no
    compressive field and `prices.toml` keys XPS on **thickness only**, so 25 psi and 40 psi
    board bill identically here though 40 psi runs ~20-35% over in the yard. XPS price rows
    ARE qualified by `thickness_in` (`cli/prices.py`'s `envelope_layers`), or any
    foam-thickness change would price at $0. `test_catlin_reference_parity.py` carries no
    `DECLARED_DIVERGENCES` entry for the basement slab; catlin matches the reference detail.

- **Foundation wall assemblies** compose `library/FOUNDATION_WALL_{8,12}_XPS4_CORE` plus a
  house-local skin — the core must not drift between the variants.
  - **Minnesota requires WATERPROOFING, not dampproofing, and there is no rung below it.**
    Minn. R. 1309.0406 subp. 1 deletes IRC R406.1 in its entirety; subp. 2 names eight
    acceptable materials, with no high-water-table precondition. The `waterproofing` layer
    is a **60-mil self-adhered rubberised-asphalt sheet at 0.05 perm** (Bituthene 3000;
    Polyguard 650 / MiraDRI 860 as equals) — subp. 2's item 5.
    `code.MN_1309_0406_waterproofing` grades the layer's MATERIAL against that list, so
    repointing it at anything
    else is a FAIL, not a silent downgrade; it was `air-barrier` (Tyvek, 54 perm) until
    2026-09-12 and PASSed on presence alone. Insulation goes OVER the membrane.
  - **The wall dries INWARD only, so the interior face must stay vapour-open.** No poly, no
    vinyl wallpaper in the basement. Both walls PASS the cold-snap screen only since the
    membrane tightened (→ DESIGN-LOG.md, "Basement").
  - **No dimple mat and no below-grade protection course, by decision.** Nothing outboard of
    4" of mastic-bonded XPS can take a mechanical fastener. Free-draining stone against the
    wall does the drainage: since 2026-10-28 it is MODELLED, `FootingBedding.wall_column`
    (`DrainColumn`, 16" of #57 on the house from the excavation floor to 12" under the strip
    grade; 12" on the court's W2/E2/S heels, to the same line), and the over-dig around it is
    `plan/earthwork.py` `EX-HOUSE`. Both bill in `prices.toml [excavation]` (cut, haul-off,
    backfill, cap, drain-column stone and fabric); the two old allowances are retired.
    **16", not 12"**: the width is off the foam face and R405.1 wants 12" past the FOOTING
    edge, which projects 2-4" — `code.R405_1_foundation_drainage` grades it. **Backfill in
    ≤8" lifts, light plates within 3' of the foam, and only once the deck braces the wall
    tops (R404.1.7)** — an `insp/foundation_backfill` item. Do **not** author a perimeter
    `FrenchDrain` for it: it would bill the stone twice. **The cut is a presumed OSHA Type A**
    (2026-10-29): a 3 1/2' plumb toe and 3/4:1 on the ≤8'-deep house sides, 3/4:1 on the
    court, so the lip stays 5" inside the 50' lot; `integrity.excavation` fails a lip past the
    parcel, and a B or C soils report means shoring, not a flatter slope. Hand oracle:
    `notes/foundation_aggregate_and_backfill.md`.
  - **No Form-A-Drain (2026-09-23).** Its inlet sits at the footing base, which here is the
    TOP of the 7" stone bed; the bed-bottom tile is what keeps that bed dry, and a dry bed is
    the point of it. No XPS under a footing either (creep). (→ DESIGN-LOG.md, "Basement")
  - **No membrane on the sunken-garden court walls (`W-SG-*`), and that is deliberate** —
    subp. 2 reaches only walls that also enclose below-grade interior space, and none of
    them does. They get drained backfill instead, which relieves the thrust that a coat
    would not. It does not change their R404.4 case either way — sliding is graded on the
    closed court loop at FS 1.73 (`retaining_system/W-SG-ARCH`), not on these walls
    individually (→ "Sunken garden court").
  - Skin: `BASEMENT_12`/`_8` cover the XPS with a 1/8" `foundation-coating-acrylic-tinted`
    (Styro Industries Tuff II, stock Concrete Grey over Sticky Mesh HD; darkest stock
    colour, owner 2026-11-12, independent of `METAL`; legacy tag retained) banded from 6"
    below grade to the wall top, `Layer.extent` off the `GRADE`
    datum so a grade lift grows it with no edit. Do not revert to the old
    `foundation-protection-panel` alternate (kept, priced, as a named alternate only) — its
    joint permeance is unpublished and makes `building_science.condensation` report UNKNOWN,
    where the coating PASSes (→ DESIGN-LOG.md, "Basement"). **That coating is the
    above-grade exposed-XPS band only**, ~276 SF of a ~1,016 SF face: a UV and impact skin,
    not a below-grade protection board. There is no below-grade protection course.
  - `W-B-S1`/`W-B-S4` use `BASEMENT_8` (no stucco) for ~37 SF of coating. Court segments
    carry **no skin at all** (XPS sits inside `W-B-BRICK`'s ventilated cavity).
    `BASEMENT_8_GARDEN`/`_GARDEN_PARGE` were **deleted 2026-09-12** (#72: a tag nothing
    references is deleted); the revert is in git, pointed at from `plan/assemblies.py`.
  - Pour thickness: only `W-B-E1`/`E2` are `BASEMENT_12`. **`W-B-E1` cannot thin**: the
    fireplace brick bears on its pour's inside face (`notes/east_breast_bearing.md`); E2
    matches it. 10" was weighed and declined 2026-10-11. The other nine segments are 8" with `#5 @ 41" o.c.` vertical steel
    per IRC Table R404.1.2(8). `W-B-STR`/`W-B-STR3` and the whole x=18' line (`W-B-CS`/`-CS3`/
    `-CS2`/`-CN2`/`-CN`, decision #112) are 2x6 bearing **stud** walls: no interior pour is
    left. Do not retype any of the nine to 12" without
    cause — `structural.foundation_unbalanced_fill` FAILs correctly otherwise.
  - Cladding: `N-B-BRICK-W`/`-E` sit on the backup's bare XPS face, `inch(-4.06)`; the
    veneer's clear cavity is **1.94"** (IRC R703.8.4 min 1"), brick to studs 6 1/2" (2026-11-04,
    no EPS). Never re-strike this node off a parge finish face — it must sit on the foam
    itself (→ DESIGN-LOG.md, "Basement"). Walls align on
    `face("concrete-ext")`: the furnace room and workshop gained 4" of clear on the inside
    face, and `clear_face` (the finish face) shows it (`notes/basement_to_framed_wall_detail.md`).

- **Sauna (`RM-B-SAUNA`), re-laid 2026-11-25** when it gave its north 2' to the bath:
  clear box x 122 1/2"..210", y 9 1/4"..90 3/4" (7'-4 3/8" x 6'-9 1/2"), ceiling underside
  **84 1/16" AFF**. Seating in `plan/sauna.py`, sizes in `plan/sauna_types.py`; construction:
  `notes/sauna_seating.md`.
  - Two full-depth decks against the west wall, both **80 9/16 x 28**: upper lying bench at
    **42"**, lower deck at **24"** carrying the armless recliner and its 26 x 80 x 4" mattress
    at its south end (feet to the window). Access step **14 x 10, 12"** at x 179 1/4"..193 1/4",
    y 68"..78". The reading platform is catalog-only. The east aisle holds the step, the
    floor drain and the heater (US Harvia HPCS11U1H/PC110E, 10.5 kW, SE corner, x 192..207",
    y 12 1/2..28 1/2"). No shower: the rinse is the bath's (`FX-B-BATH-SH`).
  - `D-B-SAUNA` is on `W-B-CS` (y 51"..75"), swinging out to the gym. `W-B-SA-N` (2x6 sauna
    liner wall, y=95 3/8") is the bath's wet wall: its bath face carries glass-mat board, the
    shower, WC and lav, and every drain, vent and the condensate drop rise in its bays.
  - Condensate (`PR-B-COND`, `PR-B-COND-HP2-GYM`) drops in `W-B-SA-N`'s 198 3/4"-211 3/4" bay
    and ends in a 9" air gap over the floor drain, which keeps its trap wet.
  - Vents: `REG-B-SUP3` is a ceiling hatch over the heater (199 3/4", 20 1/2"), fed by
    `DU-B-ERV-R-SAUNA-SUP`; `REG-B-EXH2` low on the west wall (38/38 cfm, sealed door). Both are
    house-local `REG-T-SAUNA-VENT-SUP`/`-EXH` (ProSaunas aspen sliding hatch on a 4" boot).
  - Lighting: `LR-B-SAUNA-WEST`/`-SOUTH` along the lower deck's exposed edge at 16" AFF, split
    at the recliner's head, one switch; PSU on `W-B-SA-W`.

- **Bathroom (`RM-B-BATH`), north of the sauna since 2026-11-25.** Clear x 120 1/4"..212 3/4",
  y 100"..153 3/4" (34.5 sf), ceiling 84 3/16" under a 12 3/4" service cavity (R305 7'-0").
  One door, `D-B-BATH` (32" privacy swing in `W-B-BT-N2` off the hall's south end, swinging in,
  hinged east so the leaf parks clear of the WC). On the south wet wall, west to east: a 36x36
  neo-angle pan (`FX-SHOWER-36-NEO-B-COMBO`, turned 180 so the 16" cut faces NE and its pivot
  door hinges at the north end and opens 90 degrees; valve mid-bay at x=142 1/4"; 408.6 by hand
  1,059 sq in.), the Drake WC (15" off the east leg), a SEKTION 24 lav. The door's 24" front zone
  holds the WC corner by 1.9" (advisory). All drain to one 3" `PR-B-SAUNA-DRAIN` under the wall (individual vents;
  a wet vent would need the WC last), cleanout a floor cap in front of the lav; the head stays
  3" west of `FT-B-CS`. QWALL-2 acrylic surround `WP-B-BATH-SURR` (the kit's, 36" on each wall, since 2026-11-26). Mirror and VALLMORA over the
  lav, GFCI and hand towel on `W-B-CS3`, TP on the vanity's side, shower towel bar on
  `W-B-BT-N`, can `ED-B-BATH-CAN1` and the switch by the latch on `W-B-BT-N`. Exhaust
  `REG-B-EXH1` is a ceiling valve on its own radial.

- **Water heater alcove (`RM-B-WH-ALCOVE`, 2026-11-25).** `EQ-B-WH` stands in the old bath's
  footprint at (138 1/2", 246 3/4"), back to `W-B-BA-N`, serviced through the 34" doorless RO
  `AO-B-WH-ALCOVE` in `W-B-CW2` (explicit NONBEARING) from the workshop. Ducts and grilles on
  `W-B-BA-E`'s hall face; `ED-B-WH-RC` behind the tank at 78"; a keyless light and switch on
  `W-B-STR2`. `EQ-B-HW-HEADER` did not move. `electrical.equipment_space_lighting` reads the RO as the
  alcove's entry.

- **Hall and circulation.** The hall runs from the stair foot south, west of `W-B-CN2`, the
  full way to the bath's door (`D-B-BATH`) at y=13'-0". `W-B-BA-E`/`W-B-HALL-W` (6 1/2") stand on the x=14'-0"
  node line aligned 1" west, so their hall face (x=14'-2 1/4") is flush with `W-B-WELL`'s
  4 1/2" (2026-11-16); the 1" step is on the bath side, inside `W-B-BA-N`'s tee; part of `RM-B-STAIR`'s loop (114.8 -> 147.7 sf, one seed, no
  separate `Room`). Circulation is stair -> hall -> gym (`D-B-GYM`) -> `D-B-PLAY`, and
  stair -> hall -> `D-B-SHOP` -> workshop -> `D-B-FURN`. There are now **no doors through a
  concrete pour** — `prices.toml`'s `concrete-window-bucks-and-blockouts` row drives to zero
  and is kept there under the `glazed-green-brick` convention.
  - `D-B-GYM` is on the hall (not the workshop), same uid. Since 2026-11-25 it is a 36"
    doorless RO (no leaf) with a mat reducer on `W-B-CS2`, 7" north of `N-B-C1`; `FT-B-CS2` stops short of it
    with a 20" slab bridge (`params/foundations._START_EXTENSION`).
  - The workshop is a room (not a corridor) with `D-B-SHOP` (3'-0", in `W-B-HALL-W`, RO
    y 13'-7".."16'-9", leaf swings west). `D-B-FURN` (3'-0", widened) is the dry-fire lane's door. `W-B-CW2B`
    and its cased opening `O-B-HALL` no longer exist.
  - `W-M-CLN2` (upper storey) stacks on nothing: `W-B-CW2` below it overlaps by only
    6 11/16", short of the 2'-0" stacking minimum, so `integrity.stack_ambiguous` does not
    arm. The load routes into the deck instead via two `JoistReinforcement` blocking entries
    in `params/main_deck.py` at x=14'-6"/16'-9", `at` y=**217"** (not 216" — equidistant
    between the 208"/224" joist lines). These two entries must stay **LAST** in
    `_WEST_FLOOR_REINFORCEMENT`.
  - `RM-B-STAIR` (not a `EXPOSED_SERVICE_OCCUPANCIES` room, unlike the workshop) covers the
    hall's ceiling, so `mep.run_in_finished_volume` (3" tolerance) grades pipes there.
    Any route between the sauna and the ERV crosses this space (`DU-B-ERV-R-GYM` does so at
    its south end, on x=17'-0"; `PR-B-SAUNA-VENT` at y=10'-6"). **They were boxed out by `SF-B-HALL` until
    2026-09-13; that bulkhead is RETIRED and `RM-B-STAIR.exposed_services` carries the room
    instead** — the owner accepts exposed services down here, the same call `RM-B-GYM` makes.
    Both runs are still held to the 6'-8" headroom line (duct bottom 87 1/8", vent 85 1/4"),
    and the declaration also takes `DU-B-ERV-R-BATH` and `PR-B-HW-SUITE` — two shallow
    crossings the 3" allowance had been tolerating silently — out of the ceiling comparison.
    Do not re-box either run without re-reading the declaration. `PR-B-HW-SAUNA` and
    `PR-B-CW-SAUNA` run side by side, not stacked, at x=17'-4"/17'-3" — do not restack them;
    two 1/2" lines need 5/8" separation in a band only 3" deep.
  - Lighting/outlets: two `ED-T-LT-CAN4` on `CKT-LT-BSMT` (off backup) at x=190",
    y=19'-6"/15'-0" (the third, at 11'-6", is inside the bath now as `ED-B-BATH-CAN1`). Keep
    the middle one at **15'-0"** — `PR-B-HW-SAUNA` crosses 2 9/16" below the ceiling there.
    `ED-B-WORKSHOP-SW` (workshop face) and `ED-B-HALL-RC1` (hall face, `CKT-RC-BSMT`, NEC
    210.52(H)) share `W-B-HALL-W`'s bay north of `D-B-SHOP`; note `electrical.receptacle_spacing` only walks
    {BEDROOM, LIVING, KITCHEN, DINING, OFFICE}, so nothing enforces it if it moves.
    `ED-B-GYM-RC1`/`RC2`/`RC8` are on the gym face of `W-B-CS`/`W-B-CS3` — verify a device's
    side by eye: `electrical.receptacle_spacing` accepts one within 0.5 m of a room's clear
    face regardless of which side it's drawn on. `EQ-B-HP2-GYM` mounts at **6'-10" AFF** on
    `W-B-CS`'s gym face over `D-B-SAUNA` (y 10 1/2"..43 3/8", owner 2026-11-14), its plate on
    `BK-B-CS-HP2-GYM` and the door's LVL header, top 3 3/8" under the gypsum (Gree's top/side
    clearances are a field hold).

- **ST-B2M's handrails are the owner's titanium** (`RAILING-INT-TI-HANDRAIL-42`,
  `plan/titanium_types.py`): 42 mm tube on stock 316 fittings for 42.4 mm tube, 70 mm
  wall-to-centre, both ends of both rails returned to the wall (R311.7.8.2: an end cap alone
  does not pass). The 5 tubes cover this stair only; ST-M2S needs ~4.5 m more. **Every wall
  handrail stands 2 3/8"+ off its finish face** — `code.R311_7_8_2_handrail_wall_clearance`
  grades the drawn rail, and the old 2" stand-off FAILed it everywhere. The W rail stops at
  26'-7 1/4", 4 5/8" short of the upper flight's top nosing, so its square return lands on
  W-M-STRW's end and corner studs at the W-M-STOS2 L (owner, 2026-10-13). Cut
  plan, fitting fit and the R301.5 span: `notes/titanium_handrail_backsplash.md`.
- **Under-stair space.** No `RM-B-UNDERSTAIR` room exists; the storage under the arriving
  stair flight (and on under the landing deck) is part of `RM-B-STAIR`'s single polygon.
  `D-B-CLOSET` (32" leaf, 6'-0" head, opens 90 since the ERV moved, standard 1/2" undercut) is its only way in,
  from the furnace room, and the full-height way to `PA-B-MAIN-SHUTOFF`. Two Q3 lampholders
  (Leviton 9726-C, with a receptacle) light it, one per bay (2026-11-15): `ED-B-CLOSET-LT` on
  `W-B-STR3` (west), `ED-B-CLOSET-LT2` on `W-B-CN` under the lower landing (east). Both are on
  `ED-B-CLOSET-SW` outside the door and the blank-face `ED-B-CLOSET-GFCI` beside it, whose load
  side covers the receptacles (210.8(A)(5)); no check sees a lampholder's receptacle. Plain storage. Its gypsum underside is derived from `ST-B2M.underside_*` (5/8"
  Type X, taped, unpainted; `notes/stair_underside.md`).
  The flight's lights are two recessed cans over the half-landings in ST-M2S's landing
  underside (`ED-B-STAIR-LAND-CAN1`/`2`, owner 2026-11-25); the railing tape is retired.
  - `W-B-WELL` gives the well partition its faces only — `resolve/stairs/u_split.py`
    generates the 2x4 plates and studs between the two flights, and
    `resolve/stairs/well_wall.py` frames the rest of the wall past the landing corner (the
    6" slot between the two posts, above and below the landing rims). Never add a
    `FramingSpec` to `STAIRWELL_PARTITION_4H`'s structure layer or
    `structural.member_interference` FAILs (it did, twelve times). The sticks bill once,
    in [framing] as `partition:2x4`; [wall_structure] skips a stair-framed wall.
    `W-B-WELL-HEAD`, the stub under the deck south of the opening, is outside the stair and
    frames itself (`INT_2X4_PARTITION_HALF`). Its thickness must stay locked to
    `resolve/stairs/common._WELL_PARTITION_THICKNESS_M` (4 1/2"). Its north end is open
    (`open_end=True` on `N-B-CL-NE`) — the only honest way to model a partition dying
    mid-well; `integrity.wall_loop_open` reads it. Since 2026-11-20 that end is at y=32'-1 7/8",
    `P-M-STRWELL-S`'s north face: the stud layer wraps both well posts, the free end takes its
    board and beads (`resolve/wall_ends.py`), and the landing decks die into its faces.
  - `W-B-STR3` is `STAIRWALL_INT_2X6_BRG_UNDERSTAIR` (5/8" Type X in place of 5/8" painted stair
    plywood, per R302.7) — costs the exposed-plywood stair face on this segment. **Do not
    retype it back**: `code.R302_7_under_stair_protection` now passes on "no enclosed usable
    space" (`STAIR` is not in `_UNDER_STAIR_OCCUPANCIES`), but the Type X's reason didn't go
    away with the room label. `FO-M-STAIR`'s west edge is at `ft(10, 3.25)`.
  - Do not author `Room.ceiling` or a `Soffit` under the arriving flight — the real head
    rakes 96.7" -> 54.8" and no field represents that; `_clear_head` reads only decks/soffits
    (a stringer is neither), so `clear_height_m` resolves to the main-floor deck and passes
    R305.1.1 honestly. An authored ~53" ceiling would be taken verbatim and FAIL.
  - `DT-INT-CLOSET24` is **2'-0" x 6'-0"**: at y=28'-4" there is 76.5" of head, a 6'-8" leaf
    plus header wants 82", a 6'-0" leaf wants 74".
  - `D-B-FURN` remains at `ft(3, 3)`. Check nearby `CD-B-SPA` and `CD-B-DATA-SHOP`
    before moving the opening.
  - **Dry-fire lane (required):** `CZ-B-DRYFIRE` reserves x=40.5–68", y=8 1/16–411 5/8",
    slab to **72" AFF**: 10.25 m usable, over the owner's 10 m x 6' minimum. The target
    hangs on the south concrete face; hold `D-B-FURN` open during use; keep fixed
    furniture out of the inverter working space. Anything crossing the lane keeps its
    envelope (with wrap) above 72". `PR-B-ERV-COND` falls by gravity to `FX-B-UTIL-SINK`.

- **Engine behaviour to rely on.** `illumination._gypsum_finishes` matches `gwb*`/`gwb`/
  `gwb-x` (every gypsum layer in this catalog), not the literal string `"gyp"`.
  `topology._through_pair` prefers a continuous bearing pair at a four-way node, tag order as
  tie-break. `test_upper_storey_studs_stand_over_studs` sits at 112/247; `W-M-C1`'s studs are
  invisible to it because `W-B-CS3` shares the x=18' layout line but `stacks_on` names a
  different basement segment. S-100's ARCH D scale is **3/16"**, with only **0.18"** of
  vertical margin left in the FOUNDATION WALL SCHEDULE column (already carrying all three
  schedules, no width for a fourth) — the next new `FoundationWall` assembly tag anywhere in
  this house steps it down to 1/8" again.

### Decks and the garage

- **Every exterior deck's plank is the floor system's own sheet, no exception.**
  `FS-SG-PORCH` (composite, 3bf2f48) and `FS-SG-BALCONY` (aluminium) carry their boards as
  `subfloor=DeckLayer(...)`; the old `SL-SG-PORCH`/`SL-SG-DECK` slabs beside the framing are
  gone, and both planks bill by the square foot in `[sheet_goods]`, not by the cubic yard out
  of `[concrete]`.
  - **`FloorSystem.subfloor_outline`** is an authored sheet polygon that can replace a floor
    system's derived joist-field corners (for a plank that oversails its rim). Bound it
    against `[framing] bearing_plan_tolerance_in` (8") with `structural.subfloor_oversail` —
    past that the uplift pass FAILs members under the deck, reported nowhere near it.
    `sheet_goods_takeoff` reads `deck_outline` for sheet area; `ceiling_below` keeps the
    framed extent. (→ DESIGN-LOG.md, "Decks and the garage")
- **`PT-BW-1..4`, `SL-BW-DECK`, `GL-BW-ROOF`, the polycarbonate canopy glazing, `RL-BW-WEST`, `RL-BW-SCREEN`, `BM-BW-FW`, `PT-BW-CE`/`-CNE`
  and `_EW_FT`/`_GLAZING_CENTER_X` no longer exist.** `BM-BW-RW`/`-RE` DO — the tags are
  deliberately reused for the canopy's two roof headers, on the same bearing lines. The
  landing is `FS-BW-FLOOR` on six piers. **`PT-BW-T1W..T4E` and their
  footings are gone too** (2026-09-10): eight 42" piers laid out running EAST from the stair
  foot while the flight runs WEST, so every one stood under open ground. The tiers are
  `carriage="cast"` — four `Slab` tiers, `SL-BW-TIER1..4`, wedding-caked on a compacted base
  and cast as one stepped placement in the flatwork visit (concrete kept over wood/brick,
  2026-11-03) — so **no member of `ST-BW-ENTRY` is a stringer or a rim**; only its treads resolve, and
  they exist because every code rule grading a flight measures them, not because anything
  bills them. See `notes/north_entry_structure.md`.
- **The garage wall was rebuilt; both the garage wall and its roof are current.**
  `GARAGE_WALL_2X6` is **2x6 @24" o.c. / 2" ccSPF in the bays / 7/16" taped ZIP / 7/8" corrugated
  exposed-fastener panel**, trusses at 24" o.c. to match (`GARAGE_ROOF`, framing factor
  0.0625 = 1.5/24 — the two must move together or the R-38 blow is under-credited).
  `RM-GARAGE` is `conditioned=False`, exempt from `code.energy_prescriptive`,
  `building_science.condensation`, and the MN prescriptive table.
  - Whole-wall value is **R-13.2** with `CavityFill` present — a bare SPF-over-cavity read
    of R-14.3 is a modelling bug, not the real wall. (→ DESIGN-LOG.md, "Decks and the garage")
  - **The taped 7/16" ZIP is the WRB and air barrier (2026-11-18).** Minn. R. 1309.0703 subp. 2a
    rewrites R703.2 with no accessory exception, so the old "IRC exception" never applied here.
    The `sheathing` layer carries `{AIR, WATER}`; the cavity ccSPF `{AIR, VAPOR, THERMAL}`.
    `TR-CATLIN-GARAGE-OPENING`/`-WINDOW` name `sheathing-ext` for air and water and `stud-cavity`
    for vapour and thermal; bucks still go in before foam. GP ForceField 7/16" is the framer's
    alternate (own tape, never mixed). OSB behind ccSPF is a deliberate garage-only exception:
    unconditioned, low drive, the facer keeps wetting out and it dries into the flutes.
  - **No furring; the 7/8" corrugation is the rainscreen itself**, drained by ~192 LF of
    closures (`[allowances] envelope-garage-corrugated-closure-strips`), vented at the base,
    solid at the head, priced there and not through `bug_screen:GARAGE_WALL_2X6` (reads 0 SF
    for a corrugated wall). Do not author a 7/8" airgap layer to "activate" that row — it
    would add 7/8" on top of the existing cladding and move both wall faces.
  - `GARAGE_GAP_FT` is **4.71875** (was 4.6875) — do not recess the sheathing to hold the
    cladding face still, since the wall's `alignment` always puts whichever sheathing it
    carries on the node line.
  - **No 16" stud zone at the overhead door.** The ridge runs N-S (`W-G-E`/`-W` bearing); the 16'-0" opening is
    carried by its own 2-ply 14" LVL on solver-sized jamb packs — `FramingSpec.spacing` lives
    on the assembly, so a closer-spaced zone would need a whole second assembly.
  - Openings re-stationed onto the 24" grid: `WIN-G-N1` 1'-5" -> 2'-5", `WIN-G-S1`
    21'-5" -> 20'-5", `SERVICE_DOOR_OFFSET` 5'-10" -> 6'-6" (leaf centre x=8'-0"). `D-G-OVERHEAD`
    stays at 4'-0" — every legal station makes the two brick piers 5'-0" and 3'-0", so its
    `structural.door_framing_module` suppression stays in `preferences.toml`.
  - The 16 garage-wall `S-5-N` seam clamps are gone — a corrugated panel has no nail-strip
    seam; corner uplift is the panel's own 640 face screws. The garage ROOF keeps its 12
    `S-5-N` clamps (still nail strip). `GARAGE_WALL_WIND_CLAMPS` survives as an empty list,
    and `standing-seam-nailstrip-26`/`zip-r` keep $0 price rows (the `glazed-green-brick`
    convention).
- **The overhead door faces north; the garage sits at x 6'-0"..30'-0" (centre x=18'-0"),
  2026-09-07.** `GARAGE_X_WEST`/`GARAGE_X_EAST` are published beside the two y lines; stem,
  slab, and landing derive from them. Footprint did not rotate — windows stay on `W-G-W`,
  `D-G-SERVICE` on `W-G-S`. (→ DESIGN-LOG.md, "Decks and the garage")
  - `D-G-SERVICE` keeps its east jamb at **x=9'-7"** since 2026-10-25 (`SERVICE_DOOR_OFFSET`
    0'-11"): the stock 32in leaf is in a 34in RO at 6'-9"..9'-7". **The
    "24-inch steps" rule that held it there was the house's own invention** — the engine
    grades how many studs an opening interrupts, and the only hard bound is the corner pack
    (x 6'-0"..6'-3 5/8"). The selected MMI unit uses its published 34 x 81.5in RO; frame it
    to that size and set the unit by normal prehung practice. The leaf sweep passes for a
    hinge-pivot inset of 1/2..2in off the west RO edge; flush fails. `DoorType.width` is the
    32in nominal leaf and `rough_opening` the published 34in RO (decision #96; outswing note §2).
    `D-M-ENTRY` still cannot move (its east jamb is 6" west of `N-M-N2`, the
    bearing tee). `code.R311_3_exterior_landing` passes both on a 3'-7" deck (x 6'-0"..9'-7").
    **Do not answer anything here by moving the garage back.**
  - **No interior landing since 2026-10-13.** `D-G-SERVICE` swings OUT, hinged on the west
    jamb, so R311.7.6's exception waives the top landing (no door swings over the stairs).
    `FS-BW-GARAGE`, `BM-BW-FC`, `BM-BW-LAND-HDR`, `PT-BW-IC`/`-IE` and their ABU44s,
    `CN-BW-HGR-FC`/`-FE` and `RL-BW-GARAGE-E` are all retired (uids not reused). `BM-BW-FE`
    is now a short 3-ply edge beam ending at the garage seat beam, so nothing crosses the stem.
    The reading, the AHJ confirmation item and the stringer-seat hand check are in
    `notes/garage_service_door_outswing.md`.
  - **The stem's finished inside face is x=6'-11 5/8", not 6'-11"** — GARAGE_ICF_6's 5/8"
    `gwb-stem` board is on the ICF from grade up. `GARAGE_STEM_INSIDE_X_FT` carries it; the
    flight and its stringer seats derive from it. The ledge on the stem
    top under the framed wall's gyp face (6'-6 3/4") is 4 7/8", accepted (owner).
  - **`LANDING_EAST_FT = SERVICE_RO_EAST_FT` (9'-7") had to move in the SAME commit as the
    door**, not the separate one the plan asked for: `FS-BW-FLOOR`'s 12" o.c. joist grid puts
    a joist at 9'-3 3/4", inside the new east carrier, until the field's east edge follows the
    deck edge in. Seat beams span 3'-7"; `STAIR_FOOT_X_FT` is 15'-7", and walk leg C's
    west edge derives from it. (The 9'-3 3/4" joist conflict was with the retired east carrier.)
  - **`ED-M-ENTRY-LT`/`-SW` exist because the narrowing exposed a false PASS**:
    `code.R303_8_exterior_stairway_illumination` had been satisfied for `ST-BW-ENTRY` by
    `ED-M-PANTRY-LT` — a wall light INSIDE the pantry, 3'-10" from the tiers in plan through a
    wall. The sconce is on `W-M-N2`'s bay centre at x=11'-4", 6'-4" up; its switch is the
    east gang of the mudroom's 3-gang plate on `W-M-MECH-S` (R303.8.1 wants it inside the
    dwelling, not in the garage).
  - `EQ-M-HP3-OD` sits at x 12'-4"..15'-2 3/8", `SL-M-HP3PAD` at x 12'-1"..15'-5", clearing
    12 11/16" to the nearest glass (Gree's 12" lesser-side minimum); the front walk's west
    edge is x=15'-9". Nothing grades an Equipment against a deck or clearance envelope, so
    check any future move by hand. **HP3's y-axis clearances are short and it's a deferred
    owner decision** — Gree wants 12"/6'-6", this position has only 8"/25 11/16", and the
    48 1/2" slot can never give more. `params/hp3_pad.py::_BACK_CLEAR_IN` is the only record;
    no check flags it. (→ DESIGN-LOG.md, "Decks and the garage")
  - `EQ-M-HP1-OD` moved 7'-10" west under the open-ended canopy on 2026-10-02 (owner assumes
    Gree accepts that configuration). Centre x 26'-9 1/2", north discharge, 6" rear gap,
    12" service gap to PT-BW-PE and 57 15/16" to the garage wall. Its pad, stand, anchors
    and drainage outline follow; walk C meets the pad on its west, north and east edges as
    one continuous pour. Defrost drains north onto the walk, with 42 3/4" of paved passage
    beyond the pad. ED-M-HP1-DISC stays at x 32'-5", with its 30" × 36" working strip now
    clear. `plans/hp1-canopy-siting-study.md` records the assumption and geometry.
  - `ED-G-SW`/`ED-G-EXT-SW` are at x=10'-8"/10'-2", east of the king, at 76" over the slab
    (a garage device's `Mount.elevation` is off the SLAB), so they can be reached from the top
    tread. They were at 80" while the landing stood 34" up. `ED-G-LT3` is over the flight.
  - `notes/garage_orientation_lot.md` is the revert recipe; a south-lot revert must also flip
    `SetbackSpec` edges 0 and 2 (deliberately untouched here).
- **The 16' overhead door needs no portal frame, and `OVERHEAD_DOOR_OFFSET` is a GRADED
  fact now** (2026-09-22). Its two 4'-0" piers are 48" against Table R602.10.5's **35"**
  (CS-WSP, 84" adjacent clear opening, read at the more onerous of the 8' and 9' columns for
  an 8'-4" wall). At 3'-0" the piers would still clear by 1"; below that the garage adopts
  Method CS-PF (R602.10.6.4) and its portal-frame straps and anchorage. The door's
  suppression of `structural.door_framing_module` is untouched and unrelated.
  - **The SW corner takes a third hold-down.** `D-G-SERVICE` sits 11" off it, so `W-G-S` has
    no 24" return to give `W-G-W`'s 29" end panel and that end meets R602.10.7's end
    condition **2** instead: `CN-G-BWHD-SW`, an STHD14 cast into the ICF-6 core (ESR-2920's
    6" stem row, 3,065 lb). The alternative is moving the service door another 13" east, which drags
    the landing, both carriers, two backing bands, three lighting stations and a section cut
    with it. The same 29" panel IS the return the SOUTH line's end uses — the corner is
    short in one direction only.
  - `W-G-E` and `W-G-S` are each drawn as **two** panels: R602.10.2.3 asks a line over 16'
    for not less than two, and the sheathing is continuous either way.
- **The garage has no wainscot; its base skin is a uniform 24" band on the ICF stem, all
  four walls (2026-09-03 deletion).** `GARAGE_BRICK_WAINSCOT`, `GARAGE_ICF_6_BRICKLEDGE`,
  `off-white-brick`, and both `_BRICKLEDGE` dicts in `params/foundations.py` are deleted
  outright (not kept unreferenced) — revert via git history, not a one-line `assembly=` swap.
  - `GARAGE_ICF_6`'s `coil-gap`+`coil-ext` band always ran behind the former wainscot, so the
    deletion cost nothing structural: **156.2 SF unchanged** that day (162.7 SF since
    2026-09-11 — the service door's stem gap closed, which is added band, not restored
    wainscot). (→ DESIGN-LOG.md, "Decks and
    the garage")
  - Stock sheet stays **48"x120" at 0.040-0.050" gauge** — a 48" sheet rips into two 24"
    bands with no waste, so the heavier sheet costs nothing extra per SF over 24" trim coil.
    Second best on supply failure: 0.024" heavy-gauge 24" trim coil. **Never 0.019"** — takes
    a permanent shovel dent. (→ DESIGN-LOG.md, "Decks and the garage")
  - `STEM_TOP_Z_FLASHING` (`plan/storeys/garage.py`) is five `DRIP_FLASHING` runs, 80 LF,
    broken only at the overhead door's stem gap (the service door's gap closed 2026-09-11;
    `TR-G-STEMZ-S2`/uid `8JZR6X0A4X` retired). One counter-clockwise loop, every run
    `back_side="left"` so each wall's inboard normal puts the turn-down outboard. **Nothing grades
    `back_side`** — get one wall wrong and the drip points at the wall at 0 FAIL.
    `test_garage_base_skin_is_the_stem_band_alone_and_its_top_is_flashed` pins it; confirm in
    the viewer too.
  - **Steel over aluminium; no check grades it.** `corrugated-panel-24` is PVDF Galvalume;
    the band and the stem-top Z under it (`aluminum-flat-pvdf`) are Una-Clad aluminium in
    Matte Black, 0.050" and 0.040". Never let the panel touch the Z metal-to-metal
    (sealant/EPDM between), and never let the aluminium touch concrete or mortar. They are
    aluminium for chloride resistance at the plowed apron (`notes/exterior_darks.md`).
    `aluminum-flat-pvdf` on the Z, not `metal-flat-sheet`, is the whole enforcement.
  - `OVERHEAD_DOOR_OFFSET`'s 4'-0" has lost its defence (the asymmetric-pier argument died
    with the wainscot) and is now an open question — moving it drags the stem gap,
    footings, Z break stations, and a water-service sleeve. Left suppressed while undecided;
    **do not quietly re-decide it either way**. (→ DESIGN-LOG.md, "Decks and the garage")
  - `W-GF-S3` / `W-GF-N2` are a kept fossil (plain `GARAGE_ICF_6`, nothing stands on them) —
    the wall/room census tests pin the count so a cleanup can't un-split them by accident.
    `W-GF-S-DR` joined them on 2026-09-11: the service door's grade beam is full stem now, its
    two nodes PINNED at x 8'-3"/11'-9" (`_FOSSIL_SERVICE_OFFSET`) so `FT-GF-S-DR` stays over
    the hydrant crossing `SP-GF-S-HYD` names. Eight stem segments, no grade beam (`W-GF-N-DR`/`FT-GF-N-DR`, uids CGF105/CGF205, retired 2026-09-23).
- **The garage is white again** (all four walls `GARAGE_WALL_2X6`, `corrugated-panel-24` —
  24 ga PVDF Linen White since 2026-09-14, the same colour and gauge as the house; 412 psf at
  2'-0", and the wall coverage is **34-2/3"**, not the 32" roof figure the drawings used).
  `standing-seam-nailstrip-26-green` stays in the catalog, referenced by nothing — going
  green again is a one-line `layer_materials=` change. (→ DESIGN-LOG.md, "Decks and the
  garage")
  - **`Wall.layer_materials`** (`model/refs.py::LayerMaterial`) swaps ONE named layer's
    material on ONE wall, appearance only — thickness/function/framing/banding stay the
    assembly's. A typo in either half is otherwise silent; `integrity.wall_layer_material`
    FAILs on an unknown layer name or material tag.
  - Both renderers key metal-skin colour off the material's declared **`finish`**
    (`FINISH_BASE` in `ui/src/nordic/palette.ts`, `_FINISH_BASE` in `emit/gltf/palette.py`,
    kept in step BY HAND) — a bare `color=` attribute is the drawing-hatch tone, not the
    paint, and is invisible to either renderer.
  - The gable triangle above a wall comes for free: `resolve/roof_edge.py` builds the
    wall→roof closure from the host wall's own layers.
- **The garage roof edge — fascia and ridge cap — is `metal-dark-exterior` (`METAL` in `plan/exterior_palette.py`), the
  house's exterior dark, across seven members: six fascia pieces plus the vented ridge cap.
  The two are named through DIFFERENT fields, kept in step only by this line and one
  assertion (`test_model_json.py`).**
  - Fascia (6 pieces: 2 eaves + 4 rakes) is named on `FasciaBoard` inside `_GARAGE_EAVE_TRIM`
    (`plan/storeys/garage.py`). Ridge cap is `Roof.edge_trim_material` on `RF-GARAGE`, which
    also drives the formed drip edge (`resolve/roof_trim.py::_edge_trim_material`) — so the
    garage's and canopy's `EaveDripEdge` legs (24 each) take the same dark as the cap and
    the fascia they lap. A spec'd `EaveDripEdge.material` would override it.
  - **Changing the accent colour is a two-place edit** — miss one and the cap and fascia
    drift apart, reading as a mistake.
  - Fascia substrate is formed metal over a wood nailer, not 5/4 cellular PVC — dark colour on
    PVC forces a solar-reflective coating that caps the LRV below a true dark. **The soffit is
    white pre-finished aluminium** (Gibraltar 4PVS16-WH) so the overhang doesn't read as a
    shadow; cheaper and more durable than cellular PVC. Vinyl at ~$18/12' is the fallback.
  - The colour is authored on the house `Material` (`color`/`hatch`); both renderers read it
    through `authored_colors` / `model.json`. No engine or UI table names a catlin tag.
- **The garage ICF stem is covered on both faces above grade.**
  - Inside: 5/8" gypsum banded from `GRADE` up (`code.R316_4`), continuing the board
    `GARAGE_WALL_2X6` already lines with.
  - Outside: `coil-gap`+`coil-ext`, Una-Clad PVDF aluminium, Matte Black (`aluminum-flat-pvdf`) from 2"
    below grade to stem top on a **1/4" vented standoff**, 316 stainless gasketed screws into
    the ICF webs. 162.7 SF, $813-1,627 (156.2 SF until 2026-09-11, when the service door's
    stem gap closed and 3'-6" of bare wall gained the band), the garage's entire base skin, flashed at the top by
    `STEM_TOP_Z_FLASHING`.
  - **The band and the Z stay two pieces** (owner, 2026-11-18): a one-piece band folded onto
    the ZIP and taped seals the standoff's only vent, under the Z's drip. The Glaser walk
    cannot see the difference, so do not reopen it on a clean check (→ DESIGN-LOG.md).
  - **The standoff is not optional and is not about drainage.** A painted sheet laid flat is
    0 perms — a Class I retarder on the cold side of the stem — and produces a real
    `building_science.condensation` FAIL. The 1/4" gap restores outward drying; delete it and
    the FAIL returns. (→ DESIGN-LOG.md, "Decks and the garage")
  - Both bands are banded, not full height; the band pushes the stem's exterior face 0.30"
    east (inside `_axis_match`'s 1/2" tolerance). **Do not recess the EPS to hold the face
    still** — that re-opens the old rain shelf.

- **A-580.3 is `TR-CATLIN-GARAGE-EAVE`** (derived details pack six to a shared sheet per
  condition kind, starred first, since 2026-12-05, `emit/draw/callouts.py`) (overlay `overhang-eave`, `notes/garage_eave_detail.md`),
  listed BEFORE `TR-CATLIN-EAVE` because transition matching is first-match. The sheet only
  names the derived fascia, soffit, drip edge and K-gutter the cut draws — no schematic metal.

### Exterior colour, balcony and veneer

- One exterior dark, `METAL` (`plan/exterior_palette.py`; Metal Sales Matte Black 106 `#2c2829`
  since 2026-11-07, windows `WINDOW` = RAL 9017), on every dark metal element on the envelope:
  opening casings, roof rake/eave/ridge trim coil, eave water chain (drip edge,
  box gutter, downspouts), guards, and since 2026-09-23 the four wall corners
  (`TR-H-CORNER-*`) and the basement's coated XPS band (`foundation-coating-acrylic-tinted`).
  The garage stem band + Z are the exception: a fixed Una-Clad Matte Black
  (`aluminum-flat-pvdf`, aluminium, never retag it) that `METAL` does not recolour.
- Windows/doors in a clad wall draw casing (resolve/geometry_openings.py
  `exterior_trim`) in this tone. Recolor only via `window_trim` in
  emit/gltf/palette.py + ui/src/three/members.ts `CATEGORY_COLOR.window_trim`.
- Roof edge/water chain/guards get the colour by *material*
  (`metal-dark-exterior`), named by `RF-HOUSE.edge_trim_material`,
  `params/roof_trim.py::_CHAIN_MATERIAL`, and `RAILING_DARK_METAL`. Both
  renderers read the colour authored on that `Material`.
- A gutter/downspout is a solid: `ResolvedSolid.material` wins over category
  palette only when it *states* a colour; a generic ref like `"aluminum"` still
  falls to category.
- Author colours under the tone wanted on screen, not the tone typed: the
  viewer's lighting (0.8 hemisphere + 0.9 key + 0.6 IBL) lifts a dark albedo
  well above itself (→ DESIGN-LOG.md, "Exterior colour, balcony and veneer").
- Guards are `RAILING_DARK_METAL`, split off `POST_WHITE_PAINT`. The stairwell
  posts are concealed `POST_CONCEALED_SPF` since 2026-11-16; `POST_WHITE_PAINT` is gone.
- **The court is 17'-0" clear and has no centre support line** (2026-09-22). Both decks
  span wall to wall on 2x12 KDAT southern pine at 12" o.c. (IRC Table R507.6, 18'-0"; the
  house states 35 psf deck snow, under the table's 40 live — `preferences.toml [structural]
  deck_snow_psf`). **Balcony:** four cast corners, two glulams `BM-SG-BLW`/`-BLE` 18'-0"
  apart, joists on top with the 9" drip cantilever (39 AridDek boards), ties authored —
  `H10ASS` at every crossing, `H2.5ASS` on each beam's two end joists — plus one spare joist
  at -9'-0" (`JoistSpec.extra_lines`) for the enclosure's front track. **Porch:** two treated
  2x12 LEDGERS `BM-SG-LDGW`/`-LDGE` (`Beam.ledger_on`) on the side walls' court faces, joists
  hung on stainless `LUS210SS` (20, two JOIST_HANGER spec connectors), 16'-9" face to face. Each
  ledger runs 2" past its end joists and takes 9 Type 316 Titen HD `THD50600H6SS` (18), rows 5"
  apart mid-bay; `structural.deck_ledger` PASSes on Simpson letter L-A-THDSSLDGR23 via
  `Beam.published_span` (widest gap 1.08' vs 19"). Both joist fields are inset 3/4" at the
  carrier ends so the end joists sit flush; the plank keeps its outline (`subfloor_outline`,
  porch to the wash faces). The permit print opens (2026-09-22). The
  centre columns, their pads, the four porch beams, both centre pillars, `BM-SG-BLC`, the
  pillar chases and the beam caps are retired (spent uids in `params/sunken_garden.py`).
- Four CORNER pillars: 12" round reinforced concrete, FIXED at the base,
  doweled into the 12" wall tops of `W-SG-W1`/`E1` — the balcony's entire
  lateral system in both plan directions.
- **Durability intent (2026-09-12, BLD-02).** The goal is long-term durability of
  exposed concrete in ACI 318-19 exposure **F3 + C2**, not any one coating. The
  code baseline meets it on its own: w/cm <= 0.40, f'c >= 5,000 psi, 6% ±1.5 air,
  2" cover. Galvanized bar is the owner's margin on top of that, not a code
  requirement — which is what lets the spec flex without losing the goal.
- **Bar ladder.** Galvanized, **either** ASTM **A767** (galvanize AFTER
  fabrication — A767's classes are COATING WEIGHTS, not a bend-order distinction,
  so naming cl. 1 never settled the sequence; A780 repair at any field cut or
  bend; a WELDED cage leaves A767 for ASTM **A123**) **or** ASTM **A1094**
  (coated stock, bends and fabricates after coating without repair). ACI 318-19
  §20.2.1.7.2 lists both and ψ_e = 1.0 either way. **Fabricator's choice, named
  on the order.** Black bar at the stated cover and mix is accepted only as a
  **written exception**, when neither route can be supplied on schedule. Epoxy
  (ψ_e 1.2–1.5 lengthens every lap ~50%; delaminates) and stainless (4–6×,
  austenitic thermal mismatch) stay **refused**. Sources: AZZ Galvanizing,
  Winsted MN and NE Minneapolis (the A767 after-fab route); CMC GalvaBar,
  Catoosa OK (A1094, stocked). (→ `plans/buildability.md` BLD-02.)
- **The cage is a part, not a field-bent detail.** 8" out-to-out of ties — a
  6-5/8" bar circle + 0.625" (one #5 dia.) + 2 × 0.375" (a #3 ring each side) =
  8.0", which is also 12" less 2 × 2" cover — (4) #5 verticals, #3 rings @ 10"
  o.c., 2" cover, in a 12" round. **TEN identical sections house-wide**: the four
  court columns and the six north-entry pours (`params/north_entry_frame.py`
  `ENTRY_PIER_CAGE`), lengths per pour, **tied not welded**. It is NOT the
  catalog stock 8" cage (4 #4, #3 @ 12"): 0.80 in² is under §10.6.1.1's 1.131 in²
  floor, and 12" ties exceed §25.7.2.1's 16d_b = 8" for #4. The authored #3 @ 10"
  is exactly 16d_b for #5. Quote it by name, ten off — Rebarfab (720 First St
  SW, New Brighton MN, 651-633-3337) or a Bolsinger custom against their PASC
  stock format.
- 12", not 10": 2" cover on a #5 cage inside #3 ties needs a 6-5/8" bar circle,
  flush with both wall faces. `SUNKEN_GARDEN_COLUMN_12` serves the court's four
  cast columns; `_COLUMN_20` is retired.
- Beam seat is CAST TO LINE, no grout island: screed the wash/drip lip, take
  tolerance in the `SS316-SHIM-35` shim pack (`CN-SG-STDF-*`), a cast-in HETA20Z
  pair as the tie. `PIER_CONCRETE_12` says NO GROUT ISLAND too
  since 2026-09-12; retyping `PT-SG-COL` did not close that follow-up, it rode
  the island over to the north entry's own seats.
- **Field fit at each rear column (y = -2'-6")**: the joist's `H10ASS` sits beside the
  `HETA20Z` seat straps on the beam face (straps ±5/8" of the joist centre, tie leg from
  ±3/4") — they clear by ~1/8". Install the straps first.
- **A post is the WOOD, not the clear span between its bearings** (2026-09-14).
  `resolve/envelope.py::_post_connector_insets` takes the `ABU66SS`'s 1-3/16"
  standoff (Simpson's 1" over the stirrup's own 7 ga plate) off the bottom and
  the `CCQ46SDS2.5`'s 7 ga seat off the top, from the catalog record. Without it the
  retired `PT-SG-BR2` read 121-3/8" against IRC Table R507.4's 120".
- **`SPEC.balcony_fall_in_per_ft` = 1/4 in/ft** — authored; the rise is derived.
- **The balcony is at 9'-9", 3" under `second`** (owner, 2026-09-23): `SPEC.balcony_level_ft`
  is the `court-upper` datum (`level="second"`), so beams, columns, trim and guard follow; the
  porch fan (7'-3 1/2", its box under a joist) and the three enclosure tracks (104.75") are
  hand-transcribed. Lands
  `D-S-BALCONY` (R311.3, 0.58" under the study floor). `notes/balcony_moment_columns.md` §15.
- `structural.deck_post_bearing` is now NOT_APPLICABLE house-wide and
  `post_bearing/*` has left the engineering register — no post in catlin stands
  on a floor system. `notes/centre_pillar_bearing.md` is KEPT (registered kinds
  must name a live note) and carries a dated section saying so.
- Two beams: treated SYP glulam, `"3.5x11.875"` (24F-V5M1/SP), clear-finished. Author
  DECIMALLY — `_RE_NOMINAL` silently resolves a nominal-looking string 1-1/4" short.
  Engineered items `glulam_beam/BM-SG-BLW`/`-BLE`, each loaded with its own strip (half the
  18' bay plus the overhang, `glulam_beam` basis 3). No supplier row is authored.
- Front-row beam/column line did NOT move with the corner change; its 12"
  column top runs 3-1/4" past the beam end. Re-solving it moves the deck edge,
  fascia, drip, gutter and `BALCONY_FRONT_AXIS_Y_FT` together.
- Fallback: New Castle Steel HDG 6x6x3/16" post w/ welded base plate
  (~$458/10'), still needs a fabricated saddle with no shop drawing made.
- Every guard (porch, balcony, interior stairs): Williams Architectural Products Colonial
  black, ICC-ES ESR-3485 (Ultralox; Menards; Eagan MN); alternate Fortress Al13 Home. 42"
  outdoors (CP262406B); **36" indoors** (R312.1.2; model CP252306B unconfirmed), measured
  off the finished oak (+1 1/2" over the joists). Library types carry the real sections: 3"
  posts, 0.5" pickets. RL-A-STAIR's bases screw to the trimmer pack's LVL and a 2x12 block
  on its south face. ST-M2S's partition side is `W-S-WELL-KNEE`, a 36" framed knee wall
  with a ripped oak-tread cap (`SL-S-KNEE-CAP`), not a guard.
- The porch guard is surface-mounted (`RAILING-EXT-ALUMINUM-SURFACE`,
  `params/porch_guards.py`): **the cast columns BR1/BF1/BR3/BF3 are its posts** (owner
  2026-11-04), so it is one `RL-SG-PORCH-*` per span, ending on a column face by
  `start_post_ref`/`end_post_ref` (a rail bracket per rail, no post). Side legs on the
  W-SG-W1/E1 tops (ESR-3485 anchors through the cast 4.99" base, rows >= 3" off a face),
  a post at each house end, not a wall bracket. Every base sits wholly on one substrate.
- `ST-SG-PORCH` is 45" wide (y -9'-0"..-5'-3", widened north 2026-10-30) so the cast bases
  fit, 2 3/4" in (`code.R311_7_1_stair_width`). Each raked guard is ONE bay (2026-11-04):
  foot base on `SL-SG-STAIRPAD`, head base on W-SG-E1, no tread post (Williams planner's
  55.68" is horizontal, ~59.3" at 31.7 deg against 52 3/4");
  each head post IS `RL-SG-PORCH-SE`/`-NE`'s (`end_post_ref`, one post per junction;
  `notes/porch_stair.md`). Its two raked guards are
  guards only (the Colonial top rail is no handrail, ESR §5.7); `RL-SG-PSTAIR-HR` is the
  Williams ADA pipe rail, `mount="post"` on the south guard's posts
  (`notes/porch_stair.md`). Do not widen further north: HP2's disconnect working space. The south leg
  (`RL-SG-PORCH`, the only one on the plank) runs 2 5/8" inside the plank edge; each base's
  outer screw row lands on the edge joist, the inner on a block (8 in `FS-SG-PORCH`).
- `RL-SG-BALCONY` stays fascia-mounted (SD04964 5/16" x 6" screws through the PVC fascia
  and the 2x12 KDAT rim into 4 1/2" of SYP backing, Ultralox Guide p.37) because
  `FS-SG-BALCONY`'s aluminium plank is the porch roof and carries no other
  penetrations — do not switch to surface mounting. The backing is
  `FS-SG-BALCONY.reinforcements` (flank block pairs, front sisters, the doubled north edge
  joist); the resolver refuses a screw that misses it. The rear edge's flashing is the
  house's BBD75 band trim braked over the deck (`TR-SG-BAND-W/E`), nothing fastened across
  the movement gap. Height is what the stock 48" tube
  gives, 40 1/8" (`notes/balcony_fascia_mounts.md`). Its posts stand in the brackets 1.518" outboard of the fascia
  face (`RailingType.fascia_post_offset`, ESR-3485 Fig. 10). `TR-SG-GUTTER` hangs 1" under
  the bracket bottoms (derived from them, 2026-10-31) and `TR-SG-APRON` laps from behind the
  drip's face into the trough; `test_catlin_balcony_guard_gutter.py` holds the clearance.
- **The court's house face is LP SmartSide 38 Series smooth panel since 2026-11-24**, on
  `W-B-S2-FR`/`W-B-S3-FR` (`EXT_2X6_LP_PANEL`, `SAUNA_LINER_ON_EXT_2X6_LP`: the house's girt
  stack, field-painted Benjamin Moore Potters Clay; `notes/court_face_lp_panel.md`). The girts
  stay at 24", off LP's 16" table, by the owner's call (sheltered, small, cheap to replace), so
  `structural.cladding_wind` is an UNKNOWN carrying the scaled estimate, not a PASS. **Brick is one
  switch away**: variant `court-face-brick` (`sunken_garden.cladding = "brick"` plus the two
  assembly swaps back to `GARDEN_FRAMED_2X6`/`SAUNA_LINER_ON_GARDEN_FRAMED`). `params/court_face.py`
  builds the wythe set and `OPTION.has_brick_face` gates the beam side in place. The brick
  bullets below describe that variant. Its fingerprints are pinned to main's pre-switch house
  except the 7 court records the structure lane re-derived (`test_court_face_variants.py`).
- Veneer `W-B-BRICK` (variant `court-face-brick`; both faces exposed; top at -13 1/3" since 2026-09-22 so
  `FS-SG-PORCH`'s 2x12s pass over it with 2 1/12" of air — nothing grades that gap) stands on
  `W-SG-BRKBM`, a 12" x 17-3/4" grade beam **bedded on stone** (`FB-SG-BRKBM`, drained NFS
  on the wall-bed plane): a soil-supported veneer footing, not a span (owner, 2026-11-04;
  `notes/sunken_garden_veneer_beam.md` §6k). `engineering/veneer_beam` skips a wall a
  bedding hosts, so `veneer_beam/W-SG-BRKBM` is retired; §6j's cage is kept as nominal and
  `bearing_tolerance` is no longer authored. Nothing grades its ~0.5 ksf bearing.
- **Flush on the house strips:** board -4..-6" on FT-B-S1..S4's face, concrete -6..-18",
  brick -6.0..-9.625". FT-SG-W1/E1 run 0.685" north to -6" so TB-SG-W1/E1 (now 2") share
  the beam board's plane; the stem boards stay at -6.685..-4.185" and stand on the extension.
  **The brick is 6 1/2" off the studs** — IRC 2024 Table R703.8.4(1)'s W2.8 row stops at
  6 5/8", so the margin is 1/8". Anything that moves the strip face, the board, the beam or
  the stud line spends it; `structural.veneer_cavity_width` measures it.
- **The ties are W2.8 adjustable wire, an R104.11 alternate.** MN 2020 is the 2018 IRC,
  whose table stops at 4 1/2", so the check reports `veneer_anchor/W-B-BRICK` (the AHJ
  request, no seal). It retires with no house edit when the profile adopts the 2021/2024 IRC.
- Nothing in the engine grades a thermal break for continuity — a `Footing`
  resolves to one blob with no polygon, so verify an adjacent gap directly (→
  DESIGN-LOG.md, "Exterior colour, balcony and veneer").
- `SG_VENEER_BEAM_14` = 12" pour + 2" of 40 psi XPS `Layer`. The beam is its
  own open wall-graph chain and takes the FALLBACK outward sign — do not trust
  it; verify against
  `test_catlin_contract_m3.test_the_veneer_beam_isolates_the_house_footing`.
- `FT-B-S1`..`S4`'s south face is **-4"** (`_GARDEN_END_TOE_TRIM`, via `offset`, keeping all
  25" of bearing); the beam's board and the footing boards sit flush on it. Anything
  re-centring these footings must keep that face (`_HOUSE_STRIP_FACE_IN` transcribes it).
- Brick's y is fixed at -6.0"..-9.625" by the beam; `N-B-BRICK-W`/`-E` sit at -4.06" with
  a 1.94" `air-gap`. x: **9'-6 1/2" / 26'-5 1/2"**, 1/2" off W-SG-W1/E1's clear faces — the
  two soft joints, both 1/2" Class 50 neutral-cure silicone over 5/8" rod (`params/court_face.py`,
  d/c 0.365, 0.731 if one takes the whole run; a Class 25 sealant FAILs that case). The 4"
  Emseal is gone. The reveals are `from_node("N-B-BRICK-W", ...)`, so moving that node means
  moving both offsets with it; `integrity.reveal_concentric` is the guard.
- **No EPS on the backup since 2026-11-04.** `_GARDEN_CURB_CORE`/`_GARDEN_FRAMED_OUTBOARD` are
  membrane + 4" XPS again; the 2" EPS would leave no cavity at all.
- **D-B-SUNKEN's approach is one Trex Tide Pool tread on a 40 psi foam bed** (owner,
  2026-11-03; `support_kind="foam_bed"`, `notes/french_door_catalog_installation.md` §6): no
  AridDek, no cross bearers, no concrete cantilever, nothing fastened to W-SG-BRKBM. Two blind
  recesses (`AO-B-SUNKEN-TREAD-BED` in the curb's tail, `AO-SG-BRKBM-TREAD-BED` in the beam's
  board) make room; Trex fascia box sides close the cavity at the reveal. The tread's back
  sits at the sill nose (6.6" above the court), ~1/2" under the beam top: its slot's outlet
  is an open UNKNOWN. (LP court face, the default: no beam; the nose drips onto SL-SG-FLOOR
  0.77" in from its edge, `drain_slab_ref`, graded in `resolve/exterior_door_foam_bed.py`; brick keeps
  the joint drain.) `integrity.doorway_assembly` tests the sections against every nearby
  solid, so a tread that grows into the beam is a FAIL.
- Do not anchor the wythe to `W-SG-W1`/`W-SG-E1` to cut anchor count:
  unreinforced brick can't span 18'-8" horizontally, and both ends want a soft
  joint — authored and graded since 2026-09-22, both 1/2" since 2026-11-04 (→
  DESIGN-LOG.md, "Exterior colour, balcony and veneer").
- Do not describe this beam as reinforcing `W-SG-W1`/`E1` — those walls already
  PASS `structural.foundation_unbalanced_fill` independently; the beam is the
  brick's footing and its thermal break, nothing more.
- Two engine bugs fixed here: `local_grade_elevation_m` now uses whole-polygon
  containment, not centroid, for footing shelter; `_exterior_shells_by_storey`
  now keeps holes over an open excavation floor rather than filling every
  interior ring once the court connects to the house.


### Sunken garden court

- **The court's way out is a ladder through a porch hatch (2026-12-06, `plan/court_ladder.py`,
  `params/court_escape.py`, `notes/court_escape_ladder.md`).** D-B-SUNKEN opens 75" below grade into a
  walled court, so `code.R310_1_storey_egress` follows the door to a route (`checks/.../egress_route.py`).
  `LAD-SG-ESCAPE` (Acudor LAD-AL, 9 rungs at 12", 17" inside, 7" stand-off) climbs W-SG-E1's court
  face under FS-SG-PORCH, through `FURN-SG-ESCAPE-HATCH` (Bilco J-AL special size, 23 1/2" x 36 1/4"
  clear, inside release) in `FO-SG-HATCH`, then through the east-flank walk-through to ST-SG-PORCH.
  No gate: `RL-SG-PORCH` is whole (uid 31R1ETB0WV, the gate's, is spent). The hole is boxed by the SE
  guard base and daybed line 003; both curtains' hems land on the hatch frame (east flank at 26'-3").
  Move the ladder off the hatch's clear opening or drop the hatch and the check FAILs. Climbing
  holds alone do not meet R310.3.2.1's 12" rung rule.

- **Every interior face of the court is washed white, and that is a daylighting device.** An
  untinted white mineral silicate wash (`silicate-wash-white` in `library/materials/`, LRV 90)
  on: the five court walls' **court face**, full height (`SUNKEN_GARDEN_WALL` layer 0); all six
  12" cast columns, full round; and — as `silicate-wash-white-block` — the **outboard (yard)
  face** of the three raised-garden perimeter legs, banded to the exposed 3'-4". Bare grey
  concrete reflects ~23-35%, so the court absorbed most of the daylight it was supposed to
  deliver to the basement's south glazing. **Nothing in the engine grades any of this** — no check
  reads reflectance, albedo, LRV or SRI — so a 0-FAIL report says nothing about whether it works
  (→ DESIGN-LOG.md, "Sunken garden court").
- **Deliberately NOT washed**, and each for a reason: `W-B-BRICK` (a colour accent wall, see
  below), `SL-SG-FLOOR` and the porch stair treads (a mineral coating on a walked surface wears,
  and it is a slip question), the court wall **tops** (`W-SG-E1`'s is a walked threshold, same
  reason), and the two raised-garden **balcony returns** (they face no lawn — layer 0 on them
  lands in the terrace fill).
- **The silane is GONE on every washed surface and must not come back.** `SUNKEN_GARDEN_COLUMN_12`
  used to specify "silane/siloxane repellent at 28 days, re-applied ~10-yearly". A silane makes
  concrete hydrophobic and non-absorbent — the one condition a potassium silicate cannot bond to.
  They are alternatives, never a stack; the wash is itself vapour-open weather protection, and the
  10-year recoat obligation went with the silane.
- **The wash layer's side is held by ONE thing: the closed walk through `W-SG-ARCH`.** The
  `N-SG-*` component resolves to outward sign **-1.0** only because `W-SG-ARCH` supplies the
  N-SG-MW/N-SG-ME leg. It is a concrete `Beam`, not a wall, since 2026-09-16:
  `resolve/orientation` counts a cast beam between two wall nodes as a loop edge
  (`assembly_material.is_cast_beam`). Delete it, retype it to wood, or rename either node, and the
  sign falls to +1 and the wash moves to the outboard, buried face of all five walls — **silently,
  at 0 FAIL**. `test_masonry_finish.py::test_court_wash_faces_the_court` is the guard.
- **The POUR DOES NOT MOVE, and `alignment` is what holds it.** The wash is a coating and takes
  no depth (`resolve/coatings.py`), so only the five court walls carry an offset:
  `_COURT_AXIS_SHIFT`, half the 5/16" dimpleboard outboard. Without it the concrete slides off the
  grid, which broke `SP-SG-W1-CD-SPA` (a FAIL) and, at 0 FAIL, the corner columns' flush faces and
  the raised garden's closure. **If the board thickness changes, the offset changes with it.**
- **The court walls' outboard face is DIMPLEBOARD, not membrane + composite (2026-09-16).** A
  plain 5/16" DELTA-MS-class sheet (`dimple-board`, library material): full height on
  W-SG-W2/E2/S (`SUNKEN_GARDEN_WALL_DRAINED`), below grade only on W-SG-W1/E1
  (`SUNKEN_GARDEN_WALL`, `extent` top at GRADE in `slot="retained-face"`, so the exposed face
  above the yard is bare concrete and ED-M-HP2-DISC / ED-M-STAIR-LT stay on it). Both walls are
  exterior on both faces, the steel is galvanized, and `engineering/retaining_wall` reads only
  the DRAINAGE layer, so the 60-mil membrane was dropped. Keep the slot: an unslotted band still
  occupies its row full height.
- **`W-SG-ARCH` is a concrete `Beam` (`GRADE_BEAMS`), not a `FoundationWall`, so plans and the UI
  draw it as a hidden grade beam instead of a cut wall.** Uid, tag and the item id
  `retaining_system/W-SG-ARCH` are unchanged; `retaining_system` reads its section from `size` and
  its axis from the resolved solid. It keeps `SUNKEN_GARDEN_GRADE_BEAM_12` (no wash: nothing of it
  shows) and bills in `prices.toml` `[concrete] "beam:SUNKEN_GARDEN_GRADE_BEAM_12"` at the court
  walls' rate. `size` keeps a decimal point (`12.0x12`) so `cross_section` reads actual
  dimensions. `W-SG-BRKBM` stays a wall because a `Beam` has no layers for its XPS break.
- **FT-SG-W2/E2's #4 longitudinals are spliced across both of their joints** (into W1/E1 and
  FT-SG-S; `BarSpec.continues_into`, 2026-10-11). The joint is graded cracked at 0.571, like
  the run, not as plain concrete at 0.208. Do not take the splices out on the strength of
  "one pour": restraint cracking is exactly the case they are for.
- **W-SG-W1/W2 and E1/E2 are one pour each but stay two elements.** The halves differ in
  `lateral_support`, `unbalanced_fill`, reinforcement, `base_restraint_ref` and how far the
  dimpleboard runs, and nothing in the schema varies those along one wall. Merging would
  mis-state the engineering (a false fill on the braced half, an inflated court FS). The layout
  lines already chain each side as one run on the drawings. **Nor can the court go prescriptive
  by treating it as a basement:** with W2/E2/S relabelled `top_and_bottom`, Table R404.1.2(8)
  passes them easily (#5 @ 10" vs #6 @ 38" required), but nothing braces their TOPS — the porch
  beams brace W1/E1 only, and ARCH, BRKBM and the corners act at the base and ends — so R404.4
  governs. Prescriptive would need new top struts across the open court.
- **A wall's faces are NOT `axis ± thickness_m/2` any more.** That shorthand is only right while
  every layer bears and the stack straddles the node line. On a washed wall `thickness_m` is
  12 1/8" while the pour is 12" exactly where it always was. Read the STRUCTURE layer's polygon
  (`_pour_faces` in `test_catlin_outdoor_structures.py`). For the same reason a `FootingBedding`'s
  band is now centred on STRUCTURE layers only (`resolve/envelope.py`): a levelling pad is placed
  by what bears on it, and the wash had been dragging it 1/16" off the block.
- **Band the raised-garden wash off `LayerDatum.WALL_BASE`, NEVER `GRADE`.** `GRADE` resolves to
  `plan.project.site.grade` — the single global site grade at **-2'-10"** — and the yard this wall
  actually stands in is **-3'-4"**, so a GRADE band sits 6" too high. `WALL_BASE + 8"` is exact.
  This is the "grade cannot see a terrace" problem; a later reader will want to "simplify" it.
- **The SRW block is the weakest substrate in the scope and wants a test panel before 245 SF.**
  Dry-cast integrally-coloured units are far less absorbent than cast-in-place and frequently
  carry an **integral water repellent**. Beecko-SOL (silica-sol modified) is the answer, the open
  dry-stacked joints will take it unevenly, and efflorescence out of the backfill can lift or
  stain it. The manufacturers' own instructions require the trial.
- **The wash takes no depth; the viewer draws it as a skin.** A coating's resolved ring sits on
  its host face, served as a ~0.5 mm skin (`COATING_SKIN_M`), and `WALL_COATING_POLYGON_OFFSET` in
  `ui/src/three/materials.ts` wins the depth test. `_WASH_FILM` (1/8") is the authored film the
  legend quotes; changing it moves nothing.
- **The wash has a procedural texture, like the metal skins and the masonry do.**
  `createMineralWashMaterial` builds one shared 4-ft-module tile of low-frequency mottle with a
  matching roughness map, world-scaled by `applyMineralWashUv` so a 10' court wall and a 20 SF
  fireplace panel show the same cloud at the same size. It is declared by `Material.finish ==
  "silicate-wash"`, checked BEFORE the masonry branch (the fireplace's wash sits on a brick wall
  and is not masonry). The SRW legs take the other path: `silicate-wash-block` →
  `SILICATE_WASH_BLOCK_STYLE`, a `CMU_STYLE` clone on the 18"×6" SRW module, because there the
  dry-stacked unit really does telegraph. Both carry the depth offset; no other masonry style
  does, and none should — pushing a real wythe toward the camera would let it win against things
  legitimately in front of it.
- **No new `notes/` entry, deliberately.** `notes/` holds hand-worked **oracles** for
  calculations, and there is no calculation here — no check reads reflectance — so a note would
  name no oracle and the lint would have nothing to bind. Do not add one.
- **The court is one surface, one riser.** `SPEC.court_step_down_in = 0`; `SL-SG-FLOOR` is
  flush with the basement floor plane and the 442 sf court reads as one floor. The only step
  is the 7 1/4" riser at `D-B-SUNKEN`. `SL-SG-STOOP` is retired — never reuse uid `SGS503AAAA`.
  `code.R311_3_exterior_landing` reads "D-B-SUNKEN lands on SL-SG-FLOOR, 7.3" below threshold".
- **Do not lower the court below the flush plane** — 7 1/4" is the legal ceiling, not a
  preference: R311.3.2 caps a non-required, inward-swinging door's riser at 7 3/4"
  (`_MAX_NONREQUIRED_STEP_DOWN`), and any lower step needs its own landing (→ DESIGN-LOG.md,
  "Sunken garden court").
- Ponding over the court is ~267 cf (7 1/4" over 442 sf) against ~158 cf of 100-yr/24-hr
  rain (~1.7x); the volumes scale with the court's area, **the 1.7x ratio does not**. Cite the
  ratio, not the volumes, unless the volumes are what is being asked for. The governing case
  is **snowmelt over a frozen field**, and `drainage.soakaway_storage` grades it: 170 cf of
  course voids (425 sf) + 102 cf of 48 h infiltration (presumed HSG D) = 272 cf against 222 cf of melt
  off 278 sf (`notes/court_soakaway_storage.md`). Go to an 18" course only if the credit fails.
- **`W-SG-ARCH` is a 12" x 12" plain strut in the FOOTING plane (2026-10-10, owner;
  free body §8b).** Its top is the court top and footing top (-109 7/16"), and its depth IS the
  footing thickness, so it is no longer a residue of some other surface. It is cast in
  **placement 1 with the footings**, which closes the loop before a wall is even formed. Strut
  d/c is **0.512** (φPn 79,734 vs Pu 40,804, λ 0.684); sliding FS 1.735 is unchanged, because
  the loop edge did not move. The rim is cut off it by `FO-SG-STRUT` (net rim ∩ strut = 0 sf).
  **Never reuse `FO-SG-ARCH`'s uid** — that void retired with the stoop. It has no steel and
  needs none (D9: pure compression). It was 12" x 17 1/2" and hung 9" below the footings
  until 2026-10-10; §8's three-reason block records why that section was held then.
  `W-SG-BRKBM` carries no court load — it is the veneer's thermal foundation only.
  **It stays plain on `EXPOSED_MIX`'s macro fibre** (owner, free body §8c): ACI 318-19
  §14.1.3(a) (continuously soil-supported), a crack closes under the loop's compression,
  and the winter E-W tension rides W-SG-S's horizontals (0.304) with nothing from the strut.
  It needs bar only if it becomes a tie, loses its bed, or is asked to bend.
- **Backfill is a stage of the structure (`AN-SG-BACKFILL`, free body §13, §15e).** W2, S and
  E2 go up together in 8" lifts in turn, no one more than four lifts (2'-8") above another; the
  engine grades 3'-0" (`retaining_system_staged.RULE_FT`, 2026-11-24): worst FS **1.787**,
  crediting W1/E1's concrete (H/2 read 1.584; one lift past the rule 1.683). W1/E1 stand empty
  until the porch braces them (IRC R404.1.7). One side empty with two full is 1.32, the loop
  alone at the rule 1.53. `test_retaining_court` holds the numbers.
- **FT-SG-S's heel is 6" longer, with a `#5 @ 9"` top-x (2026-11-24, free body §15n,
  `sunken_garden.south_heel_extension_in`):** it is what keeps the backfill rule comfortable when
  the crew slips, and lifts every sliding row (dry 2.026, perched 1.644 governs, flooded 1.791).
  At `#5 @ 12"` the 130 pcf heel goes OVER (1.10). The heel runs under the apron pad's inner
  half, which halves the pad's surcharge on W-SG-S (27.52 plf).
- **`W-SG-W1`+`W2` are ONE pour, and so are `E1`+`E2`** — one 12" section, one form height,
  placement 2. They are two elements because the restraint condition changes at `N-SG-MW` /
  `N-SG-ME`: braced top-and-bottom north, R404.4 base-restrained south. **The steel does not
  change (2026-11-24, free body §15n):** W1/E1 take `_RET_STEM_STEEL`, #5 @ 10" hooked into the
  footing mat and #4 @ 16" each face. The old `#6 @ 38"` started 3" above the base, so nothing
  crossed the joint `column_support`'s cantilever row credited (now 0.218); the stem
  horizontals also took the winter side-run row 0.998 → 0.272.
- **One footing type in the court, `COURT_FOOTING_12`** (was `RETAINING_FOOTING_96` +
  `PORCH_FOOTING_84`). Identical stacks — 12" of EXPOSED_MIX — split on a width an Assembly
  does not carry, and the porch card declared **13"** where every strip is built at 12". The
  merge removed the lie and a row off the S-100 FOUNDATION SCHEDULE.
- **The court's four 12" cast rounds (the balcony corners) are `SUNKEN_GARDEN_COLUMN_12`**,
  which names `concrete=EXPOSED_MIX` (corner φM_n 24,700 lb-ft, notes/balcony_moment_columns.md
  §4). The two porch centre columns that also used it retired on 2026-09-22.
- **One excavation plane, strut included**: `FB-SG-ARCH`'s undercut derives to 42", the
  footings' own, so all six beds bottom on `_SG_WALL_BED_BOTTOM` with the drywell's top and
  the strut bottoms with the footings.
- **Three placements, not four**, and the order is on the drawing (`AN-SG-PLACEMENTS`):
  footings + the `W-SG-ARCH` strut in one placement (the loop closes here); then all five
  walls + `W-SG-BRKBM` at one form height (house basement wall poured, cured and surveyed
  FIRST — every break blockout is set against it); then the rim slab with the four corner columns. `AN-SG-MIX` permits EXPOSED_MIX for the
  whole court so it comes off one ticket — **do not retype PIER_BASE_12**, it is shared with
  the north entry. `AN-SG-COLDWEATHER` puts a hard 1 November milestone on placement 3.
- **`_veneer_beam_bottom` stays held** at -120 3/16", not flush with the slab underside.
  Since 2026-10-10 the reason is **bearing**: that bottom is what puts the beam's ends inside
  `FT-SG-W1`/`E1`'s toes and makes it an 11'-0" span (veneer note §6j). Raise it to the slab
  underside and the beam sits on a 7" lip, the span is 17'-0" again, and the torsion cage
  comes back. (Until 2026-09-22 the reason was Table 9.3.1.1's L/16; until 2026-10-10 it was
  the ℓ/600 row at 17'-0".)
- `FT-B-S2`/`S3` cover below `SL-SG-FLOOR` is 8".
- `plan/site.py`'s two garden spot elevations are -9'-1 7/16"; they are a structural input,
  not drafting annotation — `engineering/balcony_wind.ground_below_ft` takes the site's
  lowest spot and these two set it (h 22.7', q_h 18.6 psf, wind base moment 1,385 lb-ft; the
  2,502 lb-ft guard case still governs). Move them only alongside
  `notes/balcony_moment_columns.md` and `test_pier_calcs`'s schedule.
- `space_summary`'s interior-hole filter is an area-overlap test, not a single
  representative-point containment check — a floor spanning two bays (as `W-SG-ARCH` splits
  this court) needs both bays counted.
- **All five court walls top out on the porch datum. One form height.** `SPEC.
  retaining_top_ft` is `porch_top_ft` since 2026-09-10, not `(site_grade_in + 36)/12` — the
  36" was recorded as a MAXIMUM when the owner's call was a band (around 36" out of the
  yard, up to about 48", because the wall may be read as a guard). The exposure is a RESULT
  now: `RETAINING_EXPOSURE_ABOVE_LOCAL_GRADE_IN` is 40" against the -3'-4" yard
  `plan/site.py` authors, pinned by `test_retaining_court`. Keep the terrace name separate
  from the porch-floor name so a future divergence is a one-line change.
  - It doubles as `params/raised_garden.py`'s `RETAINING_WALL_TOP_FT` apron TOP, with
    BASE = TOP - drop_ft — moving one moves both. **`drop_ft` is 4'-0" now, six whole 8"
    Allan Block AB courses**, which buries the apron's base course 8" in the authored yard; at 3'-0" off
    the new top it would have stood 4" in the air, the same negative embedment as before
    arrived at the other way. Nothing grades a freestanding wall's base against the ground
    plane, so a wrong constant here goes to 0 FAIL (→ DESIGN-LOG.md, "Sunken garden court").
  - **The apron's `unbalanced_fill` is the DIFFERENTIAL (3'-4"), never `drop_ft`.** It
    tracks `RETAINING_EXPOSURE_ABOVE_LOCAL_GRADE_IN`: the terrace stands that far above the
    yard and below the yard both faces are in the same ground. Writing the 4'-0" run there
    hits IRC R404.1.1's 48" threshold exactly and sends five segmental landscape walls into
    an R404.4 cantilever analysis they have no footing for — five UNKNOWNs, and the wrong
    model of the wall. It is the differential at THAT leg: the two balcony returns face the
    north bench (−3'-0"/−3'-1"), so they author 36"/37", not 40". Fill that overtops the wall
    makes the record INCOMPLETE (`notes/raised_garden_srw.md` §4).
  - **The unit is Allan Block AB Stones, 12° setback, on 12" of AB wall rock (owner,
    2026-09-21), and all five `tiered_retaining/W-RG-*` pass**: sliding 1.54 / 1.81,
    overturning 2.02 at both ends of the soil band (`notes/raised_garden_srw.md` §3b). AB
    Classic (6°) was OVER at 1.38 / 1.44. Same 8×12×18, 75 lb unit — only the setback moved.
    **Loose-end sliding is 2.5% clear and rests on the rock at AB's 36°** (1.47 at 34°, 1.30
    with none): specify AB's clean wall rock, not generic crushed stone. The 12° lean puts
    the top course 10" back toward the court; the model draws it plumb.
- `W-SG-W1`/`E1` bottom on `_wall_bottom` like every other wall; `_PORCH_FOOTING_THICKNESS_IN`
  no longer exists. IRC Table R404.1.2(8)'s 10'-0" row still passes at 9'-1 7/16".
- `FO-SG-TOE-N-W`/`-N-E` void the rim over them, as `W`/`E`/`S` do over the other three toes.
  `FO-SG-TOE-W`/`-E` are cut to `_y_ax_mid`. **The invariant to hold**: the net rim polygon's
  intersection with every `FT-SG-*` footprint must be 0.000 sf — `structural.concrete_
  interference` only grades ISOLATED pours and will not catch a re-lap.
- **No drywell (2026-09-22).** `DRW-SG-MAIN` and `FD-SG-LEAD-W`/`-E` are retired (uids
  SGDR01AAAA, SGFD03AAAA, SGFD04AAAA spent). The court's soakaway is a 12" flood course of
  the same #57 under the drained 42" of `FB-SG-W2`/`E2`/`S`/`ARCH`
  (`FootingBedding.soakaway_depth`); `z0_m` stays the drained bottom frost reads and the
  course is never frost section. W1/E1 stay 42"-only and hand their water to W2/E2 through
  the stone (`FootingBedding.discharge_ref`) — one body of six beds, flood water ~10' off the
  basement. **No court bed runs a pipe (2026-09-23)**: the open-graded stone is the drain, and
  `structural.frost_depth` reads the ASCE 32 "well-drained" half off that continuity
  (`drainage_evidence`), so a bed that loses it loses its frost credit.
- **The dig has two planes:** drained sections all bottom at `_SG_WALL_BED_BOTTOM`
  (-13'-7 7/16" = `SOAKAWAY_TOP`), the four soakaway beds at `_SG_SOAKAWAY_BOTTOM`
  (-14'-7 7/16"); the step is at y = -11'-0". `FB-SG-ARCH` is 36" wide so `AD-SG-COURT`'s
  riser drops into the 12" strip north of the beam.
- **Relief is at `FB-SG-W1`, -127 7/16" (2026-09-23).** `FD-SG-OVERFLOW` is a short level
  trench on W1's west heel (x 7'-0") across the closure joint into FB-B-S1's bedding; the
  centre-line trench and its grade-beam sleeve are retired. **It is NOT one invert**: court and
  pit share overflow through the house footing tile (bed floor -124 7/16", pit inlet -123
  7/16"), so `SM-B-RADON` relieves at its inlet and the tile surcharges 3-4" first. That lip is
  36" inside the drained section — the frost section floods before relief;
  `drainage.soakaway_storage` says so as an UNKNOWN, **accepted by the owner (2026-09-26)**:
  storage passes on volume, and a dedicated pit-to-court pipe is the one-invert fix if it is
  ever wanted.
- **`SM-B-RADON` is in the NW corner at (2'-2 1/2", 33'-9 1/2") (2026-11-05)**, ~1/2" off the
  25" FT-B-W1 and FT-B-N4 and outside both pours. `mep.pit_footing_clearance` is an INTEGRITY clash (the pit
  may not cut footing concrete), not UPC 314.1's trench line. The pit voids `SL-B-FLOOR` and
  the W1/N4 tile runs into it (subp. 4.E). Both lines rise out of its lid:
  `PR-B-RADON-LEG` to the radon riser's foot, and `PR-B-SUMP-DISCH` at x=2'-8 5/16" (between
  DU-ERV-EA's and DU-ERV-OA's risers), north through W-B-N4 in `SP-B-N4-SUMP` 1'-2" above
  grade, west along the foundation face into `TR-RF-LEADER-W`'s extension riser.
  `CO-B-SEWER` moved to (3'-6", 34'-0") with the main drain's jog, out of the pit's way.
  `RG-W-BASIN` also takes pumped water (a `rain_garden_capacity` UNKNOWN); the pump's
  `check_valve`/`freeze_relief` are graded by `drainage.pump_discharge`.
- `Dowel` z is derived off the shared 8" footing-to-footing joint face (mid-way through it);
  the foam block matches that 8". **Nothing in the engine grades a `Dowel` against the two
  footings it names** — check both footing tops/bottoms by hand after any elevation change.
- **The court is 26'-0" x 17'-0" clear (19'-0" until 2026-09-22) and there is a structural floor at 22'-6 3/8".**
  Shortening it removes base friction from the capacity and **nothing** from the demand: the
  E-W thrusts cancel identically, so the resultant is the south wall's alone and the south
  wall is the court's WIDTH. Court length is not the cheap lever it looks like — about $700
  to $1,300 a foot, against ~0.07 of system FS per foot, and **3'-5"** of it is left.
  **Re-derive that floor, never quote it**: it is `run = 56,210 x 1.50 / F` with
  `run = 2(L - 9.6667) + 18` (free body §12), so it moves with the strip width, the apron's
  surcharge and the court's width. It was 22'-10" before FT-SG-S's toe grew (§12a), 24'-6"
  at the 19'-0" court, 23'-3" at 8'-0", and 23'-11" before the surcharge (2026-09-20).
- Current stem/toe state: system FS **1.735** (d/c 0.865), stem flexure **0.866** (governs, by 0.001), toe
  flexure **0.72** on W2/E2 and **0.74** on S (§12a), heel flexure **0.70**, stem length **9.1198'**. **The raised-garden
  apron's bearing is in every one of those** (2026-09-20, `engineering/tier_surcharge.py`,
  free body §4c): +69 plf of thrust per wall, NET of the soil the block displaces — taken
  gross the loop read **1.46 and did not clear** at the 19'-0" court, so netting is a
  load-bearing argument.
  **The stem is `#5 @ 10"` since 2026-11-02** (owner took §6's margin; free body §6c, −266 lb
  HDG #5). Two-way plate action would allow `#5 @ 18"` and is NOT adopted (`plans/TODO.md`).
  **It is `#5`, not `#6 @ 10"` (2026-09-17)**:
  the vertical runs continuous on a 90° foot on the footing mat, 7.875" is available, and
  ACI 318-19 §25.4.3.1(a) ldh is 9.35" for a #6, 7.11" for a #5 (free body §6b).
- **FT-SG-S is 8'-10": a 4'-4" toe with a `#5 @ 9"` bottom-x mat (2026-09-22,
  `SPEC.south_toe_extension_in`, free body §12a) and a 3'-6" heel with a `#5 @ 9"` top-x
  (2026-11-24, §15n)**: the toe squares the planted field to 11'-0" (121 sf) and paves the
  strip W-SG-S shades; at `#5 @ 12"` the toe read 0.98. Its closure board needs none of this: `TB-SG-*` sit on W1/E1 only.
- **FT-SG-S owns the two south corners (2026-10-10, free body §12b).** It runs out to out of
  the side strips, 25'-0", and `FT-SG-W2`/`E2` stop on its toe line (`_EXTENSIONS`, derived
  from the strips' reach). Before that, each corner square had no footing, and the toe overlap
  was billed twice. Its E-W steel is the side strips' transverse mat carried round the corner:
  **`bottom-y` #5 @ 12" straight, out to out, and `top-y` #5 @ 12" with `zone` 6'-6" at each
  end, over the heels only** (`BarSpec.zone` on a mat role, 2026-10-11). There is no top
  layer across the middle: nothing puts top tension there, and the court's E-W tension rides
  W-SG-S's horizontals (§11m.2). Do not "complete" it to wall to wall; that was 134 lb of
  nothing.
- **The other four court strips are 7'-0" x 1'-0" CENTRED on the wall axis, zero offset, with a
  `#5 @ 12"` mat (2026-09-10).** They were 96" with a 6" court-side offset for one revision
  and the 96" was a fossil: §3 widened the strip because the resultant fell outside the
  kern, which was true at `H` 11.3698' and is not at 10.1198' (e 0.800' against a kern of
  1.167', a 31% margin). **The outboard edge does not move either way** — 96/24 − 6/12 and
  84/24 are both 3.5' — which is what `params/raised_garden.py`'s 3'-0" apron clear needs.
  The whole 12" comes off the TOE, so the planted field GREW 147 → 160 sf as the court got
  shorter. **Never cut the heel**: a foot of toe costs 0.05 of system FS, a foot of heel
  0.21, for the same yard of concrete.
- **The mat and the width are one decision.** Narrowing removed 22% of the toe moment, which
  is what lets `#5 @ 12"` read 0.70 where it read 0.90 at 8'-0". `#4 @ 12"` is NOT the next
  step down: it fails flexure and falls under ACI 318-19 §7.6.1.1's `0.0018 Ag = 0.259`.
  FT-SG-W1/E1 keep the mat they gained — their 3'-0" plain HEEL is Mu 8,303 against a plain
  12" strip's 3,536, **d/c 2.35**, and nothing in the engine grades a footing's own flexure
  except on the retaining set. Rebar 4,828 → 3,515 lb; the ratio 31.6 → 23.8 lb/cy, and
  **that sag is a bar-size cut, not a hidden row** (a bar size removes steel and no
  concrete). `SPEC.footing_width_in` is the one width and `_RETAINING_FOOTING_WIDTH_IN`
  reads it — there is no second 84 meaning something else.
- **THE CLOSURE BOARD IS THE JOINT, AND THE JOINT IS THE FOOTING.** `foam_length` reads
  `_RETAINING_FOOTING_WIDTH_IN` and the block is centred on the FOOTING, not the wall axis.
  The two coincide at a zero offset; they did not while the strips carried a 6" inboard
  offset, when a board on the axis hung 6" past one end and left 6" of bare
  footing-to-footing concrete at the other. Keep the expression, not the coincidence.
- **TWO thermal-break products and THREE thicknesses, and every one is stated in the model
  (basis 7, 2026-09-22; free body §11j).** The COURT's boards are ASTM C578 Type X XPS at
  15 psi (`THERMAL_BREAK_PSI`): `THERMAL_BREAK_IN` 2.5" on the four closure boards,
  `VENEER_BEAM_BREAK_IN` 2" on the beam's. The HOUSE SLAB's perimeter break is a second
  product — **FOAMULAR NGX 1000, Type V, 100 psi, E 3,700 published, 1.5"** (basis 8, §11k;
  1000 is not made 1") — carried on `SlabThermalBreak` itself
  (`params/foundations.SLAB_EDGE_BREAK`, spelled out again in `plan/storeys/basement.py`
  because an editable file cannot import `params/`). The garage slab's edge carries no court
  thrust and keeps its 1" FOAMULAR 400 (`GARAGE_SLAB_EDGE_BREAK`). No Type X sheet publishes E: the
  court boards' 525 psi is an ESTIMATE (`modulus_estimated`) and every record carries a
  sensitivity note on it.
- **NO BOARD IS A FORM FACE (`IsolationBoard.formed_and_stripped`), and that is what opened
  the draft permit print.** Each court face is cast against a greased, pull-rodded blockout
  of the board's thickness, stripped, and the board set into the slot afterwards. What that
  removes is the pour lock-in — 54,105 lb, of which the veneer beam's board alone was
  **41,162 (76%)**; the beam's board is a `Layer` and names no product or sequence of its
  own, so it INHERITS both from the authored boards on its loop. `thermal_break_transfer`
  grades all five items OK through the house's lateral path in `SL-B-FLOOR`. Since basis 9
  (§11l) every board carries 1/2" of closed-cell EPDM sponge (`CompliantLayer`, D1056, 3.5 psi
  MAX at 25%; the beam's layer inherits it) and is graded AT that cap: T 28,807 lb, stems'
  floor line 0.786 governing, slab-edge 1/3 rule 0.469, global sliding 0.348 — and no row moves
  across the estimated E band. The spec must stay <= 3.5 psi (a 5 psi 2A1 puts the floor line
  at 1.12). Deepening W-SG-BRKBM into a soil key was weighed and rejected (§11l: soil ~8x softer
  than the boards at 0.05", its wedge is the house's own bearing soil).
  The five `preferences.toml` suppressions are deleted.
  **§11m (2026-09-23) grades what basis 9 took rigid or left out**, on every item: `FT-B-S1..S4`
  as a PLAIN beam in plan on the slab break's bed (flexure 0.547, shear 0.207, the break's PEAK
  stress on the 1/3 rule 0.680 — governing on the footing and beam items; no strut bears, and the x = 18'
  line is no strut while `D-B-GYM` gaps it), and the court's WINTER contraction (0.571 on the
  6 #4 of `FT-SG-W1`/`E1`). **No bar crosses the W1|W2 or E1|E2 element joint** (each element's
  bars stop at its own end cover): it holds as one pour, 0.208 plain; a construction joint
  there needs bars lapped through. Uncapped, the peak row reads 1.384 — the cap carries it too.
  - The statement is a FIELD SEQUENCE the model cannot enforce: `AN-SG-BLOCKOUTS` is the
    drawing's copy, `tasks.toml` sets the boards on the WALLS visit's `boards` checkpoint
    (not the footings' forms), and `inspections.toml`'s owner hold
    `break_blockouts_stripped` is the walk. Drop the flag and the edge goes 1.553 even on
    FOAMULAR 400; leave the flag and drop the slab edge's stated grade and it reads
    **1.966** at the C578 Type X floor. Neither decision closes the item alone.
  - The slab-edge board's own sheet holds a DEAD load to 1/3 of its rating, and since basis 8
    that rule is a **graded row** (FOAMULAR 400 read 2.21; 1000 reads 0.885). The old
    creep-relieves-an-imposed-deformation exemption is retired. Uncapped it went over at ~x1.2
    of the ESTIMATED E; capped (basis 9) it is 0.469 flat, and FOAMULAR 400 would read 1.173.
  - The unstated-grade fallback is a conservative FLOOR, never an open input: an ungraded row
    can never read OVER, which is how the 4.14 stayed visible through basis 6.
- **The break cannot go on one purchase order today** — the two closure blocks bill by VOLUME
  into concrete, the beam's board by AREA into insulation, and the slab edge bills NOTHING at
  all (`perimeter_thermal_break` never reaches `takeoff/`) — so `test_catlin_contract_m3`
  pins every site against the constants. A comment is not a guard; the retaining top's spot
  elevations proved that.
- **Nothing crosses the break (2026-09-21, basis 5).** The 24 GFRP dowels are deleted; the
  closure boards are four `IsolationBoard`s (`TB-SG-*`), so a board no longer needs bars to
  exist. Nothing holds a board and nothing needs to: since basis 7 no board is in a pour at
  all (sequencing trap 2 in `params/sunken_garden.py`).
- **Do not merge the two closure blocks.** Per end it is already one continuous board on
  one plane; two objects only because the joint is T-shaped in elevation. Widening the
  upper one buys foam standing in backfill, and destroys the property that makes it work —
  the narrow block lands flush with both faces of the 12" pour, which is what makes its slot
  a blockout the form can hold and strip.
- **`SG_VENEER_BEAM_14`'s layer order is load-bearing for a fire check.** `code.R316_4`
  reads the innermost layer as facing a room; reversed, a bare 2" of XPS fails it. The
  tuple order is now pinned as well as the faces, so a sign flip and a tuple flip cannot
  cancel into a drawing that looks right.
- **Every wall-to-house joint here needs one continuous 2.5" XPS board, house-footing-underside
  to porch-wall-top, and nothing checks that continuity** — verify by hand after any footing
  or wall-top move. Three sequencing traps are written into `params/sunken_garden.py` above
  the boards: the butt joint lands on the court floor plane (lap the upper board); no board
  has a positive tie any more (adhere/pin and brace every one); and the beam's board depends
  on the FT-B-S2/S3 toe trim, which is a HOLD POINT before the house footing pour.
- **The brick is a switch, and five other things ride on it** (variant `court-face-brick`). With
  `W-B-BRICK` come `W-SG-BRKBM`, that beam's isolation board, an engineered masonry-anchor item
  no prescriptive table reaches, the weeps, two soft joints and a slab void; on the LP default
  none of them exists. Keep both sides live: anything edited on one side of
  `OPTION.has_brick_face` gets a look on the other, and `tasks.toml` cannot branch, so the
  note's switch-back recipe lists its lines.
  - Stem blocks and footing blocks are sized by different rules and must stay that way: a
    stem block derives as `max(row_span + 8*dia, 12")` off the bar row (right for a 12" wall
    end); a footing block is `Dowel.foam_length` (default derives the old way) because it
    must span the full width of the footing-to-footing joint, not the bar row.
  - All four south strips (S1-S4) sit on one face at -4"; `_TOE_TRIMMED` is empty and
    `_SOUTH_TOE_TRIM` is superseded.
  - The beam's own isolation board (2" XPS across 4" bedding stone, at `W-SG-BRKBM`'s north
    face, -10") is a separate detail from the wall-joint boards above and is unaffected by
    them — it isolates the veneer pour from the house pour, not the wall.
  - All four footings read "8" below SL-SG-FLOOR" on the R403.3 frost branch (not the ~86"
    `sheltered_by` answer) — re-check this after any footing move, since moving a footing
    north is exactly how a frost check buys a false pass.
  - `test_the_veneer_beam_isolates_the_house_footing` pins the 84" board, full 8" depth, and
    zero plan lap against every house strip.
  - `prices.toml`'s `thermal_break` row bills the four closure boards (2.5" Type X XPS) — the
    four boards are not the same size, so check totals against SF, never against
    count. (The two footing boards went 84" → 96" → 84" on 2026-09-10, with the strips.)
  - **FLAGGED FOR THE ENGINEER, NOT TAKEN: trimming the wall beddings' surplus stone.**
    Worth $835-1,250 and the only four-figure item in the simplification pass, and the one
    that touches a load-bearing claim. It collides with the drywell top, with a 5"
    clearance the model already flags as the one to watch, and with the μ = 0.35 friction
    argument that carries the ENTIRE sliding margin (`notes/sunken_garden_court_free_body.md`
    §5 — at μ = 0.25 the court is at FS 1.16 against 1.50). Do not take it on a takeoff
    reading.
- **`W-B-BRICK` (variant `court-face-brick`) is one flat field of unglazed `brown-brick` (`#a07c5c`)**, ASTM C216 Grade SW,
  full height (plinth to top), **112.5 SF** (18'-8" x 94 7/16" = 146.9 SF gross, less
  `AO-B-BRICK-WIN` 1.94 and `AO-B-BRICK-DOOR` 32.5), one BOM row
  `BASEMENT_BRICK_VENEER:brown-brick`. The 129.2 SF this line and `prices.toml` used to claim was
  stale and is reconciled (2026-09-13); no dollar moved.
  - **It stays BARE brown ON PURPOSE, and it is the one court surface that does.** Every other
    interior face of this court is washed white; this wall is the deliberate colour accent
    against them. Do not "finish the job" by washing it.
  - **`brown-brick` is the only brick blend in the house since 2026-09-13** and carries a live
    per-material row under **two** assembly keys — this one and
    `FIREPLACE_BRICK_WYTHE:brown-brick`. The fireplace surround was `white-brick` and is now this
    blend, washed white. `[basis_notes] wall_structure`'s old "one live per-material row"
    phrasing is amended accordingly.
  Glazed brick is unsuitable here: [BIA Tech Note 13](https://www.gobrick.com/media/file/13-ceramic-glazed-brick-exterior-walls.pdf)
  says not to use it where it can saturate, and this court is a rain sump with walls.
  - **Do not delete** `glazed-green-brick`, `glazed-lapis-brick`, `glazed-gold-brick` from the
    catalog, or their `MasonryStyle`s in `ui/src/three/materials.ts` — none is referenced now, but a
    scheme revert needs both intact (the colour itself is authored on the `Material`). Their `prices.toml` rows are commented
    out, not removed, for the same reason.
  - `BROWN_BRICK_STYLE.jitterHSL = [0.008, 0.035, 0.09]` — deliberately between a glaze's
    near-zero and `BRICK_STYLE`'s `[0.02, 0.08, 0.16]`; either extreme misreads on a 129 SF
    unglazed field (→ DESIGN-LOG.md, "Sunken garden court"). Mortar is `#cfc8ba` (tan).
  - **`haus render` cannot judge this material** — its CLI emitters carry only the flat
    de-jittered `_FINISH_BASE` hex, and `--view elevation` emits east/west while this wall
    faces south. Judge jitter/albedo in the headless viewer, or compute the extremes directly:
    `new THREE.Color(base).offsetHSL(±j[0]/2, ±j[1]/2, ±j[2]/2)`.
  - The wythe is one plain full-height STRUCTURE layer — no `slot`, no `extent`. It must stay
    a STRUCTURE layer, not CLADDING, or `integrity.assembly_layers` finds none (same
    precedent as `RETAINING_BLOCK_12`). `Layer.slot` itself is still live and is exercised by
    the synthetic fixture in `packages/engine/tests/test_emitter_band_parity.py`, not by
    catlin.
  - Rate is `$19-30/SF` (scaffold-inclusive, for the full 8'-5" field) — do not reuse the old
    `$15-28/SF` no-scaffold rate.
  - `AO-B-BRICK-DOOR` reveal height is 80" (headroom is measured at the crown); `AO-B-BRICK-WIN` reveal height is 20". Neither opening is a daylight or egress
    subject; reveal overlap onto the opening is deliberate.
  - **A reveal must stay concentric with the opening it reveals** — width and position are
    not free, only height is. Edit a reveal and its opening together.
    `integrity.reveal_concentric` grades every rough opening with a wall behind it against the
    nearest door/window in that wall, at 1" tolerance; `test_catlin_contract_m3` pins both
    pairs.
  - Both arched reveals are a voussoir ring (`ui/src/three/builders/archRing.ts`), one header
    deep (3 5/8"), 3/16" proud each face. Door extrados crowns at 81 5/8", window's at
    52 5/8". **Viewer-only** — an exported `.glb` still shows a plain spandrel.


### Water supply

- **Supply is PEX-A, except copper at `EQ-B-WH`'s taps** (owner, 2026-09-26): `PR-B-HW-TRUNK`,
  `PR-B-CW-WH` and `PR-B-CW-BATH` (the tank in `RM-B-WH-ALCOVE` since 2026-11-25). `PR-B-HW-SBATH` went PEX-A on 2026-11-19 (design review §10),
  teeing off the copper trunk.
  UPC 604.13 keeps PEX out of the first 18" of piping on any water heater, graded by
  `mep.pex_water_heater_clearance` along the developed piping; the header's PEX branches
  start 7 ft of trunk out.
  A PEX turn off a stock elbow is a BEND graded against Uponor's 6 x OD
  (`library/fittings.TUBE_BEND_RULES`); a short jog wants a plumb step, not a diagonal.
- **Hot side is a header since 2026-11-04** (owner, 2026-11-03; `plan/mep_supply_header.py`,
  `notes/water_service.md` §6). `PR-B-HW-TRUNK` (1" copper) ends at `EQ-B-HW-HEADER`, an Uponor
  LF2821050 (1" copper, eight 1/2" ProPEX outlets) hung beside the tank in RM-B-WORKSHOP's NE
  corner since 2026-11-09 (trunk 7.2 ft, was 19.3; lanes in its file); eight
  1/2" PEX branches leave one outlet each, uninsulated (N1103.4.2 starts at 3/4").
  `PR-B-HW-SBATH` and `PR-B-HW-SUITE` stay 3/4" (5.25 / 6.75 WSFU; SUITE carries the studio)
  and tee off the trunk ahead of the header. A branch whose first vertex is on an outlet
  derives that port as its source; `mep.water_manifold_ports` holds one run per outlet, and
  `haus route --manifold EQ-B-HW-HEADER` re-lays the eight together. Cold side unchanged.
- **Control valves are UPC 606.5** (`mep.fixture_control_valve`, `notes/supply_isolation_basis.md`,
  2026-11-10): a stop with no tee before it at every lav, sink and appliance supply. The header's
  outlets tee, so it is a branch header, not a parallel system, and the shower/filler home runs
  owe no stop; WC stops are the owner's. A manifold port stands in for a stop only on a valved
  (`EquipmentType.valved_outlets`) home-run manifold, one fixture per port.
- **The heater is the 120 V PROPH80 T0 RH120-MSO since 2026-11-02** (Rheem RH-PIHP-SC-SO
  Rev. 7 p.2; `notes/water_service.md` §1). Modelled 24 1/4" round x 74 3/16" (A; not 91",
  ducted), with the HydroBoost riser as a lobe on the 16-gon (40-75 deg right of front, r 15",
  scaled). **Open in RM-B-WORKSHOP's NE corner since 2026-11-09** (owner): (137 1/2", 201 3/8"),
  back on `W-B-CW2`, rotation -40 so the side exhaust and the top elbow's outlet share one plan
  line. **Both air connections are ducted** (`plan/mep_hpwh_air.py`, `notes/basement_winter_heat.md`):
  two stacked 12x10 boots in `W-B-HALL-W`'s only 12" bay north of `D-B-SHOP`, each run a straight
  leg and one bend, so the chill is the stair hall's and shop dust stays off the filter.
  `DU-B-ERV-R-GYM` passes south of the tank and `PR-M-S-SUITE-DRAIN` crosses it at 98" (the elbow
  tops at 91"). SIDE taps on the riser: hot E 42 3/8" and cold K 5 1/16", x/y scaled.
  `PR-B-CW-WH` drops on the inlet's axis with `PA-B-WH-STOP-CW` at 48"; `PR-B-WH-COND` runs to
  its own air gap at `FX-B-UTIL-SINK` through `W-B-CW3`; `PR-B-WH-TPR` falls beside the tank to an
  air gap 6" over the slab. The cord plugs into `ED-B-WH-RC` (`CKT-WH`) on `W-B-CW2` over the
  tank's shoulder. On the slab, no plinth or pan (`notes/water_service.md` §1, §5).
- **`PR-G-SERVICE-CW` is the service lateral** (1 1/4" PEX, 6' bury, x=11'-4"), drawn street
  to house so `PR-B-CW-TRUNK` derives it as parent at the entry (11'-4", 35'-6"). **The hydrant
  is a branch of the trunk** (owner, 2026-10-29): `PR-G-HYDRANT-CW` (3/4") tees off the riser
  at 4'-0", above `PA-B-MAIN-SHUTOFF`, carries `PA-G-HYD-BFP` and runs 4" west of the lateral
  to the yard hydrant, so the house trunk stays open. `mep.hydrant_freeze_depth` grades only
  vertices outside conditioned rooms. The street main, curb stop and meter are SPRWS's and are
  not runs. Thermal expansion is unresolved and nothing is modelled for it
  (`notes/water_service.md` §4).

### Electrical service

- **Class 320 service, decided 2026-09-12.** One Class 320 HDLB (heavy-duty lever-bypass)
  combination meter-main at `ED-M-METER` on the west wall, 320 A continuous, carrying **two
  200 A mains outdoors** — which is also how the house meets 2026 NEC 230.70(A). The trade
  calls the same enclosure "400 A" because 320 / 0.8 = 400; there is no separate 400 A
  service class, and **there is no 225 A service class either** — 225 A is `ED-T-PANEL`'s
  BUS. (→ DESIGN-LOG.md, "Electrical service")
- **Two feeder panels.** `ED-B-PANEL` (225 A bus, 200 A main, 54 spaces) is feeder 1;
  `ED-B-PANEL-2` (200 A bus, 200 A main, 20 spaces) is feeder 2, on the same W-B-W1/W2 face
  at y=25'-0" — **south** of `ED-B-BACKUP-PANEL`, because the bays north of `ED-B-PANEL` are
  full (`ED-B-NET-PATCH`, the ERV duct crossing at 31'-4", `ED-B-BACKUP-ENCL`) and the one
  gap between them is 6 1/2" wide. **Nothing grades a device-on-device overlap or NEC 110.26
  working space**; both are held by the measurements in `plan/mep_electrical.py`. Feeder 2 carries `CKT-SPA`, `CKT-SAUNA`, `CKT-WORKSHOP-240` and `CKT-GAR-FEEDER`, the
  garage's one feeder (2026-11-14: 90 A, #2 Cu, to the subpanel `ED-G-PANEL`, which holds the EV,
  6-20R, heater, bay-receptacle and lighting circuits; plan/circuits_garage.py; a subpanel's
  circuits roll up into its feeding panel's estimate). `electrical.panel_feeder_load` grades each panel's own 120.82 demand against its own
  main (135.7 A and 120.7 A of 200 A, 2026-11-07); `electrical.service_load` grades the house against the
  meter (250.4 A of 320 A, **69.6 A of margin**, 2026-11-07: 2026 NEC 2 VA/ft2, first 8 kVA, heat kit at 65%). `CKT-RANGE` is 40 A / 11,900 VA (the LG
  nameplate) and `CKT-KETTLE` 3,000 VA (a typical nameplate, not the breaker) — replace the
  kettle's with the purchased unit's. The ways back to 200 A are in `plans/cost-options.md`.
- **Both panels state `service_amps=200` on their types, and must keep doing so.**
  `code.NEC_705_12_interconnection` reads the panel's own main first and falls back to the
  service size — drop the field and the ESS backfeed gets graded against 320 A on a 225 A
  bus, which silently loosens the 120% allowance at 0 FAIL.
- **No `LoadManagement` anywhere in this house, and none may be re-added without a
  listing.** The four retired groups (`LM-EV`, `LM-WELLNESS`, `LM-WH`, `LM-HP1-AUX`) were
  the only reason the demand ever fit 200 A. Under the 2026 NEC a controller that limits
  load in a service calculation must be a **power control system** — 130.2 requires the
  listing (UL 3141), 120.7 sets the setpoint at <= 80% of the monitored OCPD, 625.42(A)
  points EV supply equipment at the same Part II — and the engine now refuses a credit whose
  basis does not hold. The `hvac_interlock` credit is gone from the engine (owner, 2026-11-07,
  decision #120).
- **Backup shedding is NOT load management** and was never touched: it lives on
  `Circuit.backup_tier` plus the Shelly Pro 4PM relay and its contactors
  (`backup_component_rows`). The water heater needs no governor any more: the 120 V plug-in
  on `CKT-WH` has no element (1,440 VA), so `backup_va` is unused in this house.
- **The EVSE is the Grizzl-E Smart (2026-10-30)**, `APPL-G-EVSE`, local OCPP to Home
  Assistant; the Emporia (no local API) is superseded. No charger here is a PCS; if dynamic
  EV charging is ever to be credited the path is a UL 3141 PCS, not a different charger.
- The aux-heat **outdoor-thermostat lockout is still set** (elements enabled only below the
  -22 F compressor cut-out, so defrost runs unheated) — it is an HVAC control setting
  recorded on `CKT-HP1-AH`, no longer a credit.

### Kitchen: the IKEA SEKTION ladder

- **Fronts (owner, 2026-10-22):** AXSTAD matte white with BAGGANÄS black knobs on doors
  and 5 5/8-inch black pulls with washers on drawers. Configurations live in
  `plan/kitchen_front_types.py`; the shared dimensional catalog remains finish-neutral.
  Living bases are doors/shelves, the peninsula bases are three-drawer stacks, and
  the kitchen B18 is the trash/recycling pull-out (`SEKT-B18-WASTE`). Cold
  tops retain paired solid 15x20 doors; glass is deferred. Actual 3/4-inch fronts and
  hardware project beyond nominal frame/rail footprints. The custom garage retains
  its roll-up front. Other rooms keep their own fronts and hardware.

- **Current run specification:** `plan/kitchen_casework.py` and
  `notes/kitchen_stock_cabinet_details.md`. Stock frames govern the revised north/east
  runs, except the custom 24x24x40 garage lower. West deep custom uppers retain their scope.
- **North partition face x=297 3/8:** B12 + DW24 + sink B36 + B18, then existing NE
  carousel at x=387 3/8. No kitchen filler. Base centre x=351 3/8; the 32-inch single-bowl
  undermount sink/faucet centre on the fixed window at x=352. Reference exterior 32x19,
  bowl 30x17x10, placement envelope 32x22 including rear faucet space. Quartz opening
  follows the fixture; flange clips/template remain a fabrication check. Drain, disposer,
  sleeve and cleanout share x=352, y=416 7/8; downstream drain route stays fixed.
  Pantry shelves are 73 1/4: one 71 3/4 bay between two 3/4 ply uprights, a strut post mid-length.
- **North uppers:** W36 + 20 stacker, W36 bridge, W30 + 20 stacker. WN1 is the true
  26x26x30 diagonal corner at 73 1/2 AFF; WN2 is W12-30 between it and the hood.
  Shared polygon geometry keeps plan, collisions, viewer and GLB aligned. Light strips
  attach to actual undersides. Top brackets have backing on both corner walls.
- **Garage faces west**, offsets -180 resolve to -90. Custom lower at36 supports stock
  base frame 902.653.88 at76, top106, with independent wall restraint and no upper legs
  or counter. Its pull-out deploys over supported quartz. Verify the narrow ceiling lift space.
- **Pantry S2/S1:** y=271 3/8–295 3/8–319 3/8, meeting the garage. Stock deep
  24x24x15 tops at83 1/2 finish at98 1/2, with independent rail restraint and no rear bays.
- **Living east run (2026-10-20):** storage on the dining side only; south of the slat
  partition is open wall. North y=156 3/4–271 1/4, 24" stock SEKTION flush with S2, no
  fillers: 1/2 end panel, B24 (door hinged north), B36, B36, B18, then the 1/8 sealed joint
  to S2. One 25"-deep 1 1/4 white ash slab (`ash-counter-6q`, three-board glue-up), 1" proud
  of S2's front. Stools are 1 1/4 ash (`ash-stool-6q`): DINING-E flush with the slab, E1/E2
  the house standard 3/4 overhang and 1 horn. Total installed height 36 3/4. The dining table's
  east chair band laps the fronts ~5" (an expected advisory; owner's call).
- **The owner's oak is RED oak (2026-10-16):** the `oak-*` tags keep their names, with
  `species="red-oak"` and one finish (A/B bleach, Bona NordicSeal, waterborne topcoat).
  Nothing wet gets it: stools are 5/4 at 1", bought white oak by default, with
  `plan/window_stools.py` naming walnut (RM-M-BED), Corian (RM-M-BATH2; RM-S-PLANT's four in
  `plan/countertops.py`, off quartz for UV), locust
  (other wet rooms), ash (the living room), cherry (the suite), white oak (two circulation
  windows) and cedar (the sauna); the tub-end shelves are
  locust. A `Material.max_board_width_in` caps one species' boards (ash 11", locust 7").
  Supply against demand: `notes/wood_supply.md`.
- **Suite headboard finish (2026-10-20):** `WP-S-SUITE-HEADBOARD` is white painted
  1/4" MDF with bought S4S tulip poplar 1x3 battens and 1x4 top rail, 6'-0" overall,
  only on W-S-SN1/SN2. Gypsum and the staggered sound wall remain continuous beneath it;
  no extra STC credit. Existing base builds out over the MDF; no separate bottom rail.
  Purchased stock stays out of the owner mill order. See `notes/suite_headboard.md`.
- **Elm slat partition (2026-10-20):** `FURN-M-LIV-SLAT-FULL` is one floor-to-ceiling
  piece, 60 1/2" west from the gwb, centred y=12'-11 1/2" over the old
  deck line (now one LVP field). 22 American elm slats finish 1 x 2 1/2" from **6/4 rough** (2026-11-27), on a 2 3/4" pitch
  (1 3/4" clear gaps); top and bottom plates also finish 1 x 2 1/2". Slats are 103 11/16"
  long within the 105 11/16" overall height (1/4" under the 105.97" clear). Kiln-dried, rift sticks off the board edges,
  rip-rest-dress, ~25% overage to reject movers (`elm-slat-6q`); logs bucked 10'-0"–10'-6". Ceiling plate needs
  blocking between FS-S-EAST joists 144/160; floor plate fixes to the subfloor (the old
  movement joint is retired, #112). The LVP remains floating with its expansion gap around the plate.
- **Bar and projecting back panel:**73 1/2 long, end x=376 3/8, leaving25 to the
  pantry nominal front. The remaining25 of cabinet backs are painted and edge-banded.
  Stools x=315 1/8,339 5/8,364 1/8 at their previous y. Preserve Rev-A-Shelf 5374-24FL in PANTRY-S2.
- **Support height:** kitchen bases on 4" legs: 30 frame + 3/4 ply sub-top + 1/16 setting under
  3 cm quartz = 36 (K1, 2026-11-01). Quartz stands 1 5/8 past the frames (7/8 past the fronts);
  peninsula 40 5/8 deep. Frigidaire pair: 1" rear, 3/16" sides, 66 1/4" bay (PANTRYC 1/2" south); living ash is a 1 1/4 slab over a 1 1/4 subtop. Follow
  published frame/rail/front measurements for shop cuts, not nominal module depths.
- **Finish pieces and supports are detailed and priced.** Deleted custom east pantry tops,
  custom garage upper and kitchen filler must not re-enter quantities, nor the living
  room's 15"-deep bases and fillers (retired 2026-10-20).
  MAXIMERA is the kitchen drawer product; kitchen B12 and the living bases use doors and shelves.
- **East-wall receptacles:** living RC13/RC3 at 22/152, 16 AFF (wall space either side of
  the fireplace); counter RC15/RC16 at 179/258 1/8, 42 AFF. RC14/RC17 retired (2026-10-20):
  nothing goes on the brick. Garage KGF4/KMX1 at326/338 3/4;
  landing KGF3 at349 1/4. Recheck framing and coverage if those locations change.

- **The range backsplash is two uncut titanium sheets** (`WP-M-KIT-BACKSPLASH`,
  `plan/kitchen_casework.py`), 1000 x 1000 mm centred on the range, 36"-75 3/8" AFF, top
  behind the hood. Its `offset` is wall-local (36 15/16" = the 36" counter). Keep the hood's
  power box at >= 77" AFF, above the sheet. 3 sheets spare.

### Gardens (2026-09-21)

- **Plants are illustrative and never priced**; they count in the takeoff's `planting` table
  and every row lands in `unpriced` on purpose. Catalog: `plan/plant_types.py` (NOT editable,
  with the foliage colours). Only concrete, Class 5, basin media/stone and the leader
  extensions price.
- **3D models are procedural per `form`** (`resolve/plant_models.py`), three seeded variants
  per type, coloured by the type's foliage/bloom/stem/fruit materials: a form or type swap
  changes the model. Basin beds stand on the basin's own slope (`rain_garden.surface_z_m`).
- **Two rain gardens, `RG-W-BASIN` and `RG-E-BASIN`, mirrored about the lot's centre line
  x=18'** (owner, 2026-09-23: keep them symmetric, near the side lot lines). One factory,
  `_basin` in `params/landscape_gardens.py`: x -6'..-1' and 37'..42', y 47'..82', 12"
  ponding at 2:1, 12" media over 6" stone, each fed by its side's garage and house leader
  through buried 4" PVC (`Downspout.discharge_ref` + `extension`, one `_discharge` in
  `params/roof_trim.py`), overflowing north to daylight. Each carries 1,111 sf and holds
  100.3 cf against 92.6 cf — **any roof added to a leader grows its basin first**.
  `RF-BW-CANOPY`'s trough names BOTH garage leaders (`EaveGutter.downspout_ref` takes a
  tuple), so neither canopy half is uncounted. The sump's pumped water into the west basin is
  an owner-accepted UNKNOWN, not in the design volume. The floor is 1' wide at 12" and carries
  one planted row. The lot-line (1') and garage (6.5') setbacks are owner-accepted advisory
  UNKNOWNs on both; drawdown (0.25 in/hr needed) is UNKNOWN until a soil test authors
  `infiltration_in_per_hr`. `notes/rain_garden_sizing.md`.
- **`TR-SG-LEADER-SE` discharges EAST, never onto the terrace** (owner, 2026-09-23). The
  terrace bed is `W-SG-E2`'s drained fill and its surface is the court's rim, so balcony
  water there reaches the court soakaway (27 cf of margin against ~160 cf of balcony melt).
  The leader drops 1" over `TR-SG-RUNNEL`, a dark 4"x3" U-channel seated on the AB capstones
  of `W-RG-EAST-BALCONY`, turning 1'-6" south on `W-RG-EAST` to a 12" scupper (its last support)
  that lands ~1.8' off the toe on `FURN-SG-SPLASH-PAD`, a river-rock pad that spreads it onto
  lawn (AB Table 2.1's "extra precautions"; `structural.srw_gravity_chart` grades the landing,
  note `raised_garden_srw.md` §10): `discharge_ref="daylight"`.
  The pad stays 2'-6" off `SL-SG-STAIRPAD` (St Paul DSI: no icy walkway). Nothing grades
  the runnel itself — `test_drainage_elements.py` pins it and the pad. A rain barrel was
  deferred; a diverter can go on the leader later.
- **Sidewalk** (`params/landscape_walk.py`): four `SIDEWALK_FRC_CLASS5` slabs, 92" full
  section in front of the garage (leg A), 64" one-sided down the garage's east side (leg B,
  since 2026-09-23 — its outer 28" is where `RG-E-BASIN` mirrors the west basin) and the
  house's (leg D; the side patio is retired into it), 18 sonotube pockets as `FloorOpening(purpose=PLANTING)` — 4'-0" o.c. **centred in each
  leg**, on the section's own pocket line, always 12" clear of a slab edge. **Leg A is
  anchored to the L instead: its first station IS leg B's pocket column** and the next is
  the section's 52" row pitch west, tangent to B's 36" walk, so leg B's walk arrives under
  36.0" of open concrete. Centred at 4'-0" it dropped a void in that turn. **No pocket
  sits at a leader's foot and neither east leader can have one**: `TR-RF-LEADER-E` stands
  over leg D's 36" walking band, where a 16" void leaves 1.6" of concrete at the edge.
  **`TR-G-LEADER-E` goosenecks to the garage north wall** (`Downspout.outlet`, 2026-09-23):
  its drop is 2" off the cladding by the NE corner, out of the A-to-B turn, and `FO-WK-A01`
  beside it is struck (`landscape_walk.DROPPED`; the species cycle is rotated so no other
  pocket changes). Both east leaders' risers pass through the walk (D and A) to their extensions — a cast-in
  sleeve each, which no element models. Slabs are FLAT at -2'-9"; the
  fall is on the `walk *` impervious surfaces, merged into the site by `plan/manifest.py`
  — never hand-copy them into `plan/site.py`. Leg C runs under the canopy to
  `ST-BW-ENTRY`'s foot (the pavers are retired), notched round `PT-BW-RE`/`-RNE`, and the
  flight springs from its -2'-9" top: 6.6" risers, not 6.8".
  `notes/sidewalk_layout.md`.
- **Driveway `SL-DW-DRIVE`** (`params/driveway.py`, 2026-09-23): `DRIVEWAY_FRC_CLASS5`, 4"
  fibre-only concrete on 8" Class 5, no foam. 16' at the door (x 10'..26'), a 1:3 taper to the
  12' ordinance width 6' out, to the lot line: 218 SF, 2.70 cy. It starts 1" off `SL-G-FLOOR`'s door
  edge; that gap IS the K8 joint (1" 40 psi XPS + PU sealant), deliberately not an
  `IsolationBoard`, which would open a `thermal_break_transfer` item. Flat at -2'-11"; the 2.18%
  fall is on its impervious surface. Walk A is notched 1/2" off the taper and stands
  1"-1 3/4" proud of it, accepted (`notes/sidewalk_layout.md` §2a). Its uid was minted by
  `typehaus.model.ids.new_uid()`, because fmt never visits `params/`. **Flatwork draws on
  C-101 only**: floor plans skip `role="flatwork"` slabs and their pockets, or the drive would
  drop A-101 to 3/16". The on-lot drive is priced as a slab; the
  `concrete-driveway-apron-and-walks` allowance is the off-lot ROW apron alone.
- **Bluestem grid `PB-S-GRID`** south of `W-RG-BLOCK`, 1' inside the W/E/rear lot lines,
  has 256 cells at 18" with 29 accents on the `(i + 3j) mod 9` lattice. The basin slope
  and floor beds use 15" spacing. See `notes/grid_garden.md` for the landscape choice.
- **The raised-garden terrace is filled and planted** (owner, 2026-09-23): `PB-TER-S`/`-W`/`-E`
  in `params/raised_garden.py`, three strips tiling the U from the apron's inner block face to
  the court walls' dimpleboard face. `PlantingBed.soil_depth`/`fill_depth` build it: 12" of
  topsoil (6.47 cy, `planting_soil`, priced) over fill to the -3'-4" yard (15.09 cy,
  `planting_fill`, $0 — in the earthwork allowance), flush with the 0'-0" wall top. One row of
  staked 'Celebrity' tomatoes, 3'-0" apart (18 plants; `form="vegetable"`, fruit on the outside
  of the foliage so it reads). **Nothing woody, ever**: roots off the
  dimpleboard and block, and no free body carries a tree's surcharge. A bed is not a walking
  surface, so the no-guard argument stands.
- **Espaliers**: four dwarf apples in `plan/landscape.py` (editable), two on each of
  `TRL-W-S`/`-N` (13' runs) at x=-5', mirrored round the power service at y=18'. `site.utility_clearance` grades every post,
  tree hole and basin against the 24" locate tolerance. The silt fence's side legs run on
  the lot lines (x=-7'/43'), clear of the trellis and the Type A cut's lip. `notes/espalier_trellis.md`.

## The engineering workflow

Catlin carries ~54 engineered items across 17 kinds (measured 2026-09-22; `haus
engineering houses/catlin` is the source of truth) — the requirements outside the
prescriptive tables. `wall_panel` left on 2026-09-22, the fifth published-read exit. The workflow lives in the root `CLAUDE.md`; what belongs here is where
this house keeps its half of it.

```
haus engineering .                          # the register: what governs, and who sealed it
haus engineering . --item retaining_wall/W-SG-E2       # one item, term by term
haus engineering . --fingerprint retaining_wall/W-SG-E2  # paste into engineering.toml
haus calcs .                                # -> out/calcs/, the package a PE marks up
haus handoff . --zip                        # -> out/handoff/ + .zip, the whole PE bundle
haus print . --sealed                       # the submittal gate — exits 1 today, correctly
haus analysis . --solve                     # the engineered frame, solved in PyNite beside the records
```

- **`notes/` is the oracle set** and `notes/README.md` is its index: which note checks which
  calculation, which are design reasoning, and which **six** are *drawing content* pinned by
  `test_section_goldens.py` and must not be edited as documentation. `notes/TEMPLATE.md` is
  the shape a new calculation note takes; `notes/superseded/` holds designs that are not
  built, each with a `⛔ SUPERSEDED` banner naming what replaced it.
- **No `engineering.toml` exists yet**, so every item reads `unsealed` and the sealed gate
  is shut. That is the true state, not a gap in the setup — the engine reads that file and
  never writes it, and pinning a seal stays a human act.
- **`haus handoff` is how it gets sent.** One command writes `out/handoff/`: the calc
  package and its PDF, only the notes those records cite (9 of the ~50 in `notes/`), the
  IFC and GLB, a `MANIFEST.json` of sha256s, and `engineering.toml.draft` — the register as
  a form with every fingerprint filled in and every human field a `<<blank>>`. The loader
  refuses a register still holding one, so the draft cannot become a seal by being copied.
  The bundle is **byte-deterministic**; regenerate it and diff the manifest to prove it.
  `out/handoff-architect/` is the OTHER bundle (`haus print --handoff`, drawings for an
  architect) and was renamed out of the way on 2026-09-11.
- **The bundle carries the analytical model four ways** (2026-09-12, decision #73): the IFC4
  structural analysis view inside `model.ifc` (SAP2000/ETABS/Bonsai), `analysis/centreline.dxf`
  (RISA), `analysis/members.csv` (ForteWEB/Sizer/Enercalc by hand) and `analysis/model.pynite.py`.
  Scope is every item and its load path — 54 items, 60 members, 58 nodes, 22 supports at
  2026-09-22; `haus analysis` prints the counts. **The ten
  lateral-system columns are FIXED and every other base is PINNED, a claim the engine makes
  and states** (`notes/analytical_model_basis.md`); the retaining set, the girt screw, the
  trussed roofs and the uplift path are named GAPS, not members. `tests/test_analytical_oracle.py`
  solves it in PyNite: the balcony pair carries what the records say to 0.03 %, but the frame
  hands the REAR column ~10 % more than the sheet's equal split, and the record's wind lever is
  the authored post height, 1 % longer than the built column. Both are findings, not errors.
- **The IFC in that bundle is enriched** and the one from `haus build` is not: section
  profiles on every member, `Pset_TH_Engineering_<kind>` carrying each record and its
  fingerprint, and a 102-row bar schedule under the pours, summing to the same 8,137 LF of
  cut length the BOM bills (laid out and counted as pieces since decision #75). See `docs/handoff-bundle-format.md`.
- **A published manufacturer table is a PRESCRIPTIVE read and stays out of the register**
  (2026-09-11). Three requirements left the engineered lane that way; **one of them came
  back on 2026-09-18.** Still prescriptive: `D-G-OVERHEAD`'s header (Weyerhaeuser TJ-9000,
  `notes/garage_door_header.md`) and `RF-HOUSE`'s I-joist rafters (TJ-4000,
  `notes/roof_rafter_span_read.md` — **§3 is settled now**, and the settlement is that the
  design does not turn on the disputed sentence). Each authors a `PublishedSpan` on the
  element; `checks/structural/published.py` turns the PASS back into UNKNOWN if the member,
  the spacing, the carried span, the load basis **or any of the conditions that used to be
  prose** drifts off the row — and, since 2026-09-18, if the row states a guard the check
  passes nothing for. That last one is not hypothetical: the header call omitted
  `demand_psf` entirely, so the load-basis guard never ran on it.
- **The three balcony glulams are an engineered item again** (2026-09-18) — `glulam_beam/
  BM-SG-BL{W,C,E}`, oracle `notes/balcony_moment_columns.md` §5. The Anthony/Canfor deck
  guide row that retired them is published **DRY-USE** and these beams stand in weather,
  which the row's own `condition` string said all along: the verdict was coming from a row
  that does not describe the member while the NDS wet-service pass — the only arithmetic
  modelling the real service condition — ran beside it as an advisory. `service_condition`
  is a typed guard now, the row is refused on it, and the record carries the verdict at d/c
  **0.59**, bearing (compression perpendicular) governing. One finding, not two: the
  refusal is said out loud inside the engineered finding rather than emitted as a second
  UNKNOWN, which would claim nobody knows about a question the engine has answered. **The 19'-3" rafter
  allowable this house quoted in five places was WRONG** — an interpolation to 35 psf that
  `snow.py`'s own rule forbids. The published row is **18'-4"**.
- **✅ THE TWO CANOPY COLUMNS BEAR ON ONE PLANE AT -10'-2", AND THAT IS WHY THEY CLOSE**
  (2026-09-20; it was catlin's only open FAIL from 2026-09-18). `engineering/column_base.py`
  grades the IBC 1807.3.2.1 embedment a column free to translate at grade needs to turn its
  own shear around — the assumption every `deck_post` record had been NAMING and none
  grading since 2026-09-11 — and neither canopy column had it: `PT-BW-RNE` wanted **7.74'**
  against **3.50'** (d/c 2.21, over at both ends of §1806.3.4) and `PT-BW-RE` **6.25'**
  against **6.12'** (1.02, straddling the band and publishing nothing).
  `notes/entry_column_base_fixity.md` works it by hand; §6a is the closure.
  Both now stand 16'-6 3/4" from a common base to the header soffit: **7.07' needed against
  7.33', d/c 0.96, and §1806.3.4's doubling is not claimed for either**, so both publish a
  graded verdict rather than a judgement. `haus check` is back to **0 FAIL**, both allow-lists
  (`test_cli_check_output`, `scripts/verify.sh`) are EMPTY again, and `haus print` is still
  refused — but now on the two landing columns' UNKNOWN, not on this.
  - **⚠ THEY HAD TO MOVE TOGETHER, AND THE NOTE'S §6a SAID OTHERWISE UNTIL 2026-09-20.** It
    argued that `h` is measured grade-to-load and so invariant under deepening, therefore
    `d` is "a fixed target rather than an iteration", therefore each column is a separate
    one-line fix. The half about `h` is right. **The half about `d` is wrong**, because the
    DEMAND is not fixed: IBC §1604.4 splits the frame shear by `3EI/h³` and that `h` is the
    FULL shaft, buried length included. Deepening `PT-BW-RNE` alone by 4'-3" softens it by a
    factor of 2.2 and sheds its share onto `PT-BW-RE`, which goes from 1.02 to **1.19 —
    OVER**. There is no pair of elevations that closes one and leaves the other near -9'.
    Equal shafts are the answer, and they are also 50/50 under a tributary split, so the
    governing case stopped depending on §7d's rigid/flexible call (which was at 0.99x).
  - **E-W governs both columns, and it is the case nothing shares.** The panel runs
    north-south. Its 76% of the N-S case is the whole of the reduction; the E-W case is still
    the two columns' alone, and the split between them is now **50/50** because they are the
    same column.
  - **What it costs is excavation and prose, not concrete** — 5'-5 9/16" of extra 12" round
    between the two is 0.15 cy and 27 lb of rebar. Both pads bottom at -11'-2", which is
    1'-4 9/16" below `FT-B-N1`..`-N4` about 7/8" away in plan on the house side, and 3'-2"
    below the stone strip `PD-BW-RNE` laps on the garage side. Both are **sequencing notes
    for the drawings** — dig the pocket and cast the pad first — of the class
    `north_entry_frame.PIER_BOTTOM_FT` already carries. Neither is a modelling gap.
  - **What the reduction COSTS is parts, and they are graded.** `lateral_system/RF-BW-CANOPY`
    grades the deck's span-to-depth (**4.00 against SDPWS Table 4.2.4's 4.00 blocked — no
    margin at all, and unblocked the limit is 3.0 and it is a FAIL**), its unit shear, the
    panel's unit shear, aspect ratio and hold-down. Blocking at every panel edge, a
    continuous chord at each end and a collector at each header are now load-bearing
    requirements on `AN-BW-ROOF`, not detailing preferences. **§6a made every row but the
    first work harder** — softer columns shed onto the panel, so the deck went 0.64 → 0.79
    and the panel 0.69 → 0.82. Span-to-depth is geometry and did not move; it is now the
    governing row on the whole canopy.
  - **The garage-side pads' `cast_with` was STALE and is DELETED** (2026-09-20, commit
    `3b17a2c6`). `FT-GF-S1` … `FT-GF-W` became IRC R403.5 **crushed-stone** footings on
    2026-09-15, five days after `PD-BW-GW`/`-GE`/`-RNE` declared they were cast monolithically
    with them, and nothing is cast with consolidated stone.
    `engineering/spread_base.pours_for` refuses a named pour that is not concrete, so the
    credit was never actually taken — which is why the 2026-09-19 plan's step 3 does not
    exist. What the stale declaration cost was a reader's time (→ notes §6f, §6g).
  - **Basis 4 counts the pad as part of the pole** (notes §9): embedment to the pad bottom,
    the pad's width through an effective `b` worth only 0.6-7%. Canopy 0.96 -> 0.85; the two
    garage-side LANDING columns stop straddling §1806.3.4 and publish at 0.96/0.98 unclaimed.
  - Its two scope deferrals are COMPUTED since 2026-09-20. `base_rotation/*` grades base
    STIFFNESS: since 2026-09-21 on a PRESUMED n_h (Terzaghi's loose-sand row, 8.10 pci,
    `SubgradeModulus(provenance="presumed")` in `plan/site.py`), so RE/RNE publish OK at 0.81
    draft with "THE SOIL IS PRESUMED" on the record and in the gap register's section D. The
    submerged loose row (4.63 pci) would condemn both — a soils report still closes it.
    `column_head_joint/*` grades the head on the HETA20Z pair with FL11473 §9 item 4's
    combined rule as a row (RE/RNE 0.473).
  - **THE LANDING IS TIED ON TWO JOINTS, 0.876 (2026-11-23, G5)** (`deck_tie/FS-BW-FLOOR`, N-S
    wind). `params/landing_tie.py`: joint W, one `MSTA49Z` strap from the screen's top plate into
    `W-G-W`; joint FE, a `DTT2Z` pair on a 1/2" HDG rod (N-S) and an `HL43HDG` per face of
    `BM-BW-FE` (E-W, an owner-accepted reading of F1 across the stud's grain). All parts WET.
    The 2026-09-21 HL35/HL33 tie blocks are gone. `notes/north_entry_piers.md` §10p.
- **A fixed-base column's P-M check is a §2.3.1 ENVELOPE** (2026-09-18), each combination at
  its own axial load. A larger axial is not automatically conservative on an interaction
  curve — below the balance point compression RAISES moment capacity — so grading the wind
  moment at `1.2D + 1.6L`'s axial credited compression the governing case does not have. On
  `PT-BW-RE` combination 4 governs at 0.69 with combination 5 (`0.9D + 1.0W`) one point
  behind at 0.68 on barely half the axial. And the dowels' ANCHORAGE into the pad is graded
  beside the lap that already was: the lap alone was half the joint, and the half it left
  out is the one the fixed base depends on.
- **Two items are deferred to a designer of record** (2026-09-20): the TWO trussed roofs'
  component designs (`rafter/*`); variant `court-face-brick` adds a third, the brick veneer's
  anchors (`veneer_anchor/W-B-BRICK`).
  The wall tops, veneer beam, thermal breaks and SRW apron are computed now; the uplift
  chain below a truss heel is graded on `Roof.published_reactions` once the fabricator's
  sealed schedule is quoted in (`structural.truss_reactions`). `out/calcs/03-open-items.md`
  names who owns each.
  `RF-BW-CANOPY` joined on 2026-09-10 and its deferral carries a condition the others do not:
  **quote its trusses against the DRIFT case, not the ground snow.** A fabricator reading
  "50 psf ground snow" prices ordinary trusses, and the surcharge off the house gable also
  reaches 3'-10" into the garage roof, so ITS two southernmost trusses are drift trusses too.
  S-001 prints the number; `preferences.toml [structural] roof_beam_snow_psf` is where it lives.
  Since 2026-09-21 `roof_beam_drift_width_ft = 9.8` lets `structural.truss_reactions` DERIVE
  those two (`truss-000`/`-001`) and refuse a ground-snow-only reaction row for them
  (`notes/north_entry_piers.md` §3a).
- **The wall-panel question LEFT the register on 2026-09-22.** It had been the one open
  engineering question (the concealed panel's withdrawal over 24" open girts, published by
  nobody), then a closed one-item design; it is now a manufacturer read — the guide's own
  row graded both ways by `structural.cladding_wind`, with the NDS/AISI arithmetic kept as
  the `structural.cladding_fastener` advisory (`notes/board_batten_girt_span.md` §8).
  **The other closed one:** the breezeway piers had no modelled plan area to shoelace, and
  `engineering/pier_basis.py::_roof_fields` now gives a roof-on-beams one. Their successors
  publish a real axial ratio against a real tributary (`notes/north_entry_piers.md` §6).

## The loop: edit → build → check → *look* → fix
```
haus build .            # -> out/model.json (+ IFC when ifcopenshell present)
haus check .            # integrity / code / structural findings
haus render --view plan # -> out/render/plan_*.png  — LOOK at what you made
haus render --view elevation   # -> out/render/elev_{n,s,e,w}.png — the facade rules' own eye
haus ls --summary       # compact whole-plan digest
```
After any spatial edit, **render and look**. After assembly edits,
`haus explain <ASM> --card`.
